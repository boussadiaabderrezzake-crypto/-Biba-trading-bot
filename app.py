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
BOT_USERNAME = "@BibaGoldSignal_bot"
BOT_URL = "https://t.me/BibaGoldSignal_bot"
WHATSAPP_URL = "https://wa.me/213796734299"
PHONE = "+213796734299"
GROUP_URL = "https://t.me/+2UHG-R5unVgyNDU8"
DEFAULT_CHANNEL_ID = "-1005959092193"

# Password settings (NO hardcoded BOT_TOKEN for public repo security)
VISITOR_PASSWORD = "BIBA2027"
PREVIEW_LIMIT = 2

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
    "BTCUSD": {"cat": "crypto", "name": "بيتكوين", "ccxt": "BTC/USDT:USDT", "tv": "BINANCE:BTCUSDT"},
    "ETHUSD": {"cat": "crypto", "name": "إيثيريوم", "ccxt": "ETH/USDT:USDT", "tv": "BINANCE:ETHUSDT"},
    "BNBUSD": {"cat": "crypto", "name": "BNB", "ccxt": "BNB/USDT:USDT", "tv": "BINANCE:BNBUSDT"},
    "SOLUSD": {"cat": "crypto", "name": "سولانا", "ccxt": "SOL/USDT:USDT", "tv": "BINANCE:SOLUSDT"},
    "XRPUSD": {"cat": "crypto", "name": "ريبل", "ccxt": "XRP/USDT:USDT", "tv": "BINANCE:XRPUSDT"},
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


def get_bot_token():
    # Priority: Streamlit Secrets -> Environment Variable -> Session Input
    try:
        if "BOT_TOKEN" in st.secrets and st.secrets["BOT_TOKEN"]:
            return str(st.secrets["BOT_TOKEN"]).strip()
    except Exception:
        pass
    env_tok = os.getenv("BOT_TOKEN", "").strip()
    if env_tok:
        return env_tok
    return st.session_state.get("tg_token", "").strip()


def send_telegram_message(token, channel_id, text):
    if not token:
        return False, "أدخل BOT_TOKEN في تبويب (القناة) أو في Streamlit Secrets أولاً."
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


@st.cache_data(ttl=60)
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

    direction = "WAIT"
    if ls >= 3 and ls > ss:
        direction = "LONG"
    elif ss >= 3 and ss > ls:
        direction = "SHORT"

    price = float(last["close"])
    atr = float(last["atr"]) if not pd.isna(last["atr"]) else price * 0.01
    if direction == "LONG":
        sl, tp = round(price - atr * 1.5, 4), round(price + atr * 3.0, 4)
    elif direction == "SHORT":
        sl, tp = round(price + atr * 1.5, 4), round(price - atr * 3.0, 4)
    else:
        sl = tp = 0.0

    return {
        "direction": direction,
        "confidence": max(ls, ss),
        "entry": round(price, 4),
        "sl": sl,
        "tp": tp,
        "reasons": reasons,
        "rsi": float(last["rsi"]) if not pd.isna(last["rsi"]) else 0.0,
    }


def format_signal_message(asset_key, tf_key, sig):
    a, t = ASSETS[asset_key], TFS[tf_key]
    tv_url = f"https://www.tradingview.com/chart/?symbol={a['tv']}&interval={t['tv']}"
    emoji = "🟢" if sig["direction"] == "LONG" else ("🔴" if sig["direction"] == "SHORT" else "⏸️")
    txt = (
        f"📊 صفقة / تحليل {a['name']} ({asset_key}) — {t['label']}\n"
        f"🕐 توقيت الجزائر: {algeria_time()}\n"
        f"━━━━━━━━━━━━━━\n"
        f"💰 السعر الحالي: {sig['entry']}\n"
        f"📈 الإشارة: {emoji} {sig['direction']} (ثقة {sig['confidence']})\n"
        f"📐 RSI: {sig['rsi']:.1f}\n"
    )
    if sig["direction"] != "WAIT":
        txt += f"🎯 الدخول: {sig['entry']}\n🛑 وقف الخسارة: {sig['sl']}\n🏆 الهدف: {sig['tp']}\n"
    txt += (
        f"📝 الأسباب: {', '.join(sig['reasons'])}\n"
        f"━━━━━━━━━━━━━━\n"
        f"📈 الشارت: {tv_url}\n"
        f"📡 {BOT_USERNAME}\n"
        f"⚠️ تحليل تعليمي — ليس نصيحة استثمارية"
    )
    return txt


