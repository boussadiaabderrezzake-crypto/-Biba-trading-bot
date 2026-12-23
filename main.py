import subprocess, sys
for pkg in ["pyTelegramBotAPI", "ccxt", "pandas", "numpy", "ta", "requests"]:
    try:
        __import__("telebot" if "Telegram" in pkg else pkg)
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", pkg])

import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import threading, time, json, os, requests
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor
import ccxt, pandas as pd, numpy as np, ta

BOT_TOKEN = "9014094193:AAG5Bz3qCet-rc4CHX6n4unriSEDM_lxR70"
CHANNEL_ID = "-1005959092193"
BOT_USERNAME = "@BibaGoldSignal_bot"
BOT_URL = "https://t.me/BibaGoldSignal_bot"
WHATSAPP_URL = "https://wa.me/213796734299"
PHONE = "+213796734299"
GROUP_URL = "https://t.me/+2UHG-R5unVgyNDU8"

VISITOR_PASSWORD = "BIBA3026"
PREVIEW_LIMIT = 2
STATE_FILE = "bot_state.json"
ADMIN_IDS = []

PLANS = {
    "1m": {"label": "شهر واحد", "price": 30, "days": 30},
    "3m": {"label": "3 أشهر", "price": 90, "days": 90},
    "6m": {"label": "6 أشهر", "price": 120, "days": 180},
    "9m": {"label": "9 أشهر", "price": 180, "days": 270},
    "1y": {"label": "سنة كاملة", "price": 200, "days": 365},
}

ASSETS = {
    "XAUUSD": {"cat": "commodity", "name": "الذهب", "yahoo": "GC=F", "tv": "OANDA:XAUUSD"},
    "XAGUSD": {"cat": "commodity", "name": "الفضة", "yahoo": "SI=F", "tv": "OANDA:XAGUSD"},
    "WTI":    {"cat": "commodity", "name": "النفط", "yahoo": "CL=F", "tv": "NYMEX:CL1!"},
    "EURUSD": {"cat": "fx", "name": "يورو/دولار", "yahoo": "EURUSD=X", "tv": "OANDA:EURUSD"},
    "GBPUSD": {"cat": "fx", "name": "باوند/دولار", "yahoo": "GBPUSD=X", "tv": "OANDA:GBPUSD"},
    "USDJPY": {"cat": "fx", "name": "دولار/ين",   "yahoo": "USDJPY=X", "tv": "OANDA:USDJPY"},
    "USDCHF": {"cat": "fx", "name": "دولار/فرنك", "yahoo": "USDCHF=X", "tv": "OANDA:USDCHF"},
    "AUDUSD": {"cat": "fx", "name": "أسترالي/دولار", "yahoo": "AUDUSD=X", "tv": "OANDA:AUDUSD"},
    "NZDUSD": {"cat": "fx", "name": "نيوزلندي/دولار", "yahoo": "NZDUSD=X", "tv": "OANDA:NZDUSD"},
    "USDCAD": {"cat": "fx", "name": "دولار/كندي", "yahoo": "USDCAD=X", "tv": "OANDA:USDCAD"},
    "BTCUSD": {"cat": "crypto", "name": "بيتكوين", "ccxt": "BTC/USDT:USDT", "tv": "BINANCE:BTCUSDT"},
    "ETHUSD": {"cat": "crypto", "name": "إيثيريوم", "ccxt": "ETH/USDT:USDT", "tv": "BINANCE:ETHUSDT"},
    "BNBUSD": {"cat": "crypto", "name": "BNB",     "ccxt": "BNB/USDT:USDT", "tv": "BINANCE:BNBUSDT"},
    "SOLUSD": {"cat": "crypto", "name": "سولانا",  "ccxt": "SOL/USDT:USDT", "tv": "BINANCE:SOLUSDT"},
    "XRPUSD": {"cat": "crypto", "name": "ريبل",    "ccxt": "XRP/USDT:USDT", "tv": "BINANCE:XRPUSDT"},
    "AAPL":   {"cat": "stock", "name": "أبل",       "yahoo": "AAPL", "tv": "NASDAQ:AAPL"},
    "MSFT":   {"cat": "stock", "name": "مايكروسوفت", "yahoo": "MSFT", "tv": "NASDAQ:MSFT"},
    "GOOGL":  {"cat": "stock", "name": "جوجل",      "yahoo": "GOOGL", "tv": "NASDAQ:GOOGL"},
    "AMZN":   {"cat": "stock", "name": "أمازون",    "yahoo": "AMZN", "tv": "NASDAQ:AMZN"},
    "META":   {"cat": "stock", "name": "ميتا",      "yahoo": "META", "tv": "NASDAQ:META"},
    "TSLA":   {"cat": "stock", "name": "تسلا",      "yahoo": "TSLA", "tv": "NASDAQ:TSLA"},
    "NVDA":   {"cat": "stock", "name": "إنفيديا",   "yahoo": "NVDA", "tv": "NASDAQ:NVDA"},
    "EURJPY.m": {"cat": "fx", "name": "EURJPY.m يورو/ين", "yahoo": "EURJPY=X", "tv": "OANDA:EURJPY"},
    "EURNZD.m": {"cat": "fx", "name": "EURNZD.m يورو/نيوزلندي", "yahoo": "EURNZD=X", "tv": "OANDA:EURNZD"},
    "BTCGBP.m": {"cat": "crypto", "name": "BTCGBP.m بيتكوين/باوند", "yahoo": "BTC-GBP", "tv": "FX_IDC:BTCGBP"},
    "GBPCAD.m": {"cat": "fx", "name": "GBPCAD.m باوند/كندي", "yahoo": "GBPCAD=X", "tv": "OANDA:GBPCAD"},
    "GBPCHF.m": {"cat": "fx", "name": "GBPCHF.m باوند/فرنك", "yahoo": "GBPCHF=X", "tv": "OANDA:GBPCHF"},
    "GBPJPY.m": {"cat": "fx", "name": "GBPJPY.m باوند/ين", "yahoo": "GBPJPY=X", "tv": "OANDA:GBPJPY"},
    "GBPNZD.m": {"cat": "fx", "name": "GBPNZD.m باوند/نيوزلندي", "yahoo": "GBPNZD=X", "tv": "OANDA:GBPNZD"},
    "GBPUSD.m": {"cat": "fx", "name": "GBPUSD.m باوند/دولار", "yahoo": "GBPUSD=X", "tv": "OANDA:GBPUSD"},
    "BTCEUR.m": {"cat": "crypto", "name": "BTCEUR.m بيتكوين/يورو", "yahoo": "BTC-EUR", "tv": "FX_IDC:BTCEUR"},
    "EURGBP.m": {"cat": "fx", "name": "EURGBP.m يورو/باوند", "yahoo": "EURGBP=X", "tv": "OANDA:EURGBP"},
    "AUDCAD.m": {"cat": "fx", "name": "AUDCAD.m أسترالي/كندي", "yahoo": "AUDCAD=X", "tv": "OANDA:AUDCAD"},
    "BTCXAU.m": {"cat": "crypto", "name": "BTCXAU.m بيتكوين/ذهب", "yahoo": "BTC-XAU", "tv": "FX_IDC:BTCXAU"},
    "XAUAUD.m": {"cat": "commodity", "name": "XAUAUD.m ذهب/أسترالي", "yahoo": "XAUAUD=X", "tv": "OANDA:XAUAUD"},
    "XAUEUR.m": {"cat": "commodity", "name": "XAUEUR.m ذهب/يورو", "yahoo": "XAUEUR=X", "tv": "OANDA:XAUEUR"},
    "XAUGBP.m": {"cat": "commodity", "name": "XAUGBP.m ذهب/باوند", "yahoo": "XAUGBP=X", "tv": "OANDA:XAUGBP"},
    "XAUJPY.m": {"cat": "commodity", "name": "XAUJPY.m ذهب/ين", "yahoo": "XAUJPY=X", "tv": "OANDA:XAUJPY"},
    "XAUUSD.m": {"cat": "commodity", "name": "XAUUSD.m ذهب/دولار", "yahoo": "GC=F", "tv": "OANDA:XAUUSD"},
    "XAGEUR.m": {"cat": "commodity", "name": "XAGEUR.m فضة/يورو", "yahoo": "XAGEUR=X", "tv": "OANDA:XAGEUR"},
    "XAGUSD.m": {"cat": "commodity", "name": "XAGUSD.m فضة/دولار", "yahoo": "SI=F", "tv": "OANDA:XAGUSD"},
}

