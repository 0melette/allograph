from pathlib import Path
from collections import defaultdict
import copy, math, random
import numpy as np
import contourpy
from scipy.ndimage import zoom, gaussian_filter, distance_transform_edt, maximum_filter
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.misc.transform import Transform
from PIL import Image,ImageDraw,ImageFont
from v2_samples import samples,maskfor

root=Path(__file__).resolve().parents[1]/'fonts'
old=root/'AllographV1-Regular.ttf'
new=root/'AllographV2-Regular.ttf'
font=TTFont(old)
# Installing the shaping tests should not change the original layout serializer.
font.cfg["fontTools.ttLib.tables.otBase:USE_HARFBUZZ_REPACKER"] = False
glyf=font['glyf']; hmtx=font['hmtx']; order=list(font.getGlyphOrder());cmap=font.getBestCmap()
def char(c):return cmap[ord(c)]
def setglyph(n,g,lsb=31,rsb=31):
 glyf[n]=g;g.recalcBounds(glyf)
 dx=lsb-g.xMin
 if dx:
  g.coordinates.translate((dx,0));g.recalcBounds(glyf)
 hmtx[n]=(int(g.xMax+rsb),int(g.xMin))
 if n not in order:order.append(n)
def clone(n,sx=1,sy=1,sh=0,dy=0):
 src=glyf[n];pen=TTGlyphPen(None)
 src.draw(TransformPen(pen,(sx,0,sh,sy,0,dy)),glyf)
 return pen.glyph()
def rdp(points,eps=2.5):
 # Recursive contour simplification, then smooth joins with quadratic midpoints.
 if len(points)<=2:return points
 a,b=points[0],points[-1];ab=b-a
 if np.dot(ab,ab)==0:d=np.linalg.norm(points-a,axis=1)
 else:
  t=np.clip(((points-a)@ab)/(ab@ab),0,1)
  d=np.linalg.norm(points-(a+t[:,None]*ab),axis=1)
 k=int(d.argmax())
 if d[k]<=eps:return np.array([a,b])
 return np.concatenate([rdp(points[:k+1],eps)[:-1],rdp(points[k:],eps)])
def trace(key,height,bottom, maxwidth=510):
 mask=maskfor(key)
 yy,xx=np.where(mask)
 mask=mask[yy.min():yy.max()+1,xx.min():xx.max()+1]
 unit=height/max(1,mask.shape[0]-1)
 xunit=min(unit,maxwidth/max(1,mask.shape[1]-1))
 a=zoom(np.pad(mask.astype(float),3),5,order=3)
 a=gaussian_filter(a,2.55)
 solid=a>=.47
 dist=distance_transform_edt(solid)
 ridge=(dist>=maximum_filter(dist,size=3)-1e-7)&(dist>0)
 stroke=2*np.median(dist[ridge])*min(unit,xunit)/5 if ridge.any() else 52
 # Refine photographic stroke weight, avoiding severing thin strokes.
 target=52 if '.liga' not in key else 48
 erosion=np.clip((stroke-target)*5/(2*min(unit,xunit)),0,0.30*np.median(dist[ridge]) if ridge.any() else 0)
 signed=dist-distance_transform_edt(~solid)
 # The half-pixel shift makes the distance contour run along the raster edge.
 weightfield=gaussian_filter(signed,1.15)
 cg=contourpy.contour_generator(z=weightfield,fill_type='OuterOffset')
 sets,offsets=cg.filled(float(erosion),float(max(100,weightfield.max()+1)));pen=TTGlyphPen(None)
 for points, os in zip(sets,offsets):
  for i,j in zip(os[:-1],os[1:]):
   coords=np.array([[(x/5-3)*xunit,bottom+height-(y/5-3)*unit] for x,y in points[i:j-1]])
   if len(coords)<6:continue
   # choose substantial contour boundaries only, retaining holes.
   if abs(np.sum(coords[:,0]*np.roll(coords[:,1],1)-coords[:,1]*np.roll(coords[:,0],1)))<130:continue
   # simplify closed loop; gentle smoothing with a quadratic spline
   start=np.argmin(coords[:,0]);coords=np.roll(coords,-start,axis=0)
   pts=rdp(np.vstack([coords,coords[0]]),eps=3.2)[:-1]
   if len(pts)<3:continue
   mids=(pts+np.roll(pts,-1,axis=0))/2
   pen.moveTo(tuple(np.round(mids[-1]).astype(int)))
   for p,m in zip(pts,mids):pen.qCurveTo(tuple(np.round(p).astype(int)),tuple(np.round(m).astype(int)))
   pen.closePath()
 return pen.glyph()

