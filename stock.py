# stock.py : the 22 building-material items, true to size in metres, each standing on z=0. build(id) -> (objects, radius, height)
from base import *
from heritage import Kit,T,wingnut
from villa_parts import ribbed,skin0
R3=lambda ax,a:Matrix.Rotation(a,4,ax)
TR=lambda x,y,z:Matrix.Translation((x,y,z))
def castm(nm,a,b,metal=.75,r=.42,grain=90,edge=None,bump=.0005):
    """Cast or forged metal: mottled tone, fine sand grain, bright worn edges."""
    g=G(nm); n=g.noise(26,6,.65); f=g.noise(grain*6,3,.6); pt=g.n('NewGeometry').outputs['Pointiness']; c=g.mix(g.rng(n,.3,.7),a,b); w=g.mul(g.rng(pt,.52,.60),g.rng(g.noise(70,4,.7),.35,.6)); c=g.mix(w,c,edge or tuple(min(1,1.7*x) for x in b)); g.bsdf(c,metal,g.add(g.mul(g.rng(n,.3,.7,-.10,.12,False),1.),g.sub(r,g.mul(w,.12))),g.bump(g.add(f,g.mul(n,.5)),bump,1.),spec=.5); return g.m
def galv(nm='Galv',v=1.): 
    g=G(nm); s=g.vor(70,out=1); q=g.xyz(s)[0]; n=g.noise(18,5,.6); c=g.mix(q,tuple(v*x for x in(.44,.46,.48)),tuple(v*x for x in(.68,.70,.72))); g.bsdf(c,.92,g.add(g.mul(q,.10),g.rng(n,.3,.7,.24,.40,False)),g.bump(g.noise(400,3,.6),.0002),spec=.5); return g.m
def wirem(nm,a,b,r=.34,rust=0.): 
    g=G(nm); n=g.noise(30,5,.65); c=g.mix(n,a,b); 
    if rust: k=g.mul(g.rng(g.noise(14,6,.7),.5,.68),rust); c=g.mix(k,c,(.21,.085,.035)); g.bsdf(c,g.sub(.95,g.mul(k,.9)),g.add(r,g.mul(k,.4)),g.bump(n,.0002),spec=.5)
    else: g.bsdf(c,.95,g.rng(n,.3,.7,r*.8,r*1.25,False),g.bump(g.noise(300,3,.6),.0001),spec=.5)
    return g.m
def cast(nm,K,m,vox=.0011,it=3,drop=True):
    """rough solids melted into one casting"""
    o=K.make(nm,m,smooth=False); o.modifiers.new('r','REMESH'); q=o.modifiers[-1]; q.mode='VOXEL'; q.voxel_size=vox*(1.8 if LQ else 1); s=o.modifiers.new('s','SMOOTH'); s.factor=.55; s.iterations=it; q.use_smooth_shade=True; return o
def path(K,P,r,k=8): [K.bar(a,b,r,k) for a,b in zip(P,P[1:])]
def ring(K,R,z,r,k=6,n=96,a0=0.,a1=2*math.pi,ry=None,c=(0,0)): path(K,[(c[0]+R*math.cos(a),c[1]+(ry or R)*math.sin(a),z) for a in np.linspace(a0,a1,n)],r,k)
def timber(nm,B,scale=1.1,tint='ffe6bd',val=1.6,sat=.62,seed=0,tex='raw_plank_wall'):
    """square-cut softwood: every piece its own grain, darker end rings. B: list of (x0,x1,y0,y1,z0,z1), long axis x"""
    g=G(nm+'M'); rnd=g.n('ObjectInfo').outputs['Random']; x,y,z=g.xyz(); q=g.add(z,g.mul(y,.7)); wob=g.noise(1.6,4,.55,st=(.35,2.,2.)); gr=g.noise(16,6,.62,st=(.055,1.,1.),v=vadd(g,g.P,g.vec(g.mul(rnd,9.),g.mul(rnd,5.),g.mul(rnd,3.)))); rg=g.ma('PINGPONG',g.add(g.mul(q,1.),g.mul(wob,.085)),.0085); fine=g.noise(260,3,.6,st=(.03,1.,1.)); c=g.mix(g.rng(gr,.32,.68),(.80,.60,.36),(.62,.40,.20)); c=g.mix(g.mul(g.rng(rg,.0040,.0085),.24),c,(.50,.30,.14)); c=g.mix(g.mul(g.rng(fine,.55,.75),.22),c,(.42,.26,.13)); kn=g.vor(3.1,v=vadd(g,g.vec(g.mul(x,.45),g.mul(y,1.6),g.mul(z,1.6)),g.vec(g.mul(rnd,7.),g.mul(rnd,3.),0.))); c=g.mix(g.rng(kn,.035,.012),c,(.16,.075,.03)); c=hs(g,c,sat/.62,g.mul(val/1.6,g.add(.86,g.mul(rnd,.26)))); nx=g.ma('ABSOLUTE',g.xyz(g.n('NewGeometry').outputs['True Normal'])[0]); end=g.ma('GREATER_THAN',nx,.8); er=g.ma('PINGPONG',g.add(g.ma('SQRT',g.add(g.ma('POWER',g.add(y,g.mul(rnd,.09)),2.),g.ma('POWER',g.sub(z,.18),2.))),g.mul(g.noise(12,3,.5),.006)),.004); c=g.mix(end,c,g.mix(g.rng(er,.001,.0035),(.70,.50,.29),(.47,.29,.14))); g.bsdf(c,0.,.72,g.bump(g.add(g.mul(gr,.0010),g.mul(fine,.0004)),1.,.9),spec=.35); O=[]
    for i,b in enumerate(B): K=Kit(); cx=((b[0]+b[1])/2,(b[2]+b[3])/2,(b[4]+b[5])/2); K.box(b[0]-cx[0],b[1]-cx[0],b[2]-cx[1],b[3]-cx[1],b[4]-cx[2],b[5]-cx[2]); o=K.make(f'{nm}{i}',g.m,.0022); o.location=cx; O.append(o)
    return O
