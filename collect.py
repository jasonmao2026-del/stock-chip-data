
# ==========================================================
# A股智能选股数据采集系统 V4.0
# 筹码 + 量价 + OBV + A/B轮动 + 智能预筛选
#
# 输出：
# 1. latest.json             全量股票数据库
# 2. daily_screening.json    当日分组精简数据
# 3. daily_candidates.json   AI深度分析候选股票
# ==========================================================

import akshare as ak
import pandas as pd
import numpy as np
import json
import time
import os

from collections import Counter
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

# ==========================================================
# 1. 系统参数
# ==========================================================

TIMEZONE = ZoneInfo("Asia/Shanghai")

CHIP_HISTORY_DAYS = 30
KLINE_HISTORY_DAYS = 120
KLINE_LOOKBACK_DAYS = 400

MAX_CANDIDATES = 20
MAX_PRIORITY_CANDIDATES = 5

MIN_SCORE = 40

MAX_TRAPPED_RATIO = 0.70
WARNING_TRAPPED_RATIO = 0.50

BREAKOUT_VOLUME_RATIO = 1.5
PULLBACK_VOLUME_RATIO = 0.8

# 2026-11-27收盘数据对应下一交易日A组
ROTATION_ANCHOR = "2026-11-27"

DATA_FILE = "latest.json"
SCREENING_FILE = "daily_screening.json"
CANDIDATES_FILE = "daily_candidates.json"

# ==========================================================
# 2. 股票池
# ==========================================================

