#!/usr/bin/env python3
"""Zero-dependency B2B Lead Enricher & Sales Qualifier for Apify."""

import argparse
import csv
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ACTOR_SLUG = "llogicalpha~b2b-web-auditor"
APIFY_BASE = "https://api.apify.com/v2"


def load_dotenv(env_path: Path) -> None:
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key, value = key.strip(), value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def api_request(method: str, url: str, token: str, payload: dict | None = None):
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/json"}
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code} on {url}: {body}") from exc


def start_and_wait(token: str, actor_input: dict, poll_secs: int = 3) -> list[dict]:
    run_resp = api_request("POST", f"{APIFY_BASE}/acts/{ACTOR_SLUG}/runs", token, actor_input)
    run_id = run_resp["data"]["id"]
    dataset_id = run_resp["data"]["defaultDatasetId"]
    print(f"Started Apify run {run_id} (dataset: {dataset_id})")
    while True:
        status = api_request("GET", f"{APIFY_BASE}/actor-runs/{run_id}", token)["data"]["status"]
        if status == "SUCCEEDED":
            print("Run succeeded. Downloading dataset items...")
            break
        if status in {"FAILED", "ABORTED", "TIMED-OUT"}:
            raise RuntimeError(f"Apify run ended with status: {status}")
        print(f"Status: {status}... waiting {poll_secs}s")
        time.sleep(poll_secs)
    return api_request("GET", f"{APIFY_BASE}/datasets/{dataset_id}/items?clean=true&format=json", token)


def flatten_record(item: dict) -> dict:
    socials = item.get("socials") or {}
    seo = item.get("seo") or {}
    return {
        "domain": item.get("domain", ""),
        "status": item.get("status", ""),
        "httpStatus": item.get("httpStatus", ""),
        "responseTimeMs": item.get("responseTimeMs", ""),
        "hasSsl": item.get("hasSsl", ""),
        "emails": "; ".join(item.get("emails") or []),
        "phones": "; ".join(item.get("phones") or []),
        "whatsapp": item.get("whatsapp") or "",
        "hasWhatsApp": item.get("hasWhatsApp", ""),
        "hasLiveChat": item.get("hasLiveChat", ""),
        "liveChats": "; ".join(item.get("liveChats") or []),
        "techStack": "; ".join(item.get("techStack") or []),
        "marketingTools": "; ".join(item.get("marketingTools") or []),
        "salesSignals": "; ".join(item.get("salesSignals") or []),
        "linkedin": socials.get("linkedin") or "",
        "instagram": socials.get("instagram") or "",
        "facebook": socials.get("facebook") or "",
        "seoTitle": seo.get("title") or "",
        "seoMetaDescription": seo.get("metaDescription") or "",
        "finalUrl": item.get("finalUrl") or "",
        "error": item.get("error") or "",
    }


def main() -> int:
    load_dotenv(Path(".env"))
    parser = argparse.ArgumentParser(description="Enrich B2B domains or an Apify dataset into CSV.")
    parser.add_argument("--domains", type=Path, help="Text file with one domain/URL per line.")
    parser.add_argument("--dataset-id", default=os.getenv("APIFY_DATASET_ID", ""), help="Apify Dataset ID.")
    parser.add_argument("--url-field", default="website", help="URL field in dataset (default: website).")
    parser.add_argument("--max-pages", type=int, default=3, help="Max pages per domain (1-5).")
    parser.add_argument("--concurrency", type=int, default=15, help="Max concurrency (1-50).")
    parser.add_argument("--signal", action="append", default=[], help="Filter by salesSignal (repeatable).")
    parser.add_argument("--out", type=Path, default=Path("enriched_leads.csv"), help="Output CSV path.")
    args = parser.parse_args()

    token = os.getenv("APIFY_TOKEN", "").strip()
    if not token or token == "apify_api_your_token_here":
        print("Error: set APIFY_TOKEN in .env or environment variables.", file=sys.stderr)
        return 1

    urls = []
    if args.domains:
        if not args.domains.exists():
            print(f"Error: file not found: {args.domains}", file=sys.stderr)
            return 1
        urls = [l.strip() for l in args.domains.read_text(encoding="utf-8").splitlines() if l.strip() and not l.strip().startswith("#")]

    if not urls and not args.dataset_id:
        print("Error: provide --domains <file> or --dataset-id <id>.", file=sys.stderr)
        return 1

    items = start_and_wait(token, {
        "urls": urls,
        "datasetId": args.dataset_id,
        "datasetUrlField": args.url_field,
        "maxPagesPerDomain": args.max_pages,
        "maxConcurrency": args.concurrency,
        "requestTimeoutSecs": 15,
    })

    required = {s.strip().upper() for s in args.signal if s.strip()}
    if required:
        items = [it for it in items if required.issubset({s.upper() for s in (it.get("salesSignals") or [])})]

    rows = [flatten_record(it) for it in items]
    if not rows:
        print("No matching leads returned.")
        return 0

    with args.out.open("w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print(f"Saved {len(rows)} enriched leads to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