def text(s,size,loc,rot,m,depth=.0012,font=None):
    c=D.curves.new('Tx','FONT'); c.body=s; c.size=size; c.extrude=depth; c.align_x='CENTER'; c.align_y='CENTER'; o=D.objects.new('Tx',c); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; c.materials.append(m); return o
# ------------------------------------------------------------------ formwork
def m104():     # wedge clamp, blue-grey casting: saddle plate, box, toothed wedge, bar
    m=castm('It',(.055,.080,.115),(.125,.165,.215),.35,.46,70,(.36,.40,.45)); K=Kit()
    K.prism([(-.030,-.056),(.030,-.056),(.040,-.040),(.040,.040),(.030,.056),(-.030,.056),(-.040,.040),(-.040,-.040)],0,.008,'z')
    for s in(-1,1): K.box(-.022,.022,s*.020-.004*(1),s*.020+.004,.006,.050); K.prism([(s*.024,.006),(s*.050,.006),(s*.024,.040)],-.004,.004,'x')
    K.box(-.022,.022,-.024,.024,.043,.051); K.box(-.022,-.016,-.020,.020,.030,.050)
    O=[cast('ItA',K,m)]; W=Kit(); W.prism([(-.105,.012),(.050,.018),(.050,.034),(-.105,.026)],-.0135,.0135,'y'); [W.box(-.09+.012*i,-.085+.012*i,-.0135,.0135,.024+.0007*i,.0292+.0007*i) for i in range(11)]; W.put(Kit().bar((-.098,0,.02),(-.098,0,.036),.0075,14).vf(),TR(0,0,0)); O.append(cast('ItW',W,m,.0009,2)); B=Kit(); B.bar((.004,-.085,.0385),(.004,.075,.0385),.0045,14); O.append(B.make('ItB',ribbed()) if False else B.make('ItB',castm('ItBm',(.10,.09,.08),(.22,.19,.16),.8,.45))); return O,.125,.03
def m97():      # the galvanised one, curved back plate
    m=galv('Ind',.95); K=Kit(); n=18; P=[]
    for i in range(n+1): a=lerp(-.62,.62,i/n); P.append((.085*math.sin(a),.030*(1-math.cos(a))*3.0))
    K.prism([(x,z) for x,z in P]+[(x,z+.007) for x,z in P[::-1]],-.036,.036,'y')
    for s in(-1,1): K.prism([(-.024,.004),(.024,.004),(.020,.052),(-.020,.052)],s*.021-.0045,s*.021+.0045,'y')
    K.box(-.021,.021,-.024,.024,.044,.053); O=[cast('InA',K,m)]; W=Kit(); W.prism([(-.012,-.085),(.012,-.085),(.015,.060),(-.015,.060)],.018,.030,'z'); [W.box(-.013,.013,-.078+.010*i,-.073+.010*i,.028,.0335) for i in range(13)]; W.bar((0,.050,.018),(0,.050,.044),.007,14); O.append(cast('InW',W,m,.0009,2)); B=Kit(); B.bar((-.085,.004,.039),(.080,.004,.039),.005,14); O.append(B.make('InB',castm('InBm',(.05,.047,.045),(.13,.115,.10),.8,.5))); return O,.12,.035
def m98():      # column clamps: square bar with a turned hook, sliding jaw
    m=castm('Qm',(.045,.036,.040),(.125,.100,.098),.55,.50,60,(.34,.31,.30)); O=[]
    for i in range(3):
        K=Kit(); h=.0085; K.box(-.27,.27,-h,h,0,2*h); K.box(-.27,-.253,-h-.10,h,0,2*h); K.box(-.27,-.253,-h-.10,-h-.083,0,.040); o=K.make(f'Qb{i}',m,.0022); o.location=(0,.085*i-.085+.02,.0); O.append(o)
        J=Kit(); J.box(-.020,.020,-.016,.016,-.004,.024); J.box(-.010,.010,-.095,-.012,0,.016); J.box(-.010,.010,-.100,-.084,0,.044); J.prism([(-.012,.018),(.012,.018),(.012,.026),(-.012,.034)],-.012,.012,'x') if False else None; o=cast(f'Qj{i}',J,m,.0014,2); o.location=(.17-.10*i,.085*i-.085+.02,.004); O.append(o); C_=Kit(); C_.bar((.27,0,h),(.284,0,h),.011,12); o=C_.make(f'Qc{i}',m); o.location=(0,.085*i-.065,0); O.append(o)
    return O,.315,.03
def tierod(L=.42): K=Kit(); K.bar((-L/2,0,0),(L/2,0,0),.0070,16); n=int(L/.008); [K.bar((-L/2+.004+.008*i,0,0),(-L/2+.0072+.008*i,0,0),.0085,14) for i in range(n)]; return K
def m89():      # tie rod with wing nuts, yellow zinc
    yz=castm('Yz',(.40,.27,.10),(.72,.55,.27),.88,.30,60,(.90,.76,.46)); O=[]; rm=wirem('RodM',(.20,.19,.18),(.42,.40,.37),.34,.25)
    for i,(x,y,rz) in enumerate(((0,-.055,.0),(.02,.065,.12))): o=tierod().make(f'Rd{i}',rm); o.matrix_world=TR(x,y,.034)@R3('Z',rz); O.append(o)
    for i,(M,) in enumerate(((TR(-.10,-.055,.034)@R3('Y',math.pi/2),),(TR(.10,-.055,.034)@R3('Y',-math.pi/2)@R3('Z',.6),),(TR(.12,.17,.003),),(TR(.13,.078,.034)@R3('Z',.12)@R3('Y',-math.pi/2)@R3('Z',1.2),),(TR(-.05,.17,.003)@R3('Z',.8),))): K=Kit(); K.put(wingnut(.030),M); K2=K; O.append(cast(f'Wn{i}',K2,yz,.0013,2))
    return O,.245,.035