def fetch_one_ticker(asset_key):
    a = ASSETS[asset_key]
    try:
        if a["cat"] == "crypto" and "ccxt" in a:
            t = get_exchange().fetch_ticker(a["ccxt"])
            price = t.get("last") or t.get("close") or 0.0
            pct = t.get("percentage") or 0.0
            return asset_key, float(price), float(pct)
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{a['yahoo']}?interval=5m&range=1d"
        r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
        m = r.json()["chart"]["result"][0]["meta"]
        price = m.get("regularMarketPrice") or 0.0
        prev = m.get("chartPreviousClose") or m.get("previousClose") or price
        pct = ((price - prev) / prev * 100) if prev else 0.0
        return asset_key, float(price), float(pct)
    except Exception:
        return asset_key, 0.0, 0.0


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
    st.markdown(
        """
        <div class="biba-block">
            <h3>🔒 انتهت المعاينات المجانية (2/2)</h3>
            <p>تم حظر التحليل المجاني لهذا الزائر. لمتابعة التحليلات والصفقات غير المحدودة، يرجى تفعيل الاشتراك عبر واتساب.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    cols = st.columns(2)
    for idx, (_, p) in enumerate(PLANS.items()):
        with cols[idx % 2]:
            st.markdown(
                f"""
                <div class="plan-box">
                    <div class="p-title">{p['label']}</div>
                    <div class="p-price">${p['price']}</div>
                </div>
                """,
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
        line-height: 1.65;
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
if "password_entered" not in st.session_state:
    st.session_state.password_entered = False
if "previews_used" not in st.session_state:
    st.session_state.previews_used = 0
if "last_signal" not in st.session_state:
    st.session_state.last_signal = None
if "tg_channel" not in st.session_state:
    st.session_state.tg_channel = DEFAULT_CHANNEL_ID
if "tg_token" not in st.session_state:
    st.session_state.tg_token = ""

# Hero Header
st.markdown(
    f"""
    <div class="biba-hero">
        <h1>BIBA TRADE AI</h1>
        <p>توقيت الجزائر: {algeria_time()} &nbsp;|&nbsp; تحليل تعليمي فقط</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Password Gate using st.form (fixes mobile double-click bug!)
if not st.session_state.password_entered:
    with st.form("login_form"):
        st.markdown("#### 🔑 أدخل كلمة سر الزائر للمعاينة المجانية (مرتان فقط)")
        pw = st.text_input("كلمة السر", type="password", placeholder="أدخل كلمة السر...", label_visibility="collapsed")
        submitted = st.form_submit_button("تفعيل المعاينة", type="primary")
        if submitted:
            if pw.strip().upper() == VISITOR_PASSWORD.upper():
                st.session_state.password_entered = True
                st.rerun()
            else:
                st.error("كلمة السر غير صحيحة")
    st.link_button("💬 تواصل عبر واتساب للاشتراك", WHATSAPP_URL)
else:
    rem = max(0, PREVIEW_LIMIT - st.session_state.previews_used)
    if rem > 0:
        st.success(f"🔓 المعاينة مفعّلة — المتبقي: {rem}/{PREVIEW_LIMIT}")
    else:
        st.error("🔒 انتهت المعاينات المجانية — تم إيقاف التحليل حتى الاشتراك.")

# Main Tabs
tab_manual, tab_watch, tab_calc, tab_tg, tab_plans = st.tabs(
    ["🔍 تحليل", "📊 الأسعار", "🧮 الحاسبة", "📡 القناة", "💎 اشتراك"]
)

# Tab 1: Analysis + Embedded TradingView Chart (EMA, MACD, RSI)
with tab_manual:
    cat_key = st.selectbox("الفئة", list(CATS.keys()), format_func=lambda k: CATS[k])
    filtered_assets = [k for k, v in ASSETS.items() if v["cat"] == cat_key]
    asset_key = st.selectbox("الأصل", filtered_assets, format_func=lambda k: f"{ASSETS[k]['name']} ({k})")
    tf_key = st.selectbox("الفريم", list(TFS.keys()), index=5, format_func=lambda k: TFS[k]["label"])

    is_blocked = st.session_state.password_entered and st.session_state.previews_used >= PREVIEW_LIMIT

    if is_blocked:
        show_subscription_block()
    else:
        if st.button("🔎 تشغيل التحليل + الشارت", type="primary"):
            if not st.session_state.password_entered:
                st.warning("أدخل كلمة السر فوق أولاً.")
            else:
                with st.spinner("جاري جلب البيانات والتحليل..."):
                    try:
                        df = fetch_data(asset_key, tf_key)
                        sig = analyze(df)
                        st.session_state.previews_used += 1
                        st.session_state.last_signal = {
                            "asset": asset_key,
                            "tf": tf_key,
                            "sig": sig,
                        }
                        st.rerun()
                    except Exception as e:
                        st.error(f"حدث خطأ أثناء جلب البيانات: {e}")

        # Show last analysis if available
        if st.session_state.last_signal:
            ls_data = st.session_state.last_signal
            la, ltf, sig = ls_data["asset"], ls_data["tf"], ls_data["sig"]
            tv_url = f"https://www.tradingview.com/chart/?symbol={ASSETS[la]['tv']}&interval={TFS[ltf]['tv']}"
            badge_cls = (
                "biba-badge-long"
                if sig["direction"] == "LONG"
                else ("biba-badge-short" if sig["direction"] == "SHORT" else "biba-badge-wait")
            )
            st.markdown(
                f"""
                <div class="biba-card">
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                        <strong>{ASSETS[la]['name']} ({la}) — {TFS[ltf]['label']}</strong>
                        <span class="{badge_cls}">{sig['direction']}</span>
                    </div>
                    <div>💰 السعر الحالي: <strong>{sig['entry']}</strong></div>
                    <div>🎯 الثقة: <strong>{sig['confidence']}</strong> &nbsp;|&nbsp; 📐 RSI: <strong>{sig['rsi']:.1f}</strong></div>
                    {"<div>🛑 وقف الخسارة: <strong>" + str(sig['sl']) + "</strong> &nbsp;|&nbsp; 🏆 الهدف: <strong>" + str(sig['tp']) + "</strong></div>" if sig["direction"] != "WAIT" else ""}
                    <div style="margin-top:6px; color:#d1d5db;">📝 الأسباب: {" ، ".join(sig["reasons"])}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            c_send, c_tv = st.columns(2)
            with c_send:
                if st.button("📡 إرسال هذه الصفقة للقناة"):
                    tok = get_bot_token()
                    msg_txt = format_signal_message(la, ltf, sig)
                    ok, info = send_telegram_message(tok, st.session_state.tg_channel, msg_txt)
                    if ok:
                        st.success(info)
                    else:
                        st.error(info)
            with c_tv:
                st.link_button("📈 فتح الشارت كاملاً", tv_url)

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

# Tab 4: Telegram Channel Test & Send Signals
with tab_tg:
    st.markdown("#### 📡 اختبار قناة تلغرام وإرسال الصفقات")
    st.caption("لحماية البوت على المستودع العام، أضف BOT_TOKEN في Streamlit Secrets أو أدخله هنا مؤقتاً للتجربة.")

    st.session_state.tg_channel = st.text_input("معرف القناة (CHANNEL_ID)", value=st.session_state.tg_channel)
    active_tok = get_bot_token()
    if not active_tok:
        st.session_state.tg_token = st.text_input(
            "BOT_TOKEN (مؤقت للجلسة الحالية)", type="password", value=st.session_state.tg_token
        )
    else:
        st.success("✅ BOT_TOKEN متصل وجاهز للإرسال.")

    t1, t2 = st.columns(2)
    with t1:
        if st.button("🧪 اختبار الاتصال بالقناة", type="primary"):
            msg = f"📡 اختبار قناة تلغرام\n🚀 موقع BIBA TRADE AI متصل ويعمل\n🕐 {algeria_time()}\n📡 {BOT_USERNAME}"
            ok, info = send_telegram_message(get_bot_token(), st.session_state.tg_channel, msg)
            if ok:
                st.success(info)
            else:
                st.error(info)
    with t2:
        if st.button("📤 إرسال صفقة تجريبية"):
            demo_msg = (
                f"🧪 صفقة تجريبية (اختبار)\n"
                f"📊 الأصل: الذهب (XAUUSD) — H1\n"
                f"📈 الإشارة: 🟢 LONG\n"
                f"🎯 الدخول: 2650.00\n"
                f"🛑 وقف الخسارة: 2640.00\n"
                f"🏆 الهدف: 2670.00\n"
                f"🕐 {algeria_time()}\n"
                f"📡 {BOT_USERNAME}"
            )
            ok, info = send_telegram_message(get_bot_token(), st.session_state.tg_channel, demo_msg)
            if ok:
                st.success(info)
            else:
                st.error(info)

    st.divider()
    st.markdown("#### ✍️ إرسال صفقة مخصصة إلى القناة")
    with st.form("custom_signal_form"):
        cs_asset = st.selectbox("الأصل", list(ASSETS.keys()), key="cs_asset")
        cs_dir = st.selectbox("الاتجاه", ["🟢 LONG (شراء)", "🔴 SHORT (بيع)"])
        cs_c1, cs_c2, cs_c3 = st.columns(3)
        with cs_c1:
            cs_entry = st.text_input("الدخول", value="0.00")
        with cs_c2:
            cs_sl = st.text_input("SL", value="0.00")
        with cs_c3:
            cs_tp = st.text_input("TP", value="0.00")
        cs_note = st.text_input("ملاحظة", value="إدارة رأس المال إلزامية")
        send_custom = st.form_submit_button("🚀 إرسال الصفقة إلى القناة", type="primary")
        if send_custom:
            custom_txt = (
                f"📢 صفقة جديدة — {ASSETS[cs_asset]['name']} ({cs_asset})\n"
                f"📈 الاتجاه: {cs_dir}\n"
                f"🎯 الدخول: {cs_entry}\n"
                f"🛑 وقف الخسارة: {cs_sl}\n"
                f"🏆 الهدف: {cs_tp}\n"
                f"📝 ملاحظة: {cs_note}\n"
                f"🕐 {algeria_time()}\n"
                f"📡 {BOT_USERNAME}\n"
                f"⚠️ تحليل تعليمي — ليس نصيحة استثمارية"
            )
            ok, info = send_telegram_message(get_bot_token(), st.session_state.tg_channel, custom_txt)
            if ok:
                st.success(info)
            else:
                st.error(info)

# Tab 5: Plans & WhatsApp Contact
with tab_plans:
    cols = st.columns(2)
    for idx, (_, p) in enumerate(PLANS.items()):
        with cols[idx % 2]:
            st.markdown(
                f"""
                <div class="plan-box">
                    <div class="p-title">{p['label']}</div>
                    <div class="p-price">${p['price']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.link_button("💬 التواصل والاشتراك عبر واتساب", WHATSAPP_URL, type="primary")
    st.link_button("📡 بوت تلغرام الرسمي", BOT_URL)
    st.link_button("👥 مجموعة تلغرام", GROUP_URL)
    st.markdown(
        f'<div class="biba-card" style="text-align:center;">📞 الهاتف: <strong>{PHONE}</strong> &nbsp;|&nbsp; {BOT_USERNAME}</div>',
        unsafe_allow_html=True,
    )
