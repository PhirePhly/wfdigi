/* Build-time checks of config.h. The Makefile compiles this file with SDCC
 * but never links it: SDCC emits every string literal named in sizeof() into
 * the ROM, even inside _Static_assert, and nothing references those copies.
 *
 * A char array initializer silently drops the NUL when the text exactly fills
 * the field, so every text length is checked here. A patched ROM is checked
 * by config_cold_boot instead.
 */
#include "wfdigi.h"
#include "config.h"

_Static_assert(sizeof(DEFAULTS_MAGIC) == DEFAULTS_MAGIC_LEN, "DEFAULTS_MAGIC must fill its field");
_Static_assert(sizeof(CFG_MYCALL) > 1u, "MYCALL is empty");
_Static_assert(sizeof(CFG_MYCALL) <= CALLSIGN_LEN + 1u, "MYCALL is longer than 6 characters");
_Static_assert(CFG_MYCALL_SSID <= SSID_MAX, "MYCALL SSID is above 15");
_Static_assert(CFG_DIGIPEAT <= 1u, "DIGIPEAT must be 0 or 1");
_Static_assert(CFG_DIRECTONLY <= 1u, "DIRECTONLY must be 0 or 1");
_Static_assert((CFG_VISCOUS_MIN == 0 && CFG_VISCOUS_MAX == 0) ||
               (CFG_VISCOUS_MIN >= 1 && CFG_VISCOUS_MIN <= CFG_VISCOUS_MAX &&
                CFG_VISCOUS_MAX <= 9),
               "VISCOUS must be off or satisfy 1 <= X <= Y <= 9");
_Static_assert(CFG_TXDELAY >= TXDELAY_MIN && CFG_TXDELAY <= TXDELAY_MAX, "TXDELAY is out of range");
_Static_assert(CFG_PPERSIST >= PERSIST_MIN && CFG_PPERSIST <= PERSIST_MAX, "PPERSIST is out of range");
_Static_assert(CFG_SLOTTIME >= SLOTTIME_MIN && CFG_SLOTTIME <= SLOTTIME_MAX, "SLOTTIME is out of range");
_Static_assert(CFG_CD <= CD_MAX, "CD is out of range");
_Static_assert(CFG_EQUALIZER <= 1u, "EQUALIZER must be 0 or 1");
_Static_assert(sizeof(CFG_ALIAS_0) <= CALLSIGN_LEN + 1u, "ALIAS 0 is longer than 6 characters");
_Static_assert(sizeof(CFG_ALIAS_1) <= CALLSIGN_LEN + 1u, "ALIAS 1 is longer than 6 characters");
_Static_assert(sizeof(CFG_ALIAS_2) <= CALLSIGN_LEN + 1u, "ALIAS 2 is longer than 6 characters");
_Static_assert(sizeof(CFG_ALIAS_3) <= CALLSIGN_LEN + 1u, "ALIAS 3 is longer than 6 characters");
_Static_assert(CFG_ALIAS_0_SSID <= SSID_MAX, "ALIAS 0 SSID is above 15");
_Static_assert(CFG_ALIAS_1_SSID <= SSID_MAX, "ALIAS 1 SSID is above 15");
_Static_assert(CFG_ALIAS_2_SSID <= SSID_MAX, "ALIAS 2 SSID is above 15");
_Static_assert(CFG_ALIAS_3_SSID <= SSID_MAX, "ALIAS 3 SSID is above 15");
_Static_assert(sizeof(CFG_NNALIAS_0) <= NNALIAS_LEN + 1u, "NNALIAS 0 is longer than 5 characters");
_Static_assert(sizeof(CFG_NNALIAS_1) <= NNALIAS_LEN + 1u, "NNALIAS 1 is longer than 5 characters");
_Static_assert(sizeof(CFG_NNALIAS_2) <= NNALIAS_LEN + 1u, "NNALIAS 2 is longer than 5 characters");
_Static_assert(sizeof(CFG_NNALIAS_3) <= NNALIAS_LEN + 1u, "NNALIAS 3 is longer than 5 characters");
_Static_assert(CFG_BEACON <= BEACON_MAX, "BEACON is above 60 minutes");
_Static_assert(sizeof(CFG_BTEXT) <= BTEXT_LEN, "BTEXT is longer than 63 characters");
_Static_assert(CFG_MAXHOPS <= MAXHOPS_MAX, "MAXHOPS is out of range");
_Static_assert(sizeof(CFG_MYLOC) <= MYLOC_TEXT_LEN, "MYLOC default is too long");
_Static_assert(sizeof(CFG_MYSYMBOL) == MYSYMBOL_TEXT_LEN, "MYSYMBOL must be two characters");
_Static_assert(CFG_LOGGING <= 1u, "LOGGING must be 0 or 1");
_Static_assert(CFG_TELEMETRY <= 1u, "TELEMETRY must be 0 or 1");
_Static_assert(sizeof(CFG_TELPATH) <= PATH_TEXT_LEN, "TELPATH is too long");
_Static_assert(sizeof(CFG_BPATH) <= BPATH_SLOTS * PATH_TEXT_LEN, "BPATH is too long");
_Static_assert(sizeof(CFG_DROPLIST) <= DROP_COUNT * PATH_TEXT_LEN, "DROPLIST is too long");
_Static_assert(CFG_TXSTALE <= 255u, "TXSTALE is above 255");
