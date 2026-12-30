#!/usr/bin/env python3
"""Map, show, and patch the cold-boot defaults in a WFDIGI ROM image.

  romcfg.py map --platform P --layout L --linker-map M --version V --bin B -o OUT.yaml
      Build step. Writes the YAML settings map (addresses, ranges, lengths) to OUT.yaml.
  romcfg.py show IMAGE.bin IMAGE.cfgmap.yaml
      Print the defaults stored in IMAGE.bin.
  romcfg.py patch IMAGE.bin IMAGE.cfgmap.yaml NAME=VALUE... [-o OUT.bin]
      Validate and patch defaults, then rewrite the ROM checksum. Writes in place without -o.
"""

import argparse
import json
from pathlib import Path
import re
import yaml

ROM_SIZE = 0x8000
ROM_CHECK_LEN = 0x7FFE
MAGIC = b"WFDCFG1\x00"
BPATH_SLOTS = 4
DROP_COUNT = 10


def fail(message: str) -> None:
    raise SystemExit(f"romcfg: {message}")


def crc16(data: bytes) -> int:
    """CRC-16/CCITT-FALSE, matching crc16_feed() in src/util.c."""
    crc = 0xFFFF
    for byte in data:
        crc ^= byte << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ 0x1021) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF
    return crc


def read_rom(path: Path) -> bytearray:
    blob = bytearray(path.read_bytes())
    if len(blob) != ROM_SIZE:
        fail(f"{path} is {len(blob)} bytes, not {ROM_SIZE}")
    return blob


def stored_crc(blob: bytes) -> int:
    return blob[ROM_CHECK_LEN] | (blob[ROM_CHECK_LEN + 1] << 8)


def decode_field(blob: bytes, spec: dict):
    addr = spec["addr"]
    size = spec["size"]
    raw = bytes(blob[addr : addr + size])
    if spec["type"] == "u8":
        return raw[0]
    return raw.split(b"\x00", 1)[0].decode("latin-1")


def format_value(value) -> str:
    if isinstance(value, int):
        return str(value)
    return json.dumps(value)


def valid_call_body(body: str, max_len: int = 6) -> bool:
    return 1 <= len(body) <= max_len and all(("A" <= c <= "Z") or ("0" <= c <= "9") for c in body)


def valid_call_with_ssid(token: str, allow_star: bool = False) -> bool:
    token = token.upper()
    if "-" in token:
        body, sep, ssid_text = token.partition("-")
        if "-" in ssid_text or not valid_call_body(body):
            return False
        if allow_star and ssid_text == "*":
            return True
        if not ssid_text.isdigit():
            return False
        return 0 <= int(ssid_text) <= 15
    return valid_call_body(token)


def valid_myloc(text: str) -> bool:
    m = re.fullmatch(
        r"(\d+)\s+(\d+)(?:\.(\d{1,2}))?\s+([NSns])\s+(\d+)\s+(\d+)(?:\.(\d{1,2}))?\s+([EWew])\s*",
        text,
    )
    if not m:
        return False
    lat_deg, lat_min = int(m.group(1)), int(m.group(2))
    lat_frac = int(m.group(3).ljust(2, "0")) if m.group(3) else 0
    lon_deg, lon_min = int(m.group(5)), int(m.group(6))
    lon_frac = int(m.group(7).ljust(2, "0")) if m.group(7) else 0
    if lat_deg > 90 or lat_min > 59 or (lat_deg == 90 and (lat_min != 0 or lat_frac != 0)):
        return False
    if lon_deg > 180 or lon_min > 59 or (lon_deg == 180 and (lon_min != 0 or lon_frac != 0)):
        return False
    return True


def valid_mysymbol(text: str) -> bool:
    if len(text) != 2:
        return False
    table = text[0].upper()
    code = text[1]
    if not ("!" <= code <= "~"):
        return False
    return table in ("/", "\\") or ("0" <= table <= "9") or ("A" <= table <= "Z")


def validate_text_format(name: str, fmt: str, value: str) -> None:
    if fmt == "call":
        if not valid_call_body(value, 6):
            fail(f"{name} must be 1 to 6 uppercase letters or digits (A-Z, 0-9)")
    elif fmt == "alias":
        if value != "" and not valid_call_body(value, 6):
            fail(f"{name} must be empty or 1 to 6 uppercase letters or digits (A-Z, 0-9)")
    elif fmt == "nnalias":
        if value != "" and not valid_call_body(value, 5):
            fail(f"{name} must be empty or 1 to 5 uppercase letters or digits (A-Z, 0-9)")
    elif fmt == "btext":
        pass
    elif fmt == "telpath":
        if value != "-" and not valid_call_with_ssid(value, allow_star=False):
            fail(f"{name} must be '-' or a single CALL[-SSID] with SSID 0-15")
    elif fmt == "bpath":
        tokens = value.split()
        if not (1 <= len(tokens) <= BPATH_SLOTS):
            fail(f"{name} must have 1 to {BPATH_SLOTS} space-separated paths (or '-')")
        for tok in tokens:
            if tok != "-" and not valid_call_with_ssid(tok, allow_star=False):
                fail(f"{name} has invalid path {tok!r}")
    elif fmt == "droplist":
        if value.upper() in ("-", "OFF"):
            return
        tokens = value.split()
        if not (1 <= len(tokens) <= DROP_COUNT):
            fail(f"{name} must be '-' or 1 to {DROP_COUNT} space-separated calls")
        for tok in tokens:
            if not valid_call_with_ssid(tok, allow_star=True):
                fail(f"{name} has invalid call {tok!r}")
    elif fmt == "myloc":
        if not valid_myloc(value):
            fail(f"{name} must be 'DD MM.HH N DDD MM.HH E' with valid coordinates")
    elif fmt == "mysymbol":
        if not valid_mysymbol(value):
            fail(f"{name} must be two characters: table ('/', '\\\\', 0-9, A-Z) and code ('!'..'~')")


