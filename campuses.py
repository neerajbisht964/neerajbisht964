import csv
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
ROOT=Path(__file__).resolve().parent
rows=[]
with open(ROOT/'universities_raw.csv',encoding='utf-8') as f:
    for r in csv.DictReader(f):
        score=sum(Decimal(r[k])*v for k,v in zip(['TLR','RPC','GO','OI'],[30,40,15,15]))/100
        r['Pilot score']=score.quantize(Decimal('.01'),rounding=ROUND_HALF_UP)
        r['Source']='https://www.nirfindia.org/Rankings/2025/UniversityRanking.html'
        rows.append(r)
rows.sort(key=lambda x:-x['Pilot score'])
assert len(set(r['NIRF ID'] for r in rows))==25
with open(ROOT/'universities.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    w.writerow(['Pilot rank']+list(rows[0]))
    for rank,r in enumerate(rows,1):w.writerow([rank]+list(r.values()))
