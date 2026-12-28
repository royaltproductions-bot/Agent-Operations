"""Writes the free auditor-rankings dataset (xavier/site/dataset-auditors/) from the page data. Run from the repo root
after the monthly refresh on the 6th, then upload the three files on the dataset's Hugging Face upload page."""
import csv, json, os
D='xavier/site/dataset-auditors/'; os.makedirs(D,exist_ok=True)
d=json.load(open('xavier/site/auditors-2025.json')); L=d['list']
with open(D+'firms_us.csv','w',newline='') as h:
    w=csv.writer(h,lineterminator='\n'); w.writerow(['us_rank','firm','plans_audited','share_of_plans_pct','plans_new_from_another_firm','top_state','top_state_plans'])
    for n,p,r,s,t in L: w.writerow([r,n,p,round(100*p/d['plans'],3),s,t[0][0] if t else '',t[0][1] if t else ''])
rows=0
with open(D+'top_firms_by_state.csv','w',newline='') as h:
    w=csv.writer(h,lineterminator='\n'); w.writerow(['state','state_rank','firm','plans_audited_in_state','state_plans_total','state_firms_total'])
    for st in sorted(d['states']):
        v=d['states'][st]; last=rank=None
        for i,(k,c) in enumerate(v['top'],1):
            if c!=last: rank,last=i,c
            w.writerow([st,rank,L[k][0],c,v['plans'],v['firms']]); rows+=1
print(len(L),'firms',rows,'state rows',len(d['states']),'states',d['plans'],'plans')
