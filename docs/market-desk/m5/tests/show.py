import json,sys
d=json.load(open(sys.argv[1]))
for k in ['1440_open','1440_focus_on','1440_after_focus','1920_open']:
  if k in d: print(k,{a:b for a,b in d[k].items() if a not in('range','prices','ew')})
print({k:d[k] for k in d if k.startswith('focus_')},d.get('1440_errors'),d.get('1920_errors'))
