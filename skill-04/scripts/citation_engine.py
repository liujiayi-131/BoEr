#!/usr/bin/env python3
"""Deterministic helpers for reference & citation management.

Standard-library only. Subcommands:

  scan       Split a manuscript into sentences, heuristically flag claim-bearing
             sentences, and list citation markers.
  renumber   Renumber numeric (order-of-citation) markers [1], [2,5], [1-3] by
             first appearance; print the new text and the old->new mapping.
  dedup      Parse a BibTeX/RIS/JSON reference library, compute dedup keys and
             group duplicate candidates.
  render     Render normalized reference records as GB/T 7714 (numeric) or APA.

All output is deterministic text/JSON; nothing here performs semantic matching,
network lookup, or fabricates fields.
"""
import argparse
import json
import re
import sys
import unicodedata

DOI_RE = re.compile(r"^10\.\d{4,9}/\S+$", re.IGNORECASE)

# --------------------------------------------------------------------------
# shared normalizers
# --------------------------------------------------------------------------

def normalize_whitespace(s):
    return re.sub(r"\s+", " ", (s or "")).strip()

def strip_punct(s):
    return re.sub(r"[.,:;'\"\-_/()\[\]{}，。：；、（）《》「」]+", " ", s or "")

def norm_doi(s):
    s = (s or "").strip().lower()
    s = re.sub(r"^https?://(dx\.)?doi\.org/", "", s, flags=re.I)
    s = re.sub(r"^doi:\s*", "", s, flags=re.I)
    s = re.sub(r"^\s*doi\s*", "", s, flags=re.I)
    return normalize_whitespace(s)

def norm_title(s):
    s = unicodedata.normalize("NFKC", s or "")
    s = s.lower()
    words = strip_punct(s).split()
    if words and words[0] in ("a", "an", "the"):
        words = words[1:]
    return " ".join(words)

def first_author_key(author_str, year):
    """Return 'surname|year' from an author string, tolerant of formats."""
    names = split_authors(author_str)
    if not names:
        return None
    surname, _ = parse_name(names[0])
    surname = unicodedata.normalize("NFKC", surname).lower()
    return f"{surname}|{year}" if surname else None

def author_year_title_key(author_str, year, title):
    f = first_author_key(author_str, year)
    t = norm_title(title)[:24]
    return f"{f}|{t}" if f else f"notitle|{t}"

# --------------------------------------------------------------------------
# scan
# --------------------------------------------------------------------------

CLAIM_PHRASES = [
    r"研究(表明|显示|发现|证实|指出)", r"已有(研究|工作|文献)", r"此前(研究|工作)?",
    r"据报道", r"提出", r"证明", r"发现", r"验证", r"指出", r"认为",
    r"占\s*\d", r"约\s*\d", r"\d+(\.\d+)?\s*%", r"\d{3,}\s*(年|人|次)",
]
CLAIM_RE = re.compile("|".join(CLAIM_PHRASES))
MARKER_RE = re.compile(r"\[([0-9]+(?:\s*[,，]\s*[0-9]+)*)\s*(?:[–—-]\s*([0-9]+))?\]")

def split_sentences(text):
    # Keep terminators attached; split Chinese/English full stops and newlines.
    parts = re.split(r"(?<=[。！？.!?])\s*|\n+", text)
    return [p.strip() for p in parts if p.strip()]

def scan_manuscript(path):
    text = open(path, encoding="utf-8", errors="replace").read()
    sentences = split_sentences(text)
    out = []
    for i, s in enumerate(sentences):
        markers = [m.group(0) for m in MARKER_RE.finditer(s)]
        flag = bool(CLAIM_RE.search(s))
        has_number = bool(re.search(r"\d", s))
        out.append({
            "index": i + 1,
            "sentence": s,
            "needs_citation_candidate": flag and has_number,
            "existing_markers": markers,
        })
    return {"sentences": out, "sentence_count": len(out)}

# --------------------------------------------------------------------------
# renumber
# --------------------------------------------------------------------------

