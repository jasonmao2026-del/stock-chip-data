
import akshare as ak
import json
import time
from datetime import datetime
from zoneinfo import ZoneInfo

stocks = {
    "300394": "天孚通信",
    "300502": "新易盛",
    "002281": "光迅科技",
    "300308": "中际旭创",
    "300450": "先导智能",
    "002916": "深南电路"
}

result = {
    "updated_at": datetime.now(
        ZoneInfo("Asia/Shanghai")
    ).isoformat(),
    "source": "AKShare",
    "version": ak.__version__,
    "adjust": "qfq",
    "stocks": {},
    "errors": {}
}

for code, name in stocks.items():
    for attempt in range(3):
        try:
            df = ak.stock_cyq_em(
                symbol=code,
                adjust="qfq"
            )

            if df.empty:
                raise ValueError("No data")

            df = df.sort_values("日期")
            df = df.tail(30).copy()
            df["日期"] = df["日期"].astype(str)
            df["套牢比例"] = 1 - df["获利比例"]

            history = json.loads(
                df.to_json(
                    orient="records",
                    force_ascii=False
                )
            )

            result["stocks"][code] = {
                "name": name,
                "latest": history[-1],
                "history": history
            }

            print(name, "SUCCESS", history[-1])
            break

        except Exception as e:
            if attempt == 2:
                result["errors"][code] = str(e)
                print(name, "FAILED", e)
            else:
                time.sleep(5)

    time.sleep(2)

result["success_count"] = len(result["stocks"])
result["total_count"] = len(stocks)

with open("latest.json", "w", encoding="utf-8") as f:
    json.dump(
        result, f,
        ensure_ascii=False,
        indent=2,
        allow_nan=False
    )

print("Collection finished")

if not result["stocks"]:
    raise SystemExit("All requests failed")
