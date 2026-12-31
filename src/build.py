from pathlib import Path
from html import escape as E
import hashlib,json,re
import figma_case,figma_home,side_quests
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'dist'
A=D/'assets'
cases={
'emg-biofeedback':('emg biofeedback platform','Harvard Bionics Lab · healthtech','harvard-square','Product'),
'workcell-optimization':('robotic workcell optimization','Amazon Robotics · operations','01-workcell-wireframe','Engineering'),
'autonomous-robot':('autonomous scoring robot','Georgia Tech · robotics','02-autonomous-wireframe','Engineering'),
'motion-control':('robotic motion control','Georgia Tech · experimental analysis','03-motion-control-trace','Engineering'),
'bloodworm-eversion':('bloodworm eversion & soft robotics','Hu Lab · biomechanics','01-bloodworm-eversion','Research'),
'product-analytics':('product analytics','IDREEM Lab · design research','02-product-analytics','Research'),
'robotic-manufacturing':('manufacturing','Boeing MRDC · advanced manufacturing','03-robotic-manufacturing','Research'),
'systems-modeling':('systems modeling','ASDL · NASA AAM research','04-systems-modeling','Research')}
# Contact links are easily updated without changing the portfolio layout.
contact_file=ROOT/'src/contact.json'
contact=json.loads(contact_file.read_text()) if contact_file.exists() else {'email':'aditiabhilash.aa@gmail.com','linkedin':'','github':''}
def e(v):return E(str(v),quote=True)
# Runs before first paint: hidden-until-revealed styles apply only if scripts work and motion is welcome.
HEAD='''<script>if(!matchMedia('(prefers-reduced-motion: reduce)').matches&&'IntersectionObserver'in window)document.documentElement.classList.add('motion');
addEventListener('pagereveal',e=>{if(!e.viewTransition||!e.viewTransition.types)return;const c=u=>u.includes('/case-studies/'),f=(window.navigation&&navigation.activation&&navigation.activation.from||{}).url||'';e.viewTransition.types.add(c(location.pathname)&&!c(f)?'open':'close')})</script><script type="speculationrules">{"prefetch":[{"where":{"href_matches":"/*"},"eagerness":"moderate"}]}</script>'''
HOME_JS='''<script src="/assets/wireframe-data.js" defer></script><script src="/assets/about-morph.js" defer></script><script src="/assets/home.js" defer onerror="document.documentElement.classList.remove('motion')"></script>'''
def stamp(page):
 # Version each stylesheet and script by content, so browsers never show an old copy after a rebuild.
 return re.sub(r'(href|src)="/assets/([\w-]+\.(?:css|js))"',lambda m:f'{m[1]}="/assets/{m[2]}?v={hashlib.sha1((A/m[2]).read_bytes()).hexdigest()[:8]}"',page)
def base(title,body,description='',case=False):
 return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="description" content="{e(description or 'Aditi Abhilash — product, strategy and engineering portfolio.')}"><title>{e(title)}</title>{HEAD}<link rel="stylesheet" href="/assets/site.css"><link rel="stylesheet" href="/assets/motion.css">{'<link rel="stylesheet" href="/assets/case.css">' if case else '<link rel="stylesheet" href="/assets/home.css"><link rel="stylesheet" href="/assets/figma.css"><link rel="stylesheet" href="/assets/home-motion.css">'}<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">{'' if case else HOME_JS}<script src="/assets/site.js" defer onerror="document.documentElement.classList.remove('motion')"></script></head><body class="{'case-body' if case else 'home-body'}"><a class="skip" href="#main">skip to content</a>{body}</body></html>'''
# The homepage is generated from the Figma snapshot. See src/figma_home.py and src/figma_sync.py.
home,home_css,wire_js,notes=figma_home.render(contact,cases)
(A/'figma.css').write_text(home_css);(A/'wireframe-data.js').write_text(wire_js)
(D/'index.html').write_text(stamp(base('Aditi Abhilash — Portfolio',home)))
for note in notes:print('  note:',note)
# Case pages are drawn from their Figma layers. See src/figma_case.py.
def plain(h):return re.sub(r'\s+',' ',re.sub(r'<br>',' ',h)).strip()
def toc(names):
 # Section links built from each study's own headings: ticks on wide screens, a small menu elsewhere.
 names=[re.sub(r'<[^>]+>','',n).rstrip(' .') for n in names];n=len(names)
 ticks=''.join(f'<a href="#s{i}"><span>{t}</span></a>' for i,t in enumerate(names))
 rows=''.join(f'<li><a href="#s{i}">{t}</a></li>' for i,t in enumerate(names))
 return f'<div class="progress" aria-hidden="true"></div><nav class="ticks" aria-label="Sections">{ticks}</nav><nav class="toc" aria-label="Sections"><details><summary aria-label="Sections"><span class="at">1</span> / {n}</summary><ol>{rows}</ol></details></nav>'
# Links that are not set on the Figma text itself.
links=json.loads((ROOT/'src/figma-links.json').read_text(encoding='utf-8')).get('case_links',{})
for slug,(title,subtitle,asset,category) in cases.items():
 names=[]
 dat=json.loads((A/'cases'/slug/'data.json').read_text());sections=[]
 for ix,(bg,pad,gap,html) in enumerate(figma_case.render(dat,slug,'/#'+category.lower(),figma_home.go,links.get(slug,{}))):
  dark=sum(int(bg[i:i+2],16) for i in(1,3,5))<384
  names.append(plain(re.search(r'<h[12][^>]*>(.*?)</h[12]>',html,re.S)[1]))
  sections.append(f'<section id="s{ix}" class="case-section {"is-dark" if dark else ""} {"case-intro" if ix==0 else ""}" style="background:{bg}"><div class="case-wrap" style="--p:{pad};--g:{gap}">{html}</div></section>')
 directory=D/'case-studies'/slug;directory.mkdir(parents=True,exist_ok=True)
 (directory/'index.html').write_text(stamp(base(title+' — Aditi Abhilash',toc(names)+'<main id="main">'+''.join(sections)+'</main>',subtitle,True)))
# The personal page. See src/side_quests.py and src/side-quests.json.
body,notes=side_quests.page();(D/'side-quests').mkdir(exist_ok=True)
(D/'side-quests/index.html').write_text(stamp(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="description" content="aditi abhilash — records, postcards and coffee."><title>side quests — Aditi Abhilash</title>{HEAD}<link rel="stylesheet" href="/assets/site.css"><link rel="stylesheet" href="/assets/motion.css"><link rel="stylesheet" href="/assets/side-quests.css"><link rel="icon" href="/assets/favicon.svg" type="image/svg+xml"><script src="/assets/side-quests.js" defer></script></head><body class="side-body"><a class="skip" href="#main">skip to content</a>{body}</body></html>'''),encoding='utf-8')
for note in notes:print('  note:',note)
print('Built homepage,',len(cases),'case studies and side quests')
