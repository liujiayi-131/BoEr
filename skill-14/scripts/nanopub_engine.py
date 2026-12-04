#!/usr/bin/env python3
"""nanopub_engine.py — Deterministic helpers for Nanopublication assertion mining.

Stdlib only. Run: python3 nanopub_engine.py <subcommand> --help
Subcommands:
  validate   Check required fields, ID uniqueness, controlled vocab, enums, non-empty evidence.
  genid      Generate stable counts of nanopub IDs (deterministic, content-agnostic).
  normalize  Lowercase/strip DOI and identifiers; render explicit nulls for missing metadata.
  lint       Deterministic granularity/quality heuristics (adverbial split signals, broad claims,
             missing qualifiers, missing locators); reports suggestions, never mutates data.
"""
import argparse
import json
import re
import sys
import uuid
from pathlib import Path

RELATIONS = {
    "has_property", "has_value", "is_a", "exhibits", "expresses", "lacks",
    "increases", "decreases", "affects", "correlates_with", "causes", "reduces",
    "inhibits", "activates", "binds_to", "predicts", "depends_on",
    "is_more_effective_than", "is_superior_to", "is_equivalent_to",
    "is_comparable_to", "precedes", "follows", "is_part_of", "is_located_in",
    "was_measured_by", "was_validated_on", "was_tested_in", "uses",
    "was_analyzed_with", "is_supported_by", "is_consistent_with",
    "contradicts", "fails_to_replicate",
}
MODALITIES = {"factual", "reported", "hypothetical", "negative", "counterfactual", "background"}
POLARITIES = {"positive", "negative"}
CONFIDENCE_BASES = {"direct_quote", "direct_paraphrase", "inference", "reported"}
EVIDENCE_TYPES = {"direct", "indirect", "assumption"}

# Coordination / causal / concessive / comparative markers used only as deterministic
# heuristics. They mirror docs/DECOMPOSITION_RULES.md; final decision rests with the agent.
# Note: single-character 和/与 are omitted because they double as relation prepositions
# (X 与 Y 相关 / 与…一致 / 与…结合); only unambiguous coordination markers are matched.
COORD_MARKERS = ["并且", "以及", "而且", "同时", " as well as ", " in addition", " and ",
                 " moreover", " furthermore"]
CAUSAL_MARKERS = ["因为", "因此", "导致", "由于", "所以", " because ", " therefore", " due to",
                  " lead to", " leads to", " led to"]
CONCESSIVE_MARKERS = ["但", "然而", "尽管", "虽然", " but ", " however", " although", " while "]
COMPARE_MARKERS = ["比", "优于", " compared", " than ", " superior"]
QUALIFIER_HINTS = ["p<", "p <", "p=", "p =", "n=", "n =", "95% ci", "95% ci", "ci:", "置信区间",
                   " odds ratio", "hr=", "rr=", "effect size"]

NUMBER_RE = re.compile(r"\d")


def _load(path: Path):
    with open(path, "r", encoding="utf-8") as fh:
        text = fh.read()
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        print(json.dumps({"status": "invalid_json", "path": str(path),
                          "error": f"line {exc.lineno} col {exc.colno}: {exc.msg}"},
                         ensure_ascii=False, indent=2))
        raise SystemExit(2)


def _iter_assertions(data):
    nps = data.get("nanopublications") or []
    for i, np_ in enumerate(nps):
        a = np_.get("assertion") or {}
        a = dict(a)
        a.setdefault("_np_index", i)
        a.setdefault("_np_id", np_.get("np_id"))
        yield np_, a


