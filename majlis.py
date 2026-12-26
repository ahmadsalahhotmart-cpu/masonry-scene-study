# home (intro): the majlis of an ordinary modern house at night; the plaster opens and shows the block everyone leans on; the camera goes into it. night: the same room at the end, pulling away from the wall.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from heritage import *
import yardkit as Y
FI=.0034 if LQ else .0020; ROW=.2115; CX,CZ=-.205,.112+5*ROW
# ---------------------------------------------------------------- weaving
PALR=dict(r=(.30,.018,.014),k=(.012,.010,.010),w=(.62,.55,.43),o=(.55,.15,.025),g=(.010,.105,.080))
def sadu(seed=1,wd=192,ln=384,pal=PALR,base='r'):
    """A length of Sadu: woven bands side by side, one picture element per knot."""
    r=np.random.default_rng(seed); y=np.arange(ln)[:,None]; O_=np.empty((ln,wd,3)); O_[:]=pal[base]; half=wd//2
    def put(x0,w,mask,a,b):
        m=np.broadcast_to(mask,(ln,w)); c=np.where(m[...,None],np.array(pal[a]),np.array(pal[b]))
        for X in(slice(x0,x0+w),slice(wd-x0-w,wd-x0)): O_[:,X]=c if X.start==x0 else c[:,::-1]
    x=0; seq=[('line',3,'k','k'),('dots',4,'w','k'),('line',2,'k','k'),('tri',10,'w','k'),('line',2,'o','o'),('line',7,base,base),('zig',9,'o','k'),('line',2,'w','w'),('line',9,base,base),('tri',8,'k','w'),('line',3,'k','k')]
    for ty,w,a,b in seq:
        X=np.arange(w)[None]
        if ty=='line': m=np.ones((1,w),bool)
        elif ty=='dots': m=((X//2)+(y//2))%2==0
        elif ty=='tri': p=2*w; m=np.abs(y%p-p/2)<(X+.5)
        elif ty=='zig': p=2*w; m=np.abs(np.abs(y%p-w)-X)<2.2
        put(x,w,m,a,b); x+=w
    w=wd-2*x; X=np.abs(np.arange(w)-w/2+.5)[None]; cen=np.zeros((ln,w),bool); p=48; k=0          # the figured centre band, black on white, changing motif by motif
    for y0 in range(0,ln,p):
        q=np.arange(p)[:,None]; d=X/(w/2)+np.abs(q-p/2+.5)/(p/2); t=k%4
        m={0:np.floor(d*5)%2==0,1:(np.floor(X/5)+np.floor(np.abs(q-p/2)/5))%2==0,2:(np.abs(X-np.abs(q-p/2)*w/p)<3)|((X%9<3)&(d<.72)),3:(np.floor((X+np.abs(q-p/2))/6)%2==0)}[t]; m=m&(q>1)&(q<p-2); cen[y0:y0+p]=m[:max(0,ln-y0)]; k+=1
    O_[:,x:x+w]=np.where(cen[...,None],np.array(pal['k']),np.array(pal['w'])); O_*=(1+.10*r.normal(size=(ln,wd,1)))*(1+.06*r.normal(size=(ln,1,1))); return np.clip(O_,0,1)**(1/2.2)
def woven(nm,im,ln,wd,rot=0,axis='box',rough=.95,sheen=.35,val=1.):
    g=G(nm); P=g.P; x,y,z=g.xyz(P)
    v=g.n('Mapping',{0:P,'Rotation':(0,0,rot),'Scale':(1/wd,1/ln,1/ln)}).outputs[0]
    t=g.t.nodes.new('ShaderNodeTexImage'); t.image=im; t.interpolation='Closest'
    if axis=='front': u=g.vec(g.mul(x,1/wd),g.mul(g.add(z,g.mul(y,1.)),1/ln),0.); g.L(u,t.inputs[0])
    elif axis=='along': u=g.vec(g.mul(g.add(z,g.mul(y,1.)),1/wd),g.mul(x,1/ln),0.); g.L(u,t.inputs[0])
    else: g.L(v,t.inputs[0])
    c=hs(g,t.outputs[0],1.,g.rng(g.noise(5,5,.6),.3,.7,.80*val,1.12*val,False)); w=g.mul(g.ma('PINGPONG',g.add(x,g.mul(y,.0)),.0022),g.ma('PINGPONG',g.add(y,z),.0022)); b=g.bsdf(c,0.,rough,g.bump(g.add(g.mul(w,220.),g.mul(g.noise(420,3,.7),.0012)),1.,.8),spec=.2); b.inputs['Sheen Weight'].default_value=sheen; b.inputs['Sheen Roughness'].default_value=.4; return g.m
def cushion(nm,w,d,h,m,M,puff=.16,seed=0,sq=5.):
    """stuffed cushion: a rounded box that bulges in the middle and sags a little"""
    n=26; bm=bmesh.new(); bmesh.ops.create_cube(bm,size=2); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=n,use_grid_fill=True); P=np.array([v.co for v in bm.verts]); q=np.abs(P)**sq; r=q.sum(1)**(1/sq); S=P/r[:,None]; big=max(w,d,h); 
    dims=np.array([w,d,h])/2; ax=int(np.argmin(dims)); o=[i for i in range(3) if i!=ax]; f=(1-np.abs(S[:,o[0]])**3)*(1-np.abs(S[:,o[1]])**3); V=S*dims; V[:,ax]*=(1-puff)+2*puff*f; V+=.006*np.stack([noise2(V[:,0]*4+i*7,V[:,1]*4+V[:,2]*5,seed+i,3) for i in range(3)],1)*(1 if big<1.2 else 1.6)
    for v,p in zip(bm.verts,V): v.co=p
    me=D.meshes.new(nm); bm.to_mesh(me); bm.free(); me.shade_smooth(); o_=ob(nm,me,m); o_.matrix_world=M; return o_
def sweep(nm,P,R,m,k=14,sq=(1,1)):
    P=np.array(P,float); n=len(P); Tn=np.gradient(P,axis=0); Tn/=np.linalg.norm(Tn,axis=1,keepdims=True); B=np.array([0,1.,0]); N=np.cross(B,Tn); a=np.arange(k)*2*np.pi/k; V=np.concatenate([P[i]+R[i]*(sq[0]*np.cos(a)[:,None]*N[i]+sq[1]*np.sin(a)[:,None]*B) for i in range(n)]); return mesh(nm,V,[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(n-1) for j in range(k)]+[tuple(range(k))[::-1],tuple(range((n-1)*k,n*k))],m)
def bez(p,n=22): p=[np.array(q,float) for q in p]; t=np.linspace(0,1,n)[:,None]; return (1-t)**3*p[0]+3*t*(1-t)**2*p[1]+3*t*t*(1-t)*p[2]+t**3*p[3]
def brassm(nm,a=(.66,.40,.13),b=(.86,.60,.26),r=.20,star=0.):
    g=G(nm); n=g.noise(22,6,.7); n2=g.noise(5,5,.6); H=g.mul(n,.0004); c=g.mix(g.rng(n2,.3,.7),a,b)
    if star: s=star_h(g,g.P,.05); H=g.add(H,g.mul(s,star)); c=g.mix(g.rng(s,.42,.22),c,tuple(.25*x for x in a))
    g.bsdf(c,1.,g.rng(n,.3,.7,r*.7,r*1.7,False),g.bump(H,1.,.8)); return g.m
def coffee(o,rot=0,s=1.):
    """Dallah: the beaked Arabian coffee pot."""
    e=D.objects.new('Dallah',None); sc.collection.objects.link(e); b=brassm('DalB'); c=brassm('DalC',star=.0016)
    body=lathe('DalBody',[(0,0),(.060,0),(.064,.006),(.060,.012),(.068,.030),(.077,.055),(.078,.080),(.070,.108),(.054,.138),(.042,.160),(.037,.176),(.040,.184),(.037,.190),(.042,.206),(.052,.226),(.057,.236),(.058,.240),(.054,.241)],(0,0,0),b,72)
    lid=lathe('DalLid',[(.060,.240),(.061,.246),(.055,.254),(.050,.262),(.034,.290),(.019,.312),(.011,.326),(.014,.332),(.008,.340),(.006,.362),(.012,.370),(.010,.380),(.004,.392),(0,.402)],(0,0,0),b,64); band=lathe('DalBand',[(.0705,.030),(.0798,.055),(.0808,.080),(.0725,.108)],(0,0,0),c,72)
    P=bez([(.026,0,.140),(.085,0,.150),(.120,0,.205),(.158,0,.262)]); u=np.linspace(0,1,22); sp=sweep('DalSp',P,.036*(1-u)**.75+.0035,b,18,(1.,.62)); h=sweep('DalH',np.concatenate([bez([(-.050,0,.228),(-.105,0,.262),(-.140,0,.215),(-.128,0,.150)],16),bez([(-.128,0,.150),(-.118,0,.095),(-.092,0,.078),(-.070,0,.070)],12)[1:]]),np.full(27,.0068),b,12); hk=cyl('DalK',(-.056,0,.240),.007,.03,'Y',b,14)
    for q in(body,lid,band,sp,h,hk): q.parent=e
    e.location=o; e.rotation_euler=(0,0,math.radians(rot)); e.scale=(s,)*3; return e
def cups(P,z):
    g=G('Porc'); x,y,zz=g.xyz(); a=g.ma('ARCTAN2',y,x); w=g.ma('PINGPONG',g.mul(a,1.),math.pi/12); m=g.rng(g.add(g.ma('ABSOLUTE',g.sub(zz,.034)),g.mul(w,.022)),.0060,.0052); rim=g.rng(zz,.0495,.0500); foot=g.rng(zz,.0075,.0070); gd=g.mx(rim,foot); c=g.mix(m,(.86,.84,.80),(.010,.16,.115)); c=g.mix(gd,c,(.80,.50,.17)); g.bsdf(c,gd,g.sub(.12,0.),coat=.6,spec=.5)
    for x,y in P: lathe('Finj',[(0,0),(.0145,0),(.0165,.003),(.0155,.006),(.0215,.014),(.0285,.032),(.0320,.0515),(.0310,.0525),(.0275,.033),(.0200,.014),(0,.009)],(0,0,0),g.m,48).location=(x,y,z); lathe('Cof',[(0,.034),(.0272,.034)],(x,y,z),mat('CofM','4a2408',.08,0,Coat_Weight=1.),32)
def mabkhara(o):
    """Incense burner: splayed wooden foot, flared cup, brass studs, a glowing coal and a thread of smoke."""
    wd=pbr('MabW','rosewood_veneer1',6.,coord='Object',rough=.6,val=.8); b=brassm('MabB'); K=Kit(); S=[(.052,0),(.050,.012),(.026,.050),(.022,.062),(.026,.072),(.054,.120),(.058,.134),(.046,.134),(.040,.122)]
    V=[(sx*r,sy*r,z) for r,z in S for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]; K.add(V,[(i*4+j,i*4+(j+1)%4,(i+1)*4+(j+1)%4,(i+1)*4+j) for i in range(len(S)-1) for j in range(4)]+[(3,2,1,0),(32,33,34,35)]); q=K.make('Mab',wd,.0015); q.location=o; B=Kit(); [B.box(sx*r-.004,sx*r+.004,sy*r-.004,sy*r+.004,z-.004,z+.004) for r,z in((.0415,.095),(.038,.032)) for sx in(-1,0,1) for sy in(-1,1)]; [B.box(-r-.001,r+.001,-r-.001,r+.001,z-.003,z+.003) for r,z in((.0240,.062),(.0575,.128))]; q=B.make('MabBr',b,.0008); q.location=o
    e=emit('Coal','ff4a12',14); [inst(stone_mesh(40+i,2,.3,7),e if i<2 else mat('Ash','3b3633',.95),(o[0]+.018*math.cos(i*2.1),o[1]+.018*math.sin(i*2.1),o[2]+.130),(i,i*2,0),.013) for i in range(3)]; point('CoalL',(o[0],o[1],o[2]+.19),.6,'ff6a2a',.02)
    sm=dustmat('SmokeM','cfd6df',.13); return Dust('Smoke',46,sm)
def smoke(du,o,t):
    n=du.n; r=np.random.default_rng(8).random((n,4)); a=np.mod(np.arange(n)/n+t*.10,1); z=.70*a; s=.010+.075*a**1.2; w=.055*a**1.1; du.set(np.stack([o[0]+w*np.sin(a*7+t*.9)+.02*a*(r[:,0]-.5),o[1]+w*.6*np.cos(a*6+t*.7+1),o[2]+.14+z],1),s*np.minimum(1,(1-a)*2.2))
def furnish(lv,LV,our):
    """The men's majlis of an ordinary modern house: gypsum ceiling and wall mouldings, long low Arabic seating, porcelain floor, the coffee ready."""
    X=-3.3; H_=3.05; pl=paintw('PlS','painted_plaster_wall',3.4,(1.62,1.50,1.30),.0008,sat=.35); gp=mat('Gyps','ece4d4',.75); al=mat('AluW','2a211a',.36,.75)
    g=G('Porc_F'); P=g.n('NewGeometry').outputs['Position']; v=tmap(g,P,1/2.3); c=gain(g,hs(g,tx(g,'marble_01','Diffuse',v,False),.5),(1.02,.94,.80)); x,y,z=g.xyz(P); idc=g.n('TexWhiteNoise',{'Vector':g.vec(g.ma('FLOOR',g.mul(x,1/1.2)),g.ma('FLOOR',g.mul(y,1/.6)),1.)}).outputs['Value']; c=hs(g,c,1.,g.rng(idc,0.,1.,.93,1.05,False)); jt=g.mx(g.line(x,1.2,.0022),g.line(y,.6,.0022)); c=g.mix(g.mul(jt,.6),c,(.25,.21,.16)); g.bsdf(c,0.,g.rng(g.noise(2.,6,.6,v=P),.3,.7,.07,.17,False),g.bump(g.mul(jt,-1.),.0008),spec=.5); floor('Pq',-3.4,3.4,-6.8,0,g.m,0.)
    # gypsum ceiling: a flat rim with a lit cove round a higher field, small downlights
    K=Kit(); K.box(-3.4,3.4,-.62,.05,H_-.30,H_+.2); K.box(-3.4,3.4,-6.8,-5.75,H_-.30,H_+.2); K.box(-3.4,-2.62,-5.75,-.62,H_-.30,H_+.2); K.box(2.62,3.4,-5.75,-.62,H_-.30,H_+.2); K.make('Rim',gp,.004); box('CeilT',-3.4,3.4,-6.8,.05,H_+.02,H_+.2,gp); K=Kit(); [K.box(-2.62-.0,2.62,q-.0,q+.10,H_-.30,H_-.22) for q in(-.72,-5.75)]; [K.box(q,q+.10,-5.75,-.62,H_-.30,H_-.22) for q in(-2.62,2.52)]; K.make('Lip',gp,.012)
    cv=emit('Cove','ffc27c',7); K=Kit(); K.box(-2.55,2.55,-.665,-.645,H_-.205,H_-.19); K.box(-2.55,2.55,-5.72,-5.70,H_-.205,H_-.19); K.box(-2.595,-2.575,-5.7,-.67,H_-.205,H_-.19); K.box(2.575,2.595,-5.7,-.67,H_-.205,H_-.19); K.make('CoveB',cv,smooth=False)
    pr=[(0,0),(-.10,0),(-.10,-.014),(-.085,-.022),(-.075,-.05),(-.045,-.075),(-.018,-.092),(-.012,-.115),(0,-.115)]; K=Kit(); K.prism([(y,H_-.30+z) for y,z in pr],-3.3,3.3,'x'); K.add([(-3.3-y,q,H_-.30+z) for q in(-6.8,0) for y,z in pr],[(i,(i+1)%9,9+(i+1)%9,9+i) for i in range(9)]); K.add([(3.3+y,q,H_-.30+z) for q in(-6.8,0) for y,z in pr],[(i,(i+1)%9,9+(i+1)%9,9+i) for i in range(9)]); K.make('Corn',gp)
    box('Upper',-3.35,3.35,-.012,.05,2.70,H_+.1,pl); box('RW',3.3,3.45,-6.8,0,0,H_+.1,pl); K=Kit(); K.box(-3.3,3.3,-.028,-.005,0,.11); K.box(3.272,3.3,-6.8,0,0,.11); K.box(X,X+.028,-6.8,0,0,.11); K.make('Skt',gp,.004)
    # panel mouldings: plain picture frames of gypsum on the walls (kept clear of the place where the wall opens)
    def frame(x0,x1,z0,z1,M):
        K=Kit(); t=.034
        for a,b,c_,d in((x0,x1,z0,z0+t),(x0,x1,z1-t,z1),(x0,x0+t,z0+t,z1-t),(x1-t,x1,z0+t,z1-t)): K.box(a,b,-.018,.0,c_,d)
        for a,b,c_,d in((x0+.05,x1-.05,z0+.05,z0+.058),(x0+.05,x1-.05,z1-.058,z1-.05),(x0+.05,x0+.058,z0+.058,z1-.058),(x1-.058,x1-.05,z0+.058,z1-.058)): K.box(a,b,-.010,.0,c_,d)
        q=K.make('Pan',gp,.004); q.matrix_world=M
    for a,b in((-3.12,-1.72),(1.42,3.12)): frame(a,b,.98,2.46,Matrix.Translation((0,-.011,0)))
    for a in(-5.9,-4.2,-2.5): frame(a,a+1.5,.98,2.46,Matrix.Translation((3.3,0,0))@Matrix.Rotation(-math.pi/2,4,'Z')@Matrix.Scale(-1,4,(1,0,0)))
    # window to the street, bronze aluminium, sheers and drapes
    y0,y1=-3.85,-1.05; box('LWa',X-.2,X,y1,0,0,H_+.1,pl); box('LWb',X-.2,X,-6.8,y0,0,H_+.1,pl); box('LWc',X-.2,X,y0,y1,0,.40,pl); box('LWd',X-.2,X,y0,y1,2.52,H_+.1,pl); K=Kit(); [K.box(X-.14,X-.07,q-.03,q+.03,.40,2.52) for q in np.linspace(y0+.03,y1-.03,4)]; [K.box(X-.14,X-.07,y0,y1,z-.03,z+.03) for z in(.43,2.49)]; K.make('WinF',al,.004); box('SillI',X-.06,X+.05,y0-.04,y1+.04,.385,.405,mat('SillM','d9cdb8',.18),.004)
    sh=fabric('Sheer','f3ead9',900,.62); dr=kit.pbr('Drape','velour_velvet',3.,coord='Object',tint='8c7a62',sat=.0,val=3.0,sheen=.5,rough=.95)
    for i,(a,b,n_,am,m) in enumerate(((-.98,-.42,9,.045,dr),(-4.50,-3.92,9,.045,dr),(-1.55,-.95,14,.020,sh),(-3.95,-3.30,15,.020,sh))): grid(f'Cu{i}',220,16,lambda u,v,t,a=a,b=b,n_=n_,am=am,i=i:(X+(.13 if am>.03 else .07)+am*np.sin(u*n_*6.283+.7*np.sin(v*2.4+i))*(1-.18*v)+.006*np.sin(u*31+i),a+(b-a)*u+.012*np.sin(u*n_*12.56),.012+(H_-.33)*v),m)
    # seating: long low Arabic sofa on three sides
    S1=pic('Sadu1',lambda:sadu(1)); S2=pic('Sadu2',lambda:sadu(5,base='g')); vel=kit.pbr('Velv','rough_linen',2.6,coord='Object',tint='d9c7a6',sat=.35,val=1.15,sheen=.3); em=kit.pbr('Emer','velour_velvet',3.2,coord='Object',tint='0b5f49',sat=0.,val=4.2,sheen=.7,rough=.9); sb=woven('SadB',S1,.92,.46,axis='front'); sg=woven('SadG',S2,.92,.46,axis='front'); wl=skin1('Walnut','black_walnut_veneer_02',1.1,(.50,.30,.18),1.,1.45); br=brassm('BrassF',r=.24)
    def seat(M,L,k):
        pw=L/k; q=box('Plinth',-L/2,L/2,-.86,-.03,.04,.17,wl,.006); q.matrix_world=M; q=box('PlB',-L/2,L/2,-.868,-.860,.150,.162,br,.001); q.matrix_world=M
        for i in range(k): x=-L/2+(i+.5)*pw; cushion('Mat',pw-.006,.84,.21,vel,M@Matrix.Translation((x,-.445,.27)),.045,i,8.); cushion('Bck',pw-.010,.20,.42,vel,M@Matrix.Translation((x,-.125,.555))@Matrix.Rotation(.14,4,'X'),.09,i+9,6.)
    ME=Matrix.Translation((0,-.02,0)); ML=Matrix.Translation((X+.02,-3.2,0))@Matrix.Rotation(math.pi/2,4,'Z'); MR=Matrix.Translation((-X-.02,-3.2,0))@Matrix.Rotation(-math.pi/2,4,'Z'); seat(ME,4.75,3); seat(ML,4.3,3) if False else None; seat(MR,4.3,3)
    for x in(-2.84,2.84): cushion('Cor',.88,.86,.21,vel,Matrix.Translation((x,-.455,.27)),.045,3,8.); box('CorP',x-.44,x+.44,-.86,-.03,.04,.17,wl,.006); cushion('CorB',.86,.20,.42,vel,Matrix.Translation((x,-.125,.555))@Matrix.Rotation(.14,4,'X'),.09,5,6.)
    seat(Matrix.Translation((X+.03,-4.95,0))@Matrix.Rotation(math.pi/2,4,'Z'),1.9,2)
    for i,(x,r_,m,k) in enumerate(((-2.02,.22,sb,.44),(-1.62,-.10,em,.40),(1.62,.10,em,.40),(2.02,-.22,sb,.44),(.52,.16,sg,.38))): cushion('Thr',k,.13,k,m,Matrix.Translation((x,-.34-.02*(i%2),.375+k*.47))@Matrix.Rotation(r_,4,'Z')@Matrix.Rotation(.30,4,'X'),.22,i+40,3.4)
    for i,(y,m) in enumerate(((-2.1,sb),(-3.2,em),(-4.3,sb))): cushion('ThrR',.42,.13,.42,m,MR@Matrix.Translation((-(y+3.2),-.36,.57))@Matrix.Rotation(.30,4,'X'),.22,i+60,3.4)
    # rug with woven borders
    rm=kit.pbr('RugP','caban',2.4,coord='Object',tint='cbbfa8',sat=.4,val=1.25,bump=2.5,sheen=.25); box('Rug',-1.75,1.75,-4.55,-1.25,0,.013,rm,.004); r=np.random.default_rng(2)
    for y in(-1.62,-4.18): q=box('RugS',-1.75,1.75,-.19,.19,.0,.0145,woven('RugSM',S1,.84,.38,axis='along',val=.95),.003); q.location=(0,y,0)
    K=Kit(); [K.bar((sx*1.75,y,.008),(sx*(1.835+.02*r.random()),y+r.normal(0,.010),.004),.0030,4) for sx in(-1,1) for y in np.arange(-4.54,-1.25,.021)]; K.make('Fringe',mat('Frg','e4d8c2',.95),smooth=False)
    # coffee table: stone top, walnut drum, brass foot
    tx_,ty=-.10,-2.35; g=G('TabT'); v=tmap(g,g.P,1/.9); c=gain(g,hs(g,tx(g,'marble_01','Diffuse',v),.4),(1.15,1.08,.98)); g.bsdf(c,0.,.09,spec=.5,coat=.3); T1=lathe('TabT',[(0,0),(.565,0),(.580,.006),(.584,.018),(.580,.030),(.568,.036),(0,.036)],(0,0,0),g.m,128); T1.location=(tx_,ty,.330); lathe('TabD',[(0,0),(.36,0),(.36,.30),(0,.30)],(tx_,ty,.03),wl,96); K=Kit(); [K.bar((tx_+.366*math.cos(a),ty+.366*math.sin(a),.035),(tx_+.366*math.cos(a),ty+.366*math.sin(a),.328),.0085,8) for a in np.arange(72)*2*np.pi/72]; K.make('TabR',wl); lathe('TabB',[(.30,0),(.40,0),(.40,.030),(.30,.030)],(tx_,ty,.0),br,96)
    zt=.366; tr=brassm('TrayM',star=.0010,r=.24); lathe('Tray',[(0,.0),(.205,.0),(.225,.004),(.250,.022),(.256,.024),(.252,.027),(.224,.010),(.205,.006),(0,.006)],(tx_+.15,ty-.06,zt),tr,96); coffee((tx_+.20,ty+.02,zt+.007),158,1.); cups([(tx_+.03,ty-.12),(tx_+.11,ty-.18),(tx_+.22,ty-.17),(tx_-.01,ty-.03)],zt+.007)
    lathe('Bowl',[(0,0),(.05,0),(.055,.006),(.035,.014),(.075,.030),(.115,.062),(.122,.074),(.118,.075),(.108,.060),(.07,.034),(0,.028)],(tx_-.30,ty-.10,zt),brassm('BowlM',r=.22),72); g=G('Date'); n=g.noise(90,4,.7,st=(1,1,.25)); g.bsdf(g.mix(g.rng(n,.3,.7),(.045,.012,.005),(.16,.050,.016)),0.,.30,g.bump(n,.0022,1.),coat=.35); r=np.random.default_rng(12); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=20,v_segments=14,radius=1); me=D.meshes.new('DateMe'); bm.to_mesh(me); bm.free(); me.shade_smooth()
    for i in range(38): a=i*2.4; q=.092*math.sqrt((i%19+.5)/19); inst(me,g.m,(tx_-.30+q*math.cos(a),ty-.10+q*math.sin(a),zt+.060+.018*(i>18)+.022*(1-q/.092)),(1.3+r.normal(0,.25),0,r.uniform(0,6.28)),(.0115,.0115,.0195))
    mo=(tx_-.22,ty+.26,zt); du=mabkhara(mo)
    # side table with a lamp, a plant by the window
    lathe('SdT',[(0,0),(.20,0),(.205,.010),(.20,.020),(0,.020)],(-2.86,-1.12,.50),mat('SdTm','2a211a',.35,.6),64); K=Kit(); K.bar((-2.86,-1.12,0),(-2.86,-1.12,.5),.014,14); K.make('SdL',br); lathe('SdB',[(0,0),(.14,0),(.14,.012),(0,.016)],(-2.86,-1.12,0),br,48); lathe('LmB',[(0,0),(.07,0),(.072,.012),(.030,.02),(.055,.09),(.070,.15),(.055,.22),(.018,.27),(.010,.33)],(-2.86,-1.12,.52),mat('LmBm','0d4f3e',.12,0,Coat_Weight=1.),64); lathe('LmS',[(.155,.30),(.125,.52)],(-2.86,-1.12,.52),fabric('Shade','f3e2c0',700,.75),72); place('potted_plant_01',(2.55,-1.35,0),30,1.05) if False else None
    LA=[point('LL',(-2.86,-1.12,.93),17,'ffbd78',.045)]; K=Kit(); E=Kit()
    for x in(-2.4,-.85,.85,2.4): lathe('Dn',[(.030,0),(.046,0),(.048,-.004),(.030,-.004)],(x,-.34,H_-.30),al,32); lathe('DnE',[(0,0),(.030,0)],(x,-.34,H_-.302),emit('DnEm','ffd9a6',30),24); l=D.lights.new('Dn','SPOT'); l.energy=34 if abs(x)>1 else 20; l.color=lin('ffcf96')[:3]; l.spot_size=math.radians(64); l.spot_blend=.8; l.shadow_soft_size=.03; o=D.objects.new('Dn',l); sc.collection.objects.link(o); o.location=(x,-.34,H_-.32); aim(o,(x,-.16,0)); LA.append(o)
    LA+=[area('CoveU',(0,-3.2,H_-.17),(0,-3.2,H_+.3),58,'ffc98e',5.0,5.0),area('Fill',(1.2,-5.4,2.4),(-.2,-.8,.6),46,'ffdcb4',1.8)]; area('Dusk',(-4.2,-2.45,1.7),(0,-2.4,1.0),70,'8ea9ea',2.6,1.9); key=area('Key',(-1.2,-1.0,2.3),(CX,.1,CZ),0,'fff0da',.35)
    global SMK; SMK=(du,mo); return LV,LA,our,key,cv
