import json,time,requests,os
H={'User-Agent':'LiberHack-research-test (hackathon; contact@liberhack.org)'}
d=json.load(open('details.json'))
n=0
for v in d.values():
    for p in v.get('proposal_12_list',[]):
        for f in p['act_files']:
            fn=f['FILENAME']; sess=fn.split('-')[0]
            path=f'pdf/{fn}'
            if os.path.exists(path): continue
            r=requests.get(f'https://www.parliament.bg/bills/{sess}/{fn}',headers=H,timeout=60)
            if r.status_code==200: open(path,'wb').write(r.content)
            else: print(fn,r.status_code)
            n+=1; time.sleep(0.4)
print('downloaded',n)
