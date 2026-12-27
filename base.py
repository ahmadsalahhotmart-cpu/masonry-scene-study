"""Shared parts of the block film: the block itself, stones, swarms of instances, cameras through keys, skies, and the shot runner.
Usage of a scene file: blender -b --factory-startup -P raw.py -- SHOT L|P [--still 0,20,49]   (or F0/F1 env for a range of frames)"""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import kit; from kit import *
sc=kit.start(); D=bpy.data
_a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['x','L']; SHOT=_a[0]; TALL=len(_a)>1 and _a[1]=='P'; LQ=bool(os.environ.get('LQ'))
if TALL: sc.render.resolution_x,sc.render.resolution_y=1080,1920
TEAL='008a70'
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
def pchip(X,Y,x,rest=False):
    X=np.asarray(X,float); Y=np.asarray(Y,float); n=len(X)
    if n==1: return Y[0]
    x=min(max(x,X[0]),X[-1]); h=np.diff(X); d=np.diff(Y,axis=0)/h[:,None]; m=np.zeros_like(Y)
    for i in range(1,n-1):
        w1,w2=2*h[i]+h[i-1],h[i]+2*h[i-1]; ok=d[i-1]*d[i]>0; a=np.where(ok,d[i-1],1); b=np.where(ok,d[i],1); m[i]=np.where(ok,(w1+w2)/(w1/a+w2/b),0)
    m[0],m[-1]=d[0],(0*d[-1] if rest else d[-1]); i=min(max(int(np.searchsorted(X,x)-1),0),n-2); t=(x-X[i])/h[i]; t2,t3=t*t,t*t*t; return (2*t3-3*t2+1)*Y[i]+(t3-2*t2+t)*h[i]*m[i]+(-2*t3+3*t2)*Y[i+1]+(t3-t2)*h[i]*m[i+1]
CAMO=None
def cams(L,P=None,clip=(.01,3000),shake=0.,off=None,offP=None,rest=False):
    """keys: (frame, loc, target, lens mm, fstop, focus point or None). Portrait gets its own keys; lens is measured on the long side for both."""
    global CAMO
    K=(P or [(k[0],k[1],k[2],k[3]*.62,*k[4:]) for k in L]) if TALL else L; d=D.cameras.new('Cam'); CAMO=D.objects.new('Cam',d); sc.collection.objects.link(CAMO); sc.camera=CAMO; d.sensor_width=d.sensor_height=36; d.sensor_fit='AUTO'; d.clip_start,d.clip_end=clip; d.dof.use_dof=True; CAMO.rotation_mode='QUATERNION'; kit.CAM=CAMO
    S=(offP or [(0,0,-.10)]) if TALL else (off or [(0,.11,0)]); SX=[q[0] for q in S]; SY=np.array([[q[1],q[2]] for q in S],float)      # lens shift: keeps the subject clear of the copy without changing its perspective
    X=[k[0] for k in K]; Y=np.array([[*k[1],*k[2],math.log(k[3]),math.log(k[4]),*(k[5] if len(k)>5 and k[5] is not None else k[2]),(k[6] if len(k)>6 else 0)] for k in K],float)
    def at(f):
        v=pchip(X,Y,f,rest); l=Vector(v[:3]); t=Vector(v[3:6])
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
# ---------------------------------------------------------------- the scanned look: photographed surfaces instead of painted noise (these replace the early versions above)
K_GC=(1/.252,1/.232,1/.212); K_RC=(1/.146,1/.133,1/.116)      # brings each scan to a mean of 1, so the tint alone sets the tone
def tx(g,id,k,vec,box=True,blend=.25):
    t=g.t.nodes.new('ShaderNodeTexImage'); t.image=D.images.load(f'{kit.AS}/tex/{id}_{k}.jpg',check_existing=True); t.image.colorspace_settings.name='sRGB' if k=='Diffuse' else 'Non-Color'
    if box: t.projection='BOX'; t.projection_blend=blend
    g.L(vec,t.inputs[0]); return t.outputs[0]
