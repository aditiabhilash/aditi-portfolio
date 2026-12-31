"""The personal page, /side-quests/. Words, albums, postcards and photo settings are in src/side-quests.json.

Pictures are found by name in dist/assets/side-quests/. A missing album cover or postcard photo is replaced by a
plain sleeve or card, and the build lists what is missing.
"""
import json,re
from html import escape
from pathlib import Path
SRC=Path(__file__).resolve().parent;ART=SRC.parent/'dist/assets/side-quests';URL='/assets/side-quests/'
esc=lambda s:escape(str(s),quote=True)
BACK='<a class="back" href="/#about"><i class="go" aria-hidden="true"><b data-a="←">←</b></i> back to the main quest</a>'
MARK=('<svg class="postmark" viewBox="0 0 150 60" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="1.1"><circle cx="30" cy="30" r="27"/><circle cx="30" cy="30" r="18"/>'
      +''.join(f'<path d="M58 {y}q8-5 16 0t16 0t16 0t16 0t16 0"/>' for y in (14,24,34,44))+'</g><text x="30" y="33" text-anchor="middle" font-size="8.5" fill="currentColor">{}</text></svg>')
STAMP='<svg class="stamp" viewBox="0 0 44 52" aria-hidden="true"><rect width="44" height="52"/><g fill="none" stroke="#F3F0E5" stroke-width=".7">'+''.join(f'<ellipse cx="22" cy="26" rx="13" ry="5" transform="rotate({a} 22 26)"/>' for a in range(0,180,20))+'</g></svg>'

whole=lambda s:re.sub(r'\w+-\w+',r'<span class="whole">\g<0></span>',s) # “co-op” never splits across two lines
def find(folder,name):
    return next((f'{URL}{folder}/{name}.{x}' for x in ('webp','jpg','jpeg','png') if (ART/folder/f'{name}.{x}').exists()),None)
def head(i,text,sub):
    return f'<h2 id="{i}">{esc(text)}<span class="dot">.</span></h2><p class="sub">{esc(sub)}</p>'
def pager(kind,what,count=None):
    n=f'<span class="count" data-count="{kind}" aria-hidden="true">01 / {count:02d}</span>' if count else ''
    return f'<div class="pager"><button type="button" data-{kind}="-1" aria-label="previous {what}">←</button>{n}<button type="button" data-{kind}="1" aria-label="next {what}">→</button></div>'

