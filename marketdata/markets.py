"""Which cTrader market a perp is, for the zone monitor and the Claude connector (24 Dec 2026).

The same two tables as the app (MK_CT and MK_TW in app/market-desk.html; tests/marketdata/test_markets.py fails if they drift):
- same_contract("HL:xyz:GOLD") -> "XAUUSD": the app charts this perp from the cTrader files, so prices for it come from there;
- news_market("HL:xyz:BRENTOIL") -> "USOIL": whose news it follows (Brent follows oil's news but has its own prices).
"""
PREFIX = "HL:"
FRESH = 4 * 86400      # the cTrader candles are used while their last 15m candle is newer than this (the app's pvFresh)

SAME = {"XYZ100": "US100", "US100": "US100", "NDX": "US100", "NAS100": "US100", "USTECH": "US100", "NASDAQ": "US100",
        "SP500": "US500", "US500": "US500", "SPX": "US500", "US30": "US30", "DJI": "US30", "DJIA": "US30",
        "GOLD": "XAUUSD", "XAU": "XAUUSD", "XAUUSD": "XAUUSD", "CL": "USOIL", "WTI": "USOIL", "USOIL": "USOIL",
        "EUR": "EURUSD", "EURUSD": "EURUSD", "GBP": "GBPUSD", "GBPUSD": "GBPUSD", "JPY": "USDJPY", "USDJPY": "USDJPY", "DXY": "DXY"}
NEWS = dict(SAME, OIL="USOIL", BRENTOIL="USOIL", BRENT="USOIL", UKOIL="USOIL")


def is_perp(sym):
    return str(sym or "").startswith(PREFIX)


def coin_of(sym):
    return str(sym)[len(PREFIX):]


def _find(table, sym):
    if not is_perp(sym): return ""
    dex, _, ticker = coin_of(sym).partition(":")
    return table.get(ticker.upper(), "") if ticker else ""      # Hyperliquid's own market (no dex) is crypto only


def same_contract(sym):
    """The cTrader market a perp is charted from, or ""."""
    return _find(SAME, sym)


def news_market(sym):
    """The market whose news and currencies apply: a perp's cTrader market, else the symbol itself."""
    return _find(NEWS, sym) or sym