TFS = {
    "1m":  {"ccxt": "1m",  "yh": "1m",  "yhr": "1d",  "tv": "1",   "label": "M1 (1 دقيقة)",   "rule": None},
    "3m":  {"ccxt": "3m",  "yh": "5m",  "yhr": "5d",  "tv": "3",   "label": "M3 (3 دقائق)",   "rule": "3min"},
    "5m":  {"ccxt": "5m",  "yh": "5m",  "yhr": "5d",  "tv": "5",   "label": "M5 (5 دقائق)",   "rule": None},
    "15m": {"ccxt": "15m", "yh": "15m", "yhr": "5d",  "tv": "15",  "label": "M15 (15 دقيقة)", "rule": None},
    "30m": {"ccxt": "30m", "yh": "30m", "yhr": "1mo", "tv": "30",  "label": "M30 (30 دقيقة)", "rule": None},
    "1h":  {"ccxt": "1h",  "yh": "60m", "yhr": "1mo", "tv": "60",  "label": "H1 (1 ساعة)",    "rule": None},
    "2h":  {"ccxt": "2h",  "yh": "60m", "yhr": "3mo", "tv": "120", "label": "H2 (2 ساعة)",    "rule": "2h"},
    "4h":  {"ccxt": "4h",  "yh": "60m", "yhr": "3mo", "tv": "240", "label": "H4 (4 ساعات)",   "rule": "4h"},
    "6h":  {"ccxt": "6h",  "yh": "60m", "yhr": "6mo", "tv": "360", "label": "H6 (6 ساعات)",   "rule": "6h"},
    "8h":  {"ccxt": "8h",  "yh": "60m", "yhr": "6mo", "tv": "480", "label": "H8 (8 ساعات)",   "rule": "8h"},
    "12h": {"ccxt": "12h", "yh": "60m", "yhr": "1y",  "tv": "720", "label": "H12 (12 ساعة)",  "rule": "12h"},
    "1d":  {"ccxt": "1d",  "yh": "1d",  "yhr": "1y",  "tv": "D",   "label": "D1 (يومي)",      "rule": None},
    "1w":  {"ccxt": "1w",  "yh": "1wk", "yhr": "5y",  "tv": "W",   "label": "W1 (أسبوعي)",    "rule": None},
    "1M":  {"ccxt": "1M",  "yh": "1mo", "yhr": "10y", "tv": "M",   "label": "MN (شهري)",      "rule": None},
    "1y":  {"ccxt": "1d",  "yh": "1d",  "yhr": "10y", "tv": "12M", "label": "Y1 (سنة)",       "rule": "365D"},
}

