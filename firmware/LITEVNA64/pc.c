/*
 * DipStick for the LiteVNA 64: measuring for a computer (NanoVNA-Saver and others).
 *
 * The binary register protocol of the NanoVNA V2 family, on the same USB serial
 * port as the text console. A byte that can start a binary command, arriving
 * while no text line is being typed, belongs to the protocol; everything else is
 * the console's. Values are sent raw: the computer calibrates them itself.
 * pc_rx_byte() runs inside the USB poll, so it only stores and answers from
 * memory; measuring and drawing happen in pc_run(), from the main loop.
 * GPL v3 or later.
 */
#include "aether/hw.h"
#include "aether/vna.h"
#include "board.h"

#define FWD      16777216                    /* the reference sent with every point: ratios up to +-100 */
#define IDLE_MS  3000u                       /* back to the unit's own screens after this silence */

static uint8_t cmd[10], got, skip;
static uint32_t t_byte, t_use;
static uint64_t start = 50000u, step = 1000000u;
static uint16_t points = 101, idx, vbat = 0;
static volatile uint16_t todo;               /* points the computer is waiting for */
static volatile uint8_t shot, active;
static uint8_t txpower = 3, txpower_set = 0xFF, drawn;

static int length(uint8_t op)
{
    switch (op) {
    case 0x00: case 0x0D: return 1;
    case 0x10: case 0x11: case 0x12: return 2;
    case 0x18: case 0x20: case 0x28: return 3;
    case 0x21: return 4;
    case 0x22: return 6;
    case 0x23: return 10;
    }
    return 0;
}
static void touch_use(void) { active = 1; t_use = ms_ticks; }

static uint8_t reg_read(uint8_t a)
{
    switch (a) {
    case 0xF0: return 2;                     /* device variant, hardware 2: */
    case 0xF2: return 2;                     /* a computer takes it for a LiteVNA 64 */
    case 0xF3: return 2;
    case 0xF4: return 2;
    case 0xF1: return 1;                     /* protocol version */
    case 0x5C: return (uint8_t)vbat;         /* battery in mV */
    case 0x5D: return (uint8_t)(vbat >> 8);
    }
    return 0;
}
static void reg_write(uint8_t a, const uint8_t *v, int n)
{
    uint64_t x = 0;
    for (int i = 0; i < n; i++) x |= (uint64_t)v[i] << (8 * i);
    if (a == 0x00) { start = x; idx = 0; touch_use(); }
    else if (a == 0x10) { step = x; idx = 0; touch_use(); }
    else if (a == 0x20) { points = x ? (uint16_t)x : 1; idx = 0; touch_use(); }
    else if (a == 0x30) { idx = 0; todo = 0; touch_use(); }
    else if (a == 0x42) txpower = (uint8_t)(x & 3);
    else if (a == 0x26 && x == 2) { if (active) t_use = ms_ticks - IDLE_MS / 2; }   /* the computer is done */
    else if (a == 0xEE) shot = 1;
}

/* 0: not ours (console text). 1: taken. 2: taken, and a half-typed line is to be forgotten */
int pc_rx_byte(uint8_t c, int typed)
{
    if (got && ms_ticks - t_byte > 500) got = 0, skip = 0;
    t_byte = ms_ticks;
    if (skip) { skip--; return 1; }
    if (!got) {
        if (c == 0x00) return 2;             /* the protocol's "nothing": also its way of starting over */
        if (typed || !length(c)) return 0;
    }
    cmd[got++] = c;
    if (got < length(cmd[0])) return 1;
    got = 0;
    switch (cmd[0]) {
    case 0x0D: con_putc('2'); break;
    case 0x10: con_putc((char)reg_read(cmd[1])); break;
    case 0x11: case 0x12:
        for (int i = 0; i < (cmd[0] == 0x11 ? 2 : 4); i++) con_putc((char)reg_read((uint8_t)(cmd[1] + i)));
        break;
    case 0x18: if (cmd[1] == 0x30) { todo = (uint16_t)(todo + cmd[2]); touch_use(); } break;
    case 0x20: reg_write(cmd[1], cmd + 2, 1); break;
    case 0x21: reg_write(cmd[1], cmd + 2, 2); break;
    case 0x22: reg_write(cmd[1], cmd + 2, 4); break;
    case 0x23: reg_write(cmd[1], cmd + 2, 8); break;
    case 0x28: skip = cmd[2]; break;
    }
    return 1;
}

int pc_active(void)
{
    if (active && !todo && ms_ticks - t_use > IDLE_MS) active = 0;
    return active;
}
int pc_pending(void) { return todo || shot; }
int pc_take_shot(void) { int s = shot; shot = 0; return s; }
void pc_battery(int mv) { vbat = (uint16_t)mv; }
void pc_screen_reset(void) { drawn = 0; }

