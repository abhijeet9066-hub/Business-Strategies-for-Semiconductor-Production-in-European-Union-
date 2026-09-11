from __future__ import annotations

from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from datetime import datetime, timezone
import hashlib
import json
import time

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / "config" / "config.json").read_text(encoding="utf-8"))
RAW = ROOT / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

CACHE = RAW / "comtrade_cache"
CACHE.mkdir(parents=True, exist_ok=True)

UA = "eu-semiconductor-strategy-analytics-portfolio/1.0"
PERIODS = [str(x) for x in CONFIG["periods"]]
TARGET_ISO3 = CONFIG["eu27_iso3"]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def fetch_bytes(url: str, retries: int | None = None) -> bytes:
    max_retries = retries if retries is not None else int(CONFIG["max_retries"])
    for attempt in range(max_retries):
        req = Request(
            url,
            headers={
                "User-Agent": UA,
                "Accept": "application/json,*/*;q=0.8",
            },
        )
        try:
            with urlopen(req, timeout=120) as response:
                return response.read()
        except HTTPError as exc:
            if exc.code == 429 and attempt < max_retries - 1:
                delay = max(2.0, (attempt + 1) * 2.0)
                print(f"Rate limited; retrying in {delay:.0f}s...")
                time.sleep(delay)
                continue
            raise
        except (URLError, TimeoutError, ConnectionResetError) as exc:
            if attempt < max_retries - 1:
                delay = max(3.0, (attempt + 1) * 3.0)
                print(
                    f"Transient network error ({type(exc).__name__}); "
                    f"retrying in {delay:.0f}s..."
                )
                time.sleep(delay)
                continue
            raise
    raise RuntimeError("HTTP request failed after retries.")


def case_get(record: dict, candidates: list[str]):
    lower = {str(k).lower(): k for k in record.keys()}
    for c in candidates:
        key = lower.get(c.lower())
        if key is not None:
            return record.get(key)
    return None


def records_from_reference(payload):
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        for key in ["data", "results", "dataset", "items"]:
            value = payload.get(key)
            if isinstance(value, list):
                return value
    raise RuntimeError("Could not identify reporter records in UN Comtrade reference file.")


def reporter_mapping(payload):
    # Historical reporter records can share an ISO3 code.
    # Example: BEL = current Belgium (56) and expired Belgium-Luxembourg (58).
    # Prefer active, non-group reporter records.
    mapping = {}

    for rec in records_from_reference(payload):
        if not isinstance(rec, dict):
            continue

        iso3 = case_get(
            rec,
            [
                "reporterCodeIsoAlpha3",
                "reporterISO3",
                "iso3",
                "ISOAlpha3",
                "reporterIsoAlpha3",
            ],
        )
        code = case_get(rec, ["reporterCode", "code", "id"])
        name = case_get(rec, ["reporterDesc", "text", "name", "reporterName"])

        if iso3 is None or code is None:
            continue

        iso3 = str(iso3).upper().strip()
        if not iso3:
            continue

        expired = case_get(
            rec,
            ["entryExpiredDate", "expiredDate", "endDate"],
        )
        is_group = bool(case_get(rec, ["isGroup"]) or False)

        candidate = {
            "reporter_code": str(code),
            "country": str(name) if name not in (None, "") else iso3,
            "expired": expired not in (None, ""),
            "is_group": is_group,
        }

        current = mapping.get(iso3)

        if current is None:
            mapping[iso3] = candidate
            continue

        candidate_score = (
            0 if candidate["is_group"] else 1,
            0 if candidate["expired"] else 1,
        )
        current_score = (
            0 if current.get("is_group") else 1,
            0 if current.get("expired") else 1,
        )

        if candidate_score > current_score:
            mapping[iso3] = candidate

    return {
        iso3: {
            "reporter_code": rec["reporter_code"],
            "country": rec["country"],
        }
        for iso3, rec in mapping.items()
    }


def build_query(reporter_code: str, flow_code: str, period: str):
    # Keep the public-preview request deliberately narrow.
    # Extended dimensions are unnecessary for country-to-World HS8542 totals.
    params = {
        "reportercode": reporter_code,
        "period": period,
        "flowCode": flow_code,
        "cmdCode": CONFIG["commodity"]["code"],
        "partnerCode": str(CONFIG["partner_code"]),
        "maxRecords": "500",
        "breakdownMode": "classic",
    }
    return CONFIG["comtrade_preview_base"] + "?" + urlencode(params)


def get_preview(reporter_code: str, flow_code: str, period: str):
    url = build_query(reporter_code, flow_code, period)

    cache_path = CACHE / f"classic_{reporter_code}_{period}_{flow_code}.json"

    if cache_path.exists():
        raw = cache_path.read_bytes()
        payload = json.loads(raw.decode("utf-8"))
        print("  -> using cached successful response")
        return url, payload

    raw = fetch_bytes(url)
    payload = json.loads(raw.decode("utf-8"))

    # Save only successful JSON responses.
    cache_path.write_bytes(raw)

    return url, payload