def redm(nm='PropR'):
    """site-worn red paint: scuffs, cement dust, thin rust only where it was knocked"""
    g=G(nm); rnd=g.n('ObjectInfo').outputs['Random']; Q=vadd(g,g.P,g.vec(g.mul(rnd,3.),g.mul(rnd,5.),0.)); n=g.noise(7,5,.62,v=Q); f=g.noise(90,5,.7,v=Q); sc_=g.noise(34,5,.75,v=Q,st=(1,1,.12)); c=g.mix(g.rng(n,.3,.7),(.33,.011,.008),(.52,.026,.016)); pt=g.n('NewGeometry').outputs['Pointiness']; w=g.mx(g.mul(g.rng(pt,.53,.60),g.rng(f,.42,.60)),g.mul(g.rng(sc_,.66,.71),g.rng(n,.5,.62))); c=g.mix(w,c,g.mix(g.rng(f,.4,.6),(.10,.045,.025),(.30,.28,.26))); d=g.mul(g.rng(g.noise(5,6,.7,v=Q),.52,.80),.45); c=g.mix(d,c,(.52,.45,.40)); g.bsdf(c,g.mul(w,.5),g.add(.36,g.add(g.mul(d,.6),g.mul(g.sub(n,.5),.2))),g.bump(g.sub(g.mul(f,.25),w),.0004,1.),spec=.5); return g.m
def m99():      # props, a strapped bundle of 6 x 6
    red=redm(); K=Kit(); P=Kit(); r=np.random.default_rng(1); H_=Kit(); S=Kit(); q=.108; L=1.25
    for i in range(7):
        for j in range(5):
            y=(i-3)*q; z=.055+j*q; x=r.normal(0,.008); K.bar((-L/2+x,y,z),(L/2+x-.35,y,z),.0285,20); K.bar((L/2-.36+x,y,z),(L/2+x-.02,y,z),.0225,18); K.bar((L/2-.40+x,y,z),(L/2-.33+x,y,z),.036,18)
            for s in(-1,1): X=s*L/2+x-(0 if s<0 else .02); P.box(X-.0025,X+.0025,y-.050,y+.050,z-.050,z+.050); [H_.bar((X+s*.0028,y+.032*math.cos(a),z+.032*math.sin(a)),(X+s*.0032,y+.032*math.cos(a),z+.032*math.sin(a)),.0065,10) for a in np.arange(4)*math.pi/2+math.pi/4]; H_.bar((X+s*.0028,y,z),(X+s*.0034,y,z),.011,14)
            a=r.uniform(-.9,.9); path(S,[(L/2-.30+x,y,z+.02),(L/2-.30+x,y+.03*math.sin(a),z+.047),(L/2-.25+x,y+.03*math.sin(a),z+.050),(L/2-.25+x,y,z+.026)],.0035,8)
    O=[K.make('Pr',red),P.make('Pp',red,.002),H_.make('Ph',mat('Hol','0c0a0a',.9)),S.make('Ps',red)]; B=Kit(); w=3*q+.056; h=4*q+.112
    for x in(-.42,.10): [B.box(x-.016,x+.016,*c) for c in((-w,w,h,h+.0012),(-w,w,-.0002,.0010),(-w-.0012,-w,0,h),(w,w+.0012,0,h))]
    O.append(B.make('Pb',mat('StrapW','d8d5cc',.45))); return O,.80,.27
def m87():      # film-faced plywood, green coat, layered edge
    g=G('Fg'); n=g.noise(3,6,.6); fi=g.noise(120,3,.6); sc_=g.rng(g.noise(5,5,.8,st=(1,14,1)),.62,.70); g.bsdf(g.mix(g.mul(sc_,.35),g.mix(g.rng(n,.3,.7),(.018,.085,.022),(.030,.125,.034)),(.10,.22,.10)),0.,g.add(.16,g.mul(sc_,.25)),g.bump(g.add(fi,g.mul(sc_,-1.)),.00025),spec=.5,coat=.5,coat_r=.08); e=G('Fe'); z=e.xyz()[2]; ly=e.ma('PINGPONG',z,.0014); e.bsdf(e.mix(e.rng(ly,.0006,.0009),(.26,.15,.075),(.52,.36,.20)),0.,.8,e.bump(e.noise(200,4,.6),.0004),spec=.3); wp=mat('WhP','d9ddd4',.5); O=[]
    for i,(x,y,a) in enumerate(((0,0,.0),(-.05,.05,.05),(.05,.03,-.09),(.0,-.02,.02))):
        L,W,t=1.22-.16*i,.80-.10*i,.018; K=Kit(); K.box(-L/2,L/2,-W/2,W/2,.0012,t-.0012); q=K.make(f'Fc{i}',e.m,.0008); S=Kit(); [S.box(-L/2+.001,L/2-.001,-W/2+.001,W/2-.001,*z_) for z_ in((0,.0013),(t-.0013,t))]; p=S.make(f'Ff{i}',g.m,.0005)
        for o in(q,p): o.matrix_world=TR(x,y,.0185*i)@R3('Z',a); O.append(o)
    return O,.72,.05
def m100():     # whitewood boards, a pallet stack
    r=np.random.default_rng(4); B=[]
    for j in range(9):
        z=.095+j*.0225+(.03 if j>4 else 0); w=0
        for i in range(8): B.append((-.55+r.normal(0,.006),.55+r.normal(0,.006),-.42+i*.105+.0015,-.42+(i+1)*.105-.0015+r.normal(0,.0006),z,z+.0215))
    O=timber('Lz',B,val=1.32,sat=.50); O+=timber('Lb',[(x-.045,x+.045,-.42,.42,z,z+h) for x in(-.42,0,.42) for z,h in((0,.093),(.208,.028))],val=1.0); return O,.74,.18
def m77():      # square timber
    r=np.random.default_rng(8); B=[]; a=.096
    for j in range(3):
        for i in range(4-(j==2)): B.append((-.52+r.normal(0,.02),.52+r.normal(0,.02),(i-(1.5 if j<2 else 1.35))*(a+.004),(i-(1.5 if j<2 else 1.35))*(a+.004)+a,j*(a+.003),j*(a+.003)+a))
    B=[(p,q,y0-a/2,y1-a/2,z0,z1) for p,q,y0,y1,z0,z1 in B]; return timber('Mr',B,val=1.15,sat=.72),.62,.15
