import json
import os
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta

import ccxt
import pandas as pd
import requests
import streamlit as st
import streamlit.components.v1 as components
import ta

# =========================
# Settings & Constants
# =========================
BOT_TOKEN = "9014094193:AAG5Bz3qCet-rc4CHX6n4unriSEDM_lxR70"
DEFAULT_CHANNEL_ID = "-1005959092193"
BOT_USERNAME = "@BibaGoldSignal_bot"
BOT_URL = "https://t.me/BibaGoldSignal_bot"
WHATSAPP_URL = "https://wa.me/213796734299"
PHONE = "+213796734299"
GROUP_URL = "https://t.me/+2UHG-R5unVgyNDU8"

OWNER_PASSWORD = "BIBA2027"
PREVIEW_LIMIT = 2
TRADES_FILE = "active_trades.json"

PLANS = {
    "1m": {"label": "شهر واحد", "price": 30},
    "3m": {"label": "3 أشهر", "price": 90},
    "6m": {"label": "6 أشهر", "price": 120},
    "9m": {"label": "9 أشهر", "price": 180},
    "1y": {"label": "سنة كاملة", "price": 200},
}

ASSETS = {
    "XAUUSD": {"cat": "commodity", "name": "الذهب", "yahoo": "GC=F", "tv": "OANDA:XAUUSD"},
    "XAGUSD": {"cat": "commodity", "name": "الفضة", "yahoo": "SI=F", "tv": "OANDA:XAGUSD"},
    "WTI": {"cat": "commodity", "name": "النفط", "yahoo": "CL=F", "tv": "NYMEX:CL1!"},
    "EURUSD": {"cat": "fx", "name": "يورو/دولار", "yahoo": "EURUSD=X", "tv": "OANDA:EURUSD"},
    "GBPUSD": {"cat": "fx", "name": "باوند/دولار", "yahoo": "GBPUSD=X", "tv": "OANDA:GBPUSD"},
    "USDJPY": {"cat": "fx", "name": "دولار/ين", "yahoo": "USDJPY=X", "tv": "OANDA:USDJPY"},
    "USDCHF": {"cat": "fx", "name": "دولار/فرنك", "yahoo": "USDCHF=X", "tv": "OANDA:USDCHF"},
    "AUDUSD": {"cat": "fx", "name": "أسترالي/دولار", "yahoo": "AUDUSD=X", "tv": "OANDA:AUDUSD"},
    "NZDUSD": {"cat": "fx", "name": "نيوزلندي/دولار", "yahoo": "NZDUSD=X", "tv": "OANDA:NZDUSD"},
    "USDCAD": {"cat": "fx", "name": "دولار/كندي", "yahoo": "USDCAD=X", "tv": "OANDA:USDCAD"},
    "BTCUSD": {"cat": "crypto", "name": "بيتكوين", "ccxt": "BTC/USDT:USDT", "yahoo": "BTC-USD", "tv": "BINANCE:BTCUSDT"},
    "ETHUSD": {"cat": "crypto", "name": "إيثيريوم", "ccxt": "ETH/USDT:USDT", "yahoo": "ETH-USD", "tv": "BINANCE:ETHUSDT"},
    "BNBUSD": {"cat": "crypto", "name": "BNB", "ccxt": "BNB/USDT:USDT", "yahoo": "BNB-USD", "tv": "BINANCE:BNBUSDT"},
    "SOLUSD": {"cat": "crypto", "name": "سولانا", "ccxt": "SOL/USDT:USDT", "yahoo": "SOL-USD", "tv": "BINANCE:SOLUSDT"},
    "XRPUSD": {"cat": "crypto", "name": "ريبل", "ccxt": "XRP/USDT:USDT", "yahoo": "XRP-USD", "tv": "BINANCE:XRPUSDT"},
    "AAPL": {"cat": "stock", "name": "أبل", "yahoo": "AAPL", "tv": "NASDAQ:AAPL"},
    "MSFT": {"cat": "stock", "name": "مايكروسوفت", "yahoo": "MSFT", "tv": "NASDAQ:MSFT"},
    "GOOGL": {"cat": "stock", "name": "جوجل", "yahoo": "GOOGL", "tv": "NASDAQ:GOOGL"},
    "AMZN": {"cat": "stock", "name": "أمازون", "yahoo": "AMZN", "tv": "NASDAQ:AMZN"},
    "META": {"cat": "stock", "name": "ميتا", "yahoo": "META", "tv": "NASDAQ:META"},
    "TSLA": {"cat": "stock", "name": "تسلا", "yahoo": "TSLA", "tv": "NASDAQ:TSLA"},
    "NVDA": {"cat": "stock", "name": "إنفيديا", "yahoo": "NVDA", "tv": "NASDAQ:NVDA"},
    "EURJPY.m": {"cat": "fx", "name": "يورو/ين", "yahoo": "EURJPY=X", "tv": "OANDA:EURJPY"},
    "EURNZD.m": {"cat": "fx", "name": "يورو/نيوزلندي", "yahoo": "EURNZD=X", "tv": "OANDA:EURNZD"},
    "BTCGBP.m": {"cat": "crypto", "name": "بيتكوين/باوند", "yahoo": "BTC-GBP", "tv": "FX_IDC:BTCGBP"},
    "GBPCAD.m": {"cat": "fx", "name": "باوند/كندي", "yahoo": "GBPCAD=X", "tv": "OANDA:GBPCAD"},
    "GBPCHF.m": {"cat": "fx", "name": "باوند/فرنك", "yahoo": "GBPCHF=X", "tv": "OANDA:GBPCHF"},
    "GBPJPY.m": {"cat": "fx", "name": "باوند/ين", "yahoo": "GBPJPY=X", "tv": "OANDA:GBPJPY"},
    "GBPNZD.m": {"cat": "fx", "name": "باوند/نيوزلندي", "yahoo": "GBPNZD=X", "tv": "OANDA:GBPNZD"},
    "GBPUSD.m": {"cat": "fx", "name": "باوند/دولار", "yahoo": "GBPUSD=X", "tv": "OANDA:GBPUSD"},
    "BTCEUR.m": {"cat": "crypto", "name": "بيتكوين/يورو", "yahoo": "BTC-EUR", "tv": "FX_IDC:BTCEUR"},
    "EURGBP.m": {"cat": "fx", "name": "يورو/باوند", "yahoo": "EURGBP=X", "tv": "OANDA:EURGBP"},
    "AUDCAD.m": {"cat": "fx", "name": "أسترالي/كندي", "yahoo": "AUDCAD=X", "tv": "OANDA:AUDCAD"},
    "BTCXAU.m": {"cat": "crypto", "name": "بيتكوين/ذهب", "yahoo": "BTC-XAU", "tv": "FX_IDC:BTCXAU"},
    "XAUAUD.m": {"cat": "commodity", "name": "ذهب/أسترالي", "yahoo": "XAUAUD=X", "tv": "OANDA:XAUAUD"},
    "XAUEUR.m": {"cat": "commodity", "name": "ذهب/يورو", "yahoo": "XAUEUR=X", "tv": "OANDA:XAUEUR"},
    "XAUGBP.m": {"cat": "commodity", "name": "ذهب/باوند", "yahoo": "XAUGBP=X", "tv": "OANDA:XAUGBP"},
    "XAUJPY.m": {"cat": "commodity", "name": "ذهب/ين", "yahoo": "XAUJPY=X", "tv": "OANDA:XAUJPY"},
    "XAUUSD.m": {"cat": "commodity", "name": "ذهب/دولار", "yahoo": "GC=F", "tv": "OANDA:XAUUSD"},
    "XAGEUR.m": {"cat": "commodity", "name": "فضة/يورو", "yahoo": "XAGEUR=X", "tv": "OANDA:XAGEUR"},
    "XAGUSD.m": {"cat": "commodity", "name": "فضة/دولار", "yahoo": "SI=F", "tv": "OANDA:XAGUSD"},
}

