"""House parts: star-pattern carving, wooden bay windows with turned lattice, arches, palms, woven Sadu, coffee set."""
from base import *
DIS=[]      # value nodes of every dissolving material: [(material, [node per opening])]
OPEN=[]     # openings in the skin: (cx, cz, half width, half height)
# ---------------------------------------------------------------- patterns drawn with numbers
def _sm(d,w): return np.clip(1-np.abs(d)/w,0,1)**.7
def star_field(px=512):
    """One tile of an eight-point star and cross lattice, as a height picture 0..1 (raised straps, sunken stars)."""
    u,v=np.meshgrid(np.linspace(-1,1,px,endpoint=False),np.linspace(-1,1,px,endpoint=False)); u=np.abs(u);v=np.abs(v)
    def star(x,y,s): return np.minimum(np.maximum(x,y),(x+y)/math.sqrt(2))-s
    d=star(u,v,.7071); d2=star(u,v,.40); d3=star(1-u,1-v,.29); r=np.hypot(u,v); a=np.arctan2(v,u); pet=np.abs(np.cos(4*a)); d4=r-.13-.10*pet
    h=.30+.0*u; h=np.where(d<0,.18,.34); h=np.maximum(h,.95*_sm(d,.085)); h=np.maximum(h,.72*_sm(d2,.055)); h=np.maximum(h,.66*_sm(d3,.055)); h=np.maximum(h,np.where(d4<0,.40+.35*np.clip(-d4/.12,0,1)**.6,0)); return np.repeat(h[...,None],3,2)
def pic(nm,fn):
    if nm not in D.images: i=kit.img(nm,fn()); i.colorspace_settings.name='Non-Color' if nm.startswith('H_') else 'sRGB'
    return D.images[nm]
def picn(g,im,vec,box=True):
    t=g.t.nodes.new('ShaderNodeTexImage'); t.image=im
    if box: t.projection='BOX'; t.projection_blend=.02
    g.L(vec,t.inputs[0]); return t.outputs[0]
def star_h(g,P,tile): return g.xyz(picn(g,pic('H_star',star_field),tmap(g,P,1/tile)))[0]
# ---------------------------------------------------------------- the skin that opens
WALL=[False]; DISW=[]
def fin(g,b):
    """Lets the finished skin open through ragged edges round every opening."""
    if not OPEN: return g.m
    P=g.n('NewGeometry').outputs['Position']; x,y,z=g.xyz(P)
    if WALL[0]:      # the street wall simply sinks away from the top
        q=g.t.nodes.new('ShaderNodeValue'); q.outputs[0].default_value=9.; q.name='DW'; DISW.append((g.m.name,'DW')); e=g.sub(q.outputs[0],g.add(z,g.mul(g.sub(g.noise(1.1,7,.6,v=P),.5),2.2))); tr=g.n('BsdfTransparent'); mx=g.n('MixShader',{0:g.ma('GREATER_THAN',e,0.)}); g.L(tr.outputs[0],mx.inputs[1]); g.L(b.outputs[0],mx.inputs[2]); g.L(mx.outputs[0],g.out.inputs[0]); return g.m
    n=g.mul(g.sub(g.noise(.85,7,.60,v=P),.5),1.5); e=None; L=[]
    for i,(cx,cz,hw,hh) in enumerate(OPEN):
        q=g.t.nodes.new('ShaderNodeValue'); q.name=f'OP{i}'; L.append((g.m.name,f'OP{i}')); a=g.mul(g.ma('ABSOLUTE',g.sub(x,cx)),1/hw); c=g.mul(g.ma('ABSOLUTE',g.sub(z,cz)),1/hh); d=g.ma('POWER',g.add(g.ma('POWER',a,5.),g.ma('POWER',c,5.)),.2); d=g.sub(g.add(d,g.mul(n,.22)),q.outputs[0]); e=d if e is None else g.mn(e,d)
    tr=g.n('BsdfTransparent'); mx=g.n('MixShader',{0:g.ma('GREATER_THAN',e,0.)}); g.L(tr.outputs[0],mx.inputs[1]); g.L(b.outputs[0],mx.inputs[2]); g.L(mx.outputs[0],g.out.inputs[0]); DIS.append(L); return g.m