def expand_marker(inner):
    """Expand marker body '2,3,5-7' into a sorted list of ints."""
    nums = set()
    for part in re.split(r"[,，]", inner):
        part = part.strip()
        m = re.fullmatch(r"(\d+)\s*[–—-]\s*(\d+)", part)
        if m:
            a, b = int(m.group(1)), int(m.group(2))
            if a > b:
                a, b = b, a
            nums.update(range(a, b + 1))
        elif re.fullmatch(r"\d+", part):
            nums.add(int(part))
    return sorted(nums)

def group_ascending(nums):
    """Return a compact '1,2-4' style body string for ascending ints."""
    nums = sorted(set(nums))
    if not nums:
        return ""
    ranges = []
    start = prev = nums[0]
    for n in nums[1:]:
        if n == prev + 1:
            prev = n
        else:
            ranges.append((start, prev))
            start = prev = n
    ranges.append((start, prev))
    parts = []
    for a, b in ranges:
        parts.append(str(a) if a == b else f"{a}-{b}")
    return ",".join(parts)

def renumber_text(text):
    mapping = {}
    next_num = 1

    def replace(m):
        nonlocal next_num
        expanded = expand_marker(m.group(1))
        new_nums = []
        for old in expanded:
            if old not in mapping:
                mapping[old] = next_num
                next_num += 1
            new_nums.append(mapping[old])
        return "[" + group_ascending(new_nums) + "]"

    new_text = MARKER_RE.sub(replace, text)
    return new_text, mapping

def renumber_file(path):
    text = open(path, encoding="utf-8", errors="replace").read()
    new_text, mapping = renumber_text(text)
    return {"manuscript": new_text, "old_to_new": {str(k): v for k, v in mapping.items()},
            "note": "renumbered by first appearance; consecutive runs joined with '-'"}

# --------------------------------------------------------------------------
# dedup
# --------------------------------------------------------------------------