def cmd_validate(args):
    data = _load(Path(args.in_))
    errors = []
    warnings = []

    required_top = ("case_id", "status", "paper", "nanopublications")
    for k in required_top:
        if k not in data:
            errors.append(f"top-level missing required key: {k}")
    if data.get("status") not in ("success", "partial", "failed", None):
        errors.append(f"status must be success|partial|failed, got {data.get('status')!r}")

    paper = data.get("paper") or {}
    for k in ("id", "title", "authors", "source_file"):
        if k not in paper:
            errors.append(f"paper missing required key: {k}")

    if not isinstance(data.get("nanopublications"), list):
        errors.append("nanopublications must be a list")
    else:
        seen_np = set()
        seen_a = set()
        for idx, (np_, a) in enumerate(_iter_assertions(data)):
            np_id = np_.get("np_id")
            a_id = a.get("id")
            if not np_id:
                errors.append(f"nanopublications[{idx}] missing np_id")
            elif np_id in seen_np:
                errors.append(f"duplicate np_id: {np_id}")
            else:
                seen_np.add(np_id)
            if not a_id:
                errors.append(f"nanopublications[{idx}] assertion missing id")
            elif a_id in seen_a:
                errors.append(f"duplicate assertion.id: {a_id}")
            else:
                seen_a.add(a_id)

            for k in ("text", "subject", "relation", "object"):
                if not a.get(k):
                    errors.append(f"nanopublications[{idx}].assertion missing {k}")
            if a.get("relation") and a["relation"] not in RELATIONS:
                errors.append(f"nanopublications[{idx}] relation not in vocab: {a.get('relation')!r}")
            for field, enum in (("modality", MODALITIES), ("polarity", POLARITIES),
                                ("confidence_basis", CONFIDENCE_BASES)):
                v = a.get(field)
                if v and v not in enum:
                    errors.append(f"nanopublications[{idx}] {field}={v!r} not in {sorted(enum)}")

            ev = np_.get("evidence") or {}
            if not ev.get("quote"):
                errors.append(f"nanopublications[{idx}] evidence.quote is empty")
            if ev.get("evidence_type") and ev["evidence_type"] not in EVIDENCE_TYPES:
                errors.append(f"nanopublications[{idx}] evidence_type invalid: {ev.get('evidence_type')!r}")
            if ev.get("evidence_type") in ("indirect", "assumption") and not ev.get("reason"):
                errors.append(f"nanopublications[{idx}] {ev['evidence_type']} evidence missing reason")
            if not isinstance(ev.get("location"), dict):
                errors.append(f"nanopublications[{idx}] evidence.location must be an object")

            checks = np_.get("checks") or {}
            for ck in ("granularity_ok", "evidence_sufficient", "relation_valid",
                       "subject_unambiguous", "source_traceable"):
                if ck not in checks:
                    warnings.append(f"nanopublications[{idx}] checks missing {ck}")

    result = {"status": "ok" if not errors else "invalid", "errors": errors, "warnings": warnings,
              "nanopublications": len(data.get("nanopublications") or [])}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if errors else 0


def cmd_genid(args):
    ids = [f"np-{uuid.uuid4().hex[:13]}" for _ in range(int(args.count))]
    print(json.dumps({"ids": ids}, indent=2))
    return 0


def cmd_normalize(args):
    data = _load(Path(args.in_))
    touched = 0

    def _norm_identifiers(identifiers):
        nonlocal touched
        out = {}
        for k, v in (identifiers or {}).items():
            if isinstance(v, str):
                nv = v.strip()
                if k == "doi":
                    nv = nv.lower().replace(" ", "")
                    if nv.startswith("https://doi.org/"):
                        nv = nv[len("https://doi.org/"):]
                    elif nv.startswith("http://doi.org/"):
                        nv = nv[len("http://doi.org/"):]
                    elif nv.startswith("doi:"):
                        nv = nv[4:]
                if nv != v:
                    touched += 1
                out[k] = nv
            elif v is None:
                out[k] = None
        return out

    paper = data.get("paper") or {}
    paper["identifiers"] = _norm_identifiers(paper.get("identifiers"))
    for k in ("authors", "title"):
        v = paper.get(k)
        if isinstance(v, str):
            nv = v.strip()
            if nv != v:
                paper[k] = nv
                touched += 1
        elif isinstance(v, list):
            paper[k] = [str(x).strip() for x in v]

    print(json.dumps({"status": "ok", "normalized_fields": touched}, ensure_ascii=False, indent=2))
    return 0


def _has_any(text, markers):
    t = text.lower()
    return [m for m in markers if m.lower() in t]


def cmd_lint(args):
    data = _load(Path(args.in_))
    issues = []
    for _, a in _iter_assertions(data):
        np_id = a.get("_np_id")
        text = a.get("text", "")
        coord = _has_any(text, COORD_MARKERS)
        causal = _has_any(text, CAUSAL_MARKERS)
        concessive = _has_any(text, CONCESSIVE_MARKERS)
        compare = _has_any(text, COMPARE_MARKERS)
        if coord:
            issues.append({"np_id": np_id, "check": "granularity_possible_split",
                           "reason": f"coordination markers present: {coord}"})
        if causal:
            issues.append({"np_id": np_id, "check": "granularity_possible_causal",
                           "reason": f"causal markers present: {causal}"})
        if concessive:
            issues.append({"np_id": np_id, "check": "granularity_possible_concessive",
                           "reason": f"concessive markers present: {concessive}"})
        if compare and (not a.get("qualifiers")):
            issues.append({"np_id": np_id, "check": "comparison_missing_qualifiers",
                           "reason": f"comparative markers present without qualifiers: {compare}"})

        # Broad claim heuristic: strong universal quantifiers without scope/conditions.
        if re.search(r"\b(all|always|never|every|完全|总是|从不|普遍)\b", text, re.I) \
                and not a.get("scope") and not a.get("conditions"):
            issues.append({"np_id": np_id, "check": "possible_overbroad_assertion",
                           "reason": "universal quantifier without scope/conditions"})

        # Numeric/statistical claim without qualifiers.
        if NUMBER_RE.search(text) and not a.get("qualifiers"):
            issues.append({"np_id": np_id, "check": "quantitative_claim_missing_qualifiers",
                           "reason": "assertion contains numbers but no qualifiers"})

        if not a.get("confidence_basis"):
            issues.append({"np_id": np_id, "check": "missing_confidence_basis",
                           "reason": "confidence_basis unset"})

    # Locator checks need the parent nanopublication.
    for np_ in (data.get("nanopublications") or []):
        ev = np_.get("evidence") or {}
        loc = ev.get("location") or {}
        if not any(loc.values()):
            issues.append({"np_id": np_.get("np_id"), "check": "missing_evidence_location",
                           "reason": "no location fields populated"})

    summary = {
        "checked": len(data.get("nanopublications") or []),
        "issues": len(issues),
        "by_check": {},
    }
    for it in issues:
        summary["by_check"][it["check"]] = summary["by_check"].get(it["check"], 0) + 1
    print(json.dumps({"summary": summary, "issues": issues}, ensure_ascii=False, indent=2))
    return 0


