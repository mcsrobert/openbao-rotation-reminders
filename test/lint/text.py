#!/usr/bin/env python3
import os
import subprocess
import sys

EXCLUDE = {"CHANGELOG.md", ".release-please-manifest.json"}
CHARS = {
    "smart quote": [
        0xFF02, 0x201C, 0x201F, 0x275D, 0x1F676, 0x201D, 0x275E, 0x1F677,
        0xFF07, 0x2018, 0x201B, 0x275B, 0x2019, 0x275C,
    ],
    "unusual space": [
        0x00A0, 0x202F, 0x2000, 0x2001, 0x2002, 0x2003, 0x2004, 0x2005, 0x2006,
        0x2007, 0x2008, 0x2009, 0x200A, 0x205F, 0x3000,
    ],
    "unicode dash": [
        0x2010, 0x2011, 0xFE63, 0x2012, 0x2013, 0x2212, 0x02D7, 0x2796, 0xFF0D,
        0x2014, 0xFE58,
    ],
}
CHARS = {name: frozenset(map(chr, points)) for name, points in CHARS.items()}

files = subprocess.check_output(
    ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"]
).split(b"\0")
failed = False


def report(path, msg):
    global failed
    print(f"{path}: {msg}")
    failed = True


for raw in files:
    path = raw.decode()
    if not path or path in EXCLUDE or os.path.islink(path) or not os.path.isfile(path):
        continue
    with open(path, "rb") as fh:
        data = fh.read()
    if not data or b"\0" in data:
        continue
    try:
        text = data.decode()
    except UnicodeDecodeError:
        continue
    if "\r" in text:
        report(path, "CR or CRLF line endings")
    if not text.strip():
        report(path, "only whitespace")
    elif not text.endswith("\n"):
        report(path, "missing newline at end of file")
    elif text.replace("\r", "").endswith("\n\n"):
        report(path, "blank lines at end of file")
    for no, line in enumerate(text.split("\n"), start=1):
        line = line.rstrip("\r")
        if line != line.rstrip(" \t"):
            report(path, f"{no}: trailing whitespace")
        for name, chars in CHARS.items():
            if not chars.isdisjoint(line):
                report(path, f"{no}: {name}")

sys.exit(1 if failed else 0)
