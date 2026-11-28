import json,time,requests,os
H={'User-Agent':'LiberHack-research-test (hackathon; contact@liberhack.org)'}
d=json.load(open('details.json'))
n=0
for v in d.values():
    if not v.get('proposal_12_list'): continue
    for f in v['file_list'][:1]:
        fn=f['FILENAME']; sess=fn.split('-')[0]; path='orig/'+fn
        if os.path.exists(path): continue
        r=requests.get(f'https://www.parliament.bg/bills/{sess}/{fn}',headers=H,timeout=60)
        if r.status_code==200: open(path,'wb').write(r.content); n+=1
        else: print(fn,r.status_code)
        time.sleep(0.4)
print('orig downloaded',n)
