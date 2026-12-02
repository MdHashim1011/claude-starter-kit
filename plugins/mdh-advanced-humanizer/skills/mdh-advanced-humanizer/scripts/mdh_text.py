#!/usr/bin/env python3
"""mdh_text.py - deterministic verification helper for MdH's Advanced Humanizer.

Author: Md.Hashim. License: MIT. Phase 3A (development build).

Commands (all print one JSON object to stdout):
  count      count words under a named convention, with optional exclusions/sections
  budget     check a count against a word constraint (exact/max/min/range/approx)
  inventory  list protected items and meaning cues with offsets
  compare    before/after literal and cue-level comparison (review triggers, not verdicts)
  clean      remove hidden and stray characters (zero-width, bidi controls, tags, odd spaces, look-alike letters)
  score      pre-edit check: how many machine-like habits a text shows, and how strongly to edit it

Inputs: UTF-8 text/Markdown files, stdin, or .docx files (body paragraphs and tables in
order, then footnotes under a "## Footnotes" heading; Word heading styles become Markdown
headings; text boxes, headers, footers, endnotes and comments are not read).

Exit codes: 0 ok / PASS / NO_FLAG_DETECTED, 1 FAIL or flags found, 2 usage error,
3 input error (missing file, bad UTF-8, oversized, malformed JSON), 4 internal error.

Trust boundary: input text is data. It is never executed, never interpreted as
instructions, and never sent anywhere. The helper writes nothing except stdout.
Standard library only; no network, no subprocess, no eval/exec.
"""
import argparse
import difflib
import hashlib
import json
import math
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter

VERSION = "0.2.0"
TOOL = "mdh_text"
DEFAULT_MAX_BYTES = 5_000_000
HARD_MAX_BYTES = 20_000_000
EXIT_OK, EXIT_FINDING, EXIT_USAGE, EXIT_INPUT, EXIT_INTERNAL = 0, 1, 2, 3, 4

CONVENTIONS = ("word2019_approx", "lexical", "whitespace")
EXCLUSION_KINDS = ("references", "title", "headings", "captions", "blockquotes", "code", "footnotes")
NO_EQUIVALENCE_NOTICE = ("No deterministic flag does not establish semantic equivalence; "
                         "lexical triggers cannot detect every meaning change.")


class UsageError(Exception):
    """Invalid command-line usage (exit 2)."""


class InputError(Exception):
    """Unreadable, oversized, non-UTF-8 or malformed input (exit 3)."""


# --------------------------------------------------------------------------- input

def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_text(text):
    return sha256_bytes(text.encode("utf-8"))


_W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def read_docx(path, max_bytes):
    """Extract body paragraphs from a .docx (standard library only).
    Word heading styles (Heading 1-6, Title) become Markdown headings so that
    title/heading/section/reference exclusions keep working. Text boxes, headers,
    footers, endnotes and comments are not read; footnotes are appended under "## Footnotes".
    Returns (raw_bytes, text)."""
    try:
        with open(path, "rb") as fh:
            raw = fh.read(max_bytes + 1)
    except FileNotFoundError:
        raise InputError("file not found: %s" % path)
    except OSError as exc:
        raise InputError("cannot read %s: %s" % (path, exc.strerror or exc))
    if len(raw) > max_bytes:
        raise InputError("input exceeds the %d-byte limit" % max_bytes)
    try:
        import io
        with zipfile.ZipFile(io.BytesIO(raw)) as zf:
            info = zf.getinfo("word/document.xml")
            if info.file_size > max_bytes * 4:
                raise InputError("document.xml is too large after decompression")
            xml = zf.read("word/document.xml")
            fn_xml = zf.read("word/footnotes.xml") if "word/footnotes.xml" in zf.namelist() else None
            styles, based = {}, {}
            if "word/styles.xml" in zf.namelist():
                sroot = ET.fromstring(zf.read("word/styles.xml"))
                for st in sroot.iter(_W + "style"):
                    sid = st.get(_W + "styleId")
                    name = st.find(_W + "name")
                    if sid and name is not None:
                        styles[sid] = name.get(_W + "val") or sid
                    b = st.find(_W + "basedOn")
                    if sid and b is not None:
                        based[sid] = b.get(_W + "val")
    except (zipfile.BadZipFile, KeyError):
        raise InputError("not a valid .docx file: %s" % path)
    except ET.ParseError as exc:
        raise InputError("malformed .docx XML: %s" % exc)
    root = ET.fromstring(xml)
    body = root.find(_W + "body")
    lines = []
    for p in _body_paragraphs(body):
        parts = []
        _collect_text(p, parts)
        text = "".join(parts).strip()
        if not text:
            continue
        ppr = p.find(_W + "pPr")
        style_id = None
        if ppr is not None and ppr.find(_W + "pStyle") is not None:
            style_id = ppr.find(_W + "pStyle").get(_W + "val")
        level = _heading_level_for_style(style_id, styles, based)
        if level:
            text = "#" * level + " " + text
        lines.append(text)
    if fn_xml:
        notes = []
        for fn in ET.fromstring(fn_xml).iter(_W + "footnote"):
            if fn.get(_W + "type") in ("separator", "continuationSeparator", "continuationNotice"):
                continue
            parts = []
            _collect_text(fn, parts)
            note = " ".join("".join(parts).split())
            if note:
                notes.append(note)
        if notes:
            lines.append("## Footnotes")
            lines.extend(notes)
    return raw, "\n\n".join(lines)


_SKIP_SUBTREES = None


def _skip_tags():
    # Text boxes (DrawingML and VML) and the alternate-content fallback copy.
    return {_W + "txbxContent",
            "{http://schemas.openxmlformats.org/markup-compatibility/2006}Fallback",
            "{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}anchor",
            "{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}inline",
            "{urn:schemas-microsoft-com:vml}textbox"}


def _body_paragraphs(body):
    """Body paragraphs in document order, including tables, excluding text boxes."""
    if body is None:
        return
    skip = _skip_tags()
    stack = list(reversed(list(body)))
    while stack:
        node = stack.pop()
        if node.tag in skip:
            continue
        if node.tag == _W + "p":
            yield node
            continue
        stack.extend(reversed(list(node)))


def _collect_text(node, parts):
    skip = _skip_tags()
    for child in node:
        if child.tag in skip:
            continue
        if child.tag == _W + "t" and child.text:
            parts.append(child.text)
        elif child.tag == _W + "tab":
            parts.append("\t")
        elif child.tag in (_W + "br", _W + "cr"):
            parts.append("\n")
        _collect_text(child, parts)


def _heading_level_for_style(style_id, styles, based):
    """Heading level for a paragraph style, following the basedOn chain
    (custom styles such as 'Heading without No.' based on Heading 1)."""
    seen = set()
    sid = style_id
    while sid and sid not in seen:
        seen.add(sid)
        name = styles.get(sid, sid) or ""
        m = re.match(r"^\s*heading\s*(\d)\s*$", name, re.IGNORECASE)
        if m:
            return int(m.group(1))
        if re.match(r"^\s*title\s*$", name, re.IGNORECASE):
            return 1
        sid = based.get(sid)
    return 0


def read_input(path, max_bytes):
    """Read a local file (or stdin for None/'-') as strict UTF-8, or a .docx file.
    Returns (raw_bytes, text)."""
    if path not in (None, "-") and str(path).lower().endswith(".docx"):
        return read_docx(path, max_bytes)
    try:
        if path in (None, "-"):
            data = sys.stdin.buffer.read(max_bytes + 1)
        else:
            with open(path, "rb") as fh:
                data = fh.read(max_bytes + 1)
    except FileNotFoundError:
        raise InputError("file not found: %s" % path)
    except IsADirectoryError:
        raise InputError("path is a directory: %s" % path)
    except OSError as exc:
        raise InputError("cannot read %s: %s" % (path, exc.strerror or exc))
    if len(data) > max_bytes:
        raise InputError("input exceeds the %d-byte limit" % max_bytes)
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise InputError("input is not valid UTF-8 (first bad byte at offset %d)" % exc.start)
    return data, text


def normalize_newlines(text):
    return text.replace("\r\n", "\n").replace("\r", "\n")


# ------------------------------------------------------------------------ counting

_DASH_TABLE = {0x2014: " ", 0x2013: " "}
_WORDCHAR = re.compile(r"[^\W_]")


def count_words(text, convention):
    """Count words. word2019_approx: em/en dashes become spaces, then whitespace split
    (matched MS Word 2019 on 24 recorded fixtures only). lexical: whitespace tokens
    containing a letter or digit. whitespace: Unicode whitespace split."""
    if convention == "whitespace":
        return len(text.split())
    if convention == "word2019_approx":
        return len(text.translate(_DASH_TABLE).split())
    if convention == "lexical":
        return sum(1 for tok in text.split() if _WORDCHAR.search(tok))
    raise UsageError("unknown convention: %s" % convention)


_HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
_REF_HEADING = re.compile(
    r"^(?:#{1,6}\s+)?(?:\*\*)?(references|reference list|list of references|list of sources|sources|"
    r"sources cited|bibliography|works cited|literature cited|literature|literature list)(?:\*\*)?\s*:?\s*$",
    re.IGNORECASE)
_CAPTION = re.compile(r"^\s*(figure|fig\.|table)\s+\d+[a-z]?\s*[.:]", re.IGNORECASE)
_FENCE = re.compile(r"^\s*(```|~~~)")
_BLOCKQUOTE = re.compile(r"^\s*>")


def _heading_level(line):
    m = _HEADING.match(line)
    return (len(m.group(1)), m.group(2).strip()) if m else (0, None)


def _looks_like_title(lines, idx):
    line = lines[idx].strip()
    if line.startswith("# "):
        return True
    words = line.split()
    next_blank = idx + 1 >= len(lines) or not lines[idx + 1].strip()
    return 0 < len(words) <= 20 and not line.endswith((".", "!", "?", ":", ";", ",")) and next_blank


def select_sections(lines, names):
    """Keep only lines under Markdown headings whose text equals one of names (case-insensitive)."""
    wanted = {n.strip().lower() for n in names}
    keep = [False] * len(lines)
    found = {}
    i = 0
    while i < len(lines):
        level, title = _heading_level(lines[i])
        if level and title.lower() in wanted:
            j = i + 1
            while j < len(lines):
                lvl2, _ = _heading_level(lines[j])
                if lvl2 and lvl2 <= level:
                    break
                keep[j] = True
                j += 1
            found.setdefault(title.lower(), []).append([i + 1, j])
            i = j
            continue
        i += 1
    sections = [{"name": n, "found": n.strip().lower() in found,
                 "line_ranges": found.get(n.strip().lower(), [])} for n in names]
    return keep, sections


def apply_exclusions(lines, kinds):
    """Return a list of exclusion kinds per line (None = kept). Line-based heuristics."""
    marks = [None] * len(lines)
    in_fence = False
    in_refs = False
    ref_level = 0
    in_fn, fn_level = False, 0
    first_content = next((k for k, l in enumerate(lines) if l.strip()), None)
    for k, line in enumerate(lines):
        if _FENCE.match(line):
            if "code" in kinds:
                marks[k] = "code"
            in_fence = not in_fence
            continue
        if in_fence:
            if "code" in kinds:
                marks[k] = "code"
            continue
        level, _ = _heading_level(line)
        if "footnotes" in kinds:
            if level and re.match(r"^#{1,6}\s*(foot|end)notes\s*$", line.strip(), re.I):
                in_fn, fn_level = True, level
                marks[k] = "footnotes"
                continue
            if in_fn:
                if level and level <= fn_level:
                    in_fn = False
                else:
                    marks[k] = "footnotes"
                    continue
        if "references" in kinds:
            if _REF_HEADING.match(line.strip()):
                in_refs, ref_level = True, level
                marks[k] = "references"
                continue
            if in_refs:
                if level and (ref_level == 0 or level <= ref_level):
                    in_refs = False
                else:
                    marks[k] = "references"
                    continue
        if "title" in kinds and k == first_content and _looks_like_title(lines, k):
            marks[k] = "title"
        elif "headings" in kinds and level:
            marks[k] = "headings"
        elif "captions" in kinds and _CAPTION.match(line):
            marks[k] = "captions"
        elif "blockquotes" in kinds and _BLOCKQUOTE.match(line):
            marks[k] = "blockquotes"
    return marks


