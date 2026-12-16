// Sprachwahl: mit -DDT_LANG_DE deutsch, sonst englisch.
// Umlaute im Text als Oktal: \205 ae, \206 oe, \207 ue, \210 Ae, \211 Oe, \212 Ue, \213 ss
#pragma once
#ifdef DT_LANG_DE
#define TR(en, de) de
#else
#define TR(en, de) en
#endif