def tmap(g,vec,s,loc=(0,0,0),rot=0.): return g.n('Mapping',{0:vec,'Location':loc,'Rotation':(0,0,rot),'Scale':(s,s,s) if isinstance(s,(int,float)) else s}).outputs[0]
def hs(g,c,sat=1.,val=1.): return g.n('HueSaturation',{'Saturation':sat,'Value':val,'Color':c}).outputs[0]
def gain(g,c,k): return g.mix(1.,c,tuple(k) if isinstance(k,(tuple,list)) else (k,k,k),'MULTIPLY')
def vadd(g,a,b): return g.n('VectorMath',{0:a,1:b},operation='ADD').outputs[0]
def concrete(name,kind='cement',true=False,wet=0,mark=False,amt=1.,mk=1.,vary=1.,fix=None):
    """Pressed block: a photographed sandy concrete, real pits and grit, worn edges. kind: cement | volcanic. mark: sprayed teal band."""
    g=G(name); V=kind=='volcanic'; rnd=g.n('ObjectInfo').outputs['Random'] if fix is None else g.add(fix,0.); P=g.P; Q=vadd(g,P,g.vec(g.mul(rnd,3.17),g.mul(rnd,7.31),g.mul(rnd,5.93)))
    a=tmap(g,Q,1/.58); b=tmap(g,Q,1/.93,(.31,.17,.4),.6); f=g.rng(g.noise(4.5,4,.6,v=Q),.40,.60)
    ca=tx(g,'gravel_concrete','Diffuse',a); cb=tx(g,'granular_concrete','Diffuse',b); bw=lambda q,k:g.mul(g.n('RGBToBW',{0:q}).outputs[0],k); ha,hb=bw(ca,2.05),bw(cb,3.6)      # the grains themselves are the relief: the height scans are 8-bit and would draw contour lines
    cA=gain(g,hs(g,ca,.38),K_GC); cB=gain(g,hs(g,cb,.45),K_RC); c=g.mix(f,cA,cB); h=g.add(g.mul(ha,g.sub(1.,f)),g.mul(hb,f))
    warp=vadd(g,Q,g.n('VectorMath',{0:g.n('TexNoise',{'Vector':Q,'Scale':160.,'Detail':2.}).outputs[1],'Scale':.004},operation='SCALE').outputs[0])
    vo=g.n('TexVoronoi',{'Vector':warp,'Scale':150. if V else 175.}); d=vo.outputs[0]; r1,r2,r3=g.xyz(vo.outputs[1]); pit=g.mul(g.rng(d,g.add(.16,g.mul(r3,.30)),.05),g.rng(r1,.70 if V else .84,.72 if V else .86)); grit=g.mul(g.rng(d,g.add(.24,g.mul(r3,.34)),.10),g.rng(r2,.70,.74)); big=g.noise(3.2,5,.6,v=Q); mid=g.noise(34,5,.62,v=Q)
    base=(.050,.045,.044) if V else (.235,.228,.214); c=gain(g,c,base); c=g.mix(g.mul(grit,.55),c,g.mix(r3,tuple(x*.55 for x in base),tuple(min(1,x*1.75) for x in base))); c=g.mix(g.mul(pit,.72),c,tuple(x*.22 for x in base)); c=g.mix(g.mul(g.rng(big,.42,.75),.22),c,tuple(x*1.45 for x in base)); c=g.mix(g.mul(g.rng(mid,.52,.75),.20),c,tuple(x*.62 for x in base))
    c=hs(g,c,1.,g.rng(rnd,0,1,1-.17*vary,1+.17*vary,False)); r=g.sub(.95,g.mul(grit,.12)); pt=g.n('NewGeometry').outputs['Pointiness']
    if true: c=g.mix(g.mul(g.rng(pt,.515,.57),.34),c,tuple(min(1,x*1.7) for x in base)); c=g.mix(g.mul(g.rng(pt,.485,.44),.45),c,tuple(x*.45 for x in base))
    if wet: c=g.mix(wet,c,gain(g,c,.36)); r=g.sub(r,g.mul(g.rng(mid,.35,.65),.50*wet))
    if mark:
        x,y,z=g.xyz(); m=g.mul(g.rng(g.add(g.ma('ABSOLUTE',z),g.mul(g.sub(g.noise(26,5,.7),.5),.010)),.0350,.0325),g.rng(g.sub(g.add(h,g.mul(g.noise(9,5,.6),.30)),g.mul(pit,.5)),.22,.42)); m=g.mul(g.mul(m,mk),g.mx(g.rng(g.ma('ABSOLUTE',x),.176,.180),g.rng(g.ma('ABSOLUTE',y),.0895,.0915))); tl=tuple(lin(TEAL)[:3]); c=g.mix(g.mul(m,.93),c,g.mix(g.rng(mid,.3,.7),tuple(k*.72 for k in tl),tl)); r=g.sub(r,g.mul(m,.38))
    H=g.add(g.mul(g.sub(h,.5),.0046*amt),g.add(g.mul(g.sub(mid,.5),.0022*amt),g.add(g.mul(pit,-.0021*amt),g.mul(grit,.0003*amt))))
    if true: chip=g.mul(g.rng(pt,.512,.56),g.rng(g.noise(48,4,.65,v=Q),.50,.66)); H=g.sub(H,g.mul(chip,.0034*amt)); g.bsdf(c,0.,r,g.bump(g.noise(900,2,.6,v=Q),.0004,.5),spec=.32); q=g.n('Displacement',{'Height':H,'Midlevel':0.,'Scale':1.}); g.L(q.outputs[0],g.out.inputs['Displacement']); g.m.displacement_method='BOTH'
    else: g.bsdf(c,0.,r,g.bump(H,1.,.95),spec=.32)
    g.m['k']=1; return g.m
