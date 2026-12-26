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
if K[0]=='m' and K[1:].isdigit():
    import stock; O_,rad,hgt=stock.build(K); bpy.context.view_layer.update(); [setattr(o,'parent',H) for o in O_ if o.parent is None]
elif K[0] in 'cv' and K[1:] in CELLS: own(inst(block_mesh(K[1:],FI),cem() if K[0]=='c' else vol(),(0,0,.1)))
elif K=='damok':    # solid tongue-and-groove block, stands on its bed
    w=.10; g_=.018; me=prism('Dm',[(-.2,0),(.2,0),(.2,.2),(-.2,.2)],w,None,.002); D.objects.remove(me)
    pts=[(-.05,-.2),(-.018,-.2),(-.010,-.2+g_),(.010,-.2+g_),(.018,-.2),(.05,-.2),(.05,.2),(.018,.2),(.010,.2+g_),(-.010,.2+g_),(-.018,.2),(-.05,.2)]; o=prism('Dm',pts,.2,None,.0025); o.rotation_euler=(0,math.pi/2,0); o.location=(0,0,.1); bpy.context.view_layer.update(); o.data.transform(o.matrix_world); o.matrix_world=Matrix(); m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=FI; s=o.modifiers.new('s','SMOOTH'); s.factor=.5; s.iterations=2; o.data.materials.append(vol()); own(o)
elif K=='curb': own(prism('Curb',[(-.075,0),(.075,0),(.075,.30),(-.02,.30),(-.075,.235)],.50,smooth('CurbM',(.30,.295,.285),(.46,.45,.435)),.007)); rad=.35; hgt=.15
elif K=='stop':
    m=smooth('StopM',(.31,.31,.30),(.47,.465,.45)); rad=.64; hgt=.06
    for i,y in enumerate((-.13,.13)):
        o=prism(f'Stop{i}',[(-.10,0),(.10,0),(.10,.065),(.055,.125),(-.055,.125),(-.10,.065)],1.10,m,.007); own(o).location=(.10*i-.05,y,0)
        for x in(-.36,.36): own(cyl('Hole',(x+.10*i-.05,y,.1243),.013,.002,'Z',mat('HoleM','121212',.95),24))
elif K=='lintel':
    m=smooth('LinM',(.34,.33,.315),(.52,.505,.48)); st=mat('Steel','7a6a5d',.5,.8); rad=.60; hgt=.13
    for i,(x,y,z) in enumerate(((0,-.105,0),(0,.105,0),(.05,0,.142))): own(prism(f'L{i}',[(-.095,0),(.095,0),(.095,.135),(-.095,.135)],1.05,m,.006)).location=(x,y,z); [own(cyl('Rb',(x+s*.53,y+dy,z+.04),.006,.05,'X',st,12)) for s in(-1,1) for dy in(-.055,0,.055)]
elif K=='rebar':
    from stories import rebar,barm,tube,wire_; q=np.random.default_rng(3); hm=[barm(f'BM{i}',.25+.2*i) for i in range(3)]; me=rebar(.98,.0100,28,True); rad=.50; hgt=.06; k=0
    for j in range(6):
        for i in range(9-j): own(inst(me,hm[k%3],(q.normal(0,.014),(i-(8-j)/2)*.0222,.0105+j*.0192),(q.uniform(0,6.28),0,0),name='B')); k+=1
    w=wire_('Wt')
    for x in(-.27,.29):
        for d in(-.004,.0,.004): own(tube('Wb',[(x+d,(-1)**0*yy,zz) for yy,zz in ((-.098,.0),(.098,.0),(.104,.010),(.056,.112),(.040,.124),(-.040,.124),(-.056,.112),(-.104,.010),(-.098,.0))],.0016,w)[0])
        own(tube('Wt',[(x+.0022*math.cos(u*1.3),-.02+.05*u/16,.126+.0016*math.sin(u*1.3)+.0012*u) for u in range(17)],.0017,w)[0])