TFS = {
    "1m": {"ccxt": "1m", "yh": "1m", "yhr": "1d", "tv": "1", "label": "M1 (1 دقيقة)", "rule": None},
    "3m": {"ccxt": "3m", "yh": "5m", "yhr": "5d", "tv": "3", "label": "M3 (3 دقائق)", "rule": "3min"},
    "5m": {"ccxt": "5m", "yh": "5m", "yhr": "5d", "tv": "5", "label": "M5 (5 دقائق)", "rule": None},
    "15m": {"ccxt": "15m", "yh": "15m", "yhr": "5d", "tv": "15", "label": "M15 (15 دقيقة)", "rule": None},
    "30m": {"ccxt": "30m", "yh": "30m", "yhr": "1mo", "tv": "30", "label": "M30 (30 دقيقة)", "rule": None},
    "1h": {"ccxt": "1h", "yh": "60m", "yhr": "1mo", "tv": "60", "label": "H1 (ساعة)", "rule": None},
    "2h": {"ccxt": "2h", "yh": "60m", "yhr": "3mo", "tv": "120", "label": "H2 (ساعتين)", "rule": "2h"},
    "4h": {"ccxt": "4h", "yh": "60m", "yhr": "3mo", "tv": "240", "label": "H4 (4 ساعات)", "rule": "4h"},
    "6h": {"ccxt": "6h", "yh": "60m", "yhr": "6mo", "tv": "360", "label": "H6 (6 ساعات)", "rule": "6h"},
    "8h": {"ccxt": "8h", "yh": "60m", "yhr": "6mo", "tv": "480", "label": "H8 (8 ساعات)", "rule": "8h"},
    "12h": {"ccxt": "12h", "yh": "60m", "yhr": "1y", "tv": "720", "label": "H12 (12 ساعة)", "rule": "12h"},
    "1d": {"ccxt": "1d", "yh": "1d", "yhr": "1y", "tv": "D", "label": "D1 (يومي)", "rule": None},
    "1w": {"ccxt": "1w", "yh": "1wk", "yhr": "5y", "tv": "W", "label": "W1 (أسبوعي)", "rule": None},
    "1M": {"ccxt": "1M", "yh": "1mo", "yhr": "10y", "tv": "M", "label": "MN (شهري)", "rule": None},
    "1y": {"ccxt": "1d", "yh": "1d", "yhr": "10y", "tv": "12M", "label": "Y1 (سنة)", "rule": "365D"},
}

CATS = {
    "commodity": "🛢️ السلع",
    "fx": "💱 الفوركس",
    "crypto": "🪙 العملات الرقمية",
    "stock": "📈 الأسهم",
}


def algeria_time():
    return (datetime.utcnow() + timedelta(hours=1)).strftime("%Y-%m-%d %H:%M:%S")


