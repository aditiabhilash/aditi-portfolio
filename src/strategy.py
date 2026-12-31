"""Add the Strategy section, which is not in Figma yet, to the homepage snapshot at build time.

The words, colours and card sizes are in src/strategy.json. Type sizes and offsets are copied from the
Product section, so they follow Figma. src/figma.json is never changed, so a sync cannot remove the
section. Once Figma has a frame called "strategy", that frame is used and this file does nothing.
"""
import copy,json,re
from pathlib import Path

def walk(n):
    yield n
    for c in n.get('children') or []:yield from walk(c)
def box(n):return n['absoluteBoundingBox']
def move(n,dx=0,dy=0):
    for c in walk(n):
        if c.get('absoluteBoundingBox'):box(c)['x']+=dx;box(c)['y']+=dy
def fill(h):return [{'type':'SOLID','color':{'r':int(h[1:3],16)/255,'g':int(h[3:5],16)/255,'b':int(h[5:7],16)/255,'a':1}}]
def frames(snap):return sorted((n for n in snap['children'] if n['type']=='FRAME'),key=lambda n:box(n)['y'])
def word(t):return re.sub(r'\W+$','',t).strip().lower()

def add(snap):
    d=json.loads((Path(__file__).resolve().parent/'strategy.json').read_text(encoding='utf-8'));name=d['title'].lower()
    if any(word(n['name'])==name for n in frames(snap)):return snap
    snap=copy.deepcopy(snap);secs=frames(snap);hero,product=secs[:2];o=box(product);top=o['y']+o['height']
    for n in secs[2:]: # everything after Product moves down and counts one higher
        move(n,dy=d['height'])
        for t in walk(n):
            if t['type']=='TEXT':t['characters']=re.sub(r'^\d\d(?=\s*/)',lambda m:'%02d'%(int(m[0])+1),t['characters'])
    # Patterns to copy: the label, the heading and the first card of Product.
    text=sorted((t for t in walk(product) if t['type']=='TEXT'),key=lambda t:(box(t)['y'],box(t)['x']))
    label=next(t for t in text if re.match(r'\d\d\s*/',t['characters']));big=max(text,key=lambda t:t['style']['fontSize'])
    field=min((n for n in product['children'] if n['type']=='RECTANGLE' and box(n)['width']>120),key=lambda n:box(n)['x']);f=box(field);foot=f['y']+f['height']
    under=[t for t in text if f['x']-20<=box(t)['x']<=f['x']+f['width'] and box(t)['y']>=foot]
    arrow=next(t for t in under if t['characters']=='↗');words=[t for t in under if t is not arrow];kids=[]
    def put(src,x,y,colour,chars=None,w=None,h=None):
        n=copy.deepcopy(src);n['id']=f'strategy:{len(kids)+1}';n['fills']=fill(colour);b=box(n)
        if chars:b['width']*=len(chars)/len(n['characters']);n['characters']=n['name']=chars
        if w:b['width'],b['height']=w,h
        b['x'],b['y']=o['x']+x,top+y;kids.append(n);return n
    put(label,box(label)['x']-o['x'],box(label)['y']-o['y'],d['secondary'],'02 / '+d['title'])
    t=put(big,box(big)['x']-o['x'],box(big)['y']-o['y'],d['heading'],d['title']+'.')
    t['characterStyleOverrides']=[0]*len(d['title'])+[1];t['styleOverrideTable']={'1':{'fills':fill(d['period'])}}
    for c in d['cards']:
        x,y,w,h=c['box'];under=lambda t:y+h+box(t)['y']-foot
        put(field,x,y,c['background'],w=w,h=h)['wire']={'form':c['title'],'color':c['wireframe']}
        t=put(words[0],x,under(words[0]),d['label'],c['title']+' - '+c['status'])
        t['characterStyleOverrides']=[0]*len(c['title'])+[1]*(len(c['status'])+3);t['styleOverrideTable']={'1':{'fontWeight':400,'fills':fill(d['secondary'])}}
        put(arrow,x+w-box(arrow)['width'],under(arrow),d['label'])
        put(words[1],x,under(words[1]),d['secondary'],c['subtitle'])
    snap['children'].append({'id':'strategy:0','name':name,'type':'FRAME','fills':fill(d['background']),'children':kids,
      'absoluteBoundingBox':{'x':o['x'],'y':top,'width':o['width'],'height':d['height']}})
    # Navigation: the gaps and the right edge stay, and Product moves left to make room.
    nav=[t for t in hero['children'] if t['type']=='TEXT'];first=next(t for t in nav if word(t['characters'])==word(product['name']))
    line=sorted((t for t in nav if abs(box(t)['y']-box(first)['y'])<2),key=lambda t:box(t)['x']);after=line[line.index(first)+1]
    gap=box(after)['x']-box(first)['x']-box(first)['width'];new=copy.deepcopy(first);new['id']='strategy:nav'
    new['characters']=new['name']=d['title'].upper();box(new)['width']=d['nav_width'];box(new)['x']=box(after)['x']-gap-d['nav_width']
    for t in line[:line.index(first)+1]:move(t,dx=-gap-d['nav_width'])
    hero['children'].append(new);return snap