# ------------------------------------------------------------------ tying
def coil(nm,R,w,h,wr,n,m,seed=0,dens=70,a0=0.,a1=2*math.pi):
    r=np.random.default_rng(seed); K=Kit(); t=np.linspace(a0,a1,dens)
    for i in range(n): a=r.uniform(0,6.28); q=math.sqrt(r.random()); y=q*math.cos(a)*w; z=h+q*math.sin(a)*h*.98; ph=r.uniform(0,6.28); f=int(r.integers(2,5)); path(K,[((R+y+.0022*math.sin(f*u+ph))*math.cos(u),(R+y+.0022*math.sin(f*u+ph))*math.sin(u),max(wr,z+.0022*math.cos(f*u+ph))) for u in t],wr,5)
    return K.make(nm,m)
def m86():      # binding wire, hessian wrap on part of the coil
    O=[coil('Bw',.150,.030,.030,.0011,90 if LQ else 210,wirem('BwM',(.13,.13,.135),(.42,.42,.43),.30),1,90)]; he=kit.pbr('Hess','rough_linen',7.,coord='Object',tint='b98a55',sat=.9,val=.9,bump=2.5,rough=1.); 
    def fn(u,v,t): a=1.05+u*2.05; b=v*2*np.pi; k=1+.05*np.sin(a*31+3*np.sin(b))+.035*np.sin(b*5+a*9); return (.150+.0345*k*np.cos(b))*np.cos(a),(.150+.0345*k*np.cos(b))*np.sin(a),np.maximum(.0005,.030+.0335*k*np.sin(b))
    grid('Hs',160,48,fn,he); O.append(D.objects['Hs']); K=Kit()
    for a in(1.12,1.75,2.4,3.05): path(K,[((.150+.0385*math.cos(b))*math.cos(a+.03*math.sin(b)),(.150+.0385*math.cos(b))*math.sin(a+.03*math.sin(b)),max(.001,.030+.0375*math.sin(b))) for b in np.linspace(0,6.283,40)],.0012,6)
    O.append(K.make('Bt',wirem('BtM',(.2,.2,.2),(.5,.5,.5)))); return O,.20,.035
def m102():     # ladder reinforcement for block courses
    m=wirem('LdM',(.30,.31,.32),(.62,.63,.64),.30); O=[]; r=np.random.default_rng(3)
    for i in range(9):
        K=Kit(); L=1.0; [K.bar((-L/2,s*.075,0),(L/2,s*.075,0),.0021,8) for s in(-1,1)]; [K.bar((x,-.075,.0024),(x,.075,.0024),.0019,8) for x in np.arange(-L/2+.05,L/2,.225)]; o=K.make(f'Ld{i}',m); o.matrix_world=TR(r.normal(0,.012),r.normal(0,.004),.0025+.0047*i)@R3('Z',r.normal(0,.006)); O.append(o)
    T_=Kit(); [T_.box(x-.002,x+.002,-.080,.080,.0,.047) for x in ()]; [path(T_,[(x+.004*k,-.080,.0),(x+.004*k,-.081,.044),(x+.004*k,.081,.044),(x+.004*k,.080,.0)],.0010,6) for x in(-.32,.32) for k in(0,1)]; O.append(T_.make('LdT',wirem('LdTm',(.12,.11,.10),(.3,.27,.25)))); return O,.56,.03
def m83():      # welded mesh sheets
    m=wirem('Wm',(.13,.135,.14),(.36,.37,.38),.40,.18); O=[]; r=np.random.default_rng(5)
    for s in range(14 if LQ else 22): K=Kit(); z=0; n=7; p=.15; e=(n-1)/2*p+.045; [K.bar((-e,(i-(n-1)/2)*p,0),(e,(i-(n-1)/2)*p,0),.0030,8) for i in range(n)]; [K.bar(((i-(n-1)/2)*p,-e,.0052),((i-(n-1)/2)*p,e,.0052),.0030,8) for i in range(n)]; o=K.make(f'Wm{s}',m); o.matrix_world=TR(r.normal(0,.004),r.normal(0,.004),.0035+s*.0106); O.append(o)
    return O,.72,.12