def soil(name,id='dry_ground_rocks',m=3.2,tint=(1,1,1),bump=.05,sat=.8,val=1.,id2=None,rough=1.,far=(18,90),patch=None):
    """Ground from a scan. Two turned copies melt into each other so no tile is ever seen repeating; far away it settles into broad tones. patch=(colour, amount): darker stains."""
    g=G(name); P=g.n('NewGeometry').outputs['Position']; a=tmap(g,P,1/m); b=tmap(g,P,1/(m*1.43),(.37,.21,0),.93); f=g.rng(g.noise(.55/m*2,5,.62,v=P),.44,.56); i2=id2 or id
    c=g.mix(f,tx(g,id,'Diffuse',a,False),tx(g,i2,'Diffuse',b,False)); h=g.xyz(g.mix(f,tx(g,id,'Displacement',a,False),tx(g,i2,'Displacement',b,False)))[0]; r=g.xyz(g.mix(f,tx(g,id,'Rough',a,False),tx(g,i2,'Rough',b,False)))[0]
    big=g.noise(.05,6,.6,v=P); bg=g.noise(.45,5,.6,v=P); c=gain(g,hs(g,c,sat,val),tint); c=gain(g,c,g.rng(big,.3,.7,.72,1.22,False)) if False else hs(g,c,1.,g.mul(g.rng(big,.3,.7,.78,1.2,False),g.rng(bg,.3,.7,.86,1.12,False)))
    if patch: c=g.mix(g.mul(g.rng(g.noise(.9,6,.65,v=P),.52,.68),patch[1]),c,patch[0])
    g.bsdf(c,0.,g.mn(1.,g.mul(r,rough)),g.bump(g.mul(h,bump),1.,.9),spec=.3); return g.m
LAND={}
def land(k):
    if k not in LAND: z=np.load(f'{HERE}/land_{k}.npz'); h=z['h'][40:-40,40:-40].astype(np.float32)/65535; h=np.clip(h/np.percentile(h,99.95),0,1.05); LAND[k]=(h,z['w'][40:-40,40:-40].astype(np.float32)/255)
    return LAND[k]
def bil(A,u,v):
    n=A.shape[0]; x=np.clip(u*(n-1),0,n-1.001); y=np.clip(v*(n-1),0,n-1.001); i=x.astype(int); j=y.astype(int); a=x-i; b=y-j; return (A[j,i]*(1-a)+A[j,i+1]*a)*(1-b)+(A[j+1,i]*(1-a)+A[j+1,i+1]*a)*b