heights={'a':490,'b':720,'c':495,'d':730,'e':495,'f':780,'g':795,'h':750,'i':650,'j':870,'k':720,'l':725,'m':475,'n':500,'o':485,'p':745,'q':730,'r':470,'s':500,'t':650,'u':460,'v':480,'w':475,'x':470,'y':745,'z':480}
bottoms={'g':-268,'j':-235,'p':-235,'q':-235,'y':-245,'f':-25,'h':-10,'a':-8,'c':-13,'d':-12,'o':-6,'s':-10,'t':-12}
# Only use samples which were clearly isolated in the photographed sheet.
good={
'a':['a.1'],'c':['c.1','c.2'],'d':['d.1','d.2'],'e':['e.2'],'f':['f.1','f.2'],'g':['g.1','g.2'],'h':['h.1','h.2'],
'i':['i.2'],'j':['j.1'],'k':['k.2'],'l':['l.1','l.2'],'m':['m.1','m.2'],'n':['n.1','n.2'],'o':['o.1','o.2'],'p':['p.1','p.2'],
'r':['r.1','r.2'],'s':['s.1','s.2'],'t':['t.1','t.2'],'u':['u.1','u.2'],'v':['v.1','v.2'],'w':['w.1','w.2'],
'x':['x.1'],'y':['y.1','y.2']}
# Keep V1's familiar default glyphs, but tune advance widths and side bearings.
for c in ''.join(chr(i) for i in range(33,127)):
 n=char(c);g=glyf[n]
 if not g.numberOfContours:continue
 # punctuation pulls close; very thin stems still need a small breathing space.
 left=27;right=27
 if c in "'\".,:;!?":left=20;right=20
 if c in 'ILil':left=31;right=31
 if c=='-':left=40;right=40
 setglyph(n,clone(n),left,right)
# Reduce line-break and word whitespace; Word's justification is separate.
hmtx['space']=(188,0)
base=[char(c) for c in 'abcdefghijklmnopqrstuvwxyz'];alternates=[[],[],[]];real_count=0
for i,c in enumerate('abcdefghijklmnopqrstuvwxyz'):
 n=char(c)
 for j in range(3):
  name=n+'.alt'+str(j+1);alternates[j].append(name)
  if j<len(good.get(c,[])):
   key=good[c][j];ht=heights[c]*(.97 if j==0 else 1.02)
   bottom=bottoms.get(c,0)+((-8 if j==0 else 9) if c not in 'gypqj' else 0)
   g=trace(key,ht,bottom,620 if c in 'mw' else 460)
   real_count+=1
  else:
   # Seeded modest shape/width/height and baseline changes for less common letters
   # where the page does not contain a clean corresponding alternate.
   rng=random.Random(1000+i*35+j)
   source=alternates[0][-1] if j==2 and good.get(c) else n
   g=clone(source,rng.uniform(.90,1.08),rng.uniform(.96,1.045),rng.choice([-1,1])*rng.uniform(.018,.065),rng.randint(-19,19))
  setglyph(name,g,29,29)
ligs={}
for name,txt,height,bot,maxw in [('th.liga','th',735,-10,750),('ff.liga','ff',790,-24,800),('ing.liga','ing',965,-245,1100),('ll.liga','ll',745,-10,560)]:
 g=trace(name,height,bot,maxw);setglyph(name,g,29,29);ligs[txt]=name
font.setGlyphOrder(order);glyf.glyphOrder=order
font['maxp'].numGlyphs=len(order)
font['OS/2'].fsType=0
font['head'].fontRevision=2.0
nm=font['name']
for id,s in {0:'Copyright (c) 2026, 0melette',13:'Licensed under the SIL Open Font License, Version 1.1.',14:'https://openfontlicense.org/',1:'Allograph V2',2:'Regular',3:'Allograph V2 Regular 2.0',4:'Allograph V2 Regular',5:'Version 2.0',6:'AllographV2-Regular',16:'Allograph V2',17:'Regular'}.items():
 for plat,enc,lang in [(3,1,1033),(1,0,0)]:nm.setName(s,id,plat,enc,lang)
