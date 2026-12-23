"""Write case-study layers exported from Figma into dist/assets/cases/<slug>/data.json.

  python3 src/figma_import.py export.json

export.json is the return value of src/figma_export.js (run in Figma through the MCP, one page at a time).
"""
import hashlib,json,sys
from pathlib import Path
CASES=Path(__file__).resolve().parents[1]/'dist/assets/cases'
FRAMES={'13:429':'emg-biofeedback','18:1001':'workcell-optimization','19:1445':'autonomous-robot','19:2293':'motion-control',
 '25:2614':'bloodworm-eversion','25:2838':'product-analytics','25:3054':'robotic-manufacturing','25:3421':'systems-modeling'}
def fills(s):
    out=[]
    for p in filter(None,s.split('+')):
        if p.startswith('img:'):_,h,mode=p.split(':');out.append({'type':'IMAGE','imageHash':h,'scaleMode':mode})
        else:
            c,_,a=p.partition('@');assert len(c)==6,('unsupported fill',p)
            out.append({'type':'SOLID','color':{k:int(c[i:i+2],16)/255 for k,i in(('r',0),('g',2),('b',4))},**({'opacity':float(a)} if a else {})})
    return out
def pct(v):return {'unit':'PERCENT','value':100*1.21 if v=='A' else float(v.rstrip('EPI'))}
def style(s):
    font,size,col,ls,lh,family,link=s.split('|')
    assert not family and ls.endswith('E') and lh[-1] in 'EA',('unsupported text style',s)
    return {'fills':fills(col),'fontName':{'family':'Inter','style':font},'fontSize':float(size),'letterSpacing':pct(ls),'lineHeight':pct(lh),**({'hyperlink':{'type':'URL','value':link}} if link else {})}
AUTO={'W':'WIDTH_AND_HEIGHT','H':'HEIGHT','N':'NONE'}
def convert(doc,slug,n):
    S=doc['S'];folder=CASES/slug;old=json.loads((folder/'data.json').read_text())
    svgs={};files={hashlib.sha1(f.read_bytes()).hexdigest():f.name for f in folder.iterdir() if f.suffix!='.json'};names={}
    def scan(o):
        if o['type']=='SVG':svgs[o['name']]=o['svg']
        for f in o.get('fills') or []:
            if f['type']=='IMAGE':names[o['name']]=f['imageHash']
        for c in o['children']:scan(c)
    scan(old)
    def go(n):
        base={'type':{'T':'TEXT','R':'RECTANGLE','L':'RECTANGLE'}.get(n[0],'FRAME'),'name':S[n[1]],'width':n[2],'height':n[3],'x':0,'y':0,'children':[],'characters':''}
        if n[0]=='T':
            t,auto,segs=n[4],n[5],n[6];ends=segs[::2];base['characters']=t
            assert isinstance(t,str) and ends[-1]==len(t.encode('utf-16-le'))//2,('text length',t,ends)
            assert auto[1]=='L',('alignment',t)
            base|=style(S[segs[1]])|{'textAutoResize':AUTO[auto[0]]}
            if len(ends)>1:base['segments']=[{'end':e,**style(S[i])} for e,i in zip(ends,segs[1::2])]
            pos=n[7:]
        else:
            fill,stroke,sw,op,lay=S[n[4]].split('|');assert op=='1',('opacity',n[:4])
            base['fills']=fills(fill);rest=n[5:]
            if stroke:base|={'strokes':fills(stroke),'strokeWeight':float(sw)}
            if n[0]=='L':base|={'fills':fills(stroke),'height':float(sw),'lineBox':0};base.pop('strokes')
            for f in base['fills']:
                if f['type']=='IMAGE':f['imageHash']=files.get(f['imageHash']) or names[base['name']]
            if lay and lay!='c':
                d,p,c,gap,*pad,pa,ca,clip=lay.split(',')
                sz={'A':'AUTO','F':'FIXED'}
                base|={'layoutMode':{'V':'VERTICAL','H':'HORIZONTAL'}[d],'primaryAxisSizingMode':sz[p],'counterAxisSizingMode':sz[c],'itemSpacing':float(gap),'primaryAxisAlignItems':pa,'counterAxisAlignItems':ca,'clipsContent':clip=='1'}
                base|=dict(zip(('paddingTop','paddingRight','paddingBottom','paddingLeft'),map(float,pad)))
            elif n[0]!='R':base['clipsContent']=lay=='c'
            if rest and isinstance(rest[0],str):base|={'type':'SVG','svg':svgs[base['name']]};rest=rest[1:]
            elif rest and isinstance(rest[0],list):base['children']=[go(k) for k in rest[0]];rest=rest[1:]
            pos=rest
        if len(pos)==2:base['x'],base['y']=pos
        return base
    data=go(n);(folder/'data.json').write_text(json.dumps(data,ensure_ascii=False,indent=1));return data
if __name__=='__main__':
    for path in sys.argv[1:]:
        doc=json.loads(Path(path).read_text())
        for fid,n in doc['t']:
            slug=FRAMES.get(fid)
            if slug:convert(doc,slug,n);print('imported',slug)
            else:print('new frame, not on the site yet:',fid,doc['S'][n[1]])