def range_(name,k,size,h,m,x0,x1,y0,y1,nx,ny,uv=(.5,.5),rot=0.,shape=None,z=0.):
    """A piece of the river-carved mountains. size = metres across the whole map, h = metres high; shape(x,y) multiplies the height (keeps a valley open)."""
    A,W=land(k); X,Y=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(y0,y1,ny)); c,s=math.cos(rot),math.sin(rot); u=uv[0]+(X*c-Y*s)/size; v=uv[1]+(X*s+Y*c)/size; u=1-np.abs(np.mod(u,2)-1); v=1-np.abs(np.mod(v,2)-1); H=bil(A,u,v)*h; w=bil(W,u,v)
    if shape is not None: H=H*shape(X,Y)
    H=H+h*.006*noise2(X/size*160,Y/size*160,k,4,.55)*np.minimum(1,H/(h*.08)); F=np.arange(nx*ny).reshape(ny,nx); F=np.stack([F[:-1,:-1],F[:-1,1:],F[1:,1:],F[1:,:-1]],-1).reshape(-1,4); me=D.meshes.new(name); n=len(F)
    me.vertices.add(nx*ny); me.vertices.foreach_set('co',np.stack([X,Y,H+z],-1).astype(np.float32).ravel()); me.loops.add(4*n); me.loops.foreach_set('vertex_index',F.astype(np.int32).ravel()); me.polygons.add(n); me.polygons.foreach_set('loop_start',np.arange(0,4*n,4,dtype=np.int32)); me.update(calc_edges=True); me.shade_smooth(); q=me.attributes.new('wash','FLOAT','POINT'); q.data.foreach_set('value',w.astype(np.float32).ravel()); return ob(name,me,m)
def crag(name,m=26.,tint=(.80,.68,.58),flat=(1.,.86,.70),haze=None,bump=1.,sat=.75,val=1.):
    """Bare granite: photographed rock on the slopes, gravel in the gullies and on the flats, air in between."""
    g=G(name); geo=g.n('NewGeometry'); P=geo.outputs['Position']; up=g.xyz(geo.outputs['True Normal'])[2]; a=tmap(g,P,1/m); b=tmap(g,P,1/(m*3.7),(.3,.6,.1),.7); f=g.rng(g.noise(.9/m,5,.6,v=P),.42,.58)
    c=g.mix(f,tx(g,'rock_face_03','Diffuse',a),tx(g,'cliff_side','Diffuse',b)); h=g.xyz(g.mix(f,tx(g,'rock_face_03','Displacement',a),tx(g,'cliff_side','Displacement',b)))[0]; c=gain(g,hs(g,c,sat,val),tint)
    at=g.t.nodes.new('ShaderNodeAttribute'); at.attribute_name='wash'; n=g.noise(3./m,5,.65,v=P); s=g.mx(g.rng(g.add(up,g.mul(g.sub(n,.5),.22)),.80,.94),g.mul(g.rng(at.outputs['Fac'],.42,.75),.85)); sd=gain(g,hs(g,tx(g,'dry_ground_rocks','Diffuse',tmap(g,P,1/(m*.5)),False),sat,val),flat); c=g.mix(s,c,sd); big=g.noise(.12/m,5,.6,v=P); c=hs(g,c,1.,g.rng(big,.3,.7,.72,1.22,False)); c=g.mix(g.mul(g.rng(g.noise(.5/m,6,.7,v=P,st=(1,1,.35)),.55,.72),.45),c,tuple(.10*x for x in tint))
    b_=g.bsdf(c,0.,.95,g.bump(g.mul(g.add(h,g.mul(n,.8)),.055*m*bump),1.,.85),spec=.15)
    if haze:
        cam=g.n('CameraData').outputs['View Distance']; k=g.sub(1.,g.ma('EXPONENT',g.mul(cam,-1./haze[1]))); e=g.n('Emission',{'Color':haze[0],'Strength':haze[2] if len(haze)>2 else 1.}); mx=g.n('MixShader',{0:k}); g.L(b_.outputs[0],mx.inputs[1]); g.L(e.outputs[0],mx.inputs[2]); g.L(mx.outputs[0],g.out.inputs[0]); g.haze=e
    return g.m
