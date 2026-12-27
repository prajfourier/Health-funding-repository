#!/usr/bin/env python3
"""Extract a bounded OpenAlex Awards API pilot, retaining documented award fields.

Uses Python's standard library only. No key is written to disk or stdout.
Read the functions in order: API -> normalize -> deduplicate -> save.
"""
import argparse
import hashlib
import datetime as dt
import json
import math
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ENDPOINT = "https://api.openalex.org/awards"

def finite_number(value):
    """Preserve true zero as zero; missing/invalid values become null."""
    return value if isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) else None

def as_dict(value):
    return value if isinstance(value, dict) else {}

def as_list(value):
    return value if isinstance(value, list) else []

def country_code(value):
    value = str(value or "").upper()
    return value if re.fullmatch(r"[A-Z]{2}", value) else None

def researcher_affiliations(award):
    """Keep country evidence only. Do not infer affiliations from award recipients."""
    people = [award.get("lead_investigator"), award.get("co_lead_investigator"),
              *as_list(award.get("investigators"))]
    evidence = set()
    for person in map(as_dict, people):
        country = country_code(as_dict(person.get("affiliation")).get("country"))
        if country:
            evidence.add((country, "investigator_affiliation"))
        else:
            for institution in as_list(person.get("institutions")):
                code = country_code(as_dict(institution).get("country_code"))
                if code:
                    evidence.add((code, "investigator_institution_match"))
    return [{"country_code": code, "basis": basis} for code, basis in sorted(evidence)]


def normalize_award(award):
    """Convert one nested award record to one compact, auditable dashboard row."""
    funder = as_dict(award.get("funder"))
    scope = as_dict(award.get("research_scope"))
    topic = as_dict(award.get("primary_topic"))
    institutions = [i for i in as_list(award.get("institution_awarded")) if isinstance(i, dict)]
    recipient_countries = [i for i in as_list(award.get("recipient_countries")) if isinstance(i, dict)]
    matched_codes = sorted({c for i in institutions if (c := country_code(i.get("country_code")))})
    reported_codes = sorted({c for i in recipient_countries if (c := country_code(i.get("country_code")))})
    if len(reported_codes) == 1:
        country, basis = reported_codes[0], "Award recipient geography"
    elif len(reported_codes) > 1:
        country, basis = "Multiple", "Multiple recipient countries"
    elif len(matched_codes) == 1:
        country, basis = matched_codes[0], "Matched institution location"
    elif len(matched_codes) > 1:
        country, basis = "Multiple", "Multiple institution countries"
    else:
        country, basis = None, None
    parents = as_list(award.get("parent_awards"))
    # Do not sum recorded sub-award or component amounts with their parents.
    child_award = any(isinstance(p, dict) and p.get("relationship") in ("sub_award", "component") for p in parents)
    return {
        **{k: award.get(k) for k in ("topics", "primary_topic", "currency", "start_date", "end_date", "end_year", "recipient_organizations", "research_scope", "amounts_by_year")},
        "amount": finite_number(award.get("amount")),
        "recipient_countries": recipient_countries,
        "researcher_affiliations": researcher_affiliations(award),
        "institution_awarded": institutions,
        "parent_awards": parents,
        "id": award.get("id"),
        "title": award.get("display_name"),
        "funder": funder.get("display_name"),
        "funder_id": funder.get("id"),
        "funder_award_id": award.get("funder_award_id"),
        "year": award.get("start_year"),
        "amount_usd": finite_number(award.get("amount_usd")),
        "amount_usd_basis": award.get("amount_usd_basis"),
        "country": country,
        "country_basis": basis,
        "topic": topic.get("display_name"),
        "field": as_dict(topic.get("field")).get("display_name"),
        "domain": as_dict(topic.get("domain")).get("display_name"),
        "provenance": award.get("provenance"),
        "scope": scope.get("is_research"),
        "linked_outputs": finite_number(award.get("funded_outputs_count")),
        "child_award": child_award,
        "source_url": award.get("landing_page_url") or award.get("doi") or award.get("id"),
    }

def get_page(params, key):
    """Fetch one API page; retry temporary server/rate-limit errors safely."""
    request = urllib.request.Request(ENDPOINT + "?" + urllib.parse.urlencode(params), headers={"Accept":"application/json","User-Agent":"FundingLandscapePilot/2.2"})
    if key:
        request.add_unredirected_header("Authorization", "Bearer " + key)
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=35) as response:
                payload = json.load(response)
            if not isinstance(payload, dict) or not isinstance(payload.get("results"), list):
                raise RuntimeError("Unexpected API response format.")
            return payload
        except urllib.error.HTTPError as err:
            if err.code not in (429, 500, 502, 503, 504) or attempt == 3:
                raise RuntimeError(f"OpenAlex returned HTTP {err.code}. Check key, query and usage limits.") from None
            retry = err.headers.get("Retry-After","")
            # Do not hammer an exhausted budget; fail after bounded backoff.
            time.sleep(min(30, int(retry)) if retry.isdigit() else 2 ** attempt)
        except (urllib.error.URLError, TimeoutError) as err:
            if attempt == 3:
                raise RuntimeError("Could not reach OpenAlex. Check internet access and retry.") from None
            time.sleep(2 ** attempt)

