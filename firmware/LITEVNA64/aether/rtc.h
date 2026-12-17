/* rtc.c: the real-time clock (AetherVNA, GPL-3.0-or-later). */
#pragma once
#include <stdint.h>
int  rtc_start(void);                        /* 1 running, 0 no 32 kHz crystal */
int  rtc_is_set(void);
uint32_t rtc_get(void);                      /* seconds since 2000-01-01 */
int  rtc_set(uint32_t s);
uint32_t rtc_from_date(int y, int mo, int d, int h, int mi, int s);
void rtc_to_date(uint32_t t, int *y, int *mo, int *d, int *h, int *mi, int *s);
void rtc_fat(uint16_t *date, uint16_t *time);
