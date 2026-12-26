"""Shared parts of the block film: the block itself, stones, swarms of instances, cameras through keys, skies, and the shot runner.
Usage of a scene file: blender -b --factory-startup -P raw.py -- SHOT L|P [--still 0,20,49]   (or F0/F1 env for a range of frames)"""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import kit; from kit import *
sc=kit.start(); D=bpy.data
_a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['x','L']; SHOT=_a[0]; TALL=len(_a)>1 and _a[1]=='P'; LQ=bool(os.environ.get('LQ'))
if TALL: sc.render.resolution_x,sc.render.resolution_y=1080,1920
TEAL='10b9a8'
# ---------------------------------------------------------------- block
CELLS={'3':[(x,0,.09,.15) for x in(-.115,0,.115)],                                  # x, y, length, width of every hole
       '7':[(0,0,.31,.042)]+[(x,s*.0655,.083,.030) for x in(-.1145,0,.1145) for s in(-1,1)],
       '15':[(x,0,.09,.10) for x in(-.115,0,.115)],'10':[(x,0,.09,.05) for x in(-.115,0,.115)],'solid':[]}
WIDTH={'3':.20,'7':.20,'15':.15,'10':.10,'solid':.10}
def rr(cx,cy,l,w,r,n=5):
    P=[]
    for sx,sy,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        for i in range(n): a=math.radians(a0+90*i/(n-1)); P.append((cx+sx*(l/2-r)+r*math.cos(a),cy+sy*(w/2-r)+r*math.sin(a)))
    return P
def outline(w):
    L,h=.2,w/2; g=.012; a,b=h*.52,h*.36       # shallow mortar groove at both ends
    R=[(L,-h),(L,-a),(L-g,-b),(L-g,b),(L,a),(L,h)]; return R+[(-x,-y) for x,y in R]
