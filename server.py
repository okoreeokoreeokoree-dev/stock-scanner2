"""
Stock Scanner — Backend API Server
Fetches real data from Yahoo Finance and serves it to the frontend webpage.
Deploy for free on Render.com
"""

from flask import Flask, jsonify
from flask_cors import CORS
import yfinance as yf
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)  # Allow the webpage to call this API from any domain

# ── STOCK UNIVERSE ────────────────────────────────────────────────────────────
TICKERS = [
    {"s": "AAPL",  "n": "Apple",             "sec": "Tech"},
    {"s": "MSFT",  "n": "Microsoft",          "sec": "Tech"},
    {"s": "NVDA",  "n": "Nvidia",             "sec": "Semis"},
    {"s": "AMZN",  "n": "Amazon",             "sec": "Consumer"},
    {"s": "GOOGL", "n": "Alphabet",           "sec": "Tech"},
    {"s": "META",  "n": "Meta",               "sec": "Tech"},
    {"s": "TSLA",  "n": "Tesla",              "sec": "EV/Auto"},
    {"s": "BRK-B", "n": "Berkshire B",        "sec": "Finance"},
    {"s": "LLY",   "n": "Eli Lilly",          "sec": "Healthcare"},
    {"s": "JPM",   "n": "JPMorgan",           "sec": "Finance"},
    {"s": "V",     "n": "Visa",               "sec": "Finance"},
    {"s": "XOM",   "n": "ExxonMobil",         "sec": "Energy"},
    {"s": "UNH",   "n": "UnitedHealth",       "sec": "Healthcare"},
    {"s": "MA",    "n": "Mastercard",         "sec": "Finance"},
    {"s": "AVGO",  "n": "Broadcom",           "sec": "Semis"},
    {"s": "HD",    "n": "Home Depot",         "sec": "Consumer"},
    {"s": "PG",    "n": "P&G",                "sec": "Consumer"},
    {"s": "JNJ",   "n": "J&J",                "sec": "Healthcare"},
    {"s": "COST",  "n": "Costco",             "sec": "Consumer"},
    {"s": "AMD",   "n": "AMD",                "sec": "Semis"},
    {"s": "MRK",   "n": "Merck",              "sec": "Healthcare"},
    {"s": "CVX",   "n": "Chevron",            "sec": "Energy"},
    {"s": "ABBV",  "n": "AbbVie",             "sec": "Healthcare"},
    {"s": "KO",    "n": "Coca-Cola",          "sec": "Consumer"},
    {"s": "BAC",   "n": "Bank of America",    "sec": "Finance"},
    {"s": "PEP",   "n": "PepsiCo",            "sec": "Consumer"},
    {"s": "NFLX",  "n": "Netflix",            "sec": "Media"},
    {"s": "CRM",   "n": "Salesforce",         "sec": "Tech"},
    {"s": "TMO",   "n": "Thermo Fisher",      "sec": "Healthcare"},
    {"s": "ORCL",  "n": "Oracle",             "sec": "Tech"},
    {"s": "ACN",   "n": "Accenture",          "sec": "Tech"},
    {"s": "MCD",   "n": "McDonald's",         "sec": "Consumer"},
    {"s": "WMT",   "n": "Walmart",            "sec": "Consumer"},
    {"s": "LIN",   "n": "Linde",              "sec": "Industrial"},
    {"s": "PM",    "n": "Philip Morris",      "sec": "Consumer"},
    {"s": "IBM",   "n": "IBM",                "sec": "Tech"},
    {"s": "GE",    "n": "GE Aerospace",       "sec": "Industrial"},
    {"s": "TXN",   "n": "Texas Instruments",  "sec": "Semis"},
    {"s": "QCOM",  "n": "Qualcomm",           "sec": "Semis"},
    {"s": "NOW",   "n": "ServiceNow",         "sec": "Tech"},
    {"s": "INTU",  "n": "Intuit",             "sec": "Tech"},
    {"s": "AMGN",  "n": "Amgen",              "sec": "Healthcare"},
    {"s": "CAT",   "n": "Caterpillar",        "sec": "Industrial"},
    {"s": "GS",    "n": "Goldman Sachs",      "sec": "Finance"},
    {"s": "BKNG",  "n": "Booking Holdings",   "sec": "Consumer"},
    {"s": "T",     "n": "AT&T",               "sec": "Telecom"},
    {"s": "RTX",   "n": "RTX Corp",           "sec": "Defense"},
    {"s": "SPGI",  "n": "S&P Global",         "sec": "Finance"},
    {"s": "UBER",  "n": "Uber",               "sec": "Tech"},
    {"s": "ISRG",  "n": "Intuitive Surgical", "sec": "Healthcare"},
]