def floor(name,x0,x1,y0,y1,m,z=0.,nx=2,ny=2): return ridge(name,x0,x1,y0,y1,nx,ny,lambda u,v:0*u+z,m)
_stone0=stone_mat
def stone_mat(name,a,b,pores=0.,rough=.86,dust=.25):
    """Broken stone: photographed rock wrapped round every piece, tinted between a and b, no two alike."""
    g=G(name); rnd=g.n('ObjectInfo').outputs['Random']; Q=vadd(g,g.P,g.vec(g.mul(rnd,31.),g.mul(rnd,17.),g.mul(rnd,53.))); v=tmap(g,Q,.30); c=g.n('RGBToBW',{0:gain(g,tx(g,'rock_face_03','Diffuse',v),(1/.231,1/.144,1/.083))}).outputs[0]; h=g.xyz(tx(g,'rock_face_03','Displacement',v))[0]; hue=g.ma('FRACT',g.mul(rnd,7.13)); c=gain(g,g.mix(g.rng(g.noise(1.1,4,.6,v=Q),.35,.65),a,b),c) if False else g.mix(1.,g.mix(g.mul(g.add(hue,g.noise(1.1,4,.6,v=Q)),.5),a,b),c,'MULTIPLY'); c=hs(g,c,1.,g.rng(rnd,0,1,.62,1.45,False)); H=g.mul(h,.26)
    if pores: vo=g.n('TexVoronoi',{'Vector':g.n('VectorMath',{0:Q,1:g.n('TexNoise',{'Vector':Q,'Scale':5.}).outputs[1]},operation='ADD').outputs[0],'Scale':6.5}); p=g.rng(vo.outputs[0],.36,.14); p2=g.rng(g.vor(15.,v=Q),.32,.14); p=g.mx(p,g.mul(p2,.7)); c=g.mix(g.mul(p,.80*pores),c,tuple(x*.18 for x in a)); H=g.sub(H,g.mul(p,.20*pores))
    up=g.xyz(g.n('NewGeometry').outputs['Normal'])[2]; c=g.mix(g.mul(g.rng(up,.35,.95),g.mul(g.rng(h,.62,.40),dust)),c,(.36,.31,.25)); g.bsdf(c,0.,rough,g.bump(H,1.,1.),spec=.35); return g.m