def parse_bibtex(text):
    """Tolerant BibTeX parser: returns a list of dicts."""
    entries = []
    # entry header: @type{key,
    header_re = re.compile(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", re.I)
    pos = 0
    n = len(text)
    while True:
        m = header_re.search(text, pos)
        if not m:
            break
        etype, key = m.group(1).lower(), m.group(2)
        # find matching close brace accounting for nesting
        start = m.end()
        depth = 1
        i = start
        while i < n and depth > 0:
            if text[i] == "{":
                depth += 1
            elif text[i] == "}":
                depth -= 1
            i += 1
        body = text[start:i - 1]
        pos = i
        rec = {"_key": key, "_type": etype}
        # fields: name = {value} or "value" or bare value
        field_re = re.compile(r"([A-Za-z0-9_\-]+)\s*=\s*(?:\{([^{}]*)\}|\"([^\"]*)\"|([^,]+))")
        for fm in field_re.finditer(body):
            name = fm.group(1).lower()
            val = fm.group(2) if fm.group(2) is not None else (fm.group(3) if fm.group(3) is not None else fm.group(4))
            val = re.sub(r"\s+", " ", val.strip().replace("\n", " ")).strip()
            val = re.sub(r"[{}]", "", val)
            rec[name] = val
        entries.append(rec)
    return entries

def parse_ris(text):
    entries = []
    cur = {}
    for raw in text.splitlines():
        line = raw.rstrip("\n")
        if line.startswith("ER  -") and cur:
            entries.append(cur)
            cur = {}
            continue
        m = re.match(r"^([A-Z0-9]{2})\s+-\s?(.*)$", line)
        if m:
            tag, val = m.group(1).upper(), m.group(2).strip()
            if tag == "TY" and not cur:
                cur = {"_type": val.lower()}
            elif tag == "ID":
                cur.setdefault("_key", val)
            else:
                cur.setdefault(tag, []).append(val)
    if cur:
        entries.append(cur)
    out = []
    for e in entries:
        rec = {"_key": e.get("_key", ""), "_type": e.get("_type", "")}
        mapping = {"AU": "author", "TI": "title", "T1": "title", "JO": "journal",
                   "JF": "journal", "T2": "journal", "PY": "year", "VL": "volume",
                   "IS": "issue", "SP": "pages", "EP": "pages", "DO": "doi",
                   "PB": "publisher"}
        for tag, vals in e.items():
            if tag.startswith("_") or tag in ("TY", "ID"):
                continue
            name = mapping.get(tag, tag.lower())
            if name == "author":
                rec[name] = "; ".join(vals)
            elif name == "pages":
                parts = [v for v in vals if v]
                rec[name] = "-".join(parts) if parts else ""
            elif vals:
                rec[name] = vals[0]
        out.append(rec)
    return out

def dedup_keys(rec):
    doi = norm_doi(rec.get("doi", ""))
    title = rec.get("title", "") or rec.get("title_zh", "")
    author = rec.get("author", "")
    year = rec.get("year", "")
    return {
        "doi_key": doi or None,
        "title_key": norm_title(title) if title else None,
        "aty_key": author_year_title_key(author, year, title) if (author and year) else None,
    }

def dedup(entries):
    groups = {}
    for i, rec in enumerate(entries):
        k = dedup_keys(rec)
        key = k["doi_key"] or k["title_key"] or k["aty_key"] or f"_unkeyed_{i}"
        groups.setdefault(key, []).append(i)
    out = []
    for gid, (key, idxs) in enumerate(groups.items(), 1):
        members = []
        for i in idxs:
            r = entries[i]
            members.append({"index": i, "key": r.get("_key", ""), "title": r.get("title", ""),
                            "author": r.get("author", ""), "year": r.get("year", ""), "doi": r.get("doi", "")})
        canonical = entries[idxs[0]].copy()
        canonical["reference_id"] = f"r{gid}"
        basis = "doi" if (key.startswith("10.") or (members and members[0].get("doi"))) else ("title" if norm_title(entries[idxs[0]].get("title", "")) else "author-year-title")
        out.append({"reference_id": f"r{gid}", "canonical": canonical, "members": members,
                    "merge_basis": basis, "member_count": len(members)})
    return out

# --------------------------------------------------------------------------
# render
# --------------------------------------------------------------------------

def split_authors(author_str):
    """Split an author string into per-person chunks across common separators."""
    a = normalize_whitespace(author_str or "")
    if not a:
        return []
    a = re.sub(r"\s+and\s+", ";", a, flags=re.I)
    a = a.replace("；", ";").replace("，", ";").replace("、", ";")
    return [c.strip() for c in a.split(";") if c.strip()]


def parse_name(chunk):
    """Return (surname, given) tolerating 'Surname, Given' and 'Given Surname'."""
    chunk = re.sub(r"\s+", " ", chunk.strip().strip(","))
    if "," in chunk:
        surname, given = chunk.split(",", 1)
        return surname.strip(), given.strip()
    ws = chunk.split()
    if len(ws) >= 2:
        return ws[-1], " ".join(ws[:-1])
    return chunk, ""


def initials(given, sep=" ", dot=""):
    return sep.join(w[0].rstrip(".") + dot for w in given.split() if w)


def _authors_apa(author_str):
    names = split_authors(author_str)
    if not names:
        return ""
    out = []
    for n in names:
        surname, given = parse_name(n)
        init = initials(given, sep=" ", dot=".")
        out.append(f"{surname}, {init}" if init else surname)
    if len(out) == 1:
        return out[0]
    return ", ".join(out[:-1]) + ", & " + out[-1]


def _authors_gb(author_str):
    names = split_authors(author_str)
    if not names:
        return ""
    out = []
    for n in names:
        surname, given = parse_name(n)
        init = initials(given, sep=" ", dot="")
        rendered = f"{surname} {init}".strip() if init else surname
        # Uppercase only ASCII letters so Chinese full names stay intact.
        rendered = "".join(ch.upper() if ch.isascii() and ch.isalpha() else ch for ch in rendered)
        out.append(rendered)
    return ", ".join(out)

TYPE_GB = {"article": "J", "journal": "J", "book": "M", "inproceedings": "C", "conference": "C",
           "phdthesis": "D", "mastersthesis": "D", "techreport": "R", "misc": "EB/OL",
           "patent": "P", "standard": "S", "JOUR": "J", "BOOK": "M", "CONF": "C",
           "CPAPER": "C", "THES": "D", "RPRT": "R", "PAT": "P", "STAND": "S", "ELEC": "EB/OL", "WEB": "EB/OL"}

def render_gb(rec):
    authors = _authors_gb(rec.get("author", ""))
    title = normalize_whitespace(rec.get("title", "") or rec.get("title_zh", ""))
    rtype = TYPE_GB.get((rec.get("_type") or rec.get("type") or "article").lower(), "J")
    year = rec.get("year", "")
    lead = f"{authors}. {title}" if authors else title
    if rtype == "J":
        journal = rec.get("journal", "")
        vol = rec.get("volume", "")
        issue = rec.get("issue", "") or rec.get("number", "")
        pages = rec.get("pages", "")
        vi = f"{vol}({issue})" if issue else vol
        loc = ": ".join(x for x in [vi, pages] if x)
        tail = ", ".join(x for x in [journal, year, loc] if x)
        return f"{lead}[J]. {tail}."
    if rtype == "M":
        publisher = rec.get("publisher", "")
        tail = ", ".join(x for x in [publisher, year] if x)
        return f"{lead}[M]. {tail}."
    if rtype == "C":
        book = rec.get("journal", "") or rec.get("booktitle", "")
        tail = ", ".join(x for x in [book, year] if x)
        return f"{lead}[C]//{tail}." if book else f"{lead}[C]. {year}."
    if rtype == "D":
        return f"{lead}[D]. {year}."
    if rtype == "EB/OL":
        url = rec.get("url", "")
        tail = ", ".join(x for x in [year, url] if x)
        return f"{lead}[EB/OL]. {tail}."
    return f"{lead}[{rtype}]. {year}."

def render_apa(rec):
    authors = _authors_apa(rec.get("author", ""))
    title = normalize_whitespace(rec.get("title", "") or rec.get("title_zh", ""))
    year = rec.get("year", "")
    journal = rec.get("journal", "")
    vol = rec.get("volume", "")
    issue = rec.get("issue", "") or rec.get("number", "")
    pages = re.sub(r"\s*-\s*", "–", rec.get("pages", ""))
    doi = rec.get("doi", "")
    head = f"{authors} ({year}). {title}." if authors else f"{title} ({year})."
    if journal:
        vi = f", {vol}({issue})" if issue else (f", {vol}" if vol else "")
        pp = f", {pages}" if pages else ""
        dl = f". https://doi.org/{norm_doi(doi)}" if doi else ""
        return f"{head} {journal}{vi}{pp}{dl}"
    return head

# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def main():
    p = argparse.ArgumentParser(description="Reference & citation management helpers")
    sub = p.add_subparsers(dest="cmd", required=True)

    sp = sub.add_parser("scan", help="flag claim sentences and list citation markers")
    sp.add_argument("--manuscript", required=True)

    rp = sub.add_parser("renumber", help="renumber numeric citations by first appearance")
    rp.add_argument("--manuscript", required=True)

    dp = sub.add_parser("dedup", help="group duplicate reference candidates")
    dp.add_argument("--refs", required=True)
    dp.add_argument("--format", choices=["bibtex", "ris", "json"], required=True)

    gp = sub.add_parser("render", help="render normalized references")
    gp.add_argument("--refs", required=True, help="JSON file from dedup (list of {canonical:...})")
    gp.add_argument("--style", choices=["gb7714-numeric", "apa"], required=True)

    args = p.parse_args()

    if args.cmd == "scan":
        print(json.dumps(scan_manuscript(args.manuscript), ensure_ascii=False, indent=2))
    elif args.cmd == "renumber":
        print(json.dumps(renumber_file(args.manuscript), ensure_ascii=False, indent=2))
    elif args.cmd == "dedup":
        text = open(args.refs, encoding="utf-8", errors="replace").read()
        if args.format == "bibtex":
            entries = parse_bibtex(text)
        elif args.format == "ris":
            entries = parse_ris(text)
        else:
            entries = json.loads(text)
        print(json.dumps(dedup(entries), ensure_ascii=False, indent=2))
    elif args.cmd == "render":
        data = json.load(open(args.refs, encoding="utf-8"))
        recs = [d["canonical"] for d in data] if isinstance(data, list) and data and "canonical" in data[0] else data
        fn = render_gb if args.style == "gb7714-numeric" else render_apa
        lines = []
        for i, r in enumerate(recs, 1):
            body = fn(r)
            lines.append(f"[{i}] {body}" if args.style == "gb7714-numeric" else body)
        print("\n".join(lines))

if __name__ == "__main__":
    main()