def _set(k,v):
    m=D.materials.get(k[0]); n=m and m.node_tree and m.node_tree.nodes.get(k[1])
    if n and len(n.outputs): n.outputs[0].default_value=v
def opened(v): [_set(q,v[i]) for L in DIS for i,q in enumerate(L)]
def wallsink(v): [_set(q,v) for q in DISW]
def skinm(name,id,m,tint=(1,1,1),sat=.7,val=1.,bump=.004,rough=1.,star=0.,tile=.36,grime=0.,norm=1.,rot=0.,coord='World',polish=None,pan=None,joint=.006,strata=0.):
    """Any scanned surface; star>0 carves the star lattice into it (depth in metres)."""
    g=G(name); W=g.n('NewGeometry').outputs['Position']; P=W if coord=='World' else g.P; v=tmap(g,P,1/m,rot=rot); c=tx(g,id,'Diffuse',v,blend=.1); h=g.xyz(tx(g,id,'Displacement',v,blend=.1))[0]; r=g.xyz(tx(g,id,'Rough',v,blend=.1))[0]; c=gain(g,hs(g,c,sat,val),tuple(norm*t for t in tint)); c=hs(g,c,1.,g.rng(g.noise(.45,6,.62,v=W),.3,.7,.84,1.12,False)); H=g.mul(h,bump)
    if star: s=star_h(g,P,tile); H=g.add(H,g.mul(s,star)); c=hs(g,c,1.,g.rng(s,.1,.8,.42,1.10))
    if pan:      # cladding: sawn stone panels with open joints, every panel its own tone
        x,y,z=g.xyz(W); u=g.add(x,y); row=g.ma('FLOOR',g.mul(z,1/pan[1])); uu=g.add(u,g.mul(g.ma('MODULO',row,2.),pan[0]*.5)); idc=g.vec(g.ma('FLOOR',g.mul(uu,1/pan[0])),row,3.); wn=g.n('TexWhiteNoise',{'Vector':idc}).outputs['Value']; c=hs(g,c,1.,g.rng(wn,0.,1.,.86,1.12,False))
        if strata: sn=g.noise(3.2,6,.62,v=vadd(g,W,g.vec(g.mul(wn,7.),0.,g.mul(wn,5.))),st=(.35,.35,5.)); c=hs(g,c,1.,g.rng(sn,.32,.68,1-strata,1+strata*.7,False)); po=g.rng(g.noise(30.,4,.6,v=W,st=(.5,.5,3.2)),.60,.70); c=g.mix(g.mul(po,.45),c,(.30,.24,.17)); H=g.sub(H,g.mul(po,.0016))
        nz=g.ma('ABSOLUTE',g.xyz(g.n('NewGeometry').outputs['True Normal'])[2]); jt=g.mul(g.mx(g.line(z,pan[1],joint),g.line(uu,pan[0],joint)),g.rng(nz,.6,.4)); c=g.mix(g.mul(jt,.80),c,(.10,.085,.065)); H=g.sub(H,g.mul(jt,.006))
    if grime: c=g.mix(g.mul(g.rng(g.noise(1.1,6,.7,v=W,st=(1,1,.12)),.50,.80),grime),c,tuple(.45*x*y for x,y in zip(tint,(.62,.52,.42))))
    b=g.bsdf(c,0.,polish if polish else g.mn(1.,g.mul(r,rough)),g.bump(H,1.,.95),spec=.4); return fin(g,b)
def cutm(name,col=(.13,.085,.045),tile=.42,cut=.46,rough=.34):
    """Laser-cut metal screen: the star lattice as real holes."""
    g=G(name); W=g.n('NewGeometry').outputs['Position']; s=star_h(g,W,tile); n=g.noise(9,5,.6,v=W); b=g.bsdf(g.mix(n,tuple(.8*c for c in col),tuple(1.25*c for c in col)),.75,rough,g.bump(g.noise(60,3,.6,v=W),.0004),spec=.5); q=fin(g,b); src=g.out.inputs[0].links[0].from_socket; tr=g.n('BsdfTransparent'); mx=g.n('MixShader',{0:g.ma('GREATER_THAN',s,cut)}); g.L(tr.outputs[0],mx.inputs[1]); g.L(src,mx.inputs[2]); g.L(mx.outputs[0],g.out.inputs[0]); return g.m
