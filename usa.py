import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st
from pathlib import Path
import warnings

warnings.filterwarnings("ignore", category=FutureWarning)

# ======================================================
#  STATIC MASTER TICKER LIST (S&P 500 + NASDAQ 100 + DOW 30)
# ======================================================
tickers = list(dict.fromkeys("""
A AAPL ABBV ABNB ABT ACGL ACN ADBE ADI ADM ADP ADSK AEE AEP AES AFL AIG AIZ AJG AKAM ALB ALGN ALL ALLE AMAT AMCR AMD AME AMGN AMP AMT AMZN ANET AON AOS APA APD APH APO APP APTV ARE ATO AVB AVGO AVY AWK AXON AXP AZO BA BAC BALL BAX BBY BDX BEN BF.B BG BIIB BK BKNG BKR BLDR BLK BMY BR BRK.B BRO BSX BX BXP C CAG CAH CARR CAT CB CBOE CBRE CCI CCL CDNS CDW CEG CF CFG CHD CHRW CHTR CI CINF CL CLX CMCSA CME CMG CMI CMS CNC CNP COF COIN COO COP COR COST CPAY CPB CPRT CPT CRL CRM CRWD CSCO CSGP CSX CTAS CTRA CTSH CTVA CVS CVX D DAL DASH DAY DD DDOG DE DECK DELL DG DGX DHI DHR DIS DLR DLTR DOC DOV DOW DPZ DRI DTE DUK DVA DVN DXCM EA EBAY ECL ED EFX EG EIX EL ELV EME EMR EOG EPAM EQIX EQR EQT ERIE ES ESS ETN ETR EVRG EW EXC EXE EXPD EXPE EXR F FANG FAST FCX FDS FDX FE FFIV FI FICO FIS FITB FOX FOXA FRT FSLR FTNT FTV GD GDDY GE GEHC GEN GEV GILD GIS GL GLW GM GNRC GOOG GOOGL GPC GPN GRMN GS GWW HAL HAS HBAN HCA HD HIG HII HLT HOLX HON HOOD HPE HPQ HRL HSIC HST HSY HUBB HUM HWM IBKR IBM ICE IDXX IEX IFF INCY INTC INTU INVH IP IPG IQV IR IRM ISRG IT ITW IVZ J JBHT JBL JCI JKHY JNJ JPM K KDP KEY KEYS KHC KIM KKR KLAC KMB KMI KO KR KVUE L LDOS LEN LH LHX LII LIN LKQ LLY LMT LNT LOW LRCX LULU LUV LVS LW LYB LYV MA MAA MAR MAS MCD MCHP MCK MCO MDLZ MDT MET META MGM MHK MKC MLM MMC MMM MNST MO MOH MOS MPC MPWR MRK MRNA MS MSCI MSFT MSI MTB MTCH MTD MU NCLH NDAQ NDSN NEE NEM NFLX NI NKE NOC NOW NRG NSC NTAP NTRS NUE NVDA NVR NWS NWSA NXPI O ODFL OKE OMC ON ORCL ORLY OTIS OXY PANW PAYC PAYX PCAR PCG PEG PEP PFE PFG PG PGR PH PHM PKG PLD PLTR PM PNC PNR PNW PODD POOL PPG PPL PRU PSA PSKY PSX PTC PWR PYPL Q QCOM RCL REG REGN RF RJF RL RMD ROK ROL ROP ROST RSG RTX RVTY SBAC SBUX SCHW SHW SJM SLB SMCI SNA SNPS SO SOLS SOLV SPG SPGI SRE STE STLD STT STX STZ SW SWK SWKS SYF SYK SYY T TAP TDG TDY TECH TEL TER TFC TGT TJX TKO TMO TMUS TPL TPR TRGP TRMB TROW TRV TSCO TSLA TSN TT TTD TTWO TXN TXT TYL UAL UBER UDR UHS ULTA UNH UNP UPS URI USB V VICI VLO VLTO VMC VRSK VRSN VRTX VST VTR VTRS VZ WAB WAT WBD WDAY WDC WEC WELL WFC WM WMB WMT WRB WSM WST WTW WY WYNN XEL XOM XYL XYZ YUM ZBH ZBRA ZTS
ABNB ADBE ADI ADP ADSK AEP AMAT AMD AMGN AMZN APP ARM ASML AVGO AXON AZN BIIB BKNG BKR CCEP CDNS CDW CEG CHTR CMCSA COST CPRT CRWD CSCO CSGP CSX CTAS CTSH DASH DDOG DXCM EA EXC FANG FAST FTNT GEHC GFS GILD GOOG GOOGL HON IDXX INTC INTU ISRG KDP KHC KLAC LIN LRCX LULU MAR MCHP MDLZ MELI META MNST MRVL MSFT MSTR MU NFLX NVDA NXPI ODFL ON ORLY PANW PAYX PCAR PDD PEP PLTR PYPL QCOM REGN ROP ROST SBUX SHOP SNPS SOLS TEAM TMUS TRI TSLA TTD TTWO TXN VRSK VRTX WBD WDAY XEL ZS
AAPL AMGN AMZN AXP BA CAT CRM CSCO CVX DIS GS HD HON IBM JNJ JPM KO MCD MMM MRK MSFT NKE NVDA PG SHW TRV UNH V VZ WMT
""".split()))

# ======================================================
#  STREAMLIT CONFIG
# ======================================================
st.set_page_config(layout="wide", page_title="USA Volume Cross Viewer", page_icon="✅")
#st.title("📊 USA Volume Cross (50 > 20) – Smart Viewer")

