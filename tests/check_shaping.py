from pathlib import Path
from PIL import Image,ImageFont,ImageDraw,features
from fontTools.ttLib import TTFont
import ctypes as c
from ctypes.util import find_library
out=Path(__file__).resolve().parents[1]/'fonts'
v1=out/'AllographV1-Regular.ttf'
v2=out/'AllographV2-Regular.ttf'

# Query actual shaping via the installed HarfBuzz C API.
hb=c.CDLL(find_library('harfbuzz'))
def api(name,ret,args):
 f=getattr(hb,name);f.restype=ret;f.argtypes=args;return f
P=c.c_void_p
create_blob=api('hb_blob_create_from_file',P,[c.c_char_p])
face_new=api('hb_face_create',P,[P,c.c_uint])
font_new=api('hb_font_create',P,[P])
otfunc=api('hb_ot_font_set_funcs',None,[P])
create_buf=api('hb_buffer_create',P,[])
addtext=api('hb_buffer_add_utf8',None,[P,c.c_char_p,c.c_int,c.c_uint,c.c_int])
guess=api('hb_buffer_guess_segment_properties',None,[P])
shape=api('hb_shape',None,[P,P,P,c.c_uint])
class GlyphInfo(c.Structure):
 _fields_=[('codepoint',c.c_uint32),('mask',c.c_uint32),('cluster',c.c_uint32),('var1',c.c_uint32),('var2',c.c_uint32)]
class GlyphPos(c.Structure):
 _fields_=[('x_advance',c.c_int32),('y_advance',c.c_int32),('x_offset',c.c_int32),('y_offset',c.c_int32),('var',c.c_uint32)]
get_info=api('hb_buffer_get_glyph_infos',c.POINTER(GlyphInfo),[P,c.POINTER(c.c_uint)])
get_pos=api('hb_buffer_get_glyph_positions',c.POINTER(GlyphPos),[P,c.POINTER(c.c_uint)])
def hbshape(p,text):
 blob=create_blob(str(p).encode());face=face_new(blob,0);fo=font_new(face);otfunc(fo);buf=create_buf()
 raw=text.encode();addtext(buf,raw,len(raw),0,len(raw));guess(buf);shape(fo,buf,None,0)
 count=c.c_uint();info=get_info(buf,c.byref(count));pos=get_pos(buf,c.byref(count));names=TTFont(p).getGlyphOrder()
 return [names[info[i].codepoint] for i in range(count.value)],sum(pos[i].x_advance for i in range(count.value))
for s in ['banana haha minimum','the different letters','handwriting','nnnnnnnn','tomorrow morning']:
 print(repr(s))
 for p in [v1,v2]:
  glyphs,width=hbshape(p,s);print(p.name,width,glyphs)
g,_=hbshape(v2,'nnnnnnnn');assert len(set(g))>=3
g,_=hbshape(v2,'the different handwriting');assert 'th.liga' in g and 'ff.liga' in g and 'ing.liga' in g

g,_=hbshape(v2,'haha')
assert g[0]!=g[2] and g[1]!=g[3], 'A repeated two-letter pattern should vary'
_,width1=hbshape(v1,'handwriting')
_,width2=hbshape(v2,'handwriting')
assert width2!=width1
for path,count in [(v1,100),(v2,182)]:
    ft=TTFont(path)
    assert len(ft.getGlyphOrder())==count
    assert set(range(32,127))<=set(ft.getBestCmap())
print('PASS: font coverage, alternate selection, ligatures and different advances')