KEY_LEVELS = {
    "AAPL":  {"r": 225,  "s": 210},  "MSFT":  {"r": 395,  "s": 375},
    "NVDA":  {"r": 185,  "s": 168},  "AMZN":  {"r": 215,  "s": 200},
    "GOOGL": {"r": 175,  "s": 162},  "META":  {"r": 598,  "s": 560},
    "TSLA":  {"r": 290,  "s": 255},  "BRK-B": {"r": 540,  "s": 510},
    "LLY":   {"r": 890,  "s": 840},  "JPM":   {"r": 270,  "s": 250},
    "V":     {"r": 365,  "s": 345},  "XOM":   {"r": 118,  "s": 108},
    "UNH":   {"r": 555,  "s": 520},  "MA":    {"r": 545,  "s": 515},
    "AVGO":  {"r": 225,  "s": 205},  "HD":    {"r": 390,  "s": 365},
    "PG":    {"r": 175,  "s": 162},  "JNJ":   {"r": 165,  "s": 152},
    "COST":  {"r": 1020, "s": 960},  "AMD":   {"r": 115,  "s": 100},
    "MRK":   {"r": 98,   "s": 88},   "CVX":   {"r": 168,  "s": 155},
    "ABBV":  {"r": 210,  "s": 195},  "KO":    {"r": 74,   "s": 68},
    "BAC":   {"r": 45,   "s": 40},   "PEP":   {"r": 155,  "s": 142},
    "NFLX":  {"r": 1020, "s": 950},  "CRM":   {"r": 310,  "s": 285},
    "TMO":   {"r": 560,  "s": 520},  "ORCL":  {"r": 175,  "s": 158},
    "ACN":   {"r": 330,  "s": 305},  "MCD":   {"r": 310,  "s": 290},
    "WMT":   {"r": 105,  "s": 96},   "LIN":   {"r": 505,  "s": 475},
    "PM":    {"r": 155,  "s": 140},  "IBM":   {"r": 258,  "s": 238},
    "GE":    {"r": 215,  "s": 195},  "TXN":   {"r": 195,  "s": 178},
    "QCOM":  {"r": 165,  "s": 148},  "NOW":   {"r": 1080, "s": 990},
    "INTU":  {"r": 710,  "s": 655},  "AMGN":  {"r": 295,  "s": 268},
    "CAT":   {"r": 390,  "s": 358},  "GS":    {"r": 620,  "s": 575},
    "BKNG":  {"r": 5200, "s": 4750}, "T":     {"r": 22,   "s": 19},
    "RTX":   {"r": 138,  "s": 124},  "SPGI":  {"r": 525,  "s": 485},
    "UBER":  {"r": 84,   "s": 74},   "ISRG":  {"r": 540,  "s": 495},
}

CATALYSTS = {
    "NVDA":  "Earnings May 20; MI350 production ramp; AI chip demand",
    "TSLA":  "Q1 deliveries Apr 3; Robotaxi update; China competition",
    "META":  "Capital spend ramp; AR glasses; Llama 4 release",
    "AMD":   "MI350 partnership; EPYC Turin launch; AI share gain",
    "AAPL":  "iPhonetariffs; India manufacturing; AI features",
    "MSFT":  "Azure AI momentum; xAI partnership; quantum computing",
    "IBM":   "Watsonx growth; hybrid cloud; technology services",
    "AMZN":  "AWS AI; Kuiper satellite; retail margins",
    "XOM":   "Oil demand; LNG export; Permian Basin production",
    "CVX":   "Oil demand; natural gas; buyback program",
    "AVGO":  "VMware integration; AI networking; custom silicon",
    "GOOGL":  "AI search; Waymo; cloud AI growth",
    "LLY":   "Mounjaro supply; obesity pipeline; Zepbound",
    "GS":    "Trading revenue; investment banking; buyback",
    "JPM":   "Net interest income; consumer credit; deposits",
}

# ── SCORING ──────────────────────────────────────────────────────────────────
def score_priority(change_pct, vol_ratio, near_level, has_catalyst):
    score = 0
    if abs(change_pct) >= 3.0:      score += 3
    elif abs(change_pct) >= 1.5:    score += 2
    elif abs(change_pct) >= 0.5:    score += 1
    if vol_ratio >= 2.5:            score += 3
    elif vol_ratio >= 2.0:          score += 2
    elif vol_ratio >= 1.5:          score += 1
    if near_level:                  score += 2
    if has_catalyst:                score += 2
    if score >= 6:   return "HIGH", score
    if score >= 3:   return "MED",  score
    return "LOW", score