def encode_field(name: str, spec: dict, value: str) -> bytes:
    if spec["type"] == "u8":
        try:
            number = int(value, 0)
        except ValueError:
            fail(f"{name} needs a number, not {value!r}")
        lo, hi = spec["min"], spec["max"]
        if not lo <= number <= hi:
            fail(f"{name} must be {lo} through {hi}")
        return bytes((number,))
    if spec["type"] != "text":
        fail(f"{name} cannot be patched")
    if any(not 0x20 <= ord(c) <= 0x7E for c in value):
        fail(f"{name} must be printable ASCII")
    min_len = spec.get("min_len", 0)
    max_len = min(spec.get("max_len", spec["size"] - 1), spec["size"] - 1)
    if not min_len <= len(value) <= max_len:
        fail(f"{name} length must be {min_len} through {max_len} characters")
    if "format" in spec:
        validate_text_format(name, spec["format"], value)
    return value.encode("ascii").ljust(spec["size"], b"\x00")


def load_cfgmap(path: Path) -> dict:
    data = yaml.safe_load(path.read_text())
    if not isinstance(data, dict) or "magic" not in data or "settings" not in data:
        fail(f"{path} is not a valid cfgmap YAML file")
    return data


def check_magic(blob: bytes, magic: dict) -> None:
    addr = magic["addr"]
    size = magic["size"]
    if bytes(blob[addr : addr + size]) != MAGIC:
        fail(f"no cold-boot defaults at 0x{addr:04X}; is this the image the map was built from?")


def cmd_map(args: argparse.Namespace) -> None:
    base = size = None
    magic_offset = magic_size = None
    fields: list[dict] = []
    for line in Path(args.layout).read_text().splitlines():
        parts = line.split()
        tag = parts[0]
        if tag == "BASE":
            base = int(parts[1])
        elif tag == "SIZE":
            size = int(parts[1])
        elif tag == "MAGIC":
            magic_offset, magic_size = int(parts[1]), int(parts[2])
        elif tag == "U8":
            fields.append({
                "name": parts[1],
                "offset": int(parts[2]),
                "size": int(parts[3]),
                "type": "u8",
                "min": int(parts[4]),
                "max": int(parts[5]),
            })
        elif tag == "TEXT":
            fields.append({
                "name": parts[1],
                "offset": int(parts[2]),
                "size": int(parts[3]),
                "type": "text",
                "format": parts[4],
                "min_len": int(parts[5]),
                "max_len": int(parts[6]),
            })
    if base is None or size is None or magic_offset is None or not fields:
        fail(f"{args.layout} is incomplete")

    # Every byte of ColdDefaults must belong to MAGIC or exactly one listed field.
    spans = [("MAGIC", magic_offset, magic_size)] + [(f["name"], f["offset"], f["size"]) for f in fields]
    expect = 0
    for name, offset, width in sorted(spans, key=lambda s: s[1]):
        if offset != expect:
            fail(f"layout gap or overlap at offset {expect} (next field {name} at {offset}); "
                 "update tools/cfglayout.c")
        expect = offset + width
    if expect != size:
        fail(f"layout covers {expect} of {size} bytes; update tools/cfglayout.c")

    sym = re.search(r"(?m)^\s*([0-9A-Fa-f]{8})\s+_cold_defaults\b",
                    Path(args.linker_map).read_text())
    if sym is None:
        fail("cold_defaults is not linked")
    if int(sym.group(1), 16) != base:
        fail(f"cold_defaults linked at 0x{int(sym.group(1), 16):04X}, expected 0x{base:04X}")

    ver_match = re.search(r'(?m)^#define WFDIGI_VERSION "(.*)"\s*$', Path(args.version).read_text())
    version = ver_match.group(1) if ver_match else "unknown"
    blob = read_rom(Path(args.bin))
    magic_spec = {"addr": base + magic_offset, "size": magic_size}
    check_magic(blob, magic_spec)

    magic_text = MAGIC.rstrip(b"\x00").decode("ascii")
    lines = [
        f"# Whiskey Fox Digi {args.platform} {version} cold-boot defaults (struct cold_defaults)",
        "# The file offset of each byte in the binary is its ROM address.",
        "# Text is NUL-terminated and NUL-padded. Names match CFG_ defines in include/config.h.",
        f"# Patching any byte breaks the ROM CRC-16/CCITT-FALSE over 0x0000-0x{ROM_CHECK_LEN - 1:04X},",
        f"# stored little-endian at 0x{ROM_CHECK_LEN:04X}. tools/romcfg.py patch validates and rewrites it.",
        "# Defaults only load on a cold boot (blank SRAM or RESET).",
        f"platform: {args.platform}",
        f"version: {json.dumps(version)}",
        f"image: {json.dumps(Path(args.bin).name)}",
        f"rom_size: {ROM_SIZE}",
        f"checksum_addr: 0x{ROM_CHECK_LEN:04X}",
        f"defaults_addr: 0x{base:04X}",
        f"defaults_size: {size}",
        "magic:",
        f"  addr: 0x{magic_spec['addr']:04X}",
        f"  size: {magic_size}",
        f"  value: {json.dumps(magic_text)}",
        "settings:",
    ]
    for f in sorted(fields, key=lambda item: item["offset"]):
        addr = base + f["offset"]
        spec = dict(f, addr=addr)
        val = decode_field(blob, spec)
        lines.append(f"  {f['name']}:")
        lines.append(f"    addr: 0x{addr:04X}")
        lines.append(f"    size: {f['size']}")
        lines.append(f"    type: {f['type']}")
        if f["type"] == "u8":
            lines.append(f"    min: {f['min']}")
            lines.append(f"    max: {f['max']}")
        else:
            lines.append(f"    format: {f['format']}")
            lines.append(f"    min_len: {f['min_len']}")
            lines.append(f"    max_len: {f['max_len']}")
        lines.append(f"    value: {format_value(val)}")

    Path(args.output).write_text("\n".join(lines) + "\n")
    print(f"Config map: {args.output} ({len(fields)} settings at 0x{base:04X})")