def roomglass(name,col='ffb163',e=2.2,z0=0.,z1=3.,sheer=.6,fold=52.):
    """A window at dusk: sky on the pane, a lit room and drawn sheer curtains behind it."""
    g=G(name); W=g.n('NewGeometry').outputs['Position']; x,y,z=g.xyz(W); u=g.add(x,y); f=g.add(.74,g.mul(g.ma('SINE',g.add(g.mul(u,fold),g.mul(g.noise(2.6,2,.5,v=W),6.))),.26)); up=g.rng(z,z0,z1,.42,1.15); lamp=g.rng(g.noise(.55,2,.5,v=W),.3,.7,.55,1.25,False); st=g.mul(g.mul(g.mul(g.add(1-sheer,g.mul(f,sheer)),up),lamp),e); b=g.bsdf((.015,.018,.02),0.,.03,emit=tuple(lin(col)[:3]),est=st,spec=.8,coat=1.,coat_r=.01); return fin(g,b)
def glowm(name,col,e,z0=None,z1=None):
    g=G(name); P=g.n('NewGeometry').outputs['Position']; k=g.rng(g.noise(1.7,3,.5,v=P),.3,.7,.55,1.25,False); em=g.n('Emission',{'Color':tuple(lin(col)[:3]),'Strength':g.mul(k,e)}); g.L(em.outputs[0],g.out.inputs[0]); fin(g,em); return g.m
# ---------------------------------------------------------------- gathering many small parts into one mesh
class Kit:
    def __init__(s): s.V=[];s.F=[];s.n=0
    def add(s,V,F): V=np.asarray(V,float); s.V.append(V); s.F+=[tuple(i+s.n for i in f) for f in F]; s.n+=len(V); return s
    def box(s,x0,x1,y0,y1,z0,z1): return s.add([(x,y,z) for z in(z0,z1) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0)])
    def prism(s,pts,t0,t1,ax='x'):
        """closed outline pushed along an axis; pts are the two other coordinates"""
        n=len(pts); f=(lambda t,a,b:(t,a,b)) if ax=='x' else (lambda t,a,b:(a,t,b)) if ax=='y' else (lambda t,a,b:(a,b,t)); return s.add([f(t,a,b) for t in(t0,t1) for a,b in pts],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n))[::-1],tuple(range(n,2*n))])
    def bar(s,p,q,r,k=6):
        p,q=np.array(p,float),np.array(q,float); t=q-p; t/=np.linalg.norm(t); u=np.cross(t,(0,0,1.) if abs(t[2])<.9 else (1.,0,0)); u/=np.linalg.norm(u); w=np.cross(t,u); a=np.arange(k)*2*np.pi/k; R=r*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*w); return s.add(np.concatenate([p+R,q+R]),[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]+[tuple(range(k))[::-1],tuple(range(k,2*k))])
    def put(s,VF,M):
        V,F=VF; M=np.array(M); return s.add(np.asarray(V)@M[:3,:3].T+M[:3,3],F)
    def vf(s): return np.concatenate(s.V),s.F
    def make(s,nm,m,bevel=0,smooth=True,seg=2):
        V,F=s.vf(); me=D.meshes.new(nm); me.from_pydata(V.tolist(),[],F); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        if bevel: bmesh.ops.bevel(bm,geom=[e for e in bm.edges if len(e.link_faces)==2 and e.calc_face_angle(0)>.6],offset=bevel,segments=seg,profile=.5,affect='EDGES',clamp_overlap=True)
        bm.to_mesh(me); bm.free()
        if smooth: me.shade_smooth(); me.set_sharp_from_angle(angle=.75)
        return ob(nm,me,m)
def T(x=0,y=0,z=0,rz=0,s=1): return Matrix.Translation((x,y,z))@Matrix.Rotation(rz,4,'Z')@Matrix.Scale(s,4)
def arch(x,a,k=.30):
    """height of a pointed arch over its springing line, half width a"""
    R=a*(1+k); return math.sqrt(max(0,R*R-(min(abs(x),a)+R-a)**2))
