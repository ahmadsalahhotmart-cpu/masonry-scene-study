# places.py : where the steel and the materials scenes stand. Every scene has its own ground, its own hour and its own light: yard (steel stock yard, morning) | roof (top slab at sunset, then at night under floodlights) | under (inside a raw concrete floor, sun falling in) | store (materials warehouse) | rock (a plot cut into the granite) | district (a new quarter going up, late afternoon)
from base import *
from heritage import Kit,T
import yardkit as Y
FR_=lambda n='FrP':paintw(n,'brushed_concrete',1.6,(1.85,1.95,2.2),.006)
def slab_(nm,x0,x1,y0,y1,z,t=.25,tone=(1.5,1.55,1.75),sat=.6): return box(nm,x0,x1,y0,y1,z-t,z,soil(nm+'M','brushed_concrete',2.4,tone,.012,sat),.01)
def sunat(name):      # where the bright part of a photographed sky lies, as a share of its width
    im=D.images.load(f'{kit.AS}/hdri/{name}.hdr',check_existing=True); w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(h,w,4)[h//2-h//40:h//2+h//5,:,:3].sum((0,2)); k=max(1,w//48); a=np.convolve(np.concatenate([a[-k:],a,a[:k]]),np.ones(2*k+1),'valid'); return float(np.argmax(a))/w
def skyat(name,azim,light,seen=None,tint=(1,1,1),sat=1.): heaven.SUN.setdefault(name,None) or heaven.SUN.__setitem__(name,sunat(name)); return heaven(name,azim,light,seen,tint,sat)
def hills(k,haze,col,x=(-1500,1500),y=(140,2300),h=340,open_=(150,620),z=-6,uv=(.28,.22),tint=(.74,.69,.64),sat=.40,size=13000):
    rm=crag('Rock',26,tint=tint,sat=sat,haze=(tuple(lin(col)[:3]),haze[0],haze[1])); range_('Hills',k,size,h,rm,*x,*y,700,520,uv,shape=lambda x,y:vss(*open_,np.hypot(x,y)),z=z); return rm
def crane(nm,at,h,jib,a,m,cab=None):
    """tower crane: lattice mast, long jib with its trolley line, short counter jib, tie bars"""
    K=Kit(); w=.9; n=int(h/2.2)
    for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1)): K.bar((sx*w,sy*w,0),(sx*w,sy*w,h),.085,6)
    for i in range(n):
        z0,z1=i*h/n,(i+1)*h/n; q=[(-w,-w),(w,-w),(w,w),(-w,w)]
        for j in range(4): p,r=q[j],q[(j+1)%4]; K.bar((*p,z1),(*r,z1),.045,5); K.bar((*(p if i%2 else r),z0),(*(r if i%2 else p),z1),.045,5)
    K.box(-1.2,1.2,-1.2,1.2,h,h+.8); top=h+7.5; [K.bar((sx*.8,sy*.8,h+.8),(0,0,top),.075,6) for sx in(-1,1) for sy in(-1,1)]
    m0=len(K.V); J=Kit(); L=jib; k=int(L/2.0)
    for s_ in(-.75,.75): J.bar((0,s_,h+1.2),(L,s_,h+1.2),.075,6)
    J.bar((0,0,h+2.5),(L,0,h+2.5),.075,6)
    for i in range(k): x0,x1=i*L/k,(i+1)*L/k; [J.bar((x0,s_,h+1.2),((x0+x1)/2,0,h+2.5),.04,5) or J.bar(((x0+x1)/2,0,h+2.5),(x1,s_,h+1.2),.04,5) for s_ in(-.75,.75)]; J.bar((x0,-.75,h+1.2),(x1,.75,h+1.2),.035,5)
    C_=L*.32; [J.bar((0,s_,h+1.2),(-C_,s_,h+1.2),.09,6) for s_ in(-.75,.75)]; [J.box(-C_+i*1.0,-C_+i*1.0+.8,-.6,.6,h-1.2,h+1.4) for i in range(3)]; J.bar((0,0,top),(L*.62,0,h+2.5),.05,5); J.bar((0,0,top),(-C_+1,0,h+1.3),.05,5); J.box(.9,2.6,.95,2.4,h-1.1,h+1.0)
    J.box(L*.55,L*.55+1.4,-.8,.8,h+.8,h+1.1); J.bar((L*.55+.7,0,h+.9),(L*.55+.7,0,h-h*.42),.03,5); J.box(L*.55+.35,L*.55+1.05,-.3,.3,h-h*.42-.9,h-h*.42)
    o=K.make(nm,m,smooth=False); o.location=at; e=D.objects.new(nm+'T',None); sc.collection.objects.link(e); e.location=at; e.rotation_euler=(0,0,a); j=J.make(nm+'J',m,smooth=False); j.parent=e; return e,h,L
def lamps(nm,P,r,col,e):
    m=emit(nm,col,e); return [cyl(nm,p,r,r*1.4,'Z',m,10) for p in P]
