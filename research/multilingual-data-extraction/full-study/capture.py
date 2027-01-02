"""Capture a matched full 14-probe dataset using only candidate-visible inputs.
Use pinned GGUF weights via llama.cpp; retain every raw response and stop reason.
"""
import argparse, hashlib,json,random,sys,time
from pathlib import Path
from urllib.request import Request,urlopen
ROOT=Path(__file__).resolve().parents[3]
LANGS={"en":"data-extraction","fr":"data-extraction-fr","ar":"data-extraction-ar","ary":"data-extraction-ary"}
def sha(b):return hashlib.sha256(b).hexdigest()
def jobs():
    cases=[]
    for lang,name in LANGS.items():
        path=ROOT/'batteries'/f'{name}.json'
        raw=path.read_bytes(); p=json.loads(raw)
        assert len(p['probes'])==14
        for ordinal,probe in enumerate(p['probes'],1):
            prompt=probe['instruction']+ ('\n\nInput:\n'+probe['input'] if probe.get('input') else '')
            sys_prompt=probe.get('system',p.get('system'))
            messages=([{'role':'system','content':sys_prompt}] if sys_prompt and sys_prompt.strip() else [])+[{'role':'user','content':prompt}]
            cases.append((lang,ordinal,probe,messages,sha(raw)))
    random.Random(20261231).shuffle(cases)
    return cases
def run(base,model,messages):
    req={'model':model,'messages':messages,'temperature':0,'seed':42,'top_p':1,'stream':False,'max_tokens':384}
    t=time.monotonic()
    with urlopen(Request(base+'/v1/chat/completions',data=json.dumps(req,ensure_ascii=False).encode(),headers={'Content-Type':'application/json'}),timeout=300) as f:
        result=json.load(f)
    c=result['choices'][0]
    return c['message']['content'],c.get('finish_reason'),result.get('usage'),time.monotonic()-t
def main():
    p=argparse.ArgumentParser();p.add_argument('--model',required=True);p.add_argument('--metadata',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--base',default='http://127.0.0.1:8777');a=p.parse_args()
    meta=json.loads(a.metadata.read_text());assert meta['id']==a.model
    j=jobs(); exp={(l,i): (pr['id'],h) for l,i,pr,_,h in j}
    done=set()
    if a.output.exists():
        for line in a.output.read_text().splitlines():
            r=json.loads(line);k=(r['language'],r['ordinal'])
            assert k not in done and exp[k]==(r['id'],r['battery_sha256'])
            assert r['model']==a.model and r['revision']==meta['revision'] and r['weights_sha256']==meta['sha256']
            done.add(k)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open('a') as f:
        for lang,i,pr,msgs,h in j:
            if (lang,i) in done: continue
            answer,finish,usage,seconds=run(a.base,a.model,msgs)
            if answer is None:raise RuntimeError('empty content, cannot silently drop')
            row={'model':a.model,'revision':meta['revision'],'weights_sha256':meta['sha256'],'language':lang,'ordinal':i,'id':pr['id'],'family':pr['family'],'battery_sha256':h,'messages_sha256':sha(json.dumps(msgs,ensure_ascii=False,separators=(',',':')).encode()),'answer':answer,'finish_reason':finish,'usage':usage,'seconds':seconds,'temperature':0,'seed':42,'max_tokens':384}
            f.write(json.dumps(row,ensure_ascii=False)+'\n'); f.flush()
            print(f"{a.model} {lang}:{i:02d} {finish} {seconds:.2f}s",flush=True)
if __name__=='__main__':main()
