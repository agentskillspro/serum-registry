"""Recompute and audit Serum's reported AQ, matched ordinal contrasts and controls.

No inference. Fails on missing, duplicate or errored grades, never silently
drops tasks or models. Bootstrap units are matched probe ordinals, not responses;
intervals describe sensitivity to the observed probe set rather than a population.
"""
import argparse,csv,itertools,json,math,random,statistics,sys
from collections import defaultdict
from pathlib import Path
from capture import LANGS,jobs
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from run import score
MODEL_IDS=[m['id'] for m in json.loads(Path(__file__).with_name('models.json').read_text()) if m['role']=='candidate']
ORDINALS=tuple(range(1,15))
OBJECTIVE=(3,5,6,7,8,11,12)
def ranks(a):
    ordered=sorted(range(len(a)),key=lambda i:a[i])
    r=[0.]*len(a)
    for _,ii in itertools.groupby(ordered,key=lambda i:a[i]):
        inds=list(ii); spots=[ordered.index(i)+1 for i in inds]
        for i in inds:r[i]=statistics.mean(spots)
    return r
def spearman(a,b):
    x,y=ranks(a),ranks(b);mx,my=statistics.mean(x),statistics.mean(y)
    sx=sum((i-mx)**2 for i in x);sy=sum((i-my)**2 for i in y)
    return sum((i-mx)*(j-my) for i,j in zip(x,y))/math.sqrt(sx*sy) if sx and sy else None
def direction(a,b):
    return 0 if math.isclose(a,b,abs_tol=1e-10) else (1 if a>b else -1)
def compare(a,b):
    pairs=list(itertools.combinations(range(len(a)),2))
    cases=[(direction(a[i],a[j]),direction(b[i],b[j])) for i,j in pairs]
    return {'spearman':spearman(a,b),'reversals':sum(x*y==-1 for x,y in cases),'tied_pairs_either':sum(x==0 or y==0 for x,y in cases),'pairs':len(pairs)}
def percentile(x,p):
    a=sorted(x);pos=(len(a)-1)*p;j=int(pos)
    return a[j]+(pos-j)*(a[min(j+1,len(a)-1)]-a[j])
def bootstrap(delta):
    r=random.Random(20261231);n=len(delta)
    draws=[statistics.mean(r.choices(delta,k=n)) for _ in range(10000)]
    return [percentile(draws,.025),percentile(draws,.975)]
