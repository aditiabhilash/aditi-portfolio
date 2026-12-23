// Read-only. Run through the Figma MCP (use_figma) with PAGE set to '10:154' (product) or '17:20'
// (engineering and research), save the returned text, then: python3 src/figma_import.py <file>
const PAGE='17:20';
const p=await figma.getNodeByIdAsync(PAGE);await figma.setCurrentPageAsync(p);
const R=v=>Math.round(v*100)/100,S=[],M=new Map(),st=k=>{if(!M.has(k)){M.set(k,S.length);S.push(k)}return M.get(k)};
const hex=c=>[c.r,c.g,c.b].map(v=>Math.round(v*255).toString(16).padStart(2,'0')).join('');
const P=f=>f===figma.mixed?'mixed':(f||[]).filter(x=>x.visible!==false).map(x=>x.type==='SOLID'?hex(x.color)+(x.opacity<1?'@'+R(x.opacity):''):x.type==='IMAGE'?'img:'+x.imageHash+':'+x.scaleMode:x.type).join('+');
function w(n,free){const nm=st(n.name),pos=free||n.layoutPositioning==='ABSOLUTE'?[R(n.x),R(n.y)]:[];
if(n.type==='TEXT'){const g=n.getStyledTextSegments(['fontName','fontSize','fills','letterSpacing','lineHeight','hyperlink']);return ['T',nm,R(n.width),R(n.height),n.characters,n.textAutoResize[0]+n.textAlignHorizontal[0],g.map(s=>[s.end,st([s.fontName.style,s.fontSize,P(s.fills),R(s.letterSpacing.value)+s.letterSpacing.unit[1],s.lineHeight.unit[0]==='A'?'A':R(s.lineHeight.value)+s.lineHeight.unit[1],s.fontName.family==='Inter'?'':s.fontName.family,s.hyperlink?s.hyperlink.value:''].join('|'))]).flat(),...pos]}
const al=n.layoutMode&&n.layoutMode!=='NONE',lay=al?[n.layoutMode[0],n.primaryAxisSizingMode[0],n.counterAxisSizingMode[0],n.itemSpacing,n.paddingTop,n.paddingRight,n.paddingBottom,n.paddingLeft,n.primaryAxisAlignItems,n.counterAxisAlignItems,n.clipsContent?1:0].join():(n.clipsContent?'c':'');
const o=[n.type==='INSTANCE'?'F':n.type[0],nm,R(n.width),R(n.height),st([P(n.fills),P(n.strokes),n.strokes&&n.strokes.length?String(n.strokeWeight===figma.mixed?'m':n.strokeWeight):'',n.opacity==null?1:R(n.opacity),lay].join('|'))];
const kids='children' in n?n.children.filter(c=>c.visible):[],vec=kids.length&&n.findAllWithCriteria({types:['VECTOR']}).length&&!n.findAllWithCriteria({types:['TEXT']}).length;
if(vec)o.push('SVG');else if(kids.length)o.push(kids.map(c=>w(c,!al)));return [...o,...pos]}
return JSON.stringify({S,t:p.children.map(n=>[n.id,w(n,false)])});
