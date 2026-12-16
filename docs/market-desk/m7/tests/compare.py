import json,sys
b=json.load(open("<work>/harness/out/m7/ctrl_base.json"));c=json.load(open("<work>/harness/out/m7/ctrl_cand.json"))
bad=0
for k in b["R"]:
    if b["R"][k]!=c["R"].get(k):
        bad+=1;print("DIFF",k);[print("  ",f,b["R"][k][f],"|",c["R"][k][f]) for f in b["R"][k] if b["R"][k][f]!=c["R"][k][f]]
print("snapshots",len(b["R"]),len(c["R"]),"differences",bad)
for k in set(b["notes"])|set(c["notes"]):print("note",k,"| base:",b["notes"].get(k),"| cand:",c["notes"].get(k))
