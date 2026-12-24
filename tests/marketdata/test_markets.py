"""The perp tables in marketdata/markets.py are the app's own. Run: python3 -m unittest discover -s tests/marketdata -v"""
import os, re, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, ROOT)
from marketdata import markets as K


def table(name):
    with open(os.path.join(ROOT, "app", "market-desk.html"), encoding="utf-8") as f:
        body = re.search(r"\b%s=\{(.*?)\}" % name, f.read(), re.S).group(1)
    return dict(re.findall(r'(\w+):"(\w+)"', body))


class Markets(unittest.TestCase):
    def test_same_as_the_app(self):
        self.assertEqual(K.SAME, table("MK_CT"))
        self.assertEqual(K.NEWS, table("MK_TW"))

    def test_lookups(self):
        for sym, same, news in (("HL:xyz:GOLD", "XAUUSD", "XAUUSD"), ("HL:xyz:BRENTOIL", "", "USOIL"), ("HL:xyz:AMD", "", "HL:xyz:AMD"),
                                ("HL:BTC", "", "HL:BTC"), ("XAUUSD", "", "XAUUSD"), ("HL:CL", "", "HL:CL")):
            self.assertEqual((K.same_contract(sym), K.news_market(sym)), (same, news), sym)


if __name__ == "__main__":
    unittest.main()
