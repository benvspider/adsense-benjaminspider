import json,collections,re,sys,datetime
# usage: python3 _build/apply_review.py EXPORT.json YYYY-MM-DD CATMAP.json CATS.txt [--write]
EXP,ISO,CATMAP,CATS=sys.argv[1:5]
_d=datetime.date.fromisoformat(ISO)
from urllib.parse import urlparse
R='data/'
E=json.load(open(EXP))
cm=json.load(open(CATMAP))
for line in open(CATS,encoding='utf-8'):
    p=line.rstrip('\n').split(' ',1)
    if len(p)==2 and p[0].isdigit() and p[0] not in cm: cm[p[0]]=p[1].strip()
def host(u):
    u=(u or '').strip()
    if not u: return ''
    if '://' not in u: u='http://'+u
    return urlparse(u).hostname or ''
DATE=_d.strftime('%b ')+str(_d.day)+', '+str(_d.year)
ads=json.load(open(R+'blocked-ads.json'))
have={a['c'] for a in ads}
new=[];miss=set();dup=0
for r in E['rows']:
    rec,meta=r['rec'],r['meta']
    if rec[1] in have: dup+=1;continue
    ids=[x for x in (rec[4] or '').split(';') if x]
    names=[]
    for i in ids:
        if i in cm: names.append(cm[i])
        else: miss.add(i)
    new.append({'d':host(rec[0]),'c':rec[1],'a':rec[2] or '','v':rec[3] or '','g':'; '.join(names),'r':DATE,'y':meta[1]})
    have.add(rec[1])
print('new ads',len(new),'dup',dup,'missing cats',miss)
ads+=new
# banned accounts
ba=json.load(open(R+'banned-accounts.json'));byn={b['n']:b for b in ba}
hostOf={x[0]:x[1] for x in E['banFull']}
nb=0;rb=[]
for l in E['banLog']:
    p=l.rsplit('|',2); n,st=p[0],p[1]
    if st!='blocked': continue
    if n in byn:
        if DATE not in byn[n]['b']: byn[n]['b']+=', '+DATE; rb.append(n)
    else:
        b={'n':n,'d':hostOf.get(n,''),'b':DATE};ba.append(b);byn[n]=b;nb+=1
print('banned new',nb,'re-banned',rb)
# repeat offenders
ro=json.load(open(R+'repeat-offenders.json'))
today=collections.defaultdict(int)
for a in new:
    if a['v']: today[a['v']]+=1
for r in ro:
    rows=[a for a in ads if a['v']==r['v']]
    per=collections.defaultdict(set)
    for a in rows: per[a['a']].update(x.strip() for x in a['g'].split(';') if x.strip())
    cats=collections.Counter(x.strip() for a in rows for x in a['g'].split(';') if x.strip())
    old=(r['n'],r['b'],r['d'])
    r['n']=len({a['a'] for a in rows});r['b']=len(rows);r['d']=len({a['d'] for a in rows})
    r['cu']=len(cats);r['cm']=len({frozenset(s) for s in per.values()})
    if today.get(r['v']): r['l']=ISO
    if old!=(r['n'],r['b'],r['d']): print(' RO',r['v'],old,'->',(r['n'],r['b'],r['d']),'today',today.get(r['v'],0))
# candidates
names={r['v'] for r in ro}
cand=collections.defaultdict(lambda:[0,set(),set()])
for a in new:
    v=a['v']
    if v and v not in names: c=cand[v];c[0]+=1;c[1].add(a['a']);c[2].add(a['d'])
print('candidates (today, not RO):')
for v,c in sorted(cand.items(),key=lambda x:-x[1][0]):
    if c[0]>=2: allrows=[a for a in ads if a['v']==v];print('  ',v,'today',c[0],'accts',len(c[1]),'doms',len(c[2]),'| all-time ads',len(allrows),'accts',len({a['a'] for a in allrows}))
if '--write' in sys.argv:
    json.dump(ads,open(R+'blocked-ads.json','w'),ensure_ascii=False,separators=(",",":"))
    json.dump(ba,open(R+'banned-accounts.json','w'),ensure_ascii=False,separators=(",",":"))
    json.dump(ro,open(R+'repeat-offenders.json','w'),ensure_ascii=False,separators=(",",":"))
    print('written')