def m101():     # steel strapping coil with its loose end
    g=G('Sp'); x,y,z=g.xyz(); rr_=g.ma('SQRT',g.add(g.mul(x,x),g.mul(y,y))); n=g.noise(9,5,.6); g.bsdf(g.mix(n,(.020,.021,.024),(.060,.062,.068)),.75,g.rng(n,.3,.7,.24,.42,False),g.bump(g.ma('PINGPONG',rr_,.0006),1.,1.),coat=.2); w=.032; O=[]; K=Kit(); q=[(.155,0),(.205,0),(.205,w),(.155,w)]; N_=160
    for i in range(N_): A,B=2*math.pi*i/N_,2*math.pi*(i+1)/N_; [K.add([(q[k%4][0]*math.cos(t),q[k%4][0]*math.sin(t),q[k%4][1]) for k in(j,j+1) for t in(A,B)],[(0,1,3,2)]) for j in range(4)]
    o=K.make('SpC',g.m); O.append(o); bpy.context.view_layer.objects.active=o; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=.8)
    P=[(.2065*math.cos(a),.2065*math.sin(a)) for a in np.linspace(.2,-1.25,40)]; p,d=np.array(P[-1]),np.array(P[-1])-np.array(P[-2]); d/=np.linalg.norm(d); P+=[tuple(p+d*s+np.array([d[1],-d[0]])*(-.10*s*s)) for s in np.linspace(.01,.24,24)]; K=Kit(); [K.add([(*a,0),(*b,0),(*b,w),(*a,w)],[(0,1,2,3)]) for a,b in zip(P,P[1:])]; e=K.make('SpE',g.m); bm=bmesh.new(); bm.from_mesh(e.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(e.data); bm.free(); e.data.shade_smooth(); s=e.modifiers.new('s','SOLIDIFY'); s.thickness=.0011; O.append(e); K=Kit()
    for a in(1.2,3.3,5.3): M=R3('Z',a); [K.put(Kit().box(*c).vf(),M) for c in((.1535,.2065,-.010,.010,w,w+.0012),(.1523,.1537,-.010,.010,0,w+.001),(.2063,.2077,-.010,.010,0,w+.001),(.166,.186,-.0125,.0125,w,w+.0022))]
    O.append(K.make('SpB',galv('SpBm',.9),.0004)); return O,.25,.02
def m85():      # plastic wheel spacers
    m=G('Blk'); n=m.noise(30,4,.6); m.bsdf((.012,.0125,.012),0.,m.rng(n,.3,.7,.34,.46,False),m.bump(m.noise(300,3,.6),.00015),spec=.5); O=[]
    def wheel(h=.012):
        K=Kit(); t=.0016; pet=11; n_=220
        def wall(P,closed=True):
            for a,b in zip(P,P[1:]+(P[:1] if closed else [])):
                a,b=np.array(a),np.array(b); d=b-a; l=np.linalg.norm(d); 
                if l<1e-6: continue
                nn=np.array([-d[1],d[0]])/l*t/2; e=d/l*t*.25; K.add([(*p,z) for z in(-h/2,h/2) for p in(a-nn-e,b-nn+e,b+nn+e,a+nn-e)],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0)])
        wall([((.0375+.0125*abs(math.cos(pet*a/2))**.55)*math.cos(a),(.0375+.0125*abs(math.cos(pet*a/2))**.55)*math.sin(a)) for a in np.arange(n_)*2*np.pi/n_]); wall([(.0275*math.cos(a),.0275*math.sin(a)) for a in np.arange(72)*2*np.pi/72]); wall([(.0125*math.cos(a),.0125*math.sin(a)) for a in np.linspace(.55,5.75,48)],False)
        for i in range(pet): a=2*math.pi*(i+.5)/pet; wall([(.0275*math.cos(a),.0275*math.sin(a)),(.0378*math.cos(a),.0378*math.sin(a))],False)
        for a in(1.2,2.3,3.4,4.5,5.6): wall([(.0125*math.cos(a),.0125*math.sin(a)),(.0275*math.cos(a),.0275*math.sin(a))],False)
        for a in(.55,5.75): wall([(.0125*math.cos(a),.0125*math.sin(a)),(.0270*math.cos(a*.98),.0270*math.sin(a*.98))],False)
        for a in(1.6,3.1,4.6): wall([(.0125*math.cos(a),.0125*math.sin(a)),(.0075*math.cos(a+.3),.0075*math.sin(a+.3))],False)
        return K
    for i,M in enumerate((TR(-.030,-.012,.0065),TR(.052,.045,.0065)@R3('Z',.5),TR(.045,-.035,.047)@R3('Z',-.9)@R3('X',math.pi/2-.12)@R3('Z',.16),TR(-.055,.062,.0065)@R3('Z',1.1))): o=wheel().make(f'Pw{i}',m.m,.0003,seg=1); o.matrix_world=M; O.append(o)
    return O,.125,.04
def m84():      # concrete cover block, one height on each side
    m=G('Csp'); n_=m.noise(55,6,.68); f_=m.noise(700,4,.65); v_=m.vor(330); vi=m.xyz(m.vor(330,out=1))[0]; pit=m.mul(m.rng(v_,.34,.16),m.rng(vi,.74,.80)); c_m=m.mix(m.rng(n_,.3,.7),(.27,.262,.245),(.44,.43,.405)); c_m=m.mix(m.mul(m.rng(f_,.52,.72),.35),c_m,(.16,.155,.145)); c_m=m.mix(m.mul(pit,.8),c_m,(.07,.066,.06)); m.bsdf(c_m,0.,.92,m.bump(m.add(m.mul(f_,.35),m.add(m.mul(n_,.6),m.mul(pit,-1.))),.0007,1.),spec=.3); m=m.m; O=[]
    def one(M,nm):
        P=[]
        for k in range(4):
            a=k*math.pi/2+math.pi/4; arm=(.0300,.0315,.0335,.0310)[k]; c_,s_=math.cos(a),math.sin(a)
            for x,y in((arm-.004,-.0105),(arm,-.0065),(arm,.0065),(arm-.004,.0105)): P.append((x*c_-y*s_,x*s_+y*c_))
            for u in(.25,.5,.75): b=a+math.pi/4+(u-.5)*.95; q=.0148+.0028*abs(u-.5)*2; P.append((q*math.cos(b),q*math.sin(b)))
        K=Kit(); K.prism(P,-.019,.019,'z'); o=K.make(nm,m,smooth=False); h=D.objects.new('Hc',cyl('HcT',(0,0,0),.0052,.08,'Z',None,24).data); sc.collection.objects.link(h); D.objects.remove(D.objects['HcT'],do_unlink=True) if 'HcT' in D.objects else None; b=o.modifiers.new('b','BOOLEAN'); b.operation='DIFFERENCE'; b.object=h; b.solver='EXACT'; h.hide_render=True; h.hide_viewport=False; h.matrix_world=M; q=o.modifiers.new('r','REMESH'); q.mode='VOXEL'; q.voxel_size=.0008 if LQ else .00045; q.use_smooth_shade=True; w=o.modifiers.new('s','SMOOTH'); w.factor=.5; w.iterations=3; o.matrix_world=M; O.append(o); O.append(h)
        for k,t in enumerate(('20','25','30','40')): a=k*math.pi/2; x=text(t,.0082,(0,0,0),(0,0,0),m,.0008); a+=math.pi/4; x.matrix_world=M@TR(.0225*math.cos(a),.0225*math.sin(a),.0188)@R3('Z',a-math.pi/2); O.append(x)
    one(TR(-.036,-.010,.0192),'Cs0'); one(TR(.036,.034,.0192)@R3('Z',.5),'Cs1'); one(TR(.034,-.036,.0262)@R3('Z',-.5)@R3('X',math.pi/2)@R3('Z',0),'Cs2'); return O,.092,.02
