/* Prints the ColdDefaults layout and per-field constraints for tools/romcfg.py.
 * Names match the CFG_ defines in include/config.h.
 * ColdDefaults holds only bytes, so host offsets match the SDCC build.
 */
#include <stddef.h>
#include <stdio.h>

#include "wfdigi.h"

#define U8_FIELD(name, member, minv, maxv)                                 \
    printf("U8 %s %u %u %u %u\n", name,                                    \
           (unsigned)offsetof(ColdDefaults, member),                       \
           (unsigned)sizeof(((ColdDefaults *)0)->member),                  \
           (unsigned)(minv), (unsigned)(maxv))

#define TEXT_FIELD(name, member, fmt, minlen, maxlen)                      \
    printf("TEXT %s %u %u %s %u %u\n", name,                               \
           (unsigned)offsetof(ColdDefaults, member),                       \
           (unsigned)sizeof(((ColdDefaults *)0)->member),                  \
           fmt, (unsigned)(minlen), (unsigned)(maxlen))

int main(void)
{
    printf("BASE %u\n", (unsigned)DEFAULTS_ADDR);
    printf("SIZE %u\n", (unsigned)sizeof(ColdDefaults));
    printf("MAGIC %u %u\n", (unsigned)offsetof(ColdDefaults, magic),
           (unsigned)sizeof(((ColdDefaults *)0)->magic));

    TEXT_FIELD("MYCALL", mycall, "call", 1u, CALLSIGN_LEN);
    U8_FIELD("MYCALL_SSID", mycall_ssid, 0u, SSID_MAX);
    U8_FIELD("DIGIPEAT", digipeat, 0u, 1u);
    U8_FIELD("DIRECTONLY", directonly, 0u, 1u);
    U8_FIELD("VISCOUS_MIN", viscous_min, 0u, 9u);
    U8_FIELD("VISCOUS_MAX", viscous_max, 0u, 9u);
    U8_FIELD("LOGGING", logging, 0u, 1u);
    U8_FIELD("TELEMETRY", telemetry, 0u, 1u);
    TEXT_FIELD("TELPATH", telpath, "telpath", 1u, PATH_TEXT_LEN - 1u);
    U8_FIELD("TXDELAY", txdelay, TXDELAY_MIN, TXDELAY_MAX);
    U8_FIELD("PPERSIST", persist, PERSIST_MIN, PERSIST_MAX);
    U8_FIELD("SLOTTIME", slottime, SLOTTIME_MIN, SLOTTIME_MAX);
    U8_FIELD("TXSTALE", txstale, 0u, 255u);
    U8_FIELD("CD", cd, 0u, CD_MAX);
    U8_FIELD("EQUALIZER", equalizer, 0u, 1u);
    TEXT_FIELD("ALIAS_0", alias[0], "alias", 0u, CALLSIGN_LEN);
    TEXT_FIELD("ALIAS_1", alias[1], "alias", 0u, CALLSIGN_LEN);
    TEXT_FIELD("ALIAS_2", alias[2], "alias", 0u, CALLSIGN_LEN);
    TEXT_FIELD("ALIAS_3", alias[3], "alias", 0u, CALLSIGN_LEN);
    U8_FIELD("ALIAS_0_SSID", alias_ssid[0], 0u, SSID_MAX);
    U8_FIELD("ALIAS_1_SSID", alias_ssid[1], 0u, SSID_MAX);
    U8_FIELD("ALIAS_2_SSID", alias_ssid[2], 0u, SSID_MAX);
    U8_FIELD("ALIAS_3_SSID", alias_ssid[3], 0u, SSID_MAX);
    TEXT_FIELD("NNALIAS_0", nnalias[0], "nnalias", 0u, NNALIAS_LEN);
    TEXT_FIELD("NNALIAS_1", nnalias[1], "nnalias", 0u, NNALIAS_LEN);
    TEXT_FIELD("NNALIAS_2", nnalias[2], "nnalias", 0u, NNALIAS_LEN);
    TEXT_FIELD("NNALIAS_3", nnalias[3], "nnalias", 0u, NNALIAS_LEN);
    U8_FIELD("BEACON", beacon, 0u, BEACON_MAX);
    TEXT_FIELD("BTEXT", btext, "btext", 0u, BTEXT_LEN - 1u);
    TEXT_FIELD("BPATH", bpath, "bpath", 1u, (BPATH_SLOTS * PATH_TEXT_LEN) - 1u);
    TEXT_FIELD("MYLOC", myloc, "myloc", 1u, MYLOC_TEXT_LEN - 1u);
    U8_FIELD("MAXHOPS", maxhops, 0u, MAXHOPS_MAX);
    TEXT_FIELD("MYSYMBOL", mysymbol, "mysymbol", MYSYMBOL_TEXT_LEN - 1u, MYSYMBOL_TEXT_LEN - 1u);
    TEXT_FIELD("DROPLIST", droplist, "droplist", 1u, (DROP_COUNT * PATH_TEXT_LEN) - 1u);
    return 0;
}