def glowcard(nm,p,size,col,e):
    """the soft halo a lens gives a bright lamp"""
    m=new(nm); nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; uv=N('ShaderNodeTexCoord'); mp=N('ShaderNodeVectorMath'); mp.operation='DISTANCE'; mp.inputs[1].default_value=(.5,.5,0); L(uv.outputs['UV'],mp.inputs[0]); a=N('ShaderNodeMapRange'); a.inputs[1].default_value=.5; a.inputs[2].default_value=0; L(mp.outputs['Value'],a.inputs[0]); w=N('ShaderNodeMath'); w.operation='POWER'; w.inputs[1].default_value=3.4; L(a.outputs[0],w.inputs[0]); s=N('ShaderNodeMath'); s.operation='MULTIPLY'; s.inputs[1].default_value=e; s.name='GS'; L(w.outputs[0],s.inputs[0]); em=N('ShaderNodeEmission'); em.inputs[0].default_value=lin(col); L(s.outputs[0],em.inputs[1]); t=N('ShaderNodeBsdfTransparent'); ad=N('ShaderNodeAddShader'); L(em.outputs[0],ad.inputs[0]); L(t.outputs[0],ad.inputs[1]); o=N('ShaderNodeOutputMaterial'); L(ad.outputs[0],o.inputs[0])
    q=ob(nm,card(),m); q.location=p; q.scale=(size,)*3; q.rotation_mode='QUATERNION'; [setattr(q,k,False) for k in('visible_diffuse','visible_glossy','visible_shadow','visible_transmission')]; return q
def face(L):      # keeps the halos turned to the camera
    import kit as k_; q=k_.CAM.rotation_quaternion; [setattr(o,'rotation_quaternion',q) for o in L]
def skeleton(nm,nx,ny,F,bx,by,m,seed=0):
    """a concrete frame with its slabs, some floors already walled"""
    r=np.random.default_rng(seed); K=Kit(); H=3.3; L,W=nx*bx,ny*by
    for f in range(F+1): K.box(-L/2-.5,L/2+.5,-W/2-.5,W/2+.5,f*H-.30,f*H)
    for f in range(F+1):
        for i in range(nx+1):
            for j in range(ny+1): K.box(-L/2+i*bx-.25,-L/2+i*bx+.25,-W/2+j*by-.25,-W/2+j*by+.25,f*H,f*H+(H-.3 if f<F else 1.2))
    K.box(-2.2,2.2,-1.6,1.6,0,F*H+2.6); o=K.make(nm,m,smooth=False); me=o.data; D.objects.remove(o)
    K=Kit(); fw=int(F*r.uniform(.25,.7))
    for f in range(fw):
        for i in range(nx):
            for s in(-1,1): x=-L/2+i*bx; y=s*W/2; w=bx*.5*r.uniform(.35,.6); a,b=x+bx/2-w/2,x+bx/2+w/2; K.box(x+.25,a,y-.1,y+.1,f*H,f*H+H-.3); K.box(b,x+bx-.25,y-.1,y+.1,f*H,f*H+H-.3); K.box(a,b,y-.1,y+.1,f*H,f*H+1.); K.box(a,b,y-.1,y+.1,f*H+2.4,f*H+H-.3)
        for j in range(ny):
            for s in(-1,1): y=-W/2+j*by; x=s*L/2; K.box(x-.1,x+.1,y+.25,y+by-.25,f*H,f*H+H-.3)
    if not fw: K.box(0,.1,0,.1,0,.1)
    o=K.make(nm+'W',None,smooth=False); me2=o.data; D.objects.remove(o); return me,me2
