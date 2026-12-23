import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta

import ccxt
import numpy as np
import pandas as pd
import requests
import streamlit as st
import ta

# =========================
# Settings & Constants
# =========================
BOT_USERNAME = "@BibaGoldSignal_bot"
BOT_URL = "https://t.me/BibaGoldSignal_bot"
WHATSAPP_URL = "https://wa.me/213796734299"
PHONE = "+213796734299"
GROUP_URL = "https://t.me/+2UHG-R5unVgyNDU8"

VISITOR_PASSWORD = "BIBA3026"
PREVIEW_LIMIT = 2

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
    "1m": {"ccxt": "1m", "yh": "1m", "yhr": "1d", "tv": "1", "label": "M1 (1 دقيقة)", "rule": None},
    "3m": {"ccxt": "3m", "yh": "5m", "yhr": "5d", "tv": "3", "label": "M3 (3 دقائق)", "rule": "3min"},
    "5m": {"ccxt": "5m", "yh": "5m", "yhr": "5d", "tv": "5", "label": "M5 (5 دقائق)", "rule": None},
    "15m": {"ccxt": "15m", "yh": "15m", "yhr": "5d", "tv": "15", "label": "M15 (15 دقيقة)", "rule": None},
    "30m": {"ccxt": "30m", "yh": "30m", "yhr": "1mo", "tv": "30", "label": "M30 (30 دقيقة)", "rule": None},
    "1h": {"ccxt": "1h", "yh": "60m", "yhr": "1mo", "tv": "60", "label": "H1 (1 ساعة)", "rule": None},
    "2h": {"ccxt": "2h", "yh": "60m", "yhr": "3mo", "tv": "120", "label": "H2 (2 ساعة)", "rule": "2h"},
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
            exchange = get_exchange()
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


def fetch_one_ticker(asset_key):
    a = ASSETS[asset_key]
    try:
        if a["cat"] == "crypto" and "ccxt" in a:
            exchange = get_exchange()
            t = exchange.fetch_ticker(a["ccxt"])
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


# =========================
# Streamlit UI Configuration
# =========================
st.set_page_config(page_title="BIBA TRADE AI", page_icon="🚀", layout="wide")

