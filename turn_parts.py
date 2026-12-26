# turn_parts.py : cast profiles shared by the turntables and the scenes
from base import *
def prism(nm,pts,L,m,bev=.006):
    """a drawn end profile (y,z) pushed along x"""
    bm=bmesh.new(); f=bm.faces.new([bm.verts.new((-L/2,y,z)) for y,z in pts]); e=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,vec=(L,0,0),verts=[v for v in e['geom'] if isinstance(v,bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bmesh.ops.bevel(bm,geom=[q for q in bm.edges if q.calc_face_angle(0)>.4],offset=bev,segments=3,profile=.5,affect='EDGES'); me=D.meshes.new(nm); bm.to_mesh(me); bm.free(); me.shade_smooth(); me.set_sharp_from_angle(angle=.7); return ob(nm,me,m)
def smooth(nm,a,b):
    g=G(nm); n=g.noise(4,7,.65); p=g.rng(g.noise(60,3,.5),.66,.74); c=g.mix(g.rng(n,.3,.7),a,b); c=g.mix(g.mul(p,.6),c,tuple(x*.4 for x in a)); g.bsdf(c,0.,.86,g.bump(g.add(g.mul(n,.004),g.mul(p,-.004)),1.,.7),spec=.35); return g.m
def damok(m,fi=.0030):
    g_=.018; pts=[(-.05,-.2),(-.018,-.2),(-.010,-.2+g_),(.010,-.2+g_),(.018,-.2),(.05,-.2),(.05,.2),(.018,.2),(.010,.2+g_),(-.010,.2+g_),(-.018,.2),(-.05,.2)]; o=prism('Dm',pts,.2,m,.0025); o.data.transform(Matrix.Rotation(math.pi/2,4,'Z')@Matrix.Rotation(math.pi/2,4,'Y')); return o