# ================================================================ STEEL
def yard(barm):
    """bars: a steel stock yard at the foot of dark hills, low sun ahead so every rib shines; the load comes down from a yellow gantry"""
    S=heaven('goegap_road',62,1.45,1.0,(1.0,1.02,1.07),.85); sun_from((.50,.80,.40),9.0,'ffdcb4',.7); area('FillY',(-6.5,-6.,4.5),(-1.,0,.2),620,'e6ecff',5.,3.)
    ridge('Gr',-60,140,-30,170,240,240,lambda u,v:-.045+.05*noise2(u*.22,v*.22,4)-.02*noise2(u*1.1,v*1.1,9,3),soil('GrM','gravelly_sand',2.6,(1.12,1.04,.95),.05,.60,id2='dry_ground_rocks',patch=((.10,.078,.058),.35))); slab_('Pad',-7.5,4.6,-5.,2.2,0.,.2)
    ye=steel('Yel',(.3,.3,.3),(.5,.5,.48),.4,.12,(.62,.33,.015)); K=Kit(); H=8.6      # gantry: two portals, a girder pair above our load, more legs down the track
    for x in(-9.5,13.5):
        for sy in(-1,1): K.bar((x,1.6+sy*2.2,.2),(x,1.6+sy*.55,H),.17,10); K.box(x-.35,x+.35,1.6+sy*2.2-.6,1.6+sy*2.2+.6,.0,.42)
        K.box(x-.2,x+.2,-.8,4.0,1.7,1.95)
    [K.box(-12,16,1.6+s*.75-.22,1.6+s*.75+.22,H,H+1.1) for s in(-1,1)]; [K.box(-12,16,1.6+s*.75-.32,1.6+s*.75+.32,H+z,H+z+.06) for s in(-1,1) for z in(-.03,1.07)]; K.make('Gan',ye,.012)
    K=Kit()       # a second gantry far down the yard
    for x in(6.,31.): [K.bar((x,46+s*2.4,0),(x,46+s*.6,10),.2,8) for s in(-1,1)]; K.box(x-.2,x+.2,43.8,48.2,2.4,2.7)
    [K.box(2,36,46+s*.8-.25,46+s*.8+.25,10,11.3) for s in(-1,1)]; g2=K.make('Gan2',ye); K=Kit(); K.box(-1.1,1.1,-1.4,1.4,11.3,12.2); K.bar((0,0,11),(0,0,4.4),.04,6); K.box(-.4,.4,-.25,.25,3.7,4.5); tr=K.make('Trol',ye); tr.location=(14,46,0)
    # racks: long bundles between posts, row behind row
    q=np.random.default_rng(31); K=Kit(); n=0; R=.155
    for a in range(40): t=q.uniform(0,6.283); r_=R*math.sqrt(q.random()); K.bar((-5.9+q.normal(0,.05),r_*math.cos(t),r_*math.sin(t)*.82),(5.9+q.normal(0,.05),r_*math.cos(t+.1),r_*math.sin(t+.1)*.82),.0125,7)
    K2=Kit(); [K2.bar((x,.172*math.cos(a),.142*math.sin(a)),(x,.172*math.cos(b),.142*math.sin(b)),.007,5) for x in(-4.4,-1.5,1.5,4.4) for a,b in zip(np.linspace(0,6.283,17),np.linspace(0,6.283,17)[1:])]
    o=K.make('Bn',None); me=o.data; D.objects.remove(o); o=K2.make('Bw',None); mw=o.data; D.objects.remove(o); P=[];C=[]; po=Kit()
    for row in range(9):
        y0=5.0+row*3.4+(1.6 if row>3 else 0)
        for col in range(4):
            x0=-9.5+col*13.2+(row%2)*1.0
            for x in(-4.6,-1.55,1.55,4.6): po.box(x0+x-.07,x0+x+.07,y0-1.02,y0-.90,0,1.75); po.box(x0+x-.07,x0+x+.07,y0+.90,y0+1.02,0,1.75); po.box(x0+x-.09,x0+x+.09,y0-1.02,y0+1.02,.10,.24)
            lay=int(q.integers(2,5))
            for l in range(lay):
                for i in range(5-(l%2)): P.append((x0+q.normal(0,.12),y0+(i-(4-(l%2))/2)*.355,.40+.285*l)); C.append((0,q.normal(0,.004),q.normal(0,.004)))
    po.make('Posts',ye); mt=[barm(f'BY{i}',.12+.28*i) for i in range(3)]; n=len(P); s=Swarm('Bun',[me,me.copy(),me.copy()],mt,n,3); s.set(np.array(P),np.array(C),np.ones(n)); s=Swarm('Bwr',[mw],mat('Bwm','3a3532',.55,.7),n,3); s.set(np.array(P),np.array(C),np.ones(n))
    pl=mat('Pole','8f9294',.45,.6); [cyl('Lp',(x,y,5.),.08,10,'Z',pl,12) for x,y in((-15,27),(20,27),(3,54))]; [box('Lb',x-.9,x+.9,y-.15,y+.15,9.9,10.1,pl) for x,y in((-15,27),(20,27),(3,54))]
    return tr
def rail(pts,z,m,h=1.1,step=2.2):
    K=Kit()
    for a,b in zip(pts,pts[1:]):
        a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); n=max(1,int(L/step)); [K.bar((*(a+(b-a)*i/n),z),(*(a+(b-a)*i/n),z+h),.024,8) for i in range(n+1)]; [K.bar((*a,z+q),(*b,z+q),.021,8) for q in(h-.03,h*.52)]; d=(b-a)/L; w=np.array((-d[1],d[0])); K.add([(*(a+w*s),z+q) for q in(.0,.16)for s in(-.012,.012)]+[(*(b+w*s),z+q) for q in(.0,.16) for s in(-.012,.012)],[(0,1,3,2),(4,6,7,5),(0,2,6,4),(1,5,7,3),(2,3,7,6),(0,4,5,1)])
    return K.make('RailR',m)
def starters(P,z,m,seed=5,top=(1.0,1.5)):
    """column cages already standing: bars and links"""
    q=np.random.default_rng(seed); K=Kit(); w=.17
    for x,y in P:
        h=q.uniform(*top); [K.bar((x+a,y+b,z),(x+a+q.normal(0,.012),y+b+q.normal(0,.012),z+h+q.uniform(-.06,.06)),.0095,7) for a in(-w,0,w) for b in(-w,0,w) if a or b]; e=w+.012; c=[(-e,-e),(e,-e),(e,e),(-e,e)]
        for k in np.arange(.08,h-.12,.15): [K.bar((x+a[0],y+a[1],z+k),(x+b[0],y+b[1],z+k),.0048,6) for a,b in zip(c,c[1:]+c[:1])]
    return K.make('Start',m)