stocks = {
    # AI算力、半导体、服务器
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

    # CPO、光模块、光通信
    "300502": "新易盛",
    "300308": "中际旭创",
    "300394": "天孚通信",
    "002281": "光迅科技",
    "300570": "太辰光",
    "300620": "光库科技",
    "300548": "博创科技",
    "600487": "亨通光电",
    "600522": "中天科技",
    "600498": "烽火通信",
    "600105": "永鼎股份",
    "300395": "菲利华",
    "300252": "金信诺",
    "300913": "兆龙互连",
    "002897": "意华股份",

    # PCB、电子元器件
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

    # 机器人、工业自动化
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

    # 新能源、储能、电网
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

    # 创新药、生物医药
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

    # 液冷、数据中心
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

    # 有色金属、关键新材料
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

    # 其他优质行业龙头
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

# ==========================================================
# 3. 基础工具
# ==========================================================

def timestamp():
    return datetime.now(TIMEZONE).isoformat()


def number(value, default=None):
    try:
        value = float(value)
        if np.isfinite(value):
            return value
    except (ValueError, TypeError):
        pass
    return default


def retry_request(func, attempts=3, delay=3):
    for attempt in range(attempts):
        try:
            result = func()

            if result is None or result.empty:
                raise ValueError("接口返回空数据")

            return result

        except Exception:
            if attempt == attempts - 1:
                raise

            time.sleep(delay)


def save_json(filename, data, compact=False):

    temp_file = filename + ".tmp"

    with open(temp_file, "w", encoding="utf-8") as f:

        if compact:
            json.dump(
                data,
                f,
                ensure_ascii=False,
                separators=(",", ":"),
                allow_nan=False
            )
        else:
            json.dump(
                data,
                f,
                ensure_ascii=False,
                indent=2,
                allow_nan=False
            )

    os.replace(temp_file, filename)

    size = os.path.getsize(filename) / 1024

    print(
        f"文件已保存: {filename} | "
        f"{size:.1f} KB",
        flush=True
    )


# ==========================================================
# 4. 交易日与A/B轮动
# ==========================================================

def get_trade_calendar():

    calendar = retry_request(
        lambda: ak.calendar_trade_date_hist_sina()
    )

    dates = pd.to_datetime(
        calendar["trade_date"]
    )

    return sorted(
        set(dates.dt.strftime("%Y-%m-%d"))
    )


def get_expected_trade_date(calendar):

    now = datetime.now(TIMEZONE)

    # 15:30之前不使用当天未完成的日线
    if (now.hour, now.minute) < (15, 30):
        cutoff = (
            now - timedelta(days=1)
        ).strftime("%Y-%m-%d")
    else:
        cutoff = now.strftime("%Y-%m-%d")

    completed = [
        d for d in calendar
        if d <= cutoff
    ]

    if not completed:
        raise ValueError("无法确定最近交易日")

    return completed[-1]


def get_active_group(trade_date, calendar):

    if ROTATION_ANCHOR not in calendar:
        raise ValueError("交易日历缺少轮动基准日期")

    if trade_date not in calendar:
        raise ValueError("交易日历缺少数据日期")

    difference = (
        calendar.index(trade_date)
        - calendar.index(ROTATION_ANCHOR)
    )

    return "A" if difference % 2 == 0 else "B"


def get_next_trade_date(trade_date, calendar):

    future = [
        d for d in calendar
        if d > trade_date
    ]

    return future[0] if future else None


# 按股票池原有顺序交替分组
# 尽量让不同行业均匀分布在两组
GROUP_A = list(stocks.keys())[::2]
GROUP_B = list(stocks.keys())[1::2]

print("================================")
print("智能选股采集系统 V4.0")
print("股票池数量:", len(stocks))
print("A组数量:", len(GROUP_A))
print("B组数量:", len(GROUP_B))
print("================================")


# ==========================================================
# 5. 筹码数据采集
# ==========================================================

def collect_chip(code, trade_date):

    df = retry_request(
        lambda: ak.stock_cyq_em(
            symbol=code,
            adjust="qfq"
        ),
        delay=5
    )

    df = df.copy()

    df["日期"] = pd.to_datetime(
        df["日期"]
    )

    df = (
        df.sort_values("日期")
        .drop_duplicates("日期")
    )

    df = df[
        df["日期"] <= pd.Timestamp(trade_date)
    ]

    df = df.tail(CHIP_HISTORY_DAYS).copy()

    if df.empty:
        raise ValueError("有效筹码数据为空")

    df["获利比例"] = pd.to_numeric(
        df["获利比例"],
        errors="coerce"
    )

    valid = df["获利比例"].between(0, 1)

    if not valid.all():
        raise ValueError("筹码获利比例异常")

    df["套牢比例"] = (
        1 - df["获利比例"]
    )

    df["日期"] = (
        df["日期"].dt.strftime("%Y-%m-%d")
    )

    history = json.loads(
        df.to_json(
            orient="records",
            force_ascii=False
        )
    )

    return {
        "latest": history[-1],
        "history": history
    }


# ==========================================================
# 6. K线、成交量、均线、OBV
# ==========================================================

def collect_technical(code, trade_date):

    start_date = (
        pd.Timestamp(trade_date)
        - pd.Timedelta(days=KLINE_LOOKBACK_DAYS)
    ).strftime("%Y%m%d")

    df = retry_request(
        lambda: ak.stock_zh_a_hist_em(
            symbol=code,
            period="daily",
            start_date=start_date,
            end_date=trade_date.replace("-", ""),
            adjust="qfq"
        )
    )

    df = df.copy()

    df["日期"] = pd.to_datetime(df["日期"])

    df = (
        df.sort_values("日期")
        .drop_duplicates("日期")
    )

    df = df[
        df["日期"] <= pd.Timestamp(trade_date)
    ].reset_index(drop=True)

    if len(df) < 61:
        raise ValueError("历史K线不足61日")

    actual_date = (
        df.iloc[-1]["日期"]
        .strftime("%Y-%m-%d")
    )

    if actual_date != trade_date:
        raise ValueError("K线与筹码日期不一致")

    numeric_cols = [
        "开盘",
        "收盘",
        "最高",
        "最低",
        "成交量",
        "成交额",
        "换手率",
        "涨跌幅"
    ]

    for col in numeric_cols:

        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

    if not np.isfinite(
        df[numeric_cols].to_numpy(dtype=float)
    ).all():
        raise ValueError("K线存在无效数值")

    if (df["成交量"] < 0).any():
        raise ValueError("成交量异常")

    if (
        df[["开盘", "收盘", "最高", "最低"]] <= 0
    ).any().any():
        raise ValueError("价格异常")

    # 移动平均线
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
        df["成交量"]
        / df["VOL_MA20"].replace(0, np.nan)
    )

    # OBV
    direction = np.sign(
        df["收盘"].diff()
    ).fillna(0)

    df["OBV"] = (
        direction * df["成交量"]
    ).cumsum()

    df["OBV_MA20"] = (
        df["OBV"].rolling(20).mean()
    )

    # 平台压力位和支撑位
    df["HIGH20"] = (
        df["最高"]
        .shift(1)
        .rolling(20)
        .max()
    )

    df["HIGH60"] = (
        df["最高"]
        .shift(1)
        .rolling(60)
        .max()
    )

    df["LOW20"] = (
        df["最低"]
        .shift(1)
        .rolling(20)
        .min()
    )

    last = df.iloc[-1]

    close = float(last["收盘"])
    volume = float(last["成交量"])

    avg20 = float(last["VOL_MA20"])

    if avg20 <= 0 or volume <= 0:
        raise ValueError("成交量异常或停牌")

    ratio = volume / avg20

    # 一年高点回撤
    year_start = (
        pd.Timestamp(trade_date)
        - pd.Timedelta(days=365)
    )

    year_df = df[
        df["日期"] >= year_start
    ]

    high_year = float(
        year_df["最高"].max()
    )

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

    # 放量突破
    df["BREAKOUT"] = (
        (df["收盘"] > df["HIGH20"])
        & (
            df["VOL_RATIO20"]
            >= BREAKOUT_VOLUME_RATIO
        )
        & (df["收盘"] > df["MA20"])
    )

    breakout = bool(
        df.iloc[-1]["BREAKOUT"]
    )

    # 最近15日是否存在有效突破
    breakout_level = None
    pullback_confirmed = False
    renewed_strength = False

    start_index = max(60, len(df) - 15)

    for i in range(start_index, len(df) - 2):

        if not bool(df.iloc[i]["BREAKOUT"]):
            continue

        level = float(
            df.iloc[i]["HIGH20"]
        )

        after = df.iloc[i + 1:-1]

        if after.empty:
            continue

        # 回踩期间平台支撑未明显失守
        support_valid = bool(
            (
                df.iloc[i + 1:]["最低"]
                >= level * 0.97
            ).all()
        )

        if not support_valid:
            continue

        # 回踩接近突破位置且成交量收缩
        pullbacks = after[
            (
                after["最低"]
                <= level * 1.03
            )
            & (
                after["VOL_RATIO20"]
                <= PULLBACK_VOLUME_RATIO
            )
            & (
                after["收盘"]
                >= level * 0.97
            )
        ]

        if pullbacks.empty:
            continue

        pullback_confirmed = True
        breakout_level = level

        # 回踩后再次转强
        strong_again = (
            close > float(df.iloc[-2]["最高"])
            and close > level
            and close > float(last["MA5"])
            and ratio >= 1.2
        )

        if strong_again:
            renewed_strength = True

    # 放量下跌风险代理信号
    distribution_risk = bool(
        ratio >= 1.5
        and float(last["涨跌幅"]) <= -3
        and close < float(last["MA20"])
    )

    # 近20日振幅
    low20 = float(last["LOW20"])
    high20 = float(last["HIGH20"])

    range20 = (
        (high20 / low20 - 1) * 100
        if low20 > 0 else None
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

        "OBV_MA20": float(
            last["OBV_MA20"]
        ),

        "OBV近5日变化": float(
            df["OBV"].iloc[-1]
            - df["OBV"].iloc[-6]
        ),

        "前20日最高价": high20,

        "前60日最高价": float(
            last["HIGH60"]
        ),

        "前20日最低价": low20,

        "近20日平台振幅": range20,

        "近一年最高价": round(
            high_year, 2
        ),

        "近一年高点回撤": round(
            drawdown, 2
        ),

        "一年窗口K线数量": len(year_df),

        "量能状态": volume_signal,

        "放量突破": breakout,

        "缩量回踩确认": pullback_confirmed,

        "突破回踩再次转强": renewed_strength,

        "突破平台价": breakout_level,

        "放量下跌风险": distribution_risk,

        "数据状态": "SUCCESS"
    }

    # 保存最近120日历史K线
    history = df.tail(
        KLINE_HISTORY_DAYS
    ).copy()

    history["日期"] = (
        history["日期"]
        .dt.strftime("%Y-%m-%d")
    )

    history_cols = [
        "日期",
        "开盘",
        "收盘",
        "最高",
        "最低",
        "成交量",
        "成交额",
        "涨跌幅",
        "换手率",
        "MA5",
        "MA10",
        "MA20",
        "MA60",
        "VOL_MA20",
        "VOL_RATIO20",
        "OBV"
    ]

    records = json.loads(
        history[history_cols].to_json(
            orient="records",
            force_ascii=False
        )
    )

    return technical, records


