"""Turn a case study's Figma layers (dist/assets/cases/<slug>/data.json) into HTML.

Sizes, spacing, fonts, colours and words are the Figma values, untouched. From 1024px up the page is
the Figma frame, scaled by --u (one Figma pixel). Below that, case.css stacks the same layers.
"""
import lowercase
import re
from html import escape
esc=lambda s:escape(str(s),quote=True)
num=lambda v:('%.3f'%v).rstrip('0').rstrip('.') if abs(v)>5e-4 else '0'
WEIGHT={'Light':300,'Regular':400,'Medium':500,'Semi Bold':600,'Bold':700,'Extra Bold':800,'Black':900}
EYEBROW={'Section label','Affiliation','Metadata label','Category'}
def paint(n):
    f=n.get('fills') or []
    if f and f[0]['type']=='SOLID':c=f[0]['color'];return '#%02x%02x%02x'%tuple(round(c[k]*255) for k in 'rgb')
def face(n):
    f=n['fontName']['style'];return WEIGHT[f.replace(' Italic','')],f.endswith('Italic')
def small(fs):
    """Phone size for a Figma font size. case.css grows it with the screen up to 1023px."""
    for top,px in((100,46),(70,35),(50,40),(32,21),(30,19),(24,17),(22,16),(19,14.5),(0,13)):
        if fs>=top:return px