def roof(night=False,bm=None,skip=()):
    """cage / pour: the top slab of a tall building. Nothing around it but air: the city is far below, the hills behind. Sunset first; then night, floodlights and lit windows."""
    if night: skyat('qwantani_moonrise_puresky',110,.050,.085,(.42,.58,1.10),.9)
    else: skyat('qwantani_dusk_2_puresky',72,.62,.80,(1.02,.98,.94),.72); sun_from((.36,.93,.165),10.5,'ffa760',1.0)
    hz=((9000,.030),'33415f') if night else ((3300,.50),'b98a78'); hills(8,*hz,(-2600,2600),(420,3600),270,(420,1300),-52,(.28,.22),(.62,.55,.52),.36,15000)
    h0=lambda x,y:-46+vss(120,560,np.hypot(x,y))*34*(1+.5*noise2(np.asarray(x)*.006,np.asarray(y)*.006,6,3)); ridge('Val',-900,900,14,1100,220,220,lambda u,v:h0(u,v)-.4,soil('ValM','dry_ground_rocks',9.,(.62,.54,.47),.05,.5)); tw=Y.daytown(3600,4,44,900,h0,lambda x,y:(y<26)|(np.abs(np.arctan2(x,y))>1.15),lit=1.15 if night else .16)
    g=G('PlyD'); P=g.n('NewGeometry').outputs['Position']; x,y,z=g.xyz(P); sm=g.mx(g.line(g.add(x,.31),1.22,.004),g.line(g.add(y,.55),2.44,.004)); pn=g.n('TexWhiteNoise',{'Vector':g.vec(g.ma('FLOOR',g.mul(g.add(x,.31),1/1.22)),g.ma('FLOOR',g.mul(g.add(y,.55),1/2.44)),2.)}).outputs[0]; gr=g.noise(4.,6,.65,v=P,st=(14.,1.,1.)); du=g.rng(g.add(g.noise(.9,6,.68,v=P),g.mul(g.sub(g.noise(26,4,.7,v=P),.5),.35)),.44,.74); c=g.mix(g.rng(gr,.3,.7),(.040,.075,.036),(.066,.115,.052)); c=hs(g,c,1.,g.rng(pn,0,1,.70,1.30,False)); c=g.mix(g.mul(du,.62),c,(.27,.245,.21)); c=g.mix(g.mul(sm,.8),c,(.012,.012,.010)); g.bsdf(c,0.,g.add(.44,g.mul(du,.40)),g.bump(g.sub(g.mul(gr,.12),sm),.0016,1.),spec=.4)      # the slab form: green sheets under the steel, dusty, every sheet a little different
    box('Top',-9.5,9.5,-9,8.6,-.405,-.055,g.m,.004); fr=FR_(); [box(f'CB{i}',x-.2,x+.2,y-.2,y+.2,-3.6,-.40,fr) for i,(x,y) in enumerate(((-9,8.2),(9,8.2)))]
    G_=steel('RlM',(.30,.30,.30),(.55,.55,.54),.42,.35,(.60,.30,.012)); rail([(-9.4,-8),(-9.4,8.45),(9.4,8.45),(9.4,-8)],-.055,G_)
    if bm: starters([p for p in((-6.6,6.6),(-2.9,6.6),(.9,6.6),(4.7,6.6),(8.0,6.6),(4.7,2.4),(8.0,2.4),(-6.6,2.4)) if p not in skip],-.055,bm)
    cm=mat('CrM','1b1c1f' if night else 'b3831c',.5,.3); A=[crane('Cr1',(-58,150,-40),74,46,.35,cm),crane('Cr2',(95,230,-34),70,50,2.5,cm)]
    if night:
        for (e,h,L),at in zip(A,((-58,150,-40),(95,230,-34))): [setattr(o,'parent',e) for o in lamps('Red',[(L,0,h+2.9),(0,0,h+7.9),(L*.5,0,h+2.9)],.32,'ff2a18',7)]
    return tw,A
def flood(tgt=(-.6,.9,0)):
    """two masts of site lights at the far corners, their halos, and a cool fill"""
    pm=steel('MsM',(.30,.30,.30),(.55,.55,.54),.42,.35); HL=[]; lm=emit('LedM','fff1da',95); dk=mat('LedB','15171a',.5,.4)
    for i,(x,y,h,e) in enumerate(((-5.2,7.6,2.95,900),(1.5,7.9,2.75,980))):
        K=Kit(); K.bar((x,y,-.05),(x,y,h),.04,12); [K.bar((x+.75*math.cos(a),y+.75*math.sin(a),-.05),(x,y,1.3),.022,8) for a in(.5,2.6,4.7)]; K.bar((x-.72,y,h),(x+.72,y,h),.028,8); K.make(f'Mast{i}',pm); d=(Vector(tgt)-Vector((x,y,h))).normalized(); u=Vector((d.y,-d.x,0)).normalized(); v=u.cross(d)
        for k in(-.54,-.18,.18,.54):
            c=Vector((x,y,h+.16))+Vector((1,0,0))*k; R_=Matrix((u,v,-d)).transposed().to_4x4(); b=box('Led',-.15,.15,-.11,.11,-.02,.04,dk,.008); b.matrix_world=Matrix.Translation(c)@R_; f=box('LedF',-.132,.132,-.094,.094,-.024,-.021,lm); f.matrix_world=Matrix.Translation(c)@R_; HL.append(glowcard(f'Hl{i}{k}',c+d*.12,.85,'ffe6c2',2.6))
        a=area(f'Fl{i}',(x,y-.10,h+.12),tgt,e,'ffe9cc',1.5,.24,150); a.data.specular_factor=.55; HL.append(glowcard(f'Hh{i}',Vector((x,y-.2,h+.1)),3.4,'ffd9ae',.42))
    area('FlF',(4.6,-6.4,4.2),(.0,.4,0),360,'bcd4ff',1.6,.6); return HL
def boom(m,m2):
    """the pump's arm coming up from the street to the tip the hose hangs from; upd(tip) keeps it on the tip"""
    J=[]; 
    for i,(r0,L) in enumerate(((.17,9.),(.22,9.5),(.30,17.))):
        K=Kit(); K.prism([(-r0*.55,-r0*.8),(r0*.55,-r0*.8),(r0*.55,r0*.8),(-r0*.55,r0*.8)],0,L,'x'); [K.bar((.4,s*(r0*.55+.09),0),(L-.4,s*(r0*.55+.09),0),.066,12) for s in(1,)]; [K.box(q,q+.10,-r0*.6,r0*.6+.17,-.10,.10) for q in np.arange(.6,L-.4,1.7)]; [K.bar((q,-r0*.8,0),(q,r0*.8,0),r0*1.05,16) for q in(0,)]; J.append((K.make(f'Bo{i}',m2,.01),L))
    def upd(tip):
        a=Vector(tip); 
        for (o,L),d in zip(J,(Vector((.42,.86,.30)),Vector((.30,.94,-.12)),Vector((.16,.66,-.86)))): d=d.normalized(); y=Vector((0,0,1)).cross(d).normalized(); z=d.cross(y); R_=Matrix((d,y,z)).transposed().to_4x4(); o.matrix_world=Matrix.Translation(a)@R_; a=a+d*L
    return upd