def arch_plate(K,w,z0,z1,a,spring,y0,y1,k=.30,n=28):
    """board of width w from z0 to z1 with a pointed opening (half width a, springing at height spring)"""
    X=[-w/2]+[-a*math.cos(math.pi*i/n) for i in range(n+1)]+[w/2]
    K.box(-w/2,-a,y0,y1,z0,z1); K.box(a,w/2,y0,y1,z0,z1)
    for p,q in zip(X[1:-1],X[2:-1]): zp,zq=spring+arch(p,a,k),spring+arch(q,a,k); K.add([(p,y0,zp),(q,y0,zq),(q,y0,z1),(p,y0,z1),(p,y1,zp),(q,y1,zq),(q,y1,z1),(p,y1,z1)],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(3,2,6,7)])
_LT={}
def lattice(w,h,p=.058):
    """Turned wooden lattice: crossed rods with a bead on every crossing."""
    key=(round(w,3),round(h,3),p)
    if key in _LT: return _LT[key]
    K=Kit(); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1); bv=np.array([v.co for v in bm.verts]); bf=[tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); nx=max(2,round(w/p)); nz=max(2,round(h/p)); px,pz=w/nx,h/nz; r=.0052
    for i in range(nx+1): K.bar((-w/2+i*px,0,0),(-w/2+i*px,0,h),r,5)
    for j in range(nz+1): K.bar((-w/2,0,j*pz),(w/2,0,j*pz),r,5)
    for i in range(nx+1):
        for j in range(nz+1): K.add(bv*(.0145,.0125,.0145)+(-w/2+i*px,0,j*pz),bf)
    for i in range(nx):
        for j in range(nz):
            if (i+j)%2==0: x,z=-w/2+(i+.5)*px,(j+.5)*pz; K.bar((x-px/2,0,z-pz/2),(x+px/2,0,z+pz/2),r*.8,4); K.bar((x-px/2,0,z+pz/2),(x+px/2,0,z-pz/2),r*.8,4)
    _LT[key]=K.vf(); return _LT[key]
def merlon(w,h,t):
    q=[(-.5,0),(.5,0),(.5,.30),(.34,.30),(.34,.52),(.20,.52),(.20,.72),(.09,.72),(0,1),(-.09,.72),(-.20,.72),(-.20,.52),(-.34,.52),(-.34,.30),(-.5,.30)]; K=Kit(); K.prism([(a*w,b*h) for a,b in q],-t/2,t/2,'y'); return K.vf()