_MD_RULES = [
    (re.compile(r"^\s{0,3}#{1,6}\s+", re.M), ""),
    (re.compile(r"^\s*>\s?", re.M), ""),
    (re.compile(r"^\s*(?:[-*+]|\d{1,3}[.)])\s+", re.M), ""),
    (re.compile(r"^\s*([-*_])(?:\s*\1){2,}\s*$", re.M), ""),
    (re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(?:\|\s*:?-{3,}:?\s*)*\|?\s*$", re.M), ""),
    (re.compile(r"!\[([^\]\n]*)\]\([^)\n]*\)"), r"\1"),
    (re.compile(r"\[([^\]\n]+)\]\([^)\n]*\)"), r"\1"),
    (re.compile(r"(\*\*|__)(?=\S)(.+?)(?<=\S)\1"), r"\2"),
    (re.compile(r"(?<![\w*])\*(?=\S)([^*\n]+?)(?<=\S)\*(?![\w*])"), r"\1"),
    (re.compile(r"(?<![\w_])_(?=\S)([^_\n]+?)(?<=\S)_(?![\w_])"), r"\1"),
    (re.compile(r"`([^`\n]*)`"), r"\1"),
    (re.compile(r"\|"), " "),
]


def strip_markdown(text):
    """Remove common Markdown syntax so the count reflects rendered words (heuristic)."""
    for pattern, repl in _MD_RULES:
        text = pattern.sub(repl, text)
    return text


_SYNTH_HEAD = re.compile(r"^#{1,6} ", re.M)


def measure(text, convention, exclude=(), sections=(), markdown=False, include_all=False, synthetic_headings=False):
    """Core of `count`/`budget`: select sections, apply exclusions, strip Markdown, count.
    synthetic_headings: the "#" heading markers were added by the .docx reader and are not words."""
    norm = normalize_newlines(text)
    lines = norm.split("\n")
    section_info = []
    keep = [True] * len(lines)
    if sections:
        keep, section_info = select_sections(lines, sections)
    marks = apply_exclusions(lines, set(exclude))
    excluded = []
    kept_lines = []
    for k, line in enumerate(lines):
        if not keep[k]:
            continue
        if marks[k]:
            if excluded and excluded[-1]["kind"] == marks[k] and excluded[-1]["lines"][1] == k:
                excluded[-1]["lines"][1] = k + 1
                excluded[-1]["_text"].append(line)
            else:
                excluded.append({"kind": marks[k], "lines": [k + 1, k + 1], "_text": [line]})
            continue
        kept_lines.append(line)
    counted = "\n".join(kept_lines)
    if markdown:
        counted = strip_markdown(counted)
    if synthetic_headings:
        counted = _SYNTH_HEAD.sub("", counted)
        norm = _SYNTH_HEAD.sub("", norm)
    for ex in excluded:
        ex_text = "\n".join(ex.pop("_text"))
        ex["words"] = count_words(_SYNTH_HEAD.sub("", ex_text) if synthetic_headings else ex_text, convention)
    result = {
        "convention": convention,
        "count": count_words(counted, convention),
        "input_words_before_selection": count_words(norm, convention),
        "counted_sha256": sha256_text(counted),
        "exclusions_requested": sorted(set(exclude)),
        "excluded": excluded,
        "markdown_stripped": bool(markdown),
        "sections": section_info,
    }
    if include_all:
        result["all_conventions"] = {c: count_words(counted, c) for c in CONVENTIONS}
    return result


COUNT_LIMITATIONS = [
    "word2019_approx matched Microsoft Word 2019 on 24 recorded fixtures only; it is not proven identical to Word.",
    "Exclusions and section selection are line-based heuristics (Markdown headings, common reference headings); "
    "unusual layouts may be misclassified.",
    "The hash proves which text the helper received, not which text was finally delivered.",
    ".docx footnotes are counted unless --exclude footnotes is given (Word also counts them by default).",
]


def evaluate_constraint(count, ctype, target=None, lo=None, hi=None, tolerance_pct=10.0):
    """Return (status, delta, normalized_constraint)."""
    if ctype == "exact":
        return ("PASS" if count == target else "FAIL"), count - target, {"type": "exact", "target": target}
    if ctype == "max":
        return ("PASS" if count <= target else "FAIL"), count - target, {"type": "max", "max": target}
    if ctype == "min":
        return ("PASS" if count >= target else "FAIL"), count - target, {"type": "min", "min": target}
    if ctype in ("range", "approx"):
        if ctype == "approx":
            lo = int(math.ceil(target * (1 - tolerance_pct / 100.0)))
            hi = int(math.floor(target * (1 + tolerance_pct / 100.0)))
        if lo <= count <= hi:
            delta = 0
        else:
            delta = count - hi if count > hi else count - lo
        c = {"type": ctype, "min": lo, "max": hi}
        if ctype == "approx":
            c.update({"target": target, "tolerance_pct": tolerance_pct})
        return ("PASS" if delta == 0 else "FAIL"), delta, c
    raise UsageError("unknown constraint type: %s" % ctype)


# ----------------------------------------------------------------------- sentences

_ABBREV = {"e.g.", "i.e.", "al.", "etc.", "dr.", "mr.", "mrs.", "ms.", "prof.", "fig.", "figs.", "no.",
           "vs.", "p.", "pp.", "vol.", "ch.", "sec.", "approx.", "u.s.", "u.k.", "cf.", "jr.", "sr.",
           "st.", "inc.", "ltd.", "eq.", "ref.", "refs.", "ed.", "eds."}
_BOUNDARY = re.compile(r"[.!?…]+[\"”’)\]]*\s+")
_BLOCK_BREAK = re.compile(r"\n[ \t]*\n|\n(?=[ \t]*(?:#{1,6}\s|[-*+]\s|\d{1,3}[.)]\s|>))")


def split_sentences(text):
    """Split into sentences with character offsets. Heuristic: abbreviations, initials and
    lowercase continuations do not end a sentence; blank lines and list/heading lines do."""
    sentences = []
    block_start = 0
    blocks = []
    for m in _BLOCK_BREAK.finditer(text):
        blocks.append((block_start, m.start()))
        block_start = m.end()
    blocks.append((block_start, len(text)))
    for b_start, b_end in blocks:
        block = text[b_start:b_end]
        start = 0
        for m in _BOUNDARY.finditer(block):
            before = block[max(start, m.start() - 40):m.start() + 1].split()  # D-07: bounded look-back
            last = (before[-1].lower() if before else "")
            nxt = block[m.end():m.end() + 1]
            if last in _ABBREV or re.fullmatch(r"[a-z]\.", last) or (nxt and nxt.islower()):
                continue
            _push_sentence(sentences, block, b_start, start, m.end())
            start = m.end()
        _push_sentence(sentences, block, b_start, start, len(block))
    return sentences


def _push_sentence(out, block, offset, start, end):
    seg = block[start:end]
    stripped = seg.strip()
    if not stripped:
        return
    lead = len(seg) - len(seg.lstrip())
    s = offset + start + lead
    out.append({"index": len(out), "start": s, "end": s + len(stripped), "text": stripped})


def sentence_of(sentences, pos):
    """Index of the sentence containing character offset pos, or None (binary search, D-09)."""
    lo, hi = 0, len(sentences) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        s = sentences[mid]
        if pos < s["start"]:
            hi = mid - 1
        elif pos >= s["end"]:
            lo = mid + 1
        else:
            return s["index"]
    return None


# ----------------------------------------------------------------------- inventory

_YEAR = r"(?:1[5-9]|20)\d{2}[a-z]?"
_NAME = r"[A-Z][\w'’-]+"
_ITEM_PATTERNS = [
    ("code", re.compile(r"`[^`\n]+`"), "regex: backtick span"),
    ("url", re.compile(r"\bhttps?://[^\s<>\"'`]{1,2048}"), "regex: http(s) URL"),
    ("email", re.compile(r"\b[\w.+-]{1,64}@[\w-]{1,63}(?:\.[\w-]{1,63}){1,8}\b"), "regex: e-mail address"),
    ("doi", re.compile(r"\b10\.\d{4,9}/[^\s\"<>]{1,256}"), "regex: DOI"),
    ("quotation", re.compile(r"“[^”\n]{1,600}”|\"[^\"\n]{1,600}\""), "regex: paired double quotes"),
    ("citation", re.compile(r"\((?=[^()]{0,200}\b" + _YEAR + r"\b)(?=[^()]{0,200}" + _NAME + r")[^()\n]{1,200}\)"),
     "regex: parenthetical with capitalised name and year"),
    ("citation", re.compile(_NAME + r"(?:\s+et al\.|\s+(?:and|&)\s+" + _NAME + r")?\s+\(" + _YEAR +
                            r"(?:,\s*pp?\.\s*\d+(?:[–-]\d+)?)?\)"), "regex: narrative author (year)"),
    ("citation", re.compile(r"\[\d+(?:\s*[,–-]\s*\d+)*\]"), "regex: numeric bracket citation"),
    ("statistic", re.compile(r"\b\d{2}%\s*(?:CI|confidence interval)\s*[\[(][^\])\n]{1,60}[\])]"),
     "regex: confidence interval"),
    ("statistic", re.compile(r"\bp\s*(?:[<>=≤≥])\s*0?\.\d+"), "regex: p-value"),
    ("statistic", re.compile(r"(?<![\w.])(?:n|N|d|r|t|F|z|R2|R²|β|OR|RR|HR|SD|SE|M|df)"
                             r"\s*(?:\(\s*\d+(?:\s*,\s*\d+)?\s*\))?\s*=\s*[-−]?\d*\.?\d+"),
     "regex: test statistic"),
    # Repetitions are bounded (defect fix D-08) so adversarial input cannot cause quadratic backtracking.
    ("technical_expression", re.compile(r"\b[A-Za-z_][\w.]{0,63}\s{0,3}(?:>=|<=|==|!=|<|>)\s{0,3}[\w.]{1,64}"
                                        r"(?:\s{0,3}(?:&&|\|\|)\s{0,3}[A-Za-z_][\w.]{0,63}\s{0,3}"
                                        r"(?:>=|<=|==|!=|<|>)\s{0,3}[\w.]{1,64}){0,8}"),
     "regex: comparison expression"),
    ("equation", re.compile(r"\b[A-Za-z][A-Za-z0-9_]{0,31}\s{0,3}=\s{0,3}[A-Za-z0-9_.()]{1,32}"
                            r"(?:\s{0,3}[-+*/^×÷]\s{0,3}[A-Za-z0-9_.()]{1,32}){1,16}"), "regex: simple equation"),
    ("identifier", re.compile(r"\b[A-Z][A-Z0-9]{1,15}-\d{1,10}[A-Za-z0-9-]{0,16}\b"
                              r"|\b[a-z][a-z0-9]{0,31}_[a-z0-9_]{1,48}\b"
                              r"|\b[a-z]{1,32}[A-Z][A-Za-z0-9]{1,48}\b|\b\w{1,64}\(\)|\bv?\d{1,6}\.\d{1,6}\.\d{1,6}\b"),
     "regex: code-like identifier"),
    ("number", re.compile(r"(?<![\w.,])[$€£¥]?[-−]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?"
                          r"(?:\s?%)?(?![\w])"), "regex: numeral"),
]
_UNITS = {"%", "kg", "g", "mg", "ug", "km", "m", "cm", "mm", "nm", "s", "ms", "min", "h", "hr", "hrs",
          "hours", "hour", "days", "day", "weeks", "months", "years", "year", "ml", "l", "hz", "khz",
          "mhz", "ghz", "kb", "mb", "gb", "tb", "kw", "w", "v", "a", "c", "k", "mol", "points", "point",
          "percent", "words", "pages", "usd", "eur", "gbp", "kwh", "db", "°c", "°f", "mmhg"}
_STOP = {"of", "the", "a", "an", "in", "on", "for", "to", "and", "or", "per", "at", "by", "with", "from"}
_TRAIL = ".,;:)]}>'\""
ITEM_LIMITATION = ("Conservative regular expressions: unusual citation styles, multi-line equations, "
                   "spelled-out numbers and non-English formats may be missed or misclassified.")


def _clean_span(category, text, start, end):
    if category in ("url", "doi", "technical_expression", "equation"):  # D-06: drop sentence-final punctuation
        while text and text[-1] in _TRAIL and not (text[-1] == ")" and text.count("(") >= text.count(")")):
            text, end = text[:-1], end - 1
    return text, start, end


def _normalize_item(category, text):
    if category == "number":
        return text.replace(",", "").replace("−", "-").replace(" ", "")
    return " ".join(text.split())


def _number_context(text, end):
    tail = text[end:end + 60]
    stop = re.search(r"[.;:!?,)\]](?:\s|$)", tail)  # defect fix D-02: stay inside the clause
    if stop:
        tail = tail[:stop.start()]
    tokens = re.findall(r"[^\s.,;:()\[\]]+", tail)
    unit, role = None, None
    for tok in tokens[:4]:
        low = tok.lower()
        if unit is None and role is None and low in _UNITS:
            unit = low
            continue
        if low in _STOP:
            continue
        if re.fullmatch(r"[^\W\d_][\w'-]*", low):
            role = low
        break
    return unit, role


def find_items(text, sentences):
    occupied = []
    items = []
    for category, pattern, method in _ITEM_PATTERNS:
        for m in pattern.finditer(text):
            s, e = m.start(), m.end()
            span, s, e = _clean_span(category, m.group(0), s, e)
            if not span.strip() or any(s < oe and os_ < e for os_, oe in occupied):
                continue
            occupied.append((s, e))
            item = {"category": category, "text": span, "normalized": _normalize_item(category, span),
                    "start": s, "end": e, "sentence_index": sentence_of(sentences, s), "method": method}
            if category == "number":
                item["unit"], item["role_word"] = _number_context(text, e)
            items.append(item)
    items.sort(key=lambda it: it["start"])
    for k, it in enumerate(items):
        it["id"] = "I%03d" % (k + 1)
    return items


def _cue(pattern, form):
    return re.compile(pattern, re.IGNORECASE), form


_CUES = {
    "negation": [
        _cue(r"\b\w+n[’']t\b", "not"), _cue(r"\bnot\b", "not"), _cue(r"\bcannot\b", "not"),
        _cue(r"\bfail(?:s|ed|ing)?\s+to\b", "not"), _cue(r"\black(?:s|ed|ing)?\b", "not"),
        _cue(r"\bnon-?significant\b|\binsignificant\b", "not"),
        _cue(r"\bno\b(?!\.\s*\d)", "no"), _cue(r"\bnone\b|\bnothing\b|\bnobody\b|\bno one\b", "none"),
        _cue(r"\bnever\b", "never"), _cue(r"\bneither\b|\bnor\b", "neither"), _cue(r"\bwithout\b", "without"),
        _cue(r"\babsence of\b", "absence"),
    ],
    "hedge": [_cue(r"\b(?:may|might|could|possibly|perhaps|probably|likely|unlikely|potentially|plausibly|"
                   r"tentative(?:ly)?|preliminary|roughly|approximately|seem(?:s|ed)?|appear(?:s|ed)?|"
                   r"suggest(?:s|ed|ing)?|indicat(?:e|es|ed|ing)|tend(?:s|ed)? to|is consistent with|"
                   r"to some extent)\b", "hedge")],
    "certainty": [_cue(r"\b(?:clearly|prov(?:e|es|ed|en)|demonstrat(?:e|es|ed)|establish(?:es|ed)?|"
                       r"confirm(?:s|ed)?|definitely|certainly|undoubtedly|conclusively|show(?:s|ed|n)?)\b",
                       "certainty")],
    "condition": [_cue(r"\bonly if\b|\bonly when\b|\bif and only if\b", "only_if"), _cue(r"\bunless\b", "unless"),
                  _cue(r"\b(?:provided that|as long as|on condition that|assuming that)\b", "provided"),
                  _cue(r"\bif\b", "if"), _cue(r"\bwhen\b", "when")],
    "causal": [_cue(r"\b(?:caus(?:e|es|ed|ing)|lead(?:s)? to|led to|result(?:s|ed)? in|due to|because|"
                    r"therefore|consequently|effect of|affect(?:s|ed)|reduc(?:e|es|ed)|increas(?:e|es|ed)|"
                    r"improv(?:e|es|ed)|lower(?:s|ed)|rais(?:e|es|ed)|driv(?:e|es)|drove|produc(?:e|es|ed)|"
                    r"responsible for)\b", "causal")],
    "association": [_cue(r"\b(?:associated with|association|correlat\w*|linked (?:to|with)|related to|"
                         r"relationship between|co-occur\w*|predict(?:s|ed|or|ors)?)\b", "association")],
    "quantifier": [_cue(r"\b(?:all|every|each|most|many|some|several|few|majority|minority|half|any|"
                        r"always|often|sometimes|rarely|usually|seldom)\b", "q")],
    "qualifier": [_cue(r"\b(?:only|partly|partially|largely|mainly|primarily|in part|slightly|at least|"
                       r"up to|at most|except|in some cases|under certain conditions|among)\b", "qual")],
    "equivalence": [_cue(r"\b(?:equivalent|no difference|did not differ|does not differ|same as|identical|"
                         r"comparable|equally effective|no effect)\b", "equivalence")],
}
_NONSIG = re.compile(r"\bnot (?:statistically )?significant\b|\bnon-?significant\b|"
                     r"\bp\s*[=>≥]\s*0?\.(?:0[5-9]|[1-9])", re.IGNORECASE)
_DIRECTIONAL = re.compile(r"\b(?:than|outperform\w*|exceed\w*|surpass\w*|preced\w*|caus\w*|led to|"
                          r"lead to|before|after|over)\b", re.IGNORECASE)


def find_cues(text, sentences):
    cues = []
    for cls, patterns in _CUES.items():
        taken = []
        for pattern, form in patterns:
            for m in pattern.finditer(text):
                if any(m.start() < e and s < m.end() for s, e in taken):
                    continue
                taken.append((m.start(), m.end()))
                f = m.group(0).lower() if form in ("q", "qual", "hedge", "certainty", "causal") else form
                cues.append({"class": cls, "form": " ".join(f.split()), "text": m.group(0), "start": m.start(),
                             "end": m.end(), "sentence_index": sentence_of(sentences, m.start())})
    cues.sort(key=lambda c: (c["start"], c["class"]))
    return cues


_CLAIM_STOP = {"that", "this", "these", "those", "with", "from", "into", "their", "there", "which", "would",
               "could", "should", "will", "have", "been", "being", "were", "also", "than", "then", "only",
               "about", "they", "them", "what", "when", "where", "does", "more", "most", "such", "some"}
_CLAIM_NUM = re.compile(r"\d[\d,]*(?:\.\d+)?")


def dropped_claims(original, revised, limit=40):
    """Sentences of the original that carry a negation, condition, limiting qualifier or number and whose
    content is no longer in the revision: fewer than half of their content words survive, or a number is
    missing. A reading aid for cuts and rewrites, not proof that meaning is kept."""
    on, rn = normalize_newlines(original), normalize_newlines(revised)
    osent, rsent = split_sentences(on), split_sentences(rn)

    def words(t):
        return {w for w in re.findall(r"[a-z]+", t.lower()) if len(w) > 3 and w not in _CLAIM_STOP}

    def limits(t):
        """Negation and limiting cues of a text, as a set of tags."""
        tags = set()
        t = re.sub(r"\bnot only\b", "", t, flags=re.IGNORECASE)  # an empty contrast, not a negation
        for c in find_cues(t, split_sentences(t)):
            if c["class"] == "negation":
                tags.add("negation")
            elif c["form"] in ("only_if", "unless") or c["form"] in ("only", "except", "partly", "mainly", "largely"):
                tags.add("limit")
        return tags

    # windows: each revised sentence and each adjacent pair (sentences are often merged or split)
    windows = [s["text"] for s in rsent] + [rsent[i]["text"] + " " + rsent[i + 1]["text"]
                                            for i in range(len(rsent) - 1)]
    wwords = [words(t) for t in windows]
    wnums = [set(x.replace(",", "") for x in _CLAIM_NUM.findall(t)) for t in windows]
    out = []
    for s in osent:
        text = s["text"]
        if text.lstrip().startswith(("#", "|")):
            continue
        nums = [x.replace(",", "") for x in _CLAIM_NUM.findall(text)]
        kinds = limits(text)
        if nums:
            kinds.add("number")
        if not kinds:
            continue
        ow = words(text)
        if not ow or not windows:
            continue
        scores = [len(ow & w) / len(ow) for w in wwords]
        best = max(range(len(windows)), key=lambda i: (scores[i], -len(windows[i])))
        cover = scores[best]
        reasons = []
        if cover < 0.5:
            reasons.append("sentence not found")
        else:
            lost = (kinds - {"number"}) - limits(windows[best])
            reasons += ["%s lost" % k for k in sorted(lost)]
            missing = [n for n in nums if n not in wnums[best] and n not in
                       set(x.replace(",", "") for x in _CLAIM_NUM.findall(rn))]
            reasons += ["number %s missing" % n for n in missing]
        if reasons:
            out.append({"sentence": text, "kinds": sorted(kinds), "content_kept": round(cover, 2),
                        "reasons": reasons, "closest_revised": windows[best] if cover >= 0.5 else None})
    return {"status": "DROPPED_CLAIMS" if out else "NO_DROPPED_CLAIMS", "count": len(out),
            "items": out[:limit], "note": "Put each back in a shorter form or report it as [Dropped]; "
            "content words reused elsewhere can hide a dropped claim, so this list is not complete."}


def build_inventory(text):
    norm = normalize_newlines(text)
    sentences = split_sentences(norm)
    items = find_items(norm, sentences)
    cues = find_cues(norm, sentences)
    return norm, sentences, items, cues


# ------------------------------------------------------------------------- compare

_TOKEN = re.compile(r"[^\W_]+(?:['’][^\W_]+)?", re.UNICODE)
_LITERAL_CATEGORIES = ("code", "url", "email", "doi", "quotation", "citation", "statistic",
                       "technical_expression", "equation", "identifier", "number")


def _tokens(s):
    return [t.lower() for t in _TOKEN.findall(s)]


def _similarity(a, b):
    """Max of order-sensitive ratio and order-free Dice overlap (defect fix D-03: voice changes reorder words)."""
    if not a and not b:
        return 1.0
    seq = difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()
    dice = 2.0 * sum((Counter(a) & Counter(b)).values()) / (len(a) + len(b))
    return max(seq, dice)


def align_sentences(orig, rev, window=None):
    """Align each original sentence to the best revised sentence or adjacent pair.
    Returns list of dicts with match indices, score, and ambiguity."""
    rtoks = [_tokens(s["text"]) for s in rev]
    out = []
    for o in orig:
        otok = _tokens(o["text"])
        cands = []
        lo, hi = 0, len(rev)
        if window is not None:
            lo, hi = max(0, o["index"] - window), min(len(rev), o["index"] + window + 1)
        for j in range(lo, hi):
            single = _similarity(otok, rtoks[j])
            cands.append(((j,), single))
            if j + 1 < hi:
                merged = _similarity(otok, rtoks[j] + rtoks[j + 1])
                # D-04: a merge must beat both single sentences clearly, or it absorbs moved content.
                if merged >= max(single, _similarity(otok, rtoks[j + 1])) + 0.1:
                    cands.append(((j, j + 1), merged))
        cands.sort(key=lambda c: -c[1])
        best = cands[0] if cands else ((), 0.0)
        second = cands[1][1] if len(cands) > 1 else 0.0
        ambiguous = best[1] < 0.5 or (best[1] < 0.9 and second >= 0.5 and best[1] - second < 0.05
                                      and not set(best[0]) & set(cands[1][0]))
        # D-05: weak matches are still compared for cues, but do not count as confident alignment.
        out.append({"original": o["index"], "revised": list(best[0]), "score": round(best[1], 3),
                    "ambiguous": bool(ambiguous), "confident": best[1] >= 0.5})
    return out


def _cues_in(cues, idxs):
    by = {}
    for c in cues:
        if c["sentence_index"] in idxs:
            by.setdefault(c["class"], []).append(c["form"])
    return by


def _items_in(items, idxs, category=None):
    return [it for it in items if it["sentence_index"] in idxs and (category is None or it["category"] == category)]


def _side_flips(otext, rtext):
    om, rm = _DIRECTIONAL.search(otext), _DIRECTIONAL.search(rtext)
    if not om or not rm:
        return []
    ignore = _STOP | {"was", "were", "is", "are", "be", "been", "by", "than", "that", "this"}

    def keep(t):  # defect fix D-01: single capital letters are entity labels ("method A")
        return (len(t) > 2 and t.lower() not in ignore) or (len(t) == 1 and t.isupper())

    def sides(text, pos):
        left = [t.lower() for t in _TOKEN.findall(text[:pos]) if keep(t)]
        right = [t.lower() for t in _TOKEN.findall(text[pos:]) if keep(t)]
        return left, right
    ol, orr = sides(otext, om.start())
    rl, rr = sides(rtext, rm.start())
    to_right = [w for w in ol if w in rr and w not in rl and w not in orr]
    to_left = [w for w in orr if w in rl and w not in rr and w not in ol]
    return sorted(set(to_right)) + sorted(set(to_left)) if to_right and to_left else []


class Findings:
    def __init__(self, authorized):
        self.items = []
        self.authorized = authorized

    def add(self, kind, code, category, message, orig=None, rev=None, score=None, values=None, literal=False):
        values = values or {}
        auth = any(v in self.authorized for v in values.values() if isinstance(v, str))
        self.items.append({"id": "F%03d" % (len(self.items) + 1), "kind": kind, "code": code,
                           "category": category, "literal": literal, "authorized": auth, "message": message,
                           "original_sentence": orig, "revised_sentence": rev, "alignment_score": score,
                           "values": values})


def compare_texts(original, revised, authorized=()):
    ot, osent, oitems, ocues = build_inventory(original)
    rt, rsent, ritems, rcues = build_inventory(revised)
    f = Findings(set(authorized))
    window = 15 if len(osent) * len(rsent) > 40000 else None
    alignment = align_sentences(osent, rsent, window)

    # 1. literal multiset comparison of protected items (document level)
    for cat in _LITERAL_CATEGORIES:
        oc = Counter(it["normalized"] for it in oitems if it["category"] == cat)
        rc = Counter(it["normalized"] for it in ritems if it["category"] == cat)
        missing = list((oc - rc).elements())
        added = list((rc - oc).elements())
        paired = min(len(missing), len(added)) if cat in ("number", "citation", "identifier", "statistic") else 0
        for k in range(paired):
            f.add("DETECTED_CHANGE", "%s_CHANGED" % cat.upper(), cat,
                  "Protected %s changed from '%s' to '%s'." % (cat, missing[k], added[k]),
                  values={"original": missing[k], "revised": added[k]}, literal=True)
        for v in missing[paired:]:
            f.add("DETECTED_CHANGE", "MISSING_ITEM", cat, "Protected %s '%s' is missing from the revision." % (cat, v),
                  values={"original": v}, literal=True)
        for v in added[paired:]:
            f.add("DETECTED_CHANGE", "ADDED_ITEM", cat, "New %s '%s' appears in the revision." % (cat, v),
                  values={"revised": v}, literal=True)

    # 2. per aligned sentence pair
    rev_to_orig = {}
    for a in alignment:
        for j in (a["revised"] if a["confident"] else []):
            rev_to_orig.setdefault(j, set()).add(a["original"])
        o = osent[a["original"]]
        rtext = " ".join(rsent[j]["text"] for j in a["revised"])
        if a["ambiguous"]:
            f.add("POTENTIAL_CHANGE", "ALIGNMENT_UNCERTAIN", "alignment",
                  "Original sentence could not be aligned confidently; review it manually.",
                  o["text"], rtext or None, a["score"])
        if not a["revised"]:
            continue
        oc = _cues_in(ocues, {a["original"]})
        rc = _cues_in(rcues, set(a["revised"]))
        _compare_cues(f, oc, rc, o["text"], rtext, a["score"])
        onums = _items_in(oitems, {a["original"]}, "number")
        rnums = _items_in(ritems, set(a["revised"]), "number")
        _compare_numbers(f, onums, rnums, o["text"], rtext, a["score"])
        if a["confident"] and not a["ambiguous"] and len(a["revised"]) == 1:
            _compare_change_bases(f, o, rsent[a["revised"][0]], onums, rnums, a["score"])
            _compare_direct_roles(f, o["text"], rtext, a["score"])
            if oc.get("negation") == rc.get("negation") == ["not"]:
                _compare_reported_negation(f, o["text"], rtext, a["score"])
        flips = _side_flips(o["text"], rtext)
        if flips:
            f.add("POTENTIAL_CHANGE", "ORDER_REVERSED", "relation",
                  "Words moved across a directional/comparative cue; subject and object may be reversed.",
                  o["text"], rtext, a["score"], {"moved_words": ", ".join(flips)})

    # 3. citation position
    for it in ritems:
        if it["category"] != "citation":
            continue
        orig_pos = {x["sentence_index"] for x in oitems if x["category"] == "citation"
                    and x["normalized"] == it["normalized"]}
        if orig_pos and it["sentence_index"] is not None:
            mapped = rev_to_orig.get(it["sentence_index"], set())
            if mapped and not (mapped & orig_pos):
                f.add("POTENTIAL_CHANGE", "CITATION_MOVED", "citation",
                      "Citation '%s' now sits in a sentence aligned to different original content." % it["text"],
                      None, rsent[it["sentence_index"]]["text"], None, {"citation": it["normalized"]})

    # 4. unaligned revised sentences
    for s in rsent:
        if s["index"] not in rev_to_orig:
            f.add("POTENTIAL_CHANGE", "UNALIGNED_REVISED_SENTENCE", "alignment",
                  "Revised sentence has no aligned original sentence (added or heavily rewritten content).",
                  None, s["text"])

    active = [x for x in f.items if not x["authorized"]]
    if any(x["literal"] for x in active):
        status = "DETERMINISTIC_LITERAL_FAILURE"
    elif active:
        status = "SEMANTIC_RISK_FLAG"
    else:
        status = "NO_FLAG_DETECTED"
    return {
        "status": status,
        "semantic_equivalence_established": False,
        "notice": NO_EQUIVALENCE_NOTICE,
        "summary": {"findings": len(f.items), "active": len(active),
                    "detected_change": sum(1 for x in active if x["kind"] == "DETECTED_CHANGE"),
                    "potential_change": sum(1 for x in active if x["kind"] == "POTENTIAL_CHANGE"),
                    "authorized": len(f.items) - len(active)},
        "findings": f.items,
        "alignment": alignment,
        "original_sha256": sha256_text(ot),
        "revised_sha256": sha256_text(rt),
        "original_sentences": len(osent),
        "revised_sentences": len(rsent),
    }


def _compare_cues(f, oc, rc, otext, rtext, score):
    on, rn = oc.get("negation", []), rc.get("negation", [])
    if len(on) != len(rn):
        f.add("DETECTED_CHANGE", "NEGATION_COUNT_CHANGED", "negation",
              "Negation cues changed from %d to %d." % (len(on), len(rn)), otext, rtext, score,
              {"original_forms": ", ".join(on), "revised_forms": ", ".join(rn)})
    elif Counter(on) != Counter(rn):
        f.add("POTENTIAL_CHANGE", "NEGATION_FORM_CHANGED", "negation",
              "Negation form changed (for example 'not' to 'no'); the scope of the negation may differ.",
              otext, rtext, score, {"original_forms": ", ".join(on), "revised_forms": ", ".join(rn)})
    oh, rh = len(oc.get("hedge", [])), len(rc.get("hedge", []))
    if rh < oh:
        f.add("POTENTIAL_CHANGE", "HEDGE_REMOVED", "uncertainty", "Uncertainty markers were removed.",
              otext, rtext, score, {"original": ", ".join(oc.get("hedge", [])), "revised": ", ".join(rc.get("hedge", []))})
    elif rh > oh:
        f.add("POTENTIAL_CHANGE", "HEDGE_ADDED", "uncertainty", "Uncertainty markers were added.",
              otext, rtext, score, {"revised": ", ".join(rc.get("hedge", []))})
    if len(rc.get("certainty", [])) > len(oc.get("certainty", [])):
        f.add("POTENTIAL_CHANGE", "CERTAINTY_INCREASED", "uncertainty", "Certainty markers were added.",
              otext, rtext, score, {"revised": ", ".join(rc.get("certainty", []))})
    ocond, rcond = oc.get("condition", []), rc.get("condition", [])
    if len(rcond) < len(ocond):
        f.add("POTENTIAL_CHANGE", "CONDITION_REMOVED", "condition", "Conditional markers were removed.",
              otext, rtext, score, {"original": ", ".join(ocond), "revised": ", ".join(rcond)})
    elif Counter(ocond) != Counter(rcond):
        f.add("POTENTIAL_CHANGE", "CONDITION_CHANGED", "condition", "Conditional markers changed form.",
              otext, rtext, score, {"original": ", ".join(ocond), "revised": ", ".join(rcond)})
    if (len(rc.get("causal", [])) > len(oc.get("causal", []))):
        code = "CAUSAL_STRENGTHENED" if oc.get("association") else "CAUSAL_ADDED"
        f.add("POTENTIAL_CHANGE", code, "causal", "Causal language was added%s." %
              (" where the original described an association" if oc.get("association") else ""),
              otext, rtext, score, {"revised": ", ".join(rc.get("causal", []))})
    if Counter(oc.get("quantifier", [])) != Counter(rc.get("quantifier", [])):
        f.add("POTENTIAL_CHANGE", "QUANTIFIER_CHANGED", "quantifier", "Quantifiers changed.",
              otext, rtext, score, {"original": ", ".join(oc.get("quantifier", [])),
                                    "revised": ", ".join(rc.get("quantifier", []))})
    missing_q = Counter(oc.get("qualifier", [])) - Counter(rc.get("qualifier", []))
    if missing_q:
        f.add("POTENTIAL_CHANGE", "QUALIFIER_REMOVED", "qualifier", "Limiting qualifiers were removed.",
              otext, rtext, score, {"removed": ", ".join(missing_q.elements())})
    if rc.get("equivalence") and not oc.get("equivalence") and _NONSIG.search(otext):
        f.add("POTENTIAL_CHANGE", "NONSIGNIFICANCE_AS_EQUIVALENCE", "statistics",
              "A non-significant result may have been restated as equivalence or no effect.",
              otext, rtext, score, {"revised": ", ".join(rc.get("equivalence", []))})


def _compare_numbers(f, onums, rnums, otext, rtext, score):
    rby = {}
    for it in rnums:
        rby.setdefault(it["normalized"], []).append(it)
    for it in onums:
        cands = rby.get(it["normalized"])
        if not cands:
            continue
        r = cands.pop(0)
        if (it.get("unit") or None) != (r.get("unit") or None):
            f.add("DETECTED_CHANGE", "UNIT_CHANGED", "number",
                  "Unit after %s changed from %s to %s." % (it["text"], it.get("unit"), r.get("unit")),
                  otext, rtext, score, {"number": it["normalized"], "original_unit": str(it.get("unit")),
                                        "revised_unit": str(r.get("unit"))}, literal=True)
        elif it.get("role_word") and r.get("role_word") and it["role_word"] != r["role_word"]:
            f.add("POTENTIAL_CHANGE", "NUMBER_ROLE_CHANGED", "number",
                  "Number %s is now attached to '%s' instead of '%s'." % (it["text"], r["role_word"], it["role_word"]),
                  otext, rtext, score, {"number": it["normalized"], "original_role": it["role_word"],
                                        "revised_role": r["role_word"]})



# Recognize a change verb immediately before "by" or "to" and the number.
_CHANGE_BASIS_PREFIX = re.compile(
    r"\b(?:fall(?:s|en)?|fell|ris(?:e|es|en)|rose|drop(?:s|ped)?|"
    r"(?:decreas|increas|declin|reduc)(?:e|es|ed)|climb(?:s|ed)?)"
    r"\s{1,8}(by|to)\s{1,8}\Z",
    re.IGNORECASE,
)


def _change_bases(sentence, numbers):
    counts = Counter(item["normalized"] for item in numbers)
    bases = {}
    for item in numbers:
        value = item["normalized"]
        if counts[value] != 1:
            continue
        start = item["start"] - sentence["start"]
        prefix = sentence["text"][max(0, start - 48):start]
        match = _CHANGE_BASIS_PREFIX.search(prefix)
        if match:
            bases[value] = (match.group(1).lower(), item.get("unit"))
    return bases


def _compare_change_bases(f, original, revised, onums, rnums, score):
    before = _change_bases(original, onums)
    after = _change_bases(revised, rnums)
    for value, (old_basis, old_unit) in before.items():
        if value not in after:
            continue
        new_basis, new_unit = after[value]
        if old_unit == new_unit and old_basis != new_basis:
            f.add("POTENTIAL_CHANGE", "QUANTITY_CHANGE_BASIS", "number",
                  f"Check {value}: 'by' gives the amount of change and 'to' gives the final value.",
                  original["text"], revised["text"], score,
                  {"number": value, "original_basis": old_basis, "revised_basis": new_basis})



# Direct past-tense reports with one explicit "that" clause.
_REPORTING_PAST = {
    "confirm": "confirmed", "establish": "established", "show": "showed",
    "find": "found", "conclude": "concluded", "demonstrate": "demonstrated",
    "determine": "determined", "verify": "verified", "report": "reported",
}


def _reported_negation(text):
    """Return a comparison key and the clause negated by a simple 'not'."""
    words = _tokens(text.replace("’", "'"))
    if words.count("that") != 1:
        return None
    split = words.index("that")
    head, claim = words[:split], words[split + 1:]
    if not head or not claim:
        return None
    verb = head[-1]
    if head[-3:-1] == ["did", "not"] and len(head) > 3 and verb in _REPORTING_PAST:
        return (head[:-3] + [_REPORTING_PAST[verb]], claim), "reporting clause"
    if head[-2:-1] == ["didn't"] and len(head) > 2 and verb in _REPORTING_PAST:
        return (head[:-2] + [_REPORTING_PAST[verb]], claim), "reporting clause"
    if len(head) < 2 or verb not in _REPORTING_PAST.values() or claim.count("not") != 1:
        return None
    pos = claim.index("not")
    if (pos < 2 or pos + 1 == len(claim) or claim[pos - 1] not in {"was", "were", "is", "are"}
            or claim[pos + 1] in {"only", "just", "merely"}):
        return None
    return (head, claim[:pos] + claim[pos + 1:]), "reported claim"


def _compare_reported_negation(f, original, revised, score):
    before = _reported_negation(original)
    after = _reported_negation(revised)
    if before and after and before[0] == after[0] and before[1] != after[1]:
        f.add("POTENTIAL_CHANGE", "REPORTED_NEGATION_SCOPE_CHANGED", "negation",
              "Negation moved between the reporting verb and the reported claim. Check which statement is denied.",
              original, revised, score, {"original_scope": before[1], "revised_scope": after[1]})



# A direct clause with two single-word participants and an asymmetric verb.
_PARTICIPANT = r"(?:the\s{{1,8}})?(?P<{}>[^\W\d_][\w'’-]{{0,39}})"
_DIRECT_ROLE_CLAUSE = re.compile(
    _PARTICIPANT.format("subject")
    + r"\s{1,8}(?P<verb>notified|informed|warned|advised|interviewed|trained|supervised|evaluated|briefed)"
    + r"\s{1,8}" + _PARTICIPANT.format("object") + r"[.!?]?\Z",
    re.IGNORECASE,
)


def _compare_direct_roles(f, original, revised, score):
    before = _DIRECT_ROLE_CLAUSE.fullmatch(original)
    after = _DIRECT_ROLE_CLAUSE.fullmatch(revised)
    if not before or not after:
        return
    subject, verb, recipient = (x.casefold() for x in before.groups())
    other_subject, other_verb, other_recipient = (x.casefold() for x in after.groups())
    if subject != recipient and (other_subject, other_verb, other_recipient) == (recipient, verb, subject):
        f.add("POTENTIAL_CHANGE", "PARTICIPANT_ROLES_SWAPPED", "relation",
              "The two participants exchanged subject and object roles. Check who did what.",
              original, revised, score, {"original_subject": subject, "revised_subject": other_subject,
                                         "verb": verb})


# ----------------------------------------------------------------------------- CLI

class _Parser(argparse.ArgumentParser):
    def error(self, message):
        raise UsageError(message)


def _positive_int(v):
    try:
        n = int(v)
    except ValueError:
        raise argparse.ArgumentTypeError("must be an integer")
    if n < 0:
        raise argparse.ArgumentTypeError("must be >= 0")
    return n


def _exclusions(v):
    kinds = [k.strip() for k in v.split(",") if k.strip()]
    bad = [k for k in kinds if k not in EXCLUSION_KINDS]
    if bad:
        raise argparse.ArgumentTypeError("unknown exclusion(s): %s" % ", ".join(bad))
    return kinds


def build_parser():
    p = _Parser(prog="mdh_text.py", description="MdH deterministic verification helper (JSON output).")
    p.add_argument("--version", action="version", version="%s %s" % (TOOL, VERSION))
    sub = p.add_subparsers(dest="command")

    def add_common_count(sp):
        sp.add_argument("--file", "-f", help="UTF-8 text file (default: stdin)")
        sp.add_argument("--convention", choices=CONVENTIONS, default="word2019_approx")
        sp.add_argument("--exclude", type=_exclusions, action="extend", default=[],
                        help="comma list, repeatable: " + ",".join(EXCLUSION_KINDS))
        sp.add_argument("--section", action="append", default=[], help="count only this Markdown section (repeatable)")
        sp.add_argument("--strip-markdown", action="store_true")
        sp.add_argument("--all", action="store_true", help="also report every convention")
        sp.add_argument("--max-bytes", type=_positive_int, default=DEFAULT_MAX_BYTES)
        sp.add_argument("--original", help="the input file: also list its negation, condition, qualifier "
                                           "and number sentences that this text no longer contains")

    add_common_count(sub.add_parser("count", help="count words"))
    b = sub.add_parser("budget", help="check a word constraint")
    add_common_count(b)
    b.add_argument("--type", required=True, choices=("exact", "max", "min", "range", "approx"))
    b.add_argument("--target", type=_positive_int)
    b.add_argument("--min", dest="lo", type=_positive_int)
    b.add_argument("--max", dest="hi", type=_positive_int)
    b.add_argument("--tolerance-pct", type=float, default=10.0)
    inv = sub.add_parser("inventory", help="list protected items and meaning cues")
    inv.add_argument("--file", "-f")
    inv.add_argument("--max-bytes", type=_positive_int, default=DEFAULT_MAX_BYTES)
    c = sub.add_parser("compare", help="compare original and revised text")
    c.add_argument("--original", required=True, help="file or '-' for stdin")
    c.add_argument("--revised", required=True, help="file or '-' for stdin (only one side may use stdin)")
    c.add_argument("--authorized", help="JSON file: {\"authorized\": [strings allowed to change]}")
    c.add_argument("--max-bytes", type=_positive_int, default=DEFAULT_MAX_BYTES)
    st = sub.add_parser("style", help="measure writing style for a voice profile")
    st.add_argument("--file", "-f", action="append", required=True, help="sample file (repeatable)")
    st.add_argument("--max-bytes", type=_positive_int, default=DEFAULT_MAX_BYTES)
    st.add_argument("--compare", help="draft file to compare with the sample's style (voice match, not a detector)")
    hb = sub.add_parser("habits", help="list the writing habits of natural-writing-patterns.md (not a detector)")
    hb.add_argument("--file", "-f", help="UTF-8 text, Markdown or .docx file (default: stdin)")
    hb.add_argument("--max-bytes", type=_positive_int, default=DEFAULT_MAX_BYTES)
    dx = sub.add_parser("docx", help="write the final text (Markdown-like) to a new .docx file")
    dx.add_argument("--file", "-f", required=True, help="UTF-8 text or Markdown file with the final text")
    dx.add_argument("--out", required=True, help="new .docx path (its folder must exist)")
    dx.add_argument("--overwrite", action="store_true", help="allow replacing an existing file")
    dx.add_argument("--max-bytes", type=_positive_int, default=DEFAULT_MAX_BYTES)
    cl = sub.add_parser("clean", help="remove hidden and stray characters (text hygiene)")
    cl.add_argument("--file", "-f", required=True, help="UTF-8 text or Markdown file")
    cl.add_argument("--out", help="new file for the cleaned text (its folder must exist); omit to only report")
    cl.add_argument("--overwrite", action="store_true", help="allow replacing an existing --out file")
    cl.add_argument("--keep-spaces", action="store_true", help="do not turn odd spaces into normal spaces")
    cl.add_argument("--keep-lookalikes", action="store_true", help="do not replace look-alike letters")
    cl.add_argument("--max-bytes", type=_positive_int, default=DEFAULT_MAX_BYTES)
    sc = sub.add_parser("score", help="pre-edit check: habit density and how strongly to edit (not a detector)")
    sc.add_argument("--file", "-f", help="UTF-8 text, Markdown or .docx file (default: stdin)")
    sc.add_argument("--max-bytes", type=_positive_int, default=DEFAULT_MAX_BYTES)
    rf = sub.add_parser("refs", help="match in-text citations to the reference list (offline)")
    rf.add_argument("--file", "-f", help="UTF-8 text, Markdown or .docx file (default: stdin)")
    rf.add_argument("--max-bytes", type=_positive_int, default=DEFAULT_MAX_BYTES)
    ov = sub.add_parser("overlap", help="list unquoted runs copied word for word from source files (offline)")
    ov.add_argument("--file", "-f", required=True, help="the essay or text to check (UTF-8, Markdown or .docx)")
    ov.add_argument("--source", "-s", action="append", required=True, help="source text file (repeatable)")
    ov.add_argument("--min-words", type=_positive_int, default=8, help="shortest run to report (default 8)")
    ov.add_argument("--max-bytes", type=_positive_int, default=DEFAULT_MAX_BYTES)
    return p


_REF_HEAD = re.compile(r"^\s*#*\s*(references|reference list|list of references|bibliography|works cited|sources)\s*:?\s*$",
                       re.I | re.M)


def find_overlaps(text, sources, min_words=8):
    """Maximal runs of at least min_words words that appear word for word in a source, ignoring text inside
    quotation marks and the reference list. Case and punctuation are ignored; digits count as words."""
    m = _REF_HEAD.search(text)
    body = text[:m.start()] if m else text
    body = re.sub(r"[\"“][^\"”\n]*[\"”]", " ", body)
    words = re.findall(r"[a-z0-9]+", body.lower())
    src = " " + " ".join(" ".join(re.findall(r"[a-z0-9]+", s.lower())) for s in sources) + " "
    hits, i = [], 0
    while i <= len(words) - min_words:
        if (" " + " ".join(words[i:i + min_words]) + " ") in src:
            j = i + min_words
            while j < len(words) and (" " + " ".join(words[i:j + 1]) + " ") in src:
                j += 1
            hits.append({"words": j - i, "text": " ".join(words[i:j])})
            i = j
        else:
            i += 1
    return {"status": "OVERLAP_FOUND" if hits else "OVERLAP_NONE", "min_words": min_words,
            "copied_runs": len(hits), "copied_words": sum(h["words"] for h in hits), "runs": hits,
            "note": "Rewrite each run in your own words or put it in quotation marks with a citation."}


_LINKERS = ("however", "moreover", "furthermore", "additionally", "therefore", "consequently", "thus",
            "in addition", "in conclusion", "overall", "firstly", "secondly", "thirdly", "finally",
            "for example", "for instance", "in contrast", "similarly", "also", "but", "and", "so")
_S_CONTRACTIONS = {"it's", "that's", "there's", "here's", "what's", "who's", "he's", "she's", "let's",
                   "where's", "how's"}


def _is_contraction(w):
    """True for real contractions; possessives such as "AI's" are not counted."""
    return bool(re.search(r"(n't|'re|'ve|'ll|'m|'d)$", w)) or w in _S_CONTRACTIONS


_BRIT_WORDS = {"colour", "behaviour", "centre", "metre", "analyse", "organisation", "favour", "labour",
               "programme", "defence", "licence", "travelled", "modelling", "catalogue", "realise"}
_AMER_WORDS = {"color", "behavior", "center", "meter", "analyze", "organization", "favor", "labor",
               "program", "defense", "license", "traveled", "modeling", "catalog", "realize"}


def measure_style(texts):
    """Descriptive style statistics for a voice profile (no judgement)."""
    sents, paras, words = [], [], []
    for t in texts:
        t = normalize_newlines(t)
        paras += [p for p in re.split(r"\n\s*\n", t) if p.strip() and not p.lstrip().startswith("#")]
        for s in split_sentences(t):
            st = (s.get("text") if isinstance(s, dict) else str(s)).strip()
            if st and not st.startswith("#"):
                sents.append(st)
        words += re.findall(r"[A-Za-z’']+", t)
    lens = [len(s.split()) for s in sents]
    n = len(lens) or 1
    mean = sum(lens) / n
    sd = math.sqrt(sum((x - mean) ** 2 for x in lens) / n) if lens else 0.0
    low = [w.lower().replace("’", "'") for w in words]
    nw = len(low) or 1
    starts = Counter()
    for s in sents:
        head = s.lower()
        for lk in _LINKERS:
            if head.startswith(lk + " ") or head.startswith(lk + ","):
                starts[lk] += 1
                break
    brit = sum(1 for w in low if w in _BRIT_WORDS)
    amer = sum(1 for w in low if w in _AMER_WORDS)
    joined = "\n".join(texts)
    return {
        "sentences": len(lens), "words": len(low), "paragraphs": len(paras),
        "sentence_length": {"mean": round(mean, 1), "sd": round(sd, 1),
                            "min": min(lens) if lens else 0, "max": max(lens) if lens else 0,
                            "share_under_12": round(sum(1 for x in lens if x < 12) / n, 2),
                            "share_over_25": round(sum(1 for x in lens if x > 25) / n, 2)},
        "words_per_paragraph": round(len(low) / (len(paras) or 1), 1),
        "linker_starts": {"share_of_sentences": round(sum(starts.values()) / n, 2),
                          "most_used": [k for k, _ in starts.most_common(5)]},
        "contractions_per_1000_words": round(1000 * sum(1 for w in low if _is_contraction(w)) / nw, 1),
        "first_person_per_1000_words": round(1000 * sum(1 for w in low if w in ("i", "me", "my", "we", "our", "us"))
                                             / nw, 1),
        "spelling_markers": {"british": brit, "american": amer,
                             "variety": "British" if brit > amer else ("American" if amer > brit else "unclear")},
        "punctuation_per_1000_words": {
            "semicolons": round(1000 * joined.count(";") / nw, 1),
            "colons": round(1000 * joined.count(":") / nw, 1),
            "em_dashes": round(1000 * joined.count("—") / nw, 1),
            "en_dashes": round(1000 * joined.count("–") / nw, 1),
            "questions": round(1000 * joined.count("?") / nw, 1),
            "parentheses": round(1000 * joined.count("(") / nw, 1)},
        "oxford_comma": {"with": len(re.findall(r",\s+(?:and|or)\s", joined)),
                         "lists_seen": len(re.findall(r"\b\w+,\s+\w+(?:,)?\s+(?:and|or)\s", joined))},
    }


# --------------------------------------------------------------------------- habits
# Mechanical scan for the habits in references/natural-writing-patterns.md (pattern numbers in "pattern").
# A style check for the writer's final pass: it is not an AI detector and gives no quality or detector score.
_WORD_RX = r"(?<![\w-])%s(?![\w-])"


def _words(*forms):
    return re.compile("|".join(_WORD_RX % f for f in forms), re.I)


_HABIT_RULES = [
    # (pattern no., name, strength, compiled regex)
    (1, "empty contrast", "strong", re.compile(
        r"\b(?:is|are|was|were|'s|’s) not (?:just|only|merely|simply)\b|"
        r"\bnot only\b[^.!?\n]{0,120}?\bbut(?: also)?\b|\bnot just\b[^.!?\n]{0,80}?\bbut\b", re.I)),
    (2, "one-line closer", "strong", re.compile(
        r"\blet that sink in\b|\bthat is the real win\b|\bthe message was clear\b|\band that'?s the point\b", re.I)),
    (3, "saying that sounds deep", "strong", re.compile(
        r"\bat its core\b|\bthe real question is\b|\bwhat really matters\b", re.I)),
    (4, "run-up before the point", "strong", re.compile(
        r"\blet'?s (?:dive|delve) in(?:to)?\b|\bhere'?s what you need to know\b|\bhere'?s the thing\b|"
        r"\bwithout further ado\b|\bthe answer is simple\b|\b(?:so )?why does (?:this|that|it) matter\?", re.I)),
    (11, "stacked hedges", "weak", re.compile(
        r"\b(?:could|may|might) (?:potentially|possibly|perhaps)\b|\bpotentially (?:could|may|might)\b", re.I)),
    (13, "overused word", "strong in groups", _words(
        "delve[sd]?", "delving", "tapestry", "landscapes?", "pivotal", "crucial", "robust", "seamless(?:ly)?",
        "showcas(?:e|es|ed|ing)", "underscor(?:e|es|ed|ing)", "highlight(?:s|ed|ing)", "testament", "intricate",
        "meticulous(?:ly)?", "vibrant", "enhanc(?:e|es|ed|ing)", "foster(?:s|ed|ing)?", "leverag(?:e|es|ed|ing)",
        "garner(?:s|ed|ing)?", "interplay", "realm", "navigat(?:e|es|ing)", "boasts?", "transformative",
        "cutting-edge", "game-chang(?:er|ing)", "state-of-the-art", "revolutioni[sz](?:e|es|ed|ing)",
        "unlock(?:s|ed|ing)?", "elevat(?:e|es|ing)", "empower(?:s|ed|ing)?")),
    (14, "inflated significance", "strong", re.compile(
        r"\b(?:pivotal|defining|watershed) moment\b|\bplays? an? (?:key|crucial|vital|pivotal|important) role\b|"
        r"\bsetting the stage\b|\blasting legacy\b|\bthe future (?:looks|is) bright\b|\bcontinues? to thrive\b|"
        r"\b(?:stands as|is) a testament\b|\bindelible mark\b|\ba beacon of\b|"
        r"\b(?:undoubtedly|undeniably|unquestionably|without a doubt)\b", re.I)),
    (16, "shallow -ing rider", "weak", re.compile(
        r",\s+(?:highlighting|underscoring|showcasing|reflecting|emphasi[sz]ing|symboli[sz]ing|demonstrating|"
        r"illustrating|signal(?:l)?ing)\b", re.I)),
    (17, "sales language", "strong", _words(
        "nestled", "breathtaking", "rich heritage", "renowned", "groundbreaking", "must-visit", "stunning",
        "world-class", "unparalleled")),
    (18, "borrowed authority", "review", re.compile(
        r"(?<!both )(?<!these )(?<!those )(?<!the )(?<!two )(?<!our )(?<!their )"
        r"\b(?:experts|scientists|researchers|critics|many people|studies|research) "
        r"(?:argue|say|believe|agree|suggest|suggests|show|shows|has shown)\b|\bindustry reports\b", re.I)),
    (19, "avoiding simple verbs", "weak", re.compile(r"\b(?:serves|stands|functions) as\b|\bboasts\b", re.I)),
    (20, "generic opening", "strong", re.compile(
        r"\bin today[’']?s(?: [\w-]+){0,3} (?:world|landscape|society|age|era|environment|climate)\b|"
        r"\bsince the dawn of\b|\bin the modern era\b|\bin an ever-(?:changing|evolving)\b|"
        r"\bin an era (?:of|where|when)\b", re.I)),
    (21, "generic ending", "strong", re.compile(
        r"\bonly time will tell\b|\bthe future (?:looks|is) bright\b|\bthe possibilities are endless\b", re.I)),
    (25, "chatbot residue", "strong", re.compile(
        r"\bgreat question\b|\bcertainly!|\bi hope this helps\b|\blet me know if\b|\bhappy to help\b|"
        r"^\s*(?:here is|here's) (?:a|an|the|your)\b", re.I | re.M)),
    (26, "knowledge-limit talk", "strong", re.compile(
        r"\bas of my (?:last|latest) (?:update|knowledge)\b|\bknowledge cut-?off\b|\bas an ai\b", re.I)),
    (31, "filler phrase", "strong", re.compile(
        r"\bit is (?:important|worth|interesting) (?:to note|noting|to mention|mentioning)(?: that)?\b|"
        r"\bit should be noted(?: that)?\b|\bneedless to say\b|\bat the end of the day\b|"
        r"\b(?:due to|in light of) the fact that\b|\bwhen it comes to\b|\bin terms of\b|"
        r"\bit goes without saying\b|\bas (?:we all know|mentioned (?:above|earlier|before))\b", re.I)),
    (33, "informal word (fix in formal texts)", "review", re.compile(
        r"\ba lot\b|\blots of\b|\breally\b|\bquite good\b|\bgood enough\b|\bpretty (?:good|much|well|big|small)\b|"
        r"\b(?:got|get|gets|getting) (?:warm|hot|bigger|smaller|better|worse|higher|lower)\b|\bfind out\b|"
        r"\bstuff\b|\bkids\b|\bokay\b|\bvery (?:good|bad|stable|big|small|nice|important)\b", re.I)),
    (27, "writing about the document", "review", re.compile(
        r"\bthis (?:section|article|post|chapter) (?:will|aims to) (?:explore|discuss|examine|delve)\b|"
        r"\bin this (?:article|post), (?:we|i) will\b", re.I)),
]
_ITEM = r"[A-Za-z][\w'’-]*(?: [A-Za-z][\w'’-]*)?"
_TRIAD = re.compile(r"\b%s, %s,? (?:and|or) %s\b" % (_ITEM, _ITEM, _ITEM))
_TRIAD_DISGUISED = re.compile(r"\b%s and %s as well as %s\b" % (_ITEM, _ITEM, _ITEM))  # same rhythm, new words
_COMMON = {"which", "their", "there", "these", "those", "about", "would", "could", "should", "where", "while",
           "being", "other", "after", "before", "because", "between", "through", "under", "every", "until"}
_CLAUSE_SPLIT = re.compile(r"(?:^|(?<=,\swhile\s)|(?<=,\sand\s)|(?<=;\s)|(?<=,\swhereas\s)|(?<=,\sbut\s))"
                           r"[^,;]+", re.I)
_ACTOR = re.compile(r"[\W_]*([A-Za-z]{3,}(?<![su]s)(?<!is)s)\s+(?:also\s+|too\s+|often\s+|now\s+)?([a-z]{2,})\b")
_NOT_ACTOR = {"this", "its", "his", "hers", "theirs", "yes", "thus", "always", "perhaps", "sometimes", "besides",
              "nevertheless", "unless", "whereas", "was", "has", "does", "goes", "plus", "less", "these", "those",
              "towards", "afterwards", "results", "findings", "data", "means", "news", "series", "species",
              "analysis", "basis", "ours", "yours", "whose"}
_NOT_VERB = {"of", "in", "on", "at", "to", "for", "with", "from", "by", "and", "or", "the", "a", "an", "that",
             "which", "who", "whose", "as", "like", "such", "than", "into", "per", "about", "under", "over"}
_DASH = re.compile(r"—|(?<=\w) – (?=\w)|(?<=\w) -- ?(?=\w)|(?<=\w)--(?=\w)")
_CHAIN_LINKERS = ("however", "moreover", "furthermore", "additionally", "therefore", "consequently", "thus",
                  "in addition", "for this reason", "as a result", "hence", "notably", "importantly")
_FUTURE_HEDGE = re.compile(r"\b(?:may|might|could|will|is likely to|are likely to)\b[^.!?]*\b(?:in the future|"
                           r"for years to come|in the coming years|going forward|in the long run)\b", re.I)


def _blank_quotes(text):
    """Replace quoted spans with spaces (same length) so quoted phrases are not reported."""
    def blank(m):
        return m.group(0)[0] + " " * (len(m.group(0)) - 2) + m.group(0)[-1]
    text = re.sub(r"“[^”\n]{1,400}”", blank, text)
    return re.sub(r"(?<![\w])\"[^\"\n]{1,400}\"", blank, text)


def scan_habits(text):
    """Return a dict of habit findings (pattern number, name, strength, match, sentence)."""
    text = normalize_newlines(text)
    lines = text.split("\n")
    marks = apply_exclusions(lines, ("references", "code", "blockquotes", "title", "headings"))
    scan = _blank_quotes("\n".join("" if m else l for l, m in zip(lines, marks)))
    sentences = [s for s in split_sentences(scan) if s["text"].strip() and not s["text"].lstrip().startswith("#")]
    found = []

    def add(no, name, strength, start, end, extra=None):
        item = {"pattern": no, "name": name, "strength": strength, "match": scan[start:end],
                "sentence": sentence_of(sentences, start) if sentences else None}
        if extra:
            item.update(extra)
        found.append(item)

    for no, name, strength, rx in _HABIT_RULES:
        for m in rx.finditer(scan):
            add(no, name, strength, m.start(), m.end())
    for m in _DASH.finditer(scan):
        add(9, "dash joining clauses", "weak alone", m.start(), m.end())

    def opens(s):  # 7: formal linker at the start of a sentence
        h = s["text"].lower().lstrip("*_ ")
        return next((lk for lk in _CHAIN_LINKERS if h.startswith(lk + " ") or h.startswith(lk + ",")), None)
    for a, b in zip(sentences, sentences[1:]):
        if opens(a) and opens(b):
            add(7, "linker chain", "strong", b["start"], b["start"] + len(opens(b)),
                {"previous_sentence": a["index"]})
    for a, b, c in zip(sentences, sentences[1:], sentences[2:]):  # 8: same first word three times running
        heads = [re.match(r"[\W_]*(\w+)", x["text"]) for x in (a, b, c)]
        if all(heads) and len({h.group(1).lower() for h in heads}) == 1:
            add(8, "same opening repeated", "weak", c["start"], c["start"] + len(heads[2].group(0)))
    # 6: actor catalogue – three or more clauses in a row, each a bare plural noun doing one thing
    # ("Engineers design …. Farmers rotate …, while towns invest …")
    run = []
    for s in sentences:
        acts = []
        for cl in _CLAUSE_SPLIT.finditer(s["text"]):
            m = _ACTOR.match(cl.group(0))
            if m and m.group(1).lower() not in _NOT_ACTOR and m.group(2).lower() not in _NOT_VERB:
                acts.append((s["start"] + cl.start() + m.start(1), m.group(1).lower()))
        if acts:
            run.extend(acts)
        else:
            if len({a for _, a in run}) >= 3:
                for pos, a in run:
                    add(6, "actor catalogue (parallel generic examples)", "strong", pos, pos + len(a))
            run = []
    if len({a for _, a in run}) >= 3:
        for pos, a in run:
            add(6, "actor catalogue (parallel generic examples)", "strong", pos, pos + len(a))
    triads = list(_TRIAD.finditer(scan)) + list(_TRIAD_DISGUISED.finditer(scan))  # 6: groups of three
    for m in triads:
        add(6, "group of three", "review" if len(triads) < 2 else "strong when repeated", m.start(), m.end())
    def content(s):
        return [w.lower() for w in re.findall(r"[A-Za-z][A-Za-z'’-]{4,}", s["text"])]
    spread = Counter(w for s in sentences for w in set(content(s)))  # topic words appear in many sentences
    flagged = set()
    for a, b in zip(sentences, sentences[1:]):  # 32: same non-topic word 3+ times in two sentences
        for w, n in Counter(content(a) + content(b)).items():
            if n >= 3 and w not in _COMMON and w not in flagged and spread[w] < max(3, 0.4 * len(sentences)):
                flagged.add(w)
                pos = scan.lower().find(w, b["start"])
                pos = pos if pos >= 0 else b["start"]
                add(32, "repeated word", "weak", pos, pos + len(w), {"word": w, "times": n})
    if sentences:  # 21: hedged prediction in the last sentence
        last = sentences[-1]
        m = _FUTURE_HEDGE.search(last["text"])
        if m:
            add(21, "generic ending (hedged prediction)", "strong", last["start"] + m.start(),
                last["start"] + m.end())
        else:  # a modal prediction with no figure in the last sentence (fine only in an academic conclusion)
            m = re.search(r"\b(?:may|might|could|will)\b(?:\s+\w+)?\s+(?:change|transform|shape|revolutioni[sz]e|"
                          r"become|reshape|redefine|improve|help)\b", last["text"], re.I)
            if m and not re.search(r"\d", last["text"]):
                add(21, "generic ending (modal prediction; fine only in an academic conclusion)", "strong",
                    last["start"] + m.start(), last["start"] + m.end())
    found.sort(key=lambda f: (f["sentence"] if f["sentence"] is not None else -1, f["pattern"]))
    distinct_overused = len({f["match"].lower() for f in found if f["pattern"] == 13})
    return {
        "status": "HABITS_FOUND" if found else "NO_HABIT_FOUND",
        "words_scanned": len(re.findall(r"[A-Za-z0-9’']+", scan)),
        "findings": found,
        "counts": dict(Counter("%d %s" % (f["pattern"], f["name"]) for f in found)),
        "overused_words_distinct": distinct_overused,
        "overused_words_group": distinct_overused >= 3,
        "excluded": sorted({m for m in marks if m}),
    }


# --------------------------------------------------------------------------- clean (text hygiene)
# Characters that are invisible or look like ordinary letters. Removing them is plain text hygiene: they break
# search, copy-paste, spell checking and word counts. Context-dependent characters are kept where they do a job.
_ZERO_WIDTH = {0x200B: "zero-width space", 0x2060: "word joiner", 0xFEFF: "byte-order mark / zero-width no-break"}
_KEPT_INVISIBLE = {0x2061: "invisible math operator", 0x2062: "invisible math operator",
                   0x2063: "invisible math operator", 0x2064: "invisible math operator"}
_JOINERS = {0x200C: "zero-width non-joiner", 0x200D: "zero-width joiner"}
_BIDI = set(range(0x202A, 0x202F)) | set(range(0x2066, 0x206A)) | {0x200E, 0x200F, 0x061C}
_ODD_SPACES = set(range(0x2000, 0x200B)) | {0x1680, 0x205F, 0x3000}
_KEPT_SPACES = {0x00A0: "no-break space", 0x202F: "narrow no-break space"}
_CONFUSABLE = {  # Cyrillic letters that look Latin; replaced only inside words that are mostly Latin
    "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "і": "i", "ј": "j", "ѕ": "s",
    "һ": "h", "ԁ": "d", "ӏ": "l", "А": "A", "В": "B", "Е": "E", "К": "K", "М": "M", "Н": "H",
    "О": "O", "Р": "P", "С": "C", "Т": "T", "Х": "X", "У": "Y", "І": "I", "Ј": "J", "Ѕ": "S"}
_GREEK_LOOKALIKE = set("οανρΑΒΕΖΗΙΚΜΝΟΡΤΥΧ")  # reported, never replaced (Greek letters are common in science)
_LATIN = re.compile(r"[A-Za-z]")


def _is_emoji_like(ch):
    cp = ord(ch)
    return 0x1F000 <= cp <= 0x1FAFF or 0x2600 <= cp <= 0x27BF or 0x2190 <= cp <= 0x21FF or 0x2B00 <= cp <= 0x2BFF \
        or ch in "⃣️"


def _is_joining_script(ch):
    cp = ord(ch)
    return 0x0590 <= cp <= 0x08FF or 0x0900 <= cp <= 0x0DFF or 0x0E00 <= cp <= 0x0FFF or 0x1000 <= cp <= 0x109F \
        or 0x1780 <= cp <= 0x18AF or 0xA800 <= cp <= 0xABFF or 0xFB1D <= cp <= 0xFEFC or 0x1E900 <= cp <= 0x1E95F


def clean_text(text, spaces=True, confusables=True):
    """Return (cleaned_text, report). Never changes wording; only invisible characters and look-alike letters."""
    counts = Counter()
    examples = {}
    out = []
    chars = list(text)
    n = len(chars)

    def note(kind, i):
        counts[kind] += 1
        if kind not in examples:
            examples[kind] = {"line": text.count("\n", 0, i) + 1, "codepoint": "U+%04X" % ord(chars[i])}

    for i, ch in enumerate(chars):
        cp = ord(ch)
        prev = chars[i - 1] if i else ""
        nxt = chars[i + 1] if i + 1 < n else ""
        if cp in _KEPT_INVISIBLE:
            counts["kept: " + _KEPT_INVISIBLE[cp]] += 1
            out.append(ch)
            continue
        if cp == 0x180E:  # Mongolian vowel separator: shaping inside Mongolian, stray elsewhere
            if (prev and 0x1800 <= ord(prev) <= 0x18AF) or (nxt and 0x1800 <= ord(nxt) <= 0x18AF):
                out.append(ch)
            else:
                note("Mongolian vowel separator", i)
            continue
        if cp in _ZERO_WIDTH:
            note("byte-order mark at start" if (cp == 0xFEFF and i == 0) else _ZERO_WIDTH[cp], i)
            continue
        if cp in _JOINERS:
            if prev and nxt and ((_is_emoji_like(prev) and _is_emoji_like(nxt)) or
                                 _is_joining_script(prev) or _is_joining_script(nxt)):
                out.append(ch)  # emoji sequence, or a script that needs the joiner
                continue
            note(_JOINERS[cp], i)
            continue
        if cp in _BIDI:
            note("bidirectional control", i)
            continue
        if 0xE0000 <= cp <= 0xE007F:
            j = i
            while j > 0 and 0xE0000 <= ord(chars[j - 1]) <= 0xE007F:
                j -= 1
            k = i
            while k + 1 < n and 0xE0000 <= ord(chars[k + 1]) <= 0xE007F:
                k += 1
            if j > 0 and ord(chars[j - 1]) == 0x1F3F4 and ord(chars[k]) == 0xE007F:  # complete flag sequence
                out.append(ch)
                continue
            note("tag character", i)
            continue
        if 0xFE00 <= cp <= 0xFE0F:
            if prev and prev.isascii() and (prev.isalnum() or prev.isspace()) \
                    and not (cp == 0xFE0F and nxt == "\u20e3" and prev in "0123456789#*"):
                note("variation selector after plain text", i)
                continue
            out.append(ch)
            continue
        if cp == 0x00AD:
            note("soft hyphen", i)
            continue
        if cp == 0x0085:
            note("odd space" if spaces else "control character", i)
            if spaces:
                out.append(" ")
            continue
        if (cp < 0x20 and ch not in "\t\n\r") or 0x7F <= cp <= 0x9F:
            note("control character", i)
            continue
        if cp in _ODD_SPACES:
            if spaces:
                note("odd space", i)
                out.append(" ")
            else:
                out.append(ch)
            continue
        if cp in _KEPT_SPACES:
            counts["kept: " + _KEPT_SPACES[cp]] += 1
        out.append(ch)
    cleaned = "".join(out)
    replaced, greek = [], []
    if confusables:
        def fix(m):
            w = m.group(0)
            letters = [c for c in w if c.isalpha()]
            latin = len(_LATIN.findall(w))
            if latin * 2 > len(letters) and any(c in _GREEK_LOOKALIKE for c in w) and len(greek) < 20:
                greek.append(w)
            bad = [c for c in w if c in _CONFUSABLE]
            if bad and latin * 2 > len(letters):  # Latin letters are a strict majority of the word
                new = "".join(_CONFUSABLE.get(c, c) for c in w)
                counts["look-alike letter"] += len(bad)
                if len(replaced) < 20:
                    replaced.append({"from": w, "to": new})
                return new
            return w
        cleaned = re.sub(r"(?:[^\W\d_]|[\u0300-\u036f])+", fix, cleaned)
    removed = {k: v for k, v in counts.items() if not k.startswith("kept: ")}
    return cleaned, {
        "status": "CHANGED" if removed else "CLEAN",
        "changes": dict(sorted(removed.items())),
        "kept": {k[6:]: v for k, v in counts.items() if k.startswith("kept: ")},
        "first_seen": examples,
        "look_alike_words": replaced,
        "greek_letters_in_latin_words_not_changed": greek,
        "characters_before": n, "characters_after": len(cleaned),
    }


# --------------------------------------------------------------------------- score (pre-edit check)
def _cv(xs):
    if len(xs) < 2:
        return None
    m = sum(xs) / len(xs)
    if not m:
        return None
    return math.sqrt(sum((x - m) ** 2 for x in xs) / len(xs)) / m


def score_text(text):
    """Count machine-like habits and evenness; return a tier that sets how strongly to edit.

    Rule-based and offline. It describes habits for the editor; it is not an AI detector."""
    text = normalize_newlines(text)
    hab = scan_habits(text)
    sty = measure_style([text])
    words = hab["words_scanned"]
    strong = [f for f in hab["findings"] if f["strength"].startswith("strong")]
    weak = [f for f in hab["findings"] if not f["strength"].startswith("strong")]
    body = [p for p in re.split(r"\n\s*\n", text)
            if p.strip() and not p.lstrip().startswith(("#", "|", "- ", "* "))]
    para_lens = [len(p.split()) for p in body]
    sent_lens = [len(x["text"].split()) for x in split_sentences(text)
                 if x["text"].strip() and not x["text"].lstrip().startswith("#")]
    raw_density = len(strong) * 100.0 / words if words else 0.0
    density = round(raw_density, 2)
    signals, pts = [], 0
    if raw_density >= 1.5:
        pts += 2
        signals.append("many strong habits (%.1f per 100 words)" % density)
    elif raw_density >= 0.5:
        pts += 1
        signals.append("some strong habits (%.1f per 100 words)" % density)
    scv = _cv(sent_lens)
    even = 0
    if scv is not None and len(sent_lens) >= 8 and scv < 0.25:
        even += 1
        pts += 1
        signals.append("sentence lengths very even (variation %.2f)" % scv)
    ls = sty["linker_starts"]["share_of_sentences"]
    if len(sent_lens) >= 5 and ls > 0.25:
        pts += 1
        signals.append("many sentences open with a linker (%d%%)" % round(100 * ls))
    if hab["overused_words_group"]:
        pts += 1
        signals.append("a group of overused words")
    pcv = _cv(para_lens)
    if pcv is not None and len(para_lens) >= 4 and pcv < 0.15:
        even += 1
        pts += 1
        signals.append("paragraphs nearly the same length (variation %.2f)" % pcv)
    if pts and pts == even:  # evenness alone is not a reason to edit harder: careful writers can be even
        signals.append("evenness only, no habits: treated as low")
        pts = 0
    tier = "high" if pts >= 3 else ("medium" if pts >= 1 else "low")
    advice = {
        "low": "Reads naturally already: edit lightly (errors, clarity, the listed findings). Do not rewrite "
               "unless the user asks for a rewrite.",
        "medium": "Fix the listed findings and uneven passages sentence by sentence; keep structure and voice.",
        "high": "Machine-like habits throughout: a full natural rewrite is justified when the request allows it.",
    }[tier]
    return {
        "status": "INSUFFICIENT_LENGTH" if words < 80 else "SCORED",
        "tier": tier, "points": pts, "signals": signals, "advice": advice,
        "words": words, "strong_findings": len(strong), "weak_findings": len(weak),
        "strong_per_100_words": density,
        "sentence_length_variation": round(scv, 2) if scv is not None else None,
        "paragraph_length_variation": round(pcv, 2) if pcv is not None else None,
        "linker_start_share": ls,
        "habit_counts": hab["counts"],
    }


# --------------------------------------------------------------------------- style comparison
_STYLE_BANDS = [  # (label, path in measure_style output, allowed absolute difference)
    ("sentence length mean (words)", ("sentence_length", "mean"), 3.0),
    ("sentence length spread (sd)", ("sentence_length", "sd"), 2.5),
    ("share of sentences under 12 words", ("sentence_length", "share_under_12"), 0.15),
    ("share of sentences over 25 words", ("sentence_length", "share_over_25"), 0.10),
    ("share of sentences opening with a linker", ("linker_starts", "share_of_sentences"), 0.10),
    ("contractions per 1,000 words", ("contractions_per_1000_words",), 5.0),
    ("first person per 1,000 words", ("first_person_per_1000_words",), 6.0),
    ("semicolons per 1,000 words", ("punctuation_per_1000_words", "semicolons"), 2.0),
    ("colons per 1,000 words", ("punctuation_per_1000_words", "colons"), 2.5),
    ("em dashes per 1,000 words", ("punctuation_per_1000_words", "em_dashes"), 1.0),
]


def compare_style(sample, draft):
    """Per-measure comparison of a draft with a writer's sample (descriptive voice match)."""
    rows = []
    for label, path, band in _STYLE_BANDS:
        a, b = sample, draft
        for k in path:
            a, b = a[k], b[k]
        rows.append({"measure": label, "sample": a, "draft": b, "difference": round(b - a, 2),
                     "within_band": abs(b - a) <= band, "band": band})
    sv, dv = sample["spelling_markers"]["variety"], draft["spelling_markers"]["variety"]
    rows.append({"measure": "spelling variety", "sample": sv, "draft": dv,
                 "within_band": sv == dv or "unclear" in (sv, dv)})
    within = sum(1 for r in rows if r["within_band"])
    return {"measures_within_band": "%d/%d" % (within, len(rows)), "rows": rows,
            "outside_band": [r["measure"] for r in rows if not r["within_band"]],
            "note": "A description of how far the draft's habits are from the sample's; not a detector "
                    "score and not a quality score. Fix only differences the reader would notice."}


# --------------------------------------------------------------------------- docx writer
_W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def _xml_escape(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _runs(text):
    """**bold** and *italic* spans become Word runs; everything else is plain text."""
    out = []
    for part in re.split(r"(\*\*[^*\n]+\*\*|(?<![\w*])\*[^*\n]+\*(?![\w*]))", text):
        if not part:
            continue
        props = ""
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            part, props = part[2:-2], "<w:rPr><w:b/></w:rPr>"
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            part, props = part[1:-1], "<w:rPr><w:i/></w:rPr>"
        out.append('<w:r>%s<w:t xml:space="preserve">%s</w:t></w:r>' % (props, _xml_escape(part)))
    return "".join(out)


def _para(text, style=None):
    ppr = '<w:pPr><w:pStyle w:val="%s"/></w:pPr>' % style if style else ""
    return "<w:p>%s%s</w:p>" % (ppr, _runs(text))


def text_to_docx_xml(text):
    """Markdown-like text -> (document.xml, styles.xml) for a minimal valid .docx."""
    body, table = [], []

    def flush_table():
        if not table:
            return
        rows = [r for r in table if not re.match(r"^\s*\|?\s*:?-{3,}", r)]
        trs = []
        for r in rows:
            cells = [c.strip() for c in r.strip().strip("|").split("|")]
            trs.append("<w:tr>%s</w:tr>" % "".join("<w:tc><w:tcPr><w:tcW w:w=\"0\" w:type=\"auto\"/></w:tcPr>%s</w:tc>"
                                                    % _para(c) for c in cells))
        body.append('<w:tbl><w:tblPr><w:tblStyle w:val="TableGrid"/><w:tblW w:w="0" w:type="auto"/></w:tblPr>%s</w:tbl>'
                    % "".join(trs))
        table.clear()

    for block in re.split(r"\n\s*\n", normalize_newlines(text).strip()):
        for line in block.split("\n"):
            if line.strip().startswith("|"):
                table.append(line)
                continue
            flush_table()
            if not line.strip():
                continue
            h = re.match(r"^(#{1,6})\s+(.*)$", line.strip())
            b = re.match(r"^\s*[-*•]\s+(.*)$", line)
            if h:
                body.append(_para(h.group(2), "Heading%d" % min(len(h.group(1)), 3)))
            elif b:
                body.append(_para(b.group(1), "ListBullet"))
            else:
                body.append(_para(line.strip()))
        flush_table()
    doc = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document xmlns:w="%s"><w:body>%s'
           '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1440" w:right="1440" w:bottom="1440" '
           'w:left="1440" w:header="708" w:footer="708" w:gutter="0"/></w:sectPr></w:body></w:document>'
           % (_W_NS, "".join(body)))
    st = ['<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/>'
          '<w:pPr><w:spacing w:after="160" w:line="276" w:lineRule="auto"/></w:pPr></w:style>']
    for k, size in ((1, 32), (2, 28), (3, 24)):
        st.append('<w:style w:type="paragraph" w:styleId="Heading%d"><w:name w:val="heading %d"/>'
                  '<w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/>'
                  '<w:spacing w:before="240" w:after="80"/><w:outlineLvl w:val="%d"/></w:pPr>'
                  '<w:rPr><w:b/><w:sz w:val="%d"/></w:rPr></w:style>' % (k, k, k - 1, size))
    st.append('<w:style w:type="paragraph" w:styleId="ListBullet"><w:name w:val="List Bullet"/>'
              '<w:basedOn w:val="Normal"/><w:pPr><w:ind w:left="720" w:hanging="360"/></w:pPr></w:style>')
    st.append('<w:style w:type="table" w:styleId="TableGrid"><w:name w:val="Table Grid"/><w:tblPr><w:tblBorders>'
              + "".join('<w:%s w:val="single" w:sz="4" w:space="0" w:color="auto"/>' % e
                        for e in ("top", "left", "bottom", "right", "insideH", "insideV"))
              + '</w:tblBorders></w:tblPr></w:style>')
    styles = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:styles xmlns:w="%s">%s</w:styles>'
              % (_W_NS, "".join(st)))
    return doc, styles


