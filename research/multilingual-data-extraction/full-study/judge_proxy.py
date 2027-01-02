"""Loopback-only Ollama compatibility wrapper for the pinned local llama.cpp judge.

Serum uses /api/tags for readiness and /v1/chat/completions for actual judging.
The latter is transparently forwarded to llama.cpp with recorded sampling controls.
The request and response bodies are saved, including any failure, for audit.
"""
import argparse,json,time,threading
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from pathlib import Path
P=argparse.ArgumentParser(); P.add_argument('--model',required=True);P.add_argument('--out',type=Path,required=True);P.add_argument('--port',type=int,default=8778);P.add_argument('--upstream',default='http://127.0.0.1:8777');A=P.parse_args()
LOCK=threading.Lock()
class Handler(BaseHTTPRequestHandler):
    def respond(self,status,body):
        data=json.dumps(body,ensure_ascii=False).encode()
        self.send_response(status);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
    def do_GET(self):
        if self.path=='/api/tags':
            self.respond(200,{'models':[{'name':A.model}]});return
        self.respond(404,{'error':'unrecognized endpoint'})
    def do_POST(self):
        if self.path!='/v1/chat/completions':self.respond(404,{'error':'unrecognized endpoint'});return
        original=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        if original['model']!=A.model:self.respond(400,{'error':'judge model mismatch'});return
        req={**original,'temperature':0,'top_p':1,'seed':42,'max_tokens':256,'stream':False}
        t=time.monotonic()
        try:
            with urlopen(Request(A.upstream+'/v1/chat/completions',data=json.dumps(req).encode(),headers={'Content-Type':'application/json'}),timeout=290) as f:
                body=json.load(f);status=f.status
        except HTTPError as e:
            status=e.code;body={'error':e.read().decode(errors='replace')}
        except Exception as e:
            status=502;body={'error':repr(e)}
        with LOCK,A.out.open('a') as f:
            f.write(json.dumps({'original_request':original,'forwarded_request':req,'response':body,'http_status':status,'seconds':time.monotonic()-t},ensure_ascii=False)+'\n')
        self.respond(status,body)
ThreadingHTTPServer(('127.0.0.1',A.port),Handler).serve_forever()