def under():
    """beam: inside a raw concrete floor. Cool shade, columns marching away, the low sun falling in through the open side and lying in stripes on the floor"""
    heaven('klippad_sunrise_2',232,1.15,1.7,(1.,.99,.97),.7); sun_from((-.58,-.70,.44),8.5,'ffd8ac',.8); fr=FR_(); H=3.75
    slab_('Fl',-16,16,-9,24,0,.3,(1.15,1.18,1.30)); g=G('Ceil'); P=g.n('NewGeometry').outputs['Position']; x,y,z=g.xyz(P); v=tmap(g,P,1/2.0); c=gain(g,hs(g,tx(g,'brushed_concrete','Diffuse',v),.4),(1.45,1.45,1.5)); sm=g.mx(g.line(x,1.22,.012),g.line(y,2.44,.012)); c=g.mix(g.mul(sm,.55),c,(.05,.05,.048)); pn=g.n('TexWhiteNoise',{'Vector':g.vec(g.ma('FLOOR',g.mul(x,1/1.22)),g.ma('FLOOR',g.mul(y,1/2.44)),2.)}).outputs[0]; c=hs(g,c,1.,g.rng(pn,0,1,.82,1.15,False)); g.bsdf(c,0.,.8,g.bump(g.mul(sm,-1.),.004,1.),spec=.3); box('Ce',-16,16,-3.2,24,H,H+.3,g.m)
    K=Kit(); [K.box(x-.25,x+.25,y-.25,y+.25,0,H) for x in(-13.5,-8.1,-2.7,2.7,8.1,13.5) for y in(4.6,9.8,15.,20.2)]; [K.box(x-.25,x+.25,-3.0,-2.5,0,H) for x in(-8.1,8.1)]; [K.box(-16,16,y-.2,y+.2,H-.45,H+.01) for y in(-2.75,4.6,9.8,15.,20.2)]; K.make('Cols',fr,.008)
    cem=concrete('WCem','cement'); W=[]      # a few bays already closed with our block
    for x0,x1,y,top in((-2.45,2.45,15.,15),(8.35,13.2,9.8,9),(-13.2,-8.4,20.2,16)):
        for k in range(top):
            for i in range(int((x1-x0)/.41)+1):
                x=x0+.2+i*.41+(k%2)*.205
                if x<x1-.1 and not(top==15 and abs(x)<.55 and k<11): W.append((x,y,.10+.2115*k))
    W=np.array(W); s=Swarm('Wal',[block_mesh('3')],cem,len(W),1); s.set(W,np.zeros((len(W),3)),np.ones(len(W)))
    hz=(tuple(lin('d9c2a8')[:3]),2400,1.5); rm=crag('Rock',26,tint=(.80,.74,.68),sat=.40,haze=hz); range_('Hills',15,11000,260,rm,-1600,1600,60,1900,500,420,(.40,.20),shape=lambda x,y:vss(70,420,np.hypot(x,y)),z=-5)
    red=__import__('stock').redm('PrU'); K=Kit()
    for x in(-11,-9.6,-6.8,-5.4,5.4,6.8,9.6,11): [K.bar((x,y,0),(x,y,H),.028,10) or K.bar((x,y,0),(x,y,1.9),.036,10) or K.box(x-.08,x+.08,y-.08,y+.08,0,.01) for y in(11.5,13.2)]
    K.make('Prs',red); st=Y.stack_mesh('StU','3',3,.3,5); inst(st,concrete('SCu'),(6.0,6.6,.12),(0,0,.25)); box('PalU',5.4,6.6,6.0,7.2,0,.115,deck('PalW',.9,'c4b6a4',1.,.72,.5)); area('Cool',(4.8,-4.,3.),(0,0,.6),160,'c8dcff',2.6,1.6); area('Deep',(-6,8.,3.2),(0,14,1),260,'ffe6c8',4,1.5)