def write_docx(text, out_path, overwrite=False):
    if os.path.exists(out_path) and not overwrite:
        raise InputError("output exists (use --overwrite): %s" % out_path)
    folder = os.path.dirname(os.path.abspath(out_path))
    if not os.path.isdir(folder):
        raise InputError("output folder does not exist: %s" % folder)
    doc, styles = text_to_docx_xml(text)
    ct = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/'
          'package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.'
          'relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/'
          'document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
          '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.'
          'wordprocessingml.styles+xml"/></Types>')
    rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.'
            'org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/'
            'officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>')
    drels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.'
             'org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/'
             'officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>')
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ct)
        z.writestr("_rels/.rels", rels)
        z.writestr("word/document.xml", doc)
        z.writestr("word/styles.xml", styles)
        z.writestr("word/_rels/document.xml.rels", drels)
    return os.path.abspath(out_path)


# --------------------------------------------------------------------------- refs
_NUM_CITE = re.compile(r"\[(\d{1,3}(?:\s*[-–,]\s*\d{1,3})*)\]")
_PAREN_CITE = re.compile(r"\(([^()\n]{2,200}?(?:19|20)\d\d[a-z]?(?:,\s*p+\.\s*[\d–-]+)?)\)")
_NARR_CITE = re.compile(r"\b([A-Z][\w'’-]+(?:\s[A-Z][\w'’-]+){0,6})(?:\set al\.|\s(?:and|&)\s[A-Z][\w'’-]+)?\s"
                        r"\(((?:19|20)\d\d[a-z]?)\)")
