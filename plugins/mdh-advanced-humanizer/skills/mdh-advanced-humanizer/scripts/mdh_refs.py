#!/usr/bin/env python3
"""mdh_refs.py - DOI to formatted reference and RIS, for MdH Advanced Humanizer.

Author: Md.Hashim. License: MIT. Version 0.1.0.

Usage:
  python -I mdh_refs.py --doi 10.1109/TPEL.2013.2268900 --style apa
  python -I mdh_refs.py --doi <DOI> --doi <DOI> --style ieee --ris "<existing folder>/refs.ris"
  python -I mdh_refs.py --csl-file record.json --style harvard        (offline; CSL-JSON input)

Styles: apa, harvard, ieee, mla, chicago, iso690.
Output: one JSON object on stdout {"style", "references": [...], "ris_written", "warnings"}.
Network: only HTTPS GET to https://doi.org/<DOI> (CSL-JSON content negotiation), nothing else.
The script never invents missing fields: missing values are omitted and listed in warnings.
Exit codes: 0 ok, 2 usage error, 3 input/network error.
"""
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

VERSION = "0.2.0"
STYLES = ("apa", "harvard", "ieee", "mla", "chicago", "iso690")
DOI_RE = re.compile(r"^10\.\d{4,9}/\S+$")


class RefError(Exception):
    pass


def normalise_doi(doi):
    doi = doi.strip()
    doi = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)", "", doi, flags=re.IGNORECASE)
    if not DOI_RE.match(doi):
        raise RefError("not a valid DOI: %s" % doi)
    return doi


def fetch_csl(doi, timeout=20):
    req = urllib.request.Request(
        "https://doi.org/" + urllib.parse.quote(doi, safe="/:;()._-"),
        headers={"Accept": "application/vnd.citationstyles.csl+json",
                 "User-Agent": "mdh-refs/%s (reference formatter)" % VERSION})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise RefError("DOI lookup failed for %s: HTTP %s" % (doi, exc.code))
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise RefError("DOI lookup failed for %s: %s (no internet access?)" % (doi, exc))
    except ValueError:
        raise RefError("DOI lookup for %s did not return CSL-JSON" % doi)


def _initials(given, spaced=True):
    out = []
    for p in [p for p in re.split(r"\s+", given or "") if p]:
        out.append("-".join(s[0] + "." for s in p.split("-") if s))
    return (" " if spaced else "").join(out)


def _authors(rec):
    res = []
    for a in rec.get("author", []) or []:
        if a.get("family"):
            res.append({"family": a["family"], "given": a.get("given", "")})
        elif a.get("literal") or a.get("name"):
            res.append({"family": a.get("literal") or a.get("name"), "given": ""})
    return res


def _year(rec):
    for key in ("issued", "published-print", "published-online", "created"):
        dp = (rec.get(key) or {}).get("date-parts")
        if dp and dp[0] and dp[0][0]:
            return str(dp[0][0])
    return ""


def _first(v):
    if isinstance(v, list):
        return v[0] if v else ""
    return v or ""


def _fields(rec):
    return {
        "type": rec.get("type", "") or "",
        "authors": _authors(rec),
        "title": re.sub(r"\s+", " ", _first(rec.get("title"))).strip(),
        "container": re.sub(r"\s+", " ", _first(rec.get("container-title"))).strip(),
        "year": _year(rec),
        "volume": str(rec.get("volume") or ""),
        "issue": str(rec.get("issue") or ""),
        "pages": (rec.get("page") or "").replace("-", "–"),
        "doi": (rec.get("DOI") or "").strip(),
        "publisher": rec.get("publisher", "") or "",
        "place": rec.get("publisher-place", "") or "",
    }


def _join(names, sep, last_sep, two_sep=None):
    if not names:
        return ""
    if len(names) == 1:
        return names[0]
    if len(names) == 2:
        return names[0] + (two_sep if two_sep is not None else last_sep) + names[1]
    return sep.join(names[:-1]) + last_sep + names[-1]


def _pub(f):
    return ": ".join(x for x in (f["place"], f["publisher"]) if x)


def sentence_case(title):
    """APA sentence case: capitalise the first word and the first word after a colon; keep acronyms and
    mixed-case terms (AI, MASAI, SiC, GaN, 5G); lower-case other Title-Case words. Returns (text, lowered)."""
    out, lowered, start = [], [], True
    for tok in re.split(r"(\s+)", title):
        if not tok or tok.isspace():
            out.append(tok)
            continue
        parts = tok.split("-")
        new = []
        for k, part in enumerate(parts):
            core = re.sub(r"^[^\w]+|[^\w]+$", "", part)
            keep = (not core or any(c.isdigit() for c in core) or (len(core) > 1 and core.isupper())
                    or (len(core) > 1 and any(c.isupper() for c in core[1:])))
            if start and k == 0:
                new.append(part[:1].upper() + part[1:] if core and not keep else part)
            elif not keep and core[:1].isupper():
                new.append(part.lower())
                lowered.append(core)
            else:
                new.append(part)
        out.append("-".join(new))
        start = tok.endswith((":", "?", "!"))
    return "".join(out), lowered


