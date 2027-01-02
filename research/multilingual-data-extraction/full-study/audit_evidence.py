"""Verify actual judge traffic against official CLI scorecards; export review worksheet."""
import argparse, collections, csv, json, re
from pathlib import Path
from capture import jobs, LANGS, sha
from analyze import MODEL_IDS

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('evidence',type=Path); args=ap.parse_args(); E=args.evidence
    spec={(l,p['id']):(n,p,msgs,h) for l,n,p,msgs,h in jobs()}
    model_specs=json.loads(Path(__file__).with_name('models.json').read_text())
    for m in model_specs:
        meta=json.loads((E/'models'/f"{m['id']}.json").read_text())
        assert all(meta[k]==v for k,v in m.items()) and re.fullmatch(r'[0-9a-f]{64}',meta['sha256']) and meta['bytes']>0
        if m['role']!='candidate': continue
        raw=[json.loads(x) for x in (E/'raw'/f"{m['id']}.jsonl").read_text().splitlines()]
        assert len(raw)==56 and len({(r['language'],r['id']) for r in raw})==56
        for r in raw:
            _,_,msgs,h=spec[r['language'],r['id']]
            assert r['battery_sha256']==h and r['revision']==meta['revision'] and r['weights_sha256']==meta['sha256']
            assert r['messages_sha256']==sha(json.dumps(msgs,ensure_ascii=False,separators=(',',':')).encode())
            assert r['temperature']==0 and r['seed']==42 and r['max_tokens']==384 and isinstance(r['answer'],str)
    worksheet=[]; counts={}
    for l in LANGS:
        rows=[json.loads(x) for x in (E/'scores'/f'{l}-judge-traffic.jsonl').read_text().splitlines()]
        assert len(rows)==64
        calls=collections.Counter()
        for row in rows:
            req=row['original_request']; fwd=row['forwarded_request']; res=row['response']
            assert row['http_status']==200 and req['messages']==fwd['messages'] and fwd['temperature']==0 and fwd['top_p']==1 and fwd['seed']==42 and fwd['max_tokens']==256
            assert res['model']=='phi4-mini-judge' and res['choices'][0]['finish_reason']=='stop'
            content=res['choices'][0]['message']['content'].strip()
            calls[(req['messages'][-1]['content'],content)]+=1
        counts[l]={'candidate_scores':0,'control_scores':0,'matched_judge_calls':len(rows)}
        for file,kind,labels in [('ranking','candidate_scores',set(MODEL_IDS)),('controls','control_scores',{'gold','near-miss'})]:
            cards=json.loads((E/'scores'/f'{l}-{file}.json').read_text())['ranking']
            assert {c['candidate'] for c in cards}==labels
            for c in cards:
                assert c['mode']=='replay' and c['judge']=='ollama/phi4-mini-judge' and not c['errors']
                expected=14 if kind=='candidate_scores' else 4
                assert len(c['probe_results'])==expected and len({p['probe_id'] for p in c['probe_results']})==expected
                for j in c['probe_results']:
                    n,p,_,_=spec[l,j['probe_id']]
                    assert j['error'] is None
                    prefix=f"Instruction:\n{p['instruction']}\n\nReference answer:\n{p['expected_output']}\n\nCandidate response:\n{j['response']}"
                    matches=[key for key,val in calls.items() if val and (key[0].startswith(prefix+'\n\nAdditional rubric / context:') or key[0]==prefix+'\n\nGrade the candidate now.') and key[1]==j['judge_reasoning'].strip()]
                    assert len(matches)==1,(l,c['candidate'],n,matches)
                    calls[matches[0]]-=1
                    found=re.search(r'Score:\s*(\d+(?:\.\d+)?)/10',matches[0][1],re.I)
                    assert found and float(found.group(1))==j['examiner_score'],(l,n,j['judge_reasoning'])
                    counts[l][kind]+=1
                    if kind=='candidate_scores':
                        worksheet.append(dict(language=l,ordinal=n,model=c['candidate'],instruction=p['instruction'],input=p.get('input',''),reference=p['expected_output'],candidate=j['response'],judge_score=j['examiner_score'],judge_reasoning=j['judge_reasoning'],human_score='',reviewer_notes=''))
        assert not any(calls.values())
    assert len(worksheet)==224
    with (E/'human-review-worksheet.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(worksheet[0])); w.writeheader(); w.writerows({k:("'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) else v) for k,v in r.items()} for r in worksheet)
    report={'status':'verified','languages':counts,'total_candidate_scores':224,'total_control_scores':32,'human_review':'not performed; blank worksheet generated'}
    (E/'evidence-audit.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__=='__main__': main()
