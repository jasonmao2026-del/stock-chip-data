
import akshare as ak
import json
import time
from datetime import datetime
from zoneinfo import ZoneInfo

stocks = {
    # AI算力、半导体、服务器（25只）
    "000977": "浪潮信息",
    "000938": "紫光股份",
    "000063": "中兴通讯",
    "002415": "海康威视",
    "002236": "大华股份",
    "002230": "科大讯飞",
    "300474": "景嘉微",
    "300033": "同花顺",
    "300059": "东方财富",
    "603019": "中科曙光",
    "601138": "工业富联",
    "603986": "兆易创新",
    "603501": "韦尔股份",
    "002371": "北方华创",
    "002049": "紫光国微",
    "300661": "圣邦股份",
    "300782": "卓胜微",
    "300223": "北京君正",
    "300327": "中颖电子",
    "600584": "长电科技",
    "002156": "通富微电",
    "002185": "华天科技",
    "300604": "长川科技",
    "300316": "晶盛机电",
    "300666": "江丰电子",

    # CPO、光模块、光通信（15只）
    "300502": "新易盛",
    "300308": "中际旭创",
    "300394": "天孚通信",
    "002281": "光迅科技",
    "300394": "天孚通信",
    "300570": "太辰光",
    "300620": "光库科技",
    "300548": "博创科技",
    "300308": "中际旭创",
    "600487": "亨通光电",
    "600522": "中天科技",
    "600498": "烽火通信",
    "600105": "永鼎股份",
    "300395": "菲利华",
    "300252": "金信诺",
    "300913": "兆龙互连",
    "002897": "意华股份",

    # PCB、电子元器件（20只）
    "002916": "深南电路",
    "002463": "沪电股份",
    "603228": "景旺电子",
    "002938": "鹏鼎控股",
    "300476": "胜宏科技",
    "002436": "兴森科技",
    "002815": "崇达技术",
    "603328": "依顿电子",
    "002579": "中京电子",
    "600183": "生益科技",
    "603186": "华正新材",
    "002384": "东山精密",
    "002475": "立讯精密",
    "002241": "歌尔股份",
    "300433": "蓝思科技",
    "300136": "信维通信",
    "300408": "三环集团",
    "300285": "国瓷材料",
    "002859": "洁美科技",
    "002138": "顺络电子",

    # 机器人、工业自动化（20只）
    "300124": "汇川技术",
    "002050": "三花智控",
    "601689": "拓普集团",
    "002472": "双环传动",
    "002747": "埃斯顿",
    "300024": "机器人",
    "002896": "中大力德",
    "603667": "五洲新春",
    "002520": "日发精机",
    "300100": "双林股份",
    "300115": "长盈精密",
    "002979": "雷赛智能",
    "603728": "鸣志电器",
    "300607": "拓斯达",
    "002527": "新时达",
    "300953": "震裕科技",
    "600580": "卧龙电驱",
    "002249": "大洋电机",
    "603305": "旭升集团",
    "002031": "巨轮智能",

    # 新能源、储能、电网（20只）
    "300750": "宁德时代",
    "002594": "比亚迪",
    "300274": "阳光电源",
    "300450": "先导智能",
    "002460": "赣锋锂业",
    "002466": "天齐锂业",
    "300014": "亿纬锂能",
    "002074": "国轩高科",
    "002850": "科达利",
    "300073": "当升科技",
    "300037": "新宙邦",
    "002709": "天赐材料",
    "601012": "隆基绿能",
    "600438": "通威股份",
    "002129": "TCL中环",
    "600406": "国电南瑞",
    "000400": "许继电气",
    "600312": "平高电气",
    "002028": "思源电气",
    "600089": "特变电工",

    # 创新药、生物医药（15只）
    "600276": "恒瑞医药",
    "300760": "迈瑞医疗",
    "603259": "药明康德",
    "300347": "泰格医药",
    "300759": "康龙化成",
    "002821": "凯莱英",
    "300122": "智飞生物",
    "300142": "沃森生物",
    "600196": "复星医药",
    "002422": "科伦药业",
    "002653": "海思科",
    "300573": "兴齐眼药",
    "300015": "爱尔眼科",
    "603392": "万泰生物",
    "000538": "云南白药",

    # 液冷、数据中心基础设施（10只）
    "002837": "英维克",
    "300499": "高澜股份",
    "300731": "科创新源",
    "300249": "依米康",
    "002335": "科华数据",
    "300870": "欧陆通",
    "002518": "科士达",
    "300017": "网宿科技",
    "300383": "光环新网",
    "603881": "数据港",

    # 有色金属、关键新材料（15只）
    "601899": "紫金矿业",
    "600362": "江西铜业",
    "603993": "洛阳钼业",
    "600111": "北方稀土",
    "000831": "中国稀土",
    "600549": "厦门钨业",
    "002149": "西部材料",
    "000960": "锡业股份",
    "600456": "宝钛股份",
    "002182": "宝武镁业",
    "600206": "有研新材",
    "300748": "金力永磁",
    "000970": "中科三环",
    "600219": "南山铝业",
    "601600": "中国铝业",

    # 其他优质行业龙头（10只）
    "600519": "贵州茅台",
    "000858": "五粮液",
    "000333": "美的集团",
    "000651": "格力电器",
    "600690": "海尔智家",
    "600900": "长江电力",
    "601318": "中国平安",
    "600036": "招商银行",
    "600031": "三一重工",
    "000157": "中联重科"
}