# ==========================================================
# 7. Python智能预筛选
# ==========================================================

def screen_stock(code, stock, expected_date):

    name = stock["name"]

    chip = stock.get("latest", {})
    tech = stock.get("technical", {})

    score = 0

    signals = []
    risks = []
    veto = []

    if code.startswith(("688", "689")):
        veto.append("科创板排除")

    if tech.get("数据状态") != "SUCCESS":
        veto.append("量价数据缺失")

    if chip.get("日期") != expected_date:
        veto.append("筹码数据过期")

    if tech.get("日期") != expected_date:
        veto.append("K线数据过期")

    trapped = number(
        chip.get("套牢比例")
    )

    profit = number(
        chip.get("获利比例")
    )

    avg_cost = number(
        chip.get("平均成本")
    )

    concentration90 = number(
        chip.get("90集中度")
    )

    concentration70 = number(
        chip.get("70集中度")
    )

    close = number(
        tech.get("收盘价")
    )

    ma5 = number(
        tech.get("MA5")
    )

    ma20 = number(
        tech.get("MA20")
    )

    ma60 = number(
        tech.get("MA60")
    )

    ratio = number(
        tech.get("20日相对成交量")
    )

    obv = number(
        tech.get("OBV")
    )

    obv_ma20 = number(
        tech.get("OBV_MA20")
    )

    obv_change = number(
        tech.get("OBV近5日变化")
    )

    drawdown = number(
        tech.get("近一年高点回撤")
    )

    required = [
        trapped,
        profit,
        avg_cost,
        concentration90,
        concentration70,
        close,
        ma5,
        ma20,
        ratio,
        obv,
        obv_ma20,
        obv_change
    ]

    if any(x is None for x in required):
        veto.append("核心指标不完整")

    if trapped is not None:

        if not 0 <= trapped <= 1:
            veto.append("套牢比例异常")

    if avg_cost is not None and avg_cost <= 0:
        veto.append("筹码成本异常")

    if close is not None and close <= 0:
        veto.append("股价异常")

    # 数据不足不进行评分
    if veto:

        return {
            "code": code,
            "name": name,
            "score": 0,
            "status": "EXCLUDED",
            "signals": [],
            "risks": [],
            "veto": veto,
            "priority": False,
            "metrics": tech,
            "chip": chip
        }

    # ------------------------------------------------------
    # 筹码风险否决
    # ------------------------------------------------------

    if trapped >= MAX_TRAPPED_RATIO:

        veto.append(
            "总体套牢比例达到70%"
        )

    if (
        trapped >= WARNING_TRAPPED_RATIO
        and close < avg_cost * 0.95
    ):

        veto.append(
            "套牢比例较高且明显低于平均成本"
        )

    if tech.get("放量下跌风险"):

        veto.append(
            "放量下跌且跌破MA20"
        )

    # ------------------------------------------------------
    # 筹码评分
    # ------------------------------------------------------

    if trapped <= 0.30:

        score += 10

        signals.append(
            "总体套牢比例较低"
        )

    elif trapped >= 0.50:

        risks.append(
            "总体套牢比例超过50%"
        )

    if close >= avg_cost:

        score += 10

        signals.append(
            "股价站上平均筹码成本"
        )

    # ------------------------------------------------------
    # 均线评分
    # ------------------------------------------------------

    if close > ma20:

        score += 15

        signals.append(
            "站上MA20"
        )

    if ma5 > ma20:

        score += 10

        signals.append(
            "MA5强于MA20"
        )

    if ma60 is not None and close < ma60:

        risks.append(
            "尚未站上MA60"
        )

    # ------------------------------------------------------
    # OBV评分
    # ------------------------------------------------------

    if obv > obv_ma20 and obv_change > 0:

        score += 15

        signals.append(
            "OBV趋势转强"
        )

    # ------------------------------------------------------
    # 回撤评分
    # ------------------------------------------------------

    if (
        drawdown is not None
        and drawdown >= 15
        and close >= ma20
    ):

        score += 5

        signals.append(
            "高点回撤后出现企稳迹象"
        )

    # ------------------------------------------------------
    # 量价核心信号
    # ------------------------------------------------------

    breakout = bool(
        tech.get("放量突破")
    )

    pullback = bool(
        tech.get("缩量回踩确认")
    )

    renewed = bool(
        tech.get("突破回踩再次转强")
    )

    if breakout:

        score += 25

        signals.append(
            "放量突破20日平台"
        )

    if renewed:

        score += 30

        signals.append(
            "放量突破-缩量回踩-再次转强"
        )

    elif pullback:

        signals.append(
            "缩量回踩等待转强"
        )

    # ------------------------------------------------------
    # 威科夫代理信号
    # 不代表真实吸筹或主力行为确认
    # ------------------------------------------------------

    if tech.get("放量下跌风险"):

        wyckoff = "潜在派发风险"

    elif renewed:

        wyckoff = "回踩后转强候选"

    elif breakout:

        wyckoff = "SOS强势突破候选"

    elif (
        close > ma20
        and obv_change > 0
        and ratio < 1.2
    ):

        wyckoff = "企稳或潜在吸筹观察"

    else:

        wyckoff = "阶段未确认"

    # 防止过度追高
    if close > ma20 * 1.15:

        score -= 20

        risks.append(
            "股价偏离MA20超过15%"
        )

    if ratio >= 3:

        risks.append(
            "异常放量需确认是否派发"
        )

    score = max(
        0,
        min(100, score)
    )

    # 非当日分组重大突破优先信号
    priority = bool(
        not veto
        and score >= MIN_SCORE
        and (breakout or renewed)
        and obv_change > 0
        and trapped <= 0.40
        and close <= ma20 * 1.15
    )

    if veto:
        status = "EXCLUDED"

    elif score >= MIN_SCORE:
        status = "CANDIDATE"

    else:
        status = "WATCH"

    metrics = {
        "日期": expected_date,
        "收盘价": close,
        "涨跌幅": tech.get("涨跌幅"),
        "MA5": ma5,
        "MA20": ma20,
        "MA60": ma60,

        "20日相对成交量": ratio,

        "前20日平均成交量":
            tech.get("前20日平均成交量"),

        "获利比例": profit,
        "套牢比例": trapped,

        "平均筹码成本": avg_cost,

        "90集中度": concentration90,

        "70集中度": concentration70,

        "OBV近5日变化": obv_change,

        "近一年高点回撤": drawdown,

        "前20日最高价":
            tech.get("前20日最高价"),

        "前20日最低价":
            tech.get("前20日最低价"),

        "突破平台价":
            tech.get("突破平台价"),

        "放量突破": breakout,

        "缩量回踩确认": pullback,

        "突破回踩再次转强": renewed,

        "威科夫代理信号": wyckoff
    }

    return {
        "code": code,
        "name": name,
        "score": score,
        "status": status,
        "signals": signals,
        "risks": risks,
        "veto": veto,
        "priority": priority,
        "metrics": metrics,
        "chip": chip
    }


