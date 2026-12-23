from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta

import ccxt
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
    return (datetime.utcnow() + timedelta(hours=1)).strftime("%Y-%m-%d %H:%M")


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


# =========================
# Page Config & Clean Mobile CSS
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
    /* Keep Streamlit layout intact — NO global direction: rtl */
    .block-container {
        padding-top: 1.2rem;
        padding-bottom: 2.5rem;
        max-width: 720px;
    }
    .biba-hero {
        background: linear-gradient(135deg, #111827 0%, #1f2937 100%);
        border: 1px solid #f0b90b44;
        border-radius: 14px;
        padding: 16px 18px;
        text-align: center;
        margin-bottom: 14px;
        direction: rtl;
    }
    .biba-hero h1 {
        color: #f0b90b;
        font-size: 1.45rem;
        margin: 0 0 6px 0;
        font-weight: 800;
    }
    .biba-hero p {
        color: #d1d5db;
        font-size: 0.85rem;
        margin: 0;
    }
    .biba-card {
        background: #161b22;
        border: 1px solid #30363d;
        border-radius: 12px;
        padding: 12px 14px;
        margin: 8px 0;
        direction: rtl;
        text-align: right;
        color: #f3f4f6;
        font-size: 0.92rem;
        line-height: 1.6;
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
        padding: 12px;
        text-align: center;
        margin-bottom: 10px;
        direction: rtl;
    }
    .plan-box .p-title { color: #d1d5db; font-size: 0.9rem; }
    .plan-box .p-price { color: #f0b90b; font-size: 1.35rem; font-weight: 800; margin-top: 2px; }
    .stButton > button, .stLinkButton > a {
        width: 100%;
        border-radius: 10px;
        font-weight: 600;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if "password_entered" not in st.session_state:
    st.session_state.password_entered = False
if "previews_used" not in st.session_state:
    st.session_state.previews_used = 0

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

# Compact Mobile-Friendly Access Gate (no broken sidebar!)
if st.session_state.password_entered:
    rem = max(0, PREVIEW_LIMIT - st.session_state.previews_used)
    st.success(f"🔓 المعاينة مفعّلة — المتبقي: {rem}/{PREVIEW_LIMIT}")
else:
    with st.expander("🔑 اضغط هنا لإدخال كلمة سر المعاينة المجانية", expanded=True):
        pw = st.text_input("كلمة السر", type="password", placeholder="أدخل كلمة السر...", label_visibility="collapsed")
        if st.button("تفعيل المعاينة", type="primary"):
            if pw.strip() == VISITOR_PASSWORD:
                st.session_state.password_entered = True
                st.rerun()
            else:
                st.error("كلمة السر غير صحيحة")

# Tabs (short Arabic labels that fit cleanly on mobile)
tab_manual, tab_watch, tab_calc, tab_plans = st.tabs(
    ["🔍 تحليل", "📊 الأسعار", "🧮 الحاسبة", "💎 اشتراك"]
)

# Tab 1: Manual Analysis
with tab_manual:
    cat_key = st.selectbox("الفئة", list(CATS.keys()), format_func=lambda k: CATS[k])
    filtered_assets = [k for k, v in ASSETS.items() if v["cat"] == cat_key]
    asset_key = st.selectbox(
        "الأصل", filtered_assets, format_func=lambda k: f"{ASSETS[k]['name']} ({k})"
    )
    tf_key = st.selectbox("الفريم", list(TFS.keys()), index=5, format_func=lambda k: TFS[k]["label"])

    if st.button("🔎 تشغيل التحليل الآن", type="primary"):
        if not st.session_state.password_entered:
            st.warning("أدخل كلمة سر المعاينة فوق أولاً.")
        elif st.session_state.previews_used >= PREVIEW_LIMIT:
            st.error("انتهت المعاينات المجانية. تواصل معنا عبر واتساب للاشتراك.")
        else:
            with st.spinner("جاري جلب البيانات والتحليل..."):
                try:
                    df = fetch_data(asset_key, tf_key)
                    sig = analyze(df)
                    st.session_state.previews_used += 1

                    tv_url = f"https://www.tradingview.com/chart/?symbol={ASSETS[asset_key]['tv']}&interval={TFS[tf_key]['tv']}"
                    badge_cls = (
                        "biba-badge-long"
                        if sig["direction"] == "LONG"
                        else ("biba-badge-short" if sig["direction"] == "SHORT" else "biba-badge-wait")
                    )

                    st.markdown(
                        f"""
                        <div class="biba-card">
                            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                                <strong>{ASSETS[asset_key]['name']} ({asset_key})</strong>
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
                    st.line_chart(df.set_index("ts")["close"].tail(120))
                    st.link_button("📈 فتح الشارت على TradingView", tv_url)
                except Exception as e:
                    st.error(f"حدث خطأ أثناء جلب البيانات: {e}")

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

# Tab 4: Plans & Contact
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

    st.link_button("💬 اشتراك عبر واتساب", WHATSAPP_URL, type="primary")
    st.link_button("📡 بوت تلغرام الرسمي", BOT_URL)
    st.link_button("👥 مجموعة تلغرام", GROUP_URL)
    st.markdown(
        f'<div class="biba-card" style="text-align:center;">📞 الهاتف: <strong>{PHONE}</strong> &nbsp;|&nbsp; {BOT_USERNAME}</div>',
        unsafe_allow_html=True,
    )