class Case:
    def __init__(s,slug,home,go,links):s.slug,s.home,s.go,s.links=slug,home,go,links
    def runs(s,n):
        """Text with more than one style: the first style is the base, the others become spans."""
        out,i,t=[],0,n['characters'].encode('utf-16-le');G=n['segments']
        lines=len({g['fontSize'] for g in G})>1 and all(t[g['end']*2-2:g['end']*2]==b'\n\0' for g in G[:-1]) # each line keeps its own height
        for g in n['segments']:
            part=t[i*2:g['end']*2].decode('utf-16-le');part=s.go(esc(part[:-1] if lines and part.endswith('\n') else part));i=g['end'];st=['display:block'] if lines else []
            if paint(g)!=paint(n):st.append(f'color:{paint(g)}')
            if g['fontSize']!=n['fontSize']:st.append(f'font-size:{num(g["fontSize"]/n["fontSize"])}em')
            if g['fontName']!=n['fontName']:st.append(f'font-weight:{face(g)[0]}')
            if g['lineHeight']!=n['lineHeight']:st.append(f'line-height:{num(g["lineHeight"]["value"]/100)}')
            if g['letterSpacing']!=n['letterSpacing']:st.append(f'letter-spacing:{num(g["letterSpacing"]["value"]/100)}em')
            out.append(f'<span style="{";".join(st)}">{part}</span>' if st else part)
        return ''.join(out)
    def text(s,n,cq=None):
        n=dict(n,characters=lowercase.case_text(n));name,t,fs=n['name'],n['characters'],n['fontSize'];col=paint(n);body=s.go(esc(t))
        if n.get('segments'):body=s.runs(n)
        link=(n.get('hyperlink') or {}).get('value','') or s.links.get(t.strip(),'')
        if link.startswith('https://'):body=f'<a href="{esc(link)}" target="_blank" rel="noopener noreferrer">{body}</a>'
        tag,cls='p','t'
        if name=='Project title':tag,cls='h1','t case-title'
        elif name=='Section heading':tag,cls='h2','t case-heading'
        elif name=='Back link':tag,cls='a','t back-link';body=re.sub(r'(</i>)\s*(.*)',r'\1 \2',body)
        elif fs>=34 and n['fontName']['style'] in('Bold','Black','Semi Bold') and name not in('Value','Metadata value'):tag='h3'
        if name=='Value':cls+=' metric'
        if name in EYEBROW:cls+=' eyebrow'
        st=[f'--fs:{num(fs)}',f'--m:{small(fs)}',f'color:{col}',f'font-weight:{face(n)[0]}',f'line-height:{num(n["lineHeight"]["value"]/100)}',f'letter-spacing:{num(n["letterSpacing"]["value"]/100)}em']
        if face(n)[1]:st.append('font-style:italic')
        if n['textAutoResize']=='NONE':cls+=' set';st.append(f'--h:{num(n["height"])}')
        if n['textAutoResize']=='WIDTH_AND_HEIGHT':cls+=' hug'
        else:st.append(f'--w:{num(n["width"])}')
        if cq:cls+=' at';st+=s.at(n,cq)
        href=f' href="{s.home}"' if tag=='a' else ''
        return f'<{tag} class="{cls}"{href} style="{";".join(st)}">{body}</{tag}>'
    def at(s,n,cq):return [f'--x:{num(n["x"]/cq*100)}',f'--y:{num(n["y"]/cq*100)}',f'--q:{num(100/cq)}']
    def box(s,n,cq):
        st=[f'--w:{num(n["width"])}',f'--h:{num(n["height"])}'];bg=paint(n)
        if bg:st.append(f'background:{bg}')
        if n.get('strokes'):st.append(f'box-shadow:inset 0 0 0 {n.get("strokeWeight",1)}px {paint({"fills":n["strokes"]})}')
        return st+(s.at(n,cq) if cq else [])
    def draw(s,n,cq=None):
        typ,name=n['type'],n['name'];at=' at' if cq else ''
        if typ=='TEXT':return s.text(n,cq)
        st=s.box(n,cq);style=lambda:esc(';'.join(st)).replace('&#x27;',"'")
        if typ=='SVG':return f'<div class="draw{at}" style="{style()}">{n["svg"]}</div>'
        if typ=='RECTANGLE':
            f=(n.get('fills') or [{}])[0]
            if f.get('type')=='IMAGE':
                alt=re.sub(r'\s*\(original.*?\)$','',name)
                return f'<img class="case-photo{at}" src="/assets/cases/{s.slug}/{esc(f["imageHash"])}" alt="{esc(alt)}" loading="lazy" style="{style()}">'
            return f'<div class="shape{at}{" line" if n["height"]<=2 else ""}{" flat" if "lineBox" in n else ""}" style="{style()}"></div>'
        kids=n['children'];layout=n.get('layoutMode')
        if not layout: # placed by hand in Figma: keep the arrangement, scaled as one drawing
            words=[k['characters'] for k in kids if k['type']=='TEXT']
            photo=any((k.get('fills') or [{}])[0].get('type')=='IMAGE' for k in kids)
            role='' if photo or words else f' role="img" aria-label="{esc(name)}"'
            return f'<div class="node art{at}"{role} style="{style()}">'+''.join(s.draw(k,n['width']) for k in kids)+'</div>'
        row=layout=='HORIZONTAL';cls=['node','row' if row else 'col']
        st+=[f'--g:{num(n["itemSpacing"])}',f'--p:{num(n["paddingLeft"])}']
        fixed=n['counterAxisSizingMode' if row else 'primaryAxisSizingMode']=='FIXED'
        if fixed:cls.append('fixed')
        if n['counterAxisAlignItems']=='CENTER':cls.append('mid')
        if n['primaryAxisAlignItems']=='SPACE_BETWEEN':cls.append('apart')
        if n['clipsContent']:cls.append('clip')
        role='';head=name=='Table header'
        if name=='Editable table':cls.append('table');role=' role="table"'
        elif head or name.startswith('Row '):cls.append('tr');role=' role="row"'
        elif row and sum(k['type'] in('FRAME','COMPONENT') and k['width']>=240 for k in kids)>1:cls.append('stack')
        if name=='Page navigation':cls.append('case-nav')
        if name=='Project metadata' and len(kids)==4:cls.append('four')
        out=''
        for i,k in enumerate(kids):
            h=s.draw(k,None)
            if 'tr' in cls and k['type']=='FRAME':h=h.replace('<div ',f'<div role="{"columnheader" if head else "rowheader" if i==0 else "cell"}" ',1)
            out+=h
        body=f'<div class="{" ".join(cls)}"{role} style="{style()}">{out}</div>'
        return f'<div class="table-scroll">{body}</div>' if name=='Editable table' else body
def render(data,slug,home,go,links={}):
    """Yields (background, padding, gap, html) for each top-level section."""
    c=Case(slug,home,go,links)
    for s in data['children']:yield paint(s) or paint(data),s['paddingLeft'],s['itemSpacing'],''.join(c.draw(k) for k in s['children'])
