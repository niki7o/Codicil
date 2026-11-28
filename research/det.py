import json,time,requests
H={'User-Agent':'LiberHack-research-test (hackathon; contact@liberhack.org)'}
bills=json.load(open('bills.json'))
out={}
for i,(k,a) in enumerate(bills.items()):
    try:
        r=requests.get(f'https://www.parliament.bg/api/v1/bill/{k}',headers=H,timeout=30);d=r.json()
        out[k]=d
    except Exception as e: print('err',k,e)
    time.sleep(0.25)
json.dump(out,open('details.json','w'),ensure_ascii=False)
from collections import Counter
c=Counter()
for d in out.values():
    for f in ['file_list','proposal_12_list','stan_list','activity','steno_com','steno_hall','L_Act_dv_iss']:
        if d.get(f): c[f]+=1
print(len(out),c)
