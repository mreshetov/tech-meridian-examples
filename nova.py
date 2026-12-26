"""Compare standard US Bedrock text prices for 30,000 single-call code reviews."""

import json
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal, InvalidOperation
from urllib.request import urlopen

API = "https://techmeridian.news/api/public/v1/prices"
LITE = "us.amazon.nova-lite-v1"
MICRO = "us.amazon.nova-micro-v1"
REVIEWS_PER_DAY, DAYS = 1_000, 30
INPUT, OUTPUT = 12_000, 2_500


def total(rows, model, now):
    matches = [row for row in rows if row["model_id"] == model]
    if len(matches) != 1:
        raise ValueError(f"{model} has {len(matches)} rates, expected one")
    row = matches[0]
    if (row["currency"] != "USD" or row["tier"] != "standard"
            or row["basis"] != "standard-uncached-text-first-party"):
        raise ValueError(f"{model} has an unsupported pricing basis")

    verified = datetime.fromisoformat(row["verified_at"])
    if (row["stale"] is not False or verified.tzinfo is None
            or not timedelta(0) <= now - verified <= timedelta(hours=48)
            or (row["next_rate_on"] and date.fromisoformat(row["next_rate_on"]) <= now.date())):
        raise ValueError(f"{model} needs a fresh price check")

    limits = {"supported_input_tokens": INPUT, "max_output_tokens": OUTPUT,
              "context_tokens": INPUT + OUTPUT}
    if row["input_token_limit"] is not None:
        limits["input_token_limit"] = INPUT
    for field, required in limits.items():
        if not isinstance(row[field], int) or row[field] < required:
            raise ValueError(f"{model} needs {field} of at least {required}")

    incoming = Decimal(str(row["input_usd_per_million"]))
    outgoing = Decimal(str(row["output_usd_per_million"]))
    if not all(rate.is_finite() and rate > 0 for rate in (incoming, outgoing)):
        raise ValueError(f"{model} has invalid rates")
    return DAYS * REVIEWS_PER_DAY * (INPUT * incoming + OUTPUT * outgoing) / 1_000_000


def main():
    with urlopen(API, timeout=15) as response:
        data = json.load(response, parse_float=Decimal)
    if data["schema_version"] != 1 or data["dataset"] != "api_prices":
        raise ValueError("Unexpected dataset")
    now = datetime.now(UTC)
    lite = total(data["rates"], LITE, now)
    micro = total(data["rates"], MICRO, now)
    print(f"{now.date()} UTC · {REVIEWS_PER_DAY * DAYS:,} reviews over {DAYS} days")
    print(f"Nova Lite   ${lite:.2f}")
    print(f"Nova Micro  ${micro:.2f}")
    print(f"Difference  ${abs(lite - micro):.2f}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, KeyError, TypeError, ValueError, InvalidOperation) as error:
        raise SystemExit(f"Cannot compare prices — {error}") from None