def fmt_apa(f):
    names = ["%s, %s" % (a["family"], _initials(a["given"])) if a["given"] else a["family"] for a in f["authors"]]
    if len(names) > 20:
        names = names[:19] + ["…", names[-1]]
        au = ", ".join(names)
    else:
        au = _join(names, ", ", ", & ", ", & ")
    s = ("%s (%s). " % (au, f["year"] or "n.d.")) if au else ""
    if f["container"]:
        s += "%s. *%s*" % (sentence_case(f["title"])[0], f["container"])
        if f["volume"]:
            s += ", *%s*" % f["volume"] + ("(%s)" % f["issue"] if f["issue"] else "")
        if f["pages"]:
            s += ", %s" % f["pages"]
        s += "."
    else:
        s += "*%s*." % sentence_case(f["title"])[0] + (" %s." % f["publisher"] if f["publisher"] else "")
    return s + (" https://doi.org/%s" % f["doi"] if f["doi"] else "")


def fmt_harvard(f):
    names = ["%s, %s" % (a["family"], _initials(a["given"], spaced=False)) if a["given"] else a["family"]
             for a in f["authors"]]
    s = "%s (%s) " % (_join(names, ", ", " and "), f["year"] or "no date")
    if f["container"]:
        s += "'%s', *%s*" % (f["title"], f["container"])
        if f["volume"]:
            s += ", %s" % f["volume"] + ("(%s)" % f["issue"] if f["issue"] else "")
        if f["pages"]:
            s += ", pp. %s" % f["pages"]
        s += "."
    else:
        s += "*%s*." % f["title"] + (" %s." % _pub(f) if _pub(f) else "")
    return s + (" Available at: https://doi.org/%s" % f["doi"] if f["doi"] else "")


def fmt_ieee(f):
    names = ["%s %s" % (_initials(a["given"]), a["family"]) if a["given"] else a["family"] for a in f["authors"]]
    au = (names[0] + " et al.") if len(names) > 6 else _join(names, ", ", ", and ", " and ")
    if f["container"]:
        s = '%s, "%s," *%s*' % (au, f["title"], f["container"])
        for label, key in (("vol. ", "volume"), ("no. ", "issue"), ("pp. ", "pages")):
            if f[key]:
                s += ", %s%s" % (label, f[key])
        if f["year"]:
            s += ", %s" % f["year"]
        return s + (", doi: %s." % f["doi"] if f["doi"] else ".")
    s = "%s, *%s*." % (au, f["title"])
    if _pub(f):
        s += " %s," % _pub(f)
    return s + (" %s." % f["year"] if f["year"] else "")


def fmt_mla(f):
    au = f["authors"]
    if not au:
        names = ""
    else:
        a1 = "%s, %s" % (au[0]["family"], au[0]["given"]) if au[0]["given"] else au[0]["family"]
        if len(au) == 1:
            names = a1
        elif len(au) == 2:
            names = "%s, and %s" % (a1, ("%s %s" % (au[1]["given"], au[1]["family"])).strip())
        else:
            names = a1 + ", et al"
    s = (names.rstrip(".") + ". ") if names else ""
    if f["container"]:
        s += '"%s." *%s*' % (f["title"].rstrip("."), f["container"])
        for label, key in (("vol. ", "volume"), ("no. ", "issue")):
            if f[key]:
                s += ", %s%s" % (label, f[key])
        if f["year"]:
            s += ", %s" % f["year"]
        if f["pages"]:
            s += ", pp. %s" % f["pages"]
    else:
        s += "*%s*" % f["title"] + (". %s" % f["publisher"] if f["publisher"] else "")
        if f["year"]:
            s += ", %s" % f["year"]
    return s + (", https://doi.org/%s" % f["doi"] if f["doi"] else "") + "."


def fmt_chicago(f):
    names = []
    for i, a in enumerate(f["authors"]):
        if i == 0:
            names.append("%s, %s" % (a["family"], a["given"]) if a["given"] else a["family"])
        else:
            names.append(("%s %s" % (a["given"], a["family"])).strip())
    au = (", ".join(names[:7]) + ", et al.") if len(names) > 10 else _join(names, ", ", ", and ", " and ")
    s = (au.rstrip(".") + ". " + (f["year"] or "n.d.") + ". ") if au else ""
    if f["container"]:
        s += '"%s." *%s*' % (f["title"].rstrip("."), f["container"])
        if f["volume"]:
            s += " %s" % f["volume"]
        if f["issue"]:
            s += " (%s)" % f["issue"]
        if f["pages"]:
            s += ": %s" % f["pages"]
        s += "."
    else:
        s += "*%s*." % f["title"] + (" %s." % _pub(f) if _pub(f) else "")
    return s + (" https://doi.org/%s." % f["doi"] if f["doi"] else "")


