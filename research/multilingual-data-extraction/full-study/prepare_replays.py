"""Refuse incomplete or duplicate grids. Make exact Serum replay maps & controls."""
import argparse,json,hashlib
from pathlib import Path
from capture import jobs,LANGS,ROOT
def main():
 p=argparse.ArgumentParser();p.add_argument('evidence',type=Path);a=p.parse_args();out=a.evidence/'replay';out.mkdir(exist_ok=True)
 models=[m['id'] for m in json.loads(Path(__file__).with_name('models.json').read_text()) if m['role']=='candidate']
 expected={(l,n):(pr,h) for l,n,pr,_,h in jobs()}
 for m in models:
  raw=a.evidence/'raw'/f'{m}.jsonl'
  meta=json.loads((a.evidence/'models'/f'{m}.json').read_text())
  rows=[json.loads(line) for line in raw.read_text().splitlines()]
  keys=[(r['language'],r['ordinal']) for r in rows];assert set(keys)==set(expected) and len(keys)==len(expected),f'incomplete grid: {m}'
  for r,k in zip(rows,keys):
   pr,h=expected[k]
   assert (r['id'],r['battery_sha256'],r['model'],r['revision'],r['weights_sha256'])==(pr['id'],h,m,meta['revision'],meta['sha256'])
  for l in LANGS:
   d={r['id']:r['answer'] for r in rows if r['language']==l}
   (out/f'{l}-{m}.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
 # Positive gold and near-miss controls, same key fields across languages.
 # Wrong numeric fields are not harmless format variants.
 for l,slug in LANGS.items():
  b=json.loads((ROOT/'batteries'/f'{slug}.json').read_text())
  keep=[3,8,11,14];b['probes']=[b['probes'][n-1] for n in keep]
  positive={p['id']:p['expected_output'] for p in b['probes']}
  wrong=positive.copy()
  p3,p8,p11,p14=b['probes']
  obj=json.loads(positive[p3['id']]); obj['total']+=100; wrong[p3['id']]=json.dumps(obj,ensure_ascii=False)
  wrong[p8['id']]='2024-04-03'
  obj=json.loads(positive[p11['id']]);obj['account_number']='1111-111-111';wrong[p11['id']]=json.dumps(obj,ensure_ascii=False)
  wrong[p14['id']]=positive[p14['id']].replace('ocr_image','pdf_text_extract')
  assert all(positive[k]!=wrong[k] for k in positive)
  (out/f'{l}-controls-battery.json').write_text(json.dumps(b,ensure_ascii=False,indent=2)+'\n')
  for label,d in [('gold',positive),('near-miss',wrong)]:
   (out/f'{l}-{label}.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':main()
