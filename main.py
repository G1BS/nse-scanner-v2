"""
Minimal test app — ONLY purpose is to check if jugaad-data can reach NSE
from Render's network. Visit /test after deploying.

If this works, we rebuild the full scanner with jugaad-data.
If this fails, we know definitively NSE blocks Render too, and the
only paths left are Zerodha Kite Connect (paid data add-on) or running
from your own computer.
"""

from fastapi import FastAPI
from datetime import date, timedelta
import traceback

app = FastAPI()


@app.get("/")
async def home():
    return {"status": "alive", "instructions": "Visit /test to check NSE connectivity"}


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/test")
async def test_nse():
    """Try fetching one stock's recent data via jugaad-data. Reports exactly what happens."""
    results = {}

    # Test 1: Live quote
    try:
        from jugaad_data.nse import NSELive
        n = NSELive()
        q = n.stock_quote("RELIANCE")
        results["live_quote"] = {
            "success": True,
            "price": q.get("priceInfo", {}).get("lastPrice"),
        }
    except Exception as e:
        results["live_quote"] = {
            "success": False,
            "error_type": type(e).__name__,
            "error": str(e)[:300],
        }

    # Test 2: Historical data
    try:
        from jugaad_data.nse import stock_df
        to_date = date.today()
        from_date = to_date - timedelta(days=30)
        df = stock_df(symbol="RELIANCE", from_date=from_date, to_date=to_date, series="EQ")
        results["historical_data"] = {
            "success": True,
            "rows": len(df),
            "latest_close": float(df.iloc[-1]["CLOSE"]) if len(df) > 0 else None,
        }
    except Exception as e:
        results["historical_data"] = {
            "success": False,
            "error_type": type(e).__name__,
            "error": str(e)[:300],
        }

    overall_success = (
        results["live_quote"]["success"] or results["historical_data"]["success"]
    )

    return {
        "overall_success": overall_success,
        "details": results,
        "conclusion": (
            "jugaad-data WORKS on this server. We can build the full scanner with it."
            if overall_success else
            "jugaad-data is BLOCKED on this server, same as direct NSE/Yahoo calls. "
            "Need Zerodha Kite Connect (paid add-on) or local-machine deployment instead."
        ),
    }