CATS = {
    "stock": "📈 الأسهم",
    "fx": "💱 الفوركس",
    "crypto": "🪙 العملات الرقمية والمشفرة",
    "commodity": "🛢️ السلع",
}

def algeria_time():
    return (datetime.utcnow() + timedelta(hours=1)).strftime("%Y-%m-%d %H:%M:%S")

def load_state():
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except: pass
    return {"users": {}, "auto_enabled": True, "trades": [], "calc": {}}

def save_state(s):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=2)

def get_user(state, uid):
    uid = str(uid)
    if uid not in state["users"]:
        state["users"][uid] = {"password_entered": False, "previews_used": 0, "subscription_until": 0}
    return state["users"][uid]

def is_subscribed(user):
    return user.get("subscription_until", 0) > time.time()

def can_analyze(state, uid):
    user = get_user(state, uid)
    if is_subscribed(user): return True, "subscribed"
    if user["password_entered"] and user["previews_used"] < PREVIEW_LIMIT: return True, "preview"
    return False, "blocked"

def consume_preview(state, uid):
    user = get_user(state, uid)
    if not is_subscribed(user):
        user["previews_used"] += 1
        save_state(state)

exchange = ccxt.bybit({"enableRateLimit": True, "options": {"defaultType": "linear"}})
WATCH_CACHE = {"ts": 0, "data": {}}

def resample_df(df, rule):
    if not rule or df.empty: return df
    d = df.set_index("ts").sort_index()
    agg = d.resample(rule).agg({
        "open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"
    }).dropna().reset_index()
    return agg

def fetch_data(asset_key, tf_key):
    a = ASSETS[asset_key]
    tf = TFS[tf_key]
    if a["cat"] == "crypto" and "ccxt" in a:
        try:
            raw = exchange.fetch_ohlcv(a["ccxt"], timeframe=tf["ccxt"], limit=250)
            df = pd.DataFrame(raw, columns=["ts", "open", "high", "low", "close", "volume"])
            df["ts"] = pd.to_datetime(df["ts"], unit="ms")
            if tf["rule"] in ("3min", "2h", "4h", "6h", "8h", "12h", "365D"):
                return resample_df(df, tf["rule"])
            return df
        except Exception:
            pass
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{a['yahoo']}?interval={tf['yh']}&range={tf['yhr']}"
    r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
    res = r.json()["chart"]["result"][0]
    ts = res.get("timestamp", [])
    q = res["indicators"]["quote"][0]
    df = pd.DataFrame({
        "ts": pd.to_datetime(ts, unit="s"),
        "open": q["open"], "high": q["high"], "low": q["low"],
        "close": q["close"], "volume": q.get("volume") or [0] * len(ts),
    })
    df = df.dropna().reset_index(drop=True)
    if tf["rule"]:
        df = resample_df(df, tf["rule"])
    return df

def analyze(df):
    df = df.copy()
    df["ema20"] = ta.trend.EMAIndicator(df["close"], 20).ema_indicator()
    df["ema50"] = ta.trend.EMAIndicator(df["close"], 50).ema_indicator()
    df["rsi"] = ta.momentum.RSIIndicator(df["close"], 14).rsi()
    macd = ta.trend.MACD(df["close"])
    df["macd"] = macd.macd()
    df["macd_s"] = macd.macd_signal()
    df["atr"] = ta.volatility.AverageTrueRange(df["high"], df["low"], df["close"]).average_true_range()

    last = df.iloc[-1]
    reasons, ls, ss = [], 0, 0

    if last["ema20"] > last["ema50"]: ls += 1; reasons.append("EMA صاعد")
    else: ss += 1; reasons.append("EMA هابط")

    if last["rsi"] < 30: ls += 1; reasons.append(f"RSI تشبع بيع ({last['rsi']:.1f})")
    elif last["rsi"] > 70: ss += 1; reasons.append(f"RSI تشبع شراء ({last['rsi']:.1f})")

    if last["macd"] > last["macd_s"]: ls += 1; reasons.append("MACD صاعد")
    else: ss += 1; reasons.append("MACD هابط")

    fvg_b = fvg_s = False
    for i in range(max(2, len(df) - 15), len(df)):
        if df["low"].iloc[i] > df["high"].iloc[i - 2]: fvg_b = True
        if df["high"].iloc[i] < df["low"].iloc[i - 2]: fvg_s = True
    if fvg_b: ls += 1; reasons.append("FVG صاعد")
    if fvg_s: ss += 1; reasons.append("FVG هابط")

    for i in range(max(0, len(df) - 10), len(df) - 1):
        body = abs(df["close"].iloc[i] - df["open"].iloc[i])
        nb = abs(df["close"].iloc[i + 1] - df["open"].iloc[i + 1])
        if nb > body * 1.5:
            if df["close"].iloc[i + 1] > df["open"].iloc[i + 1] and df["close"].iloc[i] < df["open"].iloc[i]:
                ls += 1; reasons.append("OB صاعد")
            if df["close"].iloc[i + 1] < df["open"].iloc[i + 1] and df["close"].iloc[i] > df["open"].iloc[i]:
                ss += 1; reasons.append("OB هابط")

    h, l = df["high"].tail(50).max(), df["low"].tail(50).min()
    r = h - l
    if r > 0:
        for lvl in [0.618, 0.705]:
            p_lvl = h - r * lvl
            if abs(last["close"] - p_lvl) / last["close"] < 0.004:
                if last["close"] > df["close"].iloc[-10:].mean():
                    ls += 1; reasons.append(f"ارتداد فيبو {lvl}")
                else:
                    ss += 1; reasons.append(f"رفض فيبو {lvl}")

    direction = "WAIT"
    if ls >= 3 and ls > ss: direction = "LONG"
    elif ss >= 3 and ss > ls: direction = "SHORT"

    price = float(last["close"])
    atr = float(last["atr"]) if not pd.isna(last["atr"]) else price * 0.01
    if direction == "LONG":
        sl, tp = round(price - atr * 1.5, 4), round(price + atr * 3.0, 4)
    elif direction == "SHORT":
        sl, tp = round(price + atr * 1.5, 4), round(price - atr * 3.0, 4)
    else:
        sl = tp = 0.0

    return {
        "direction": direction, "confidence": max(ls, ss),
        "entry": round(price, 4), "sl": sl, "tp": tp,
        "reasons": reasons,
        "rsi": float(last["rsi"]) if not pd.isna(last["rsi"]) else 0,
    }

