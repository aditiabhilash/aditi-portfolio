"""Turn the Figma homepage snapshot (src/figma.json) into HTML and CSS.

Nothing about the design is written here. Every position, size, colour, font value and word comes
from Figma. This file only decides what each layer *is*: a nav link, a card, a heading, and so on.
Layers it does not recognise are still drawn, at their Figma position.
"""
import cmath,copy,json,math,re
import lowercase,strategy
from html import escape
from pathlib import Path
SRC=Path(__file__).resolve().parent
ARROWS='↗↓↑→←↘↙↖'
MARGIN=56 # every section's outer edges line up here, whatever small offsets the design has
HEADING=.9 # section headings are set a little smaller than in Figma; home.css does the same on phones
BEARING={'p':.055,'s':.0309,'e':.0341,'r':.055,'a':.0295,'c':.0341} # blank space left of each heading's first letter (Inter 800, in em)
esc=lambda s:escape(str(s),quote=True)
num=lambda v:('%.3f'%v).rstrip('0').rstrip('.') if abs(v)>5e-4 else '0'

def paint(n,key='fills'):
    for p in reversed(n.get(key) or []):
        if p.get('visible',True) and p['type']=='SOLID':
            c=p['color'];a=c.get('a',1)*p.get('opacity',1);r,g,b=(round(c[k]*255) for k in 'rgb')
            return '#%02x%02x%02x'%(r,g,b) if a>.999 else f'rgba({r},{g},{b},{num(a)})'
def image(n):
    for p in reversed(n.get('fills') or []):
        if p.get('visible',True) and p['type']=='IMAGE':return p
class Box:
    def __init__(s,n,o,z):
        b=n['absoluteBoundingBox'];s.n=n;s.id=n['id'];s.z=z;s.type=n['type'];s.text=n.get('characters','')
        s.x=b['x']-o['x'];s.y=b['y']-o['y'];s.w=b['width'];s.h=b['height'];s.cx=s.x+s.w/2;s.cy=s.y+s.h/2
        s.size=n.get('style',{}).get('fontSize',0);s.pin=False;s.hold=None
    def has(s,o):return s.x-1<=o.cx<=s.x+s.w+1 and s.y-1<=o.cy<=s.y+s.h+1
    @property
    def arrow(s):return s.type=='TEXT' and s.text.strip() in ARROWS and bool(s.text.strip())
def go(h):
    """Arrows that can slide out and be replaced on hover."""
    return re.sub('([↗↓↑←→])',lambda m:f'<i class="go" aria-hidden="true"><b data-a="{m[1]}">{m[1]}</b></i>',h)
def key(t):return re.sub(r'[^a-z0-9]+','-',re.sub(f'[{ARROWS}]','',t).lower()).strip('-')

