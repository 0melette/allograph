import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from scipy.ndimage import label, zoom, gaussian_filter
import contourpy
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from font_samples import samples, maskfor
from matplotlib.path import Path as MPath

out=Path(__file__).resolve().parents[1]/'fonts';out.mkdir(exist_ok=True)
# Pen strokes modelled on the sample, for characters absent from the notebook.
P={
'l':'65,735 70,514 80,224 77,0','w':'22,444 43,259 93,35 162,274 211,48 278,164 328,443','j':'92,665 104,648;111,478 93,278 86,65 61,-126 -18,-218 -86,-184',
'q':'250,424 189,485 87,447 39,322 55,185 118,148 216,237 251,408;252,441 236,206 224,-224',
'x':'20,467 110,325 204,170 265,16;271,462 175,292 80,133 14,33',
'z':'25,457 125,474 273,461 187,329 97,173 26,19 161,4 284,18',
'F':'65,-8 47,329 57,672 256,685 371,705;63,363 193,346 303,325',
'G':'410,590 335,668 224,702 115,620 53,431 43,222 109,67 240,11 383,98 409,311 245,321',
'J':'79,686 246,678 326,692;254,687 246,465 253,234 206,45 105,-10 38,62 13,164',
'K':'55,-9 61,363 53,701;341,695 210,536 80,348 210,191 355,16',
'N':'55,-5 65,331 57,705 192,493 305,220 357,25 373,386 370,704',
'O':'205,694 102,649 39,472 36,254 106,69 222,0 338,83 389,286 378,512 317,663 205,694',
'Q':'205,694 102,649 39,472 36,254 106,69 222,0 338,83 389,286 378,512 317,663 205,694;240,180 326,98 424,-32',
'R':'54,-4 64,340 60,682 173,699 304,664 344,511 273,417 67,370;176,387 260,229 359,15',
'U':'55,692 50,410 69,173 139,37 234,4 326,80 365,270 358,701',
'V':'33,694 96,455 166,218 219,5 294,291 391,690',
'W':'25,691 82,353 143,19 239,426 302,34 382,277 463,698',
'X':'30,700 154,447 284,208 370,3;371,699 237,443 86,191 20,5',
'Y':'18,687 118,473 211,332 324,542 386,694;211,332 203,125 209,-12',
'Z':'31,682 202,701 382,684 261,469 106,195 16,10 194,4 378,23',
'0':'184,695 92,640 44,493 39,254 102,63 189,-9 284,55 336,270 324,491 274,650 184,695',
'1':'53,531 133,621 194,696 190,411 182,13;69,7 295,8',
'2':'36,569 85,663 192,695 294,657 320,552 275,425 180,289 44,17 185,3 327,19',
'3':'31,599 106,679 231,686 306,599 277,478 180,354 265,371 333,271 302,114 198,30 69,13 26,70',
'4':'230,692 138,493 27,253 335,271;247,704 244,376 250,6',
'5':'310,687 164,696 65,658 48,385 171,423 283,359 324,209 271,74 163,2 39,43',
'6':'291,657 207,688 106,607 52,411 55,201 129,44 221,2 313,95 326,247 250,369 144,358 61,262',
'7':'29,688 197,699 338,682 224,460 151,214 107,4;82,390 291,394',
'8':'178,695 91,649 64,552 121,448 240,337 311,218 292,93 194,5 83,27 39,134 83,253 212,372 301,485 305,610 237,684 178,695',
'9':'308,417 223,350 104,370 39,485 62,620 154,690 260,673 319,545 316,287 253,88 166,12 68,37',
'.':'50,25 58,29',',':'83,51 68,-26 36,-112',':':'55,374 60,378;56,65 63,70',';':'58,380 65,383;83,63 68,-19 36,-105',
'!':'70,695 63,422 79,175;76,29 82,34','?':'25,549 65,653 154,691 248,657 284,553 220,437 167,349 165,190;164,28 171,31',
"'":'56,698 51,556','"':'55,701 47,553;153,695 145,558',
'(':'170,747 96,584 45,347 47,115 127,-156',')':'35,747 106,571 155,334 150,109 73,-153',
'[':'154,742 53,736 49,319 61,-150 166,-151',']':'28,742 141,740 150,318 138,-148 27,-152',
'{':'193,749 112,725 103,538 88,398 31,342 88,280 108,133 103,-92 186,-149',
'}':'30,750 110,724 120,536 133,398 190,341 132,277 114,133 120,-91 38,-150',
'+':'40,308 173,313 308,305;174,465 168,313 180,150',
'=':'40,365 304,371;33,219 298,227',
'_':'9,-66 166,-69 329,-57','/':'25,-119 183,341 311,750',chr(92):'52,750 181,324 304,-117',
'*':'151,701 155,439;36,628 260,508;258,639 40,504',
'&':'325,20 233,160 125,304 64,452 70,599 165,684 240,608 219,491 102,338 38,178 61,60 153,10 267,99 317,239',
'@':'312,434 247,481 165,405 147,270 221,204 303,292 315,449 313,203 373,182 443,287 440,476 354,633 216,684 92,593 34,411 49,209 144,57 295,13 407,64',
'#':'128,676 81,13;284,675 238,10;22,467 351,476;12,232 338,244',
'$':'304,584 198,657 91,605 51,478 129,364 259,292 311,177 272,65 142,21 39,86;176,747 164,-64',
'%':'26,23 351,698;101,680 48,637 33,544 86,492 137,544 139,631 101,680;282,207 234,161 231,67 280,20 332,65 332,159 282,207',
'^':'34,397 171,665 298,411',chr(96):'31,724 107,613','~':'31,301 104,362 182,302 256,254 328,318',
'<':'290,484 36,308 292,121','>':'35,484 288,308 31,123','|':'55,749 50,337 58,-151',
'–':'25,306 349,308','—':'25,307 579,302','•':'70,326 81,333','…':'41,30 49,33;149,30 157,33;257,29 265,32',
}
def cleaned(c):
 box=samples[c];m=maskfor(box).copy()
 if c=='v':m[:,-3:]=False
 if c=='P':m[:,-3:]=False
 if c=='r':m[:,:1]=False
 labs,num=label(m,np.ones((3,3)))
 counts=np.bincount(labs.ravel());counts[0]=0
 keep=np.argsort(counts)[-(2 if c=='i' else 1):]
 m=np.isin(labs,keep)&(labs!=0)
 y,x=np.where(m)
 return m[min(y):max(y)+1,min(x):max(x)+1]
