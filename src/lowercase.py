"""The site's lowercase style, applied to the words themselves when the site is built.

On the homepage everything is lowercase except the name in the hero. In the case studies only the page
title, the section headings and labels written in capitals change; body copy and card text do not.
Names and acronyms listed here keep their capitals in the case studies.
"""
import copy,re
NAMES=['Georgia Tech','Harvard Bionics Lab','Amazon Robotics','Boeing Manufacturing Research Development Center','Aerospace Systems Design Laboratory',
 'Hu Lab','IDREEM Lab','Bioinspiration & Biomimetics','House of Quality','EMG','MATLAB','CAD','AAM','NASA','Arduino','SysML']

def lower(t):
    """Same length as the original, so styles that apply to a range of letters still line up."""
    t=''.join(c.lower() if len(c.lower())==1 else c for c in t)
    for n in NAMES:t=re.sub(r'(?<!\w)'+re.escape(n)+r'(?!\w)',lambda m:n,t,flags=re.I)
    return t
def label(t):return t==t.upper() and bool(re.search('[A-Z]{2}',t))
def case_text(n):
    return lower(n['characters']) if n['name'] in('Project title','Section heading') or label(n['characters']) else n['characters']

def homepage(snap,wording=()):
    snap=copy.deepcopy(snap);newer={w['figma']:w['site'] for w in wording}
    def walk(n):
        if n['type']=='TEXT':n['characters']=newer.get(n['characters'],n['characters'])
        if n['type']=='TEXT' and 'Aditi' not in n['characters']:
            t=n['characters'].lower();m=re.match(r'(\d\d)\s*/\s*(.+)$',t)
            n['characters']=f'{m[1]} / {"about me" if m[2]=="about" else m[2]}' if m else t
        for c in n.get('children') or []:walk(c)
    walk(snap);return snap
