"""Export a compact snapshot from the official TPEx closing quotes feed."""

import json
import math
import re
import sys
from datetime import date
from pathlib import Path

rows = json.load(sys.stdin)
if not isinstance(rows, list) or not rows:
    raise ValueError("TPEx returned an empty or invalid quote feed")

roc_dates = {row["Date"] for row in rows}
if len(roc_dates) != 1:
    raise ValueError("TPEx closing quotes have inconsistent trade dates")
roc_date = roc_dates.pop()
if not re.fullmatch(r"\d{7}", roc_date):
    raise ValueError(f"Invalid TPEx trade date: {roc_date}")
trade_date = date(int(roc_date[:3]) + 1911, int(roc_date[3:5]), int(roc_date[5:]))

quotes = {}
for row in rows:
    try:
        price = float(row["Close"].replace(",", ""))
    except ValueError:
        continue
    if math.isfinite(price) and price > 0:
        quotes[row["SecuritiesCompanyCode"]] = [price, row["CompanyName"].strip()]

if not quotes:
    raise ValueError("TPEx returned no valid closing prices")

output = Path(sys.argv[1])
if output.exists() and date.fromisoformat(json.loads(output.read_text())["date"]) > trade_date:
    raise ValueError("TPEx returned an older trading day than the published snapshot")
output.write_text(
    json.dumps({"date": trade_date.isoformat(), "quotes": quotes}, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n",
    encoding="utf-8",
)
