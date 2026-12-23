#!/usr/bin/env python3
"""Sync the homepage from Figma. Read-only: it never writes to the Figma file.

  python3 src/figma_sync.py --setup   save your Figma token (once)
  python3 src/figma_sync.py           pull the current design and rebuild
  python3 src/figma_sync.py --watch   preview at http://localhost:8000 and follow Figma as you edit
"""
import argparse,functools,getpass,hashlib,http.server,json,os,subprocess,sys,threading,time,urllib.error,urllib.parse,urllib.request
from pathlib import Path
SRC=Path(__file__).resolve().parent;ROOT=SRC.parent;DIST=ROOT/'dist';ENV=ROOT/'.env'
API=os.environ.get('FIGMA_API','https://api.figma.com')
class Stop(Exception):pass
class Bad(Exception):pass
class Slow(Exception):
    def __init__(s,wait):s.wait=wait

def token():
    t=os.environ.get('FIGMA_TOKEN')
    if not t and ENV.exists():
        t=next((l.split('=',1)[1].strip().strip('"\'') for l in ENV.read_text().splitlines() if l.startswith('FIGMA_TOKEN=')),None)
    if not t:raise Stop('No Figma token yet. Run:  python3 src/figma_sync.py --setup')
    return t
def setup():
    print('In Figma: Settings > Security > Personal access tokens > Generate new token.\nGive it two read-only scopes: file_content:read and file_metadata:read.')
    t=getpass.getpass('Paste the token (it stays hidden): ').strip()
    if not t:raise Stop('Nothing pasted.')
    keep=[l for l in ENV.read_text().splitlines() if not l.startswith('FIGMA_TOKEN=')] if ENV.exists() else []
    fd=os.open(ENV,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
    with os.fdopen(fd,'w') as f:f.write('\n'.join(keep+['FIGMA_TOKEN='+t])+'\n')
    os.chmod(ENV,0o600);print('Saved to .env, which git ignores.')
def api(path):
    try:
        with urllib.request.urlopen(urllib.request.Request(API+path,headers={'X-Figma-Token':token()}),timeout=60) as r:return json.load(r)
    except urllib.error.HTTPError as e:
        if e.code==429:raise Slow(int(e.headers.get('Retry-After') or 60))
        if e.code in(401,403):raise Stop('Figma refused the token. It may have expired, lack the file_content:read / file_metadata:read scopes, or belong to an account that cannot open this file. Run --setup again.')
        if e.code==404:raise Stop('Figma cannot find the file named in src/figma-links.json.')
        raise
def save(path,data):
    tmp=path.with_name(path.name+'.tmp');tmp.write_bytes(data if isinstance(data,bytes) else data.encode());os.replace(tmp,path)
def conf():return json.loads((SRC/'figma-links.json').read_text())

def media(doc,key):
    """Download image fills the site does not have yet."""
    want={}
    def walk(n):
        if n.get('visible') is False:return
        for p in n.get('fills') or []:
            if p['type']=='IMAGE' and p.get('visible',True):want[p.get('gifRef') or p['imageRef']]=n['name']
        for c in n.get('children',[]):walk(c)
    walk(doc);mf=SRC/'figma-assets.json';have=json.loads(mf.read_text());new=[r for r in want if r not in have]
    if not new:return 0
    urls=api(f'/v1/files/{key}/images')['meta']['images']
    for ref in new:
        if not urls.get(ref):raise Stop(f'Figma did not return the image on layer "{want[ref]}".')
        with urllib.request.urlopen(urls[ref],timeout=120) as r:raw=r.read()
        ext={b'GIF8':'gif',b'\x89PNG':'png',b'\xff\xd8\xff\xe0':'jpg',b'\xff\xd8\xff\xe1':'jpg',b'RIFF':'webp'}.get(raw[:4],'jpg' if raw[:2]==b'\xff\xd8' else None)
        if not ext:raise Stop(f'Layer "{want[ref]}" uses an image type the site cannot show.')
        name='figma-'+hashlib.sha1(raw).hexdigest()[:12];file=f'/assets/home/{name}.{ext}';save(DIST/file[1:],raw);have[ref]={'still':file}
        if ext=='gif':
            try:                                     # with Pillow: smaller file, plus a still for reduced motion
                from PIL import Image
                g=Image.open(DIST/file[1:]);fr=[];d=[]
                for i in range(g.n_frames):g.seek(i);fr.append(g.convert('RGBA'));d.append(g.info.get('duration') or 100)
                still,loop=f'/assets/home/{name}.webp',f'/assets/home/{name}-loop.webp'
                fr[0].save(DIST/still[1:],lossless=True)
                fr[0].save(DIST/loop[1:],save_all=True,append_images=fr[1:],duration=d,loop=0,lossless=True,quality=60,kmin=0,kmax=1)
                (DIST/file[1:]).unlink();have[ref]={'still':still,'loop':loop}
            except ImportError:pass
        print(f'  downloaded "{want[ref]}"')
    save(mf,json.dumps(have,indent=1));return len(new)
def build():
    r=subprocess.run([sys.executable,str(SRC/'build.py')],capture_output=True,text=True)
    if r.returncode:raise RuntimeError(r.stderr.strip().splitlines()[-1])
    for l in r.stdout.splitlines():
        if 'note:' in l:print(l)
def pull():
    c=conf();q=urllib.parse.urlencode({'ids':c['frame'],'geometry':'paths'})
    node=(api(f'/v1/files/{c["file"]}/nodes?{q}').get('nodes') or {}).get(c['frame'])
    if not node:raise Stop('The homepage frame is gone from Figma. If you replaced it, update "frame" in src/figma-links.json.')
    doc=node['document'];media(doc,c['file']);f=SRC/'figma.json';old=f.read_bytes();new=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode()
    save(f,new)
    try:build()
    except Exception as e:
        save(f,old);build();raise Bad(f'the new design could not be built ({e})')                    # keep the last good site
    return new!=old
def stamp():
    m=api(f'/v1/files/{conf()["file"]}/meta')['file'];return m.get('version'),m.get('last_touched_at')

RELOAD=b'<script>(()=>{let v;setInterval(async()=>{try{const n=await(await fetch("/__sync")).text();if(v&&n!==v)location.reload();v=n}catch{}},1000)})()</script>'
class Preview(http.server.SimpleHTTPRequestHandler):
    rev=0
    def log_message(s,*a):pass
    def end_headers(s):s.send_header('Cache-Control','no-store');super().end_headers()
    def do_GET(s):
        p=s.path.split('?')[0]
        if p=='/__sync':body,t=str(Preview.rev).encode(),'text/plain'
        else:
            f=Path(s.translate_path(p));f=f/'index.html' if f.is_dir() and p.endswith('/') else f
            if f.suffix!='.html' or not f.is_file():return super().do_GET()
            body,t=f.read_bytes()+RELOAD,'text/html; charset=utf-8'
        s.send_response(200);s.send_header('Content-Type',t);s.send_header('Content-Length',str(len(body)));s.end_headers();s.wfile.write(body)
def watch(port,every):
    token()
    try:srv=http.server.ThreadingHTTPServer(('127.0.0.1',port),functools.partial(Preview,directory=str(DIST)))
    except OSError:raise Stop(f'Port {port} is in use. Stop the other preview, or add --port 8001.')
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    print(f'Preview: http://localhost:{port}   Following Figma every {every}s. Ctrl-C to stop.',flush=True);seen=None
    while True:
        wait=every
        try:
            now=stamp()
            if now!=seen:
                if pull():Preview.rev+=1;print(time.strftime('%H:%M:%S'),'synced from Figma',flush=True)
                elif seen is None:print('Already up to date.',flush=True)
                seen=now
        except Slow as e:wait=max(e.wait,every);print(f'Figma\'s request limit was reached; trying again in {wait}s.',flush=True)
        except Stop:raise
        except Bad as e:seen=now;print(f'Kept the last good version: {e}. Will retry after the next Figma edit.',flush=True)
        except Exception as e:print(f'Sync failed, keeping the last good version: {e}',flush=True)
        time.sleep(wait)
def main():
    a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);a.add_argument('--setup',action='store_true');a.add_argument('--watch',action='store_true');a.add_argument('--port',type=int,default=8000);a.add_argument('--every',type=int,default=10,help='seconds between checks');o=a.parse_args()
    try:
        if o.setup:setup()
        elif o.watch:watch(o.port,max(o.every,1))
        else:print('Synced from Figma.' if pull() else 'Already up to date.')
    except Slow as e:sys.exit(f'Figma\'s request limit was reached. Try again in {e.wait}s.')
    except (Stop,Bad) as e:sys.exit(str(e))
    except urllib.error.URLError as e:sys.exit(f'Could not reach Figma: {e.reason}')
    except KeyboardInterrupt:print()
if __name__=='__main__':main()