def skin1(nm,id,m,tint,sat,norm): g=G(nm); v=tmap(g,g.n('NewGeometry').outputs['Position'],1/m); c=gain(g,hs(g,tx(g,id,'Diffuse',v),sat),tuple(norm*t for t in tint)); g.bsdf(c,0.,.6,g.bump(g.xyz(tx(g,id,'Displacement',v))[0],.004)); return g.m
def room():
    heaven('kiara_1_dawn',165,.20,.22,(.55,.72,1.10)); hz=(tuple(lin('3d4c6c')[:3]),2600,.22); rm=crag('Rock',26,tint=(.74,.69,.64),sat=.40,haze=hz); h0=lambda x,y:vss(60,330,np.hypot(x,y))*(rugged(x,y,8,.006)*85)-13
    ridge('Near',-440,-20,-440,440,200,300,lambda u,v:h0(u,v)-.2,rm); range_('Hills',15,13000,340,rm,-2100,-330,-900,1300,500,700,(.28,.22),z=-6); Y.town(1300,4,40,430,h0,1.2,lambda x,y:x>-24)
    # wall of real blocks behind the plaster
    P=[];near=[]
    for r in range(15):
        for i in range(-9,10):
            x=i*.41+(r%2)*.205; z=.112+r*ROW
            if abs(x)>3.45: continue
            if abs(x-CX)<.01 and r==5: continue
            (near if math.hypot(x-CX,z-CZ)<.95 else P).append((x,.12,z))
    q=np.array(P); w=Swarm('W',[block_mesh('3')],concrete('Cem'),len(q),1); w.set(q,np.zeros((len(q),3)),np.ones(len(q))); q=np.array(near); cn=concrete('CemN','cement',True); w=Swarm('WN',[block_mesh('3',FI)],cn,len(q),1); r_=np.random.default_rng(3); R=r_.normal(0,.004,(len(q),3)); R[:,2]+=np.pi*(r_.random(len(q))<.5); w.set(q,R,np.ones(len(q)))
    our=inst(block_mesh('3',FI),concrete('Our','cement',True,mark=True,fix=.42),(CX,.118,CZ),name='Ours'); g=G('MortM'); n=g.noise(60,6,.7); g.bsdf(g.mix(n,(.20,.19,.175),(.36,.345,.32)),0.,.95,g.bump(n,.004)); [box(f'Mo{r}',-3.5,3.5,.028,.21,.112+r*ROW-.108,.112+r*ROW-.099,g.m) for r in range(16)]
    for x,_,z in near+[(CX,0,CZ)]: box('Mv',x+.2005,x+.2095,.03,.21,z-.10,z+.10,g.m)
    # two coats: grey render under a warm smooth plaster; both open through the same ragged edge
    def coat(nm,y,grow,a,b,bmp):
        g=G(nm); Q=g.n('NewGeometry').outputs['Position']; x,_,z=g.xyz(Q); d=g.ma('SQRT',g.add(g.mul(g.sub(x,CX),g.sub(x,CX)),g.mul(g.sub(z,CZ),g.mul(g.sub(z,CZ),1.7)))); n=g.noise(3.2,8,.62,v=Q); d=g.add(d,g.mul(g.sub(n,.5),.75)); lv=g.t.nodes.new('ShaderNodeValue'); lv.name='LV'; e=g.sub(d,g.add(lv.outputs[0],grow)); n1=g.noise(1.4,6,.6,v=Q); pv=tmap(g,Q,1/1.5); pl_=g.n('RGBToBW',{0:tx(g,'painted_plaster_wall','Diffuse',pv)}).outputs[0]; ph_=g.xyz(tx(g,'painted_plaster_wall','Displacement',pv))[0]; c=g.mix(1.,g.mix(n1,a,b),g.mul(pl_,2.62),'MULTIPLY'); c=g.mix(g.mul(g.rng(e,.05,.0),.55),c,tuple(k*.45 for k in a)); b_=g.bsdf(c,0.,.9,g.bump(ph_,bmp*1.4,.8)); tr=g.n('BsdfTransparent'); mx=g.n('MixShader',{0:g.ma('GREATER_THAN',e,0.)}); g.L(tr.outputs[0],mx.inputs[1]); g.L(b_.outputs[0],mx.inputs[2]); g.L(mx.outputs[0],g.out.inputs[0]); plane(nm,(0,y,1.55),6.8,3.2,g.m); return lv
    lv=[coat('Coat2',.006,.07,(.24,.23,.215),(.34,.325,.30),.004),coat('Coat1',-.010,.0,(.50,.43,.35),(.60,.53,.44),.002)]; [coat(f'Th{i}',-.007+.0035*i,.0,(.30,.27,.23),(.40,.36,.31),.002) for i in range(3)]
    LV=[m.node_tree.nodes['LV'] for m in D.materials if m.node_tree and m.use_nodes and 'LV' in m.node_tree.nodes]
    return furnish(lv,LV,our)