def format_analysis(asset, tf, sig):
    a, t = ASSETS[asset], TFS[tf]
    tv_url = f"https://www.tradingview.com/chart/?symbol={a['tv']}&interval={t['tv']}"
    emoji = "🟢" if sig["direction"] == "LONG" else ("🔴" if sig["direction"] == "SHORT" else "⏸️")
    txt = (
        f"📊 تحليل {a['name']} ({asset}) — {t['label']}\n"
        f"🕐 توقيت الجزائر: {algeria_time()}\n"
        f"━━━━━━━━━━━━━━\n"
        f"💰 السعر الحالي: {sig['entry']}\n"
        f"📈 الإشارة: {emoji} {sig['direction']} (ثقة {sig['confidence']})\n"
        f"📐 RSI: {sig['rsi']:.1f}\n"
    )
    if sig["direction"] != "WAIT":
        txt += f"🎯 الدخول: {sig['entry']}\n🛑 وقف الخسارة: {sig['sl']}\n🏆 الهدف: {sig['tp']}\n"
    txt += f"📝 الأسباب: {', '.join(sig['reasons'])}\n"
    txt += f"━━━━━━━━━━━━━━\n📈 الشارت: {tv_url}\n"
    txt += f"⚠️ تحليل تعليمي — ليس نصيحة استثمارية"
    return txt, tv_url

def fetch_one_ticker(asset_key):
    a = ASSETS[asset_key]
    try:
        if a["cat"] == "crypto" and "ccxt" in a:
            t = exchange.fetch_ticker(a["ccxt"])
            price = t.get("last") or t.get("close") or 0
            pct = t.get("percentage") or 0
            return asset_key, price, pct
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{a['yahoo']}?interval=5m&range=1d"
        r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
        m = r.json()["chart"]["result"][0]["meta"]
        price = m.get("regularMarketPrice") or 0
        prev = m.get("chartPreviousClose") or m.get("previousClose") or price
        pct = ((price - prev) / prev * 100) if prev else 0
        return asset_key, price, pct
    except Exception:
        return asset_key, 0.0, 0.0

def get_market_watch(cat):
    if time.time() - WATCH_CACHE["ts"] < 60 and cat in WATCH_CACHE["data"]:
        return WATCH_CACHE["data"][cat]
    keys = [k for k, v in ASSETS.items() if v["cat"] == cat]
    out = {}
    with ThreadPoolExecutor(max_workers=8) as ex:
        for ak, price, pct in ex.map(fetch_one_ticker, keys):
            out[ak] = {"price": price, "pct": pct}
    WATCH_CACHE["data"][cat] = out
    WATCH_CACHE["ts"] = time.time()
    return out

def build_watch_text(cat, sort_field="price", order="asc"):
    data = get_market_watch(cat)
    items = [(k, v["price"], v["pct"]) for k, v in data.items()]
    if sort_field == "price":
        items.sort(key=lambda x: x[1], reverse=(order == "desc"))
    elif sort_field == "pct":
        items.sort(key=lambda x: x[2], reverse=(order == "desc"))
    elif sort_field == "name":
        items.sort(key=lambda x: ASSETS[x[0]]["name"], reverse=(order == "desc"))

    lines = [
        f"📊 طلبات الأسعار (MT5 Market Watch) — {CATS[cat]}",
        f"🕐 توقيت الجزائر: {algeria_time()}",
        "━━━━━━━━━━━━━━",
        "الرمز | السعر | التغير %",
    ]
    for k, price, pct in items:
        arrow = "🟢" if pct >= 0 else "🔴"
        lines.append(f"{k} | {price:.4f} | {arrow} {pct:+.2f}%")
    lines.append("━━━━━━━━━━━━━━")
    lines.append(f"🔄 الترتيب: {sort_field} ({'تصاعدي ⬆️' if order == 'asc' else 'تنازلي ⬇️'})")
    return "\n".join(lines)

