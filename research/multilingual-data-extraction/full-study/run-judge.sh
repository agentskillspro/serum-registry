#!/usr/bin/env bash
set -euo pipefail
LANGUAGE=$1
OUT=$2
TOOLS=$3
BIN=$4
DIR=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$DIR/../../.." && pwd)
ID=phi4-mini-judge
mkdir -p "$OUT/scores" "$OUT/models"
readarray -t fields < <(python - "$DIR/models.json" <<'PY'
import json,sys
m=next(m for m in json.load(open(sys.argv[1])) if m['role']=='judge')
print(m['repo']);print(m['revision']);print(m['file'])
PY
)
repo=${fields[0]}; revision=${fields[1]}; file=${fields[2]}
weights=/tmp/serum-judge-weight.gguf
rm -f "$weights"
curl -fL --retry 3 --connect-timeout 20 --max-time 1500 "https://huggingface.co/$repo/resolve/$revision/$file" -o "$weights"
export ID repo revision file weights
python - "$DIR/models.json" "$OUT/models/$ID.json" <<'PY'
import hashlib,json,os,sys
m=next(x for x in json.load(open(sys.argv[1])) if x['id']==os.environ['ID'])
with open(os.environ['weights'],'rb') as f:m['sha256']=hashlib.file_digest(f,'sha256').hexdigest()
m['bytes']=os.stat(os.environ['weights']).st_size
p=sys.argv[2]
if os.path.exists(p) and json.load(open(p))!=m: raise SystemExit('weights provenance changed')
open(p,'w').write(json.dumps(m,indent=2)+'\n')
PY
"$TOOLS/llama-b13849/llama-server" -m "$weights" --alias "$ID" --port 8777 --host 127.0.0.1 -ngl "${LLAMA_GPU_LAYERS:-0}" -t "${LLAMA_THREADS:-4}" -tb "${LLAMA_THREADS:-4}" -np 1 -c 4096 --no-webui >"$OUT/$ID-${LANGUAGE}.server.log" 2>&1 &
pid=$!
proxy=
trap '[[ -z "$proxy" ]] || kill "$proxy" 2>/dev/null || true; kill "$pid" 2>/dev/null || true; wait "$pid" 2>/dev/null || true; rm -f "$weights"' EXIT
for i in $(seq 1 180); do 
 if curl -sf http://127.0.0.1:8777/health >/dev/null; then break; fi
 kill -0 "$pid" || { tail -50 "$OUT/$ID-${LANGUAGE}.server.log"; exit 1; }
 sleep 1
done
curl -fsS http://127.0.0.1:8777/health
python -u "$DIR/judge_proxy.py" --model "$ID" --out "$OUT/scores/$LANGUAGE-judge-traffic.jsonl" >"$OUT/$ID-${LANGUAGE}.proxy.log" 2>&1 &
proxy=$!
for i in $(seq 1 20); do curl -sf http://127.0.0.1:8778/api/tags && break; sleep 1; done
export OLLAMA_API_BASE=http://127.0.0.1:8778 SERUM_HTTP_TIMEOUT_SECS=300 SERUM_MAX_RETRIES=0
case "$LANGUAGE" in en) slug=data-extraction;; fr|ar|ary) slug="data-extraction-$LANGUAGE";; *) exit 1;; esac
# Score actual candidate answers. CLI's replay mode consumes real recorded responses.
args=(); for m in gemma3-1b qwen2.5-3b llama3.2-3b ministral3-3b; do args+=(--responses "$m=$OUT/replay/$LANGUAGE-$m.json");done
"$BIN" compare "$ROOT/batteries/$slug.json" "${args[@]}" --judge "ollama/$ID" -j 1 --json --dry-run >"$OUT/scores/$LANGUAGE-plan.json"
"$BIN" compare "$ROOT/batteries/$slug.json" "${args[@]}" --judge "ollama/$ID" -j 1 --json --out "$OUT/scores/$LANGUAGE-ranking.json"
"$BIN" compare "$OUT/replay/$LANGUAGE-controls-battery.json" --responses "gold=$OUT/replay/$LANGUAGE-gold.json" --responses "near-miss=$OUT/replay/$LANGUAGE-near-miss.json" --judge "ollama/$ID" -j 1 --json --out "$OUT/scores/$LANGUAGE-controls.json"