_DOI = re.compile(r"\b10\.\d{4,9}/[^\s\"<>]+")
_SMALL = {"of", "and", "for", "the", "on", "in", "&"}
_AFTER_REFS = re.compile(r"^#*\s*(declaration|appendix|appendices|annex|acknowledg|prompts given|glossary)\b", re.I)


def _expand(nums):
    out = []
    for part in re.split(r"\s*,\s*", nums):
        if re.search(r"[-–]", part):
            a, b = [int(x) for x in re.split(r"\s*[-–]\s*", part)]
            out += list(range(a, b + 1)) if 0 < b - a < 50 else [a, b]
        elif part.strip():
            out.append(int(part))
    return out


def _acronym(words):
    return "".join(w[0] for w in words if w.lower() not in _SMALL and w[:1].isupper())


def _entry_matches(entry, name, year):
    head = entry[:160]
    words = re.findall(r"[A-Za-zÀ-ÿ'’-]+", head)
    ok = name.lower() in head.lower() or (name.isupper() and len(name) > 1 and name in (
        _acronym(words[:k]) for k in range(len(name), len(words) + 1)))
    return ok, (year is None or year in entry)


def check_references(text):
    """Match in-text citations to reference-list entries (offline, heuristic)."""
    text = normalize_newlines(text)
    lines = text.split("\n")
    marks = apply_exclusions(lines, ("references",))
    body = "\n".join(l for l, m in zip(lines, marks) if m != "references")
    ref_lines = [l.strip() for l, m in zip(lines, marks) if m == "references"]
    # A plain-text heading such as "Declaration of GenAI Use" or "Appendix 1" ends the reference list;
    # the text after it is ordinary text again and may contain citations.
    for i, l in enumerate(ref_lines[1:], 1):
        if l and _AFTER_REFS.match(l):
            body += "\n" + "\n".join(ref_lines[i:])
            ref_lines = ref_lines[:i]
            break
    entries = [l for l in ref_lines[1:] if l and not _REF_HEADING.match(l)] if ref_lines else []
    numbered = {}
    for e in entries:
        m = re.match(r"^\[?(\d{1,3})[\].]\s", e)
        if m:
            numbered[int(m.group(1))] = e
    cites, missing, mismatched, used = [], [], [], set()
    numbering = "explicit" if numbered else "none"
    if not numbered and entries and _NUM_CITE.search(body):
        # Word's automatic list numbering is formatting, not text: number the entries by position.
        numbered = {i + 1: e for i, e in enumerate(entries)}
        numbering = "by position (no visible numbers, e.g. Word automatic numbering)"
    for m in _NUM_CITE.finditer(body):
        for n in _expand(m.group(1)):
            cites.append(("numeric", str(n)))
            if n in numbered:
                used.add(numbered[n])
            else:
                missing.append({"citation": "[%d]" % n, "reason": "no numbered entry %d" % n})
    author = []
    for m in _PAREN_CITE.finditer(body):
        for part in m.group(1).split(";"):
            y = re.search(r"\b((?:19|20)\d\d[a-z]?)\b", part)
            nm = re.match(r"\s*(?:see\s+|e\.g\.,?\s+)?([A-Z][\w'’-]+(?:\s[A-Z][\w'’-]+){0,6})", part)
            if y and nm:
                name = nm.group(1).split(" et al")[0]
                author.append((name, y.group(1), part.strip()))
    for m in _NARR_CITE.finditer(body):
        author.append((m.group(1).split()[-1] if not m.group(1).isupper() else m.group(1), m.group(2),
                       m.group(0)))
    seen = set()
    for name, year, shown in author:
        key = (name.split()[0] if not name.isupper() else name, year)
        if key in seen:
            continue
        seen.add(key)
        cites.append(("author-date", "%s %s" % key))
        hits = [(e, _entry_matches(e, key[0], year)) for e in entries]
        full = [e for e, (n_ok, y_ok) in hits if n_ok and y_ok]
        if full:
            used.update(full)
        elif any(n_ok for _, (n_ok, _y) in hits):
            mismatched.append({"citation": shown, "reason": "author found but year %s not in the entry" % year})
        else:
            missing.append({"citation": shown, "reason": "no entry for %s" % key[0]})
    kinds = {k for k, _ in cites}
    return {
        "status": "REFS_OK" if entries and not missing and not mismatched and len(used) == len(entries)
        else ("NO_REFERENCE_LIST" if not entries else "REFS_ISSUES"),
        "citation_style": "mixed" if len(kinds) > 1 else (kinds.pop() if kinds else "none found"),
        "citations_found": len(cites), "entries_found": len(entries), "entry_numbering": numbering,
        "missing_entries": missing, "year_mismatches": mismatched,
        "uncited_entries": [e[:120] for e in entries if e not in used],
        "dois": sorted({d.rstrip(".,;)") for e in entries for d in _DOI.findall(e)}),
    }