class Page:
    def __init__(s,snap,cfg,assets,contact,cases,interests,briefs):
        s.snap,s.cfg,s.assets,s.contact,s.cases,s.interests,s.briefs,s.roles=snap,cfg,assets,contact,cases,interests,briefs,[]
        s.css=[];s.desk=[];s.wires={};s.warn=[];s.unit='u'
    # ---- CSS for one layer
    def place(s,b,extra='',size=True,anchor=None,dx=0,dy=0):
        u=s.unit;U=f'var(--{u})';V='var(--v)' if u=='u' else U
        if u=='hu':
            a=anchor or ('left' if b.cx<360 else 'right' if b.cx>1250 else 'mid')
            if a=='left':pos=f'left:calc({num(b.x)}*var(--u))'
            elif a=='right':pos=f'right:calc({num(s.W-s.edge)}*var(--u) + {num(s.edge-b.x-b.w)}*{U})'
            else:pos=f'left:calc(50% + {num(b.x-s.W/2)}*{U})'
        elif b.pin:pos=f'right:calc({num(s.W-b.x-b.w)}*{U})'
        else:
            # Type and round things follow --v, the space across follows --u. "hold" is the part of a layer that keeps its
            # place across the page when the two differ: the right edge of an arrow, the middle of a wireframe.
            hold=b.hold*b.w if b.hold is not None else b.w if b.arrow or b.type=='ELLIPSE' else b.w/2 if b.type=='WIRE' else MARGIN-b.x if b.size>100 and b.x<MARGIN else 0
            pos=f'left:calc({num(b.x+dx+hold)}*{U}'+(f' - {num(hold)}*{V})' if hold>0 else f' + {num(-hold)}*{V})' if hold else ')')
        r=f'{pos};top:calc({num(b.y+dy)}*{V});z-index:{b.z};'
        if size:r+=f'width:calc({num(b.w)}*{V if b.type in("ELLIPSE","WIRE") else U});height:calc({num(b.h)}*{V});'
        s.desk.append(f'.home-body [data-n="{b.id}"]{{position:absolute;{r}{extra}}}')
    def font(s,b):
        t=b.n['style'];fs=t['fontSize']
        if t.get('fontFamily')!='Inter':s.warn.append(f'“{b.text[:30]}” uses the font {t.get("fontFamily")}; the site only ships Inter, so it will look different')
        s.css.append(f'.home-body [data-n="{b.id}"]{{color:{paint(b.n) or "transparent"};font-weight:{t["fontWeight"]};letter-spacing:{num(t.get("letterSpacing",0)/fs)}em'
          +(f';opacity:{num(b.n["opacity"])}' if b.n.get('opacity',1)<1 else '')+'}')
        wrap=t.get('textAutoResize')!='WIDTH_AND_HEIGHT';al=t.get('textAlignHorizontal','LEFT').lower()
        r=f'font-size:calc({num(fs)}*var(--{"v" if s.unit=="u" else s.unit}));line-height:{num(t["lineHeightPx"]/fs)};white-space:{"pre-wrap" if wrap else "pre"};'
        if wrap or al!='left':r+=f'width:calc({num(b.w)}*var(--{s.unit}));'
        # Figma ignores the tracking after a line's last letter; CSS counts it.
        if al in('center','right'):r+=f'text-align:{al};padding-right:{num(-t.get("letterSpacing",0)/fs)}em;'
        return r
    def words(s,b):
        """Characters with per-range colour and weight overrides."""
        ov=b.n.get('characterStyleOverrides') or [];tab=b.n.get('styleOverrideTable') or {};base=b.n['style'];out='';i=0;t=b.text
        while i<len(t):
            k=ov[i] if i<len(ov) else 0;j=i
            while j<len(t) and (ov[j] if j<len(ov) else 0)==k:j+=1
            o=tab.get(str(k),{}) if k else {};st=[]
            if o.get('fills'):st.append(f'color:{paint(o)}')
            if o.get('fontWeight',base['fontWeight'])!=base['fontWeight']:st.append(f'font-weight:{o["fontWeight"]}')
            if o.get('fontSize',base['fontSize'])!=base['fontSize']:st.append(f'font-size:{num(o["fontSize"]/base["fontSize"])}em')
            if o.get('italic'):st.append('font-style:italic')
            x=go(esc(t[i:j]));out+=f'<span style="{";".join(st)}">{x}</span>' if st else x;i=j
        return out
    def txt(s,b,tag='span',cls='',**k):
        s.place(b,s.font(b),size=False,**k)
        hid=' aria-hidden="true"' if b.arrow else '';l=(b.n['style'].get('hyperlink') or {}).get('url');w=s.words(b)
        if l and l.startswith('https://') and tag!='a':w=f'<a href="{esc(l)}" target="_blank" rel="noopener noreferrer">{w}</a>'
        return f'<{tag} class="{cls}" data-n="{b.id}"{hid}>{w}</{tag}>'
    def shape(s,b,cls='shape'):
        r=''
        if b.type=='LINE' or b.h==0 or b.w==0:
            t=b.n.get('strokeWeight',1);c=paint(b.n,'strokes')
            if not c:return ''
            v=b.w==0;s.place(b,f'top:calc({num(b.y)}*var(--{"v" if s.unit=="u" else s.unit}) - {num(t)}px);{"width" if v else "height"}:{num(t)}px;background:{c}')
            return f'<i class="{cls} rule" data-n="{b.id}"></i>'
        p=image(b.n)
        if b.type in('VECTOR','BOOLEAN_OPERATION','STAR','REGULAR_POLYGON'):
            g=''.join(f'<path d="{esc(q["path"])}" fill="{c}"/>' for k,c in(('fillGeometry',paint(b.n)),('strokeGeometry',paint(b.n,'strokes'))) if c for q in b.n.get(k) or [])
            s.place(b);sz=b.n.get('size') or {'x':b.w,'y':b.h}
            return f'<svg class="{cls}" data-n="{b.id}" viewBox="0 0 {num(sz["x"])} {num(sz["y"])}" preserveAspectRatio="none" aria-hidden="true" overflow="visible">{g}</svg>'
        if paint(b.n):r+=f'background:{paint(b.n)};'
        if paint(b.n,'strokes'):r+=f'border:{num(b.n.get("strokeWeight",1))}px solid {paint(b.n,"strokes")};'
        if b.type=='ELLIPSE':r+='border-radius:50%;'
        elif b.n.get('cornerRadius'):r+=f'border-radius:calc({num(b.n["cornerRadius"])}*var(--{s.unit}));'
        if b.n.get('opacity',1)<1:r+=f'opacity:{num(b.n["opacity"])};'
        if p:
            s.place(b,r+'object-fit:cover;');return f'<img class="{cls} pic" data-n="{b.id}" {s.src(p)} alt="" loading="lazy">'
        if not r:return ''
        s.place(b,r);return f'<i class="{cls}" data-n="{b.id}"></i>'
    def src(s,p):
        a=s.assets.get(p.get('gifRef') or '') or s.assets.get(p.get('imageRef') or '')
        if not a:s.warn.append(f'image {p.get("imageRef")} has not been downloaded');return 'src=""'
        return f'src="{a["still"]}"'+(f' data-loop="{a["loop"]}"' if a.get('loop') else '')
    # ---- groups of layers
    def leaves(s,sec):
        o=sec['absoluteBoundingBox'];out=[];z=[0]
        def walk(n,op):
            if n.get('visible') is False or not n.get('absoluteBoundingBox'):return
            z[0]+=1;kids=n.get('children') or [];b=Box(n,o,z[0])
            if b.y>=o['height'] or b.y+b.h<0 or b.x>=o['width'] or b.x+b.w<0:return     # parked outside the frame
            op*=n.get('opacity',1)
            if kids and (all(k['type']=='VECTOR' for k in kids) or sum(k['type']=='ELLIPSE' for k in kids)>5):b.type='WIRE'
            elif kids or n['type'] in('FRAME','GROUP','SECTION','COMPONENT','INSTANCE'):
                if n['type']!='GROUP' and kids and (paint(n) or paint(n,'strokes')):out.append(b)
                inside=[]
                for k in kids:
                    m=len(out);walk(k,op);inside+=out[m:]
                b.kids=inside
                if n['type']!='GROUP' and len([k for k in inside if k.type=='TEXT'])>2:s.rows.append(b)
                return
            if op<1:b.n=dict(n,opacity=op)
            if any((q.type,q.text,q.x,q.y)==(b.type,b.text,b.x,b.y) and b.text and paint(q.n)==paint(b.n) for q in out):return  # stacked duplicate
            out.append(b)
        s.rows=[]
        for n in sec.get('children',[]):walk(n,1)
        s.square(out);return out
    def square(s,L):
        """Line outer edges up on the page margin. Oversized headings keep their optical offset, so their letters line up."""
        rings=[(e,a) for e in L if e.type=='ELLIPSE' for a in L if a.arrow and e.has(a)];held={id(a) for _,a in rings}
        for b in L:
            x,w=b.x,b.w;end=s.W-MARGIN;big=b.size>100
            if id(b) in held:continue # moves with its circle, below
            if b.type=='LINE' and w>.8*s.W:b.x,b.w=MARGIN,end-MARGIN
            elif abs(x-MARGIN)<=10 and w<.8*s.W:b.x=48 if big else MARGIN
            elif abs(x+w-end)<=16 and not image(b.n) and (b.arrow or b.type=='ELLIPSE' or b.type=='TEXT' and b.n['style'].get('textAutoResize')=='WIDTH_AND_HEIGHT'):
                b.x=end-w;b.pin=b.type=='TEXT'
                for e,a in rings:
                    if e is b:a.x+=b.x-x;a.cx+=b.x-x
            b.cx+=b.x-x+(b.w-w)/2
    def button(s,L,cls,href,label):
        """A circle with an arrow in it."""
        for e in L:
            if e.type!='ELLIPSE':continue
            for a in L:
                if a.arrow and e.has(a):
                    L.remove(e);L.remove(a);t=e.n.get('strokeWeight',1);c=paint(e.n,'strokes') or paint(a.n);v='v' if s.unit=='u' else s.unit
                    s.css.append(f'.home-body .{cls}{{border:{num(t)}px solid {c};--ring:{c}}}');s.place(e);f=s.font(a)
                    s.desk.append(f'.home-body [data-n="{a.id}"]{{position:absolute;left:calc({num(a.x-e.x)}*var(--{v}) - {num(t)}px);top:calc({num(a.y-e.y)}*var(--{v}) - {num(t)}px);{f}}}')
                    return f'<a href="{href}" class="{cls}" data-n="{e.id}" aria-label="{label}"><span data-n="{a.id}" aria-hidden="true">{go(esc(a.text))}</span></a>'
        return ''
    def link(s,t):
        k=key(t);u=s.contact.get(k,'')
        return ('mailto:'+u if k=='email' else u) if u else ''
    def anchor(s,t,inner,cls='',data=''):
        u=s.link(t)
        if not u:return f'<span class="{cls} unavailable"{data} title="Profile link to be confirmed">{inner}</span>'
        return f'<a href="{esc(u)}" class="{cls}"{data}'+('' if u.startswith('mailto:') else ' target="_blank" rel="noopener noreferrer"')+f'>{inner}</a>'
    def wire(s,b,name,room=None):
        """room: a larger layer the curves may turn into while the cursor moves them."""
        d=wireframe(b,s.warn);op=b.n.get('opacity',1);r=room or b
        if d:d.update(alpha=op,w=r.w,h=r.h,frame=[round(v,2) for v in(b.x-r.x,b.y-r.y,b.w,b.h)]);s.wires[name]=d
        b=copy.copy(b);b.x,b.y,b.w,b.h,b.cx,b.cy=r.x,r.y,r.w,r.h,r.cx,r.cy;s.place(b,anchor='mid' if room else None);return f'<canvas class="wireframe" data-wireframe="{name}" data-n="{b.id}" aria-hidden="true"></canvas>'
    def rest(s,L):
        return ''.join(s.txt(b,'p','extra') if b.type=='TEXT' else '' if b.type=='WIRE' else s.shape(b,'shape extra') for b in L)
    # ---- sections
    def hero(s,sec,ids):
        s.unit='hu';L=s.leaves(sec);T=[b for b in L if b.type=='TEXT'];take=L.remove
        nav=[b for b in T if key(b.text) in ids];s.edge=max((b.x+b.w for b in nav),default=s.W)
        name=max(T,key=lambda b:b.size);twin=[b for b in T if b is not name and b.text==name.text]
        mask=next((b for b in L if b.n.get('isMask')),None);inner=twin[0] if twin else name
        if paint(name.n)!=paint(inner.n) and name.z>inner.z:name,inner=inner,name
        btn=s.button(L,'scroll-arrow','#'+next(iter(ids),'main'),'Scroll to '+next(iter(ids),'content').title())
        h='<nav aria-label="Main navigation">'
        nav.sort(key=lambda b:b.x);gap=min((b.x-a.x-a.w for a,b in zip(nav,nav[1:])),default=0) # a row with even gaps, whatever the words measure
        if nav:s.desk.append(f'.home-body .hero nav{{position:absolute;z-index:{nav[0].z};right:calc({num(s.W-s.edge)}*var(--u));top:calc({num(nav[0].y)}*var(--hu));display:flex;gap:calc({num(gap)}*var(--hu))}}')
        for b in nav:take(b);s.desk.append(f'.home-body [data-n="{b.id}"]{{position:relative;display:block;{s.font(b)}}}');h+=f'<a href="#{key(b.text)}"><span data-n="{b.id}">{s.words(b)}</span></a>'
        h+='</nav>'
        panel=max((b for b in L if b.type=='RECTANGLE' and not b.n.get('isMask') and paint(b.n)),key=lambda b:b.w*b.h,default=None)
        wire=next((b for b in L if b.type=='WIRE'),None);art=''
        if panel:take(panel);s.place(panel,anchor='mid');s.css.append(f'.home-body .hero-art{{background:{paint(panel.n)}}}')
        if wire:take(wire);art=s.wire(wire,'hero',panel)
        if panel:h+=f'<div class="hero-art" data-n="{panel.id}"></div>'
        if wire and panel:s.css.append(f'.home-body{{--ww:{num(panel.w)};--wh:{num(panel.h)}}}')
        h+=art
        for b in {name,inner}|({mask} if mask else set()):take(b)
        m=mask or panel;s.place(name,s.font(name)+'left:0;right:0;width:auto;')
        if m:
            c1,c2=paint(name.n),paint(inner.n)
            s.css.append(f'.home-body .hero-name{{color:transparent;background:linear-gradient(90deg,{c1} calc(50% + {num(m.x-s.W/2)}*var(--hu)),{c2} 0 calc(50% + {num(m.x+m.w-s.W/2)}*var(--hu)),{c1} 0);background-clip:text;-webkit-background-clip:text}}')
        # Text is centred on the canvas; keep any offset the design has.
        s.desk.append(f'.home-body .hero-name{{padding-left:0;text-indent:0;margin-left:calc({num(2*(name.cx-s.W/2))}*var(--hu));margin-right:0}}')
        h+=f'<h1 class="hero-name" data-n="{name.id}">{s.words(name)}</h1>'
        for b in [b for b in L if b.type=='TEXT']:
            lines=[x for x in b.text.split('\n') if x.strip()]
            if lines and all(s.link(x) or key(x) in s.contact for x in lines):
                take(b);s.place(b,s.font(b),size=False);h+=f'<div class="hero-social" data-n="{b.id}">'+''.join(s.anchor(x,go(esc(x))) for x in lines)+'</div>'
            elif len(lines)>1:
                take(b);t=s.txt(b,'div','hero-roles')
                for x in map(str.strip,lines): # the words that open a description; same text, same place
                    if key(x) in s.interests:t=t.replace(esc(x),f'<button type="button" class="role" data-interest="{key(x)}" aria-expanded="false" aria-controls="interest-{key(x)}">{esc(x)}</button>',1);s.roles.append(x)
                if s.roles:t=t[:-6]+'<span class="explore"><span class="by-mouse">click to explore</span><span class="by-touch">tap to explore</span></span></div>'
                h+=t
        h+=btn+s.rest(L);H=sec['absoluteBoundingBox']['height']
        s.css.append(f'.home-body .hero{{background:{paint(sec) or "transparent"}}}');s.desk.append(f'.home-body .hero{{height:calc({num(H)}*var(--hu))}}')
        return f'<header class="hero" id="top">{h}</header>'+s.about()
    def about(s):
        """What each hero word opens. The text comes from src/interests.json, and home.js places it beside the words."""
        if not s.roles:return ''
        return '<div class="interest" aria-live="polite">'+''.join(f'<p id="interest-{key(x)}">{esc(s.interests[key(x)])}</p>' for x in s.roles)+'</div>'
    def cards(s,L,sid):
        """A colour field, whatever clip sits on it, and the captions under it."""
        rects=[b for b in L if b.type in('RECTANGLE','FRAME') and b.w>120 and b.h>80]
        over=lambda o,r:o is not r and o.z<r.z and o.has(r) and (o.w*o.h>r.w*r.h or (image(r.n) and not image(o.n)))
        fields=[r for r in rects if not any(over(o,r) for o in rects)];out=[]
        texts=[b for b in L if b.type=='TEXT']
        for f in fields:
            near=[t for t in texts if t in L and f.x-20<=t.x<=f.x+f.w+30 and f.y+f.h-2<=t.y<=f.y+f.h+110
                  and not any(l.type=='LINE' and f.y+f.h<=l.y<=t.y for l in L)
                  and not any(o is not f and o.x<f.x+f.w and f.x<o.x+o.w and f.y+f.h<=o.y<=t.y for o in fields)]
            words=sorted((t for t in near if not t.arrow),key=lambda t:t.y);arrows=[t for t in near if t.arrow]
            clips=[c for c in rects if c in L and over(f,c)]
            for b in [f]+clips+words+arrows:L.remove(b)
            title=words[0].text.strip() if words else 'project'
            slug=s.cfg['cards'].get(f.id) or next((k for k,v in s.cases.items() if key(v[0])==key(title) or k==key(title)),None)
            pics=([f] if image(f.n) else [])+[c for c in clips if image(c.n)];img=''
            spill=any(c.x<f.x or c.y<f.y or c.x+c.w>f.x+f.w+.01 or c.y+c.h>f.y+f.h+.01 for c in clips)
            for c in pics:
                fit={'FIT':'contain'}.get(image(c.n).get('scaleMode'),'cover')
                alt=f'{title} — conceptual illustration'
                img+=f'<img {s.src(image(c.n))} alt="{esc(alt)}" loading="lazy" style="left:{num((c.x-f.x)/f.w*100)}%;top:{num((c.y-f.y)/f.h*100)}%;width:{num(c.w/f.w*100)}%;height:{num(c.h/f.h*100)}%;object-fit:{fit}">'
                # Card heights follow the window, so the artwork is sized from the card's height and keeps its shape and centre.
                s.desk.append(f'.home-body [data-n="{f.id}"] img:nth-of-type({pics.index(c)+1}){{width:{num(c.w/f.h*100)}cqh!important;left:calc({num((c.cx-f.x)/f.w*100)}% - {num(c.w/f.h*50)}cqh)!important}}')
            if f.n.get('wire'):img+=f'<canvas class="sculpture" data-form="{esc(f.n["wire"]["form"])}" data-color="{esc(f.n["wire"]["color"])}" aria-hidden="true"></canvas>'
            bid,brief=s.brief(title,slug,paint(f.n))
            s.place(f);s.css.append(f'.home-body [data-n="{f.id}"]{{background:{paint(f.n) or "transparent"};aspect-ratio:{num(f.w)}/{num(f.h)}}}')
            h=f'<div class="media{" over" if spill else ""}" data-n="{f.id}">{img}{brief}</div>'
            if words or arrows:h+='<div class="card-caption">'+(s.txt(words[0]) if words else '')+''.join(s.txt(a,cls='arrow') for a in arrows)+'</div>'
            h+=''.join(s.txt(t,'div','card-subtitle') for t in words[1:])
            if slug or brief: # the whole card responds, including the gaps between picture and caption
                t=words+arrows+[f];h=s.hit(f.x,f.y,max(b.x+b.w for b in t)-f.x,max(b.y+b.h for b in t)-f.y,f.id.replace(':','-'))+h
            if slug:h=f'<a class="project-card" href="/case-studies/{slug}/" aria-label="Read case study: {esc(title)}"{bid}>{h}</a>'
            else:h=f'<div class="project-card future">{h}</div>'
            out.append((f,h))
        out.sort(key=lambda c:(round(c[0].y/40),c[0].x));return out
    def brief(s,title,slug,field):
        """The summary a card shows on hover, focus or tap. The text comes from src/briefs.json."""
        k=max((k for k in s.briefs if key(title).startswith(k)),key=len,default=None)
        if not k:return '',''
        d=s.briefs[k];i='brief-'+k;about=f' aria-describedby="{i}"'
        light=re.match(r'#[0-9a-f]{6}$',field or '') and sum(int(field[i:i+2],16)*w for i,w in((1,.3),(3,.59),(5,.11)))>140 # dark text on light cards
        h=f'<div class="brief{" on-light" if light else ""}" id="{i}"><p>{esc(d["line"])}</p>'+('<ul class="skills" role="list">'+''.join(f'<li>{esc(x)}</li>' for x in d['skills'])+'</ul>' if d.get('skills') else '')+'</div>'
        # A finished project's card is a link already. The others get an invisible control, so keyboards and touch can reach the summary.
        return about,h if slug else f'<button type="button" class="peek" aria-label="About {esc(title)}" aria-expanded="false"{about}></button>'+h
    def hit(s,x,y,w,h,k):
        s.desk.append(f'.home-body .hit-{k}{{position:absolute;left:calc({num(x)}*var(--u));top:calc({num(y)}*var(--v));width:calc({num(w)}*var(--u));height:calc({num(h)}*var(--v))}}');return f'<span class="hit hit-{k}"></span>'
    def section(s,sec,sid):
        s.unit='u';L=s.leaves(sec);T=[b for b in L if b.type=='TEXT'];H=sec['absoluteBoundingBox']['height'];h=''
        s.css.append(f'.home-body #{sid}{{background:{paint(sec) or "transparent"}}}');s.desk.append(f'.home-body #{sid} .wrap{{height:calc({num(H)}*var(--v))}}')
        lab=next((b for b in T if re.match(r'\d\d\s*/',b.text)),None);big=max(T,key=lambda b:b.size,default=None)
        if big and big.size>100: # the first letter's edge, not its box, sits on the page margin
            edge=BEARING.get(big.text[:1],.04);big.n=copy.deepcopy(big.n);big.size*=HEADING;big.x=MARGIN-edge*big.size;s.css.append(f'.home-body [data-n="{big.id}"]{{--edge:{num(-edge)}em}}')
            for t in [big.n['style'],*(big.n.get('styleOverrideTable') or {}).values()]:
                for k in('fontSize','lineHeightPx','letterSpacing'):
                    if k in t:t[k]*=HEADING
        for b,tag,c in((lab,'div','section-label'),(big,'h2','display')):
            if b in L:L.remove(b);h+=s.txt(b,tag,c)
        top=s.button(L,'top-arrow','#top','Back to top')
        cards=s.cards(L,sid)
        if cards:
            a=[f.w*f.h for f,_ in cards];feat=len(cards)>1 and a[0]>1.5*sorted(a)[-2 if a[0]==max(a) else -1]
            if feat:
                n=len({round(f.x) for f,_ in cards[1:]})
                h+=f'<div class="featured-grid">{cards[0][1].replace("project-card","project-card featured",1)}<div class="side cols-{min(n,2)}">'+''.join(c for _,c in cards[1:])+'</div></div>'
            else:h+='<div class="even-grid">'+''.join(c for _,c in cards)+'</div>'
        rules=sorted((b for b in L if b.type=='LINE'),key=lambda b:b.y);T=sorted((b for b in L if b.type=='TEXT'),key=lambda b:(b.y,b.x));words=[t for t in T if not t.arrow]
        linked=[t for t in words if key(t.text) in s.contact and t.size>30]
        if linked:
            h+='<div class="contact-links">'
            for t in linked:
                y=max((r.y for r in rules if r.y<=t.y),default=t.y-20);nx=min((r.y for r in rules if r.y>t.y),default=y+126);w=max((r.w for r in rules),default=1328);x=min((r.x for r in rules),default=t.x)
                ar=[a for a in T if a.arrow and y-1<=a.y<nx and a in L]
                inner=s.hit(x,y,w,nx-y,t.id.replace(':','-'))+s.txt(t)+''.join(s.txt(a,cls='external') for a in ar)
                for b in [t]+ar:L.remove(b)
                h+=s.anchor(t.text,inner,'contact-row')
            h+='</div>'+''.join(s.shape(r) for r in rules)
            for r in rules:L.remove(r)
            if rules:s.css.append(f'.home-body{{--row-rule:{paint(rules[0].n,"strokes")}}}')
        elif cards and rules:
            r=rules[-1];below=[t for t in T if t.y>=r.y];w=[t for t in below if not t.arrow]
            if w:
                m=max(w,key=lambda t:t.size);y1=max(t.y+t.h for t in below)
                f=lambda t:('strong','') if t is m else ('small','pub-label') if t.y<m.y else ('small','pub-note')
                inner=s.hit(r.x,r.y,r.w,y1-r.y,'pub')+'<div>'+''.join(s.txt(t,*f(t)) for t in w)+'</div>'+''.join(s.txt(t,cls='arrow') for t in below if t.arrow)
                h+=s.shape(r)+f'<a class="publication" style="--rule:{paint(r.n,"strokes")}" href="{esc(s.cfg["publication"])}" target="_blank" rel="noopener">{inner}</a>'
                for b in below+[r]:L.remove(b)
        elif rules or any(b.type=='WIRE' for b in L):
            y=rules[0].y if rules else 1e9;intro=[t for t in words if t.y<y];after=[t for t in words if t.y>=y]
            w=next((b for b in L if b.type=='WIRE'),None);h3=max(intro,key=lambda t:t.size,default=None)
            h+='<div class="about-copy">'+''.join(s.txt(t,'h3' if t is h3 and len(intro)>1 else 'p') for t in intro)+'</div>'
            if w: # the wireframe is also the way in to /side-quests/; the link takes its place in the layout, with its name under the drawing
                L.remove(w);at=f' data-n="{w.id}"';h+=f'<a class="side-door"{at} href="/side-quests/">'+s.wire(w,sid).replace(at,'')+'<span class="door-sign"><span class="door-name">beyond the résumé</span> <span class="door-arrow" aria-hidden="true">'+go('↗')+'</span></span><span class="door-note">music · coffee · little moments</span></a>';s.css.append(f'.home-body #{sid} .wireframe{{aspect-ratio:{num(w.w)}/{num(w.h)}}}')
            row=[t for r in s.rows for t in r.kids];names=[t for t in after if t in row];xs=[t.x for t in names]
            for t in names:t.hold=(t.x-min(xs))/((max(xs)-min(xs)) or 1) # the row still ends on the right margin
            head=[t for t in after if t not in row]
            if after:h+=''.join(s.shape(r) for r in rules)+f'<div class="experience" style="--rule:{paint(rules[0].n,"strokes")}">'+''.join(s.txt(t) for t in head)+'<div>'+''.join(s.txt(t,'strong') for t in sorted(names,key=lambda t:t.x))+'</div></div>'
            for b in intro+after+(rules if after else []):L.remove(b)
        h+=top+s.rest(L)
        return f'<section class="home-section {sid}" id="{sid}"><div class="wrap">{h}</div></section>'
    def render(s):
        secs=sorted((n for n in s.snap['children'] if n.get('visible',True) and n['type'] in('FRAME','SECTION','COMPONENT','INSTANCE')),key=lambda n:n['absoluteBoundingBox']['y'])
        s.W=s.snap['absoluteBoundingBox']['width'];ids={}
        for n in secs[1:]:
            i=s.cfg['sections'].get(n['id']) or key(n['name'])
            while i in ids:i+='-2'
            ids[i]=n
        top=s.hero(secs[0],ids);main=''.join(s.section(n,i) for i,n in ids.items());fh=secs[0]['absoluteBoundingBox']['height']
        css=(f'/* Generated from Figma by src/build.py. Do not edit: change the design in Figma and sync. */\n'
          f'.home-body{{--u:calc(min(100vw,{num(s.W/.9)}px)/{num(s.W)})}}\n@media(min-width:761px){{.home-body{{--hu:min(var(--u),calc(max(100svh,560px)/{num(fh)}))}}}}\n'
          # Below the hero: --u spaces the page across. --v is for type, card heights and vertical space, and shrinks when the
          # window is shorter than a section, down to a readable minimum. When there is room the two are equal, as in Figma.
          f'@media(min-width:761px){{.home-body{{--v:min(var(--u),calc(max(100svh,600px)/{num(fh)}))}}}}\n'
          +'\n'.join(s.css)+'\n@media(min-width:761px){\n'+'\n'.join(s.desk)+'\n}\n')
        return top+f'<main id="main">{main}</main>',css,'// Generated from Figma by src/build.py.\nwindow.WIREFRAMES='+json.dumps(s.wires,separators=(',',':'))+';\n'

