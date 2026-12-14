"""Builds the local index.html from the Claude journal page. Usage: build_local.py JOURNAL_HTML OUT_HTML"""
import sys
j=open(sys.argv[1]).read(); shim=open(sys.argv[2] if len(sys.argv)>3 else "shim.js").read()
out=sys.argv[-1]
k=j.index('<script>\n',j.index('claude-artifacts-manifest')+50)
j=j[:k]+'<script>\n'+shim+'</script>'+j[k:]
u='s.src="https://unpkg.com/lightweight-charts@4.1.3/dist/lightweight-charts.standalone.production.js"'
assert j.count(u)==1; j=j.replace(u,'s.src="lwc.js"')
assert j.count("<title>SFP Journal</title>")==1; j=j.replace("<title>SFP Journal</title>","<title>SFP Journal (local)</title>")
open(out,"w").write(j); print("built",out,len(j))