# ==========================================================
# 8. 主程序：全量采集
# ==========================================================

def main():

    calendar = get_trade_calendar()

    expected_date = get_expected_trade_date(
        calendar
    )

    active_group = get_active_group(
        expected_date,
        calendar
    )

    analysis_date = get_next_trade_date(
        expected_date,
        calendar
    )

    active_codes = (
        GROUP_A
        if active_group == "A"
        else GROUP_B
    )

    inactive_codes = (
        GROUP_B
        if active_group == "A"
        else GROUP_A
    )

    print("数据交易日:", expected_date)
    print("计划分析日期:", analysis_date)
    print("当前分析分组:", active_group)
    print("当前分组数量:", len(active_codes))

    database = {
        "updated_at": timestamp(),
        "source": "AKShare",
        "version": ak.__version__,
        "system_version": "4.0",
        "adjust": "qfq",
        "trade_date": expected_date,
        "analysis_date": analysis_date,
        "active_group": active_group,
        "stocks": {},
        "errors": {},
        "technical_errors": {}
    }

    # ------------------------------------------------------
    # 第一阶段：采集全部股票筹码
    # ------------------------------------------------------

    print("开始采集全部股票筹码", flush=True)

    for index, (code, name) in enumerate(
        stocks.items(), 1
    ):

        try:

            chip_data = collect_chip(
                code,
                expected_date
            )

            database["stocks"][code] = {
                "name": name,
                "latest": chip_data["latest"],
                "history": chip_data["history"]
            }

            print(
                f"[{index}/{len(stocks)}] "
                f"{name} 筹码SUCCESS",
                flush=True
            )

        except Exception as e:

            database["errors"][code] = str(e)

            print(
                f"{name} 筹码FAILED: {e}",
                flush=True
            )

        time.sleep(2)

    if not database["stocks"]:

        raise SystemExit(
            "全部筹码请求失败，停止更新"
        )

    # ------------------------------------------------------
    # 第二阶段：采集全部股票量价数据
    # ------------------------------------------------------

    print("开始采集全部股票量价", flush=True)

    volume_success = 0

    for index, (code, stock) in enumerate(
        database["stocks"].items(), 1
    ):

        name = stock["name"]

        try:

            chip_date = stock["latest"]["日期"]

            if chip_date != expected_date:

                raise ValueError(
                    f"筹码数据过期: {chip_date}"
                )

            technical, history = collect_technical(
                code,
                chip_date
            )

            stock["technical"] = technical

            stock["kline_history"] = history

            volume_success += 1

            print(
                f"[{index}] {name} 量价SUCCESS | "
                f"量比:"
                f"{technical['20日相对成交量']} | "
                f"突破:"
                f"{technical['放量突破']}",
                flush=True
            )

        except Exception as e:

            database["technical_errors"][code] = (
                str(e)
            )

            stock["technical"] = {
                "数据状态": "FAILED",
                "错误": str(e)
            }

            print(
                f"{name} 量价FAILED: {e}",
                flush=True
            )

        time.sleep(0.5)

    database["success_count"] = len(
        database["stocks"]
    )

    database["total_count"] = len(stocks)

    database["technical_updated_at"] = timestamp()

    database["technical_success_count"] = (
        volume_success
    )

    database["technical_total_count"] = len(
        database["stocks"]
    )

    if volume_success == 0:

        raise SystemExit(
            "全部量价请求失败，停止更新"
        )

    # ------------------------------------------------------
    # 第三阶段：Python全量量化初筛
    # ------------------------------------------------------

    print("开始Python智能预筛选", flush=True)

    all_screened = {}

    for code, name in stocks.items():

        stock = database["stocks"].get(code)

        if stock is None:

            all_screened[code] = {
                "code": code,
                "name": name,
                "score": 0,
                "status": "EXCLUDED",
                "signals": [],
                "risks": [],
                "veto": ["筹码采集失败"],
                "priority": False,
                "metrics": {},
                "chip": {}
            }

            continue

        try:

            item = screen_stock(
                code,
                stock,
                expected_date
            )

        except Exception as e:

            item = {
                "code": code,
                "name": name,
                "score": 0,
                "status": "EXCLUDED",
                "signals": [],
                "risks": [],
                "veto": [
                    "预筛选异常: " + str(e)
                ],
                "priority": False,
                "metrics": {},
                "chip": {}
            }

        all_screened[code] = item

    # 当天正常分析股票
    active_results = [
        all_screened[code]
        for code in active_codes
    ]

    active_candidates = [
        item
        for item in active_results
        if item["status"] == "CANDIDATE"
    ]

    active_candidates.sort(
        key=lambda x: (
            -x["score"],
            x["code"]
        )
    )

    # 非当日分组重大突破
    priority_candidates = [
        all_screened[code]
        for code in inactive_codes
        if all_screened[code]["priority"]
        and all_screened[code]["status"]
        == "CANDIDATE"
    ]

    priority_candidates.sort(
        key=lambda x: (
            -x["score"],
            x["code"]
        )
    )

    priority_candidates = priority_candidates[
        :min(
            MAX_PRIORITY_CANDIDATES,
            MAX_CANDIDATES
        )
    ]

    # 总候选数量始终不超过20只
    regular_limit = (
        MAX_CANDIDATES
        - len(priority_candidates)
    )

    selected = (
        active_candidates[:regular_limit]
        + priority_candidates
    )

    selected.sort(
        key=lambda x: (
            -x["score"],
            x["code"]
        )
    )

    # ------------------------------------------------------
    # 第四阶段：生成精简筛选文件
    # ------------------------------------------------------

    status_count = Counter(
        item["status"]
        for item in active_results
    )

    coverage = (
        volume_success / len(stocks)
    )

    screening = {
        "updated_at": timestamp(),
        "system_version": "4.0",
        "trade_date": expected_date,
        "analysis_date": analysis_date,

        "active_group": active_group,

        "total_stock_count": len(stocks),

        "group_a_count": len(GROUP_A),
        "group_b_count": len(GROUP_B),

        "daily_analysis_count":
            len(active_results),

        "technical_success_count":
            volume_success,

        "data_coverage":
            round(coverage, 4),

        "data_quality":
            "NORMAL"
            if coverage >= 0.90
            else "DEGRADED",

        "candidate_count":
            len(active_candidates),

        "priority_candidate_count":
            len(priority_candidates),

        "excluded_count":
            status_count.get("EXCLUDED", 0),

        "watch_count":
            status_count.get("WATCH", 0),

        "selected_count": len(selected),

        "group_a": GROUP_A,
        "group_b": GROUP_B,

        "stocks": active_results,

        "priority_candidates":
            priority_candidates,

        "description":
            "Python技术面预筛选，"
            "不代表正式投资推荐"
    }

    # ------------------------------------------------------
    # 第五阶段：生成AI候选股票详细数据
    # ------------------------------------------------------

    candidates = {
        "updated_at": timestamp(),
        "system_version": "4.0",

        "trade_date": expected_date,
        "analysis_date": analysis_date,

        "active_group": active_group,

        "total_stock_count": len(stocks),

        "daily_analysis_count":
            len(active_codes),

        "candidate_count": len(selected),

        "priority_candidate_count":
            len(priority_candidates),

        "data_coverage":
            round(coverage, 4),

        "data_quality":
            screening["data_quality"],

        "fundamental_data_status":
            "REQUIRES_EXTERNAL_VERIFICATION",

        "chip_distribution_status":
            "SUMMARY_ONLY",

        "formal_recommendation_status":
            "NOT_EVALUATED",

        "instructions": [
            "Python评分仅用于预筛选",
            "正式推荐必须核实基本面",
            "核实财务增长、利润及估值",
            "核实重大公告和潜在风险",
            "核实高位套牢筹码分布",
            "套牢压力过大一票否决",
            "筹码分布证据不足不正式推荐",
            "优先突破-回踩-再次转强",
            "威科夫信号仅为技术代理",
            "数据质量不足不正式推荐",
            "每天正式推荐最多1只",
            "没有合格股票允许零推荐"
        ],

        "stocks": {}
    }

    for item in selected:

        code = item["code"]

        original = database["stocks"][code]

        candidates["stocks"][code] = {
            "name": original["name"],

            "group":
                "A" if code in GROUP_A else "B",

            "priority":
                code in inactive_codes,

            "score": item["score"],

            "signals": item["signals"],

            "risks": item["risks"],

            "metrics": item["metrics"],

            "latest": original["latest"],

            # 保留30日筹码历史
            "history": original["history"],

            "technical": original["technical"],

            # AI默认只读取最近60日K线
            "kline_history":
                original["kline_history"][-60:]
        }

    database["screening_summary"] = {
        "active_group": active_group,
        "daily_analysis_count": len(active_codes),
        "candidate_count": len(selected),
        "priority_count": len(priority_candidates),
        "data_coverage": round(coverage, 4)
    }

    # ------------------------------------------------------
    # 第六阶段：安全保存文件
    # ------------------------------------------------------

    save_json(
        DATA_FILE,
        database
    )

    save_json(
        SCREENING_FILE,
        screening,
        compact=True
    )

    save_json(
        CANDIDATES_FILE,
        candidates,
        compact=True
    )

    # ------------------------------------------------------
    # 第七阶段：运行结果汇总
    # ------------------------------------------------------

    print("\n================================")
    print("V4.0智能选股采集完成")
    print("================================")

    print("数据日期:", expected_date)
    print("分析日期:", analysis_date)

    print("股票池数量:", len(stocks))

    print(
        "筹码成功数量:",
        database["success_count"]
    )

    print(
        "筹码失败数量:",
        len(database["errors"])
    )

    print("量价成功数量:", volume_success)

    print(
        "量价失败数量:",
        len(database["technical_errors"])
    )

    print(
        "数据覆盖率:",
        f"{coverage:.1%}"
    )

    print("当前分组:", active_group)

    print(
        "当日分析股票数量:",
        len(active_codes)
    )

    print(
        "当日候选数量:",
        len(active_candidates)
    )

    print(
        "跨组优先候选:",
        len(priority_candidates)
    )

    print(
        "最终AI分析数量:",
        len(selected)
    )

    print(
        "风险排除数量:",
        status_count.get("EXCLUDED", 0)
    )

    print("\nAI深度分析候选名单:")

    for i, item in enumerate(selected, 1):

        print(
            f"{i:02d}. "
            f"{item['code']} "
            f"{item['name']} | "
            f"评分:{item['score']} | "
            f"优先:{item['priority']}"
        )

    print("\n输出文件:")

    print("1. latest.json")
    print("2. daily_screening.json")
    print("3. daily_candidates.json")

    print("================================")


if __name__ == "__main__":
    main()