def cmd_scaffold(args):
    case = _load(Path(args.case))
    case_id = case.get("case_id") or case.get("id") or ""
    contract = case.get("output_contract") or case.get("contract") or {}
    if isinstance(contract, dict):
        contract_out = {k: ([] if isinstance(v, list) else None) for k, v in contract.items()}
    elif isinstance(contract, list):
        contract_out = [None] * len(contract)
    else:
        contract_out = contract
    skeleton = {
        "case_id": case_id,
        "status": "partial",
        "output_contract": contract_out,
        "paper": {
            "id": "np-paper-1", "title": "", "authors": [], "year": None,
            "venue": None, "version": None,
            "identifiers": {"doi": None, "arxiv": None, "pmid": None},
            "source_file": "",
        },
        "nanopublications": [],
        "quality_report": {
            "checked": 0, "passed": 0, "granularity_ok": 0, "evidence_sufficient": 0,
            "relation_valid": 0, "subject_unambiguous": 0, "source_traceable": 0, "issues": [],
        },
        "change_record": [], "uncertainty": [], "material_gaps": [],
        "limits": "scaffold generated; fill assertions and evidence before marking success",
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(skeleton, fh, ensure_ascii=False, indent=2)
    print(json.dumps({
        "status": "ok", "out": str(out), "case_id": case_id,
        "output_contract_keys": list(contract_out.keys()) if isinstance(contract_out, dict) else None,
    }, ensure_ascii=False, indent=2))
    return 0


def cmd_gain(args):
    cmp_ = _load(Path(args.comparison))
    granularity_delta = 0
    evidence_delta = 0
    trace_delta = 0
    for p in cmp_.get("passages") or []:
        b = p.get("baseline") or {}
        s = p.get("skill_output") or {}
        granularity_delta += int(s.get("assertion_count") or 0) - int(b.get("assertion_count") or 0)
        evidence_delta += int(s.get("evidence_bound") or 0)
        trace_delta += int(s.get("location_traced") or 0)
    print(json.dumps({
        "status": "ok",
        "gain": {
            "assertion_granularity_delta": granularity_delta,
            "evidence_binding_delta": evidence_delta,
            "traceability_delta": trace_delta,
            "passages": len(cmp_.get("passages") or []),
        },
    }, ensure_ascii=False, indent=2))
    return 0


def main(argv):
    parser = argparse.ArgumentParser(prog="nanopub_engine.py")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("validate", help="validate result.json")
    p.add_argument("--in", dest="in_", required=True)
    p.set_defaults(func=cmd_validate)

    p = sub.add_parser("genid", help="generate stable nanopub ids")
    p.add_argument("--count", default=5, type=int)
    p.set_defaults(func=cmd_genid)

    p = sub.add_parser("normalize", help="normalize identifiers/metadata")
    p.add_argument("--in", dest="in_", required=True)
    p.set_defaults(func=cmd_normalize)

    p = sub.add_parser("lint", help="deterministic granularity/quality heuristics")
    p.add_argument("--in", dest="in_", required=True)
    p.set_defaults(func=cmd_lint)

    p = sub.add_parser("scaffold", help="generate result.json skeleton from case.json")
    p.add_argument("--case", required=True)
    p.add_argument("--out", required=True)
    p.set_defaults(func=cmd_scaffold)

    p = sub.add_parser("gain", help="compute gain deltas from comparison.json")
    p.add_argument("--comparison", required=True)
    p.set_defaults(func=cmd_gain)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))