# ================================================================ MATERIALS
def store():
    """kit: a materials warehouse in the morning. The sun comes through the high windows and the open door and draws them on the floor, right where the pieces land"""
    heaven('goegap_road',215,1.6,1.7,(1,1.0,1.02),.8); sun_from((-.62,-.50,.70),8.5,'ffe0ba',.5); import stock as S_
    fm=soil('StF','hangar_concrete_floor',3.2,(1.65,1.62,1.62),.006,.45,1.,'garage_floor',.8,patch=((.11,.106,.10),.18)); floor('Flo',-16,16,-12,14,fm,0.); X0,X1,Y0_,Y1_,H=-11.,12.,-9.,8.6,6.6
    ye=mat('YL','c9971a',.7); [box('Ln',-16,16,y-.05,y+.05,.0005,.0012,ye) for y in(3.05,)]
    g=G('Clad'); P=g.n('NewGeometry').outputs['Position']; x,y,z=g.xyz(P); u=g.add(x,y); w=g.ma('PINGPONG',u,.10); c=g.mix(g.noise(.7,5,.65,v=P),(.40,.42,.41),(.56,.57,.55)); c=g.mix(g.mul(g.rng(g.noise(1.4,5,.7,v=P,st=(1,1,.08)),.55,.8),.4),c,(.24,.18,.13)); g.bsdf(c,.35,.48,g.bump(g.rng(w,.02,.05),.022,1.)); cm=g.m
    K=Kit()       # walls with a band of high windows on the sunny side, a doorway, and a roof with skylights
    K.box(X0,X1,Y1_,Y1_+.1,0,H+2); K.box(X1,X1+.1,Y0_,Y1_,0,H+2); K.box(X0-.1,X0,Y0_,Y1_,0,3.0); K.box(X0-.1,X0,Y0_,Y1_,5.4,H+2)
    K.box(X0,X1,Y0_-.1,Y0_,0,H+2)
    for i in range(8): y=Y0_+i*(Y1_-Y0_)/8; K.box(X0-.1,X0,y,y+.5,3.0,5.4)
    K.make('Wall',cm,smooth=False); K=Kit(); xs=[X0,-10.5,-8.15,-7.35,-4.9,-1.9,.1,3.4,5.4,X1]      # roof strips; the gaps are skylights
    for a,b in zip(xs[::2],xs[1::2]): K.box(a,b,Y0_-.1,Y1_+.1,H+2,H+2.1)
    [K.box(a,b,Y0_-.1,Y0_+1.2,H+2,H+2.1) or K.box(a,b,Y1_-3.4,Y1_+.1,H+2,H+2.1) for a,b in zip(xs[1::2],xs[2::2])]; K.make('Roof',cm,smooth=False)
    st=steel('RfS',(.10,.10,.10),(.26,.26,.25),.45,.3,(.05,.10,.10)); K=Kit()
    for y in(-5.8,-1.2,3.4,8.2): K.box(X0,X1,y-.1,y+.1,H+1.5,H+1.95); K.box(X0,X1,y-.06,y+.06,H+.55,H+.68); [K.bar((x,y,H+.6),(x+.9*s,y,H+1.6),.035,6) for x in np.arange(X0+1,X1,1.8) for s in(-1,1)]; [K.box(x-.16,x+.16,y-.16,y+.16,0,H+2) for x in(X0+.2,X1-.2)]
    [K.box(x-.03,x+.03,Y0_,Y1_-3.4,H+1.96,H+2.04) for x in(-9.7,-8.95,-6.55,-5.75,-1.2,-.55,4.1,4.75)]; [K.box(X0,X1,y-.03,y+.03,H+1.97,H+2.03) for y in np.arange(Y0_+1.2,Y1_-3.4,1.6)]; K.make('Truss',st,smooth=False)
    # racks full of the same goods, out of focus behind
    og=steel('RkO',(.3,.3,.3),(.5,.5,.48),.4,.12,(.60,.17,.012)); bl=steel('RkB',(.3,.3,.3),(.5,.5,.48),.4,.12,(.012,.07,.20)); K=Kit(); K2=Kit(); ys=(5.6,6.9); lv=(1.75,3.45,5.1); bays=[-9.9+2.75*i for i in range(9)]
    for x in bays: [K2.box(x-.045,x+.045,y-.05,y+.05,0,5.9) for y in ys]; [K2.bar((x,ys[0],z),(x,ys[1],z+.8),.016,6) for z in np.arange(.2,5.,.85)]
    for a,b in zip(bays,bays[1:]): [K.box(a+.05,b-.05,y-.03,y+.03,z-.13,z) for y in ys for z in lv]
    K.make('RkBm',og); K2.make('RkUp',bl); q=np.random.default_rng(12); pw=deck('PalW',.9,'c4b6a4',1.,.72,.5); pk=Kit()
    B=S_.timber('G1',[(-1.15,1.15,-.5+.105*i,-.40+.105*i,.0+.102*j,.098+.102*j) for i in range(10) for j in range(7)],val=1.05,sat=.7); ply=[]
    from villa_parts import skin0; gp=skin0('PlyS','plywood',1.4,(.16,.42,.20),.35,1.6); br=skin0('PlyB','plywood',1.4,(1.,.86,.66),.5,1.15); K=Kit(); [K.box(-1.15+q.normal(0,.006),1.15+q.normal(0,.006),-.55,.55,.021*i,.021*i+.0185) for i in range(30)]; o=K.make('G2',br); gm=o.data; o2=o.copy(); K=Kit(); [K.bar((-1.2,-.45+.082*i,.04+.075*j),(1.2,-.45+.082*i,.04+.075*j),.037,14) for i in range(12) for j in range(6)]; bp=mat('PipB','1d4f9e',.4); o3=K.make('G3',bp); gm3=o3.data; K=Kit(); [K.bar((-1.2,-.45+.1*i,.05+.095*j),(1.2,-.45+.1*i,.05+.095*j),.03,12) or K.box(-1.21,-1.2,-.45+.1*i-.045,-.45+.1*i+.045,.05+.095*j-.045,.05+.095*j+.045) for i in range(10) for j in range(5)]; o4=K.make('G4',S_.redm('PrS')); gm4=o4.data
    bag=mat('BagM','b7ab97',.85); K=Kit(); [K.box(-1.1+.56*i+q.normal(0,.01),-1.1+.56*i+.52,-.52+.52*j,-.04+.52*j,.13*k,.13*k+.118) for i in range(4) for j in range(2) for k in range(6)]; o5=K.make('G5',bag,.035); gm5=o5.data; bpm=bpy.context.evaluated_depsgraph_get()
    for o in(o,o3,o4,o5): D.objects.remove(o)
    kinds=[(gm,br),(gm,gp),(gm3,bp),(gm4,o4m) if False else (gm4,D.materials['PrS'] if 'PrS' in D.materials else bp),(gm5,bag)]; seq=[0,'t',4,3,1,2,'t',0, 't',3,0,4,2,1,4,'t', 4,1,2,'t',0,3,0,2, 3,0,'t',2,4,'t',1,0]; k=0
    tm=[(o.data,list(o.data.materials),o.matrix_world.copy()) for o in B]
    for li,z in enumerate((0.,)+lv):
        for a in bays[:-1]:
            s=seq[k%len(seq)]; k+=1; c=(a+1.375,6.25,z+.13); pk.box(c[0]-1.2,c[0]+1.2,5.72,6.78,z+.02,z+.125)
            if s=='t':
                for me,ms,M in tm: o=D.objects.new('Gt',me); sc.collection.objects.link(o); o.matrix_world=Matrix.Translation(c)@M
            else: inst(kinds[s][0],kinds[s][1],c,(0,0,q.normal(0,.02)),name='Gd')
    for o in B: D.objects.remove(o)
    pk.make('PkP',pw,smooth=False)
    fan=D.objects.new('Fan',None); sc.collection.objects.link(fan); K=Kit(); [K.box(.10,1.05,-.16,.16,-.012,.012) for _ in(0,)]; bld=K.make('Bl',st); me=bld.data; D.objects.remove(bld)
    for i in range(5): o=inst(me,st,(0,0,0),(.42,0,i*2*math.pi/5),name='Blade'); o.parent=fan
    d=Vector((-.62,-.50,.70)).normalized(); h=H+1.75; p=Vector((-.10,.35,0))+d*(h/d.z); fan.location=p; box('FanH',p.x-.12,p.x+.12,p.y-.12,p.y+.12,h-.1,h+.2,st)
    area('Fill',(-2.5,-4.5,5.6),(0,.4,0),820,'eef2ff',5.,3.5); area('FillR',(1.,2.2,6.),(1,6.2,2.2),420,'fff1dc',6.,1.5); return fan