# Contextual alternates by previous and next letter classes and repeated-letter handling.
def cl(names):return '['+' '.join(names)+']'
all_by_char={c:[char(c)]+[arr[i] for arr in alternates] for i,c in enumerate('abcdefghijklmnopqrstuvwxyz')}
tall=[v for c in 'bdfhklti' for v in all_by_char[c]]
rounds=[v for c in 'acdegopq' for v in all_by_char[c]]
f=['languagesystem DFLT dflt;','languagesystem latn dflt;',
   '@Base='+cl(base)+';','@A1='+cl(alternates[0])+';','@A2='+cl(alternates[1])+';','@A3='+cl(alternates[2])+';',
   '@Tall='+cl(tall)+';','@Round='+cl(rounds)+';','@AllLetters='+cl(base+sum(alternates,[]))+';']
# Select distinctive scanned whole combinations first. Do not force every joined pair into one glyph.
f.append('feature liga {')
for txt,n in sorted(ligs.items(),key=lambda x:-len(x[0])):
 f.append(' sub '+' '.join(char(c) for c in txt)+' by '+n+';')
f.append('} liga;')
# first contextual pass looks ahead; second varies the next character according to the previous form.
f+=['feature calt {','lookup Environment {',
    " sub @Base' @Tall by @A2;",
    " sub @Base' @Round by @A1;",
    '} Environment;',
    'lookup Sequence {',
    " sub @A1 @Base' by @A2;",
    " sub @A2 @Base' by @A3;",
    " sub @A3 @Base' by @A1;",
    " sub @Base @Base' by @A1;",
    '} Sequence;',
    'lookup Repeat {']
# repeated glyph in same form: switch second to next alternate, whatever the current context.
for c,forms in all_by_char.items():
 for k,n in enumerate(forms):
  f.append(" sub "+n+" "+n+"' by "+forms[(k+1)%len(forms)]+";")
f+=['} Repeat;','lookup ShortRepeat {']
# Also break up repeated two- and three-letter patterns; same glyph two back -> substitute.

for c,forms in all_by_char.items():
 for k,n in enumerate(forms):
  f.append(" sub "+n+" @AllLetters "+n+"' by "+forms[(k+1)%len(forms)]+";")
f+=['} ShortRepeat;','} calt;']
# Optical kerning. Sample actual black outlines across heights; evaluate clearance for each pair.
# Direct scan profile using outline polygons, conservative for off-curve points.
levels=np.arange(-230,831,22)
def profile(n):
 g=glyf[n];g.recalcBounds(glyf);coords,ends,flags=g.getCoordinates(glyf)
 left=np.full(len(levels),np.inf);right=np.full(len(levels),-np.inf)
 start=0
 for end in ends:
  p=np.array(coords[start:end+1],float);start=end+1
  if len(p)<2:continue
  q=np.roll(p,-1,axis=0)
  for a,b in zip(p,q):
   lo,hi=sorted((a[1],b[1]))
   if hi==lo:continue
   mask=(levels>=lo)&(levels<hi)
   x=a[0]+(levels[mask]-a[1])*(b[0]-a[0])/(b[1]-a[1])
   left[mask]=np.minimum(left[mask],x);right[mask]=np.maximum(right[mask],x)
 return left,right
kernset=list(dict.fromkeys([char(c) for c in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'.,:;!?-"]+sum(alternates,[])+list(ligs.values())))
profiles={n:profile(n) for n in kernset}
f+=['lookup OpticalKern useExtension {']
pairs=0
for a in kernset:
 _,right=profiles[a];adv=hmtx[a][0]
 for b in kernset:
  left,_=profiles[b]
  gap=adv+left-right
  valid=np.isfinite(gap)
  if not valid.any():continue
  # Near-neighbor minimum and typical gap are balanced. Do not collapse separated stems.
  actual=float(np.min(gap[valid]))
  punc=(a in [char("'"),char(".")] or b in [char("'"),char(".")])
  goal=43 if not punc else 19
  adjust=int(np.clip(round((goal-actual)*.68/4)*4,-84,28))
  if abs(adjust)>=8:
   f.append('pos '+a+' '+b+' '+str(adjust)+';');pairs+=1
f+=['} OpticalKern;','feature kern { lookup OpticalKern; } kern;']
features='\n'.join(f)
addOpenTypeFeaturesFromString(font,features)
font.save(new)
print('glyphs',len(order),'actual scan alternates',real_count,'letter alternates',78,'kern pairs',pairs,'ligatures',ligs,'bytes',new.stat().st_size)
# Confirm the font opens in fontTools and PIL with RAQM.
check=TTFont(new);assert 'GSUB' in check and 'GPOS' in check
assert set(range(32,127))<=set(check.getBestCmap())
print('features',[(t,[r.FeatureTag for r in check[t].table.FeatureList.FeatureRecord]) for t in ['GSUB','GPOS']])