print("股票池数量:", len(stocks))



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

# ======================================
# V3.0 日K线、成交量、均线、OBV采集
# ======================================

import akshare as ak
import pandas as pd
import numpy as np
import json
import time
import os
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

DATA_FILE = "latest.json"

with open(DATA_FILE, "r", encoding="utf-8") as f:
    database = json.load(f)

now = datetime.now(ZoneInfo("Asia/Shanghai"))

start_date = (
    now - timedelta(days=400)
).strftime("%Y%m%d")

volume_success = 0
volume_errors = {}

for code, stock in database["stocks"].items():

    name = stock["name"]
    stock.pop("technical", None)
    stock.pop("kline_history", None)

    try:
        trade_date = stock["latest"]["日期"]

        df = None

        # 接口失败自动重试
        for attempt in range(3):
            try:
                df = ak.stock_zh_a_hist_em(
                    symbol=code,
                    period="daily",
                    start_date=start_date,
                    end_date=trade_date.replace("-", ""),
                    adjust="qfq",
                    timeout=20
                )

                if df is None or df.empty:
                    raise ValueError("日K线为空")

                break

            except Exception:
                if attempt == 2:
                    raise
                time.sleep(3)

        df["日期"] = pd.to_datetime(df["日期"])

        df = df.sort_values("日期")
        df = df.drop_duplicates("日期")

        df = df[
            df["日期"] <= pd.Timestamp(trade_date)
        ].reset_index(drop=True)

        if len(df) < 61:
            raise ValueError("历史交易日不足61日")

        if df.iloc[-1]["日期"].strftime(
            "%Y-%m-%d"
        ) != trade_date:
            raise ValueError("K线与筹码日期不一致")

        cols = [
            "开盘", "收盘", "最高", "最低",
            "成交量", "成交额", "换手率", "涨跌幅"
        ]

        for col in cols:
            df[col] = pd.to_numeric(
                df[col], errors="coerce"
            )

        if not np.isfinite(
            df[cols].to_numpy(dtype=float)
        ).all():
            raise ValueError("K线存在无效数值")

        if (df["成交量"] < 0).any():
            raise ValueError("成交量异常")

        # 计算移动平均线
        for n in [5, 10, 20, 60]:
            df[f"MA{n}"] = (
                df["收盘"].rolling(n).mean()
            )

        # 前20日平均成交量，不含当天
        df["VOL_MA20"] = (
            df["成交量"]
            .shift(1)
            .rolling(20)
            .mean()
        )

        df["VOL_RATIO20"] = (
            df["成交量"] /
            df["VOL_MA20"].replace(0, np.nan)
        )

        # OBV能量潮
        direction = np.sign(
            df["收盘"].diff()
        ).fillna(0)

        df["OBV"] = (
            direction * df["成交量"]
        ).cumsum()

        df["OBV_MA20"] = (
            df["OBV"].rolling(20).mean()
        )

        # 前20日、60日压力位
        df["HIGH20"] = (
            df["最高"].shift(1).rolling(20).max()
        )

        df["HIGH60"] = (
            df["最高"].shift(1).rolling(60).max()
        )

        df["LOW20"] = (
            df["最低"].shift(1).rolling(20).min()
        )

        last = df.iloc[-1]

        close = float(last["收盘"])
        volume = float(last["成交量"])
        avg20 = float(last["VOL_MA20"])

        if avg20 <= 0 or close <= 0:
            raise ValueError("成交量或价格异常")

        ratio = volume / avg20

        # 最近一年最高价及回撤
        year_start = (
            pd.Timestamp(trade_date)
            - pd.Timedelta(days=365)
        )

        year_df = df[df["日期"] >= year_start]

        high_year = float(year_df["最高"].max())

        drawdown = (
            1 - close / high_year
        ) * 100

        # 量能状态
        if ratio >= 3:
            volume_signal = "异常放量"
        elif ratio >= 2:
            volume_signal = "显著放量"
        elif ratio >= 1.5:
            volume_signal = "放量"
        elif ratio >= 1.2:
            volume_signal = "温和放量"
        elif ratio < 0.7:
            volume_signal = "明显缩量"
        else:
            volume_signal = "正常"

        # 量价突破初筛
        breakout = (
            close > float(last["HIGH20"])
            and ratio >= 1.5
            and close > float(last["MA20"])
        )

        technical = {
            "日期": trade_date,
            "收盘价": round(close, 2),
            "涨跌幅": float(last["涨跌幅"]),
            "当日成交量": int(volume),
            "前20日平均成交量": round(avg20, 2),
            "20日相对成交量": round(ratio, 3),
            "成交量单位": "手",
            "成交额": float(last["成交额"]),
            "换手率": float(last["换手率"]),

            "MA5": round(float(last["MA5"]), 2),
            "MA10": round(float(last["MA10"]), 2),
            "MA20": round(float(last["MA20"]), 2),
            "MA60": round(float(last["MA60"]), 2),

            "OBV": float(last["OBV"]),
            "OBV_MA20": float(last["OBV_MA20"]),
            "OBV近5日变化": float(
                df["OBV"].iloc[-1] -
                df["OBV"].iloc[-6]
            ),

            "前20日最高价": float(last["HIGH20"]),
            "前60日最高价": float(last["HIGH60"]),
            "前20日最低价": float(last["LOW20"]),

            "近一年最高价": round(high_year, 2),
            "近一年高点回撤": round(drawdown, 2),
            "一年窗口K线数量": len(year_df),

            "量能状态": volume_signal,
            "放量突破": bool(breakout),
            "数据状态": "SUCCESS"
        }

        # 保留最近120日K线
        history = df.tail(120).copy()

        history["日期"] = (
            history["日期"].dt.strftime("%Y-%m-%d")
        )

        history_cols = [
            "日期", "开盘", "收盘", "最高",
            "最低", "成交量", "成交额",
            "涨跌幅", "换手率",
            "MA5", "MA10", "MA20", "MA60",
            "VOL_MA20", "VOL_RATIO20", "OBV"
        ]

        records = json.loads(
            history[history_cols].to_json(
                orient="records",
                force_ascii=False
            )
        )

        stock["technical"] = technical
        stock["kline_history"] = records

        volume_success += 1

        print(
            f"{name} 量价SUCCESS | "
            f"成交量:{int(volume)}手 | "
            f"20日均量:{avg20:.0f}手 | "
            f"相对成交量:{ratio:.2f}倍 | "
            f"{volume_signal} | "
            f"突破:{breakout}",
            flush=True
        )

    except Exception as e:
        volume_errors[code] = str(e)
        stock["technical"] = {
            "数据状态": "FAILED",
            "错误": str(e)
        }
        print(name, "量价FAILED", str(e), flush=True)

    time.sleep(0.5)

# 记录量价采集状态
database["technical_updated_at"] = (
    datetime.now(
        ZoneInfo("Asia/Shanghai")
    ).isoformat()
)

database["technical_success_count"] = volume_success
database["technical_total_count"] = len(
    database["stocks"]
)
database["technical_errors"] = volume_errors

# 安全写入，避免产生不完整文件
temp_file = DATA_FILE + ".tmp"

with open(temp_file, "w", encoding="utf-8") as f:
    json.dump(
        database,
        f,
        ensure_ascii=False,
        indent=2,
        allow_nan=False
    )

os.replace(temp_file, DATA_FILE)

print("================================")
print("筹码+量价数据采集完成")
print("量价成功数量:", volume_success)
print("量价失败数量:", len(volume_errors))
print("================================")
