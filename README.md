# What would 30,000 code reviews cost on Amazon Nova?

Compare Nova Lite and Nova Micro on Amazon Bedrock in US East (N. Virginia). The example assumes 1,000 reviews a day for 30 days. Each review uses one uncached text request with 12,000 input tokens and 2,500 output tokens.

[Open this workload in the Tech Meridian calculator](https://techmeridian.news/models/cost-calculator?lang=en&r=1000&i=12000&o=2500&m=us.amazon.nova-lite-v1%2Cus.amazon.nova-micro-v1)

## Run it

Use Python 3.11 or later. The script reads [public prices from Tech Meridian](https://techmeridian.news/api/public/v1/prices) using only the standard library. It needs no API key and makes no model calls.

```sh
python3 nova.py
python3 -m unittest
```

## Snapshot from December 25, 2026 UTC

| Model | Input USD per million | Output USD per million | 30 days |
|---|---:|---:|---:|
| Nova Lite | $0.06 | $0.24 | $39.60 |
| Nova Micro | $0.035 | $0.14 | $23.10 |

At these [AWS rates](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonBedrock/current/us-east-1/index.json), Nova Micro would cost **$16.50 less**. We did not test review quality.

```text
30-day USD = 30 × 1,000 × (12,000 × input rate + 2,500 × output rate) / 1,000,000
```

The script holds current rates constant and rounds only the displayed totals. It stops if a rate is missing, ambiguous, stale, verified over 48 hours ago or incompatible with the token limits. The estimate excludes retries, caching, discounts and taxes.