# ---- Wireframes: turn a family of Figma curves into Fourier terms the page can animate.
def points(d):
    tok=re.findall(r'[A-Za-z]|-?\d*\.?\d+(?:e-?\d+)?',d);i=0;c='';p=[];n={'M':2,'L':2,'C':6,'Q':4,'H':1,'V':1}
    while i<len(tok):
        if tok[i].isalpha():
            c=tok[i];i+=1
            if c in 'Zz':continue
        if c not in n:raise ValueError('path command '+c)
        a=[float(v) for v in tok[i:i+n[c]]];i+=n[c]
        p.append((a[0],p[-1][1]) if c=='H' else (p[-1][0],a[0]) if c=='V' else (a[-2],a[-1]))
    if len(p)>1 and math.dist(p[0],p[-1])<.01:p.pop()
    return p
def even(p,n):
    q=p+[p[0]];L=[0]
    for a,b in zip(q,q[1:]):L.append(L[-1]+math.dist(a,b))
    out=[];j=0
    for i in range(n):
        t=L[-1]*i/n
        while L[j+1]<t:j+=1
        f=(t-L[j])/((L[j+1]-L[j]) or 1);out.append((q[j][0]+f*(q[j+1][0]-q[j][0]),q[j][1]+f*(q[j+1][1]-q[j][1])))
    return out