# ------------------------------------------------------------------ plastering and finishing
def m72():      # wall ties: wavy L strips, a stack
    m=galv('Tie',1.12); O=[]; r=np.random.default_rng(2)
    for i in range(16):
        P=[(-.150+.300*k/110,.0028*math.sin(2*math.pi*(k/110*.300)/.021)) for k in range(111)]; P=[(x,z*min(1,(.150-x)/.03)) for x,z in P]; K=Kit(); Q=P+[(.150+.004*math.sin(a),.004*(1-math.cos(a))) for a in np.linspace(.2,math.pi/2,6)]+[(.154,z) for z in np.linspace(.008,.080,8)]
        Qa=np.array(Q); d_=np.gradient(Qa,axis=0); d_/=np.linalg.norm(d_,axis=1)[:,None]; Qb=Qa+np.stack([-d_[:,1],d_[:,0]],1)*.0011; n_=len(Q); K.add([(x,y,z) for q_ in(Qa,Qb) for x,z in q_ for y in(-.0145,.0145)],[f for j in range(n_-1) for f in((2*j,2*j+1,2*j+3,2*j+2),(2*n_+2*j+1,2*n_+2*j,2*n_+2*j+2,2*n_+2*j+3),(2*j+1,2*n_+2*j+1,2*n_+2*j+3,2*j+3),(2*n_+2*j,2*j,2*j+2,2*n_+2*j+2))]+[(0,2*n_,2*n_+1,1),(2*n_-2,2*n_-1,4*n_-1,4*n_-2)]); o=K.make(f'Tw{i}',m); o.matrix_world=TR(.0019*i+r.normal(0,.0006),r.normal(0,.0012),.004+.0021*i)@R3('Z',r.normal(0,.008)); O.append(o)
    for i,(x,y,a) in enumerate(((-.02,-.085,.35),(.03,.095,-2.7))): o=D.objects.new('Tl',O[0].data); sc.collection.objects.link(o); o.matrix_world=TR(x,y,.004)@R3('Z',a); O.append(o)
    return O,.20,.045
def bead(K,L=.6,w=.055,N_=45):
    p=L/N_
    for sd in(-1,1):
        for i in range(N_):
            for j in range(3): x=-L/2+p*(i+(j%2)*.5); a=.012+w*j/3; b=.012+w*(j+1)/3; c=1/math.sqrt(2); f=lambda x,d:(x,sd*d*c,.0-d*c); [K.bar(f(x+p*.5,a),f(x+q,b),.0009,4) for q in(0,p)]
def m79():      # plaster corner bead with expanded wings
    m=galv('Bd',1.05); O=[]
    for i,(y,a,z) in enumerate(((-.075,.0,.0),(.075,.06,.0),(.0,-.10,.052))): K=Kit(); bead(K,.6,.055,30); K.prism([(y_,z_) for y_,z_ in((-.0095,-.0095),(-.004,.001),(0,.0042),(.004,.001),(.0095,-.0095),(.0085,-.0100),(.0,-.0012),(-.0085,-.0100))],-.30,.30,'x'); o=K.make(f'Bd{i}',m); o.matrix_world=TR(0,y,.0485+z)@R3('Z',a); O.append(o)
    return O,.36,.05
def m80():      # bitumen-soaked fibre board for joints
    g=G('Fb'); n=g.noise(9,6,.65); v=g.noise(330,4,.7); v2=g.noise(120,4,.7,st=(1,.35,1)); c=g.mix(g.rng(v,.3,.7),(.23,.135,.065),(.60,.42,.25)); c=g.mix(g.mul(g.rng(v2,.55,.72),.55),c,(.13,.07,.032)); c=hs(g,c,1.,g.rng(n,.3,.7,.84,1.12,False)); g.bsdf(c,0.,.95,g.bump(g.add(v,v2),.0009,1.),spec=.2); O=[]
    for i,(x,y,a) in enumerate(((0,0,0),(.02,-.015,.03),(-.03,.02,-.07),(.0,.0,.12))): K=Kit(); L,W=(.95-.09*i),(.62-.07*i); K.box(-L/2,L/2,-W/2,W/2,0,.0125); o=K.make(f'Fb{i}',g.m,.0012); o.matrix_world=TR(x,y,.0128*i)@R3('Z',a); O.append(o)
    return O,.56,.03
def m88():      # polythene rolls
    g=G('Nyl'); n=g.noise(7,6,.65,st=(.25,1,1)); f=g.noise(40,5,.7,st=(.12,1,1)); g.bsdf(g.mix(g.rng(n,.3,.7),(.002,.045,.25),(.005,.115,.46)),0.,g.rng(n,.3,.7,.12,.28,False),g.bump(g.add(n,g.mul(f,.5)),.0035,1.),spec=.6,coat=.7,coat_r=.05); co=mat('Core','5b4630',.9); O=[]
    for i,(y,z,a) in enumerate(((-.150,0,.0),(-.050,0,.02),(.050,0,-.015),(.150,0,.01),(-.10,.0865,.03),(.0,.0865,-.02))):
        def fn(u,v,t,i=i): b=v*2*np.pi; r_=.0485+.0012*np.sin(b*3+u*9+i)+.0010*np.sin(u*46+2*np.sin(b*2+i)); return (u-.5)*.72,r_*np.cos(b),.0505+r_*np.sin(b)
        grid(f'Ny{i}',90,72,fn,g.m); o=D.objects[f'Ny{i}']; o.matrix_world=TR(0,y,z)@R3('Z',a); O.append(o)
        for s in(-1,1):
            K=Kit(); X=s*.36
            for r0 in np.arange(.020,.0485,.0028): ring_=[(X+s*.0015*((k%2)),r0*math.cos(b),.0505+r0*math.sin(b)) for k,b in enumerate(np.linspace(0,6.283,49))]; path(K,ring_,.0013,5)
            K.bar((X-s*.004,0,.0505),(X-s*.003,0,.0505),.0485,48); q=K.make('NyE',g.m); q.matrix_world=o.matrix_world.copy(); O.append(q); C_=Kit(); C_.bar((X-s*.05,0,.0505),(X+s*.0022,0,.0505),.020,32); q=C_.make('NyC',co); q.matrix_world=o.matrix_world.copy(); O.append(q)
    return O,.46,.08
