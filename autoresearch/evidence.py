"""Content checks shared by worker ingestion and gate reads. Never run commands in reports."""

from __future__ import annotations

import datetime as dt
from pathlib import Path
import re
import shlex


def _text(value):
    return isinstance(value, str) and value.strip().casefold() not in {
        "", "-", "?", "none", "n/a", "tbd", "todo", "null", "unknown",
    }


def _compact(value):
    # Case, signs and quantifiers in mathematical statements are significant.
    return " ".join(value.split())


def _doi(value):
    if not isinstance(value, str):
        return ""
    raw = re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "", value.strip().casefold())
    return raw if re.fullmatch(r"10\.\d{4,9}/\S+", raw) else ""


def _g2_detail(value, minimum=16, *, claim=None):
    """Screen out placeholders and padding. Mathematical validity still needs review."""
    if not _text(value):
        return False
    detail = _compact(value).casefold()
    if claim:
        detail = detail.replace(_compact(claim).casefold().rstrip(".。"), "")
    words = set(re.findall(r"[^\W_]+", detail))
    # A generic assurance cannot supply the missing step or the basis of a check.
    words -= {"pass", "passed", "ok", "none", "placeholder", "todo", "tbd", "found",
              "the", "is", "are", "there", "it", "all", "by", "no", "issue", "issues",
              "objection", "objections", "substantive", "remain", "remains", "claim", "proof",
              "conclusion", "result", "correct", "obvious", "obviously", "inspection",
              "appears", "sound", "valid", "clear", "clearly", "trivial", "trivially"}
    content = "".join(words)
    # Count Han characters twice so concise Chinese explanations need no spaces.
    han = len(re.findall(r"[\u3400-\u9fff]", content))
    return (len(content) + han >= minimum and len(set(content)) >= 4
            and (han > 0 or len(words) >= 2))