def block_mesh(kind='3',fine=0,h=.20,name=None):
    """fine=0: light mesh for crowds. fine=0.0016: dense voxel mesh, for true displacement close to the camera."""
    w=WIDTH[kind]; nm=name or f'Block_{kind}_{fine}'
    if nm in D.meshes: return D.meshes[nm]
    bm=bmesh.new(); E=[]
    for loop in [outline(w)]+[rr(*c,r=min(c[2],c[3])*.16) for c in CELLS[kind]]:
        v=[bm.verts.new((x,y,-h/2)) for x,y in loop]; E+=[bm.edges.new((v[i],v[(i+1)%len(v)])) for i in range(len(v))]
    r=bmesh.ops.triangle_fill(bm,use_beauty=True,use_dissolve=False,edges=E,normal=(0,0,-1)); F=[f for f in r['geom'] if isinstance(f,bmesh.types.BMFace)]
    e=bmesh.ops.extrude_face_region(bm,geom=F); bmesh.ops.translate(bm,vec=(0,0,h),verts=[x for x in e['geom'] if isinstance(x,bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    if not fine:
        ed=[q for q in bm.edges if len(q.link_faces)==2 and q.calc_face_angle(0)>1.2]; bmesh.ops.bevel(bm,geom=ed,offset=.0035,segments=1,profile=.5,affect='EDGES')
    me=D.meshes.new(nm); bm.to_mesh(me); bm.free()
    if fine:
        o=D.objects.new('tmp',me); sc.collection.objects.link(o); m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=fine; s=o.modifiers.new('s','SMOOTH'); s.factor=.5; s.iterations=max(1,int(.003/fine)); bpy.context.view_layer.update()
        q=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); D.objects.remove(o); q.name=nm; me=q; me.shade_smooth()
    return me
def concrete(name,kind='cement',true=False,wet=0,mark=False,amt=1.,mk=1.):
    """Pressed block surface: coarse sand and stone, open pores, slight colour drift. kind: cement | volcanic. mark: painted teal band (our block)."""
    g=G(name); V=kind=='volcanic'; P=g.P; info=g.n('ObjectInfo'); rnd=info.outputs['Random']
    big=g.noise(5,5,.6); mid=g.noise(38,5,.65); fine=g.noise(420,3,.6); peb=g.vor(155 if V else 185); peb2=g.vor(70); col=g.vor(155 if V else 185,out=1); cs=g.xyz(col)[0]
    pore=g.rng(g.noise(95 if V else 120,3,.55),.60 if V else .655,.72 if V else .74)
    A,B,C=((.020,.0185,.019),(.050,.045,.044),(.115,.10,.095)) if V else ((.150,.148,.143),(.255,.250,.240),(.40,.39,.37))
    c=g.mix(g.rng(mid,.3,.72),A,B); c=g.mix(g.mul(g.rng(cs,.62,.95),.62),c,C); c=g.mix(g.mul(g.rng(cs,.30,.05),.45),c,tuple(x*.42 for x in A)); c=g.mix(g.mul(pore,.75),c,tuple(x*.25 for x in A)); c=g.mix(g.mul(g.rng(big,.45,.8),.30),c,tuple(min(1,x*1.35) for x in B))
    c=g.mix(.5,c,g.n('HueSaturation',{'Value':g.rng(rnd,0,1,.72,1.28,False),'Color':c}).outputs[0]); r=g.sub(.93,g.mul(g.rng(cs,.6,.9),.10)); coat=0.
    if wet: c=g.mix(wet,c,tuple(x*.30 for x in B)); r=g.sub(r,.42*wet)
    if mark:
        x,y,z=g.xyz(); m=g.mul(g.mul(g.rng(g.ma('ABSOLUTE',g.sub(z,0.)),.0335,.0320),g.rng(g.noise(140,4,.7),.27,.36)),g.rng(pore,.75,.35)); m=g.mul(g.mul(m,mk),g.mx(g.rng(g.ma('ABSOLUTE',x),.176,.180),g.rng(g.ma('ABSOLUTE',y),.0895,.0915))); tl=lin(TEAL)[:3]; c=g.mix(m,c,tuple(tl)); r=g.sub(r,g.mul(m,.42))
    h=g.add(g.mul(g.rng(peb,.0,.55,1,0),.0011*amt),g.add(g.mul(mid,.0020*amt),g.add(g.mul(pore,-.0030*amt),g.mul(g.rng(peb2,0,.6,1,0),.0009*amt))))
    if true:
        g.bsdf(c,0.,r,g.bump(g.mul(fine,.0009),1.,.7),spec=.35); d=g.n('Displacement',{'Height':h,'Midlevel':.0,'Scale':1.}); g.L(d.outputs[0],g.out.inputs['Displacement']); g.m.displacement_method='BOTH'
    else: g.bsdf(c,0.,r,g.bump(g.add(h,g.mul(fine,.0008)),1.,.9),spec=.35)
    g.m['k']=1; return g.m
def inst(me,m,loc=(0,0,0),rot=(0,0,0),scale=1,name='I'):
    o=D.objects.new(name,me); sc.collection.objects.link(o)
    if m and (not me.materials or me.materials[0]!=m):
        if not me.materials: me.materials.append(m)
        else: o.material_slots[0].link='OBJECT'; o.material_slots[0].material=m
    o.location=loc; o.rotation_euler=rot; o.scale=(scale,)*3 if isinstance(scale,(int,float)) else scale; return o
# ---------------------------------------------------------------- stones
def stone_mesh(seed,sub=3,rough=.34,cuts=9,name=None):
    rng=np.random.default_rng(seed); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1); P=np.array([v.co for v in bm.verts]); N=rng.normal(size=(cuts,3)); N/=np.linalg.norm(N,axis=1,keepdims=True); dd=rng.uniform(.52,.86,cuts)
    for n,q in zip(N,dd): s=P@n; k=s>q; P[k]-=np.outer((s[k]-q)*.88,n)            # crushed faces
    for k,a in((2.1,.5),(5.3,.22),(11,.09)):
        f=rng.normal(size=(3,3))*k; ph=rng.uniform(0,6.3,3); P*=1+rough*a*np.mean([np.sin(P@f[i]+ph[i]) for i in range(3)],0)[:,None]
    P*=np.array([1,rng.uniform(.72,.95),rng.uniform(.6,.85)]); P/=np.abs(P).max()
    for v,p in zip(bm.verts,P): v.co=p
    me=D.meshes.new(name or f'Stone{seed}'); bm.to_mesh(me); bm.free(); me.shade_smooth(); return me
def stone_mat(name,a,b,pores=0.,rough=.86,dust=.25):
    g=G(name); rnd=g.n('ObjectInfo').outputs['Random']; n1=g.noise(2.6,7,.68); n2=g.noise(15,5,.7); c=g.mix(g.rng(n1,.3,.72),a,b); c=g.mix(.6,c,g.n('HueSaturation',{'Value':g.rng(rnd,0,1,.5,1.6,False),'Color':c}).outputs[0]); h=g.add(g.mul(n1,.10),g.mul(n2,.05))
    if pores: p=g.rng(g.vor(7.5),.10,.24,1,0); p2=g.rng(g.vor(17),.12,.26,1,0); p=g.mx(p,g.mul(p2,.8)); c=g.mix(g.mul(p,.85*pores),c,tuple(x*.2 for x in a)); h=g.sub(h,g.mul(p,.16*pores))
    up=g.xyz(g.n('NewGeometry').outputs['Normal'])[2]; c=g.mix(g.mul(g.rng(up,.35,.95),g.mul(g.rng(n2,.35,.65),dust)),c,(.42,.38,.32)); g.bsdf(c,0.,rough,g.bump(h,1.,.9),spec=.4); return g.m
# ---------------------------------------------------------------- many instances, moved every frame through one point mesh
class Swarm:
    def __init__(s,name,meshes,mats,n,seed=0):
        s.n=n; me=D.meshes.new(name+'Pts'); me.vertices.add(n); s.o=o=D.objects.new(name,me); sc.collection.objects.link(o); s.me=me
        for a,t in(('rot','FLOAT_VECTOR'),('sc','FLOAT_VECTOR'),('pick','INT')): me.attributes.new(a,t,'POINT')
        me.attributes['pick'].data.foreach_set('value',np.random.default_rng(seed).integers(0,len(meshes),n).astype(np.int32))
        cl_=D.collections.new(name+'Src'); src=[]
        for i,q in enumerate(meshes): x=D.objects.new(f'{name}Src{i:02d}',q); q.materials.clear(); q.materials.append(mats[i%len(mats)] if isinstance(mats,(list,tuple)) else mats); cl_.objects.link(x); src.append(x)
        t=D.node_groups.new(name+'GN','GeometryNodeTree'); t.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); t.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry'); N=t.nodes.new; L=t.links.new
        I=N('NodeGroupInput'); Ot=N('NodeGroupOutput'); ip=N('GeometryNodeInstanceOnPoints'); ci=N('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value=cl_; ci.inputs['Separate Children'].default_value=True; ci.inputs['Reset Children'].default_value=True
        def at(nm,ty): q=N('GeometryNodeInputNamedAttribute'); q.data_type=ty; q.inputs['Name'].default_value=nm; return next(x for x in q.outputs if x.enabled and x.name=='Attribute')
        mp=N('GeometryNodeMeshToPoints'); L(I.outputs[0],mp.inputs['Mesh']); L(mp.outputs[0],ip.inputs['Points']); L(ci.outputs[0],ip.inputs['Instance']); ip.inputs['Pick Instance'].default_value=True; L(at('pick','INT'),ip.inputs['Instance Index']); L(at('rot','FLOAT_VECTOR'),ip.inputs['Rotation']); L(at('sc','FLOAT_VECTOR'),ip.inputs['Scale']); L(ip.outputs[0],Ot.inputs[0]); o.modifiers.new('gn','NODES').node_group=t
    def set(s,p=None,r=None,k=None):
        if p is not None: s.me.vertices.foreach_set('co',np.asarray(p,np.float32).ravel())
        if r is not None: s.me.attributes['rot'].data.foreach_set('vector',np.asarray(r,np.float32).ravel())
        if k is not None: k=np.asarray(k,np.float32); k=np.repeat(k[:,None],3,1) if k.ndim==1 else k; s.me.attributes['sc'].data.foreach_set('vector',k.ravel())
        s.me.update()
def vss(a,b,x): q=np.clip((np.asarray(x,float)-a)/(np.asarray(b,float)-a+1e-9),0,1); return q*q*(3-2*q)
def noise2(x,y,seed=0,oct=5,rough=.5):
    """Smooth value noise on arrays, -1..1."""
    rng=np.random.default_rng(seed); T=rng.uniform(-1,1,(256,256)); s=np.zeros(np.broadcast(x,y).shape); a=1.; tot=0
    for o in range(oct):
        X=np.asarray(x)*2**o+17.3*o; Y=np.asarray(y)*2**o-9.1*o; i=np.floor(X).astype(int); j=np.floor(Y).astype(int); u=X-i; v=Y-j; u=u*u*(3-2*u); v=v*v*(3-2*v); q=lambda p,r:T[p&255,r&255]
        s+=a*((q(i,j)*(1-u)+q(i+1,j)*u)*(1-v)+(q(i,j+1)*(1-u)+q(i+1,j+1)*u)*v); tot+=a; a*=rough
    return s/tot
# ---------------------------------------------------------------- mountains, ground, dust
def ridge(name,x0,x1,y0,y1,nx,ny,fn,m):
    u,v=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(y0,y1,ny)); z=fn(u,v); F=np.arange(nx*ny).reshape(ny,nx); F=np.stack([F[:-1,:-1],F[:-1,1:],F[1:,1:],F[1:,:-1]],-1).reshape(-1,4)
    me=D.meshes.new(name); me.from_pydata(np.stack([u,v,z],-1).reshape(-1,3).tolist(),[],F.tolist()); me.shade_smooth(); return ob(name,me,m)