class rawshan:
    """Bay window hung on a wall. Local frame: x along the wall, -y outwards, z up from the sill of the box. floors stacks identical boxes."""
    def __init__(s,W,C,L,GL,w=2.3,h=2.9,d=.62,n=4,M=Matrix(),crown=True,corbel=True,bevel=.004):
        K=Kit();P=Kit();Q=Kit();E=Kit(); z1,z2,z3=.72,h-.62,h-.20; ns=1
        if corbel:
            for i in range(6): f=(i+1)/6; dd=d*(1-(1-f)**1.7); K.box(-w/2*(.80+.20*f),w/2*(.80+.20*f),-dd,0,-.50+.08*i,-.50+.08*i+.085)
            for x in np.linspace(-w/2+.16,w/2-.16,n+1):
                pr=[(0,-.95),(-.05,-.93),(-.10,-.80),(-.09,-.70),(-d*.55,-.54),(-d*.72,-.40),(-d*.70,-.28),(0,-.28)]; K.prism(pr,x-.045,x+.045,'x')
        K.box(-w/2,w/2,-d,0,0,.05); K.box(-w/2-.03,w/2+.03,-d-.03,0,z1-.03,z1+.04); K.box(-w/2-.03,w/2+.03,-d-.03,0,z2-.03,z2+.04)
        for i,(o,dz) in enumerate(((.05,.0),(.10,.06),(.17,.12),(.22,.17))): K.box(-w/2-o,w/2+o,-d-o,0,z3+dz,z3+dz+.065)
        def face(ww,k,F):       # one side of the box, drawn at y=0 looking out
            pw=ww/k
            for i in range(k+1): x=-ww/2+i*pw; X=min(max(x,-ww/2+.03),ww/2-.03); K.put(Kit().box(X-.032,X+.032,-.012,.055,0,z3).vf(),F)
            for i in range(k):
                x=-ww/2+(i+.5)*pw; iw=pw-.064
                P.put(Kit().box(x-iw/2,x+iw/2,.010,.030,.05,z1).vf(),F); K.put(Kit().box(x-iw/2+.0,x+iw/2,.0,.018,.05,.10).vf(),F); K.put(Kit().box(x-iw/2,x+iw/2,.0,.018,z1-.09,z1-.02).vf(),F)
                P.put(Kit().box(x-iw/2,x+iw/2,.010,.030,z2+.04,z3).vf(),F)
                zm=z1+.04+(z2-z1)*.46; K.put(Kit().box(x-iw/2,x+iw/2,-.004,.045,zm-.026,zm+.026).vf(),F)
                Q.put(lattice(iw,zm-.026-z1-.04),F@Matrix.Translation((x,.022,z1+.04))); Q.put(lattice(iw,z2-.03-zm-.026),F@Matrix.Translation((x,.022,zm+.026)))
                A=Kit(); a=iw/2-.035; arch_plate(A,iw,zm+.026,z2-.03,a,z2-.03-arch(0,a)-.05,-.002,.014,n=14); K.put(A.vf(),F@Matrix.Translation((x,0,0)))
        face(w,n,Matrix.Translation((0,-d,0))); face(d,ns,Matrix.Translation((-w/2,-d/2,0))@Matrix.Rotation(-math.pi/2,4,'Z')); face(d,ns,Matrix.Translation((w/2,-d/2,0))@Matrix.Rotation(math.pi/2,4,'Z'))
        if crown:
            m=merlon(.17,.24,.03); k=int((w+.4)/.18)
            for i in range(k): K.put(m,Matrix.Translation((-(k-1)*.09+i*.18,-d-.19,z3+.23)))
            for s_ in(-1,1):
                for i in range(int(d/.18)+1): K.put(m,Matrix.Translation((s_*(w/2+.19),-.09-i*.18,z3+.23))@Matrix.Rotation(math.pi/2,4,'Z'))
        E.box(-w/2+.07,w/2-.07,-d+.16,-.02,z1,z2); s.o=[K.make('RwK',W,bevel),P.make('RwP',C),Q.make('RwL',L),E.make('RwE',GL,smooth=False)]
        for o in s.o: o.matrix_world=M
def portal(ST,CV,WD,WC,BR,GL,M=Matrix(),w=3.1,h=4.15,d=.55,a=1.02,spring=2.15):
    """Carved stone frame with a pointed arch, a double door set back in it, pierced fanlight above."""
    K=Kit(); arch_plate(K,w,0,h,a+.26,spring,-d,-d+.20); K.box(-w/2-.08,w/2+.08,-d-.08,0,h,h+.14); K.box(-w/2-.14,w/2+.14,-d-.14,0,h+.14,h+.26); o=[K.make('PoF',CV,0)]
    K=Kit(); arch_plate(K,2*a+.52,0,spring+arch(0,a+.26)+.02,a,spring,-d+.14,-.06); K.box(-w/2,-a-.20,-d+.20,0,0,h); K.box(a+.20,w/2,-d+.20,0,0,h); K.box(-w/2,w/2,-d+.2,0,spring+arch(0,a+.26),h);
    for sx in(-1,1):
        x=sx*(w/2+.13); K.box(x-.13,x+.13,-d-.05,0,0,.42); K.box(x-.10,x+.10,-d-.02,0,.42,h-.30); K.box(x-.14,x+.14,-d-.06,0,h-.30,h)
    o.append(K.make('PoS',ST,.012))
    m=merlon(.26,.34,.06); K=Kit(); [K.put(m,Matrix.Translation((-.27*5.5+.27*i,-d-.05,h+.26))) for i in range(12)]; o.append(K.make('PoM',CV,.006))
    K=Kit();P=Kit();B=Kit();H=spring+.02
    for s in(-1,1):
        x0,x1=(0.012,a) if s>0 else (-a,-.012); lw=a-.012; K.box(x0,x1,-.10,-.03,0,H)
        for zz0,zz1 in((.12,.62),(.74,1.40),(1.52,2.05)):
            for j in(0,1):
                p0=x0+.09+j*(lw-.09)/2; p1=p0+(lw-.09)/2-.09; K.box(p0-.035,p1+.035,-.122,-.10,zz0-.035,zz1+.035); P.box(p0,p1,-.132,-.12,zz0,zz1)
        for zz in(.065,.68,1.46,2.11):
            for x in np.linspace(x0+.06,x1-.06,7):
                q=lathe('q',[(.0,.020),(.010,.018),(.018,.010),(.021,0)],(0,0,0),None,10); V=np.array([v.co for v in q.data.vertices]); F=[tuple(p.vertices) for p in q.data.polygons]; D.objects.remove(q); B.put((V,F),Matrix.Translation((x,-.10,zz))@Matrix.Rotation(math.pi/2,4,'X'))
        B.put(Kit().box(-.03,.03,-.012,0,-.17,.17).vf(),Matrix.Translation((s*.085,-.123,1.07))); r=[(s*.085+.052*math.cos(t),-.150,1.02+.066*math.sin(t)) for t in np.linspace(0,2*math.pi,29)]; [B.bar(p,q,.009,8) for p,q in zip(r,r[1:])]
    K.box(-.05,.05,-.145,-.09,0,H); K.box(-a,a,-.14,-.02,H,H+.13); o+=[K.make('DoK',WD,.004),P.make('DoP',WC,.004),B.make('DoB',BR)]
    L=Kit(); V,F=lattice(2*a,arch(0,a)-.05,.085); V=V+np.array([0,-.075,H+.13]);
    keep=np.array([v[2]<spring+arch(v[0],a)+.02 for v in V]); F=[f for f in F if all(keep[i] for i in f)]; L.add(V,F); o.append(L.make('DoL',WD)); E=Kit(); E.box(-a,a,-.045,-.04,H+.1,spring+arch(0,a)+.05); o.append(E.make('DoG',GL,smooth=False))
    for q in o: q.matrix_world=M
    return o