def report_errors(ar, pid, role, data):
    """Validate a result without rejecting honest negative findings as malformed."""
    errors = ar.validate(data, ar.SCHEMAS / ar.ROLES[role]["schema"])
    if errors:
        return errors
    if not _text(pid) or data["project_id"] != pid:
        return [f"expected project_id {pid!r}"]

    def require(condition, why):
        if not condition:
            errors.append(why)

    if role in ("prove", "speedtest"):
        if data["status"] == "PROVED":
            require(_text(data["proof_note_path"]), "missing proof_note_path")
            claims = data["main_claims"]
            require(claims and all(map(_text, claims)), "PROVED needs nonempty main_claims")
            require(not data["open_gaps"], "PROVED with open_gaps")
        else:
            require(any(map(_text, data["open_gaps"])), "record the unresolved obstacle in open_gaps")
    elif role == "weigh":
        if data["verdict"] == "EXTEND":
            require(_text(data["next_target"]), "EXTEND requires a specific next_target")
        if data["verdict"] == "BANK_AS_LOWER":
            require(data["projected_level_as_is"] in {"L0", "L1", "L2"},
                    "BANK_AS_LOWER requires an L0 to L2 projected level")
        if data["verdict"] == "L3_READY":
            require(ar.LEVEL_ORDER[data["projected_level_as_is"]] >= 3 and not data["gaps_to_L3"],
                    "L3_READY inconsistent with projected level or gaps_to_L3")
            require(_text(data["projected_venue_as_is"]) and any(
                re.search(r"10\.\d{4,9}/\S+", paper) for paper in data["comparable_l3_papers"]),
                "L3_READY needs a venue and comparable paper with DOI")
    elif role == "verify" and data["verdict"] == "PASS":
        require(_text(data["method"]) and len(data["method"].strip()) > 1
                and _g2_detail(data["independence_statement"], 12),
                "explain method and independent verification")
        require(not data["coverage_gaps"], "PASS with unresolved coverage_gaps")
        proofs = data.get("proof_checks", [])
        require(data["checks"] or proofs, "no computational or independent proof checks")
        for i, check in enumerate(data["checks"]):
            require(check["result"] == "PASS" and check["exit_code"] == 0,
                    f"checks[{i}] requires result PASS and exit_code 0")
            try:
                named = Path(check["script"])
                args = shlex.split(check["command"])
                require(bool(named.name) and any(Path(x) == named for x in args),
                        f"checks[{i}] command must identify the recorded script")
            except ValueError:
                require(False, f"checks[{i}] invalid command")
            require(all(_text(check[k]) for k in ("claim", "script", "command", "decisive_output")),
                    f"checks[{i}] missing reproducible evidence")
            if check.get("coverage") == "EXHAUSTIVE":
                require(_g2_detail(check.get("coverage_argument"), claim=check["claim"]),
                        f"checks[{i}] needs a coverage_argument explaining the full domain and reduction")
        seen = set()
        for i, check in enumerate(proofs):
            derivation = _compact(check["derivation"])
            claim = _compact(check["claim"])
            require(check["result"] == "PASS" and _text(claim) and _g2_detail(derivation, claim=claim),
                    f"proof_checks[{i}] needs an independent passing derivation beyond the claim")
            require(derivation not in seen, f"proof_checks[{i}] duplicates a derivation")
            seen.add(derivation)
    elif role in ("redteam", "redteam2") and data["verdict"] == "PASS":
        require(not any(x["severity"] in ("MAJOR", "FATAL") for x in data["correctness_issues"]),
                "PASS with open MAJOR/FATAL issues")
        require(not data["scope_or_quantifier_gaps"] and not data["required_fixes"],
                "PASS with unresolved scope gaps or required fixes")
        require(_g2_detail(data["strongest_objection"], 12),
                "strongest_objection must describe the specific objection examined")
    elif role == "scope" and data["verdict"] != "KILL":
        require(data["known_result"] != "FULL", "FULL prior coverage requires KILL")
        for key in ("original_target", "significance_after_scope", "trace_summary_zh"):
            require(_text(data[key]), f"missing {key}")
        for key in ("final_theorems", "search_queries"):
            require(data[key] and all(map(_text, data[key])), f"empty {key}")
        changed = any(c["severity"] in ("MAJOR", "DECISIVE") for c in data["scope_changes"])
        require(changed == data["scope_changed"] and all(_text(c["description"]) for c in data["scope_changes"]),
                "scope_changed inconsistent with recorded scope changes")
        require(data["known_result"] != "PARTIAL" or data["closest_prior"],
                "PARTIAL requires closest_prior evidence")
        for hit in data["closest_prior"]:
            require(all(map(_text, hit.values())) and
                    (_doi(hit["link"]) or re.fullmatch(r"https?://\S+", hit["link"])),
                    "closest_prior needs citation, URL or DOI, statement and difference")
    elif role == "calibrate" and data["overall_publishability"] != "NOT_PUBLISHABLE_AS_IS":
        require(_text(data["paper_archetype"]) and len(data["venue_evaluations"]) >= 2,
                "calibration needs paper archetype and >=2 venue evaluations")
        for row in data["venue_evaluations"]:
            require(all(map(_text, row.values())), "incomplete journal evaluation")
        for key in ("recommended_primary_venue", "recommended_fallback_venue"):
            require(_text(data[key]), f"missing {key}")
    elif role in ("referee", "referee_draft") and data["recommendation"] != "REJECT":
        require(all(_text(data[k]) for k in ("journal", "summary", "novelty_assessment", "significance_assessment")),
                "missing journal or substantive referee assessment")
        if data["recommendation"] in ("ACCEPT", "MINOR_REVISION"):
            require(not data["major_concerns"], "positive recommendation with major concerns")
    return errors


