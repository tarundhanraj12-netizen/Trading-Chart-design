"""Builds the local index.html from the Claude journal page. Usage: build_local.py JOURNAL_HTML OUT_HTML"""
import re, sys
j=open(sys.argv[1]).read(); shim=open(sys.argv[2] if len(sys.argv)>3 else "shim.js").read()
out=sys.argv[-1]
k=j.index('<script>\n',j.index('claude-artifacts-manifest')+50)
j=j[:k]+'<script>\n'+shim+'</script>'+j[k:]
u='s.src="https://unpkg.com/lightweight-charts@4.1.3/dist/lightweight-charts.standalone.production.js"'
assert j.count(u)==1; j=j.replace(u,'s.src="lwc.js"')
# 22 Dec 2026: the page's title became "Market Desk" (M32, T-46); accept either title, and keep the window named Market Desk
j,n=re.subn(r"<title>(?:SFP Journal|Market Desk)</title>","<title>Market Desk</title>",j,count=1); assert n==1, "page title not found"
open(out,"w").write(j); print("built",out,len(j))