def cmd_show(args: argparse.Namespace) -> None:
    blob = read_rom(Path(args.image))
    cfgmap = load_cfgmap(Path(args.cfgmap))
    check_magic(blob, cfgmap["magic"])
    for name, spec in cfgmap["settings"].items():
        print(f"{name}={format_value(decode_field(blob, spec))}")
    ok = crc16(bytes(blob[:ROM_CHECK_LEN])) == stored_crc(blob)
    print(f"# ROM checksum {stored_crc(blob):04X}: {'PASS' if ok else 'FAIL'}")


def cmd_patch(args: argparse.Namespace) -> None:
    blob = read_rom(Path(args.image))
    cfgmap = load_cfgmap(Path(args.cfgmap))
    check_magic(blob, cfgmap["magic"])
    if crc16(bytes(blob[:ROM_CHECK_LEN])) != stored_crc(blob):
        fail(f"{args.image} already fails its ROM checksum")

    settings = cfgmap["settings"]
    for item in args.settings:
        name, sep, value = item.partition("=")
        name = name.strip().upper()
        if not sep:
            fail(f"expected NAME=VALUE, not {item!r}")
        spec = settings.get(name)
        if spec is None:
            fail(f"unknown setting {name}")
        encoded = encode_field(name, spec, value)
        addr = spec["addr"]
        blob[addr : addr + spec["size"]] = encoded
        print(f"{name}={format_value(decode_field(blob, spec))}")

    vmin = decode_field(blob, settings["VISCOUS_MIN"])
    vmax = decode_field(blob, settings["VISCOUS_MAX"])
    if not ((vmin == 0 and vmax == 0) or (1 <= vmin <= vmax <= 9)):
        fail(f"VISCOUS_MIN ({vmin}) and VISCOUS_MAX ({vmax}) must both be 0 or satisfy 1 <= min <= max <= 9")

    crc = crc16(bytes(blob[:ROM_CHECK_LEN]))
    blob[ROM_CHECK_LEN] = crc & 0xFF
    blob[ROM_CHECK_LEN + 1] = crc >> 8
    out = Path(args.output or args.image)
    out.write_bytes(blob)
    print(f"Wrote {out} (ROM checksum {crc:04X})")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("map", help="write the YAML settings map (build step)")
    p.add_argument("--platform", required=True)
    p.add_argument("--layout", required=True)
    p.add_argument("--linker-map", required=True)
    p.add_argument("--version", required=True)
    p.add_argument("--bin", required=True)
    p.add_argument("-o", "--output", required=True)
    p.set_defaults(func=cmd_map)

    p = sub.add_parser("show", help="print the defaults stored in an image")
    p.add_argument("image")
    p.add_argument("cfgmap")
    p.set_defaults(func=cmd_show)

    p = sub.add_parser("patch", help="validate, patch defaults, and fix the ROM checksum")
    p.add_argument("image")
    p.add_argument("cfgmap")
    p.add_argument("settings", nargs="+", metavar="NAME=VALUE")
    p.add_argument("-o", "--output")
    p.set_defaults(func=cmd_patch)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