def page():
    d=json.loads((SRC/'side-quests.json').read_text(encoding='utf-8'));notes=[];A,P,C=d['albums'],d['postcards'],d['coffee']
    sleeves=''
    for i,a in enumerate(A):
        cover=find('albums',a['id'])
        if not cover:notes.append(f'side quests: no cover for “{a["title"]}” yet (dist/assets/side-quests/albums/{a["id"]}.webp)')
        inner=f'<img src="{cover}" alt=""{"" if i==0 else " loading=lazy"}>' if cover else f'<span class="plain"><em>{esc(a["title"])}</em><small>{esc(a["artist"])}</small></span>'
        sleeves+=f'<a class="sleeve{" on" if i==0 else ""}" href="{esc(a["link"])}" target="_blank" rel="noopener noreferrer" data-id="{a["id"]}" tabindex="-1" aria-hidden="true" style="--tone:{a["tone"]}" data-title="{esc(a["title"])}" data-artist="{esc(a["artist"])}">{inner}</a>'
    cards=''
    for i,p in enumerate(P):
        photo=find('postcards',p['id'])
        if not photo:notes.append(f'side quests: no photo for {p["city"]} yet (dist/assets/side-quests/postcards/{p["id"]}.webp)')
        if p.get('confirm_dates'):notes.append(f'side quests: confirm the years for {p["city"]} ({p["years"]}) before publishing')
        face=f'<img src="{photo}" alt="{esc(p["alt"])}" loading="lazy">' if photo else f'<em class="plain">{esc(p["city"])}</em>'
        cards+=(f'<button type="button" class="card" data-pos="{i}"{"" if i==0 else " inert"} aria-pressed="false" aria-label="{esc(p["city"])}, {esc(p["years"])}. flip the postcard">'
          f'<span class="turn"><span class="face front"><span class="photo" style="--tone:{p["tone"]}">{face}</span><span class="line"><em>{esc(p["city"])}</em><span class="date">{esc(p["years"])}</span></span></span>'
          f'<span class="face reverse"><em class="words">{esc(p["caption"])}</em><span class="address">{MARK.format(esc(p["years"][-4:] if p["years"][-4:].isdigit() else p["years"][:4]))}{STAMP}<span class="lines"><em>{esc(p["city"])}</em><em>{esc(p["years"])}</em><i></i></span></span></span></span></button>')
    frames=''
    for i,p in enumerate(C['photos']):
        f=p['file'];look=f'--b:{p["brightness"]};--s:{p["saturation"]}'
        if not (ART/'coffee'/f).exists():notes.append(f'side quests: coffee photo {f} is missing')
        turn=' class="turned"' if p.get('rotate') else ''
        frames+=(f'<li class="frame"><div class="strip"><button type="button" class="shot" data-cafe="{esc(p["place"])}" data-full="{URL}coffee/{esc(f)}" aria-label="enlarge photo {i+1}, {esc(p["alt"])}"><img src="{URL}coffee/small/{esc(f)}" alt="{esc(p["alt"])}"{turn} style="{look}" loading="lazy" draggable="false"></button>'
                 f'<span class="number" aria-hidden="true"><span>{i+1:02d}</span><span>{i+1:02d}a</span></span></div><p class="caption"><em>{whole(esc(p["memory"]))}</em></p></li>')
    ext='target="_blank" rel="noopener noreferrer"'
    credits=''.join(f'<li><a href="{esc(c["source"])}" {ext}>{esc(c["subject"])}</a>, {esc(c["author"])}, <a href="{esc(c["license_url"])}" {ext}>{esc(c["license"])}</a></li>' for c in (p.get('credit') for p in P if find('postcards',p['id'])) if c)
    note=''.join(f'<p>{esc(x)}</p>' for x in d['note'])
    body=f'''<header class="top"><a href="/">aditi abhilash</a>{BACK}</header><main id="main">
<h1>side quests<span class="dot">.</span></h1>
<div class="pair">
<section class="music" aria-labelledby="music">{head('music','on repeat','mostly r&b, usually after midnight.')}
<div class="stage"><div class="player" id="player"><div class="record"><div class="disc"><div class="label"><span>{esc(A[0]["title"])}</span><small>{esc(A[0]["artist"])}</small></div></div><div class="light"></div></div>{sleeves}</div></div>
<div class="foot"><p class="album" aria-live="polite"><strong><a id="album-link" href="{esc(A[0]["link"])}" target="_blank" rel="noopener noreferrer"><span>{esc(A[0]["title"])}</span> <i class="go" aria-hidden="true"><b data-a="↗">↗</b></i></a></strong><span>{esc(A[0]["artist"])}</span></p>{pager('album','album',len(A))}</div></section>
<section class="places" aria-labelledby="places">{head('places',"places i've called home",'little pieces of me scattered across the map.')}
<div class="stage"><div class="stack" id="stack">{cards}</div></div>
<div class="foot"><p class="hint"><span class="by-mouse">click to flip the postcard</span><span class="by-touch">tap to flip the postcard</span></p>{pager('place','postcard',len(P))}</div><p class="sr" id="place-now" aria-live="polite"></p></section>
</div>
<section class="coffee" aria-labelledby="coffee"><div class="coffee-head"><div>{head('coffee','my life in coffee','little moments, usually over an iced latte. occasionally behind the espresso machine.')}</div>{pager('film','photo')}</div>
<div class="film" id="film" style="--look:{esc(C["filter"])}"><ul class="reel">{frames}</ul></div>
<p class="hint under"><span class="by-mouse">click a frame to view</span><span class="by-touch">tap a frame to view</span></p></section>
<section class="note" aria-label="a personal note"><div class="paper">{note}<span class="signature">{esc(d["signature"])}</span></div></section>
</main><footer class="end">{BACK}<details class="credits"><summary>photo credits</summary><p>the five postcard photographs below were taken by other people. each has been cropped and color graded for this page, and the edited versions of the by-sa photos are shared under the same licenses.</p><ul>{credits}</ul></details></footer>
<dialog class="viewer" id="viewer" aria-label="photo" style="--look:{esc(C["filter"])}"><button type="button" class="close" aria-label="close photo"></button><button type="button" class="step" data-step="-1" aria-label="previous photo">←</button><figure><div class="print"></div><figcaption aria-live="polite"></figcaption></figure><button type="button" class="step" data-step="1" aria-label="next photo">→</button></dialog>'''
    return body,notes