def m65():      # builder's twine
    g=G('Tw'); W=.150; x,y,z=g.xyz(); b=g.ma('ARCTAN2',z,y); u=g.add(g.mul(x,1.),g.mul(b,.0022)); s1=g.ma('PINGPONG',u,.0011); tw=g.ma('SINE',g.add(g.mul(b,420.),g.mul(x,2600.))); n=g.noise(16,5,.6); c=g.mix(g.rng(s1,.0,.0010),(.42,.41,.38),(.90,.90,.88)); c=hs(g,c,1.,g.rng(n,.3,.7,.9,1.06,False)); g.bsdf(c,0.,.62,g.bump(g.add(s1,g.mul(tw,.00012)),1.,1.),spec=.4,subs=None); O=[]; bl=mat('SpoB','101010',.45)
    prof=lambda u:.0565+.0035*np.sin(u*np.pi)**.6
    def fn(u,v,t): b=v*2*np.pi; r_=prof(np.clip(u,.001,.999))*(1)-.012*(np.maximum(0,.04-u)/.04)**2-.012*(np.maximum(0,u-.96)/.04)**2+.0006*np.sin(u*60+3*b); return (u-.5)*W,r_*np.cos(b),r_*np.sin(b)
    grid('Twn',200,128,fn,g.m); o=D.objects['Twn']; o.location=(0,0,.0600); O.append(o); K=Kit()
    for s in(-1,1):
        for r0 in np.arange(.024,.047,.0021): path(K,[(s*(W/2+.0004*(k%2)),r0*math.cos(b),r0*math.sin(b)) for k,b in enumerate(np.linspace(0,6.283,60))],.00115,5)
    q=K.make('TwE',mat('TwEm','dcdbd4',.65)); q.location=(0,0,.06); O.append(q); C_=Kit(); n_=48
    for A,B in((2*math.pi*i/n_,2*math.pi*(i+1)/n_) for i in range(n_)):
        pr=[(.0245,-W/2-.004),(.0245,W/2+.004),(.0195,W/2+.004),(.0195,-W/2-.004)]; [C_.add([(p[1],p[0]*math.cos(t),p[0]*math.sin(t)) for p in(pr[j],pr[(j+1)%4]) for t in(A,B)],[(0,1,3,2)]) for j in range(4)]
    q=C_.make('TwC',bl); q.location=(0,0,.06); O.append(q); L=Kit(); P=[(.02+.05*s,-.058-.10*s,.0016) if s>.05 else (.02,-.0585,.03*(1-s*18)+.002) for s in np.linspace(0,1,30)]; P=[(x+.012*math.sin(i*.45),y,z) for i,(x,y,z) in enumerate(P)]; path(L,P,.0011,6); O.append(L.make('TwL',mat('TwLm','e6e5de',.6))); return O,.145,.055
# ------------------------------------------------------------------ fixing
def nail(L=.085,r=.0021):
    K=Kit(); n=10; k=14; Z=np.linspace(.004,L-.012,n*6); 
    K.bar((0,0,0),(0,0,.0016),r*2.35,24); [K.bar((0,0,a),(0,0,a+.0007),r*1.22,10) for a in np.arange(.004,.015,.0016)]; tw=lambda z,j:(r*(1+.16*(j%2))*math.cos(2*math.pi*j/16+z*55),r*(1+.16*(j%2))*math.sin(2*math.pi*j/16+z*55),z); V=[tw(z,j) for z in Z for j in range(16)]; F=[(a*16+j,a*16+(j+1)%16,(a+1)*16+(j+1)%16,(a+1)*16+j) for a in range(len(Z)-1) for j in range(16)]; K.add(V,F); K.add([(r*math.cos(a),r*math.sin(a),L-.012) for a in np.arange(4)*math.pi/2]+[(0,0,L)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)]); K.bar((0,0,.001),(0,0,L-.011),r*.98,12); return K
def m74():      # twisted masonry nails, a loose heap
    m=wirem('NlM',(.42,.45,.50),(.78,.81,.86),.20); O=[]; r=np.random.default_rng(21); me=nail().make('Nl0',m); me.location=(0,0,-9); O.append(me)
    for i in range(34): R_=.055*math.sqrt(r.random()); a=r.uniform(0,6.28); q=D.objects.new('Nl',me.data); sc.collection.objects.link(q); lay=i//9; q.matrix_world=TR(R_*math.cos(a),R_*math.sin(a),.0056+.0070*lay)@R3('Z',r.uniform(0,6.28))@R3('Y',math.pi/2+r.normal(0,.03+.035*(lay>0)))@TR(0,0,-.0425); O.append(q)
    return O,.11,.012
def m73():      # powder loads with their washers
    ga=galv('Ld2',1.15); cl=G('Cl'); cl.bsdf(cl.mix(cl.rng(cl.xyz()[2],.004,.018),(.80,.32,.28),(.86,.82,.72)),0.,.28,None,spec=.5,trans=.35,coat=.3); rd=mat('RdC','c8241c',.4); O=[]
    def one(M):
        w=lathe('Ws',[(.0024,0),(.0105,.0002),(.0125,.0014),(.0127,.0022),(.0100,.0014),(.0045,.0030),(.0030,.0062),(.0024,.0062)],(0,0,.030),ga,48); p=lathe('Pn',[(0,-.004),(.0018,.004),(.0019,.040),(.0034,.041),(.0034,.044),(0,.0442)],(0,0,.0),ga,24); s=lathe('Sl',[(.0,0),(.0062,0),(.0064,.0008),(.0064,.026),(.0055,.0268),(0,.0268)],(0,0,0),cl.m,40); c=lathe('Cp',[(0,-.0006),(.0050,-.0006),(.0054,.0002),(.0054,.0016),(0,.0016)],(0,0,-.0012),rd,32); w2=lathe('Ws2',[(.0024,0),(.0078,.0),(.0080,.0010),(.0024,.0010)],(0,0,.0375),ga,40)
        for o in(w,p,s,c,w2): bpy.context.view_layer.update(); o.matrix_world=M@o.matrix_world; O.append(o)
    r=np.random.default_rng(6)
    for i,(x,y,a) in enumerate(((-.030,-.015,.5),(.018,-.032,2.4),(.030,.022,-1.0),(-.018,.030,3.9),(.0,.0,1.5))): one(TR(x,y,.0125)@R3('Z',a)@R3('Y',math.pi/2-.215)@TR(0,0,-.018))
    [one(TR(x,y,.0015)) for x,y in((.060,-.018),(-.062,.018))]; return O,.095,.02