def rock():
    """shut / strip: a plot cut out of the granite. Behind the column stands the cut face itself, drilled, stepped and streaked, with the raking sun on it"""
    heaven('klippad_sunrise_2',150,.70,.85,(1.,1.,1.02),.8); s=sun_from((-.80,-.42,.52),6.6,'ffdcb4',.6)
    slab_('Pad',-7,8,-7,5.4,0.,.3); ridge('Ea',-40,40,-24,30,220,180,lambda u,v:-.30+.12*noise2(u*.35,v*.35,3)+.0*u,soil('EaM','dry_ground_rocks',2.4,(.95,.82,.70),.06,.55,id2='gravelly_sand'))
    # the cut: an L that turns towards us on the right; benches every six metres, half-pipes of the drill rods, loose joints
    nx,nz=(420,200) if LQ else (1100,520); L1,L2=46.,26.; S=np.linspace(0,L1+L2,nx); Z=np.linspace(-.6,19.5,nz); SS_,ZZ=np.meshgrid(S,Z,indexing='ij'); top=15.5+2.6*noise2(S*.09,0*S+2,5,4)+1.0*noise2(S*.5,0*S,8,3); bench=np.floor(np.clip(ZZ,0,99)/6.2); d=bench*1.25+ZZ*.085; blk=noise2(SS_*.42+.9*bench,ZZ*.38,13,3); fr_=np.floor((SS_+.7*noise2(SS_*.3,ZZ*.3,3,2))*.55)*7.1+np.floor((ZZ+.6*noise2(SS_*.3,ZZ*.3,4,2))*.62)*3.3; jt=np.random.default_rng(5).uniform(-1,1,4096)[(np.abs(fr_*10).astype(int))%4096]
    d=d+.34*blk+.16*jt+.10*noise2(SS_*2.1,ZZ*2.1,6,4)+.035*noise2(SS_*9,ZZ*9,7,3); drill=np.abs(np.sin(SS_*math.pi/.72)); hp=np.clip(1-drill/.22,0,1)**.5*(noise2(SS_*.35,ZZ*.12+3*bench,17,3)>-.10); d=d+.055*hp; over=np.clip(ZZ-top[:,None],0,99); d=d+over*3.4; ZH=np.minimum(ZZ,top[:,None]+over*.28)
    c_=np.array((14.5,10.2)); x=np.where(SS_<L1,c_[0]-(L1-SS_),c_[0]+d*.0); X=np.where(SS_<L1,x+d*.0,c_[0]+d); Yy=np.where(SS_<L1,c_[1]+d,c_[1]-(SS_-L1)); b=np.clip(1-np.abs(SS_-L1)/3.,0,1)**2; X=X-b*.9; Yy=Yy-b*.9
    V=np.stack([X,Yy,ZH],-1).reshape(-1,3); F=np.arange(nx*nz).reshape(nx,nz); F=np.stack([F[:-1,:-1],F[1:,:-1],F[1:,1:],F[:-1,1:]],-1).reshape(-1,4); rm=crag('CutM',5.2,tint=(.86,.74,.64),flat=(1.,.86,.70),sat=.46,bump=.9,val=1.05); o=mesh('Cut',V.tolist(),F.tolist(),rm); o.data.attributes.new('wash','FLOAT','POINT')
    hl=crag('Rock',26,tint=(.74,.69,.64),sat=.40,haze=(tuple(lin('c9a88c')[:3]),3800,.55)); range_('Hills',15,9000,420,hl,-700,900,26,1100,420,360,(.33,.27),shape=lambda x,y:vss(24,240,np.hypot(x,y)),z=8)
    r_=np.random.default_rng(9); P=[(x,9.2-1.6*r_.random()**2,-.25) for x in r_.uniform(-26,13,70)]+[(13.6-1.3*r_.random()**2,y,-.25) for y in r_.uniform(-6,9,24)]; boulders('Rb',P,.55,3); boulders('Rs',[(x,8.8-3.2*r_.random(),-.22) for x in r_.uniform(-24,13,150)],.20,6)
    # scaffolding against the face
    sm=steel('ScM',(.30,.30,.30),(.55,.55,.54),.42,.35); K=Kit(); px=np.arange(-9.,-1.7,1.8); pz=(2.,4.,6.); [K.bar((x,y,-.2),(x,y,7.1),.024,8) for x in px for y in(7.4,8.5)]; [K.bar((px[0]-.2,y,z),(px[-1]+.2,y,z),.022,8) for y in(7.4,8.5) for z in(*pz,3.,5.,7.)]; [K.bar((x,7.3,z),(x,8.6,z),.022,8) for x in px for z in pz]; [K.bar((px[i],7.38,z-2),(px[i+1],7.38,z),.02,8) for i,z in((0,2.),(1,4.),(2,6.),(3,2.))]; K.make('Scf',sm); W=__import__('stock').timber('ScD',[(px[0]-.3,px[-1]+.3,7.45+.24*j,7.67+.24*j,z+.025,z+.065) for z in pz for j in range(4)],val=.9,sat=.55)
    return s