def home():
    N=78; LV,LA,our,key,cv=room(); ey=CZ+.02; ho=CX-.0
    C=cams([(0,(.55,-5.1,1.42),(-.30,-.3,1.06),26,4,(-.3,-.5,1)),(30,(.10,-3.1,1.32),(CX,-.05,1.13),29,3.2,(CX,0,CZ)),(56,(CX+.10,-.95,CZ+.05),(CX,.05,CZ),34,2.8,(CX,.02,CZ)),(70,(ho,-.09,CZ+.005),(ho,.2,CZ),24,2.8,(ho,.06,CZ)),(77,(ho,.075,CZ),(ho,.3,CZ),20,4,(ho,.19,CZ))],[(0,(.10,-5.9,1.50),(-.35,-.3,1.15),26,4,(-.3,-.5,1)),(30,(0,-3.7,1.36),(CX,-.05,1.18),29,3.2,(CX,0,CZ)),(56,(CX+.08,-1.15,CZ+.05),(CX,.05,CZ),34,2.8,(CX,.02,CZ)),(70,(ho,-.09,CZ+.005),(ho,.2,CZ),24,2.8,(ho,.06,CZ)),(77,(ho,.075,CZ),(ho,.3,CZ),20,4,(ho,.19,CZ))],off=[(0,0,0)],offP=[(0,0,0)],clip=(.012,3000))
    n=1400; r=np.random.default_rng(5); cp=r.random((n,8)); cr=Swarm('Flake',[stone_mesh(60+i,2,.4,8) for i in range(4)],stone_mat('FlM',(.34,.31,.27),(.58,.52,.44),0,.9,0.),n,1); du=Dust('Dust',44,dustmat('DustM','e9d6b8',.16)); dp=r.random((44,6))
    def upd(f):
        C(f); smoke(*SMK,f/25); t=f/25; g=lerp(-.42,1.05,ss(18,58,f)**.9); [setattr(l.outputs[0],'default_value',g) for l in LV]; key.data.energy=26*ss(24,48,f); a=cp[:,0]*6.283; rr_=1.0*np.sqrt(cp[:,1]); born=.80+1.55*rr_*(.8+.4*cp[:,2]); q=np.maximum(0,t-born); z=CZ+.76*rr_*np.sin(a)-4.9*q*q-.2*q; x=CX+rr_*np.cos(a)+.25*q*(cp[:,3]-.5); y=-.02-.55*q*cp[:,4]
        cr.set(np.stack([x,y,z],1),cp[:,2:5]*6+q[:,None]*14,(.002+.013*cp[:,6]**4)*(q>0)*(z>.02)); b=np.clip((t-.9-.9*dp[:,0])/1.7,0,1); du.set(np.stack([CX-.9+1.8*dp[:,1],-.08-.5*b*dp[:,2],CZ+.55*(dp[:,3]-.4)-.35*b],1),(.05+.34*b)*np.minimum(1,(1-b)*4)*(b>0))
    go(N,upd)
def night():
    N=64; LV,LA,our,key,cv=room(); [setattr(l.outputs[0],'default_value',-.6) for l in LV]
    C=cams([(0,(CX+.05,-.75,CZ+.05),(CX,0,CZ),34,3.2,(CX,0,CZ)),(63,(.75,-5.35,1.45),(-.25,-.3,1.10),26,5,(-.3,-.5,1))],[(0,(CX+.05,-.95,CZ+.05),(CX,0,CZ),34,3.2,(CX,0,CZ)),(63,(.10,-6.05,1.52),(-.35,-.3,1.16),26,5,(-.3,-.5,1))],off=[(0,0,0),(50,.10,0)],offP=[(0,0,0),(50,0,-.09)])
    def upd(f): C(f); smoke(*SMK,f/25+4); g=lerp(.62,-.55,ss(2,34,f)); [setattr(l.outputs[0],'default_value',g) for l in LV]; key.data.energy=22*(1-ss(6,34,f))
    go(N,upd,{'night':(63,{'wall':(CX,0,CZ)})})
{'home':home,'night':night}[SHOT]()