st.sidebar.info(f"📊 USA Volume Cross (50 > 20) – Smart Viewer")
st.sidebar.info(f"✅ Loaded {len(tickers)} static tickers (S&P 500 + NASDAQ 100 + DOW 30)")

# ======================================================
#  SIDEBAR SETTINGS
# ======================================================
with st.sidebar:
    st.header("⚙️ Settings")
    period = st.selectbox("Select Period", ["3mo","6mo","1y"], index=1)
    interval = st.selectbox("Select Interval", ["1d","1h","5m"], index=0)
    if st.button("🔁 Re-scan Stocks"):
        st.cache_data.clear()
        st.rerun()
    st.markdown("---")

# ======================================================
#  FETCH FUNCTION (CACHED)
# ======================================================
@st.cache_data(show_spinner=False)
def get_data(ticker, period, interval):
    df = yf.download(ticker, period=period, interval=interval, progress=False, auto_adjust=False)
    if df.empty:
        return pd.DataFrame()
    df["vol"] = df["Volume"]
    df["vol20"] = df["vol"].rolling(20).mean()
    df["vol50"] = df["vol"].rolling(50).mean()
    df["inst_level"] = 1.8 * df["vol50"]
    df["bull_zone"] = df["vol50"] > df["vol20"]
    return df.dropna()

# ======================================================
#  BUILD BULL/BEAR LISTS (WITH TEMP STATUS)
# ======================================================
bulls, bears = [], []
status_info = st.info(f"⏳ Analyzing {len(tickers)} stocks... Please wait.")
progress = st.progress(0)

for i, t in enumerate(tickers):
    d = get_data(t, period, interval)
    progress.progress((i + 1) / len(tickers))
    if not d.empty:
        (bulls if d["bull_zone"].iloc[-1] else bears).append(t)

progress.empty()
status_info.empty()

# ======================================================
#  CALLBACKS
# ======================================================
def on_bull_change(): st.session_state.last_action = "bull"
def on_bear_change(): st.session_state.last_action = "bear"
def on_search_change(): st.session_state.last_action = "search"

if "last_action" not in st.session_state: st.session_state.last_action = None
if "last_symbol" not in st.session_state: st.session_state.last_symbol = ""

# ======================================================
#  SIDEBAR STOCK LISTS
# ======================================================
with st.sidebar:
    st.markdown("### 🟢 Bull Zone (Gainers)")
    bull_sel = st.selectbox("Select Bull Stock", [""] + bulls, index=0, key="bull", on_change=on_bull_change)
    st.markdown("### 🔴 Bear Zone (Losers)")
    bear_sel = st.selectbox("Select Bear Stock", [""] + bears, index=0, key="bear", on_change=on_bear_change)

# ======================================================
#  MAIN SEARCH BOX
# ======================================================
st.subheader("🔍 Search or Select a Stock")
search_sel = st.selectbox(
    "Type or choose a ticker",
    [""] + tickers,
    index=0,
    key="search",
    on_change=on_search_change,
    help="Start typing (AAPL, TSLA, NVDA …)"
)

# ======================================================
#  DETERMINE WHICH STOCK TO SHOW
# ======================================================
choice = ""
if st.session_state.last_action == "bull" and bull_sel:
    choice = bull_sel
elif st.session_state.last_action == "bear" and bear_sel:
    choice = bear_sel
elif st.session_state.last_action == "search" and search_sel:
    choice = search_sel

if not choice and st.session_state.last_symbol:
    choice = st.session_state.last_symbol
if choice:
    st.session_state.last_symbol = choice

# ======================================================
#  DISPLAY CHART
# ======================================================
if not choice:
    st.info("👈 Select a stock from sidebar or search box to view its chart.")
else:
    df = get_data(choice, period, interval)
    if df.empty:
        st.error(f"No data found for {choice}")
    else:
        bullish = df["bull_zone"].iloc[-1]
        zone_text = "🟩 **BULL ZONE**" if bullish else "🟥 **BEAR ZONE**"
        st.markdown(f"### {choice} – Volume Cross (50 > 20) | {zone_text}")

        fig, ax = plt.subplots(figsize=(13,6))
        ax.bar(df.index, df["vol"], color="#2962FF", alpha=0.5)
        ax.plot(df.index, df["vol20"], color="#FFFF00", linewidth=2, label="20 SMA Vol")
        ax.plot(df.index, df["vol50"], color="#FF0000", linewidth=2, label="50 SMA Vol")
        ax.plot(df.index, df["inst_level"], color="#00FF00", linestyle="--", linewidth=1.2, label="1.8× Institutional")
        ax.fill_between(df.index, df["vol20"], df["vol50"], where=df["bull_zone"], color="green", alpha=0.25)
        ax.fill_between(df.index, df["vol20"], df["vol50"], where=~df["bull_zone"], color="red", alpha=0.25)

        zone_color = "green" if bullish else "red"
        ax.text(0.98, 0.98, "BULL ZONE" if bullish else "BEAR ZONE",
                transform=ax.transAxes, fontsize=13, fontweight="bold",
                color="white", ha="right", va="top",
                bbox=dict(facecolor=zone_color, edgecolor="none", boxstyle="round,pad=0.4"))
        ax.legend(); ax.grid(alpha=0.3)
        plt.tight_layout()
        st.pyplot(fig)

        st.markdown("#### 🔎 Recent Volume Summary")
        st.dataframe(
            df[["vol","vol20","vol50","inst_level"]].tail(5).rename(
                columns={
                    "vol":"Volume","vol20":"SMA20 Volume",
                    "vol50":"SMA50 Volume","inst_level":"1.8× Institutional"
                }),
            width="stretch"
        )
