#ifndef CONFIG_H
#define CONFIG_H

/* Cold-boot defaults copied into battery SRAM.
 * Edit this file, then run make.
 * The build stores these in the cold_defaults ROM struct and lists each
 * setting's address in build/wfdigi-<platform>.cfgmap.yaml, so a built image can be
 * patched with tools/romcfg.py instead.
 *
 * Calls are up to 6 characters, A-Z and 0-9, with no SSID in the text.
 * An empty alias or n-N prefix disables that slot. There is no slot count.
 * Timing values are in 10 ms steps. Beacon is in minutes, and 0 turns it off.
 * MYLOC is degrees and decimal minutes, for example "00 00.00 N 000 00.00 E".
 * MAXHOPS is 0 through 8. 0 turns the hop limit off.
 * MYSYMBOL is two characters: a table or overlay, then the symbol code.
 * BPATH is one to four beacon paths. "-" is a beacon with no path.
 * LOGGING is 1 to print radio traffic, or 0 to stay quiet.
 * TELEMETRY is 1 to send 10-minute counts and a definition message every four hours.
 * TELPATH is the one digipeater path for those frames. "-" sends them direct.
 * VISCOUS is off when both limits are 0. Otherwise both are 1 through 9,
 * and the minimum cannot be greater than the maximum.
 * CD is the carrier-detect source. 0 or OFF ignores carrier. 1 follows the
 * modem DCD pin. Higher values are platform-specific.
 * EQUALIZER is 1 for Bell 202 with the compromise equalizer, or 0 for Bell 202.
 * DROPLIST is zero to ten calls, separated by spaces. "-" is an empty list.
 * A call may end in -SSID or -* to match every SSID of that call.
 */

#define CFG_MYCALL "N0CALL"
#define CFG_MYCALL_SSID 0

#define CFG_DIGIPEAT 1
#define CFG_DIRECTONLY 0
#define CFG_VISCOUS_MIN 0
#define CFG_VISCOUS_MAX 0
#define CFG_LOGGING 1
#define CFG_TELEMETRY 1
#define CFG_TELPATH "-"

#define CFG_TXDELAY 30
#define CFG_PPERSIST 63
#define CFG_SLOTTIME 10
#define CFG_TXSTALE 10
/* Zero disables the TX queue stale timeout entirely. */
#define CFG_CD 1
#define CFG_EQUALIZER 1

#define CFG_ALIAS_0 ""
#define CFG_ALIAS_0_SSID 0
#define CFG_ALIAS_1 ""
#define CFG_ALIAS_1_SSID 0
#define CFG_ALIAS_2 ""
#define CFG_ALIAS_2_SSID 0
#define CFG_ALIAS_3 ""
#define CFG_ALIAS_3_SSID 0

#define CFG_NNALIAS_0 "WIDE"
#define CFG_NNALIAS_1 ""
#define CFG_NNALIAS_2 ""
#define CFG_NNALIAS_3 ""

#define CFG_BEACON 0
#define CFG_BTEXT ""
#define CFG_BPATH "-"

#define CFG_MYLOC "00 00.00 N 000 00.00 E"
#define CFG_MAXHOPS 3
#define CFG_MYSYMBOL "/#"
#define CFG_DROPLIST "-"

#endif
