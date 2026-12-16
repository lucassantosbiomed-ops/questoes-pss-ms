import json,re,unicodedata,collections,numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
ROOT='/home/claude/questoes-pss-ms/'
S=json.load(open('sec.json'));Q=json.load(open(ROOT+'questoes.json'))
def nrm(s): return unicodedata.normalize('NFD',s).encode('ascii','ignore').decode().lower()
def arts(s):
    out=[]
    for m in re.finditer(r'\barts?\.?\s*(\d+)(?:\s*(?:a|ao|e|-)\s*(\d+))?',s):
        a=int(m.group(1));b=int(m.group(2)) if m.group(2) else a
        if 0<b-a<=12: out+= ['art%d'%k for k in range(a,b+1)]
        else: out.append('art%d'%a)
    return out
def prep(s):
    s=nrm(re.sub(r'[*~>\[\]]',' ',s));return s+' '+' '.join(arts(s)*2)
GRP={'dc':{'dc','apf','sus','pp'},'apf':{'apf','dc'},'sus':{'sus','pp'},'fp':{'fp'},'pp':{'pp','sus'},'da':{'apf','dc'},'lp':set(),'rl':set()}
sids=list(S);stext=[prep(S[k]['t']+' '+S[k]['t']+' '+S[k]['text']) for k in sids]
def qtext(q): 
    corr=q['o'][q['c']]
    return prep(' '.join([q['k'],q['a'],q['a'],q['e'],corr,q['x']]))
vec=TfidfVectorizer(token_pattern=r'(?u)\b\w\w+\b',sublinear_tf=True,min_df=1,max_df=0.6,ngram_range=(1,2))
X=vec.fit_transform(stext+[qtext(q) for q in Q])
Sx=X[:len(sids)];Qx=X[len(sids):]
sim=(Qx@Sx.T).toarray()
res={}
for i,q in enumerate(Q):
    ok=[j for j,k in enumerate(sids) if S[k]['d'] in GRP[q['d']]]
    best={'resumo':(None,0),'anot':(None,0)}
    for j in ok:
        kd=S[sids[j]]['kind']
        if sim[i,j]>best[kd][1]: best[kd]=(sids[j],float(sim[i,j]))
    res[q['id']]=best
json.dump(res,open('match.json','w'))
# stats
r1=collections.Counter(v['resumo'][0] for v in res.values());a1=collections.Counter(v['anot'][0] for v in res.values())
print(r1.most_common(50));print(a1.most_common(50))
sc=np.array([v['resumo'][1] for v in res.values()]);sa=np.array([v['anot'][1] for v in res.values()])
print(np.percentile(sc,[5,25,50,75]),np.percentile(sa,[5,25,50,75]))
# agreement with existing r
ag=sum(1 for q in Q if q.get('r') and res[q['id']]['resumo'][0]==q['r']);print('agree',ag,sum(1 for q in Q if q.get('r')))
