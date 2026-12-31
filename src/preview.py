"""Local preview at http://127.0.0.1:8001. Run: python3 src/preview.py [port]

Serves dist/ as it will be published. If references/album-covers/ exists on this computer, its pictures are shown on
/side-quests/ while previewing. They are read from there on request and are never copied into dist/, so the published
page keeps its plain sleeves until a cover is deliberately added to dist/assets/side-quests/albums/.
"""
import json,re,sys
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent;COVERS=ROOT/'references/album-covers';TYPES={'.jpg':'image/jpeg','.jpeg':'image/jpeg','.png':'image/png','.webp':'image/webp'}

def covers():
    files=[f for f in sorted(COVERS.glob('*')) if f.suffix.lower() in TYPES] if COVERS.is_dir() else []
    ids=[a['id'] for a in json.loads((ROOT/'src/side-quests.json').read_text(encoding='utf-8'))['albums']]
    return {i:f for i in ids for f in files if i in f.stem}

class Preview(SimpleHTTPRequestHandler):
    def do_GET(self):
        path=self.path.split('?')[0]
        if path in('/side-quests/','/side-quests/index.html'):
            page=(ROOT/'dist/side-quests/index.html').read_text(encoding='utf-8')
            for i in covers():
                page=re.sub(rf'(<a class="sleeve[^>]*data-id="{i}"[^>]*>).*?</a>',rf'\1<img src="/private-covers/{i}" alt=""></a>',page)
            return self.reply(page.encode(),'text/html; charset=utf-8')
        if path.startswith('/private-covers/'):
            f=covers().get(path.rsplit('/',1)[1])
            return self.reply(f.read_bytes(),TYPES[f.suffix.lower()]) if f else self.send_error(404)
        super().do_GET()
    def reply(self,body,kind):
        self.send_response(200);self.send_header('Content-Type',kind);self.send_header('Content-Length',str(len(body)));self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(body)
    def log_message(self,*a):pass

if __name__=='__main__':
    port=int(sys.argv[1]) if len(sys.argv)>1 else 8001
    print(f'Preview: http://127.0.0.1:{port} ({len(covers())} private covers)',flush=True)
    ThreadingHTTPServer(('127.0.0.1',port),partial(Preview,directory=str(ROOT/'dist'))).serve_forever()