st.markdown(
    """
    <style>
    html, body, [class*="css"] {
        direction: rtl;
        text-align: right;
    }
    .stButton>button {
        width: 100%;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if "password_entered" not in st.session_state:
    st.session_state.password_entered = False
if "previews_used" not in st.session_state:
    st.session_state.previews_used = 0

# Sidebar: Preview Password Gate
with st.sidebar:
    st.title("🚀 BIBA TRADE AI")
    st.caption(f"🕐 توقيت الجزائر: {algeria_time()}")
    st.markdown(f"📡 البوت: [{BOT_USERNAME}]({BOT_URL})")
    st.divider()

    if st.session_state.password_entered:
        rem = max(0, PREVIEW_LIMIT - st.session_state.previews_used)
        st.success(f"🔓 المعاينة مفعّلة ({rem}/{PREVIEW_LIMIT})")
    else:
        pw = st.text_input("🔑 كلمة سر المعاينة:", type="password", placeholder="أدخل كلمة السر...")
        if st.button("تفعيل المعاينة"):
            if pw.strip() == VISITOR_PASSWORD:
                st.session_state.password_entered = True
                st.rerun()
            else:
                st.error("كلمة السر غير صحيحة")

    st.divider()
    st.link_button("💬 اشتراك عبر واتساب", WHATSAPP_URL)
    st.link_button("👥 مجموعة تلغرام", GROUP_URL)

# Header
st.title("🚀 BIBA TRADE AI — لوحة التحليل والتداول")
st.caption("⚠️ تحليل تعليمي فقط — ليس نصيحة استثمارية")

tab_manual, tab_watch, tab_calc, tab_plans = st.tabs(
    ["🔍 تحليل يدوي", "📊 طلبات الأسعار (MT5)", "🧮 الحاسبة + اللوت", "💎 الاشتراكات والتواصل"]
)

# Tab 1: Manual Analysis
with tab_manual:
    col1, col2, col3 = st.columns(3)
    with col1:
        cat_key = st.selectbox("اختر الفئة", list(CATS.keys()), format_func=lambda k: CATS[k])
    filtered_assets = [k for k, v in ASSETS.items() if v["cat"] == cat_key]
    with col2:
        asset_key = st.selectbox(
            "اختر الأصل", filtered_assets, format_func=lambda k: f"{ASSETS[k]['name']} ({k})"
        )
    with col3:
        tf_key = st.selectbox("اختر الفريم", list(TFS.keys()), index=5, format_func=lambda k: TFS[k]["label"])

    run_btn = st.button("🔎 تشغيل التحليل الآن", type="primary")
    if run_btn:
        if not st.session_state.password_entered:
            st.warning(f"🔒 أرسل/أدخل كلمة سر المعاينة في القائمة الجانبية أولاً.")
        elif st.session_state.previews_used >= PREVIEW_LIMIT:
            st.error("🔒 انتهت المعاينات المجانية. تواصل معنا عبر واتساب للاشتراك.")
        else:
            with st.spinner("⏳ جاري جلب البيانات والتحليل..."):
                try:
                    df = fetch_data(asset_key, tf_key)
                    sig = analyze(df)
                    st.session_state.previews_used += 1

                    tv_url = f"https://www.tradingview.com/chart/?symbol={ASSETS[asset_key]['tv']}&interval={TFS[tf_key]['tv']}"
                    emoji = "🟢" if sig["direction"] == "LONG" else ("🔴" if sig["direction"] == "SHORT" else "⏸️")

                    m1, m2, m3, m4 = st.columns(4)
                    m1.metric("💰 السعر الحالي", f"{sig['entry']}")
                    m2.metric("📈 الإشارة", f"{emoji} {sig['direction']}")
                    m3.metric("🎯 الثقة", f"{sig['confidence']}")
                    m4.metric("📐 RSI", f"{sig['rsi']:.1f}")

                    if sig["direction"] != "WAIT":
                        c1, c2, c3 = st.columns(3)
                        c1.info(f"🎯 الدخول: **{sig['entry']}**")
                        c2.error(f"🛑 وقف الخسارة: **{sig['sl']}**")
                        c3.success(f"🏆 الهدف: **{sig['tp']}**")

                    st.write("**📝 الأسباب:** " + " ، ".join(sig["reasons"]))
                    st.line_chart(df.set_index("ts")["close"].tail(120))
                    st.link_button("📈 فتح الشارت على TradingView", tv_url)
                except Exception as e:
                    st.error(f"⚠️ حدث خطأ أثناء جلب البيانات: {e}")

# Tab 2: Market Watch
with tab_watch:
    wc1, wc2, wc3 = st.columns(3)
    with wc1:
        w_cat = st.selectbox("فئة الأسعار", list(CATS.keys()), format_func=lambda k: CATS[k], key="w_cat")
    with wc2:
        sort_by = st.selectbox("الترتيب حسب", ["السعر", "التغير %", "الاسم"])
    with wc3:
        asc = st.radio("الاتجاه", ["تصاعدي ⬆️", "تنازلي ⬇️"], horizontal=True) == "تصاعدي ⬆️"

    if st.button("🔄 تحديث الأسعار"):
        get_market_watch.clear()

    with st.spinner("⏳ جاري تحميل الأسعار..."):
        df_w = get_market_watch(w_cat)
        if not df_w.empty:
            df_w = df_w.sort_values(by=sort_by, ascending=asc).reset_index(drop=True)
            st.dataframe(df_w, use_container_width=True, hide_index=True)
        else:
            st.warning("تعذر جلب الأسعار حالياً.")

# Tab 3: Calculator + Lot Size
with tab_calc:
    cc1, cc2, cc3 = st.columns(3)
    with cc1:
        balance = st.number_input("💰 الرصيد ($)", min_value=10.0, value=1000.0, step=100.0)
        risk_pct = st.number_input("⚖️ المخاطرة (%)", min_value=0.1, value=1.0, step=0.5)
    with cc2:
        sl_pips = st.number_input("🛑 وقف الخسارة (نقطة)", min_value=1.0, value=20.0, step=5.0)
        tp_pips = st.number_input("🏆 الهدف (نقطة)", min_value=1.0, value=40.0, step=5.0)
    with cc3:
        lot = st.number_input("🎚️ اللوت الحالي", min_value=0.01, value=0.01, step=0.01)
        st.selectbox("📊 الأصل", list(ASSETS.keys()), key="calc_asset")

    risk_usd = balance * (risk_pct / 100.0)
    pip_value = lot * 10.0
    est_loss = sl_pips * pip_value
    est_profit = tp_pips * pip_value
    suggested_lot = max(0.01, round(risk_usd / (sl_pips * 10.0), 2))
    rr = tp_pips / sl_pips if sl_pips else 0.0

    r1, r2, r3, r4 = st.columns(4)
    r1.metric("💡 اللوت المقترح", f"{suggested_lot:.2f}")
    r2.metric("📉 خسارة متوقعة (SL)", f"${est_loss:.2f}")
    r3.metric("📈 ربح متوقع (TP)", f"${est_profit:.2f}")
    r4.metric("📊 نسبة R:R", f"1:{rr:.1f}")

# Tab 4: Plans & Contact
with tab_plans:
    st.subheader("💎 خطط الاشتراك")
    p_cols = st.columns(len(PLANS))
    for idx, (_, p) in enumerate(PLANS.items()):
        with p_cols[idx]:
            st.metric(p["label"], f"${p['price']}")

    st.divider()
    st.subheader("📱 تواصل معنا")
    b1, b2, b3 = st.columns(3)
    with b1:
        st.link_button("💬 واتساب", WHATSAPP_URL)
    with b2:
        st.link_button("📡 بوت تلغرام", BOT_URL)
    with b3:
        st.link_button("👥 مجموعة تلغرام", GROUP_URL)
    st.write(f"📞 الهاتف: **{PHONE}**")