# ---- factory: painted and bare steel from scans, real workshops behind the machine
def steel(nm,a,b,r=.32,cake=.4,paint=None):
    """a,b: dark and light tone of the bare metal. paint: colour of the coat on top, which is chipped and rusted where the photographed sheet is."""
    g=G(nm); rnd=g.n('ObjectInfo').outputs['Random']; Q=vadd(g,g.P,g.vec(g.mul(rnd,3.3),g.mul(rnd,5.1),g.mul(rnd,7.7))); v=tmap(g,Q,1/.62); dc=tx(g,'green_metal_rust','Diffuse',v); R,G_,B=g.xyz(dc); rh=g.xyz(tx(g,'green_metal_rust','Rough',v))[0]; hh=g.xyz(tx(g,'green_metal_rust','Displacement',v))[0]; sm=g.xyz(tx(g,'brushed_concrete','Rough',tmap(g,Q,1/.8)))[0]; du=g.xyz(tx(g,'brushed_concrete','Displacement',tmap(g,Q,1/.45)))[0]
    pt=g.n('NewGeometry').outputs['Pointiness']; sc1=g.noise(9,4,.75,v=Q,st=(1,1,34)); sc2=g.noise(11,4,.75,v=Q,st=(30,1,1.3)); scr=g.mul(g.add(sc1,sc2),.5); tone=g.mix(g.rng(g.noise(6,6,.65,v=Q),.3,.7),a,b); tone=gain(g,tone,g.rng(scr,.35,.65,.78,1.18,False)) if False else hs(g,tone,1.,g.rng(scr,.35,.65,.80,1.18,False)); k=g.mul(g.rng(g.add(du,g.mul(g.sub(g.noise(3.5,5,.65,v=Q),.5),.9)),.68,.86),cake*1.6)
    if paint:
        rust=g.rng(g.sub(R,G_),-.004,.012); lum=g.n('RGBToBW',{0:dc}).outputs[0]; pc=hs(g,paint,1.,g.rng(lum,.03,.10,.72,1.25,False)); wear=g.mx(g.mul(rust,.9),g.mul(g.rng(pt,.53,.60),g.rng(g.noise(30,4,.7,v=Q),.40,.62))); rc=g.mix(g.rng(g.noise(60,4,.7,v=Q),.4,.62),(.13,.050,.020),b); c=g.mix(wear,pc,rc); me=g.mul(wear,g.rng(g.noise(60,4,.7,v=Q),.45,.6)); ro=g.mix(wear,g.add(g.mul(rh,.55),.10),.55) if False else g.add(g.mul(rh,.42),g.add(.12,g.mul(wear,.25))); coat=.25
    else: c=tone; me=1.; ro=g.add(r*.75,g.add(g.mul(g.sub(sm,.5),.55),g.mul(scr,.18))); coat=0.
    k=g.mn(1.,k); c=g.mix(k,c,(.33,.315,.29)); me=g.mul(me,g.sub(1.,k)); ro=g.add(g.mul(ro,g.sub(1.,k)),g.mul(k,.92)); g.bsdf(c,me,ro,g.bump(g.add(g.mul(hh,.0011),g.add(g.mul(k,.0012),g.mul(scr,.00022))),1.,.9),coat=0.,spec=.5); return g.m
def deck(nm,scale=.9,tint='ffffff',rough=1.,val=1.,sat=.8,rot=0): return kit.pbr(nm,'raw_plank_wall',1/scale,tint=tint,rough=rough,val=val,sat=sat,coord='Object',bump=1.6,rot=rot)
def workshop(which='industrial_workshop_foundry',light=.5,rot=0,seen=None,fl=-.62,span=13,wet=.5):
    """A real factory hall all around, thrown out of focus by the lens, with a worn concrete floor under the machine."""
    kit.sky(which,light,rot,seen=seen); m=soil('FloorM','garage_floor',2.1,(1.05,1.05,1.08),.012,.35,.9,'brushed_concrete',.62,patch=((.05,.048,.045),.55)); return floor('Floor',-span,span,-span,span,m,fl)
def bolts(nm,pts,r,m,axis='Y',h=None):
    """Hex heads with washers. pts: centres."""
    out=[]
    for i,p in enumerate(pts): out+=[cyl(f'{nm}w{i}',p,r*1.45,r*.35,axis,m,28,bevel=r*.08),cyl(f'{nm}h{i}',tuple(p[j]+((-r*.55 if axis=='Y' else 0) if j==1 else (r*.55 if axis=='Z' and j==2 else 0)) for j in range(3)),r,h or r*1.0,axis,m,6,bevel=r*.10)]
    return out
