import json,re,subprocess,unicodedata
ROOT='/home/claude/questoes-pss-ms/'
R=json.load(open(ROOT+'resumos.json'))
def pg(pdf,p): return subprocess.run(['pdftotext','-f',str(p),'-l',str(p),'-layout',ROOT+pdf,'-'],capture_output=True,text=True).stdout
def nrm(s): return unicodedata.normalize('NFD',s).encode('ascii','ignore').decode().lower()
def head_pos(text,title):
    # title like "02 · Lei 8.080: princípios..." -> search number + first words
    m=re.match(r'^(\d{2})(?: e \d{2})? · (.*)$',title)
    words=[w for w in re.findall(r'\w+',nrm(m.group(2) if m else title)) if len(w)>3][:2]
    num=m.group(1) if m else None
    T=nrm(text)
    for line in re.finditer(r'[^\n]+',T):
        L=line.group(0)
        if num and re.match(r'\s*'+num+r'\b',L) and all(w in L for w in words[:1]): return line.start()
    return None
out={}
for r in R:
    kind='anot' if r['id'].endswith('a') and r['id']!='dca' or r['id'] in('dca','susa','apfa','ppa') else 'resumo'
    pages={}
    secs=[(s,[int(x) for x in re.findall(r'p(\d+)\.webp',s['h'])]) for s in r['s']]
    for s,ps in secs:
        for p in ps:
            if p not in pages: pages[p]=pg(r['pdf'],p)
    for i,(s,ps) in enumerate(secs):
        if re.search(r'intro|revis|teste',s['id']+nrm(s['t'])) and kind=='resumo' and re.search(r'intro|Revisão rápida|Teste rápido|Apresentação',s['t']+s['id']): continue
        txt=''
        for j,p in enumerate(ps):
            t=pages[p]
            if j==0 and i>0 and p in secs[i-1][1]:
                h=head_pos(t,s['t']);t=t[h:] if h is not None else t
            if j==len(ps)-1 and i+1<len(secs) and p in secs[i+1][1]:
                h=head_pos(t,secs[i+1][0]['t'])
                if h is not None and h>50: t=t[:h]
            txt+='\n'+t
        out[s['id']]=dict(rid=r['id'],d=r['d'],t=s['t'],kind=kind,text=txt)
json.dump(out,open('sec.json','w'),ensure_ascii=False)
for k,v in out.items(): print(k,v['kind'],len(v['text']),v['t'][:50])