def main():
    p=argparse.ArgumentParser();p.add_argument('evidence',type=Path);a=p.parse_args();E=a.evidence
    spec={(l,n):(p,h) for l,n,p,_,h in jobs()}
    raw={}; records=[]
    for m in MODEL_IDS:
        rows=[json.loads(i) for i in (E/'raw'/f'{m}.jsonl').read_text().splitlines()]
        keys=[(r['language'],r['ordinal']) for r in rows]
        assert len(keys)==len(spec)==len(set(keys)) and set(keys)==set(spec),m
        for r in rows:
            key=(m,r['language'],r['ordinal']);pr,h=spec[key[1:]]
            assert r['id']==pr['id'] and r['battery_sha256']==h
            raw[key]=r
    for l in LANGS:
        report=json.loads((E/'scores'/f'{l}-ranking.json').read_text())
        cards=report['ranking']; assert len(cards)==len(MODEL_IDS) and {c['candidate'] for c in cards}==set(MODEL_IDS)
        for c in cards:
            m=c['candidate']; assert c['mode']=='replay' and c['judge']=='ollama/phi4-mini-judge' and not c['errors'],(l,m,c['errors'])
            probes=c['probe_results'];assert len(probes)==14 and {x['probe_id'] for x in probes}=={spec[(l,i)][0]['id'] for i in ORDINALS}
            byid={x['probe_id']:x for x in probes}; values=[]
            for i in ORDINALS:
                pr,_=spec[(l,i)];j=byid[pr['id']];r=raw[(m,l,i)]
                assert j['response']==r['answer'] and j['error'] is None and 0<=j['examiner_score']<=10
                aq=40*j['literal_recall']+6*j['examiner_score'];values.append(aq)
                s=score(i,r['answer'],pr['expected_output']) if i in OBJECTIVE else {'strict':None,'fence_tolerant':None}
                records.append(dict(model=m,language=l,ordinal=i,family=pr['family'],aq=aq,
                                    literal=100*j['literal_recall'],judge=10*j['examiner_score'],
                                    strict=s['strict'],fence_tolerant=s['fence_tolerant'],
                                    length_stop=r['finish_reason']=='length'))
            assert abs(statistics.mean(values)-c['aq'])<1e-7,(l,m,statistics.mean(values),c['aq'])
    by={(r['model'],r['language'],r['ordinal']):r for r in records}
    result={'count':len(records),'scorecards':{},'rank_stability':{},'paired_probe_sensitivity':{},'families':{},'controls':{}}
    for l in LANGS:
        result['scorecards'][l]={}
        for m in MODEL_IDS:
            data=[by[(m,l,i)] for i in ORDINALS]
            result['scorecards'][l][m]={field:statistics.mean(r[field] for r in data) for field in ('aq','literal','judge')}
            for field in ['strict','fence_tolerant']:
                result['scorecards'][l][m][field]=sum(by[m,l,i][field] for i in OBJECTIVE)
            result['scorecards'][l][m]['aq_excluding_receipt04']=statistics.mean(by[m,l,i]['aq'] for i in ORDINALS if i!=4)
            result['scorecards'][l][m]['length_stops']=sum(r['length_stop'] for r in data)
            if l!='en':
                delta=[by[m,l,i]['aq']-by[m,'en',i]['aq'] for i in ORDINALS]
                result['paired_probe_sensitivity'][f'{m}:{l}']={'mean':statistics.mean(delta),'percentile_interval':bootstrap(delta)}
        result['families'][l]={}
        for fam in sorted({r['family'] for r in records}):
            indices=[i for i in ORDINALS if spec[l,i][0]['family']==fam]
            result['families'][l][fam]={'n_ordinals':len(indices),'mean_aq':statistics.mean(by[m,l,i]['aq'] for i in indices for m in MODEL_IDS),'mean_judge':statistics.mean(by[m,l,i]['judge'] for i in indices for m in MODEL_IDS)}
        if l!='en':
            result['rank_stability'][l]={}
            for field in ['aq','judge','strict','fence_tolerant','aq_excluding_receipt04']:
                en=[result['scorecards']['en'][m][field] for m in MODEL_IDS];other=[result['scorecards'][l][m][field] for m in MODEL_IDS]
                result['rank_stability'][l][field]=compare(en,other)
        ctrl=json.loads((E/'scores'/f'{l}-controls.json').read_text())['ranking']; cs={c['candidate']:c for c in ctrl}
        assert set(cs)=={'gold','near-miss'}
        pg={k:{p['probe_id']:p['examiner_score'] for p in c['probe_results']} for k,c in cs.items()}
        assert all(len(v)==4 and all(x is not None for x in v.values()) for v in pg.values())
        result['controls'][l]={'gold_mean':statistics.mean(pg['gold'].values()),'near_miss_mean':statistics.mean(pg['near-miss'].values()),'gold_strictly_higher':sum(pg['gold'][i]>pg['near-miss'][i] for i in pg['gold']),'per_probe':pg}
    objective=[r for r in records if r['ordinal'] in OBJECTIVE]
    result['grading_disagreement']={
        'objective_cases':len(objective),
        'strict_pass':sum(r['strict'] for r in objective),
        'fence_tolerant_pass':sum(r['fence_tolerant'] for r in objective),
        'fence_tolerant_fail':sum(not r['fence_tolerant'] for r in objective),
        'fence_tolerant_fail_with_judge_at_least_8':sum(not r['fence_tolerant'] and r['judge']>=80 for r in objective),
        'candidate_length_stops':sum(r['length_stop'] for r in records),
        'per_language':{l:{'n':sum(r['language']==l for r in objective),
                           'fence_tolerant_fail_with_judge_at_least_8':sum(r['language']==l and not r['fence_tolerant'] and r['judge']>=80 for r in objective)}
                        for l in LANGS}}
    (E/'analysis.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    with (E/'per-probe.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