def rugged(u,v,seed=3,s=.012):
    a=1-np.abs(noise2(u*s,v*s,seed,6,.52)); b=1-np.abs(noise2(u*s*2.7+5,v*s*2.7,seed+1,5,.55)); return a**2.6*.75+b**2*.25*a
def rock_mat(name,a=(.085,.058,.043),b=(.24,.165,.115),sc_=.05,haze=None):
    """Bare granite hills. haze=(colour, distance): far slopes melt into the air."""
    g=G(name); P=g.n('NewGeometry').outputs['Position']; n=g.noise(sc_,9,.66,v=P); n2=g.noise(sc_*9,6,.7,v=P); c=g.mix(g.rng(n,.32,.68),a,b); c=g.mix(g.mul(g.rng(n2,.55,.75),.6),c,tuple(x*.45 for x in a)); h=g.add(g.mul(n,3.),g.mul(n2,.8))
    b_=g.bsdf(c,0.,.95,g.bump(h,1.,.8),spec=.2)
    if haze:
        cam=g.n('CameraData').outputs['View Distance']; f=g.sub(1.,g.ma('EXPONENT',g.mul(cam,-1./haze[1]))); e=g.n('Emission',{'Color':haze[0],'Strength':haze[2] if len(haze)>2 else 1.}); mx=g.n('MixShader',{0:f}); g.L(b_.outputs[0],mx.inputs[1]); g.L(e.outputs[0],mx.inputs[2]); g.L(mx.outputs[0],g.out.inputs[0]); g.haze=e
    return g.m
