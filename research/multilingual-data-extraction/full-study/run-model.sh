#!/usr/bin/env bash
set -euo pipefail
ID=$1
DIR=$(cd "$(dirname "$0")" && pwd)
OUT=$2
TOOLS=$3
mkdir -p "$OUT/raw" "$OUT/models"
readarray -t fields < <(python - "$DIR/models.json" "$ID" <<'PY'
import json,sys
m=next(m for m in json.load(open(sys.argv[1])) if m['id']==sys.argv[2])
print(m['repo']);print(m['revision']);print(m['file'])
PY
)
repo=${fields[0]}; revision=${fields[1]}; file=${fields[2]}
weights=/tmp/serum-weight.gguf
rm -f "$weights"
curl -fL --retry 3 --connect-timeout 20 --max-time 1500 "https://huggingface.co/$repo/resolve/$revision/$file" -o "$weights"
export ID repo revision file weights
python - "$DIR/models.json" "$OUT/models/$ID.json" <<'PY'
import hashlib,json,os,sys
m=next(x for x in json.load(open(sys.argv[1])) if x['id']==os.environ['ID'])
with open(os.environ['weights'],'rb') as f: m['sha256']=hashlib.file_digest(f,'sha256').hexdigest()
m['bytes']=os.stat(os.environ['weights']).st_size
p=sys.argv[2]
if os.path.exists(p) and json.load(open(p))!=m:raise SystemExit('weights or provenance mismatch')
open(p,'w').write(json.dumps(m,indent=2)+'\n')
PY
server="$TOOLS/llama-b13849/llama-server"
"$server" -m "$weights" --alias "$ID" --port 8777 --host 127.0.0.1 -ngl "${LLAMA_GPU_LAYERS:-0}" -t "${LLAMA_THREADS:-4}" -tb "${LLAMA_THREADS:-4}" -np 1 -c 4096 --no-webui >"$OUT/$ID.server.log" 2>&1 &
pid=$!
trap 'kill "$pid" 2>/dev/null || true; wait "$pid" 2>/dev/null || true; rm -f "$weights"' EXIT
for i in $(seq 1 180); do 
  if curl -sf http://127.0.0.1:8777/health >/dev/null; then break; fi
  kill -0 "$pid" || { tail -50 "$OUT/$ID.server.log"; exit 1; }
  sleep 1
done
curl -fsS http://127.0.0.1:8777/health
python -u "$DIR/capture.py" --model "$ID" --metadata "$OUT/models/$ID.json" --output "$OUT/raw/$ID.jsonl"