def dft(v):
    n=len(v);w=[cmath.exp(-2j*math.pi*i/n) for i in range(n)];return [sum(x*w[i*k%n] for i,x in enumerate(v))/n for k in range(n)]
def terms(Z,limit=.02):
    n,p=len(Z),len(Z[0]);R=[dft(r) for r in Z];out=[]
    for k in range(p):
        for m,g in enumerate(dft([r[k] for r in R])):
            if abs(g)>limit:out.append([m if m<=n//2 else m-n,k if k<=p//2 else k-p,round(g.real,2),round(g.imag,2)])
    return out
def depth(rows,keep=8):
    """Recover the third dimension of a tube drawn as rings, so it can really rotate.
    Each ring is a circle seen at an angle: its long axis is the radius, and whatever its short axis
    has lost has gone into depth. The tube's spine runs perpendicular to the rings."""
    n=len(rows);P=len(rows[0]);C=[];A=[];B=[]
    for r in rows:
        w=[cmath.exp(-2j*math.pi*i/P) for i in range(P)];f=sum(x*y for x,y in zip(r,w))/P;g=sum(x*y.conjugate() for x,y in zip(r,w))/P
        C.append(sum(r)/P);A.append(f+g);B.append(1j*(f-g))
    zs=[]
    for a,b in zip(A,B):
        t=math.atan2(2*(a*b.conjugate()).real,abs(a)**2-abs(b)**2)/2;big=abs(a*math.cos(t)+b*math.sin(t));small=abs(b*math.cos(t)-a*math.sin(t))
        v=math.sqrt(max(big*big-small*small,0))*complex(-math.sin(t),math.cos(t))       # z = re*cos v + im*sin v
        if zs and abs(v+zs[-1])<abs(v-zs[-1]):v=-v
        zs.append(v)
    dz=[]
    for i in range(n):
        a,b,z=A[i],B[i],zs[i];nx=a.imag*z.imag-z.real*b.imag;ny=z.real*b.real-a.real*z.imag;nz=a.real*b.imag-a.imag*b.real
        d=(C[(i+1)%n]-C[i-1])/2;h=nx*nx+ny*ny;dz.append((d.real*nx+d.imag*ny)*nz/(h+.05*(h+nz*nz)+1e-9))
    m=sum(dz)/n;cz=[0.]
    for q in dz[:-1]:cz.append(cz[-1]+q-m)
    m=sum(cz)/n;out=[]
    for k,ser in((0,[c-m for c in cz]),(1,[z.conjugate()/2 for z in zs]),(-1,[z/2 for z in zs])):
        for i,g in enumerate(dft(ser)):
            j=i if i<=n//2 else i-n
            if abs(j)<=keep and abs(g)>.05:out.append([j,k,round(g.real,2),round(g.imag,2)])
    return out
def wireframe(b,warn):
    lay=[]
    if any(k['type']=='ELLIPSE' for k in b.n['children']):
        E=[k for k in b.n['children'] if k['type']=='ELLIPSE' and k.get('visible',True)];o=b.n['absoluteBoundingBox'];rows=[];P=32
        for k in E:
            q=k['absoluteBoundingBox'];m=k.get('relativeTransform') or [[1,0,0],[0,1,0]];z=k.get('size') or {'x':q['width'],'y':q['height']}
            C=complex(q['x']+q['width']/2-o['x'],q['y']+q['height']/2-o['y']);A=complex(m[0][0],m[1][0])*z['x']/2;B=complex(m[0][1],m[1][1])*z['y']/2
            rows.append([C+math.cos(2*math.pi*j/P)*A+math.sin(2*math.pi*j/P)*B for j in range(P)])
        fam=[(rows,E[0],.6,144)]
    else:
        fam=[]
        for i,k in enumerate(b.n['children']):
            g=[points(q['path']) for q in k.get('fillGeometry') or []];m=k.get('relativeTransform') or [[1,0,0],[0,1,0]]
            if not g:warn.append(f'wireframe layer “{k["name"]}” has no curve data');continue
            if len({len(p) for p in g})>1 or len(g[0])<12:g=[even(p,64) for p in g]
            rows=[[complex(m[0][0]*x+m[0][1]*y+m[0][2],m[1][0]*x+m[1][1]*y+m[1][2]) for x,y in p] for p in g]
            fam.append((rows,k,1.4 if len(rows)>40 else .3,96 if len(rows[0])<64 else 264))
    for rows,k,speed,n in fam:
        # Some families only close after a half turn (each curve meets the next one's far side).
        P=len(rows[0]);half=rows[0][P//2:]+rows[0][:P//2];d=lambda r:sum(abs(x-y) for x,y in zip(rows[-1],r))
        N=len(rows);twist=P%2==0 and d(half)<d(rows[0]);full=rows+[r[P//2:]+r[:P//2] for r in rows] if twist else rows
        lay.append({'terms':terms(full),'curves':N,'period':len(full),'samples':n,'color':paint(k,'strokes') or '#fff','width':k.get('strokeWeight',1),'speed':speed})
    out={'w':b.w,'h':b.h,'layers':lay}
    if len(lay)==2 and lay[0]['period']==lay[0]['curves']:
        # The second family runs along the same tube as the first (its terms are the first's, transposed).
        z=depth(fam[0][0]);R={(m,k):complex(x,y) for m,k,x,y in lay[0]['terms']};T={(k,m):complex(x,y) for m,k,x,y in lay[1]['terms']}
        q=[(R[i],T[i]) for i in R if i in T and i!=(0,0) and abs(R[i])>5];f=sum((t*r.conjugate()).real for r,t in q)/(sum(abs(r)**2 for r,_ in q) or 1)
        miss=sum(abs(t-f*r) for r,t in q)/(sum(abs(t) for _,t in q) or 1)
        if q and miss<.05:
            lay[0]['depth']=z;lay[1]['depth']=[[k,m,round(x*f,2),round(y*f,2)] for m,k,x,y in z]
    return out if lay else None

def render(contact,cases):
    J=lambda f:json.loads((SRC/f).read_text(encoding='utf-8'))
    p=Page(lowercase.homepage(strategy.add(J('figma.json')),J('wording.json')['text']),J('figma-links.json'),J('figma-assets.json'),contact,cases,J('interests.json'),J('briefs.json'));return (*p.render(),list(dict.fromkeys(p.warn)))