def watch_kb(cat, sort_field="price", order="asc"):
    kb = InlineKeyboardMarkup(row_width=2)
    kb.add(
        InlineKeyboardButton("⬆️ سعر تصاعدي", callback_data=f"watch:{cat}:price:asc"),
        InlineKeyboardButton("⬇️ سعر تنازلي", callback_data=f"watch:{cat}:price:desc"),
    )
    kb.add(
        InlineKeyboardButton("⬆️ تغير% تصاعدي", callback_data=f"watch:{cat}:pct:asc"),
        InlineKeyboardButton("⬇️ تغير% تنازلي", callback_data=f"watch:{cat}:pct:desc"),
    )
    kb.add(
        InlineKeyboardButton("🔤 أبجدي A-Z", callback_data=f"watch:{cat}:name:asc"),
        InlineKeyboardButton("🔤 أبجدي Z-A", callback_data=f"watch:{cat}:name:desc"),
    )
    kb.add(
        InlineKeyboardButton("🔄 تحديث الأسعار", callback_data=f"watch:{cat}:{sort_field}:{order}"),
        InlineKeyboardButton("🔙 رجوع", callback_data="menu:main"),
    )
    return kb

def get_calc(state, uid):
    uid = str(uid)
    if uid not in state["calc"]:
        state["calc"][uid] = {
            "balance": 1000.0, "risk_pct": 1.0, "lot": 0.01,
            "sl_pips": 20.0, "asset": "XAUUSD", "tp_pips": 40.0,
        }
    return state["calc"][uid]

def calc_text(c):
    risk_usd = c["balance"] * (c["risk_pct"] / 100.0)
    pip_value = c["lot"] * 10.0
    est_loss = c["sl_pips"] * pip_value
    est_profit = c["tp_pips"] * pip_value
    suggested_lot = round(risk_usd / (c["sl_pips"] * 10.0), 2) if c["sl_pips"] > 0 else 0.01
    suggested_lot = max(0.01, suggested_lot)
    return (
        f"🧮 الحاسبة التفاعلية + اللوت (+/-)\n"
        f"🕐 توقيت الجزائر: {algeria_time()}\n"
        f"━━━━━━━━━━━━━━\n"
        f"📊 الأصل: {c['asset']}\n"
        f"💰 الرصيد: ${c['balance']:.2f}\n"
        f"⚖️ المخاطرة: {c['risk_pct']:.1f}% (${risk_usd:.2f})\n"
        f"🛑 وقف الخسارة: {c['sl_pips']:.1f} نقطة\n"
        f"🏆 الهدف: {c['tp_pips']:.1f} نقطة\n"
        f"🎚️ اللوت الحالي: {c['lot']:.2f}\n"
        f"━━━━━━━━━━━━━━\n"
        f"💡 اللوت المقترح: {suggested_lot:.2f}\n"
        f"📉 خسارة متوقعة عند SL: ${est_loss:.2f}\n"
        f"📈 ربح متوقع عند TP: ${est_profit:.2f}\n"
        f"📊 نسبة R:R: 1:{c['tp_pips']/c['sl_pips'] if c['sl_pips'] else 0:.1f}"
    )

def calc_kb(c):
    kb = InlineKeyboardMarkup(row_width=3)
    kb.add(
        InlineKeyboardButton("➖ لوت -0.01", callback_data="calc:lot:-1"),
        InlineKeyboardButton(f"🎚️ {c['lot']:.2f}", callback_data="calc:noop"),
        InlineKeyboardButton("➕ لوت +0.01", callback_data="calc:lot:+1"),
    )
    kb.add(
        InlineKeyboardButton("➖ لوت -0.10", callback_data="calc:lot:-10"),
        InlineKeyboardButton("➕ لوت +0.10", callback_data="calc:lot:+10"),
        InlineKeyboardButton("🔄 تصفير", callback_data="calc:lot:reset"),
    )
    kb.add(
        InlineKeyboardButton("➖ مخاطرة -0.5%", callback_data="calc:risk:-0.5"),
        InlineKeyboardButton("➕ مخاطرة +0.5%", callback_data="calc:risk:+0.5"),
    )
    kb.add(
        InlineKeyboardButton("➖ SL -5", callback_data="calc:sl:-5"),
        InlineKeyboardButton("➕ SL +5", callback_data="calc:sl:+5"),
        InlineKeyboardButton("➕ TP +5", callback_data="calc:tp:+5"),
    )
    kb.add(
        InlineKeyboardButton("💵 رصيد +100", callback_data="calc:bal:+100"),
        InlineKeyboardButton("💵 رصيد -100", callback_data="calc:bal:-100"),
    )
    kb.add(InlineKeyboardButton("🔙 رجوع للقائمة", callback_data="menu:main"))
    return kb

bot = telebot.TeleBot(BOT_TOKEN)

def plans_kb():
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("💬 اشتراك عبر واتساب", url=WHATSAPP_URL))
    kb.add(InlineKeyboardButton("📡 البوت الرسمي", url=BOT_URL))
    kb.add(InlineKeyboardButton("👥 مجموعة تلغرام", url=GROUP_URL))
    kb.add(InlineKeyboardButton("🔙 رجوع", callback_data="menu:main"))
    return kb

def main_menu(uid, state):
    kb = InlineKeyboardMarkup(row_width=2)
    kb.add(
        InlineKeyboardButton("🔍 تحليل يدوي", callback_data="menu:manual"),
        InlineKeyboardButton("📈 TradingView", callback_data="menu:tv"),
    )
    kb.add(
        InlineKeyboardButton("📊 طلبات الأسعار (MT5)", callback_data="menu:watch"),
        InlineKeyboardButton("🧮 الحاسبة + اللوت", callback_data="menu:calc"),
    )
    kb.add(
        InlineKeyboardButton("💎 الاشتراكات", callback_data="menu:plans"),
        InlineKeyboardButton("⚙️ التحليل التلقائي", callback_data="menu:auto"),
    )
    kb.add(
        InlineKeyboardButton("📱 تواصل معنا", callback_data="menu:contact"),
        InlineKeyboardButton("ℹ️ معلومات", callback_data="menu:info"),
    )
    return kb