def contours(mask, px_to_unit, xoffset, ytop):
 a=zoom(np.pad(mask.astype(float),2),4,order=3)
 a=gaussian_filter(a,2.25 if px_to_unit>12 else 1.45)
 cg=contourpy.contour_generator(z=a,fill_type='OuterOffset')
 points,offsets=cg.filled(.46,2.0)
 pen=TTGlyphPen(None)
 for ps,oset in zip(points,offsets):
  for start,end in zip(oset[:-1],oset[1:]):
   raw=ps[start:end-1]
   xy=np.array([(xoffset+(x/4-2)*px_to_unit,ytop-(y/4-2)*px_to_unit) for x,y in raw])
   if len(xy)<3:continue
   path=MPath(np.vstack([xy,xy[0]]),[MPath.MOVETO]+[MPath.LINETO]*(len(xy)-1)+[MPath.CLOSEPOLY])
   pth=path.cleaned(simplify=True,curves=False)
   arr=[]
   for pt,code in zip(pth.vertices,pth.codes):
    if code in (MPath.MOVETO,MPath.LINETO):
     q=(round(pt[0]),round(pt[1]))
     if not arr or q!=arr[-1]:arr.append(q)
   if len(arr)<3:continue
   pen.moveTo(arr[0])
   for q in arr[1:]:pen.lineTo(q)
   pen.closePath()
 return pen.glyph()
def interpolate(pts):
 if len(pts)<3:return pts
 a=np.array(pts,float);res=[]
 for j in range(len(a)-1):
  p0=a[max(0,j-1)];p1=a[j];p2=a[j+1];p3=a[min(len(a)-1,j+2)]
  for t in np.linspace(0,1,13,endpoint=False):
   m1=(p2-p0)*.26;m2=(p3-p1)*.26
   res.append(tuple((2*t**3-3*t**2+1)*p1+(t**3-2*t**2+t)*m1+(-2*t**3+3*t**2)*p2+(t**3-t**2)*m2))
 res.append(tuple(a[-1]));return res
