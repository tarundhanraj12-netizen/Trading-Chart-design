"""Optional: the official MCP Python SDK (pip package `mcp`) signs in to the connector and calls its tools, the way Claude does:
discovery from the 401, dynamic client registration, PKCE sign-in with the passcode, then Streamable HTTP.
Skipped when `mcp` isn't installed.  Run:  python3 -m unittest tests/connector/test_sdk_interop.py -v"""
import asyncio, os, sys, threading, unittest, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
try:
    try:
        import httpx2 as httpx  # newer mcp releases
    except ImportError:
        import httpx  # noqa: F401  (comes with mcp)
    from mcp import ClientSession
    from mcp.client.auth import OAuthClientProvider
    from mcp.client.streamable_http import create_mcp_http_client, streamable_http_client
    from mcp.shared.auth import AuthorizationCodeResult, OAuthClientMetadata
    HAVE = True
except Exception:  # pragma: no cover
    HAVE = False

import test_connector as T  # noqa: E402  (sets up the scratch home)

M = T.M
CB = "http://localhost:3118/callback"


class Mem:
    def __init__(self):
        self.t = self.c = None

    async def get_tokens(self): return self.t
    async def set_tokens(self, t): self.t = t
    async def get_client_info(self): return self.c
    async def set_client_info(self, c): self.c = c


@unittest.skipUnless(HAVE, "the mcp package isn't installed")
class SDK(unittest.TestCase):
    def test_sign_in_and_call_tools(self):
        T.make_home()
        srv = M.ThreadingHTTPServer(("127.0.0.1", 0), M.H)
        port = srv.server_address[1]
        base = "http://127.0.0.1:%d" % port
        salt = "11" * 16
        M.save_private("config.json", {"public_url": base, "salt": salt, "iter": 1000, "pass": M.pass_hash(T.PASS, salt, 1000)})
        M.save_private("auth.json", {})
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        got = {}

        async def redirect(url):
            async with httpx.AsyncClient() as c:
                page = await c.get(url)
                assert page.status_code == 200, page.text
                q = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(url).query))
                r = await c.post(base + "/authorize", data=dict(q, passcode=T.PASS))
                assert r.status_code == 302, r.text
                got.update(urllib.parse.parse_qsl(urllib.parse.urlsplit(r.headers["location"]).query))

        async def callback():
            return AuthorizationCodeResult(code=got["code"], state=got.get("state"), iss=got.get("iss"))

        async def run():
            auth = OAuthClientProvider(base + "/mcp", OAuthClientMetadata(client_name="sdk test", redirect_uris=[CB],
                                       grant_types=["authorization_code", "refresh_token"], response_types=["code"],
                                       token_endpoint_auth_method="none"), Mem(), redirect, callback)
            async with create_mcp_http_client(auth=auth) as hc:
                async with streamable_http_client(base + "/mcp", http_client=hc) as streams:
                    async with ClientSession(streams[0], streams[1]) as s:
                        await s.initialize()
                        names = [t.name for t in (await s.list_tools()).tools]
                        r = await s.call_tool("get_price", {"symbol": "gold"})
                        return names, r

        try:
            names, r = asyncio.run(run())
        finally:
            srv.shutdown()
        self.assertIn("list_zones", names)
        g = lambda *n: next(getattr(r, k) for k in n if hasattr(r, k))   # field names differ between SDK releases
        self.assertFalse(g("is_error", "isError"))
        self.assertEqual(g("structured_content", "structuredContent")["prices"][0]["symbol"], "XAUUSD")


if __name__ == "__main__":
    unittest.main()