def welcome_text(uid, state):
    user = get_user(state, uid)
    txt = (
        f"🚀 مرحباً بك في BIBA TRADE AI\n"
        f"━━━━━━━━━━━━━━\n"
        f"🕐 توقيت الجزائر: {algeria_time()}\n"
        f"📡 {BOT_USERNAME}\n\n"
    )
    if is_subscribed(user):
        txt += "✅ اشتراكك نشط — استمتع بكل الميزات\n"
    elif user["password_entered"]:
        rem = PREVIEW_LIMIT - user["previews_used"]
        txt += f"🔓 المعاينة المجانية: {rem}/{PREVIEW_LIMIT}\n"
    else:
        txt += f"🔒 للمعاينة المجانية أرسل كلمة السر:\n`{VISITOR_PASSWORD}`\n"
    return txt

@bot.message_handler(commands=["start"])
def cmd_start(msg):
    state = load_state()
    get_user(state, msg.from_user.id)
    save_state(state)
    bot.send_message(msg.chat.id, welcome_text(msg.from_user.id, state), reply_markup=main_menu(msg.from_user.id, state))

@bot.message_handler(commands=["time"])
def cmd_time(msg):
    bot.send_message(msg.chat.id, f"🕐 توقيت الجزائر: {algeria_time()}")

@bot.message_handler(commands=["myid"])
def cmd_myid(msg):
    bot.send_message(msg.chat.id, f"🆔 ID الخاص بك: `{msg.from_user.id}`")

@bot.message_handler(commands=["calc"])
def cmd_calc_text(msg):
    parts = msg.text.split()
    state = load_state()
    c = get_calc(state, msg.from_user.id)
    if len(parts) >= 2:
        try: c["balance"] = float(parts[1])
        except: pass
    if len(parts) >= 3:
        try: c["risk_pct"] = float(parts[2])
        except: pass
    if len(parts) >= 4:
        try: c["sl_pips"] = float(parts[3])
        except: pass
    if len(parts) >= 5:
        try: c["lot"] = float(parts[4])
        except: pass
    save_state(state)
    bot.send_message(msg.chat.id, calc_text(c), reply_markup=calc_kb(c))

@bot.message_handler(commands=["approve"])
def cmd_approve(msg):
    if msg.from_user.id not in ADMIN_IDS:
        bot.send_message(msg.chat.id, "🔒 للأدمن فقط")
        return
    parts = msg.text.split()
    if len(parts) < 3:
        bot.send_message(msg.chat.id, "الاستخدام: /approve USER_ID DAYS")
        return
    uid, days = parts[1], int(parts[2])
    state = load_state()
    user = get_user(state, uid)
    user["subscription_until"] = time.time() + days * 86400
    save_state(state)
    bot.send_message(msg.chat.id, f"✅ تم تفعيل الاشتراك للمستخدم {uid} لمدة {days} يوم")
    try:
        bot.send_message(int(uid), f"🎉 تم تفعيل اشتراكك!\n💎 لمدة {days} يوم\n🕐 {algeria_time()}")
    except: pass

@bot.message_handler(commands=["testchannel"])
def cmd_testchannel(msg):
    if msg.from_user.id not in ADMIN_IDS:
        bot.send_message(msg.chat.id, "🔒 للأدمن فقط")
        return
    try:
        bot.send_message(CHANNEL_ID, f"📡 اختبار القناة\n🚀 البوت متصل ويعمل\n🕐 {algeria_time()}\n📡 {BOT_USERNAME}")
        bot.send_message(msg.chat.id, "✅ تم إرسال رسالة اختبار للقناة")
    except Exception as e:
        bot.send_message(msg.chat.id, f"❌ فشل: {e}")