def load_trades():
    if os.path.exists(TRADES_FILE):
        try:
            with open(TRADES_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return []


def save_trades(trades):
    try:
        with open(TRADES_FILE, "w", encoding="utf-8") as f:
            json.dump(trades, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def quality_stars(confidence):
    n = max(1, min(5, int(confidence)))
    return "⭐" * n, n


def get_bot_token():
    try:
        if "BOT_TOKEN" in st.secrets and st.secrets["BOT_TOKEN"]:
            return str(st.secrets["BOT_TOKEN"]).strip()
    except Exception:
        pass
    env_tok = os.getenv("BOT_TOKEN", "").strip()
    if env_tok:
        return env_tok
    if st.session_state.get("tg_token", "").strip():
        return st.session_state.get("tg_token", "").strip()
    return BOT_TOKEN


def send_telegram_message(token, channel_id, text):
    if not token:
        return False, "BOT_TOKEN غير موجود."
    if not channel_id:
        return False, "أدخل معرف القناة (CHANNEL_ID)."
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    try:
        r = requests.post(
            url,
            json={"chat_id": str(channel_id).strip(), "text": text, "disable_web_page_preview": True},
            timeout=15,
        )
        data = r.json()
        if data.get("ok"):
            return True, "تم الإرسال إلى قناة تلغرام بنجاح!"
        return False, f"رفض تلغرام الإرسال: {data.get('description', 'خطأ غير معروف')}"
    except Exception as e:
        return False, f"تعذر الاتصال بتلغرام: {e}"


def render_tradingview_chart(tv_symbol, tv_interval, height=460):
    html = f"""
    <div class="tradingview-widget-container" style="height:{height}px;width:100%;">
      <div id="tv_chart_container" style="height:100%;width:100%;"></div>
      <script type="text/javascript" src="https://s3.tradingview.com/tv.js"></script>
      <script type="text/javascript">
        new TradingView.widget({{
          "autosize": true,
          "symbol": "{tv_symbol}",
          "interval": "{tv_interval}",
          "timezone": "Africa/Algiers",
          "theme": "dark",
          "style": "1",
          "locale": "ar_AE",
          "toolbar_bg": "#111827",
          "enable_publishing": false,
          "allow_symbol_change": true,
          "hide_side_toolbar": true,
          "studies": [
            "MAExp@tv-basicstudies",
            "MACD@tv-basicstudies",
            "RSI@tv-basicstudies"
          ],
          "container_id": "tv_chart_container"
        }});
      </script>
    </div>
    """
    components.html(html, height=height + 10)


@st.cache_resource
def get_exchange():
    return ccxt.bybit({"enableRateLimit": True, "options": {"defaultType": "linear"}})


def resample_df(df, rule):
    if not rule or df.empty:
        return df
    d = df.set_index("ts").sort_index()
    return (
        d.resample(rule)
        .agg({"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"})
        .dropna()
        .reset_index()
    )


def fetch_live_spot_price(asset_key):
    """Fetch real-time Spot Gold/Silver price (matches TradingView OANDA:XAUUSD/XAGUSD)."""
    spot_map = {
        "XAUUSD": "XAU",
        "XAUUSD.m": "XAU",
        "XAGUSD": "XAG",
        "XAGUSD.m": "XAG",
    }
    sym = spot_map.get(asset_key)
    if not sym:
        return None
    try:
        r = requests.get(f"https://api.gold-api.com/price/{sym}", timeout=8)
        price = r.json().get("price")
        if price and float(price) > 0:
            return float(price)
    except Exception:
        pass
    if sym == "XAU":
        try:
            t = get_exchange().fetch_ticker("PAXG/USDT:USDT")
            p = t.get("last") or t.get("close")
            if p and float(p) > 0:
                return float(p)
        except Exception:
            pass
    return None


@st.cache_data(ttl=20)
def fetch_data(asset_key, tf_key):
    a = ASSETS[asset_key]
    tf = TFS[tf_key]
    if a["cat"] == "crypto" and "ccxt" in a:
        try:
            raw = get_exchange().fetch_ohlcv(a["ccxt"], timeframe=tf["ccxt"], limit=250)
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
    df = pd.DataFrame(
        {
            "ts": pd.to_datetime(ts, unit="s"),
            "open": q["open"],
            "high": q["high"],
            "low": q["low"],
            "close": q["close"],
            "volume": q.get("volume") or [0] * len(ts),
        }
    )
    df = df.dropna().reset_index(drop=True)
    if tf["rule"]:
        df = resample_df(df, tf["rule"])
    spot = fetch_live_spot_price(asset_key)
    if spot is not None and not df.empty:
        offset = spot - float(df["close"].iloc[-1])
        for col in ("open", "high", "low", "close"):
            df[col] = df[col] + offset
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

    if last["ema20"] > last["ema50"]:
        ls += 1
        reasons.append("EMA صاعد")
    else:
        ss += 1
        reasons.append("EMA هابط")

    if last["rsi"] < 30:
        ls += 1
        reasons.append(f"RSI تشبع بيع ({last['rsi']:.1f})")
    elif last["rsi"] > 70:
        ss += 1
        reasons.append(f"RSI تشبع شراء ({last['rsi']:.1f})")

    if last["macd"] > last["macd_s"]:
        ls += 1
        reasons.append("MACD صاعد")
    else:
        ss += 1
        reasons.append("MACD هابط")

    fvg_b = fvg_s = False
    for i in range(max(2, len(df) - 15), len(df)):
        if df["low"].iloc[i] > df["high"].iloc[i - 2]:
            fvg_b = True
        if df["high"].iloc[i] < df["low"].iloc[i - 2]:
            fvg_s = True
    if fvg_b:
        ls += 1
        reasons.append("FVG صاعد")
    if fvg_s:
        ss += 1
        reasons.append("FVG هابط")

    for i in range(max(0, len(df) - 10), len(df) - 1):
        body = abs(df["close"].iloc[i] - df["open"].iloc[i])
        nb = abs(df["close"].iloc[i + 1] - df["open"].iloc[i + 1])
        if nb > body * 1.5:
            if df["close"].iloc[i + 1] > df["open"].iloc[i + 1] and df["close"].iloc[i] < df["open"].iloc[i]:
                ls += 1
                reasons.append("OB صاعد")
            if df["close"].iloc[i + 1] < df["open"].iloc[i + 1] and df["close"].iloc[i] > df["open"].iloc[i]:
                ss += 1
                reasons.append("OB هابط")

    h, l = df["high"].tail(50).max(), df["low"].tail(50).min()
    rng = h - l
    if rng > 0:
        for lvl in [0.618, 0.705]:
            p_lvl = h - rng * lvl
            if abs(last["close"] - p_lvl) / last["close"] < 0.004:
                if last["close"] > df["close"].iloc[-10:].mean():
                    ls += 1
                    reasons.append(f"ارتداد فيبو {lvl}")
                else:
                    ss += 1
                    reasons.append(f"رفض فيبو {lvl}")

    if ls > ss:
        direction = "BUY"
    elif ss > ls:
        direction = "SELL"
    else:
        # Tie-breaker (e.g. 3 vs 3): use EMA trend + RSI bias so a full setup is always generated
        rsi_val = float(last["rsi"]) if not pd.isna(last["rsi"]) else 50.0
        if last["ema20"] >= last["ema50"] and rsi_val >= 50:
            direction = "BUY"
            reasons.append("ترجيح التعادل: زخم شرائي (EMA + RSI)")
        elif last["ema20"] < last["ema50"] and rsi_val < 50:
            direction = "SELL"
            reasons.append("ترجيح التعادل: زخم بيعي (EMA + RSI)")
        else:
            direction = "BUY" if last["ema20"] >= last["ema50"] else "SELL"
            reasons.append("ترجيح التعادل: اتجاه EMA")

    price = float(last["close"])
    atr = float(last["atr"]) if not pd.isna(last["atr"]) else price * 0.01

    if direction == "BUY":
        sl = round(price - atr * 1.5, 4)
        tp1 = round(price + atr * 1.0, 4)
        tp2 = round(price + atr * 2.0, 4)
        tp3 = round(price + atr * 3.0, 4)
        tp4 = round(price + atr * 4.5, 4)
    elif direction == "SELL":
        sl = round(price + atr * 1.5, 4)
        tp1 = round(price - atr * 1.0, 4)
        tp2 = round(price - atr * 2.0, 4)
        tp3 = round(price - atr * 3.0, 4)
        tp4 = round(price - atr * 4.5, 4)
    else:
        sl = tp1 = tp2 = tp3 = tp4 = 0.0

    conf = max(ls, ss)
    stars, stars_num = quality_stars(conf)

    return {
        "direction": direction,
        "confidence": conf,
        "stars": stars,
        "stars_num": stars_num,
        "entry": round(price, 4),
        "sl": sl,
        "tp1": tp1,
        "tp2": tp2,
        "tp3": tp3,
        "tp4": tp4,
        "reasons": reasons,
        "rsi": float(last["rsi"]) if not pd.isna(last["rsi"]) else 0.0,
    }


def format_signal_message(asset_key, tf_key, sig, is_auto=False):
    a, t = ASSETS[asset_key], TFS[tf_key]
    tv_url = f"https://www.tradingview.com/chart/?symbol={a['tv']}&interval={t['tv']}"
    emoji = "🟢" if sig["direction"] == "BUY" else ("🔴" if sig["direction"] == "SELL" else "⏸️")
    header = "🤖 صفقة تلقائية جديدة — BIBA TRADE AI" if is_auto else "📊 صفقة / تحليل جديد — BIBA TRADE AI"
    txt = (
        f"{header}\n"
        f"📌 {a['name']} ({asset_key}) — {t['label']}\n"
        f"🕐 توقيت الجزائر: {algeria_time()}\n"
        f"━━━━━━━━━━━━━━\n"
        f"📈 الإشارة: {emoji} {sig['direction']}\n"
        f"🏅 جودة الصفقة: {sig['stars']} ({sig['stars_num']}/5)\n"
        f"💰 السعر الحالي: {sig['entry']}\n"
        f"📐 RSI: {sig['rsi']:.1f}\n"
    )
    if sig["direction"] != "WAIT":
        txt += (
            f"━━━━━━━━━━━━━━\n"
            f"🎯 Entry (الدخول): {sig['entry']}\n"
            f"🛑 SL (وقف الخسارة): {sig['sl']}\n"
            f"✅ TP1: {sig['tp1']}\n"
            f"✅ TP2: {sig['tp2']}\n"
            f"✅ TP3: {sig['tp3']}\n"
            f"🏆 TP4: {sig['tp4']}\n"
        )
    txt += (
        f"━━━━━━━━━━━━━━\n"
        f"📝 الأسباب: {', '.join(sig['reasons'])}\n"
        f"📈 الشارت: {tv_url}\n"
        f"📡 {BOT_USERNAME}\n"
        f"⚠️ تحليل تعليمي — ليس نصيحة استثمارية"
    )
    return txt


def format_tp_alert(asset_key, direction, level_key, price, entry, hit_price):
    name = ASSETS.get(asset_key, {}).get("name", asset_key)
    if level_key == "TP1":
        title = "✅ تم تحقيق الهدف الأول (TP1)!"
        sub = "تأمين الصفقة ونقل SL لنقطة الدخول يُنصح به."
    elif level_key == "TP2":
        title = "✅✅ تم تحقيق الهدف الثاني (TP2)!"
        sub = "أداء ممتاز — استمرار الزخم!"
    elif level_key == "TP3":
        title = "✅✅✅ تم تحقيق الهدف الثالث (TP3)!"
        sub = "اقتربنا من الهدف النهائي!"
    elif level_key == "TP4":
        title = "💥💥 BOOM! تم تحقيق جميع الأهداف (TP1 + TP2 + TP3 + TP4) بنجاح! 💥💥"
        sub = "صفقة مثالية كاملة الأهداف 🎯"
    else:
        title = "🛑 تم ضرب وقف الخسارة (SL)"
        sub = "التزام تام بإدارة رأس المال — نعوّضها في الصفقة القادمة."

    return (
        f"{title}\n"
        f"━━━━━━━━━━━━━━\n"
        f"📊 الأصل: {name} ({asset_key}) | {direction}\n"
        f"🎯 الدخول: {entry}\n"
        f"📍 السعر عند الإشعار: {hit_price} (المستوى: {price})\n"
        f"📝 {sub}\n"
        f"🕐 توقيت الجزائر: {algeria_time()}\n"
        f"📡 {BOT_USERNAME}"
    )


def fetch_one_ticker(asset_key):
    a = ASSETS[asset_key]
    try:
        spot = fetch_live_spot_price(asset_key)
        if spot is not None:
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{a['yahoo']}?interval=5m&range=1d"
            r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
            m = r.json()["chart"]["result"][0]["meta"]
            prev = m.get("chartPreviousClose") or m.get("previousClose") or spot
            fut_price = m.get("regularMarketPrice") or prev
            pct = ((fut_price - prev) / prev * 100) if prev else 0.0
            return asset_key, float(spot), float(pct)
        if a["cat"] == "crypto" and "ccxt" in a:
            try:
                t = get_exchange().fetch_ticker(a["ccxt"])
                price = t.get("last") or t.get("close") or 0.0
                pct = t.get("percentage") or 0.0
                if float(price) > 0:
                    return asset_key, float(price), float(pct)
            except Exception:
                pass
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{a['yahoo']}?interval=5m&range=1d"
        r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
        m = r.json()["chart"]["result"][0]["meta"]
        price = m.get("regularMarketPrice") or 0.0
        prev = m.get("chartPreviousClose") or m.get("previousClose") or price
        pct = ((price - prev) / prev * 100) if prev else 0.0
        return asset_key, float(price), float(pct)
    except Exception:
        return asset_key, 0.0, 0.0


def add_tracked_trade(asset_key, tf_key, sig):
    if sig["direction"] == "WAIT":
        return None
    trade = {
        "id": f"{asset_key}_{int(datetime.utcnow().timestamp())}",
        "asset": asset_key,
        "tf": tf_key,
        "direction": sig["direction"],
        "stars": sig["stars"],
        "entry": sig["entry"],
        "sl": sig["sl"],
        "tp1": sig["tp1"],
        "tp2": sig["tp2"],
        "tp3": sig["tp3"],
        "tp4": sig["tp4"],
        "hits": [],
        "closed": False,
        "created_at": algeria_time(),
    }
    st.session_state.active_trades.insert(0, trade)
    save_trades(st.session_state.active_trades)
    return trade


def check_trades_and_notify(token, channel_id):
    alerts = []
    changed = False
    for tr in st.session_state.active_trades:
        if tr.get("closed"):
            continue
        _, live_price, _ = fetch_one_ticker(tr["asset"])
        if live_price <= 0:
            continue
        d = tr["direction"]
        hits = tr.setdefault("hits", [])

        # Check TP1 -> TP4
        for idx, lk in enumerate(["TP1", "TP2", "TP3", "TP4"], start=1):
            target = float(tr[lk.lower()])
            reached = (live_price >= target) if d == "BUY" else (live_price <= target)
            if reached and lk not in hits:
                hits.append(lk)
                changed = True
                msg = format_tp_alert(tr["asset"], d, lk, target, tr["entry"], round(live_price, 4))
                ok, info = send_telegram_message(token, channel_id, msg)
                alerts.append((ok, f"{tr['asset']} — {lk}: {info}"))
                if lk == "TP4":
                    tr["closed"] = True

        # Check SL only if trade still open
        if not tr["closed"]:
            sl_val = float(tr["sl"])
            sl_hit = (live_price <= sl_val) if d == "BUY" else (live_price >= sl_val)
            if sl_hit and "SL" not in hits:
                hits.append("SL")
                tr["closed"] = True
                changed = True
                msg = format_tp_alert(tr["asset"], d, "SL", sl_val, tr["entry"], round(live_price, 4))
                ok, info = send_telegram_message(token, channel_id, msg)
                alerts.append((ok, f"{tr['asset']} — SL: {info}"))

    if changed:
        save_trades(st.session_state.active_trades)
    return alerts


@st.cache_data(ttl=60)
def get_market_watch(cat):
    keys = [k for k, v in ASSETS.items() if v["cat"] == cat]
    rows = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        for ak, price, pct in ex.map(fetch_one_ticker, keys):
            rows.append(
                {
                    "الرمز": ak,
                    "الاسم": ASSETS[ak]["name"],
                    "السعر": round(price, 4),
                    "التغير %": round(pct, 2),
                }
            )
    return pd.DataFrame(rows)


def show_subscription_block():
    block_html = (
        '<div class="biba-block">'
        '<h3>🔒 انتهت المعاينات المجانية (2/2)</h3>'
        '<p>تم حظر التحليل المجاني لهذا الزائر. لمتابعة التحليلات والصفقات غير المحدودة، يرجى تفعيل الاشتراك عبر واتساب.</p>'
        '</div>'
    )
    st.markdown(block_html, unsafe_allow_html=True)
    cols = st.columns(2)
    for idx, (_, p) in enumerate(PLANS.items()):
        with cols[idx % 2]:
            st.markdown(
                f'<div class="plan-box"><div class="p-title">{p["label"]}</div><div class="p-price">${p["price"]}</div></div>',
                unsafe_allow_html=True,
            )
    st.link_button("💬 الدفع والاشتراك عبر واتساب الآن", WHATSAPP_URL, type="primary")
    st.link_button("📡 بوت تلغرام الرسمي", BOT_URL)


# =========================
# Page Config & Mobile CSS
# =========================
st.set_page_config(
    page_title="BIBA TRADE AI",
    page_icon="📊",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    .block-container {
        padding-top: 1.0rem;
        padding-bottom: 2.5rem;
        max-width: 760px;
    }
    .biba-hero {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
        border: 1px solid #f0b90b55;
        border-radius: 14px;
        padding: 15px 18px;
        text-align: center;
        margin-bottom: 12px;
        direction: rtl;
    }
    .biba-hero h1 {
        color: #f0b90b;
        font-size: 1.45rem;
        margin: 0 0 4px 0;
        font-weight: 800;
    }
    .biba-hero p {
        color: #cbd5e1;
        font-size: 0.85rem;
        margin: 0;
    }
    .biba-card {
        background: #161b22;
        border: 1px solid #30363d;
        border-radius: 12px;
        padding: 13px 15px;
        margin: 8px 0;
        direction: rtl;
        text-align: right;
        color: #f3f4f6;
        font-size: 0.92rem;
        line-height: 1.7;
    }
    .biba-boom {
        background: linear-gradient(135deg, #065f46 0%, #047857 100%);
        border: 1px solid #34d399;
        border-radius: 12px;
        padding: 12px;
        text-align: center;
        color: #ecfdf5;
        font-weight: 800;
        margin: 8px 0;
        direction: rtl;
    }
    .biba-block {
        background: #2d1215;
        border: 1px solid #ef4444;
        border-radius: 12px;
        padding: 16px;
        margin: 10px 0 14px 0;
        direction: rtl;
        text-align: center;
        color: #fee2e2;
    }
    .biba-block h3 {
        color: #fca5a5;
        margin: 0 0 8px 0;
        font-size: 1.15rem;
    }
    .biba-badge-long {
        display: inline-block;
        background: #065f46;
        color: #a7f3d0;
        padding: 4px 12px;
        border-radius: 999px;
        font-weight: 700;
    }
    .biba-badge-short {
        display: inline-block;
        background: #7f1d1d;
        color: #fecaca;
        padding: 4px 12px;
        border-radius: 999px;
        font-weight: 700;
    }
    .biba-badge-wait {
        display: inline-block;
        background: #374151;
        color: #f9fafb;
        padding: 4px 12px;
        border-radius: 999px;
        font-weight: 700;
    }
    .plan-box {
        background: #161b22;
        border: 1px solid #f0b90b55;
        border-radius: 12px;
        padding: 11px;
        text-align: center;
        margin-bottom: 10px;
        direction: rtl;
    }
    .plan-box .p-title { color: #d1d5db; font-size: 0.9rem; }
    .plan-box .p-price { color: #f0b90b; font-size: 1.3rem; font-weight: 800; }
    .stButton > button, .stLinkButton > a {
        width: 100%;
        border-radius: 10px;
        font-weight: 600;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Session state
if "is_owner" not in st.session_state:
    st.session_state.is_owner = False
if "previews_used" not in st.session_state:
    st.session_state.previews_used = 0
if "last_signal" not in st.session_state:
    st.session_state.last_signal = None
if "last_send_status" not in st.session_state:
    st.session_state.last_send_status = None
if "tg_channel" not in st.session_state:
    st.session_state.tg_channel = DEFAULT_CHANNEL_ID
if "tg_token" not in st.session_state:
    st.session_state.tg_token = BOT_TOKEN
if "active_trades" not in st.session_state:
    st.session_state.active_trades = load_trades()

# Hero Header
st.markdown(
    f'<div class="biba-hero"><h1>BIBA TRADE AI</h1><p>توقيت الجزائر: {algeria_time()} &nbsp;|&nbsp; تحليل تعليمي فقط</p></div>',
    unsafe_allow_html=True,
)

# Visitor gets 2 FREE previews without password; Password is ONLY for Owner
if st.session_state.is_owner:
    st.success("👑 وضع المالك مفعّل — صلاحيات كاملة وتحليل غير محدود")
else:
    rem = max(0, PREVIEW_LIMIT - st.session_state.previews_used)
    if rem > 0:
        st.info(f"🎁 معاينة مجانية للزوار بدون كلمة سر — المتبقي: {rem}/{PREVIEW_LIMIT}")
    else:
        st.error("🔒 انتهت المعاينات المجانية (2/2) — اشترك للمتابعة.")

    with st.expander("👑 دخول المالك (بكلمة السر فقط)", expanded=False):
        with st.form("owner_login_form"):
            pw = st.text_input("كلمة سر المالك", type="password", placeholder="أدخل كلمة سر المالك...", label_visibility="collapsed")
            submitted = st.form_submit_button("دخول المالك", type="primary")
            if submitted:
                if pw.strip().upper() == OWNER_PASSWORD.upper():
                    st.session_state.is_owner = True
                    st.rerun()
                else:
                    st.error("كلمة السر غير صحيحة")

# Main Tabs
tab_manual, tab_watch, tab_calc, tab_tg, tab_plans = st.tabs(
    ["🔍 تحليل", "📊 الأسعار", "🧮 الحاسبة", "📡 القناة", "💎 اشتراك"]
)

# Tab 1: Analysis + Auto 4-TP Trade + Embedded TradingView Chart
with tab_manual:
    cat_key = st.selectbox("الفئة", list(CATS.keys()), format_func=lambda k: CATS[k])
    filtered_assets = [k for k, v in ASSETS.items() if v["cat"] == cat_key]
    asset_key = st.selectbox("الأصل", filtered_assets, format_func=lambda k: f"{ASSETS[k]['name']} ({k})")
    tf_key = st.selectbox("الفريم", list(TFS.keys()), index=5, format_func=lambda k: TFS[k]["label"])

    is_blocked = (not st.session_state.is_owner) and (st.session_state.previews_used >= PREVIEW_LIMIT)

    if is_blocked:
        show_subscription_block()
    else:
        if st.button("🔎 تحليل السوق + إرسال الصفقة للقناة تلقائياً", type="primary"):
            with st.spinner("جاري تحليل السوق وإنشاء الصفقة وإرسالها لقناة تلغرام..."):
                try:
                    df = fetch_data(asset_key, tf_key)
                    sig = analyze(df)
                    if not st.session_state.is_owner:
                        st.session_state.previews_used += 1
                    st.session_state.last_signal = {
                        "asset": asset_key,
                        "tf": tf_key,
                        "sig": sig,
                    }
                    add_tracked_trade(asset_key, tf_key, sig)
                    msg_txt = format_signal_message(asset_key, tf_key, sig, is_auto=True)
                    ok, info = send_telegram_message(get_bot_token(), st.session_state.tg_channel, msg_txt)
                    st.session_state.last_send_status = (ok, info)
                    st.rerun()
                except Exception as e:
                    st.error(f"حدث خطأ أثناء جلب البيانات: {e}")

        if st.session_state.last_signal:
            ls_data = st.session_state.last_signal
            la, ltf, sig = ls_data["asset"], ls_data["tf"], ls_data["sig"]
            tv_url = f"https://www.tradingview.com/chart/?symbol={ASSETS[la]['tv']}&interval={TFS[ltf]['tv']}"
            badge_cls = (
                "biba-badge-long"
                if sig["direction"] == "BUY"
                else ("biba-badge-short" if sig["direction"] == "SELL" else "biba-badge-wait")
            )
            tp_html = (
                f'<div>🎯 الدخول (Entry): <strong>{sig["entry"]}</strong></div>'
                f'<div>🛑 وقف الخسارة (SL): <strong>{sig["sl"]}</strong></div>'
                f'<div>✅ TP1: <strong>{sig["tp1"]}</strong></div>'
                f'<div>✅ TP2: <strong>{sig["tp2"]}</strong></div>'
                f'<div>✅ TP3: <strong>{sig["tp3"]}</strong></div>'
                f'<div>🏆 TP4: <strong>{sig["tp4"]}</strong></div>'
                if sig["direction"] != "WAIT"
                else ""
            )
            reasons_txt = " ، ".join(sig["reasons"])
            card_html = (
                f'<div class="biba-card">'
                f'<div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">'
                f'<strong>{ASSETS[la]["name"]} ({la}) — {TFS[ltf]["label"]}</strong>'
                f'<span class="{badge_cls}">{sig["direction"]}</span>'
                f'</div>'
                f'<div>🏅 جودة الصفقة: <strong>{sig["stars"]} ({sig["stars_num"]}/5)</strong></div>'
                f'<div>💰 السعر الحالي: <strong>{sig["entry"]}</strong> &nbsp;|&nbsp; 📐 RSI: <strong>{sig["rsi"]:.1f}</strong></div>'
                f'{tp_html}'
                f'<div style="margin-top:6px; color:#d1d5db;">📝 الأسباب: {reasons_txt}</div>'
                f'</div>'
            )
            st.markdown(card_html, unsafe_allow_html=True)
            if st.session_state.last_send_status:
                s_ok, s_info = st.session_state.last_send_status
                if s_ok:
                    st.success(f"📡 {s_info}")
                else:
                    st.error(f"📡 {s_info}")

            c_send, c_track, c_tv = st.columns(3)
            with c_send:
                if st.button("📡 إرسال للقناة"):
                    tok = get_bot_token()
                    msg_txt = format_signal_message(la, ltf, sig, is_auto=True)
                    ok, info = send_telegram_message(tok, st.session_state.tg_channel, msg_txt)
                    if ok:
                        st.success(info)
                    else:
                        st.error(info)
            with c_track:
                if st.button("📌 متابعة الأهداف"):
                    if sig["direction"] == "WAIT":
                        st.warning("الإشارة WAIT — لا توجد صفقة للمتابعة.")
                    else:
                        add_tracked_trade(la, ltf, sig)
                        tok = get_bot_token()
                        msg_txt = format_signal_message(la, ltf, sig, is_auto=True)
                        ok, info = send_telegram_message(tok, st.session_state.tg_channel, msg_txt)
                        st.success("تمت إضافة الصفقة للمتابعة! " + (info if ok else f"({info})"))
            with c_tv:
                st.link_button("📈 الشارت كاملاً", tv_url)

        st.markdown("#### 📈 منصة TradingView (مؤشرات: EMA + MACD + RSI)")
        render_tradingview_chart(ASSETS[asset_key]["tv"], TFS[tf_key]["tv"], height=460)

# Tab 2: Market Watch
with tab_watch:
    w_cat = st.selectbox("فئة الأسعار", list(CATS.keys()), format_func=lambda k: CATS[k], key="w_cat")
    c1, c2 = st.columns(2)
    with c1:
        sort_by = st.selectbox("الترتيب حسب", ["السعر", "التغير %", "الاسم"])
    with c2:
        order = st.selectbox("الاتجاه", ["تصاعدي ⬆️", "تنازلي ⬇️"])
    asc = order == "تصاعدي ⬆️"

    if st.button("🔄 تحديث الأسعار"):
        get_market_watch.clear()

    with st.spinner("جاري تحميل الأسعار..."):
        df_w = get_market_watch(w_cat)
        if not df_w.empty:
            df_w = df_w.sort_values(by=sort_by, ascending=asc).reset_index(drop=True)
            st.dataframe(df_w, use_container_width=True, hide_index=True)
        else:
            st.warning("تعذر جلب الأسعار حالياً.")

# Tab 3: Calculator
with tab_calc:
    c1, c2 = st.columns(2)
    with c1:
        balance = st.number_input("الرصيد ($)", min_value=10.0, value=1000.0, step=100.0)
        risk_pct = st.number_input("المخاطرة (%)", min_value=0.1, value=1.0, step=0.5)
        lot = st.number_input("اللوت الحالي", min_value=0.01, value=0.01, step=0.01)
    with c2:
        sl_pips = st.number_input("وقف الخسارة (نقطة)", min_value=1.0, value=20.0, step=5.0)
        tp_pips = st.number_input("الهدف (نقطة)", min_value=1.0, value=40.0, step=5.0)
        st.selectbox("الأصل", list(ASSETS.keys()), key="calc_asset")

    risk_usd = balance * (risk_pct / 100.0)
    pip_value = lot * 10.0
    est_loss = sl_pips * pip_value
    est_profit = tp_pips * pip_value
    suggested_lot = max(0.01, round(risk_usd / (sl_pips * 10.0), 2))
    rr = tp_pips / sl_pips if sl_pips else 0.0

    r1, r2 = st.columns(2)
    with r1:
        st.metric("💡 اللوت المقترح", f"{suggested_lot:.2f}")
        st.metric("📉 خسارة متوقعة", f"${est_loss:.2f}")
    with r2:
        st.metric("📊 نسبة R:R", f"1:{rr:.1f}")
        st.metric("📈 ربح متوقع", f"${est_profit:.2f}")

# Tab 4: Telegram Channel Test, Auto-Scan & TP1-TP4 / BOOM Notifications
with tab_tg:
    st.markdown("#### 📡 اختبار قناة تلغرام وإدارة الصفقات (4 أهداف + BOOM)")
    st.session_state.tg_channel = st.text_input("معرف القناة (CHANNEL_ID)", value=st.session_state.tg_channel)
    st.session_state.tg_token = st.text_input("BOT_TOKEN", type="password", value=st.session_state.tg_token)
    if get_bot_token():
        st.success("✅ BOT_TOKEN و CHANNEL_ID متصلان وجاهزان للإرسال.")

    t1, t2 = st.columns(2)
    with t1:
        if st.button("🧪 اختبار الاتصال بالقناة", type="primary"):
            msg = f"📡 اختبار قناة تلغرام\n🚀 موقع BIBA TRADE AI متصل ويعمل\n🕐 {algeria_time()}\n📡 {BOT_USERNAME}"
            ok, info = send_telegram_message(get_bot_token(), st.session_state.tg_channel, msg)
            st.success(info) if ok else st.error(info)
    with t2:
        if st.button("📤 إرسال صفقة تجريبية (4 أهداف)"):
            demo_msg = (
                f"🤖 صفقة تجريبية تلقائية — BIBA TRADE AI\n"
                f"📊 الأصل: الذهب (XAUUSD) — H1\n"
                f"📈 الإشارة: 🟢 BUY\n"
                f"🏅 جودة الصفقة: ⭐⭐⭐⭐ (4/5)\n"
                f"🎯 Entry: 2650.00\n"
                f"🛑 SL: 2638.00\n"
                f"✅ TP1: 2658.00\n"
                f"✅ TP2: 2666.00\n"
                f"✅ TP3: 2674.00\n"
                f"🏆 TP4: 2686.00\n"
                f"🕐 {algeria_time()}\n"
                f"📡 {BOT_USERNAME}"
            )
            ok, info = send_telegram_message(get_bot_token(), st.session_state.tg_channel, demo_msg)
            st.success(info) if ok else st.error(info)

    # Auto Scanner for Best Opportunity -> Publish to Channel
    st.divider()
    st.markdown("#### 🤖 فحص السوق التلقائي وإنشاء صفقة + إرسالها")
    scan_tf = st.selectbox("فريم الفحص التلقائي", ["15m", "30m", "1h", "4h"], index=2, key="scan_tf")
    if st.button("⚡ فحص الذهب والبيتكوين واليورو وإنشاء صفقة تلقائياً"):
        scan_list = ["XAUUSD", "BTCUSD", "ETHUSD", "EURUSD", "GBPUSD"]
        found = 0
        tok = get_bot_token()
        with st.spinner("جاري فحص السوق..."):
            for ak in scan_list:
                try:
                    df = fetch_data(ak, scan_tf)
                    sig = analyze(df)
                    if sig["direction"] != "WAIT" and sig["confidence"] >= 3:
                        add_tracked_trade(ak, scan_tf, sig)
                        ok, info = send_telegram_message(
                            tok, st.session_state.tg_channel, format_signal_message(ak, scan_tf, sig, is_auto=True)
                        )
                        if ok:
                            found += 1
                            st.success(f"✅ {ak}: {sig['direction']} {sig['stars']} — تم النشر بالقناة!")
                        else:
                            st.warning(f"{ak}: {sig['direction']} — {info}")
                except Exception as e:
                    st.warning(f"{ak}: {e}")
        if found == 0:
            st.info("تم الفحص — لا توجد حالياً صفقة عالية الثقة (أقل من 3 تأكيدات) أو تعذر الإرسال.")

    # Tracked Active Trades + Live TP1..TP4 / BOOM Checker
    st.divider()
    st.markdown("#### 🎯 الصفقات النشطة وإشعارات الأهداف (TP1 - TP4 / BOOM)")
    if st.button("🔄 فحص أسعار الصفقات الآن وإرسال إشعارات الأهداف تلقائياً"):
        alerts = check_trades_and_notify(get_bot_token(), st.session_state.tg_channel)
        if alerts:
            for ok, text in alerts:
                st.success(text) if ok else st.error(text)
        else:
            st.info("لا توجد أهداف جديدة محققة في هذه اللحظة.")

    if not st.session_state.active_trades:
        st.caption("لا توجد صفقات متابعة حالياً. اضغط (متابعة الأهداف) بعد التحليل أو استخدم الفحص التلقائي.")
    else:
        for i, tr in enumerate(st.session_state.active_trades[:10]):
            hits_txt = " ، ".join(tr.get("hits", [])) if tr.get("hits") else "قيد الانتظار..."
            status_txt = "مغلقة" if tr.get("closed") else "نشطة"
            st.markdown(
                f'<div class="biba-card">'
                f'<strong>{ASSETS.get(tr["asset"], {}).get("name", tr["asset"])} ({tr["asset"]}) — {tr["direction"]} | {tr.get("stars", "⭐⭐⭐")}</strong><br>'
                f'🎯 Entry: <strong>{tr["entry"]}</strong><br>'
                f'🛑 SL: <strong>{tr["sl"]}</strong><br>'
                f'✅ TP1: <strong>{tr["tp1"]}</strong><br>'
                f'✅ TP2: <strong>{tr["tp2"]}</strong><br>'
                f'✅ TP3: <strong>{tr["tp3"]}</strong><br>'
                f'🏆 TP4: <strong>{tr["tp4"]}</strong><br>'
                f'📌 الحالة: <strong>{status_txt}</strong> | الأهداف المحققة: <strong>{hits_txt}</strong>'
                f'</div>',
                unsafe_allow_html=True,
            )
            if "TP4" in tr.get("hits", []):
                st.markdown('<div class="biba-boom">💥 BOOM! تم تحقيق جميع الأهداف بنجاح! 💥</div>', unsafe_allow_html=True)

            b1, b2, b3, b4, b5 = st.columns(5)
            for col, lk in zip([b1, b2, b3, b4, b5], ["TP1", "TP2", "TP3", "TP4", "SL"]):
                with col:
                    if st.button(lk, key=f"hit_{tr['id']}_{lk}_{i}"):
                        if lk not in tr["hits"]:
                            tr["hits"].append(lk)
                        if lk in ("TP4", "SL"):
                            tr["closed"] = True
                        save_trades(st.session_state.active_trades)
                        lvl_price = tr[lk.lower()]
                        msg = format_tp_alert(tr["asset"], tr["direction"], lk, lvl_price, tr["entry"], lvl_price)
                        ok, info = send_telegram_message(get_bot_token(), st.session_state.tg_channel, msg)
                        st.success(info) if ok else st.error(info)
                        st.rerun()

    # Custom Signal Form (4 TPs + Stars)
    st.divider()
    st.markdown("#### ✍️ إرسال صفقة مخصصة (4 أهداف + جودة النجوم)")
    with st.form("custom_signal_form"):
        cs_asset = st.selectbox("الأصل", list(ASSETS.keys()), key="cs_asset")
        cs_dir = st.selectbox("الاتجاه", ["🟢 BUY (شراء)", "🔴 SELL (بيع)"])
        cs_stars = st.select_slider("جودة الصفقة (النجوم)", options=[1, 2, 3, 4, 5], value=4)
        c1, c2 = st.columns(2)
        with c1:
            cs_entry = st.text_input("الدخول (Entry)", value="0.00")
        with c2:
            cs_sl = st.text_input("وقف الخسارة (SL)", value="0.00")
        p1, p2 = st.columns(2)
        with p1:
            cs_tp1 = st.text_input("TP1", value="0.00")
            cs_tp3 = st.text_input("TP3", value="0.00")
        with p2:
            cs_tp2 = st.text_input("TP2", value="0.00")
            cs_tp4 = st.text_input("TP4", value="0.00")
        cs_note = st.text_input("ملاحظة", value="إدارة رأس المال إلزامية")
        send_custom = st.form_submit_button("🚀 إرسال الصفقة إلى القناة", type="primary")
        if send_custom:
            stars_txt = "⭐" * cs_stars
            custom_txt = (
                f"📢 صفقة جديدة — {ASSETS[cs_asset]['name']} ({cs_asset})\n"
                f"📈 الاتجاه: {cs_dir}\n"
                f"🏅 جودة الصفقة: {stars_txt} ({cs_stars}/5)\n"
                f"━━━━━━━━━━━━━━\n"
                f"🎯 Entry: {cs_entry}\n"
                f"🛑 SL: {cs_sl}\n"
                f"✅ TP1: {cs_tp1}\n"
                f"✅ TP2: {cs_tp2}\n"
                f"✅ TP3: {cs_tp3}\n"
                f"🏆 TP4: {cs_tp4}\n"
                f"━━━━━━━━━━━━━━\n"
                f"📝 ملاحظة: {cs_note}\n"
                f"🕐 {algeria_time()}\n"
                f"📡 {BOT_USERNAME}\n"
                f"⚠️ تحليل تعليمي — ليس نصيحة استثمارية"
            )
            ok, info = send_telegram_message(get_bot_token(), st.session_state.tg_channel, custom_txt)
            st.success(info) if ok else st.error(info)

# Tab 5: Plans & WhatsApp Contact
with tab_plans:
    cols = st.columns(2)
    for idx, (_, p) in enumerate(PLANS.items()):
        with cols[idx % 2]:
            st.markdown(
                f'<div class="plan-box"><div class="p-title">{p["label"]}</div><div class="p-price">${p["price"]}</div></div>',
                unsafe_allow_html=True,
            )

    st.link_button("💬 التواصل والاشتراك عبر واتساب", WHATSAPP_URL, type="primary")
    st.link_button("📡 بوت تلغرام الرسمي", BOT_URL)
    st.link_button("👥 مجموعة تلغرام", GROUP_URL)
    st.markdown(
        f'<div class="biba-card" style="text-align:center;">📞 الهاتف: <strong>{PHONE}</strong> &nbsp;|&nbsp; {BOT_USERNAME}</div>',
        unsafe_allow_html=True,
    )
