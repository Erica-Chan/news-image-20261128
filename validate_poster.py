#!/usr/bin/env python3
"""Local gate for the news-image-20261128 poster.

Re-checks the entry the way the bounty gate will: the PNG file itself
(size, dimensions, chunk integrity), the story data (counts, regions,
date check, scene coverage) and the entrypoint. Prints one line per
check and exits non-zero when anything fails.
"""
import json, os, struct, sys, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
problems = []

def verdict(label, ok, note=""):
    mark = "PASS" if ok else "FAIL"
    tail = (" — " + note) if note else ""
    print(f"{mark} {label}{tail}")
    if not ok:
        problems.append(label)

def png_chunks(path):
    """Walk a PNG's chunks; return (ok, saw_iend)."""
    blob = open(path, "rb").read()
    pos, good, end = 8, True, False
    while pos + 12 <= len(blob):
        size = struct.unpack(">I", blob[pos:pos + 4])[0]
        kind = blob[pos + 4:pos + 8]
        want = zlib.crc32(kind + blob[pos + 8:pos + 8 + size]) & 0xFFFFFFFF
        got = struct.unpack(">I", blob[pos + 8 + size:pos + 12 + size])[0]
        if want != got:
            good = False
        if kind == b"IEND":
            end = True
        pos += 12 + size
    return good and end

def run():
    png = os.path.join(HERE, "entry.png")
    verdict("image exists", os.path.exists(png))
    if not os.path.exists(png):
        print(f"\n{len(problems)} failures")
        return 1
    nbytes = os.path.getsize(png)
    verdict("image <= 1 MiB", nbytes <= 1048576, f"{nbytes} bytes")
    head = open(png, "rb").read(33)
    verdict("PNG signature", head[:8] == b"\x89PNG\r\n\x1a\n")
    w, h = struct.unpack(">II", head[16:24])
    verdict("dimensions 1024x1024", (w, h) == (1024, 1024), f"{w}x{h}")
    verdict("PNG chunks whole + CRCs", png_chunks(png))

    data = json.load(open(os.path.join(HERE, "stories.json")))
    total = len(data["leads"]) + len(data["mids"]) + len(data["also"])
    verdict("40 stories", total == 40, f"{total}")
    verdict("10 regions", len(data["regions"]) == 10, f"{len(data['regions'])}")
    verdict("13 drawn scenes", len(data["leads"]) + len(data["mids"]) == 13)
    verdict("date is Saturday 28 November 2026",
            data["date"] == "Saturday 28 November 2026", data["date"])
    verdict("datecheck names the Saturday",
            "Saturday 28 November 2026" in data["datecheck"])
    verdict("sources listed", len(data["sources"]) > 20,
            f"{len(data['sources'])} sources")
    verdict("7 timeline points", len(data["timeline"]) == 7)
    verdict("10 map pins", len(data["pins"]) == 10)
    used = {s["scene"] for s in data["leads"] + data["mids"]}
    known = {"kunar", "drones", "taiwan", "victoria", "blackfriday",
             "gulf", "myanmar", "falklands", "kenya", "gaza", "spain",
             "markets", "hierro"}
    verdict("all scenes implemented", used <= known, ",".join(sorted(used)))
    verdict("subhead names the day's leads",
            "Kunar" in data["subhead"] and "Taiwan" in data["subhead"])

    entry = open(os.path.join(HERE, "main.ts")).read()
    verdict("main.ts copies entry.png",
            "entry.png" in entry and "MAKEFUN_OUTPUT_DIR" in entry)

    print(f"\n{len(problems)} failures")
    return 1 if problems else 0

if __name__ == "__main__":
    sys.exit(run())
