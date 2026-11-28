import json,time,requests
H={'User-Agent':'LiberHack-research-test (hackathon; contact@liberhack.org)'}
B='https://www.parliament.bg/api/v1/'
def get(p):
    r=requests.get(B+p,headers=H,timeout=30);r.raise_for_status();return r.json()
coms=get('coll-list/bg/3')
bills={}
for c in coms:
    try:
        for a in get(f"com-acts/bg/{c['A_ns_C_id']}/1"):
            bills[a['L_Act_id']]=a
    except Exception as e: print('err',c['A_ns_C_id'],e)
    time.sleep(0.3)
print(len(coms),'committees',len(bills),'bills')
json.dump(bills,open('bills.json','w'),ensure_ascii=False)
