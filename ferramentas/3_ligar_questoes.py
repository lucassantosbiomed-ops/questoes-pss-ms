import json,re,collections,random,numpy as np
exec(open("2_similaridade.py").read().split("res={}")[0])
rg=lambda p,a,b:['%s-%02d'%(p,i) for i in range(a,b+1)]
# (regex on caderno) -> (resumo sections, notes sections, notes_required_strength)
RULES=[
 (r'^Constitucional 1 ',['dc-01'],rg('dca',1,2)),
 (r'^Constitucional 2 ',['dc-02'],rg('dca',3,16)),
 (r'^Constitucional 3 ',['dc-rem'],rg('dca',17,21)),
 (r'^Constitucional 4 ',['dc-05'],[]),
 (r'^Constitucional [56] ',['dc-06'],['dca-15']),
 (r'^Constitucional 7 ',['dc-07'],[]),
 (r'^Constitucional 8 ',['dc-03','dc-04'],rg('dca',22,30)),
 (r'^Constitucional 9 |^Adm Pública',['apf-01','apf-03'],rg('apfa',1,9)),
 (r'^Constitucional 10 ',['pp-05'],['susa-01']),
 (r'^Finanças 1 ',['fp-01','fp-02'],['fpa-12','fpa-11']),
 (r'^Finanças 2 ',['fp-03'],['fpa-04','fpa-05']),
 (r'^Finanças 3 ',['fp-04'],['fpa-01','fpa-02','fpa-03','fpa-06','fpa-07','fpa-08','fpa-09']),
 (r'^Finanças 4 ',['fp-ved'],['fpa-10','fpa-13']),
 (r'^Finanças [56] ',['fp-05'],['fpa-14','fpa-15']),
 (r'^Finanças 7 ',['fp-07'],['fpa-18','fpa-14','fpa-15']),
 (r'^Finanças 8 ',['fp-05'],['fpa-16','fpa-17','fpa-20','fpa-21']),
 (r'^Finanças 9 ',['fp-07'],['fpa-19','fpa-20','fpa-21']),
 (r'^Finanças 10 ',['fp-08'],['fpa-22','fpa-23']),
 (r'^Finanças 11 ',['fp-08'],rg('fpa',22,28)),
 (r'^Finanças 12 ',['fp-08'],[]),
 (r'^Administrativo [1-4] ',['apf-04','apf-05','apf-06'],rg('apfd',1,3)),
 (r'^Dir\. Administrativo ',[],[]),
 (r'^Políticas Públicas [1-4] ',rg('sus',1,6)+['pp-06'],[]),
 (r'^Políticas Públicas 5 ',['sus-07','pp-06'],[]),
 (r'^SUS 1 ',['sus-01','pp-05'],['susa-01']),
 (r'^SUS 2 ',['sus-01','sus-02','sus-03'],[]),
 (r'^SUS 3 ',['sus-04','sus-05'],[]),
 (r'^SUS 4 ',['sus-05','sus-06'],['ppa-02','ppa-07']),
 (r'^SUS 5 ',rg('sus',1,6),['susa-01']),
 (r'^SUS (6|9|10|11) ',['sus-07'],[]),
 (r'^SUS [78] ',['sus-08'],['ppa-02','ppa-07']),
 (r'^SUS 12 ',['sus-09','pp-07'],['ppa-02','ppa-07']),
]
J={k:j for j,k in enumerate(sids)}
out={};miss=collections.Counter();scores=[]
for i,q in enumerate(Q):
    rule=next((r for r in RULES if re.search(r[0],q['k'])),None)
    if not rule: miss[q['k']]+=1;continue
    _,rs,ans=rule
    if re.search(r'Servidores',q['a']+q['k']): rs=[]
    br=max(rs,key=lambda s:sim[i,J[s]]) if rs else None
    ba=max(ans,key=lambda s:sim[i,J[s]]) if ans else None
    sa=sim[i,J[ba]] if ba else 0
    # notes: required when the caderno's notes cover it fully (>=3 notes listed), else only if clearly related
    full=len(ans)>=3
    if ba and not (sa>=0.02 if full else (sa>=0.06 and (br is None or sa>=0.6*sim[i,J[br]]))): ba=None
    out[q['id']]=(br,ba);scores.append(sa)
print('sem regra',dict(miss))
print(collections.Counter(v[1] for v in out.values()).most_common(60))
json.dump(out,open('final.json','w'))
