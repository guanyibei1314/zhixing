"""design rules and net classes against the frozen copy taken before routing"""
import json,sys
p=sys.argv[1] if len(sys.argv)>1 else '../kicad/knee_drive_routed.kicad_pro'
a=json.load(open('rules_frozen.json')); d=json.load(open(p)); f=[]
r=d['board']['design_settings']['rules']
for k,v in a['rules'].items():
    if r.get(k)!=v: f.append('%s %s -> %s'%(k,v,r.get(k)))
now={c['name']:c for c in d['net_settings']['classes']}
for n,c in a['classes'].items():
    for k,v in c.items():
        if n not in now or now[n].get(k)!=v: f.append('class %s %s %s -> %s'%(n,k,v,now.get(n,{}).get(k)))
sev=d['board']['design_settings'].get('rule_severities',{})
for k,v in sev.items():
    if v=='ignore' and k in('clearance','track_width','hole_clearance','unconnected_items','shorting_items','copper_edge_clearance','annular_width'): f.append('check switched off: '+k)
print('c13_rules:','PASS' if not f else 'FAIL %d'%len(f)); [print('   -',x) for x in f]; sys.exit(1 if f else 0)