def _precedent(pid, data):
    if not isinstance(data, dict) or data.get("project_id") != pid or not _text(data.get("query")):
        return False
    cr, nla = data.get("crossref"), data.get("open_problems_nla")
    if not isinstance(cr, dict) or not isinstance(nla, dict):
        return False
    items = cr.get("items")
    return (cr.get("status") == "ok" and isinstance(items, list) and bool(items)
            and cr.get("count", len(items)) == len(items)
            and all(isinstance(x, dict) and _text(x.get("title")) for x in items)
            and nla.get("status") in ("ok", "unavailable"))


def current_precedent(pid, d, report):
    """A follow-up question may have its own search. Do not reuse it for the parent."""
    if not _precedent(pid, report):
        return False
    if not (d / "CONTINUATION.md").is_file():
        return True
    query = d / "precedent_query.txt"
    return query.is_file() and _compact(report["query"]) == _compact(query.read_text(encoding="utf-8"))


def _proof_matches(ar, d, doc, report):
    if not doc or not doc.is_file():
        return False
    named = Path(report["proof_note_path"])
    if not any((root / named).resolve() == doc.resolve() for root in (d, ar.ROOT)):
        return False
    note = _compact(doc.read_text(encoding="utf-8"))
    return (_text(note) and ar.TEMPLATE_MARKER not in note
            and all(_compact(claim) in note for claim in report["main_claims"]))


def _script_exists(ar, d, name, report):
    for base in (d, ar.ROOT, d / "verify"):
        source = (base / name).resolve()
        if source.is_relative_to((d / "verify").resolve()) and source.is_file():
            return 0 < source.stat().st_size and source.stat().st_mtime_ns <= report.stat().st_mtime_ns
    return False


def _terms(value):
    # Exclude common filler. Lexical overlap is only a relevance screen, not editorial judgment.
    return set(re.findall(r"[^\W_]{3,}", value.casefold())) - {
        "and", "for", "with", "the", "from", "that", "this", "are", "new", "problem", "problems",
        "theorem", "theorems", "results", "using", "some", "general", "over", "under",
    }


def _benchmarks(ar, d, check):
    """Index usable papers by ISSN, excluding repeated DOI and indiscriminate latest-issue filler."""
    journals, owners = {}, {}
    year = dt.date.today().year
    for path in sorted(d.glob("bench_*.json")):
        data = ar.read_json(path)
        if not isinstance(data, dict) or not isinstance(data.get("journal"), dict):
            check(False, f"{path.name}: malformed benchmark")
            continue
        journal, works, query = data["journal"], data.get("works"), data.get("query")
        if not (all(_text(journal.get(k)) for k in ("title", "issn", "publisher"))
                and isinstance(works, list) and _text(query)):
            check(False, f"{path.name}: missing journal metadata, query or works")
            continue
        issn = _issn(journal["issn"])
        if not re.fullmatch(r"\d{7}[\dX]", issn) or issn in journals:
            check(False, f"{path.name}: invalid or duplicate ISSN")
            continue
        papers = {}
        terms = _terms(query)
        for work in works:
            if not isinstance(work, dict):
                continue
            doi = _doi(work.get("doi"))
            date = str(work.get("published", work.get("year", "")))
            title = work.get("title")
            if not doi or not _text(title) or not re.fullmatch(r"\d{4}(?:-\d{1,2}){0,2}", date):
                continue
            if not 2024 <= int(date[:4]) <= year or work.get("source") != "query":
                continue
            if work.get("relevant") is False or not terms.intersection(_terms(f"{title} {work.get('abstract') or ''}")):
                continue
            if owners.setdefault(doi, issn) != issn:
                check(False, f"{path.name}: DOI {doi} repeated across journals")
                continue
            papers[doi] = _compact(title).casefold()
        journals[issn] = journal, papers, path
    return journals


def _issn(value):
    return value.strip().replace("-", "").upper()