def m75():      # powder-actuated gun in its case
    red=G('RdP'); red.bsdf((.36,.010,.007),0.,.36,red.bump(red.noise(420,3,.6),.00020),spec=.5); bk=G('BkP'); bk.bsdf((.013,.013,.014),0.,.44,bk.bump(bk.noise(420,3,.6),.00025),spec=.5); fo=G('Foam'); fo.bsdf((.045,.045,.048),0.,.98,fo.bump(fo.noise(500,4,.7),.0009,1.),spec=.1); stl=wirem('GnS',(.10,.10,.11),(.30,.31,.33),.30); O=[]; W,H_,d=.40,.30,.055
    def tray(nm,m,M,wall=.0045):
        K=Kit(); c=.045; out=[(-W/2+c,-H_/2),(W/2-c,-H_/2),(W/2,-H_/2+c),(W/2,H_/2-.012),(W/2-.012,H_/2),(-W/2+.012,H_/2),(-W/2,H_/2-.012),(-W/2,-H_/2+c)]; inn=[(x*(1-2*wall/W*1.6),y*(1-2*wall/H_*1.6)) for x,y in out]; n=len(out); V=[(x,y,z) for q,z in((out,0),(out,d),(inn,d),(inn,wall)) for x,y in q]; F=[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(3) for i in range(n)]+[tuple(range(n))[::-1],tuple(range(3*n,4*n))]; K.add(V,F); [K.box(x-.004,x+.004,-H_/2+.05,H_/2-.03,-.0025,.001) for x in np.linspace(-.13,.13,6)]; o=K.make(nm,m,.0025); o.matrix_world=M; O.append(o)
    tray('CsB',bk.m,Matrix()); hinge=TR(0,H_/2+.004,d); lid=hinge@R3('X',math.radians(-108))@TR(0,H_/2+.004,-d)@R3('Z',math.pi); lid=hinge@R3('X',math.radians(-72))@R3('X',math.pi)@TR(0,H_/2+.004,-d)@Matrix.Scale(-1,4,(0,1,0))@Matrix.Scale(1,4); tray('CsL',red.m,hinge@R3('X',math.radians(75))@TR(0,H_/2+.004,0))
    K=Kit(); K.box(-.186,.186,-.138,.138,.006,.040); O.append(K.make('Fm',fo.m,.004)); pk=Kit(); [pk.box(*c) for c in((-.165,-.075,-.125,-.035,.0395,.0405),(-.060,.020,-.125,-.035,.0395,.0405))]; O.append(pk.make('Pk',mat('PkD','060606',1.)))
    G_=Kit(); z=.052; G_.bar((-.06,.062,z),(.115,.062,z),.0165,24); G_.prism([(.075,.074),(.118,.074),(.150,-.030),(.142,-.050),(.112,-.046),(.100,.020),(.075,.040)],z-.013,z+.013,'z'); G_.prism([(.050,.050),(.085,.050),(.085,.020),(.078,.016),(.050,.036)],z-.004,z+.004,'z'); O.append(cast('GnB',G_,red.m,.0012,4)); B_=Kit(); B_.bar((-.100,.062,z),(-.055,.062,z),.0185,24); B_.bar((.010,.062,z),(.050,.062,z),.0180,24); [B_.bar((x,.062,z),(x+.003,.062,z),.0200,24) for x in np.arange(-.098,-.058,.007)]; O.append(B_.make('GnK',bk.m,.0008)); S_=Kit(); S_.bar((-.150,.062,z),(-.098,.062,z),.0090,20); S_.bar((-.166,.062,z),(-.148,.062,z),.0055,16); O.append(S_.make('GnT',stl,.0006))
    N_=Kit(); r=np.random.default_rng(3); [N_.put(nail(.045,.0016).vf(),TR(-.120+r.uniform(-.022,.022),-.080+r.uniform(-.026,.026),.044+.003*(i//4))@R3('Z',r.uniform(0,6.28))@R3('Y',math.pi/2)@TR(0,0,-.022)) for i in range(12)]; O.append(N_.make('GnN',galv('GnG',1.1))); 
    bl=G('Gog'); bl.bsdf((.010,.050,.42),0.,.25,None,spec=.5,coat=.4); Q=Kit(); P=[(.105+.055*math.cos(a)*(1),-.098+.022*math.sin(a),.050) for a in np.linspace(0,6.283,60)]; path(Q,P,.0030,8); path(Q,[(.105,-.080,.050),(.105,-.112,.050)],.0028,8); path(Q,[(.160,-.098,.050),(.172,-.075,.047),(.172,-.030,.044)],.0028,8); path(Q,[(.050,-.098,.050),(.036,-.075,.047),(.040,-.045,.044)],.0028,8); O.append(Q.make('Gg',bl.m)); bt=lathe('Oil',[(0,0),(.010,0),(.011,.002),(.011,.040),(.005,.050),(.003,.064),(0,.065)],(0,0,0),mat('OilM','dcd8cc',.3),28); bt.matrix_world=TR(-.020,-.105,.052)@R3('Z',.3)@R3('X',-math.pi/2); O.append(bt); hd=Kit(); P=[(-.055,-H_/2,d*.6),(-.050,-H_/2-.030,d*.6),(.050,-H_/2-.030,d*.6),(.055,-H_/2,d*.6)]; path(hd,P,.0065,14); O.append(hd.make('Hd',bk.m)); [O.append(box('Lt',x-.018,x+.018,-H_/2-.004,-H_/2+.002,d*.35,d*1.05,bk.m,.001)) for x in(-.12,.12)]; return O,.36,.15
ITEMS={f'm{k}':globals()[f'm{k}'] for k in(104,97,98,89,99,87,100,77,86,102,83,101,85,84,72,79,80,88,65,74,73,75)}
def build(k): return ITEMS[k]()