def get_signals(sym, price, change_pct, vol_ratio):
    signals = []
    lv = KEY_LEVELS.get(sym, {})
    if change_pct >= 2.5:                          signals.append({"t": "Strong bid",   "hot": True,  "bull": True})
    if change_pct <= -2.5:                         signals.append({"t": "Heavy offer",  "hot": True,  "bull": False})
    if vol_ratio >= 2.0:                           signals.append({"t": f"Vol {vol_ratio:.1f}x", "hot": True, "bull": change_pct > 0})
    if lv.get("r") and price >= lv["r"] * 0.985:  signals.append({"t": "At resistance","hot": False, "bull": False})
    if lv.get("s") and price <= lv["s"] * 1.015:  signals.append({"t": "At support",   "hot": False, "bull": True})
    if lv.get("r") and price > lv["r"]:            signals.append({"t": "Above R",      "hot": True,  "bull": True})
    if lv.get("s") and price < lv["s"]:            signals.append({"t": "Below S",      "hot": True,  "bull": False})
    if abs(change_pct) < 0.3:                      signals.append({"t": "Tight range",  "hot": False, "bull": False})
    return signals

def get_setup(sym, price, change_pct, vol_ratio):
    lv = KEY_LEVELS.get(sym, {})
    above_r = lv.get("r") and price > lv["r"]
    below_s = lv.get("s") and price < lv["s"]
    near_r  = lv.get("r") and price >= lv["r"] * 0.985 and not above_r
    near_s  = lv.get("s") and price <= lv["s"] * 1.015 and not below_s
    spike   = vol_ratio >= 2.0
    if above_r and spike:          return "2U breakout"
    if below_s and spike:          return "2D breakdown"
    if near_r and change_pct > 0:  return "R test"
    if near_s and change_pct < 0:  return "S test"
    if change_pct > 2 and spike:   return "Gap & go"
    if change_pct < -2 and spike:  return "Gap fill"
    if abs(change_pct) < 0.4:      return "Inside day"
    if change_pct > 1:             return "Bull flag"
    if change_pct < -1:            return "Bear flag"
    return "Range-bound"

# ── ROUTES ───────────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return jsonify({"status": "ok", "message": "Stock Scanner API running"})

@app.route("/api/scan")
def scan():
    results = []
    symbols = [t["s"] for t in TICKERS]
    ticker_map = {t["s"]: t for t in TICKERS}

    log.info(f"Scanning {len(symbols)} symbols...")

    try:
        data = yf.download(
            tickers=" ".join(symbols),
            period="5d",
            interval="1d",
            group_by="ticker",
            auto_adjust=True,
            progress=False,
            threads=True
        )

        for sym in symbols:
            tk = ticker_map[sym]
            try:
                if len(symbols) == 1:
                    closes = data["Close"]
                else:
                    closes = data[sym]["Close"]

                closes = closes.dropna()
                if len(closes) < 2:
                    raise ValueError("Not enough data")

                price     = float(closes.iloc[-1])
                prev      = float(closes.iloc[-2])
                change    = ((price - prev) / prev) * 100
                chg_dollar = price - prev

                info      = yf.Ticker(sym).fast_info
                vol       = float(info.three_month_average_volume or 0)
                today_vol = float(info.last_volume or 0)
                vol_ratio = (today_vol / vol) if vol > 0 else 1.0

                lv = KEY_LEVELS.get(sym, {})
                near_level = bool(
                    (lv.get("r") and abs(price - lv["r"]) / lv["r"] < 0.02) or
                    (lv.get("r") and price > lv["r"]) or
                    (lv.get("s") and abs(price - lv["s"]) / lv["s"] < 0.02) or
                    (lv.get("s") and price < lv["s"])
                )
                has_catalyst = sym in CATALYSTS
                priority, p_score = score_priority(change, vol_ratio, near_level, has_catalyst)
                signals  = get_signals(sym, price, change, vol_ratio)
                setup    = get_setup(sym, price, change, vol_ratio)

                results.append({
                    "symbol":       sym,
                    "name":         tk["n"],
                    "sector":       tk["sec"],
                    "price":        round(price, 2),
                    "prev":         round(prev, 2),
                    "change":       round(change, 2),
                    "changeDollar": round(chg_dollar, 2),
                    "vol":          int(today_vol),
                    "avgVol":       int(vol),
                    "volRatio":     round(vol_ratio, 2),
                    "lv":           lv,
                    "nearLevel":    near_level,
                    "hasCatalyst":  has_catalyst,
                    "signals":      signals,
                    "setup":        setup,
                    "catalyst":     CATALYSTS.get(sym),
                    "priority":     priority,
                    "priorityScore": p_score,
                    "isVolSpike":   vol_ratio >= 2.0,
                    "aboveR":       bool(lv.get("r") and price > lv["r"]),
                    "belowS":       bool(lv.get("s") and price < lv["s"]),
                    "error":        False,
                })
            except Exception as e:
                log.warning(f"Error processing {sym}: {e}")
                results.append({"symbol": sym, "name": tk["n"], "sector": tk["sec"], "error": True})

    except Exception as e:
        log.error(f"Batch download failed: {e}")
        return jsonify({"error": str(e), "results": []}), 500

    return jsonify({
        "results":   results,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "count":     len(results),
    })

@app.route("/api/health")
def health():
    return jsonify({"status": "ok", "timestamp": datetime.utcnow().isoformat()})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)