def hose(nm,P,r,m,fit=None,n=40):
    p=[Vector(q) for q in P]; q=np.array([sum((c*b for c,b in zip(p,((1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3))),Vector()) for t in np.linspace(0,1,n)]); o=tubes(nm,[q],r,m,16,seed=1); o.visible_shadow=True; out=[o]
    if fit:
        for a,b in((q[0],q[2]),(q[-1],q[-3])): e=cyl(nm+'F',(0,0,0),r*1.45,r*4,'Z',fit,6,bevel=r*.1); e.rotation_mode='QUATERNION'; e.rotation_quaternion=Vector(b-a).to_track_quat('Z','Y'); e.location=a; out.append(e)
    return out
def weld(nm,a,b,r,m):
    """A stacked bead along an edge."""
    a,b=Vector(a),Vector(b); L=(b-a).length; n=int(L/(r*.55)); t=np.linspace(0,1,n*2+1); q=np.array([a.lerp(b,x) for x in t]); o=tubes(nm,[q],r,m,8,seed=2); V=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',V); V=V.reshape(-1,3); c=np.repeat(q,8,0); k=(.72+.42*np.abs(np.sin(np.arange(len(q))*math.pi/2)))[:,None]; V=c+(V-c)*np.repeat(k,8,0); o.data.vertices.foreach_set('co',V.ravel()); o.data.update(); o.visible_shadow=True; return o
# ---- outdoors
class heaven:
    """Photographed sky whose light, look and tint can be moved in time. azim = world bearing (degrees, from +x) at which the picture's sun should stand."""
    SUN={'goegap_road':.594,'klippad_sunrise_2':.565,'kiara_1_dawn':.615,'goegap':.605}
    def __init__(s,name,azim,light=1.,seen=None,tint=(1,1,1),sat=1.):
        kit.sky(name,light,0,sat=sat,seen=light if seen is None else seen); n=sc.world.node_tree.nodes; s.L,s.S=n['Light'],n['Seen']; s.mp=next(q for q in n if q.type=='MAPPING'); s.mp.inputs['Rotation'].default_value=(0,0,math.radians(180-360*s.SUN[name]-azim)); s.T=next(q for q in n if q.type=='MIX'); s.set(light,s.S.inputs[1].default_value,tint)
    def set(s,light,seen=None,tint=None):
        s.L.inputs[1].default_value=light; s.S.inputs[1].default_value=light if seen is None else seen
        if tint is not None: s.T.inputs[7].default_value=(*tint,1)
def boulders(nm,P,size,seed=0,which='namaqualand_boulders_01'):
    """Scanned boulders set into the ground at the given points."""
    e=place(which,(0,0,-900)); bpy.context.view_layer.update(); src=[]
    for o in kids(e):
        if o.type!='MESH' or o.hide_render: continue
        me=o.data.copy(); V=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); c=(V.max(0)+V.min(0))/2; V=(V-c)/(V.max(0)-V.min(0)).max(); me.vertices.foreach_set('co',V.ravel()); me.update(); src.append((me,list(o.data.materials)))
    for o in kids(e): o.hide_render=True
    r=np.random.default_rng(seed); P=np.asarray(P,float); out=[]
    for i,p in enumerate(P):
        me,_=src[r.integers(len(src))]; k=size*(.35+1.3*r.random()**2.4); o=D.objects.new(nm,me); sc.collection.objects.link(o); o.location=(p[0],p[1],p[2]+k*.16); o.rotation_euler=(r.uniform(-.3,.3),r.uniform(-.3,.3),r.uniform(0,6.28)); o.scale=(k,k*r.uniform(.8,1.1),k*r.uniform(.75,1.)); out.append(o)
    return out
def paintw(name,id='painted_plaster_wall',m=1.,tint=(1,1,1),bump=.004,rough=1.,sat=.6,coord='World',grime=0.):
    """Rendered or painted wall from a scan; grime runs down from edges."""
    g=G(name); P=g.n('NewGeometry').outputs['Position'] if coord=='World' else g.P; v=tmap(g,P,1/m); w=tmap(g,P,1/(m*1.7),(.3,.1,.6)); f=g.rng(g.noise(.8/m,4,.6,v=P),.42,.58); c=g.mix(f,tx(g,id,'Diffuse',v),tx(g,id,'Diffuse',w)); h=g.xyz(g.mix(f,tx(g,id,'Displacement',v),tx(g,id,'Displacement',w)))[0]; r=g.xyz(tx(g,id,'Rough',v))[0]; c=gain(g,hs(g,c,sat),tint); c=hs(g,c,1.,g.rng(g.noise(.35,6,.62,v=P),.3,.7,.86,1.10,False))
    if grime: c=g.mix(g.mul(g.rng(g.noise(1.3,5,.7,v=P,st=(1,1,.10)),.52,.78),grime),c,tuple(.42*x*y for x,y in zip(tint,(.62,.52,.42))))
    g.bsdf(c,0.,g.mn(1.,g.mul(r,rough)),g.bump(g.mul(h,bump),1.,.9),spec=.35); return g.m
