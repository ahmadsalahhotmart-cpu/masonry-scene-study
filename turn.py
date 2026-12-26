# turn.py PRODUCT : one product on an invisible floor, a full turn in 48 pictures with a see-through background (soft shadow kept).
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from base import *
FI=.0030 if LQ else .0016; N=48; K=SHOT; r=sc.render; r.resolution_x=r.resolution_y=900; r.film_transparent=True; r.image_settings.file_format='WEBP'; r.image_settings.color_mode='RGBA'; r.image_settings.quality=86; r.use_motion_blur=False; r.use_persistent_data=True
grad('e8edf2','fff6ea','b9b2a8',.55); H=D.objects.new('Turn',None); sc.collection.objects.link(H)
def own(o): o.parent=H; return o
def prism(nm,pts,L,m,bev=.006):
    """a drawn end profile (y,z) pushed along x"""
    bm=bmesh.new(); f=bm.faces.new([bm.verts.new((-L/2,y,z)) for y,z in pts]); e=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,vec=(L,0,0),verts=[v for v in e['geom'] if isinstance(v,bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bmesh.ops.bevel(bm,geom=[q for q in bm.edges if q.calc_face_angle(0)>.4],offset=bev,segments=3,profile=.5,affect='EDGES'); me=D.meshes.new(nm); bm.to_mesh(me); bm.free(); me.shade_smooth(); me.set_sharp_from_angle(angle=.7); return ob(nm,me,m)
def smooth(nm,a,b):
    g=G(nm); n=g.noise(4,7,.65); p=g.rng(g.noise(60,3,.5),.66,.74); c=g.mix(g.rng(n,.3,.7),a,b); c=g.mix(g.mul(p,.6),c,tuple(x*.4 for x in a)); g.bsdf(c,0.,.86,g.bump(g.add(g.mul(n,.004),g.mul(p,-.004)),1.,.7),spec=.35); return g.m
cem=lambda t=True:concrete('Cem','cement',t); vol=lambda t=True:concrete('Vol','volcanic',t); rad=.30; hgt=.10
if K[0] in 'cv' and K[1:] in CELLS: own(inst(block_mesh(K[1:],FI),cem() if K[0]=='c' else vol(),(0,0,.1)))
elif K=='damok':    # solid tongue-and-groove block, stands on its bed
    w=.10; g_=.018; me=prism('Dm',[(-.2,0),(.2,0),(.2,.2),(-.2,.2)],w,None,.002); D.objects.remove(me)
    pts=[(-.05,-.2),(-.018,-.2),(-.010,-.2+g_),(.010,-.2+g_),(.018,-.2),(.05,-.2),(.05,.2),(.018,.2),(.010,.2+g_),(-.010,.2+g_),(-.018,.2),(-.05,.2)]; o=prism('Dm',pts,.2,None,.0025); o.rotation_euler=(0,math.pi/2,0); o.location=(0,0,.1); bpy.context.view_layer.update(); o.data.transform(o.matrix_world); o.matrix_world=Matrix(); m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=FI; s=o.modifiers.new('s','SMOOTH'); s.factor=.5; s.iterations=2; o.data.materials.append(vol()); own(o)
elif K=='curb': own(prism('Curb',[(-.075,0),(.075,0),(.075,.30),(-.02,.30),(-.075,.235)],.50,smooth('CurbM',(.30,.295,.285),(.46,.45,.435)),.007)); rad=.42; hgt=.15
elif K=='stop':
    m=smooth('StopM',(.33,.325,.31),(.50,.49,.47)); o=prism('Stop',[(-.085,0),(.085,0),(.055,.115),(-.055,.115)],1.15,m,.012); own(o); y=mat('Yel','e2a417',.6); rad=.82; hgt=.06
    for x in(-.40,0,.40): own(prism('Band',[(-.0862,.001),(.0862,.001),(.0562,.1162),(-.0562,.1162)],.13,y,.0118)).location.x=x
    for x in(-.52,.52): own(cyl('Pin',(x,0,.112),.016,.012,'Z',mat('PinM','2a2a2a',.6,.6),24))
elif K=='lintel':
    m=smooth('LinM',(.34,.33,.315),(.52,.505,.48)); st=mat('Steel','7a6a5d',.5,.8); rad=.72; hgt=.13
    for i,(x,y,z) in enumerate(((0,-.105,0),(0,.105,0),(.05,0,.142))): own(prism(f'L{i}',[(-.095,0),(.095,0),(.095,.135),(-.095,.135)],1.05,m,.006)).location=(x,y,z); [own(cyl('Rb',(x+s*.53,y+dy,z+.04),.006,.05,'X',st,12)) for s in(-1,1) for dy in(-.055,0,.055)]
elif K=='rebar':
    g=G('Reb'); x,y,z=g.xyz(); n=g.noise(9,6,.7); g.bsdf(g.mix(g.rng(n,.38,.66),(.075,.07,.068),(.20,.115,.075)),g.rng(n,.40,.66,.9,.25),g.rng(n,.4,.66,.36,.8),g.bump(g.mul(g.ma('PINGPONG',g.add(x,g.mul(y,.35)),.006),1.),1.,1.)); rad=.62; hgt=.09; k=0
    for j in range(5):
        for i in range(8-j): own(cyl('Bar',(.02*math.sin(k*2.1),(i-(7-j)/2)*.0335,.017+j*.029),.0162,.95,'X',g.m,20)); k+=1
    for x in(-.28,.28): own(cyl('Tie',(x,0,.075),.0,.0001,'X',g.m,6))
elif K=='mesh':
    m=mat('Wire','4c4f51',.42,.85); rad=.62; hgt=.05
    for s in range(9):
        z=.004+s*.013; [own(cyl('Wx',(0,-.4+.16*i,z),.0032,.86,'X',m,8)) for i in range(6)]; [own(cyl('Wy',(-.4+.16*i,0,z+.006),.0032,.86,'Y',m,8)) for i in range(6)]
fl=plane('Catch',(0,0,0),14,14,mat('CatchM','cfc9be',.9),'Z'); fl.is_shadow_catcher=True; s=rad/.30
area('Key',(-1.0*s,-1.1*s,1.5*s),(0,0,hgt),62*s*s,'fff2df',.7*s); area('Rim',(1.3*s,.9*s,.9*s),(0,0,hgt),36*s*s,'dff3f0',.5*s); area('Soft',(.7*s,-1.7*s,.8*s),(0,0,hgt),16*s*s,'ffffff',1.6*s)
el=math.radians(33); d=2.55*s; C=cams([(0,(0,-d*math.cos(el),hgt+d*math.sin(el)),(0,0,hgt*.92),100,14)],off=[(0,0,0)],offP=[(0,0,0)]); C(0); bpy.context.view_layer.update()
d_=frames_dir('t_'+K); a=sys.argv; S=range(0,N) if '--still' not in a else [int(q) for q in a[a.index('--still')+1].split(',')]
if '--still' in a: r.resolution_percentage=int(float(os.environ.get('SCALE','.5'))*100)
for f in S:
    H.rotation_euler=(0,0,math.radians(-32)+2*math.pi*f/N); t0=time.time(); sc.render.filepath=f'{d_}/{f:02d}.webp'; bpy.ops.render.render(write_still=True); print('STILL',K,f,round(time.time()-t0,1),flush=True)