static void centre(int y, const char *s, uint16_t c, int sc) { lv_text((LV_W - lv_text_width(s, sc)) / 2, y, s, c, 0x0000, sc); }
static char *num(char *p, uint32_t v, int min)
{
    char b[11]; int n = 0;
    do b[n++] = (char)('0' + v % 10); while ((v /= 10) || n < min);
    while (n) *p++ = b[--n];
    *p = 0; return p;
}
static char *mhz(char *p, uint64_t f) { p = num(p, (uint32_t)(f / 1000000u), 1); *p++ = '.'; return num(p, (uint32_t)(f % 1000000u / 1000u), 3); }

static void screen(void)
{
    static uint64_t a0, s0; static uint16_t n0;
    if (!drawn) {
        lv_fill(0, 0, LV_W, LV_H, 0x0000);
#ifdef DT_LANG_DE
        centre(130, "PC-BETRIEB", 0x07FF, 4);
        centre(200, "Der Computer steuert die Messung.", 0xFFFF, 1);
        centre(216, "Kalibriert wird am Computer.", 0xC618, 1);
        centre(380, "Nach 3 Sekunden Pause geht es", 0xC618, 1);
        centre(394, "am Ger\205t weiter.", 0xC618, 1);
#else
        centre(130, "PC MODE", 0x07FF, 4);
        centre(200, "The computer is measuring.", 0xFFFF, 1);
        centre(216, "Calibrate on the computer.", 0xC618, 1);
        centre(380, "Back to the unit after", 0xC618, 1);
        centre(394, "3 seconds of silence.", 0xC618, 1);
#endif
        drawn = 1; n0 = 0;
    }
    if (a0 == start && s0 == step && n0 == points) return;
    a0 = start; s0 = step; n0 = points;
    char line[48], *p;
    p = mhz(line, start); *p++ = ' '; *p++ = '-'; *p++ = ' '; p = mhz(p, start + step * (uint32_t)(points - 1));
    *p++ = ' '; *p++ = 'M'; *p++ = 'H'; *p++ = 'z'; *p = 0;
    lv_fill(0, 260, LV_W, 48, 0x0000);
    centre(262, line, 0xFFFF, 2);
    p = num(line, points, 1);
#ifdef DT_LANG_DE
    for (const char *s = " Punkte"; *s;) *p++ = *s++;
#else
    for (const char *s = " points"; *s;) *p++ = *s++;
#endif
    *p = 0; centre(290, line, 0xC618, 1);
}

static void put32(uint8_t *p, int32_t v) { p[0] = (uint8_t)v; p[1] = (uint8_t)(v >> 8); p[2] = (uint8_t)(v >> 16); p[3] = (uint8_t)(v >> 24); }
static int32_t scaled(float v)
{
    if (v != v) return 0;
    if (v > 100.0f) v = 100.0f;
    if (v < -100.0f) v = -100.0f;
    return (int32_t)(v * (float)FWD);
}

/* The points asked for, at most a few per call so that the main loop keeps turning */
void pc_run(void)
{
    screen();
    if (txpower != txpower_set) { txpower_set = txpower; vna_set_txpower(txpower); }
    for (int k = 0; k < 8 && todo; k++) {
        if (idx >= points) idx = 0;
        uint64_t f = start + step * idx;
        if (f < FREQ_MIN) f = FREQ_MIN;
        if (f > FREQ_MAX) f = FREQ_MAX;
        if (idx == 0) lv_sweep_begin();
        int avg = sweep_cfg.avg;
        sweep_cfg.avg = 1;
        int e = measure_point(0, f);
        /* as on the unit's own screen: try again before a reading is called bad or doubtful */
        for (int retry = 0; retry < 2 && (e < 0 || (pts[0].flags & (PF_LOWREF | PF_MISSED))); retry++)
            e = measure_point(0, f);
        sweep_cfg.avg = (uint8_t)avg;
        service();
        if (!todo) return;                   /* started over meanwhile */
        uint8_t r[32] = { 0 };
        if (e >= 0) {                        /* no reading: reference 0, never a made-up match */
            put32(r, FWD);
            put32(r + 8, scaled(pts[0].s11.re)); put32(r + 12, scaled(pts[0].s11.im));
            put32(r + 16, scaled(pts[0].s21.re)); put32(r + 20, scaled(pts[0].s21.im));
        }
        r[24] = (uint8_t)idx; r[25] = (uint8_t)(idx >> 8);
        r[26] = e < 0 ? 0 : (uint8_t)(pts[0].flags & (PF_CLIP | PF_LOWREF | PF_MISSED));
        con_write((const char *)r, 32);
        idx++; todo--;
        t_use = ms_ticks;
    }
    service();
}