@bot.callback_query_handler(func=lambda c: True)
def cb_handler(c):
    data = c.data
    uid = c.from_user.id
    state = load_state()
    user = get_user(state, uid)

    if data == "menu:manual":
        can, reason = can_analyze(state, uid)
        if not can:
            if not user["password_entered"]:
                bot.answer_callback_query(c.id, "🔒 أرسل كلمة السر أولاً", True)
                bot.send_message(c.message.chat.id, f"أرسل كلمة السر:\n`{VISITOR_PASSWORD}`")
            else:
                bot.answer_callback_query(c.id, "🔒 انتهت المعاينات", True)
                bot.send_message(c.message.chat.id, "💎 اشترك للمتابعة:", reply_markup=plans_kb())
            return
        kb = InlineKeyboardMarkup(row_width=2)
        for k, n in CATS.items():
            kb.add(InlineKeyboardButton(n, callback_data=f"cat:{k}"))
        kb.add(InlineKeyboardButton("🔙 رجوع", callback_data="menu:main"))
        bot.edit_message_text("🔍 اختر الفئة:", c.message.chat.id, c.message.message_id, reply_markup=kb)

    elif data == "menu:watch":
        kb = InlineKeyboardMarkup(row_width=2)
        for k, n in CATS.items():
            kb.add(InlineKeyboardButton(n, callback_data=f"watch:{k}:price:asc"))
        kb.add(InlineKeyboardButton("🔙 رجوع", callback_data="menu:main"))
        bot.edit_message_text(
            "📊 طلبات الأسعار (MT5 Market Watch)\nاختر الفئة:",
            c.message.chat.id, c.message.message_id, reply_markup=kb
        )

    elif data.startswith("watch:"):
        _, cat, field, order = data.split(":")
        try:
            txt = build_watch_text(cat, field, order)
            bot.edit_message_text(txt, c.message.chat.id, c.message.message_id, reply_markup=watch_kb(cat, field, order))
        except Exception as e:
            bot.edit_message_text(f"⚠️ خطأ: {e}", c.message.chat.id, c.message.message_id)

    elif data == "menu:calc":
        calc = get_calc(state, uid)
        save_state(state)
        bot.edit_message_text(calc_text(calc), c.message.chat.id, c.message.message_id, reply_markup=calc_kb(calc))

    elif data.startswith("calc:"):
        parts = data.split(":")
        calc = get_calc(state, uid)
        action = parts[1]
        if action == "noop":
            bot.answer_callback_query(c.id)
            return
        if action == "lot":
            val = parts[2]
            if val == "reset":
                calc["lot"] = 0.01
            else:
                delta = int(val) * 0.01
                calc["lot"] = max(0.01, round(calc["lot"] + delta, 2))
        elif action == "risk":
            calc["risk_pct"] = max(0.1, round(calc["risk_pct"] + float(parts[2]), 1))
        elif action == "sl":
            calc["sl_pips"] = max(1.0, round(calc["sl_pips"] + float(parts[2]), 1))
        elif action == "tp":
            calc["tp_pips"] = max(1.0, round(calc["tp_pips"] + float(parts[2]), 1))
        elif action == "bal":
            calc["balance"] = max(10.0, round(calc["balance"] + float(parts[2]), 2))
        save_state(state)
        bot.edit_message_text(calc_text(calc), c.message.chat.id, c.message.message_id, reply_markup=calc_kb(calc))

    elif data.startswith("cat:"):
        cat = data.split(":")[1]
        kb = InlineKeyboardMarkup(row_width=2)
        for ak, av in ASSETS.items():
            if av["cat"] == cat:
                kb.add(InlineKeyboardButton(f"{av['name']} ({ak})", callback_data=f"asset:{ak}"))
        kb.add(InlineKeyboardButton("🔙 رجوع", callback_data="menu:manual"))
        bot.edit_message_text(f"🔍 اختر الأصل من {CATS[cat]}:", c.message.chat.id, c.message.message_id, reply_markup=kb)

    elif data.startswith("asset:"):
        asset = data.split(":")[1]
        kb = InlineKeyboardMarkup(row_width=3)
        for tk, tv in TFS.items():
            kb.add(InlineKeyboardButton(tv["label"], callback_data=f"tf:{asset}:{tk}"))
        kb.add(InlineKeyboardButton("🔙 رجوع", callback_data=f"cat:{ASSETS[asset]['cat']}"))
        bot.edit_message_text(f"⏱️ اختر الفريم لـ {ASSETS[asset]['name']}:", c.message.chat.id, c.message.message_id, reply_markup=kb)

    elif data.startswith("tf:"):
        _, asset, tf = data.split(":")
        can, reason = can_analyze(state, uid)
        if not can:
            bot.answer_callback_query(c.id, "🔒", True)
            return
        bot.answer_callback_query(c.id, "⏳ جاري التحليل...")
        try:
            df = fetch_data(asset, tf)
            sig = analyze(df)
            txt, tv_url = format_analysis(asset, tf, sig)
            if reason == "preview":
                consume_preview(state, uid)
                user = get_user(state, uid)
                rem = PREVIEW_LIMIT - user["previews_used"]
                txt += f"\n🔓 معاينات متبقية: {rem}/{PREVIEW_LIMIT}"
            kb = InlineKeyboardMarkup(row_width=2)
            kb.add(InlineKeyboardButton("📈 فتح الشارت", url=tv_url))
            kb.add(InlineKeyboardButton("🔄 تحليل مرة أخرى", callback_data=f"tf:{asset}:{tf}"))
            kb.add(InlineKeyboardButton("🔙 رجوع", callback_data="menu:manual"))
            bot.edit_message_text(txt, c.message.chat.id, c.message.message_id, reply_markup=kb, disable_web_page_preview=True)
        except Exception as e:
            bot.edit_message_text(f"⚠️ خطأ: {e}", c.message.chat.id, c.message.message_id)

    elif data == "menu:tv":
        kb = InlineKeyboardMarkup(row_width=2)
        for ak, av in ASSETS.items():
            kb.add(InlineKeyboardButton(f"📈 {av['name']}", url=f"https://www.tradingview.com/chart/?symbol={av['tv']}"))
        kb.add(InlineKeyboardButton("🔙 رجوع", callback_data="menu:main"))
        bot.edit_message_text("📈 فتح TradingView:", c.message.chat.id, c.message.message_id, reply_markup=kb)

    elif data == "menu:plans":
        txt = (
            f"💎 خطط الاشتراك\n━━━━━━━━━━━━━━\n🕐 {algeria_time()}\n\n"
            f"1️⃣ شهر واحد: 30$\n3️⃣ ثلاثة أشهر: 90$\n6️⃣ ستة أشهر: 120$\n"
            f"9️⃣ تسعة أشهر: 180$\n🔟 سنة كاملة: 200$\n\n"
            f"💳 للاشتراك: {WHATSAPP_URL}\n📞 {PHONE}"
        )
        bot.edit_message_text(txt, c.message.chat.id, c.message.message_id, reply_markup=plans_kb())

    elif data == "menu:auto":
        if not is_subscribed(user):
            bot.answer_callback_query(c.id, "🔒 للمشتركين فقط", True)
            bot.send_message(c.message.chat.id, "💎 اشترك أولاً:", reply_markup=plans_kb())
            return
        kb = InlineKeyboardMarkup()
        kb.add(InlineKeyboardButton("🟢 تشغيل", callback_data="auto:on"), InlineKeyboardButton("🔴 إيقاف", callback_data="auto:off"))
        kb.add(InlineKeyboardButton("🔙 رجوع", callback_data="menu:main"))
        bot.edit_message_text(
            f"⚙️ التحليل التلقائي\nالحالة: {'🟢 يعمل' if state['auto_enabled'] else '🔴 متوقف'}",
            c.message.chat.id, c.message.message_id, reply_markup=kb
        )

    elif data == "auto:on":
        state["auto_enabled"] = True
        save_state(state)
        bot.answer_callback_query(c.id, "✅ تم التفعيل")

    elif data == "auto:off":
        state["auto_enabled"] = False
        save_state(state)
        bot.answer_callback_query(c.id, "⛔ تم الإيقاف")

    elif data == "menu:contact":
        kb = InlineKeyboardMarkup()
        kb.add(InlineKeyboardButton("💬 واتساب", url=WHATSAPP_URL))
        kb.add(InlineKeyboardButton("📞 اتصال مباشر", url=f"tel:{PHONE}"))
        kb.add(InlineKeyboardButton("📡 البوت الرسمي", url=BOT_URL))
        kb.add(InlineKeyboardButton("👥 مجموعة تلغرام", url=GROUP_URL))
        kb.add(InlineKeyboardButton("🔙 رجوع", callback_data="menu:main"))
        bot.edit_message_text(
            f"📱 تواصل معنا\n━━━━━━━━━━━━━━\n💬 واتساب: {PHONE}\n📞 هاتف: {PHONE}\n"
            f"📡 البوت: {BOT_USERNAME}\n👥 مجموعة: {GROUP_URL}\n🕐 {algeria_time()}",
            c.message.chat.id, c.message.message_id, reply_markup=kb
        )

    elif data == "menu:info":
        kb = InlineKeyboardMarkup().add(InlineKeyboardButton("🔙 رجوع", callback_data="menu:main"))
        bot.edit_message_text(
            f"ℹ️ BIBA TRADE AI\n━━━━━━━━━━━━━━\n"
            f"📊 تحليل يدوي وتلقائي\n📈 TradingView\n📊 طلبات الأسعار MT5\n"
            f"🧮 حاسبة اللوت (+/-)\n📡 إشارات للقناة\n⚠️ تعليمي وليس نصيحة\n🕐 {algeria_time()}",
            c.message.chat.id, c.message.message_id, reply_markup=kb
        )

    elif data == "menu:main":
        bot.edit_message_text(welcome_text(uid, state), c.message.chat.id, c.message.message_id, reply_markup=main_menu(uid, state))

    bot.answer_callback_query(c.id)