elif K=='mesh':
    from stories import rebar,barm; bm=[barm('BA',.30),barm('BB',.5)]; me=rebar(1.0,.0040,14,True); rad=.56; hgt=.04; q=np.random.default_rng(5)
    for s in range(7):
        z=.0045+s*.0165; ox,oy,an=q.normal(0,.006),q.normal(0,.006),q.normal(0,.006)
        for i in range(7): own(inst(me,bm[s%2],(ox,oy-.45+.15*i,z),(i+s,0,an),name='Wx')); own(inst(me,bm[(s+1)%2],(ox-.45+.15*i,oy,z+.0078),(i*2+s,0,math.pi/2+an),name='Wy'))
elif K=='bob':      # a mason's brass plumb bob on its cord, for the guide line of the page
    P=[(0,.0),(.0016,.004),(.0035,.013),(.0105,.036),(.0165,.056),(.0185,.066),(.0185,.0705),(.0172,.072),(.0172,.0745),(.0185,.076),(.0185,.082),(.0165,.0865),(.0095,.089),(.0085,.0905),(.0085,.099),(.0078,.1005),(.0030,.1012),(.0,.1012)]; n_=96
    V=[(r_*math.cos(2*math.pi*i/n_),r_*math.sin(2*math.pi*i/n_),z) for r_,z in P for i in range(n_)]; F=[(j*n_+i,j*n_+(i+1)%n_,(j+1)*n_+(i+1)%n_,(j+1)*n_+i) for j in range(len(P)-1) for i in range(n_)]; me=D.meshes.new('Bob'); me.from_pydata(V,[],F); me.update(); o=D.objects.new('Bob',me); sc.collection.objects.link(o); own(o)
    g=G('Brass'); sc_=g.noise(420,3,.7); w_=g.noise(60,5,.65); g.bsdf(g.mix(g.rng(w_,.42,.70),(.72,.46,.16),(.42,.25,.085)),1.,g.add(.17,g.add(g.mul(w_,.16),g.mul(sc_,.07))),g.bump(g.mul(sc_,.00018),1.,.5)); me.materials.append(g.m); m_=o.modifiers.new('S','SUBSURF'); m_.levels=m_.render_levels=2; [setattr(p,'use_smooth',True) for p in me.polygons]
    own(cyl('Cord',(0,0,.25),.0011,.30,'Z',mat('CordM','0a7a62',.8),12)); rad=.085; hgt=.075
fl=plane('Catch',(0,0,0),14,14,mat('CatchM','cfc9be',.9),'Z'); fl.is_shadow_catcher=True; fl.hide_render=K=='bob'; s=rad/.30
area('Key',(-1.0*s,-1.1*s,1.5*s),(0,0,hgt),62*s*s,'fff2df',.7*s); area('Rim',(1.3*s,.9*s,.9*s),(0,0,hgt),36*s*s,'dff3f0',.5*s); area('Soft',(.7*s,-1.7*s,.8*s),(0,0,hgt),16*s*s,'ffffff',1.6*s)
el=math.radians(33); d=(2.38 if K[0]=='m' else 2.55)*s; C=cams([(0,(0,-d*math.cos(el),hgt+d*math.sin(el)),(0,0,hgt*.92),132,14)],off=[(0,0,0)],offP=[(0,0,0)]); C(0); bpy.context.view_layer.update()
d_=frames_dir('t_'+K); a=sys.argv; S=range(0,N+2) if '--still' not in a else [int(q) for q in a[a.index('--still')+1].split(',')]
if '--still' in a: r.resolution_percentage=int(float(os.environ.get('SCALE','.5'))*100)
def look(f):      # 48 and 49 are the two close pictures of the gallery: along the surface, and from above
    C2=cams([(0,(-.30*d,-.52*d,hgt+.26*d),(-.10*s*.3,-.04*s,hgt*1.1),105,9)],off=[(0,0,0)],offP=[(0,0,0)]) if f==N else cams([(0,(0,-.30*d,hgt+.92*d),(0,0,hgt*.6),118,14)],off=[(0,0,0)],offP=[(0,0,0)]) if f==N+1 else C; C2(0)
for f in S:
    look(f); H.rotation_euler=(0,0,math.radians(-32)+(2*math.pi*f/N if f<N else .25)); bpy.context.view_layer.update(); t0=time.time(); sc.render.filepath=f'{d_}/{f:02d}.webp'; bpy.ops.render.render(write_still=True); print('STILL',K,f,round(time.time()-t0,1),flush=True)