# ---------------------------------------------------------------- date palm
def palm(M=Matrix(),h=6.8,seed=1,nf=46):
    r=np.random.default_rng(seed); g=G('PalmB'); P=g.P; n=g.noise(9,6,.7); c=g.mix(g.rng(n,.3,.7),(.075,.052,.034),(.20,.145,.095)); g.bsdf(c,0.,.95,g.bump(g.noise(40,5,.7,st=(1,1,.2)),.02,.9)); bk=g.m
    g=G('PalmL'); rd=g.n('ObjectInfo').outputs['Random']; n=g.noise(2.,4,.6); c=g.mix(g.add(g.mul(n,.6),g.mul(rd,.4)),(.030,.062,.026),(.115,.150,.062)); b=g.bsdf(c,0.,.48,spec=.4); t=g.n('BsdfTranslucent',{'Color':gain(g,c,(1.2,1.5,.6))}); mx=g.n('MixShader',{0:.28}); g.L(b.outputs[0],mx.inputs[1]); g.L(t.outputs[0],mx.inputs[2]); g.L(mx.outputs[0],g.out.inputs[0]); lf=g.m
    bx,by=r.normal(0,.35,2); top=lambda t:np.array([bx*t*t,by*t*t,h*t]); K=Kit(); ts=np.linspace(0,1,40); rad=lambda t:.27-.09*t+.10*math.exp(-t*14); V=[]
    for t in ts: V+=[tuple(top(t)+np.array([rad(t)*math.cos(a),rad(t)*math.sin(a),0])) for a in np.arange(18)*2*np.pi/18]
    K.add(V,[(j*18+i,j*18+(i+1)%18,(j+1)*18+(i+1)%18,(j+1)*18+i) for j in range(39) for i in range(18)])
    m=int(h*62)
    for i in range(m):      # cut leaf bases in a spiral
        t=i/m; a=i*2.39996+r.normal(0,.05); p=top(t); q=rad(t); s=.085*(1.15-.25*t); u=np.array([math.cos(a),math.sin(a),0]); w=np.array([-u[1],u[0],0]); z=np.array([0,0,1.]); o_=.075+.02*r.random()
        b0=p+u*(q-.03); K.add([b0-w*s-z*.06,b0+w*s-z*.06,b0+w*s*.55+z*.07,b0-w*s*.55+z*.07,b0+u*o_-w*s*.62+z*.055,b0+u*o_+w*s*.62+z*.055,b0+u*(o_+.018)+w*s*.40+z*.105,b0+u*(o_+.018)-w*s*.40+z*.105],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)])
    tr=K.make('PalmT',bk,smooth=False); tr.matrix_world=M; out=[tr]; FR=[]
    for k in range(4):
        K=Kit(); L=3.1+.3*k; n=30; sx=np.linspace(0,1,n); cx=L*(sx-.10*sx**3); cz=-(.55+.18*k)*sx**2.2*L*.55; pts=np.stack([cx,0*sx,cz],1); [K.bar(pts[i],pts[i+1],.020*(1-.8*sx[i])+.003,5) for i in range(n-1)]; nl=88
        for i in range(nl):
            t=.13+.87*i/(nl-1); x=np.interp(t,sx,cx); z=np.interp(t,sx,cz); dx=np.interp(min(1,t+.02),sx,cx)-np.interp(t-.02,sx,cx); dz=np.interp(min(1,t+.02),sx,cz)-np.interp(t-.02,sx,cz); T_=np.array([dx,0,dz]); T_/=np.linalg.norm(T_); Nn=np.array([-T_[2],0,T_[0]]); ll=.60*math.sin(math.pi*min(1,.18+.80*t))**.7*(1-.35*t)+.06
            for sd in(-1,1):
                an=math.radians(50-22*t+r.normal(0,5)); lift=.42+r.normal(0,.16); dr=T_*math.cos(an)+np.array([0,sd,0])*math.sin(an)*.92+Nn*lift*math.sin(an); dr/=np.linalg.norm(dr); wv=np.cross(dr,Nn); wv/=np.linalg.norm(wv)+1e-9; wv=wv*.6+Nn*.55*sd*0+T_*.4; wv/=np.linalg.norm(wv); w=.0125; p=np.array([x,0,z]); m1=p+dr*ll*.5+np.array([0,0,-.015]); e=p+dr*ll+np.array([0,0,-.09*ll/.5]); K.add([p-wv*w*.6,p+wv*w*.6,m1+wv*w,m1-wv*w,e],[(0,1,2,3),(3,2,4)])
        o=K.make(f'Fr{seed}{k}',lf,smooth=False); FR.append(o.data); D.objects.remove(o)
    c0=top(1.)
    for i in range(nf):
        t=(i+.5)/nf; a=i*2.39996+r.normal(0,.12); el=lerp(80,-38,t**.85)+r.normal(0,5); o=D.objects.new('Frond',FR[r.integers(4)]); sc.collection.objects.link(o); k=(.72+.42*math.sin(math.pi*min(1,.25+t*.8)))*r.uniform(.9,1.1); o.matrix_world=M@Matrix.Translation(tuple(c0+np.array([0,0,-.30*t+.05])))@Matrix.Rotation(a,4,'Z')@Matrix.Rotation(-math.radians(el),4,'Y')@Matrix.Rotation(r.normal(0,.35),4,'X')@Matrix.Scale(k,4); out.append(o)
    return out
def wingnut(s):
    """cast wing nut in its own plane, axis z, half span about 1.5 s"""
    K=Kit(); q=[(.42,0),(.42,.55),(.30,.62),(.24,.62),(.24,0)]; n=20
    for a in range(n):
        A,B=2*math.pi*a/n,2*math.pi*(a+1)/n; [K.add([(r*s*math.cos(t),r*s*math.sin(t),z*s) for (r,z) in(q[i],q[(i+1)%5]) for t in(A,B)],[(0,1,3,2)]) for i in range(5)]
    for sg in(-1,1): K.prism([(sg*x*s,y*s) for x,y in((.34,-.30),(1.05,-.20),(1.50,-.26),(1.56,.10),(1.10,.22),(.34,.30))],.10*s,.36*s,'z')
    K.add([(1.0*s*math.cos(t),1.0*s*math.sin(t),z) for z in(-.08*s,0) for t in np.arange(20)*2*np.pi/20],[(i,(i+1)%20,20+(i+1)%20,20+i) for i in range(20)]+[tuple(range(20,40)),tuple(range(20))[::-1]]); return K.vf()