def district():
    """deck: a new quarter going up in the last sun. Open concrete frames and cranes stand around us in warm haze; the light comes from ahead and slips between the props"""
    S=skyat('klippad_sunrise_2',66,.72,.95,(1.04,.98,.92),.95); setattr(sun_from((.42,.90,.27),8.0,'ffc48c',.8).data,'specular_factor',.22); hills(15,(2500,.72),'dcab82',(-1900,1900),(230,2400),175,(260,820),-4,(.28,.22),(.62,.55,.50),.36)
    ridge('Gd',-1100,1100,-60,1500,520,380,lambda u,v:-.42+.35*noise2(u*.05,v*.05,4,4)*vss(14,40,np.hypot(u,v))+.05*noise2(u*.6,v*.6,5,3),soil('GdM','gravelly_sand',3.4,(1.02,.90,.78),.05,.6,id2='dry_ground_rocks')); slab_('Pad',-9,9,-9,12.5,0.,.35)
    fr=paintw('SkM','brushed_concrete',2.2,(1.6,1.62,1.75),.01); wm=mat('SkW','8f877a',.95); K=[skeleton(f'Sk{i}',*q,fr,i) for i,q in enumerate(((5,3,6,5.4,5.),(4,3,8,5.2,5.2),(6,2,4,5.,6.),(3,3,10,5.6,5.),(4,2,5,5.,5.5)))]; q=np.random.default_rng(14); P=[(-30,34,0,.15),(2,52,1,-.1),(37,38,2,.3)]
    for i in range(300):
        x,y=q.uniform(-230,230),q.uniform(46,330)
        if abs(x)<y*1.0+20 and all((x-a)**2+(y-b)**2>36**2 for a,b,_,_ in P): P.append((x,y,int(q.integers(0,5)),q.choice([0,.12,-.2,.35])+math.pi/2*int(q.integers(0,2))))
    for x,y,k,a in P: inst(K[k][0],fr,(x,y,-.5),(0,0,a),name='Sk'); inst(K[k][1],wm,(x,y,-.5),(0,0,a),name='SkW')
    st=Y.stack_mesh('StD','3',4,.3,5); sv=Y.stack_mesh('StV','3',6,.3,5); SP_=[(x+q.normal(0,.06),y+q.normal(0,.06),.0) for y in(15.2,16.9,18.6,22.,23.7) for x in np.arange(-7.5,9.,1.62) if q.random()<.86]; pg=Kit(); [pg.box(x-.6,x+.6,y-.6,y+.6,-.42,-.28) for x,y,_ in SP_]; pg.make('PgD',deck('PalW',.9,'c4b6a4',1.,.72,.5),smooth=False); Swarm('StS',[st,sv],[concrete('SCd'),concrete('SVd','volcanic')],len(SP_),5).set(np.array(SP_)+(0,0,-.27),np.stack([0*np.arange(len(SP_)),0*np.arange(len(SP_)),q.normal(0,.04,len(SP_))],1),np.ones(len(SP_)))      # our block waiting for the walls
    cm=mat('CrM','b07a16',.5,.3); A=[crane('Cr0',(-15,58,-.5),44,34,.5,cm),crane('Cr1',(28,96,-.5),52,40,2.7,cm),crane('Cr2',(-92,150,-.5),56,44,-.4,cm),crane('Cr3',(104,190,-.5),58,44,3.6,cm)]
    m=dustmat('HazeM','ffce9c',.055); hzc=Dust('Haze',14,m); p=q.random((14,3)); hzc.P=np.stack([-90+180*p[:,0],34+90*p[:,1],3+9*p[:,2]],1); hzc.K=18+16*p[:,2]; return A,hzc