def fmt_iso690(f):
    names = ["%s, %s" % (a["family"].upper(), _initials(a["given"])) if a["given"] else a["family"].upper()
             for a in f["authors"]]
    au = _join(names, ", ", " and ")
    s = (au + " ") if au else ""
    if f["container"]:
        s += "%s. *%s*, %s" % (f["title"], f["container"], f["year"])
        for label, key in (("vol. ", "volume"), ("no. ", "issue"), ("pp. ", "pages")):
            if f[key]:
                s += ", %s%s" % (label, f[key])
        s += "."
    else:
        s += "*%s*." % f["title"] + (" %s," % _pub(f) if _pub(f) else "") + (" %s." % f["year"] if f["year"] else "")
    return s + (" Access online: https://doi.org/%s" % f["doi"] if f["doi"] else "")


FORMATTERS = {"apa": fmt_apa, "harvard": fmt_harvard, "ieee": fmt_ieee, "mla": fmt_mla,
              "chicago": fmt_chicago, "iso690": fmt_iso690}


def missing_fields(f):
    need = ["authors", "title", "year"]
    if f["container"]:
        need += ["volume", "pages", "doi"]
    return [k for k in need if not f[k]]


def to_ris(f):
    if f["container"] and f["type"].startswith("article"):
        ty = "JOUR"
    elif f["type"] == "book":
        ty = "BOOK"
    else:
        ty = "GEN"
    lines = ["TY  - " + ty]
    for a in f["authors"]:
        lines.append("AU  - " + (("%s, %s" % (a["family"], a["given"])) if a["given"] else a["family"]))
    for tag, key in (("TI", "title"), ("T2", "container"), ("PY", "year"), ("VL", "volume"), ("IS", "issue")):
        if f[key]:
            lines.append("%s  - %s" % (tag, f[key]))
    if f["pages"]:
        sp, _, ep = f["pages"].partition("–")
        lines.append("SP  - " + sp)
        if ep:
            lines.append("EP  - " + ep)
    if f["publisher"]:
        lines.append("PB  - " + f["publisher"])
    if f["doi"]:
        lines.append("DO  - " + f["doi"])
        lines.append("UR  - https://doi.org/" + f["doi"])
    lines.append("ER  - ")
    return "\n".join(lines) + "\n"


def _emit(out):
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


def main(argv=None):
    p = argparse.ArgumentParser(description="DOI to formatted reference and RIS")
    p.add_argument("--doi", action="append", default=[], help="DOI (repeatable)")
    p.add_argument("--csl-file", help="offline: CSL-JSON file (object or list)")
    p.add_argument("--style", choices=STYLES, default="apa")
    p.add_argument("--ris", help="write RIS to this path (its folder must exist)")
    p.add_argument("--overwrite", action="store_true", help="allow replacing an existing RIS file")
    p.add_argument("--version", action="version", version="mdh_refs %s" % VERSION)
    args = p.parse_args(argv)
    if not args.doi and not args.csl_file:
        p.print_usage(sys.stderr)
        return 2
    out = {"tool": "mdh_refs", "version": VERSION, "style": args.style, "references": [],
           "ris_written": None, "warnings": []}
    records, given = [], {}
    try:
        if args.csl_file:
            with open(args.csl_file, encoding="utf-8") as fh:
                data = json.load(fh)
            records += data if isinstance(data, list) else [data]
        for d in args.doi:
            nd = normalise_doi(d)
            given[nd.lower()] = nd
            records.append(fetch_csl(nd))
    except (RefError, OSError, ValueError) as exc:
        out["error"] = str(exc)
        _emit(out)
        return 3
    ris_parts = []
    for i, rec in enumerate(records, 1):
        f = _fields(rec)
        f["doi"] = given.get(f["doi"].lower(), f["doi"])  # keep the DOI exactly as the user gave it
        text = FORMATTERS[args.style](f)
        if args.style == "ieee":
            text = "[%d] %s" % (i, text)
        elif args.style == "iso690":
            text = "%d. %s" % (i, text)
        miss = missing_fields(f)
        if miss:
            out["warnings"].append("%s: missing %s (left out, not invented)"
                                   % (f["doi"] or f["title"][:40], ", ".join(miss)))
        if args.style == "apa":
            lowered = sentence_case(f["title"])[1]
            if lowered:
                out["warnings"].append("%s: title converted to APA 7 sentence case; restore capitals for any proper "
                                       "noun among: %s" % (f["doi"] or f["title"][:40], ", ".join(lowered)))
        out["references"].append({"doi": f["doi"], "text": text, "missing": miss})
        ris_parts.append(to_ris(f))
    if args.ris:
        folder = os.path.dirname(os.path.abspath(args.ris))
        if not os.path.isdir(folder):
            out["warnings"].append("RIS not written: folder does not exist")
        elif os.path.exists(args.ris) and not args.overwrite:
            out["warnings"].append("RIS not written: file exists (use --overwrite)")
        else:
            with open(args.ris, "w", encoding="utf-8", newline="\n") as fh:
                fh.write("\n".join(ris_parts))
            out["ris_written"] = os.path.abspath(args.ris)
    _emit(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
