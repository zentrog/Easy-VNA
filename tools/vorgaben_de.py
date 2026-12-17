import io, re
p = 'vna_modules/dt_ui.c'
raw = io.open(p, encoding='utf-8', newline='').read()
crlf = '\r\n' in raw
s = raw.replace('\r\n', '\n')

def sub(old, new, n=1):
    global s
    assert s.count(old) == n, (old, s.count(old))
    s = s.replace(old, new)

# Vorgabe Meter: in der deutschen Fassung bedeutet das gesetzte Bit "Fuss"
s = s.replace('(DT_CFG_FLAGS & DT_FLAG_METRES)', 'DT_METRES')
assert s.count('DT_METRES') == 5, s.count('DT_METRES')
sub('#define DT_FLAG_VF_B4    0x80      // custom VF hundredths, bit 4\n',
    '#define DT_FLAG_VF_B4    0x80      // custom VF hundredths, bit 4\n'
    '#ifdef DT_LANG_DE   // deutsche Fassung: Vorgabe Meter, das gesetzte Bit bedeutet Fuss\n'
    '#define DT_METRES        (!(DT_CFG_FLAGS & DT_FLAG_METRES))\n'
    '#else\n'
    '#define DT_METRES        (DT_CFG_FLAGS & DT_FLAG_METRES)\n'
    '#endif\n')
# Vorgabe ITU-Region 1 (Code 0); Region 2 wird deutsch als Code 1 gespeichert
sub('  return c == 2 ? DT_ITU_R1 : c == 3 ? DT_ITU_R3 : DT_ITU_R2;\n',
    '#ifdef DT_LANG_DE\n'
    '  return c == 1 ? DT_ITU_R2 : c == 3 ? DT_ITU_R3 : DT_ITU_R1;\n'
    '#else\n'
    '  return c == 2 ? DT_ITU_R1 : c == 3 ? DT_ITU_R3 : DT_ITU_R2;\n'
    '#endif\n')
sub('  else if (r == DT_ITU_R3) { DT_CFG_BAND |= DT_BAND_ITU1; DT_CFG_FLAGS |= DT_FLAG_ITU0; }\n',
    '  else if (r == DT_ITU_R3) { DT_CFG_BAND |= DT_BAND_ITU1; DT_CFG_FLAGS |= DT_FLAG_ITU0; }\n'
    '#ifdef DT_LANG_DE\n'
    '  else DT_CFG_FLAGS |= DT_FLAG_ITU0;\n'
    '#endif\n')
io.open(p, 'w', encoding='utf-8', newline='').write(s.replace('\n', '\r\n') if crlf else s)
print('ok')