def draw_manual(c):
 strokes=[[tuple(map(int,p.split(','))) for p in st.split()] for st in P[c].split(';')]
 minx=min(p[0] for st in strokes for p in st)-32;maxx=max(p[0] for st in strokes for p in st)+32
 miny=min(p[1] for st in strokes for p in st)-32;maxy=max(p[1] for st in strokes for p in st)+32
 scale=4
 canvas=Image.new('L',(math.ceil((maxx-minx)/scale)+1,math.ceil((maxy-miny)/scale)+1),0);d=ImageDraw.Draw(canvas)
 for st in strokes:
  pts=[((x-minx)/scale,(maxy-y)/scale) for x,y in interpolate(st)]
  width=round((51 if c not in '?!.:;' else 46)/scale)
  d.line(pts,fill=255,width=width,joint='curve')
  for x,y in (pts[0],pts[-1]):d.ellipse([x-width/2,y-width/2,x+width/2,y+width/2],fill=255)
 m=np.array(canvas)>127
 yy,xx=np.where(m);m=m[yy.min():yy.max()+1,xx.min():xx.max()+1]
 return contours(m,scale,36,maxy-yy.min()*scale),round(m.shape[1]*scale+75)

heights={'a':490,'b':735,'c':500,'d':725,'e':515,'f':775,'g':775,'h':750,'i':650,'k':735,'l':725,'m':470,'n':495,'o':475,'p':760,'r':455,'s':485,'t':680,'u':460,'v':475,'w':455,'y':735,'A':720,'B':730,'C':700,'D':740,'E':700,'H':750,'I':760,'L':675,'M':770,'P':740,'S':705,'T':690,'-':95}
baselines={'g':-245,'p':-234,'y':-235,'b':-12,'c':-15,'d':-8,'e':-12,'f':-36,'h':-10,'i':-5,'s':-15,'t':-10,'D':-35,'P':-24,'-':278,'A':-7,'w':10}
glyphs={};metrics={};cmap={}
def add(n,g,w):glyphs[n]=g;metrics[n]=(max(1,int(w)),0)
def blank():return TTGlyphPen(None).glyph()
add('.notdef',blank(),500);add('space',blank(),230);cmap[32]='space'
for code in list(range(33,127))+[8211,8212,8226,8230]:
 c=chr(code);n='uni%04X'%code;cmap[code]=n
 if c in samples and c not in ['l','w']:
  m=cleaned(c);scale=heights[c]/max(1,m.shape[0]-1)
  maxwidth=610 if c in ['m','w'] else 570 if c.isupper() else 440
  if m.shape[1]*scale>maxwidth:m=zoom(m.astype(float),(1,maxwidth/(m.shape[1]*scale)),order=1)>.5
  g=contours(m,scale,36,baselines.get(c,0)+heights[c])
  add(n,g,round(m.shape[1]*scale+74))
 else:
  g,w=draw_manual(c);add(n,g,w)
for code,src in {160:32,8216:39,8217:39,8220:34,8221:34,8722:45}.items():cmap[code]=cmap[src]
fb=FontBuilder(1000,isTTF=True)
fb.setupGlyphOrder(list(glyphs));fb.setupCharacterMap(cmap);fb.setupGlyf(glyphs)
glyf=fb.font['glyf']
for n,g in glyphs.items():
 if g.numberOfContours>0:
  g.recalcBounds(glyf);metrics[n]=(metrics[n][0],g.xMin)
fb.setupHorizontalMetrics(metrics);fb.setupHorizontalHeader(ascent=900,descent=-300,lineGap=115)
fb.setupNameTable({'familyName':'Allograph V1','styleName':'Regular','uniqueFontIdentifier':'Allograph V1 Regular 1.0','fullName':'Allograph V1 Regular','psName':'AllographV1-Regular','version':'Version 1.0','copyright':'Copyright (c) 2026, 0melette','licenseDescription':'Licensed under the SIL Open Font License, Version 1.1.','licenseInfoURL':'https://openfontlicense.org/'})
fb.setupOS2(sTypoAscender=900,sTypoDescender=-300,sTypoLineGap=115,usWinAscent=950,usWinDescent=325,sxHeight=490,sCapHeight=720,usWeightClass=400,usWidthClass=4,fsType=0)
fb.setupPost();fb.setupMaxp()
path=out/'AllographV1-Regular.ttf';fb.save(path)
tt=TTFont(path);assert all(ord(c) in tt.getBestCmap() for c in map(chr,range(32,127)))
print(path, path.stat().st_size, 'glyphs:',len(tt.getGlyphOrder()))
