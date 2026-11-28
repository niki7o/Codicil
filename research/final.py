import json,re,os,collections
d=json.load(open('details.json'))
NAME=r'(?:Закон(?:а|ът)?\s+за\s+[^\n„“"(,;:]{3,80}?|[А-Я][а-я]+(?:ия|ият|ото)?\s+(?:процесуален\s+)?кодекс(?:а)?|Кодекс(?:а)?\s+(?:на|за)\s+[^\n„“"(,;:]{3,50}?)'
STRICT=re.compile(r'(?:[Вв]|[Зз]а|[Нн]а)\s+('+NAME+r')\s*(?:\([^)]{0,250}\))?\s*(?:,\s*)?(?:обн\.[^.]{0,200}\.)?\s*(?:се\s+правят|се\s+изменя|се\s+допълва|се\s+създава|се\s+създават|се\s+отменя|в\s+сила)',re.S)
def norm(s):
    s=re.sub(r'\s+',' ',s.strip().lower())
    for a,b in [('дьр','дър'),('вьр','вър'),('ьо','ъо'),('ньо','нъо')]: s=s.replace(a,b)
    s=re.sub(r'^закон(а|ът)? за ','закон за ',s);s=re.sub(r'(ия|ият|ото) ','ия ',s)
    return s[:40]
def laws(t):
    t=re.sub(r'\s+',' ',t); return set(norm(m) for m in STRICT.findall(t))
def rd(path):
    return open(path,encoding='utf-8',errors='ignore').read() if os.path.exists(path) else None
out=[];nobase=0
for v in d.values():
    if not v.get('proposal_12_list'): continue
    sign=v['L_Act_sign']
    t=rd(f'origtxt/{sign}.txt')
    if t is None or len(t)<500: t=rd(f'ocr_orig/{sign}.txt')
    if t is None or len(t)<300: nobase+=1; base=None
    else: base=laws(t)
    title=v['L_ActL_title']
    own=set(norm(m) for m in re.findall(NAME,title))
    for p in v['proposal_12_list']:
        fn=p['act_files'][0]['FILENAME'][:-4]; t2=rd(f'ocr/{fn}.txt')
        if not t2: continue
        L=laws(t2)
        if base is None: continue
        extra=[l for l in L if not any(l[:22]==b[:22] for b in (base|own))]
        props=[' '.join([m['A_ns_MPL_Name1'],m['A_ns_MPL_Name3']]).title() for m in p.get('imp_list',[])]
        out.append(dict(bill=sign,title=title[:90],doc=p['RN_DOC'],date=p['DAT_DOC'],extra=extra,props=props[:3],budget='бюджет' in title.lower() or 'бюджет' in ' '.join(extra)))
tot=len(out); fl=[o for o in out if o['extra']]
print('bills with usable baseline; proposals analysed:',tot,'| bills without baseline:',nobase)
print('flagged proposals:',len(fl),'| distinct bills:',len({o['bill'] for o in fl}),'| budget-related:',sum(o['budget'] for o in fl))
json.dump(out,open('final.json','w'),ensure_ascii=False)
for o in fl:
    if not o['budget']: print(o['bill'],'|',o['title'][:60],'|',o['doc'],o['date'],'->',o['extra'][:3],'|',o['props'])