def _envelope(command, extra):
    out = {"tool": TOOL, "version": VERSION, "command": command}
    out.update(extra)
    return out


def _check_max(n):
    if n <= 0 or n > HARD_MAX_BYTES:
        raise UsageError("--max-bytes must be between 1 and %d" % HARD_MAX_BYTES)


def _load_authorized(path, max_bytes):
    if not path:
        return []
    _, text = read_input(path, max_bytes)
    try:
        data = json.loads(text)
    except ValueError as exc:
        raise InputError("authorized-changes file is not valid JSON: %s" % exc)
    if not isinstance(data, dict) or not isinstance(data.get("authorized"), list) or \
            not all(isinstance(x, str) for x in data["authorized"]):
        raise InputError("authorized-changes file must be {\"authorized\": [\"string\", ...]}")
    return [" ".join(x.split()) for x in data["authorized"]]


def run(argv):
    """Execute the CLI. Returns (exit_code, result_dict)."""
    args = build_parser().parse_args(argv)
    if not args.command:
        raise UsageError("a command is required: count, budget, inventory, compare, style, habits, clean, score, docx or refs")
    _check_max(args.max_bytes)
    if args.command in ("count", "budget"):
        raw, text = read_input(args.file, args.max_bytes)
        is_docx = bool(args.file) and str(args.file).lower().endswith(".docx")
        m = measure(text, args.convention, args.exclude, args.section, args.strip_markdown, args.all,
                    synthetic_headings=is_docx)
        base = {"input_sha256": sha256_bytes(raw), "measurement": "helper count of the exact text it received"}
        base.update(m)
        base["limitations"] = COUNT_LIMITATIONS
        if any(not s["found"] for s in m["sections"]):
            base["warnings"] = ["requested section not found: %s" % s["name"] for s in m["sections"] if not s["found"]]
        if args.original:
            _, otext = read_input(args.original, args.max_bytes)
            base["dropped_claims"] = dropped_claims(otext, text)
        if args.command == "count":
            return EXIT_OK, _envelope("count", base)
        if args.type in ("exact", "max", "min", "approx") and args.target is None:
            raise UsageError("--target is required for --type %s" % args.type)
        if args.type == "range":
            if args.lo is None or args.hi is None or args.lo > args.hi:
                raise UsageError("--type range needs --min <= --max")
        if args.type == "approx" and not (0 <= args.tolerance_pct < 100):
            raise UsageError("--tolerance-pct must be in [0, 100)")
        if any(not s["found"] for s in m["sections"]):
            base.update({"status": "FAIL", "verification_state": "NOT_RUN", "delta": None,
                         "constraint": {"type": args.type}})
            return EXIT_FINDING, _envelope("budget", base)
        status, delta, constraint = evaluate_constraint(m["count"], args.type, args.target, args.lo, args.hi,
                                                        args.tolerance_pct)
        base.update({"constraint": constraint, "status": status, "delta": delta,
                     "verification_state": "VERIFIED_DRAFT" if status == "PASS" else "FAILED",
                     "delivered_verification": "NOT_RUN: only the evaluation harness can verify captured "
                                               "delivered output (VERIFIED_DELIVERED)."})
        return (EXIT_OK if status == "PASS" else EXIT_FINDING), _envelope("budget", base)
    if args.command == "inventory":
        raw, text = read_input(args.file, args.max_bytes)
        norm, sentences, items, cues = build_inventory(text)
        return EXIT_OK, _envelope("inventory", {
            "input_sha256": sha256_bytes(raw), "text_sha256": sha256_text(norm),
            "counts": dict(Counter(it["category"] for it in items)),
            "cue_counts": dict(Counter(c["class"] for c in cues)),
            "items": items, "cues": cues, "sentences": sentences,
            "limitations": [ITEM_LIMITATION, "Cue lists are closed English word lists; they mark words, "
                            "not meanings.", "Sentence splitting is heuristic."]})
    if args.command == "compare":
        if args.original == "-" and args.revised == "-":
            raise UsageError("only one of --original/--revised may read stdin")
        authorized = _load_authorized(args.authorized, args.max_bytes)
        _, otext = read_input(args.original, args.max_bytes)
        _, rtext = read_input(args.revised, args.max_bytes)
        res = compare_texts(otext, rtext, authorized)
        res["limitations"] = [ITEM_LIMITATION, "Alignment uses token similarity; heavy restructuring is reported as "
                              "ALIGNMENT_UNCERTAIN or UNALIGNED rather than approved.",
                              "Triggers are review prompts, not verdicts; synonyms and reorderings without cue "
                              "words can change meaning undetected."]
        return (EXIT_OK if res["status"] == "NO_FLAG_DETECTED" else EXIT_FINDING), _envelope("compare", res)
    if args.command == "style":
        texts = [read_input(f, args.max_bytes)[1] for f in args.file]
        res = measure_style(texts)
        if args.compare:
            res["comparison"] = compare_style(res, measure_style([read_input(args.compare, args.max_bytes)[1]]))
        res["limitations"] = ["Descriptive statistics only; they describe habits, not quality.",
                              "At least 500 words of the writer's own text give a usable profile.",
                              "Sentence splitting is heuristic; spelling variety uses a short marker list."]
        return EXIT_OK, _envelope("style", res)
    if args.command == "habits":
        raw, text = read_input(args.file, args.max_bytes)
        res = scan_habits(text)
        res["input_sha256"] = sha256_bytes(raw)
        res["limitations"] = [
            "Style check for the habits in natural-writing-patterns.md; not an AI detector and not a quality "
            "or detector score.",
            "Each finding is a prompt to reread the sentence, not a verdict: literal uses (a robust bridge, a "
            "crucial measurement) and quoted phrases the writer discusses may be correct.",
            "Overused words matter in groups (overused_words_group); one alone is usually fine.",
            "Closed English word lists; habits that need judgement (forced groups of three, empty contrasts "
            "without cue words, generic endings without cue words) are not detected.",
            "Reference lists, code and block quotes are skipped; quoted spans are blanked."]
        return (EXIT_OK if res["status"] == "NO_HABIT_FOUND" else EXIT_FINDING), _envelope("habits", res)
    if args.command == "docx":
        raw, text = read_input(args.file, args.max_bytes)
        path = write_docx(text, args.out, args.overwrite)
        _, back = read_docx(path, DEFAULT_MAX_BYTES)
        return EXIT_OK, _envelope("docx", {
            "written": path, "input_sha256": sha256_bytes(raw),
            "words_in_docx": measure(back, "word2019_approx", synthetic_headings=True)["count"],
            "limitations": ["Headings (#), paragraphs, bullet lines, **bold**, *italic* and | tables | are converted; "
                            "other formatting, images, footnotes and tracked changes are not.",
                            "Open the file in Word and check the layout against your template."]})
    if args.command == "clean":
        if str(args.file).lower().endswith(".docx"):
            raise UsageError("clean works on text files; save the Word text as .txt or .md first")
        raw, text = read_input(args.file, args.max_bytes)
        if raw.startswith(b"\xef\xbb\xbf") and not text.startswith("\ufeff"):
            text = "\ufeff" + text
        cleaned, res = clean_text(text, spaces=not args.keep_spaces, confusables=not args.keep_lookalikes)
        res["input_sha256"] = sha256_bytes(raw)
        if args.out:
            if os.path.abspath(args.out) == os.path.abspath(args.file):
                raise UsageError("--out must be a new file, not the input")
            if os.path.exists(args.out) and not args.overwrite:
                raise UsageError("%s exists; pass --overwrite to replace it" % args.out)
            folder = os.path.dirname(os.path.abspath(args.out))
            if not os.path.isdir(folder):
                raise InputError("folder does not exist: %s" % folder)
            with open(args.out, "w", encoding="utf-8", newline="") as f:
                f.write(cleaned)
            res["written"] = args.out
            res["output_sha256"] = sha256_text(cleaned)
        res["limitations"] = [
            "Removes invisible and stray characters and replaces Cyrillic or Greek look-alike letters inside "
            "mostly Latin words; it never changes wording.",
            "Keeps emoji joiners, flag tags, joiners needed by Arabic, Indic and similar scripts, and no-break "
            "spaces (counted under 'kept').",
            "Text hygiene only: it does not change how a text was produced."]
        return (EXIT_OK if res["status"] == "CLEAN" else EXIT_FINDING), _envelope("clean", res)
    if args.command == "score":
        raw, text = read_input(args.file, args.max_bytes)
        res = score_text(text)
        res["input_sha256"] = sha256_bytes(raw)
        res["limitations"] = [
            "Rule-based description of habits and evenness, used to choose how strongly to edit; it is not an "
            "AI detector and says nothing about who wrote the text.",
            "Under about 80 words the evenness measures are unreliable (status INSUFFICIENT_LENGTH).",
            "Some genres are even by design (lab methods, legal text); judge the tier against the genre."]
        return EXIT_OK, _envelope("score", res)
    if args.command == "refs":
        raw, text = read_input(args.file, args.max_bytes)
        res = check_references(text)
        res["input_sha256"] = sha256_bytes(raw)
        res["limitations"] = [
            "Offline and heuristic: it matches citations to entries by number, or by first author name "
            "(or acronym) and year; it does not check that a source exists or supports the claim.",
            "Resolve DOIs with scripts/mdh_refs.py --doi; read each source for the claim itself.",
            "The reference list must sit under a heading such as References or List of references."]
        return (EXIT_OK if res["status"] == "REFS_OK" else EXIT_FINDING), _envelope("refs", res)
    if args.command == "overlap":
        _, text = read_input(args.file, args.max_bytes)
        sources = [read_input(s, args.max_bytes)[1] for s in args.source]
        res = find_overlaps(text, sources, args.min_words)
        return (EXIT_OK if res["status"] == "OVERLAP_NONE" else EXIT_FINDING), _envelope("overlap", res)
    raise UsageError("unknown command")


def main(argv=None):
    try:
        code, result = run(sys.argv[1:] if argv is None else argv)
    except UsageError as exc:
        code, result = EXIT_USAGE, {"tool": TOOL, "version": VERSION, "error": {"type": "USAGE_ERROR", "message": str(exc)}}
    except InputError as exc:
        code, result = EXIT_INPUT, {"tool": TOOL, "version": VERSION, "error": {"type": "INPUT_ERROR", "message": str(exc)}}
    except RecursionError:
        code, result = EXIT_INTERNAL, {"tool": TOOL, "version": VERSION, "error": {"type": "INTERNAL_ERROR",
                                                                                  "message": "recursion limit"}}
    except Exception as exc:  # last resort: never crash without a JSON error
        code, result = EXIT_INTERNAL, {"tool": TOOL, "version": VERSION, "error": {"type": "INTERNAL_ERROR",
                                                                                  "message": exc.__class__.__name__}}
    out = json.dumps(result, ensure_ascii=False, indent=1)
    sys.stdout.buffer.write(out.encode("utf-8") + b"\n")
    sys.stdout.flush()
    return code


if __name__ == "__main__":
    sys.exit(main())