def fetch_awards(search, filters, limit, key, checkpoint=None, resume=False):
    """Cursor-pagination; one unique row per OpenAlex award ID."""
    records, seen = [], set()
    cursor, visited, pages = "*", set(), []
    reported_count = None
    retrieved = 0
    identity = {"search": search, "filter": filters, "limit": limit, "endpoint": ENDPOINT,
                "extractor_version": "2.2"}
    if resume:
        state = json.loads(Path(checkpoint).read_text(encoding="utf-8"))
        if state["identity"] != identity:
            raise RuntimeError("Checkpoint query does not match.")
        records, cursor, reported_count, retrieved = state["records"], state["cursor"], state["count"], state["retrieved"]
        validate_records(records)
        seen = {r["id"] for r in records}
        pages = state["pages"]
        visited = {p["cursor_digest"] for p in pages}
    while len(records) < limit and cursor:
        token = hashlib.sha256(cursor.encode()).hexdigest()
        if token in visited:
            raise RuntimeError("Repeated cursor. Retrieval is incomplete.")
        visited.add(token)
        params = {"per_page": min(100, limit - len(records)), "cursor": cursor}
        if search:
            params["search"] = search
        if filters:
            params["filter"] = filters
        page = get_page(params, key)
        meta = as_dict(page.get("meta"))
        if reported_count is None:
            reported_count = meta.get("count")
        results = page["results"]
        pages.append({"utc":dt.datetime.now(dt.timezone.utc).isoformat(),
                      "cursor_digest":token,"per_page":params["per_page"],
                      "returned":len(results),"reported_count":meta.get("count")})
        for award in results:
            retrieved += 1
            if not isinstance(award, dict):
                continue
            row = normalize_award(award)
            if row["id"] and row["id"] not in seen:
                seen.add(row["id"])
                records.append(row)
            if len(records) >= limit:
                break
        print(f"Retrieved {len(records)} unique awards...", flush=True)
        cursor = meta.get("next_cursor") if results else None
        if cursor and hashlib.sha256(cursor.encode()).hexdigest() in visited and len(records)<limit:
            raise RuntimeError("Repeated cursor. Retrieval is incomplete.")
        if checkpoint:
            atomic_json(checkpoint, {"identity": identity, "records": records, "cursor": cursor, "count": reported_count, "retrieved": retrieved, "pages":pages})
        if not key:
            break # Documentation: free API key required after first cursor page.
        time.sleep(0.15)
    return records, reported_count, retrieved

def atomic_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
    temporary.replace(path)

def validate_records(rows):
    seen = set()
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("id"), str) or not row["id"] or row["id"] in seen:
            raise ValueError("Invalid or duplicate award ID")
        seen.add(row["id"])
        for field in ("amount", "amount_usd", "linked_outputs"):
            value = row.get(field)
            if value is not None and finite_number(value) is None:
                raise ValueError("Invalid numeric field: " + field)
        for field in ("topics", "recipient_countries", "parent_awards", "institution_awarded", "researcher_affiliations"):
            if row.get(field) is not None and not isinstance(row[field], list):
                raise ValueError("Invalid array: " + field)
    return rows

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--search", default="maternal health", help="OpenAlex search text (exploratory, not a validated health taxonomy)")
    parser.add_argument("--filter", default="", help="Optional documented OpenAlex filter expression")
    parser.add_argument("--limit", type=int, default=100, help="Maximum unique awards (1–10000)")
    parser.add_argument("--output", default="data/openalex_pilot.json")
    parser.add_argument("--checkpoint", default="data/retrieval.checkpoint.json")
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    if Path(args.output).resolve() == Path(args.checkpoint).resolve():
        parser.error("Use separate checkpoint and output paths.")
    if not 1 <= args.limit <= 10000:
        parser.error("--limit must be between 1 and 10000.")
    key = os.environ.get("OPENALEX_API_KEY")
    if args.limit > 100 and not key:
        parser.error("Set your free OPENALEX_API_KEY environment variable for more than 100 records.")
    try:
        rows, count, retrieved = fetch_awards(args.search,args.filter,args.limit,key,args.checkpoint,args.resume)
    except RuntimeError as err:
        parser.exit(1, f"Error: {err}\nNo new dataset was saved.\n")
    if not rows:
        parser.exit(1, "No awards retrieved. No new file saved. Try a broader query.\n")
    output = {
        "schema_version": "2.0",
        "dataset_type": "openalex_api_pilot",
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "source": ENDPOINT,
        "query": {"search":args.search,"filter":args.filter,"limit":args.limit,"reported_count":count},
        "notes":"Bounded API retrieval in returned order; not a probability sample and not a global funding estimate. Missing values retained. Amounts are recorded nominal USD, not disbursements or inflation-adjusted. Recipient geography may use institution location as proxy.",
        "raw_records_retrieved": retrieved,
        "records": rows
    }
    validate_records(rows)
    output["manifest"] = {"extractor_version": "2.2", "endpoint": ENDPOINT,
        "pages": json.loads(Path(args.checkpoint).read_text(encoding="utf8"))["pages"],
        "skipped_or_repeated": retrieved-len(rows),
        "query": output["query"], "retrieved_at": output["generated_at"],
        "record_count": len(rows), "selection": "bounded API order; nonprobability sample",
        "records_sha256": hashlib.sha256(json.dumps(rows, sort_keys=True, ensure_ascii=False, allow_nan=False).encode()).hexdigest(),
        "classification_versions": {"health": None, "income": None}}
    path=Path(args.output)
    path.parent.mkdir(parents=True,exist_ok=True)
    atomic_json(path,output)
    print(f"Saved {len(rows)} unique award records to {path}. Open index.html and import this JSON file.")

if __name__ == "__main__":
    main()