@bot.message_handler(content_types=["text"])
def text_handler(msg):
    txt = msg.text.strip()
    if txt.startswith("/"): return
    if txt == VISITOR_PASSWORD:
        state = load_state()
        user = get_user(state, msg.from_user.id)
        user["password_entered"] = True
        save_state(state)
        bot.send_message(msg.chat.id, f"✅ تم التحقق!\n🔓 لديك {PREVIEW_LIMIT} معاينات.\n/start للقائمة")
    else:
        bot.send_message(msg.chat.id, "أرسل /start للقائمة الرئيسية")

WATCHLIST = ["XAUUSD", "BTCUSD", "ETHUSD", "EURUSD", "GBPUSD"]

def auto_loop():
    last_sent = {}
    while True:
        try:
            state = load_state()
            if state.get("auto_enabled"):
                for asset in WATCHLIST:
                    try:
                        key = f"{asset}_1h"
                        if key in last_sent and time.time() - last_sent[key] < 3600:
                            continue
                        df = fetch_data(asset, "1h")
                        sig = analyze(df)
                        if sig["direction"] != "WAIT" and sig["confidence"] >= 3:
                            txt, tv_url = format_analysis(asset, "1h", sig)
                            txt = f"🤖 تحليل تلقائي\n{txt}"
                            kb = InlineKeyboardMarkup().add(InlineKeyboardButton("📈 TradingView", url=tv_url))
                            bot.send_message(CHANNEL_ID, txt, reply_markup=kb, disable_web_page_preview=True)
                            last_sent[key] = time.time()
                    except Exception as e:
                        print(f"Auto {asset}: {e}")
            time.sleep(300)
        except Exception as e:
            print(f"Auto loop: {e}")
            time.sleep(60)

if __name__ == "__main__":
    print("🚀 BIBA TRADE AI Bot starting...")
    threading.Thread(target=auto_loop, daemon=True).start()
    try:
        bot.send_message(CHANNEL_ID, f"🚀 بوت BIBA TRADE AI بدأ العمل\n🕐 {algeria_time()}\n📡 {BOT_USERNAME}")
    except Exception as e:
        print(f"Startup msg error: {e}")
    bot.infinity_polling(timeout=60, long_polling_timeout=30)