def _venue(ar, name):
    """Avoid substring matches such as 'Journal of X' in 'Other Journal of X'."""
    row = ar.venue_row(name)
    if row:
        aliases = [row["name"], row.get("openalex", {}).get("openalex_name") or ""]
        if ar._norm_venue(name) in {ar._norm_venue(a) for a in aliases}:
            return row
    return None


def _calibration(ar, d, cal, scope, referee, check):
    journals = _benchmarks(ar, d, check)
    pubs, evaluations = set(), {}
    for ev in cal["venue_evaluations"]:
        issn = _issn(ev["issn"])
        name = ev["journal_name"]
        venue = _venue(ar, name)
        if not venue or _issn(venue["issn"]) != issn or issn not in journals or issn in evaluations:
            check(False, f"{name}: evaluated journal must match one distinct ladder and benchmark ISSN")
            continue
        metadata, papers, path = journals[issn]
        check(_venue(ar, metadata["title"]) == venue, f"{name}: benchmark title matches ISSN")
        check(len(papers) >= 5, f"{name}: >=5 distinct relevant DOI since 2024 ({len(papers)} found)")
        comparison = _compact(ev["benchmark_comparison"]).casefold()
        cited = {value.rstrip(".,;:，。；") for value in
                 re.findall(r"(?<![\w./])10\.\d{4,9}/[^\s<>\[\]\"，。；]+",
                            comparison.replace("https://doi.org/", "").replace("http://doi.org/", ""))}
        cited.update(value[:-1] for value in list(cited)
                     if value.endswith(")") and value.count(")") > value.count("("))
        check(any(doi in cited or re.search(rf"(?<!\w){re.escape(title)}(?!\w)", comparison)
                  for doi, title in papers.items()),
              f"{name}: comparison cites a qualifying paper by DOI or title")
        check(path.stat().st_mtime_ns <= (d / "calibration.json").stat().st_mtime_ns,
              f"{name}: calibration reflects current benchmark")
        pubs.add(ar.publisher_group(metadata["publisher"]).casefold())
        evaluations[issn] = ev
    check(len(pubs) >= 2, ">=2 publishers among evaluated and benchmarked journals")
    primary = _venue(ar, cal["recommended_primary_venue"])
    backup = _venue(ar, cal["recommended_fallback_venue"])
    check(bool(backup and primary != backup and _issn(backup["issn"]) in evaluations),
          "distinct evaluated fallback venue")
    if backup and _issn(backup["issn"]) in evaluations:
        check(evaluations[_issn(backup["issn"])]["fit_verdict"] != "MISMATCH", "fallback venue mismatch")
    if not primary or _issn(primary["issn"]) not in evaluations:
        check(False, "primary venue must have an exact ladder and evaluation ISSN match")
        return
    ev = evaluations[_issn(primary["issn"])]
    check(ev["fit_verdict"] != "MISMATCH" and ev["desk_reject_risk"] in ("LOW", "MEDIUM"),
          "primary fit must not be MISMATCH or HIGH risk")
    if scope:
        check(ar.LEVEL_ORDER[primary["level"]] <= ar.LEVEL_ORDER[scope["projected_level"]],
              "primary level within scope cap")
    if referee:
        check(_venue(ar, referee["journal"]) == primary, "referee report covers primary venue")


