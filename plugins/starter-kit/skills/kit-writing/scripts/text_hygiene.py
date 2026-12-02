#!/usr/bin/env python3
"""Detect and remove invisible or deceptive Unicode from text files.

Stdlib only, no network. Usage:
  python -I text_hygiene.py scan  <file-or-dir> [...]
  python -I text_hygiene.py clean <file-or-dir> [...] [--write] [--typography]

`clean` prints a report and only rewrites files with --write (a .bak copy is kept).
--typography also folds smart quotes, en/em dashes and ellipsis to ASCII.
"""
import argparse
import shutil
import sys
import unicodedata
from pathlib import Path

INVISIBLE = {
    0x200B: "ZERO WIDTH SPACE", 0x200C: "ZERO WIDTH NON-JOINER", 0x200D: "ZERO WIDTH JOINER",
    0x2060: "WORD JOINER", 0xFEFF: "BOM / ZERO WIDTH NO-BREAK SPACE", 0x00AD: "SOFT HYPHEN",
    0x180E: "MONGOLIAN VOWEL SEPARATOR", 0x2061: "FUNCTION APPLICATION", 0x2062: "INVISIBLE TIMES",
    0x2063: "INVISIBLE SEPARATOR", 0x2064: "INVISIBLE PLUS", 0x034F: "COMBINING GRAPHEME JOINER",
}
BIDI = set(range(0x202A, 0x202F)) | set(range(0x2066, 0x206A)) | {0x200E, 0x200F, 0x061C}
TAGS = set(range(0xE0000, 0xE0080))          # Unicode tag characters (used for hidden payloads)
VARIATION = set(range(0xFE00, 0xFE10)) | set(range(0xE0100, 0xE01F0))
ODD_SPACES = {0x00A0: " ", 0x202F: " ", 0x2007: " ", 0x2009: " ", 0x200A: " ", 0x2002: " ",
              0x2003: " ", 0x2004: " ", 0x2005: " ", 0x2006: " ", 0x2008: " ", 0x205F: " ", 0x3000: " "}
TYPO = {0x2018: "'", 0x2019: "'", 0x201A: "'", 0x201C: '"', 0x201D: '"', 0x201E: '"',
        0x2013: "-", 0x2014: " - ", 0x2026: "...", 0x2212: "-"}
TEXT_EXT = {".md", ".txt", ".py", ".js", ".ts", ".tsx", ".jsx", ".json", ".yml", ".yaml", ".toml",
            ".html", ".css", ".csv", ".rst", ".tex", ".java", ".go", ".rs", ".c", ".cpp", ".h", ".cs",
            ".sh", ".ps1", ".ini", ".cfg", ".xml", ".svg", ".gitignore", ""}
STRIP = ("invisible", "bidi-control", "tag-character", "variation-selector", "format-control")


def classify(cp):
    if cp in INVISIBLE:
        return "invisible", INVISIBLE[cp]
    if cp in BIDI:
        return "bidi-control", unicodedata.name(chr(cp), hex(cp))
    if cp in TAGS:
        return "tag-character", hex(cp)
    if cp in VARIATION:
        return "variation-selector", hex(cp)
    if cp in ODD_SPACES:
        return "odd-space", unicodedata.name(chr(cp), hex(cp))
    if cp in TYPO:
        return "typography", unicodedata.name(chr(cp), hex(cp))
    if unicodedata.category(chr(cp)) == "Cf":
        return "format-control", unicodedata.name(chr(cp), hex(cp))
    return None, None


EMOJI_GLUE = {0x200D, 0xFE0E, 0xFE0F}   # joiner and text/emoji selectors that build emoji such as a red heart


def emoji_glue(cp, prev):
    """True when cp is part of an emoji sequence (it follows a symbol), so removing it would break the emoji."""
    return cp in EMOJI_GLUE and bool(prev) and (unicodedata.category(prev) == "So" or ord(prev) >= 0x1F000)


def iter_files(paths):
    for p in map(Path, paths):
        if p.is_dir():
            for f in p.rglob("*"):
                if f.is_file() and ".git" not in f.parts and f.suffix.lower() in TEXT_EXT:
                    yield f
        elif p.is_file():
            yield p


def scan_text(text):
    hits = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for col, ch in enumerate(line, 1):
            if emoji_glue(ord(ch), line[col - 2] if col > 1 else ""):
                continue
            kind, name = classify(ord(ch))
            if kind:
                hits.append((lineno, col, kind, name))
    return hits


def clean_text(text, typography):
    out = []
    for ch in text:
        cp = ord(ch)
        if emoji_glue(cp, out[-1] if out else ""):
            out.append(ch)
            continue
        kind, _ = classify(cp)
        if kind in STRIP:
            continue
        if kind == "odd-space":
            out.append(ODD_SPACES[cp])
        elif kind == "typography" and typography:
            out.append(TYPO[cp])
        else:
            out.append(ch)
    return unicodedata.normalize("NFC", "".join(out))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["scan", "clean"])
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--write", action="store_true", help="rewrite files in place (keeps .bak)")
    ap.add_argument("--typography", action="store_true", help="also report/fold smart quotes and dashes")
    a = ap.parse_args()

    total = 0
    for f in iter_files(a.paths):
        try:
            text = f.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        hits = scan_text(text)
        if not a.typography:
            hits = [h for h in hits if h[2] != "typography"]
        if not hits:
            continue
        total += len(hits)
        print(f"{f}: {len(hits)} finding(s)")
        for ln, col, kind, name in hits[:50]:
            print(f"  {ln}:{col}  {kind:18} {name}")
        if a.mode == "clean" and a.write:
            shutil.copy2(f, f.with_suffix(f.suffix + ".bak"))
            f.write_text(clean_text(text, a.typography), encoding="utf-8")
            print(f"  cleaned (backup: {f.name}.bak)")
    print(f"TOTAL findings: {total}")
    return 1 if (a.mode == "scan" and total) else 0


if __name__ == "__main__":
    sys.exit(main())