def ground_mat(name,a,b,sc_=.6,rough=.95,grit=1.):
    g=G(name); P=g.n('NewGeometry').outputs['Position']; n=g.noise(sc_,8,.65,v=P); n2=g.noise(sc_*22,5,.7,v=P); n3=g.noise(sc_*160,3,.6,v=P); c=g.mix(g.rng(n,.3,.7),a,b); c=g.mix(g.mul(g.rng(n2,.5,.72),.4),c,tuple(x*.55 for x in a)); g.bsdf(c,0.,rough,g.bump(g.add(g.mul(n2,.02*grit),g.mul(n3,.004*grit)),1.,.8),spec=.25); return g.m
def dustmat(name='DustM',col='d8cbb8',op=.05,s=0.):
    """Soft puff: a camera-facing card that fades to nothing at its rim."""
    m=new(name); nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; tc=N('ShaderNodeTexCoord'); gr=N('ShaderNodeTexGradient'); gr.gradient_type='SPHERICAL'; mp=N('ShaderNodeMapping'); mp.inputs['Location'].default_value=(-1,-1,0); mp.inputs['Scale'].default_value=(2,2,2); L(tc.outputs['UV'],mp.inputs[0]); L(mp.outputs[0],gr.inputs[0]); oi=N('ShaderNodeObjectInfo')
    ns=N('ShaderNodeTexNoise'); ns.noise_dimensions='4D'; ns.inputs['Scale'].default_value=2.6; ns.inputs['Detail'].default_value=5; L(tc.outputs['UV'],ns.inputs['Vector']); mw=N('ShaderNodeMath'); mw.operation='MULTIPLY'; mw.inputs[1].default_value=50; L(oi.outputs['Random'],mw.inputs[0]); L(mw.outputs[0],ns.inputs['W'])
    mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=.36; mr.inputs[2].default_value=.72; L(ns.outputs[0],mr.inputs[0]); a=N('ShaderNodeMath'); a.operation='MULTIPLY'; L(gr.outputs[1],a.inputs[0]); L(mr.outputs[0],a.inputs[1]); b=N('ShaderNodeMath'); b.operation='MULTIPLY'; b.name='OP'; b.inputs[1].default_value=op; L(a.outputs[0],b.inputs[0])
    tr=N('ShaderNodeBsdfTransparent'); df=N('ShaderNodeBsdfDiffuse') if not s else N('ShaderNodeEmission'); df.inputs[0].default_value=lin(col)
    if s: df.inputs[1].default_value=s
    mx=N('ShaderNodeMixShader'); L(b.outputs[0],mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(df.outputs[0],mx.inputs[2]); o=N('ShaderNodeOutputMaterial'); L(mx.outputs[0],o.inputs[0]); return m
def card():
    me=D.meshes.new('Card'); me.from_pydata([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[],[(0,1,2,3)]); u=me.uv_layers.new(name='UVMap'); [setattr(u.data[i],'uv',q) for i,q in enumerate(((0,0),(1,0),(1,1),(0,1)))]; return me
class Dust:
    """Puffs that always face the camera. pos(f)->(P,size) arrays."""
    def __init__(s,name,n,m): s.s=Swarm(name,[card()],m,n); s.n=n; s.s.o.visible_shadow=False; s.s.o.visible_glossy=False; s.s.o.visible_diffuse=False
    def set(s,P,k):
        q=CAMO.matrix_world.to_euler() if False else CAMO.rotation_quaternion.to_euler(); rz=np.random.default_rng(5).uniform(0,6.28,s.n); E=[(q.to_matrix()@Matrix.Rotation(a,3,'Z')).to_euler() for a in rz[:s.n]] if s.n<900 else [q]*s.n; s.s.set(P,np.array([tuple(e) for e in E]),k)
# ---------------------------------------------------------------- light
def sky2(elev,azim,strength=1.,air=1.,dust=1.,sun=1.,size=.6,ozone=1.):
    nt=sc.world.node_tree; nt.nodes.clear(); N=nt.nodes.new; t=N('ShaderNodeTexSky'); ty=[i.identifier for i in t.bl_rna.properties['sky_type'].enum_items]; t.sky_type='MULTIPLE_SCATTERING' if 'MULTIPLE_SCATTERING' in ty else ty[-1]
    t.sun_elevation=math.radians(elev); t.sun_rotation=math.radians(azim); t.sun_size=math.radians(size); t.sun_intensity=sun; t.air_density=air; t.ozone_density=ozone
    for k in('dust_density','aerosol_density'):
        if hasattr(t,k): setattr(t,k,dust)
    b=N('ShaderNodeBackground'); b.inputs[1].default_value=strength; o=N('ShaderNodeOutputWorld'); nt.links.new(t.outputs[0],b.inputs[0]); nt.links.new(b.outputs[0],o.inputs[0]); return t,b
def grad(top,hor,low,s=1.,glow=None):
    """Hand-painted sky: zenith, horizon, ground colour; glow=(dir, colour, strength, tightness)."""
    nt=sc.world.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; tc=N('ShaderNodeTexCoord'); sx=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'],sx.inputs[0]); r=N('ShaderNodeValToRGB'); mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=-.25; mr.inputs[2].default_value=.75; L(sx.outputs[2],mr.inputs[0]); L(mr.outputs[0],r.inputs[0]); e=r.color_ramp.elements; e[0].position=.20; e[0].color=lin(low); e[1].position=1; e[1].color=lin(top); q=e.new(.255); q.color=lin(hor); q=e.new(.52); a,b=lin(hor),lin(top); q.color=[x*.35+y*.65 for x,y in zip(a,b)]; r.name='RAMP'
    out=r.outputs[0]
    if glow:
        d=N('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; v=Vector(glow[0]).normalized(); d.inputs[1].default_value=v; L(tc.outputs['Generated'],d.inputs[0]); m=N('ShaderNodeMapRange'); m.inputs[1].default_value=glow[3]; m.inputs[2].default_value=1; L(d.outputs['Value'],m.inputs[0]); p=N('ShaderNodeMath'); p.operation='POWER'; p.inputs[1].default_value=glow[4] if len(glow)>4 else 2.2; L(m.outputs[0],p.inputs[0]); x=N('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='ADD'; x.name='GLOW'; mu=N('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=glow[2]; mu.name='GS'; L(p.outputs[0],mu.inputs[0]); L(mu.outputs[0],x.inputs[0]); L(out,x.inputs[6]); x.inputs[7].default_value=lin(glow[1]); x.clamp_factor=False; out=x.outputs[2]
    b=N('ShaderNodeBackground'); b.name='BG'; b.inputs[1].default_value=s; L(out,b.inputs[0]); o=N('ShaderNodeOutputWorld'); L(b.outputs[0],o.inputs[0]); return nt
def sun(rot,e,col='ffffff',ang=.6):
    l=D.lights.new('Sun','SUN'); l.energy=e; l.color=lin(col)[:3]; l.angle=math.radians(ang); o=D.objects.new('Sun',l); sc.collection.objects.link(o); o.rotation_euler=[math.radians(x) for x in rot]; return o
def sun_from(d,e,col='ffffff',ang=.6):
    o=sun((0,0,0),e,col,ang); o.rotation_mode='QUATERNION'; o.rotation_quaternion=Vector(d).to_track_quat('Z','Y'); return o
# ---------------------------------------------------------------- camera through keys (monotone cubic, no overshoot)
def pchip(X,Y,x):
    X=np.asarray(X,float); Y=np.asarray(Y,float); n=len(X)
    if n==1: return Y[0]
    x=min(max(x,X[0]),X[-1]); h=np.diff(X); d=np.diff(Y,axis=0)/h[:,None]; m=np.zeros_like(Y)
    for i in range(1,n-1):
        w1,w2=2*h[i]+h[i-1],h[i]+2*h[i-1]; ok=d[i-1]*d[i]>0; a=np.where(ok,d[i-1],1); b=np.where(ok,d[i],1); m[i]=np.where(ok,(w1+w2)/(w1/a+w2/b),0)
    m[0],m[-1]=d[0],d[-1]; i=min(max(int(np.searchsorted(X,x)-1),0),n-2); t=(x-X[i])/h[i]; t2,t3=t*t,t*t*t; return (2*t3-3*t2+1)*Y[i]+(t3-2*t2+t)*h[i]*m[i]+(-2*t3+3*t2)*Y[i+1]+(t3-t2)*h[i]*m[i+1]
CAMO=None
def cams(L,P=None,clip=(.01,3000),shake=0.,off=None,offP=None):
    """keys: (frame, loc, target, lens mm, fstop, focus point or None). Portrait gets its own keys; lens is measured on the long side for both."""
    global CAMO
    K=(P or [(k[0],k[1],k[2],k[3]*.62,*k[4:]) for k in L]) if TALL else L; d=D.cameras.new('Cam'); CAMO=D.objects.new('Cam',d); sc.collection.objects.link(CAMO); sc.camera=CAMO; d.sensor_width=d.sensor_height=36; d.sensor_fit='AUTO'; d.clip_start,d.clip_end=clip; d.dof.use_dof=True; CAMO.rotation_mode='QUATERNION'; kit.CAM=CAMO
    S=(offP or [(0,0,-.10)]) if TALL else (off or [(0,.11,0)]); SX=[q[0] for q in S]; SY=np.array([[q[1],q[2]] for q in S],float)      # lens shift: keeps the subject clear of the copy without changing its perspective
    X=[k[0] for k in K]; Y=np.array([[*k[1],*k[2],math.log(k[3]),math.log(k[4]),*(k[5] if len(k)>5 and k[5] is not None else k[2]),(k[6] if len(k)>6 else 0)] for k in K],float)
    def at(f):
        v=pchip(X,Y,f); l=Vector(v[:3]); t=Vector(v[3:6])
        if shake: l+=Vector((math.sin(f*2.9)+math.sin(f*5.3+1),math.sin(f*3.7+2),math.sin(f*4.3)+math.sin(f*6.1)))*shake
        d.shift_x,d.shift_y=pchip(SX,SY,f); CAMO.location=l; aim(CAMO,t,math.radians(v[11])); d.lens=math.exp(v[6]); d.dof.aperture_fstop=math.exp(v[7]); d.dof.focus_distance=max(.02,(Vector(v[8:11])-l).length)
    return at
# ---------------------------------------------------------------- run
def go(n,upd,labels=None):
    """upd(f) sets everything for the (fractional) frame f. It also runs on Cycles' sub-frames, so anything that moves gets real motion blur."""
    a=sys.argv[sys.argv.index('--')+1:]; nm=SHOT+('P' if TALL else ''); d=frames_dir(nm); sc.frame_start,sc.frame_end=-5,n+5; last=[None]
    def h(s,dg=None):
        f=s.frame_current_final
        if f!=last[0]: last[0]=f; upd(f)
    bpy.app.handlers.frame_change_pre.clear(); bpy.app.handlers.frame_change_pre.append(h); upd(0.)
    def at(f): last[0]=None; sc.frame_set(int(f))
    if labels:
        q={}
        for sid,(f,pts) in labels.items(): at(f); q[sid]={k:kit.project(p(f) if callable(p) else p)[:2] for k,p in pts.items()}
        json.dump(q,open(f'{os.path.dirname(d)}/labels_{nm}.json','w'))
        if os.environ.get('LAB'): return
    if '--still' in a:
        sc.render.resolution_percentage=int(float(os.environ.get('SCALE','.4'))*100)
        for f in a[a.index('--still')+1].split(','): t0=time.time(); at(int(f)); sc.render.filepath=f'{d}/s{int(f):04d}.jpg'; bpy.ops.render.render(write_still=True); print('STILL',nm,f,round(time.time()-t0,1),flush=True)
        return
    if os.environ.get('RES'): sc.render.resolution_percentage=int(float(os.environ['RES'])*100)
    t0=time.time()
    for f in range(int(os.environ.get('F0') or 0),min(n,int(os.environ.get('F1') or n))):
        p=f'{d}/{f:04d}.jpg'
        if os.path.exists(p): continue
        at(f); sc.render.filepath=p+'.tmp.jpg'; bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.jpg',p); print('FRAME',nm,f,n,round(time.time()-t0),flush=True)