def requirements(ar, p, gate):
    """Extra gate requirements. Preserve Track A first for ar.suggest()."""
    pid = p["id"]
    d = ar.rundir(pid)
    req = []

    def check(ok, message):
        req.append((bool(ok), message))

    def read(role):
        name = ar.ROLES[role]["out"]
        data = ar.read_json(d / name)
        errors = report_errors(ar, pid, role, data) if isinstance(data, dict) else ["missing or malformed"]
        check(not errors, f"{name}: " + ("; ".join(errors) if errors else "valid project report"))
        return None if errors else data

    try:
        if gate == "G0":
            check(current_precedent(pid, d, ar.read_json(d / "precedent_report.json")),
                  "precedent_report.json needs matching project, query, Crossref results and NLA status")
            if ar.is_high(p):
                speed = read("speedtest")
                if speed:
                    check(speed["status"] != "PROVED" or ar.independent_child(p, speed), "speed-test solution requires independent review")
        elif gate == "G1":
            rep = read("prove")
            if rep:
                doc = ar.proof_doc(p)
                check(rep["status"] == "PROVED" and _proof_matches(ar, d, doc, rep),
                      "prove_report.json must prove the claims in the current proof note")
                if doc:
                    check((d / "prove_report.json").stat().st_mtime_ns >= doc.stat().st_mtime_ns,
                          "prove_report.json is older than the proof note")
            if ar.is_high(p):
                read("weigh")
        elif gate == "G2":
            ver = read("verify")
            if ver:
                path = d / "verify.json"
                check(ver["verdict"] == "PASS", "verify.json must PASS independently of attestation")
                rep = read("prove")
                if rep:
                    decisive = [x for x in ver["checks"] if x.get("coverage") == "EXHAUSTIVE"
                                and _text(x.get("coverage_argument"))]
                    covered = {_compact(x["claim"]) for x in decisive + ver.get("proof_checks", [])}
                    check(rep["status"] == "PROVED" and all(_compact(c) in covered for c in rep["main_claims"]),
                          "verify.json must cover every proved main claim")
                for item in ver["checks"]:
                    check(_script_exists(ar, d, item["script"], path),
                          f"verify.json: missing, changed or non-independent script {item['script']}")
                att = d / "attest_G2A.json"
                if att.exists() and att.stat().st_mtime_ns >= path.stat().st_mtime_ns:
                    record = ar.read_json(att)
                    check(isinstance(record, dict) and record.get("project_id") == pid
                          and record.get("check") == "G2A" and record.get("result") == "PASS",
                          "attest_G2A.json unresolved failure or malformed record; re-run verify")
            # Preserve LOW reports for audit at ingestion, but never use them to advance.
            roles = ["redteam"]
            if ar.needs_second_review(p):
                roles.append("redteam2")
            first_review = None
            for role in roles:
                review = read(role)
                if not review:
                    continue
                check(review["verdict"] == "PASS", f"{role} must clear prior objections")
                if review["verdict"] == "PASS":
                    check(review["confidence"] != "LOW", f"{role}: LOW confidence requires independent re-review")
                    objection = _compact(review["strongest_objection"]).casefold().rstrip(" .。!！?？,，;；:：…")
                    content = dict(review, strongest_objection=objection, confidence=None)
                    if role == "redteam":
                        first_review = content
                    else:
                        check(content != first_review, "redteam2 duplicates the first report; independent review required")
        elif gate == "G3":
            scope = read("scope")
            rep = read("prove")
            if scope and rep:
                check(scope["verdict"] != "KILL" and rep["status"] == "PROVED"
                      and sorted(map(_compact, scope["final_theorems"])) == sorted(map(_compact, rep["main_claims"])),
                      "scope_check.json must clear the full set of proved main claims")
            cal = read("calibrate")
            referee = read("referee") if ar.is_high(p) or (d / "referee_report.json").exists() else None
            if referee:
                check(referee["recommendation"] != "REJECT", "referee must clear primary venue")
            if cal:
                _calibration(ar, d, cal, scope, referee, check)
                if scope:
                    topic = _terms(" ".join([p.get("title_short", ""), scope["original_target"],
                                             *scope["final_theorems"], *scope["search_queries"]]))
                    for path in d.glob("bench_*.json"):
                        meta = ar.read_json(path) or {}
                        if _text(meta.get("query")):
                            check(topic & _terms(meta["query"]),
                                  f"{path.name}: benchmark query must match the project's subject")
    except (OSError, ValueError, RuntimeError) as exc:
        check(False, f"{gate}: unreadable evidence: {exc}")
    return req