def normalize_rows(payload, iso3, country, reporter_code, flow_code):
    data = payload.get("data", []) if isinstance(payload, dict) else []
    out = []
    target_years = set(PERIODS)

    for rec in data:
        if not isinstance(rec, dict):
            continue

        period = str(case_get(rec, ["period", "refYear", "year"]) or "")
        if period not in target_years:
            continue

        partner_value = case_get(rec, ["partnerCode"])
        partner = "" if partner_value is None else str(partner_value)
        cmd = str(case_get(rec, ["cmdCode"]) or "")
        flow = str(case_get(rec, ["flowCode"]) or "")
        reported_code = str(case_get(rec, ["reporterCode"]) or reporter_code)

        if partner not in {"0", "0.0"}:
            continue
        if cmd != str(CONFIG["commodity"]["code"]):
            continue
        if flow != flow_code:
            continue
        if reported_code not in {reporter_code, reporter_code + ".0"}:
            continue

        value = case_get(rec, ["primaryValue", "primary_value", "tradeValue", "TradeValue"])
        if value in (None, ""):
            continue

        out.append({
            "iso3": iso3,
            "country": country,
            "reporter_code": reporter_code,
            "year": int(period),
            "flow_code": flow_code,
            "flow": CONFIG["flows"][flow_code],
            "partner_code": 0,
            "cmd_code": str(CONFIG["commodity"]["code"]),
            "classification_code": str(case_get(rec, ["classificationCode"]) or ""),
            "primary_value_usd": float(value),
        })

    # Remove exact duplicates, then ensure one material value per requested key.
    dedup = {}
    for row in out:
        key = (
            row["iso3"],
            row["year"],
            row["flow_code"],
            row["primary_value_usd"],
            row["classification_code"],
        )
        dedup[key] = row
    out = list(dedup.values())

    by_period = {}
    for row in out:
        by_period.setdefault(row["year"], []).append(row)

    final = []
    for year, rows in sorted(by_period.items()):
        values = {round(float(r["primary_value_usd"]), 6) for r in rows}
        if len(values) > 1:
            raise RuntimeError(
                f"Multiple non-identical world-aggregate values for {iso3} {year} {flow_code}: {sorted(values)[:5]}"
            )
        final.append(rows[0])
    return final


def main():
    print("Downloading UN Comtrade reporter reference...")
    ref_raw = fetch_bytes(CONFIG["comtrade_reporters_reference"])
    ref_payload = json.loads(ref_raw.decode("utf-8"))
    ref_path = RAW / "comtrade_reporters_reference.json"
    ref_path.write_bytes(ref_raw)

    mapping = reporter_mapping(ref_payload)
    missing_map = [iso for iso in TARGET_ISO3 if iso not in mapping]
    if missing_map:
        raise RuntimeError(
            "Could not resolve EU reporter codes from UN Comtrade reference: "
            + ", ".join(missing_map)
        )

    snapshot = []
    request_log = []
    pause = float(CONFIG["request_pause_seconds"])

    total_queries = len(TARGET_ISO3) * len(CONFIG["flows"]) * len(PERIODS)
    q = 0

    for iso3 in TARGET_ISO3:
        reporter = mapping[iso3]

        for period in PERIODS:
            for flow_code in CONFIG["flows"]:
                q += 1

                print(
                    f"[{q}/{total_queries}] "
                    f"{iso3} {CONFIG['flows'][flow_code]} "
                    f"{period}"
                )

                url, payload = get_preview(
                    reporter["reporter_code"],
                    flow_code,
                    period,
                )

                rows = normalize_rows(
                    payload,
                    iso3=iso3,
                    country=reporter["country"],
                    reporter_code=reporter["reporter_code"],
                    flow_code=flow_code,
                )

                snapshot.extend(rows)

                request_log.append({
                    "iso3": iso3,
                    "period": period,
                    "flow_code": flow_code,
                    "url": url,
                    "returned_records": int(
                        payload.get(
                            "count",
                            len(payload.get("data", []))
                        )
                    ) if isinstance(payload, dict) else 0,
                    "retained_rows": len(rows),
                    "api_error": payload.get(
                        "error", ""
                    ) if isinstance(payload, dict) else "",
                })

                time.sleep(pause)

    raw_snapshot_obj = {
        "dataset": "UN Comtrade annual HS8542 trade for EU27 reporters",
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "rows": snapshot,
        "requests": request_log,
    }
    snapshot_bytes = (
        json.dumps(raw_snapshot_obj, indent=2, ensure_ascii=False) + "\n"
    ).encode("utf-8")
    snapshot_path = RAW / "comtrade_preview_snapshot.json"
    snapshot_path.write_bytes(snapshot_bytes)

    countries = sorted({r["iso3"] for r in snapshot})
    years = sorted({r["year"] for r in snapshot})

    metadata = {
        "project": CONFIG["project"],
        "source": "UN Comtrade public preview API",
        "retrieved_at_utc": raw_snapshot_obj["retrieved_at_utc"],
        "commodity_code": CONFIG["commodity"]["code"],
        "commodity_label": CONFIG["commodity"]["label"],
        "periods_requested": CONFIG["periods"],
        "flows_requested": CONFIG["flows"],
        "partner_code": CONFIG["partner_code"],
        "reporters_reference_url": CONFIG["comtrade_reporters_reference"],
        "reporters_reference_sha256": sha256_bytes(ref_raw),
        "snapshot_sha256": sha256_bytes(snapshot_bytes),
        "query_count": len(request_log),
        "retained_trade_rows": len(snapshot),
        "countries_represented": countries,
        "country_count": len(countries),
        "years_represented": years,
        "synthetic_data": False,
        "interpretation": (
            "Member-state world trade in HS8542. Values include intra-EU trade and "
            "must not be summed and labeled EU external trade or EU global market share."
        ),
    }
    (RAW / "extraction_metadata.json").write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    print(f"Retained trade rows: {len(snapshot):,}")
    print(f"Countries represented: {len(countries)} / {len(TARGET_ISO3)}")
    print(f"Years represented: {years}")
    print(f"Snapshot: {snapshot_path}")


if __name__ == "__main__":
    main()
