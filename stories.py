# stories.py : bars tie cage pour | kit shut clamp strip | cast relief. The scenes of the steel story, the materials story, the cast pieces and the relief of the city.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from base import *
from heritage import Kit,T,wingnut
from villa_parts import ribbed,skin0
import stock as S_, places as PL
R3,TR=S_.R3,S_.TR; r=np.random.default_rng(7)
def dawn(light=.62,rot=150,es=5.0,sd=(-.74,-.58,.44),far=True):
    """The site at sunrise: warm low sun, granite hills, lit haze, a raw slab under foot."""
    heaven('klippad_sunrise_2',rot,light,.75); s=sun_from(sd,es,'ffd3a2',.7)
    if far: hz=(tuple(lin('c9a88c')[:3]),3800,.55); rm=crag('Rock',26,tint=(.74,.69,.64),sat=.40,haze=hz); h0=lambda x,y:vss(60,330,np.hypot(x,y))*(rugged(x,y,8,.006)*85)-16; ridge('Near',-440,720,-260,460,(290,180)[0],180,lambda u,v:h0(u,v)*vss(-260,-120,np.maximum(v,np.where(u>120,9.,-9e3)*0+np.where(u>120,0.,v)))-.2,rm); range_('Hills',15,13000,340,rm,-1300,2100,330,2100,700,520,(.28,.22),shape=lambda x,y:vss(330,800,np.hypot(x,y)),z=-6); import yardkit as Y; Y.daytown(2000,4,48,420,h0,lambda x,y:y<30)
    return s
def slab(z=0.,x=9.,y0=-7.,y1=13.): return box('Slab',-x,x,y0,y1,z-.25,z,soil('SlabM','brushed_concrete',2.4,(1.5,1.55,1.75),.012,.6),.01)
FR=lambda n='Fr':paintw(n,'brushed_concrete',1.6,(1.85,1.95,2.2),.006)
def frame(y=4.5):
    fr=FR(); [box(f'C{i}{j}',x-.2,x+.2,y+j*3.6-.185,y+j*3.6+.185,0,2.72,fr,.010) for i,x in enumerate((-5.4,-1.8,1.8,5.4)) for j in(0,1)]; box('Bm',-6.2,6.2,y-.2,y+.2,2.7,3.2,fr,.010); box('Sl2',-6.4,6.4,y-.6,y+4.4,3.1,3.35,fr,.010); return fr
# ---------------------------------------------------------------- ribbed bar as real geometry
def rebar(L,R=.008,k=14,rib=True,seg=None):
    """deformed bar along x: two long ribs and slanted ribs that are really there"""
    n=int(L/(.0016 if rib else .05)); X=np.linspace(-L/2,L/2,max(2,n)); a=np.arange(k)*2*np.pi/k; XX,A=np.meshgrid(X,a,indexing='ij'); u=XX+np.where(np.sin(A)>=0,1,-1)*(np.abs(np.mod(A,np.pi)-np.pi/2))*R*.75; p=R*1.15; w=np.abs(np.mod(u/p,1)-.5)*2; q=np.clip((w-.62)/.25,0,1); env=np.clip(np.abs(np.sin(A))*2.2,0,1); rr_=R*(1+(.115*q*env if rib else 0)+.10*(np.abs(np.sin(A))<.12)); V=np.stack([XX,rr_*np.cos(A),rr_*np.sin(A)],-1).reshape(-1,3); m=len(X); F=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(m-1) for j in range(k)]+[tuple(range(k))[::-1],tuple(range((m-1)*k,m*k))]; me=D.meshes.new('Bar'); me.from_pydata(V.tolist(),[],F); me.shade_smooth(); me.update(); return me
def barm(nm='BarM',rust=.5):
    g=G(nm); rnd=g.n('ObjectInfo').outputs['Random']; Q=vadd(g,g.P,g.vec(g.mul(rnd,9.),g.mul(rnd,4.),0.)); n=g.noise(16,6,.68,v=Q,st=(.35,1,1)); f=g.noise(190,4,.65,v=Q); k=g.rng(g.add(n,g.mul(g.sub(f,.5),.35)),.56-.16*rust,.74-.16*rust); c=g.mix(k,g.mix(f,(.085,.085,.088),(.185,.185,.19)),g.mix(f,(.125,.042,.016),(.34,.135,.050))); pt=g.n('NewGeometry').outputs['Pointiness']; w=g.mul(g.rng(pt,.52,.60),.45); c=g.mix(w,c,(.42,.40,.38)); g.bsdf(c,g.sub(.88,g.mul(k,.80)),g.add(.34,g.mul(k,.48)),g.bump(g.add(g.mul(n,.5),f),.00045,1.),spec=.5); return g.m
wire_=lambda nm='TieWire':S_.wirem(nm,(.16,.155,.15),(.46,.45,.44),.30,.25)
def tube(nm,P,rad,m,k=10):
    c=D.curves.new(nm,'CURVE'); c.dimensions='3D'; c.bevel_depth=rad; c.bevel_resolution=3; c.use_fill_caps=True; s=c.splines.new('POLY'); s.points.add(len(P)-1); o=D.objects.new(nm,c); sc.collection.objects.link(o); c.materials.append(m)
    def upd(P): s.points.foreach_set('co',np.concatenate([np.asarray(P,np.float32),np.ones((len(P),1),np.float32)],1).ravel()); c.update_tag()
    upd(P); return o,upd
# ================================================================ STEEL
def bars():
    N=126; TR_=PL.yard(barm); hm=[barm(f'BM{i}',.25+.2*i) for i in range(3)]; tm=S_.timber('Slp',[(-1.0,1.0,-.08,.08,-.06,.06)]*3,val=1.0); [setattr(o,'matrix_world',TR(x,0,.06)@R3('Z',math.pi/2)) for o,x in zip(tm,(-2.0,0,2.0))]; mes=[rebar(5.6,.009,12,True) for _ in(0,)]
    H=D.objects.new('Lift',None); sc.collection.objects.link(H); 
    def bundle(H,seed,n=11):
        q=np.random.default_rng(seed); k=0
        for j in range(6):
            for i in range(n-j-(j%2)): o=inst(mes[0],hm[int(q.integers(0,3))],(q.normal(0,.035),(i-(n-j-1)/2)*.0205+q.normal(0,.0012),.012+j*.0172),(q.uniform(0,6.28),0,q.normal(0,.0012)),name='B'); o.parent=H; k+=1
        w=wire_(f'W{seed}')
        for x in(-1.9,-.62,.66,1.95):
            for d in(-.006,.0,.006): P=[(x+d+.004*math.sin(a*2),(.124*math.cos(a)) if math.sin(a)<0 else .124*math.cos(a)*(1-.36*math.sin(a)),.052+.062*math.sin(a)) for a in np.linspace(0,6.283,40)]; o,_=tube('Wb',P,.0017,w); o.parent=H
            o,_=tube('Wt',[(x,-.03+.004*math.cos(i*1.1),.112+.0028*i) for i in range(12)],.0022,w); o.parent=H
    B=[]
    for i,(y,z) in enumerate(((.62,.12),(.30,.12),(-.02,.12))): h=D.objects.new(f'Bd{i}',None); sc.collection.objects.link(h); h.location=(0.05*i-.05,y,z); bundle(h,10+i); B.append(h)
    bundle(H,20); sl=S_.castm('Slg',(.35,.21,.03),(.60,.38,.07),0,.7,40); SL=[]
    for x in(-1.25,1.25): o=tube('Sl',[(x,.135*math.cos(a),.052+.075*math.sin(a)) for a in np.linspace(2.6,6.82,24)]+[(x*.12,0,3.6)],.011,sl)[0]; o.parent=H; o2=tube('Sl',[(x,-.12,.09),(x*.12,0,3.6)],.011,sl)[0]; o2.parent=H; SL+=[o,o2]
    hk=cyl('Hook',(0,0,3.7),.05,.22,'Z',S_.castm('Hk',(.5,.32,.02),(.75,.5,.05),.1,.45),24,bevel=.01); hk.parent=H; tube('Cab',[(0,0,3.8),(0,0,30)],.012,wire_('Cb'))[0].parent=H
    tag=box('Tag',-2.86,-2.8595,-.10,.10,.02,.09,mat('TagM','0b6b55',.5)); tag.parent=H
    du=Dust('Dust',70,dustmat('DustM','d9c1a4',.05)); dp=r.random((70,5)); ld=44
    C=cams([(0,(-4.7,-3.3,1.9),(0,-.1,1.0),32,5.6,(0,-.3,.8)),(40,(-3.9,-2.1,.75),(-.7,-.25,.30),35,4,(-1.4,-.34,.2)),(67,(-3.02,-1.02,.40),(-1.35,-.18,.19),42,3.2,(-2.1,-.40,.19))],[(0,(-4.4,-4.6,2.2),(-.4,-.1,1.2),30,5.6,(0,-.3,.8)),(40,(-3.9,-2.7,.95),(-1.2,-.25,.40),32,4,(-1.7,-.34,.2)),(67,(-3.15,-1.25,.62),(-1.75,-.18,.20),36,3.2,(-2.3,-.40,.19))],off=[(0,.10,0)],offP=[(0,0,-.12)],rest=True); mo=Dust('Mote',60,dustmat('MoteM','ffe2ba',.10)); mp=r.random((60,5))
    def upd(f):
        C(f); k=eio(-8,ld,f); d=max(0,f-ld); TR_.location.x=14-.035*f; mo.set(np.stack([-3.2+5*mp[:,0]+.012*f*(.5+mp[:,3]),-.9+4*mp[:,1]+.05*np.sin(f*.13+mp[:,2]*6),.05+1.1*mp[:,2]+.03*np.sin(f*.1309+mp[:,1]*6)],1),.0022+.0045*mp[:,4]**2); H.location=(.02+.10*math.sin(f*.07)*(1-k),-.36,.12+2.6*(1-k)-.004*math.sin(min(d,9)/9*math.pi)); H.rotation_euler=(0,.012*math.sin(f*.11)*(1-k),.20*(1-k)*math.cos(f*.05))
        q=np.clip((f-ld)/30-.15*dp[:,0],0,1); du.set(np.stack([(dp[:,1]-.5)*5.6,-.36+(dp[:,2]-.5)*(.5+1.5*q),.05+.5*q*dp[:,3]],1),(.10+.7*q)*(q>0)*(1-q)**.6)
    go(N,upd,{'bars':(77,{'bar':(-2.2,-.40,.24)})})
def twist(p,n=150,R=.0115,side=1):
    """binding wire round a crossing: legs pulled up and twisted p turns, tail bending over as it tightens"""
    tight=p; w=lerp(.030,.0125,min(1,tight*1.3)); P=[]; TURN=5.5*p; topz=.030+.004*(1-p); L=.060
    for sg in(1,-1):
        leg=[]
        for u in np.linspace(0,1,n//2):
            if u<.42: v=u/.42; a=math.pi*(v*.5+.0); x=sg*(w*math.sin(a)+.003*(1-v)); z=-.022*math.cos(a)+.002; y=sg*(w*math.sin(a)*1.0)*(.96); z=lerp(-.021,topz-.012,v**1.15); k=math.sin(math.pi*min(1,v*.92))**.6 if v<1 else 0; x=sg*lerp(0,w,k); y=sg*lerp(0,w,k)*.92
            else:
                v=(u-.42)/.58; tw=TURN*2*math.pi*np.clip(v*1.25,0,1); rad_=lerp(.010*(1-p)+.0021,.0021+.018*(1-p)*v+.0010*v,min(1,v*1.6)); z=topz-.012+L*v; x=sg*rad_*math.cos(tw+.4); y=sg*rad_*math.sin(tw+.4)
            leg.append((x,y,z))
        P.append(leg)
    b=ss(.80,1.,p)*1.15; Q=[]
    for x,y,z in P[0][::-1]+P[1][1:]:
        if z>topz-.004: h=z-(topz-.004); a=min(b,b*h/.022); z=topz-.004+h*math.cos(a); x=x+h*math.sin(a)*.9; y=y+h*math.sin(a)*.45
        Q.append((x,y,z))
    return Q
def tie():
    N=44; dawn(.55,150,5.5,far=False); slab(-.050,5,-4,4); bm=[barm('BA',.30),barm('BB',.55)]; bx,by=rebar(1.7,.0080,22,True),rebar(1.7,.0080,22,True); g_=.20
    for i in range(-3,4): inst(by,bm[i%2],(i*g_+.0,0,0),(.4+i,0,math.pi/2)); inst(bx,bm[(i+1)%2],(0,i*g_,.0162),(i*1.3,0,0))
    w=wire_(); 
    for i in range(-3,4):
        for j in range(-3,4):
            if (i,j)==(0,0) or (i+j)%2: continue
            o,_=tube('T',twist(1.),.00115,w); o.location=(i*g_,j*g_,.008); o.rotation_euler=(0,0,r.uniform(0,6.28))
    O=[tube(f'O{i}',twist(0.),.0012,w) for i in(0,1)]; [setattr(o,'location',(.0013*i,-.0010*i,.008+.0004*i)) for i,(o,_) in enumerate(O)]
    sp=S_.m84()[0]; [setattr(o,'matrix_world',TR(.30,-.10,-.050)@o.matrix_world) for o in sp]
    st=S_.castm('Hk',(.10,.10,.105),(.30,.30,.31),.9,.28,60); hd=G('Hdl'); hd.bsdf((.02,.26,.20),0.,.42,hd.bump(hd.noise(300,3,.6),.0002),spec=.5); H=D.objects.new('HookH',None); sc.collection.objects.link(H); P=[(0,0,.0)]+[(.0068*math.sin(a),0,.0068-.0068*math.cos(a)) for a in np.linspace(-2.2,1.2,12)][::-1]; P=[(.0072*math.cos(a),0,.0072*math.sin(a)) for a in np.linspace(-.6,-3.6,16)]+[(-.0050,0,.012),(-.0015,0,.024),(0,0,.040),(0,0,.13)]; o,_=tube('Hk',P,.0023,st); o.parent=H; q=lathe('Hh',[(.0,.10),(.0095,.10),(.0125,.112),(.0115,.14),(.0130,.17),(.0120,.20),(.0060,.212),(0,.213)],(0,0,0),hd.m,40); q.parent=H
    a_=(.215,-.30,.205); C=cams([(0,a_,(0,.0,.022),58,2.8,(0,-.004,.022)),(43,(.175,-.262,.172),(0,0,.024),60,2.8,(0,-.002,.024))],[(0,(.20,-.38,.26),(0,.0,.022),52,2.8,(0,-.004,.022)),(43,(.17,-.33,.22),(0,0,.024),54,2.8,(0,-.002,.024))],off=[(0,.14,0)],offP=[(0,0,-.14)])
    du=Dust('Dust',26,dustmat('DustM','b98a66',.05)); dp=r.random((26,5))
    def upd(f):
        C(f); p=cl(f/36); [u(twist(p)) for _,u in O]; e=ss(36,43,f); H.location=(.010*(p>0)*0+.02*e,.0-.03*e,.052+.012*(1-p)+.12*e**1.4); H.rotation_euler=(.10+.05*math.sin(p*34),.16,5.5*2*math.pi*p); q=np.clip((f-20)/24-.3*dp[:,0],0,1); du.set(np.stack([(dp[:,1]-.5)*.05,(dp[:,2]-.5)*.05,.02-.05*q*q*dp[:,3]],1),(.004+.03*q)*(q>0)*(1-q)*.6)
    go(N,upd,{'tie':(43,{'knot':(0,0,.05)})})
def meshbars(z,x0,x1,y0,y1,p,bm,mx_,my_,R=.0065):
    X=np.arange(x0,x1+1e-6,p); Y_=np.arange(y0,y1+1e-6,p); return X,Y_
def cage():
    N=84; bm=barm('BA',.45); PL.roof(False,bm); p=.20; X=np.arange(-2.4,2.41,p); Y_=np.arange(-2.0,2.81,p); lx=rebar(5.2,.0062,8,True); ly=rebar(5.2,.0062,8,True); A=Swarm('Mx',[lx],bm,len(Y_),1); B=Swarm('My',[ly],bm,len(X),2); rn=r.random((60,4))
    k=len(X)*len(Y_); kx=Kit(); tw=twist(1.,40); [kx.bar(a,b,.0011,4) for a,b in zip(tw,tw[1:])]; kn=kx.make('KnM',wire_()); me=kn.data; D.objects.remove(kn); KN=Swarm('Kn',[me],S_.wirem('W2',(.10,.095,.09),(.22,.21,.20),.45,.25),k,3); KP=np.array([(x,y,.006) for x in X for y in Y_]); KR=np.stack([0*KP[:,0],0*KP[:,0],r.uniform(0,6.28,k)],1)
    sp=[o for o in S_.m84()[0]]; [setattr(o,'location',(o.location.x,o.location.y,-9)) for o in sp]
    cpb=block=box('Spc',-.02,.02,-.02,.02,-.021,.021,concrete('Spm','cement'),.005); sm=cpb.data; D.objects.remove(cpb); n2=len(X)//2*(len(Y_)//2); SP=Swarm('Sp',[sm],concrete('Spm2','cement'),n2,4); SPp=np.array([(X[2*i],Y_[2*j]+.1,-.034) for i in range(len(X)//2) for j in range(len(Y_)//2)]); SP.set(SPp,np.stack([0*SPp[:,0],0*SPp[:,0],r.uniform(0,1.5,n2)],1),np.ones(n2))
    cx,cy=.9,1.4; vb=[(cx+dx,cy+dy) for dx in(-.17,0,.17) for dy in(-.17,0,.17) if dx or dy]; vm=rebar(3.0,.0085,10,True); V=[inst(vm,bm,(x,y,1.5),(0,math.pi/2,0),name='V') for x,y in vb]; K=Kit(); q=[(-.182,-.182),(.182,-.182),(.182,.182),(-.182,.182)]; [K.bar((*a,0),(*b,0),.0045,8) for a,b in zip(q,q[1:]+q[:1])]; [K.bar((*a,0),(*b,0),.0045,8) for a,b in(((-.182,-.182),(-.12,-.12)),((-.182,-.172),(-.125,-.11)))]; so=K.make('Sti',bm); sme=so.data; D.objects.remove(so); ns=17; ST=Swarm('St',[sme],bm,ns,5); sz=.10+.15*np.arange(ns)
    C=cams([(0,(-1.7,-2.9,.42),(-.2,.2,.10),30,3.2,(-.9,-1.2,.0)),(40,(-1.1,-2.2,.80),(.35,.7,.45),30,4,(.5,.6,.4)),(83,(-.42,-.95,1.12),(.80,1.32,1.02),32,3.5,(.9,1.22,1.1))],[(0,(-1.2,-3.6,.6),(-.1,.2,.15),28,3.2,(-.9,-1.2,.0)),(40,(-.7,-3.0,1.1),(.5,.7,.65),28,4,(.5,.6,.4)),(83,(.0,-1.7,1.35),(.88,1.32,1.15),30,3.5,(.9,1.22,1.1))],off=[(0,.06,0),(50,.13,0)],offP=[(0,0,-.05),(50,0,-.12)])
    def upd(f):
        C(f); ny,nx=len(Y_),len(X); qa=np.clip((f/42-np.arange(ny)/ny*.62)/.34,0,1); e=(1-qa)**2.4; A.set(np.stack([3.4*e*0+.02*rn[:ny,0],Y_,.0125+2.3*e],1),np.stack([rn[:ny,1]*6,.25*e*(rn[:ny,2]-.5),.5*e*(rn[:ny,3]-.5)],1),(qa>0)*1.)
        qb=np.clip((f/42-.02-np.arange(nx)/nx*.55)/.32,0,1); e=(1-qb)**2.4; B.set(np.stack([X,.4+0*X,0*X+2.0*e],1),np.stack([0*X+rn[:nx,1]*6,0*X,math.pi/2+.4*e*(rn[:nx,2]-.5)],1),(qb>0)*1.)
        kq=np.clip((f-34)/26-(KP[:,1]+2)/4.8*.6-.1*rn[0,0],0,1); KN.set(KP,KR,np.where(kq>0,.4+.6*np.minimum(1,kq*5),0.))
        for i,(o,(x,y)) in enumerate(zip(V,vb)): u=eo(10+2.2*i,34+2.2*i,f); o.location=(x,y,1.5+3.4*(1-u)); o.hide_render=u<=0
        u=np.clip((f-34)/30-np.arange(ns)/ns*.55,0,1)/.45; u=np.clip(u,0,1); e=(1-u)**2; ST.set(np.stack([cx+0*sz,cy+0*sz,sz+(3.2-sz)*e+.6*(u<=0)],1),np.stack([0*sz,0*sz,(np.arange(ns)%4)*math.pi/2],1),(u>0)*1.)
    go(N,upd,{'cage':(83,{'col':(cx,cy-.2,2.0),'mesh':(-1.1,-.6,.02),'spacer':(X[4],Y_[4]+.1,.0)})})
def slurry(nm='WetC'):
    """fresh concrete: grey paste with the stones showing through, a skin of water that shines. The pattern travels with the flow; where the straight-edge has passed it is closed and smooth."""
    g=G(nm); at=lambda n,o='Vector':(lambda q:(setattr(q,'attribute_name',n),q.outputs[o])[1])(g.t.nodes.new('ShaderNodeAttribute')); w=at('aw','Fac'); sm=at('sm','Fac'); W_=g.n('NewGeometry').outputs['Position']
    def lay(P):
        v=g.vor(46,v=P); id_=g.xyz(g.vor(46,v=P,out=1))[0]; v2=g.vor(105,v=P); peb=g.mul(g.rng(v,.46,.20),g.rng(id_,.34,.42)); p2=g.mul(g.rng(v2,.40,.16),.55); n=g.noise(5,6,.62,v=P); f=g.noise(190,4,.68,v=P); cl_=g.noise(17,5,.62,v=P); return g.mx(peb,p2),id_,n,f,cl_
    A,B=lay(at('a0')),lay(at('a1')); peb,id_,n,f,cl_=[g.add(g.mul(x,w),g.mul(y,g.sub(1.,w))) for x,y in zip(A,B)]; rf=g.sub(1.,sm)
    c=g.mix(g.rng(n,.3,.7),(.098,.097,.092),(.172,.169,.160)); c=g.mix(g.mul(g.mul(peb,.50),rf),c,g.mix(id_,(.15,.14,.125),(.36,.345,.315))); c=hs(g,c,1.,g.rng(f,.3,.7,.84,1.14,False)); tr=g.noise(3.,4,.6,v=W_,st=(9.,.35,1.)); c=hs(g,c,1.,g.sub(1.,g.mul(sm,g.rng(tr,.35,.65,.0,.16,False))))
    ro=g.mix(sm,g.rng(cl_,.32,.66,.20,.52,False),g.rng(tr,.3,.7,.055,.17,False)); h=g.add(g.mul(peb,.55),g.add(g.mul(f,.20),g.add(g.mul(cl_,1.2),g.add(g.mul(g.noise(21,5,.65,v=W_),1.1),g.mul(g.noise(75,3,.6,v=W_),.35))))); g.bsdf(c,0.,ro,g.bump(g.add(g.mul(h,rf),g.mul(sm,g.mul(tr,.05))),.0085,1.),spec=.5,coat=.12,coat_r=.12); return g.m
def pour():
    """the slab is poured at night, the way it is done in the heat: floodlights, a pump arm from the street, a stiff grey flow that swallows the steel, and a straight-edge closing it behind"""
    import flow as FL
    N=136; bm=barm('BA',.35); tw,CR=PL.roof(True,bm); HL=PL.flood(); p=.20; X=np.arange(-5.0,4.61,p); Y_=np.arange(-3.4,5.01,p); lx,ly=rebar(9.9,.0062,8,True),rebar(8.8,.0062,8,True); A=Swarm('Mx',[lx],bm,len(Y_),1); A.set(np.array([(-.2,y,.0125) for y in Y_]),np.array([(i,0,0) for i in range(len(Y_))]),np.ones(len(Y_))); B=Swarm('My',[ly],bm,len(X),2); B.set(np.array([(x,.8,0) for x in X]),np.array([(i,0,math.pi/2) for i in range(len(X))]),np.ones(len(X)))
    k=len(X)*len(Y_); kx=Kit(); tw_=twist(1.,40); [kx.bar(a,b,.0011,4) for a,b in zip(tw_,tw_[1:])]; kn=kx.make('KnM',wire_()); me=kn.data; D.objects.remove(kn); KN=Swarm('Kn',[me],S_.wirem('W2',(.10,.095,.09),(.22,.21,.20),.45,.25),k,3); KN.set(np.array([(x,y,.006) for x in X for y in Y_]),np.stack([np.zeros(k),np.zeros(k),r.uniform(0,6.28,k)],1),np.ones(k))
    cpb=box('Spc',-.02,.02,-.02,.02,-.021,.021,concrete('Spm','cement'),.005); sm_=cpb.data; D.objects.remove(cpb); SPp=np.array([(x,y+.1,-.034) for x in X[::3] for y in Y_[::3]]); SQ=Swarm('Sq',[sm_],concrete('Spm2','cement'),len(SPp),4); SQ.set(SPp,np.stack([0*SPp[:,0],0*SPp[:,0],r.uniform(0,1.5,len(SPp))],1),np.ones(len(SPp)))
    W=slurry(); F_=FL.Flow(noise2); st=.022 if LQ else .0105; u=np.arange(FL.X0+.02,FL.X1-.06,st); v=np.arange(FL.Y0+.02,FL.Y1-.06,st); nx,ny=len(u),len(v); U,V=np.meshgrid(u,v,indexing='ij'); n1=noise2(U*3.1,V*3.1,3); I=np.arange(nx*ny).reshape(nx,ny); Fq=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4); me=D.meshes.new('Wet'); nq=len(Fq); me.vertices.add(nx*ny); me.loops.add(4*nq); me.loops.foreach_set('vertex_index',Fq.astype(np.int32).ravel()); me.polygons.add(nq); me.polygons.foreach_set('loop_start',np.arange(0,4*nq,4,dtype=np.int32)); buf=np.stack([U,V,0*U-.2],-1).astype(np.float32); me.vertices.foreach_set('co',buf.ravel()); me.update(calc_edges=True); me.shade_smooth(); [me.attributes.new(a,t,'POINT') for a,t in(('a0','FLOAT_VECTOR'),('a1','FLOAT_VECTOR'),('aw','FLOAT'),('sm','FLOAT'))]; ob('Wet',me,W)
    xs=lambda f:lerp(-4.45,-2.72,ss(0,96,f))      # the straight-edge
    al=steel('AlS',(.42,.42,.42),(.68,.68,.67),.30,.22); SE=D.objects.new('Edge',None); sc.collection.objects.link(SE); q=box('EdB',-.022,.022,-1.95,4.75,.0,.10,al,.004); q.parent=SE; [setattr(box('EdH',-.05,.05,y-.012,y+.012,.10,.13,al,.003),'parent',SE) for y in(-1.4,.2,1.8,3.4)]
    rub=G('Rub'); z_=rub.xyz()[2]; rub.bsdf(rub.mix(rub.rng(rub.noise(5,6,.7),.52,.72),(.016,.016,.017),(.16,.155,.145)),0.,rub.rng(rub.noise(5,6,.7),.5,.7,.42,.8,False),rub.bump(rub.ma('PINGPONG',z_,.012),.6,1.),spec=.45); HS=D.objects.new('HoseH',None); sc.collection.objects.link(HS); hl_=4.2; q=lathe('Hz',[(.060,0),(.074,0),(.077,.02),(.075,.06),(.075,hl_),(.060,hl_)],(0,0,0),rub.m,48); q.parent=HS; [setattr(lathe('Hr',[(.074,z),(.088,z),(.088,z+.06),(.074,z+.06)],(0,0,0),S_.galv('HrM'),48),'parent',HS) for z in(.05,hl_-.10)]
    BO=PL.boom(steel('BoP',(.3,.3,.3),(.5,.5,.48),.4,.15,(.40,.025,.018)),steel('BoW',(.3,.3,.3),(.5,.5,.48),.4,.15,(.62,.61,.57)))
    ns,nt=72,72; sf=[(i*nt+j,((i+1)%ns)*nt+j,((i+1)%ns)*nt+j+1,i*nt+j+1) for i in range(ns) for j in range(nt-1)]; so=mesh('Stream',np.zeros((ns*nt,3)).tolist(),sf,W); aa,tt=np.meshgrid(np.arange(ns)*2*np.pi/ns,np.linspace(0,1,nt),indexing='ij'); sa=[so.data.attributes.new(a,t,'POINT') for a,t in(('a0','FLOAT_VECTOR'),('a1','FLOAT_VECTOR'),('aw','FLOAT'),('sm','FLOAT'))]; m=260; bp=r.random((m,6)); SP=Swarm('Spl',[stone_mesh(80+i,2,.3,7) for i in range(3)],stone_mat('SplM',(.10,.098,.092),(.24,.235,.22),0,.30,0.),m,6)
    mi=Dust('Mist',22,dustmat('MistM','dfe6f2',.028)); dp=r.random((22,5))
    C=cams([(0,(-.35,-1.95,.36),(-1.95,.10,.06),40,2.8,(-2.0,-.25,.05)),(34,(.10,-2.05,.55),(-1.30,.65,.16),33,3.2,(-1.5,.5,.05)),(77,(1.30,-3.35,1.72),(-1.05,1.75,.62),26,4.5,(-.5,.6,.05))],[(0,(-.55,-2.6,.55),(-1.95,.10,.10),34,2.8,(-2.0,-.25,.05)),(34,(-.10,-2.9,.85),(-1.35,.65,.25),29,3.2,(-1.5,.5,.05)),(77,(.95,-4.4,2.15),(-.85,1.75,.80),25,4.5,(-.5,.6,.05))],off=[(0,.10,0)],offP=[(0,0,-.10)],rest=True); C0=C
    def upd(f):
        C0(f); PL.face(HL); h,(a0,a1,aw)=F_.at(f); hh=FL.samp(h,U,V); q0,q1=FL.samp(a0,U,V),FL.samp(a1,U,V); x0=xs(f); s=vss(x0+.05,x0-.02,U)*vss(.05,.075,hh); d=.012*(noise2(q0[...,0]*9,q0[...,1]*9,31,3)*aw+noise2(q1[...,0]*9,q1[...,1]*9,31,3)*(1-aw))+.006*n1; d=d*vss(.012,.07,hh)+.022*np.exp(-((U-x0-.09)/.07)**2)*vss(.05,.09,hh)*(1+.8*n1); z=(hh+d)*(1-s)+(FL.FULL-.004+.0008*n1)*s; z=np.where(hh<.004,-.03,z); hx,hy=FL.hose(f); R_=np.hypot(U-hx,V-hy); z=z+(.020*np.exp(-(R_/.13)**2)+.007*np.sin(R_*44-f*1.31)*np.exp(-R_*6.5))*(1-s)
        buf[...,2]=-.055+z; me.vertices.foreach_set('co',buf.ravel()); T_=me.attributes; c3=lambda q:np.concatenate([q,0*q[...,:1]],-1).astype(np.float32).ravel(); T_['a0'].data.foreach_set('vector',c3(q0)); T_['a1'].data.foreach_set('vector',c3(q1)); T_['aw'].data.foreach_set('value',np.full(nx*ny,aw,np.float32)); T_['sm'].data.foreach_set('value',s.astype(np.float32).ravel()); me.update()
        SE.location=(x0,.05*math.sin(2*math.pi*f/24),-.055+FL.FULL-.004)
        base_=float(FL.samp(h,np.array([hx]),np.array([hy]))[0])-.055; top=max(.52,base_+.44)+.015*math.sin(2*math.pi*f/48); HS.location=(hx-.03,hy+.01,top); HS.rotation_euler=(-.07+.03*math.sin(2*math.pi*f/48),.05,0); BO((Matrix.Translation(HS.location)@HS.rotation_euler.to_matrix().to_4x4())@Vector((0,0,hl_)))
        L_=top-base_+.03; zz=top+.05-L_*tt; y_=tt*L_; rr_=(.058-.013*np.sin(np.pi*np.minimum(1,tt*1.2))+.045*np.clip((tt-.80)/.20,0,1)**2)*(1+.26*noise2(np.cos(aa)*1.3+11,np.sin(aa)*1.3+y_*7-f*.75,4,4)+.10*noise2(np.cos(aa)*4+3,np.sin(aa)*4+y_*22-f*2.2,9,3)); xw=hx-.03*(1-tt)+rr_*np.cos(aa); yw=hy+.01*(1-tt)+rr_*np.sin(aa); so.data.vertices.foreach_set('co',np.stack([xw,yw,zz],-1).astype(np.float32).ravel()); vv=np.stack([aa*.06,y_-f*.105,0*aa],-1).astype(np.float32).ravel(); [so.data.attributes[a].data.foreach_set('vector',vv) for a in('a0','a1')]; so.data.attributes['aw'].data.foreach_set('value',np.ones(ns*nt,np.float32)); so.data.update()
        t=np.mod(bp[:,0]+f/12,1); a=bp[:,1]*6.283; v_=.25+.75*bp[:,2]; SP.set(np.stack([hx+np.cos(a)*(.07+v_*t*.55),hy+np.sin(a)*(.07+v_*t*.55),base_+.03+(.7+1.0*bp[:,3])*t*.48-4.9*(t*.48)**2],1),bp[:,:3]*6+t[:,None]*8,(.0016+.0065*bp[:,4]**4)*(t<.9))
        mi.set(np.stack([-4+8*dp[:,0]+.010*f,1.5+6*dp[:,1],.2+1.6*dp[:,2]],1),.9+1.4*dp[:,3]); [setattr(e,'rotation_euler',(0,0,a0_+.0007*f)) for (e,_,_),a0_ in zip(CR,(.35,2.5))]
    go(N,upd,{'pour':(87,{'wet':(.4,-.2,.08)})})
# ================================================================ MATERIALS
LAY=[('m87',(-1.35,1.05),.10,.92),('m100',(-.10,1.12),-.06,.80),('m77',(1.12,1.10),.10,.95),('m99',(2.10,.72),1.35,.62),('m83',(-1.92,.42),.25,.70),('m102',(-1.02,.44),-.14,.95),('m98',(-.18,.50),.10,1.15),('m89',(.62,.48),-.20,1.20),('m88',(1.42,.36),.50,.80),('m80',(-1.88,-.42),-.12,.62),('m86',(-1.32,-.10),0,1.10),('m101',(-.74,-.12),.3,1.0),('m79',(-.18,.06),.30,.95),('m72',(.32,.02),-.30,1.15),('m104',(.80,-.02),.4,1.45),('m97',(1.18,-.12),-.6,1.45),('m65',(1.66,-.22),.5,1.25),('m75',(.46,-.98),.08,.90),('m85',(-.42,-.50),.2,1.45),('m84',(-.02,-.52),0,1.6),('m74',(.96,-.55),.6,1.45),('m73',(-.86,-.58),0,1.5)]
if TALL: LAY=[(k,(x*.66,y*1.62+.15),a,s*.86) for k,(x,y),a,s in LAY]
def kit_():
    N=144; FAN=PL.store(); E_=[]
    for i,(k,(x,y),a,s) in enumerate(LAY):
        O,rad,_=S_.build(k); bpy.context.view_layer.update(); h=D.objects.new('E'+k,None); sc.collection.objects.link(h); [setattr(o,'parent',h) for o in O if o.parent is None]; E_.append((h,x,y,a,s,i,rad))
    du=Dust('Dust',88,dustmat('DustM','d9c1a4',.030)); dp=r.random((88,5)); q=np.random.default_rng(3).random((22,4))
    C=cams([(0,(-2.9,-2.3,.55),(-1.0,.5,.25),30,4,(-1.3,-.1,.1)),(50,(-.9,-3.1,1.35),(-.1,.25,.10),30,8,(0,-.2,.1)),(85,(.0,-2.75,2.75),(.0,.20,.0),31,11,(0,0,.1))],[(0,(-2.2,-3.6,.9),(-.9,.6,.3),28,4,(-1.0,.2,.1)),(50,(-.5,-3.9,2.6),(0,.4,.10),30,8,(0,.2,.1)),(85,(.0,-2.5,4.7),(.0,.42,.0),32,11,(0,.3,.1))],off=[(0,0,0),(60,.0,0)],offP=[(0,0,-.06)],rest=True); mo=Dust('Mote',150,dustmat('MoteM','fff0d8',.16)); mp=np.random.default_rng(8).random((150,5))
    def upd(f):
        C(f); L=[]; FAN.rotation_euler=(0,0,f/48*2*math.pi*.8); mo.set(np.stack([-3.5+7*mp[:,0]+.004*f*(mp[:,3]-.3),-2.5+6*mp[:,1]+.04*np.sin(f*.1309+mp[:,2]*6),.1+2.6*mp[:,2]+.03*np.cos(f*.1309+mp[:,0]*6)],1),.0016+.0036*mp[:,4]**2)
        for h,x,y,a,s,i,rad in E_:
            t0=2+i*2.55; k=cl((f-t0)/17); e=1-k; z=2.4*e**2*(1 if k<1 else 0); b=.030*math.sin(math.pi*cl((f-t0-17)/7))*(1-cl((f-t0-17)/7)); h.location=(x+.5*e**2*(q[i,0]-.5),y+.4*e**2*(q[i,1]-.5),z+b*rad); h.rotation_euler=(1.1*e**2*(q[i,2]-.5),1.1*e**2*(q[i,3]-.5),a+1.4*e**2*(q[i,0]-.5)); h.scale=(s,)*3 if k>0 else (0,0,0); L.append((x,y,cl((f-t0-16)/20),rad*s))
        P=np.zeros((88,3)); Kk=np.zeros(88)
        for j in range(88): x,y,u,rd=L[j%22]; an=dp[j,0]*6.28; P[j]=(x+math.cos(an)*rd*(.8+.6*u),y+math.sin(an)*rd*(.8+.6*u),.04+.14*u*dp[j,1]); Kk[j]=(.10+.40*u)*(0<u<1)*(1-u)**.7
        du.set(P,Kk)
    go(N,upd,{'kit':(95,{k:(x,y,.12) for k,(x,y),_,_ in LAY})})
COL=.20; CH=2.6
def forms(open_=False):
    """one column's formwork as movable parts, each: object, home matrix, direction it comes from, order"""
    ply=skin0('Ply','plywood',1.4,(.16,.42,.20),.35,1.6); parts=[]; w=COL; t=.018
    for k in range(4):
        M=R3('Z',k*math.pi/2); K=Kit(); K.box(-w-(t if k%2 else 0),w+(t if k%2 else 0),-w-t,-w,.02,CH); o=K.make(f'Ply{k}',ply,.0012); parts.append((o,M,Vector((0,-1.7,0)),k*.05))
        S=S_.timber(f'St{k}',[(-(CH-.06)/2,(CH-.06)/2,-.042,.042,-.042,.042)]*3,val=1.05,sat=.70)
        for j,o in enumerate(S): parts.append((o,M@TR((-.15,0,.15)[j]*(1),-w-t-.043,CH/2+.01)@R3('Y',math.pi/2),Vector((0,-2.1,.5)),.22+k*.04+j*.03))
        for j,z in enumerate((.35,.95,1.55,2.15)):
            for o in S_.timber(f'Wa{k}{j}',[(-.40,.40,-.045,.045,-.045,.045)],val=1.05,sat=.70): parts.append((o,M@TR(0,-w-t-.13,z+(.095 if k%2 else 0)),Vector((0,-2.4,0)),.42+k*.03+j*.03))
    return parts
def rods():
    yz=S_.castm('Yz',(.40,.27,.10),(.72,.55,.27),.88,.30,60,(.90,.76,.46)); rm=S_.wirem('RodM',(.20,.19,.18),(.42,.40,.37),.34,.25); R=S_.tierod(1.02).make('RodO',rm).data; K=Kit(); K.put(wingnut(.034),Matrix()); Wn=S_.cast('WnO',K,yz,.0013,2); dg=bpy.context.evaluated_depsgraph_get(); wm=D.meshes.new_from_object(Wn.evaluated_get(dg)); D.objects.remove(Wn); D.objects.remove(D.objects['RodO']); A=[]
    for k in(0,1):
        for j,z in enumerate((.35,.95,1.55,2.15)):
            for s in(-1,1): A.append((k,z+(.095 if not k else 0)*0+(.0 if k==0 else .095)*0+(.0),s))
    return R,wm,rm,yz,A
def props(red,n=((-1.35,.25,-.42),(1.25,.45,.5),(.15,1.5,0))): 
    O=[]
    for i,(x,y,a) in enumerate(n): 
        K=Kit(); p=Vector((x,y,.04)); q=Vector((x*.20,y*.20,1.95)); m=p.lerp(q,.58); K.bar(p,m,.030,16); K.bar(m,q,.0235,16); K.bar(p.lerp(q,.555),p.lerp(q,.60),.040,16); K.box(x-.08,x+.08,y-.08,y+.08,.0,.012); O.append(K.make(f'Rk{i}',red))
    return O
def shut():
    N=92; bm=barm('BA',.45); PL.rock(); PL.starters([(-3.4,4.2),(3.4,4.2),(6.6,4.2),(3.4,.0)],0.,bm,7,(1.6,2.6)); red=S_.redm(); P=forms(); R,wm,rm,yz,A=rods(); vb=[(dx,dy) for dx in(-.15,0,.15) for dy in(-.15,0,.15) if dx or dy]; vm=rebar(3.3,.0085,10,True); [inst(vm,bm,(x,y,1.65),(0,math.pi/2,0)) for x,y in vb]; K=Kit(); q=[(-.165,-.165),(.165,-.165),(.165,.165),(-.165,.165)]; [K.bar((*a,z),(*b,z),.0045,8) for z in np.arange(.10,3.2,.15) for a,b in zip(q,q[1:]+q[:1])]; K.make('Sti',bm)
    RD=[]; w=COL+.018+.13+.045
    for k in(0,1):
        for j,z in enumerate((.35,.95,1.55,2.15)):
            for s in(-1,1): M=R3('Z',k*math.pi/2)@TR(s*.33,0,z+(.095 if k else 0)); o=inst(R,rm,name='Rd'); N1=inst(wm,yz,name='Wn'); N2=inst(wm,yz,name='Wn'); RD.append((o,N1,N2,M,k*.10+j*.035+(s>0)*.02))
    PR=props(red); st=S_.timber('Pil',[(-.9,.9,i*.105,.095+i*.105,j*.10,.095+j*.10) for i in range(5) for j in range(3-(i>3))],val=1.05,sat=.7); [setattr(o,'location',(o.location.x-2.3,o.location.y+1.7,o.location.z)) for o in st]; ny=S_.m88()[0]; bpy.context.view_layer.update(); [setattr(o,'matrix_world',TR(1.9,1.6,0)@R3('Z',.6)@o.matrix_world) for o in ny if o.parent is None]
    C=cams([(0,(-2.0,-2.9,1.0),(0,0,1.25),30,4,(0,-.2,1.2)),(50,(-1.35,-3.2,1.35),(0,0,1.35),31,5,(0,-.4,1.3)),(91,(-.95,-1.75,1.50),(-.02,-.25,1.28),36,3.5,(-.30,-.42,1.4))],[(0,(-1.7,-4.4,1.1),(0,0,1.45),28,4,(0,-.2,1.2)),(50,(-1.1,-4.7,1.45),(0,0,1.5),29,5,(0,-.4,1.3)),(91,(-.80,-2.5,1.65),(-.02,-.25,1.38),32,3.5,(-.30,-.42,1.4))],off=[(0,.12,0)],offP=[(0,0,-.10)])
    def upd(f):
        C(f); u=f/64
        for o,M,d,t0 in P: k=1-cl((u-t0)/.26); e=k**2.6; q=M.to_3x3()@d; o.matrix_world=Matrix.Translation(q*e)@M@R3('X',.5*e); o.hide_render=u<t0-.001 and t0>0
        for o,a,b,M,t0 in RD:
            k=1-cl((f/64-.66-t0)/.22); e=k**2; y=-1.6*e; o.matrix_world=M@TR(0,y,0)@R3('Z',math.pi/2); o.hide_render=k>=1; q=cl((f/64-.84-t0)/.26); ex=(1-q)**1.5
            for nt,sg in((a,-1),(b,1)): nt.hide_render=q<=0; nt.matrix_world=M@TR(0,sg*(w+.012+.26*ex),0)@R3('X',(math.pi/2 if sg<0 else -math.pi/2))@R3('Z',14*ex+t0*9)
        for i,o in enumerate(PR): k=1-cl((f-30-9*i)/22); o.location=(0,0,2.4*k**2.4); o.rotation_euler=(0,0,.35*k); o.hide_render=k>=1
    go(N,upd,{'shut':(91,{'nut':(-.33,-w-.02,1.55),'ply':(-.1,-.22,2.4),'wood':(.15,-.36,1.2)})})
def clampset():
    pass
def clamp():
    N=44; dawn(.58,150,5.6,far=False); slab(-1.4,6,-4,6); w=0.; ply=skin0('Ply','plywood',1.4,(.16,.42,.20),.35,1.6); box('Pl',-1.2,1.2,.135,.153,-1.4,1.2,ply,.0012); R=S_.tierod(.60); rm=S_.wirem('RodM',(.20,.19,.18),(.44,.42,.39),.32,.35); o=R.make('Rod',rm); o.rotation_euler=(0,0,math.pi/2); o.location=(0,.12,0); yz=S_.castm('Yz',(.40,.27,.10),(.72,.55,.27),.88,.28,60,(.92,.78,.48)); K=Kit(); K.put(wingnut(.034),Matrix()); W=S_.cast('Wn',K,yz,.0007 if not LQ else .0009,2); W.data.transform(Matrix())
    T1=S_.timber('Wal',[(-.9,.9,-.045,.045,-.045,.045)]*2,val=1.0,sat=.55); S2=S_.timber('Std',[(-1.1,1.1,-.045,.045,-.045,.045)]*5,val=1.0,sat=.70,seed=4); [setattr(o,'matrix_world',TR(-.50+.25*i,.09,0)@R3('Y',math.pi/2)) for i,o in enumerate(S2)]
    k=420; cp=r.random((k,6)); cr=Swarm('Chip',[stone_mesh(60+i,2,.3,7) for i in range(3)],stone_mat('ChM',(.24,.17,.09),(.62,.46,.28),0,.9,0.),k,1); du=Dust('Dust',40,dustmat('DustM','e0c69c',.05)); dp=r.random((40,5))
    C=cams([(0,(-.215,-.40,.125),(.0,.0,.0),55,6.3,(0,-.128,.0)),(43,(-.180,-.345,.105),(0,.0,.0),56,5.0,(0,-.066,.0))],[(0,(-.20,-.52,.17),(0,.0,.0),48,6.3,(0,-.128,.0)),(43,(-.17,-.46,.15),(0,.0,.0),49,5.0,(0,-.066,.0))],off=[(0,.21,0)],offP=[(0,0,-.13)])
    def upd(f):
        C(f); p=cl(f/34); q=p**1.45; gap=.060*(1-ss(0,.80,p)); sq=.004*ss(.70,1.,p); y=-.046-gap+sq; W.matrix_world=TR(0,y-.004,0)@R3('X',math.pi/2)@R3('Z',-q*2*math.pi*2.35-.35); [setattr(o,'location',(0,.0+sq*.7,s*.058)) for o,s in zip(T1,(-1,1))]
        g_=max(0,(f-26)/25); kk=np.maximum(0,g_-.35*cp[:,0]); a=cp[:,1]*6.283; cr.set(np.stack([np.cos(a)*(.032+.10*kk*cp[:,2]),-.048-.22*kk*cp[:,3],np.sin(a)*(.032+.04*kk)-3.2*kk*kk],1),cp[:,:3]*6+kk[:,None]*9,(.0004+.0019*cp[:,4]**3)*(kk>0)); aa=np.clip(g_*1.6-.3*dp[:,0],0,1); an=dp[:,1]*6.283; du.set(np.stack([np.cos(an)*(.03+.06*aa),-.055-.10*aa*dp[:,2],np.sin(an)*(.03+.04*aa)-.03*aa],1),(.012+.06*aa)*(aa>0)*(1-aa)**.6)
    go(N,upd,{'clamp':(43,{'nut':(0,-.08,.05)})})
def strip():
    N=92; PL.rock(); PL.starters([(-3.4,4.2),(3.4,4.2),(6.6,4.2),(3.4,.0)],0.,barm('BA',.45),7,(1.6,2.6)); P=forms(); red=S_.redm(); PR=props(red); g=G('Fair'); Pp=g.n('NewGeometry').outputs['Position']; x,y,z=g.xyz(Pp); u=g.add(x,y); v=tmap(g,Pp,1/1.5); c=gain(g,hs(g,tx(g,'brushed_concrete','Diffuse',v),.35),(1.55,1.55,1.60)); c=hs(g,c,1.,g.rng(g.noise(1.4,6,.65,v=Pp),.3,.7,.80,1.12,False)); wt=g.t.nodes.new('ShaderNodeValue'); wt.name='WT'; dm=g.mul(g.rng(g.noise(1.1,6,.7,v=Pp,st=(1,1,.35)),.40,.60),wt.outputs[0]); c=g.mix(dm,c,gain(g,c,.52)); ln=g.mx(g.at(z,1.30,.004),g.at(z,2.0,.0)); bh=g.rng(g.vor(46,v=Pp),.10,.05); bi=g.rng(g.xyz(g.vor(46,v=Pp,out=1))[0],.80,.84); c=g.mix(g.mul(g.mul(bh,bi),.75),c,(.05,.05,.048)); gr=g.noise(30,4,.6,v=Pp,st=(1,1,.05)); g.bsdf(c,0.,g.sub(.82,g.mul(dm,.45)),g.bump(g.add(g.mul(gr,.10),g.add(g.mul(g.mul(bh,bi),-1.),g.mul(ln,.5))),.0014,1.),spec=.45)
    col=box('Col',-COL,COL,-COL,COL,0,CH,g.m,.012); bm=barm('BA',.45); vb=[(dx,dy) for dx in(-.15,0,.15) for dy in(-.15,0,.15) if dx or dy]; vm=rebar(1.1,.0085,10,True); [inst(vm,bm,(x,y,CH+.45),(0,math.pi/2,0)) for x,y in vb]; R,wm,rm,yz,A=rods(); RD=[]
    for k in(0,1):
        for j,zz in enumerate((.35,.95,1.55,2.15)):
            for s in(-1,1): M=R3('Z',k*math.pi/2)@TR(s*.33,0,zz+(.095 if k else 0)); o=inst(R,rm,name='Rd'); n1=inst(wm,yz,name='Wn'); n2=inst(wm,yz,name='Wn'); RD.append((o,n1,n2,M,k*.05+j*.03+(s>0)*.02))
    w=COL+.018+.13+.045; du=Dust('Dust',90,dustmat('DustM','d9ccba',.045)); dp=r.random((90,5)); ry=r.random((60,4)); D.materials['Fair'].node_tree.nodes['WT']
    wn_=wt
    C=cams([(0,(-.95,-1.75,1.50),(-.02,-.25,1.28),36,3.5,(-.30,-.42,1.4)),(40,(-1.45,-3.0,1.35),(0,0,1.35),31,5,(0,-.4,1.3)),(91,(-1.15,-3.3,.85),(0,0,1.45),29,5,(0,-.2,1.3))],[(0,(-.80,-2.5,1.65),(-.02,-.25,1.38),32,3.5,(-.30,-.42,1.4)),(40,(-1.2,-4.4,1.45),(0,0,1.5),29,5,(0,-.4,1.3)),(91,(-.9,-4.7,1.0),(0,0,1.65),27,5,(0,-.2,1.3))],off=[(0,.12,0)],offP=[(0,0,-.10)])
    def upd(f):
        C(f); D.materials['Fair'].node_tree.nodes['WT'].outputs[0].default_value=1-.75*ss(45,91,f)
        for o,a,b,M,t0 in RD:
            q=cl((f/40-t0)/.22)
            for nt,sg in((a,-1),(b,1)): dy=.30*q**1.6; fall=max(0,(f/40-t0-.20))*40/25; nt.matrix_world=M@TR(0,sg*(w+.012+dy+.25*fall),-4.9*fall*fall)@R3('X',(math.pi/2 if sg<0 else -math.pi/2))@R3('Z',-12*q+t0*9); nt.hide_render=(M.translation.z-4.9*fall*fall)<.02
            k=cl((f/40-t0-.20)/.25); o.matrix_world=M@TR(0,-2.2*k**2,-.3*k**3)@R3('Z',math.pi/2); o.hide_render=k>=1
        for o,M,d,t0 in P: k=cl((f-34-26*(.85-t0))/30); e=k**2.1; tilt=.55*k; q=M.to_3x3()@Vector((0,-1,0)); o.matrix_world=Matrix.Translation(q*2.6*e+Vector((0,0,-.0-2.0*max(0,k-.45)**2)))@M@R3('X',.35*e); o.hide_render=k>=1
        for i,o in enumerate(PR): k=cl((f-26-4*i)/22); o.location=(-.9*k*(1 if i==0 else -1),.8*k,3.2*k**2); o.hide_render=k>=1
        a=np.clip((f-44)/40-.3*dp[:,0],0,1); an=dp[:,1]*6.283; du.set(np.stack([np.cos(an)*(.3+.9*a),np.sin(an)*(.3+.9*a),dp[:,2]*2.4*(1-.5*a)],1),(.12+.6*a)*(a>0)*(1-a)**.7)
    go(N,upd,{'strip':(91,{'col':(0,-.2,1.9)})})
# ================================================================ CEMENT: the other cast pieces
def cast():
    N=100; dawn(.66,150,5.4,(-.80,-.50,.34)); import yardkit as Y
    g=G('Asph'); P=g.n('NewGeometry').outputs['Position']; v=tmap(g,P,1/2.6); c=gain(g,hs(g,tx(g,'asphalt_02','Diffuse',v,False),.5),(1.5,1.42,1.32)); c=hs(g,c,1.,g.rng(g.noise(.5,6,.62,v=P),.3,.7,.8,1.15,False)); x,y,z=g.xyz(P); q=g.add(x,0.); ln=g.mul(g.mul(g.line(g.sub(x,1.25),2.5,.10),g.rng(y,.9,.89)),g.rng(y,-4.2,-4.19)); c=g.mix(g.mul(ln,g.rng(g.noise(14,6,.7,v=P),.30,.44)),c,(.70,.69,.66)); g.bsdf(c,0.,.9,g.bump(g.xyz(tx(g,'asphalt_02','Displacement',v,False))[0],.010,.9),spec=.3); floor('Lot',-30,30,-14,1.45,g.m,0.); g=G('PavW'); P=g.n('NewGeometry').outputs['Position']; v=tmap(g,P,1/1.7); c=gain(g,hs(g,tx(g,'interlocking_concrete_pavers','Diffuse',v,False),.35),(1.5,1.4,1.26)); g.bsdf(hs(g,c,1.,g.rng(g.noise(.5,6,.62,v=P),.3,.7,.8,1.1,False)),0.,.88,g.bump(g.xyz(tx(g,'interlocking_concrete_pavers','Displacement',v,False))[0],.012),spec=.35); floor('Walk',-30,30,1.55,30,g.m,.15)
    g=G('BedM'); P=g.n('NewGeometry').outputs['Position']; g.bsdf(g.mix(g.rng(g.noise(9,6,.7,v=P),.3,.7),(.125,.10,.078),(.27,.222,.172)),0.,.96,g.bump(g.noise(60,6,.75,v=P),.006),spec=.2)      # the trench the kerb is laid in: earth below, a cut edge on both sides
    box('BedB',-30,30,1.20,1.90,-.40,-.045,g.m,.001); box('BedW',-30,30,1.60,2.4,-.40,.146,g.m,.001); box('BedA',-30,30,.9,1.405,-.40,-.006,g.m,.001)
    from turn_parts import prism,smooth
    cm=smooth('CurbM',(.30,.295,.285),(.46,.45,.435)); cq=[(-.075,0),(.075,0),(.075,.30),(-.02,.30),(-.075,.235)]; cu=prism('Curb',cq,.994,cm,.007); me=cu.data; D.objects.remove(cu); n=22; X=-9.5+np.arange(n)*1.0; CU=Swarm('Cu',[me],cm,n,1); rn=r.normal(0,1,(n,6))
    wm=smooth('StopM',(.34,.34,.33),(.50,.495,.48)); st=[prism(f'Stop{i}',[(-.10,0),(.10,0),(.10,.065),(.055,.125),(-.055,.125),(-.10,.065)],1.65,wm,.008) for i in range(4)]
    for o in st: [setattr(cyl('Hl',(x,0,.1243),.014,.002,'Z',mat('HoleM','121212',.95),24),'parent',o) for x in(-.55,.55)]
    # a small wall with a doorway waiting for its lintel
    ROW=.2115; cem=concrete('Cem','cement'); P=[]; wy=3.1; x0=1.2
    for k in range(12):
        for i in range(-8,9):
            x=x0+i*.41+(k%2)*.205
            if abs(x-x0)>2.6: continue
            if k<10 and abs(x-x0)<.62: continue
            if k==10 and abs(x-x0)<.99: continue
            if k==11 and abs(x-x0)<1.3: continue
            P.append((x,wy,.15+.112+k*ROW))
    s=Swarm('Wl',[block_mesh('3')],cem,len(P),1); P=np.array(P); a=np.zeros((len(P),3)); a[:,2]=np.pi*(r.random(len(P))<.5); s.set(P,a,np.ones(len(P))); K=Kit(); [K.box(x-.205,x+.205,wy-.092,wy+.092,z-.108,z-.098) for x,y,z in P]; [K.box(x+.2,x+.21,wy-.088,wy+.088,z-.1,z+.1) for x,y,z in P]; K.make('Mo',mat('MoM','8b867c',.95),smooth=False)
    lm=smooth('LinM',(.40,.39,.375),(.60,.585,.56)); li=prism('Lin',[(-.10,0),(.10,0),(.10,.20),(-.10,.20)],1.86,lm,.006); lz=.15+10*ROW+.008; sl=S_.castm('Slg',(.35,.21,.03),(.60,.38,.07),0,.7,40); SL=[]
    for x in(-.6,.6): o,_=tube('Sl',[(x,.105,.0),(x,-.105,.0),(x,-.105,.205),(x*.2,0,1.8),(x,.105,.205),(x,.105,0)],.007,sl); o.parent=li; SL.append(o)
    dmk=Y.stack_mesh('Stk','3',2,.25,3); inst(dmk,concrete('Vol','volcanic'),(5.2,3.6,.27),(0,0,.2)); box('Pal',4.6,5.8,3.0,4.2,.15,.265,deck('PalW',.9,'c4b6a4',1.,.72,.5))
    from turn_parts import damok
    dm=damok(concrete('DmM','volcanic')); dme=dm.data; D.objects.remove(dm); nd=60; DM=Swarm('Dm',[dme],concrete('DmM2','volcanic'),nd,2); dpz=np.array([(-1.9-.402*(i%5),3.4+.11*((i//5)%4),.15+.102+.203*(i//20)) for i in range(nd)]); DM.set(dpz,np.stack([0*dpz[:,0],0*dpz[:,0],r.normal(0,.01,nd)],1),np.ones(nd))
    palm_=None; du=Dust('Dust',80,dustmat('DustM','d9c1a4',.05)); dp=r.random((80,5)); ct=lambda i:2+i*2.0; so=(30,37,44,51); ld=88; import heritage as HH
    try: HH.palm(Matrix.Translation((-5.6,5.2,.1)),6.4,3); HH.palm(Matrix.Translation((7.6,6.2,.1)),7.0,5)
    except Exception as e: print('palm',e)
    C=cams([(0,(-7.6,-.55,.62),(-2.0,1.55,.10),32,3.2,(-5.0,1.5,.15)),(44,(-3.6,-2.6,.95),(.8,1.2,.30),30,4,(-.5,.2,.1)),(99,(-1.35,-3.35,1.55),(1.05,2.2,1.05),31,5,(1.2,2.6,1.8))],[(0,(-6.8,-1.4,.9),(-2.4,1.55,.20),28,3.2,(-5.0,1.5,.15)),(44,(-2.6,-4.2,1.3),(.6,1.2,.55),28,4,(-.5,.2,.1)),(99,(.1,-5.4,1.9),(1.1,2.2,1.25),28,5,(1.2,2.6,1.8))],off=[(0,.04,0),(60,.12,0)],offP=[(0,0,-.04),(60,0,-.10)])
    def upd(f):
        C(f); t=np.array([cl((f-ct(i))/14) for i in range(n)]); e=(1-t)**2; b=.012*np.sin(np.pi*np.clip((f-np.array([ct(i) for i in range(n)])-14)/5,0,1)); CU.set(np.stack([X,1.50-.5*e*rn[:,0]*.4,-.13+1.5*e+b],1),np.stack([.6*e*rn[:,1],.5*e*rn[:,2],.5*e*rn[:,3]],1),(t>0)*1.)
        for i,o in enumerate(st): k=cl((f-so[i])/15); e_=(1-k)**2; o.location=(-3.75+2.5*i+.0,.35,1.6*e_+.02*math.sin(math.pi*cl((f-so[i]-15)/6))); o.rotation_euler=(.5*e_,.3*e_*(-1)**i,.4*e_); [setattr(q,'hide_render',k<=0) for q in(o,*o.children)]
        k=eio(48,ld,f); li.location=(x0,wy,lz+2.0*(1-k)); li.rotation_euler=(0,.03*math.sin(f*.1)*(1-k),.25*(1-k)); 
        P=np.zeros((80,3)); Kk=np.zeros(80)
        for j in range(80):
            i=j%26; (px,py,pz,tt)=(X[i],1.45,.05,ct(i)+13) if i<22 else (-3.75+2.5*(i-22),.35,.05,so[i-22]+14); u=cl((f-tt)/18); an=dp[j,0]*6.283; P[j]=(px+math.cos(an)*(.3+.5*u),py+math.sin(an)*(.15+.35*u),pz+.25*u*dp[j,1]); Kk[j]=(.12+.45*u)*(0<u<1)*(1-u)**.7
        du.set(P,Kk)
    go(N,upd,{'cast':(99,{'lintel':(x0,wy-.1,lz+.1),'curb':(-1.5,1.42,.17),'stop':(1.25,.35,.12),'damok':(-2.7,3.35,.62)})})
f_={'bars':bars,'tie':tie,'cage':cage,'pour':pour,'kit':kit_,'shut':shut,'clamp':clamp,'strip':strip,'cast':cast}.get(SHOT); f_ and f_()
# ================================================================ the city in cast concrete: where the pieces went
def relief():
    N=96; q=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'relief.npz'))['h'][::-1]; ny,nx=q.shape; from_=lambda a:np.apply_along_axis(lambda v:np.convolve(np.pad(v,2,mode='edge'),[.1,.2,.4,.2,.1],'valid'),1,np.apply_along_axis(lambda v:np.convolve(np.pad(v,2,mode='edge'),[.1,.2,.4,.2,.1],'valid'),0,a)); h=from_(q); lo=np.percentile(h,4); h=np.clip(h-lo,-20,None); W=2.6; Hh=W*ny/nx; SC=W/27000*2.6; Z=h*SC
    heaven('studio_small_08' if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)),'studio_small_08.hdr')) else 'klippad_sunrise_2',150,.10,.3); sun_from((-.80,.10,.34),4.2,'ffd9ae',2.0)
    g=G('ReliefM'); P=g.n('NewGeometry').outputs['Position']; n=g.noise(9,6,.62,v=P); f=g.noise(420,4,.65,v=P); v1=g.vor(150,v=P); vi=g.xyz(g.vor(150,v=P,out=1))[0]; pit=g.mul(g.rng(v1,.26,.12),g.rng(vi,.86,.90)); x,y,z=g.xyz(P); c=g.mix(n,(.150,.148,.140),(.245,.240,.228)); c=g.mix(g.rng(z,.0,.10),c,(.36,.35,.33)); c=hs(g,c,1.,g.rng(f,.3,.7,.86,1.12,False)); c=g.mix(g.mul(pit,.8),c,(.04,.04,.038)); g.bsdf(c,0.,.86,g.bump(g.add(g.mul(f,.35),g.mul(pit,-1.)),.0012,1.),spec=.35); m=g.m
    X,Y_=np.meshgrid(np.linspace(-W/2,W/2,nx),np.linspace(-Hh/2,Hh/2,ny))
    for u,v,rd in((.4232,.7209,.115),(.5129,.4341,.075),(.6799,.5843,.075),(.8619,.7259,.075)): px,py=-W/2+u*W,Hh/2-v*Hh; dd=np.hypot(X-px,Y_-py); z0=float(np.median(Z[dd<rd])); k=1-vss(rd,rd*2.1,dd); Z=Z*(1-k)+z0*k
    st=2 if LQ else 1; Xs,Ys,Zs=X[::st,::st],Y_[::st,::st],Z[::st,::st]; ridge_=np.stack([Xs,Ys,Zs],-1); a,b=Xs.shape; F=np.arange(a*b).reshape(a,b); F=np.stack([F[:-1,:-1],F[:-1,1:],F[1:,1:],F[1:,:-1]],-1).reshape(-1,4); me=D.meshes.new('Rel'); me.from_pydata(ridge_.reshape(-1,3).tolist(),[],F.tolist()); me.shade_smooth(); ob('Rel',me,m)
    lo_=float(Zs.min()); K=Kit()
    for edge in(ridge_[0],ridge_[-1][::-1],ridge_[:,0][::-1],ridge_[:,-1]): k=len(edge); V=[tuple(p) for p in edge]+[(p[0],p[1],lo_-.16) for p in edge]; K.add(V,[(i,i+k,i+k+1,i+1) for i in range(k-1)])
    K.make('Skirt',m,smooth=False)
    box('Tab',-22,22,-8,26,lo_-.40,lo_-.16,skin0('Tb','brushed_concrete',2.2,(.20,.205,.20),.35,1.),.01)
    P_=lambda u,v:(-W/2+u*W,Hh/2-v*Hh); zz=lambda x,y:float(Z[min(ny-1,max(0,int((y+Hh/2)/Hh*(ny-1)))),min(nx-1,max(0,int((x+W/2)/W*(nx-1))))])
    A=P_(.4232,.7209); S={'a':P_(.5129,.4341),'b':P_(.6799,.5843),'c':P_(.8619,.7259)}; T0={'a':20,'b':38,'c':56}
    def line(p,q,b,n=70): u=np.linspace(0,1,n); m_=((p[0]+q[0])/2-(q[1]-p[1])*b,(p[1]+q[1])/2+(q[0]-p[0])*b); x=(1-u)**2*p[0]+2*u*(1-u)*m_[0]+u*u*q[0]; y=(1-u)**2*p[1]+2*u*(1-u)*m_[1]+u*u*q[1]; w=np.maximum(np.array([zz(i,j) for i,j in zip(x,y)]),0); w=np.convolve(np.pad(w,4,mode='edge'),np.ones(9)/9,'valid'); w=np.maximum(w,np.array([zz(i,j) for i,j in zip(x,y)])); return [(i,j,k+.007) for i,j,k in zip(x,y,w)]
    def glow_(nm,col): g=G(nm); e=g.t.nodes.new('ShaderNodeEmission'); e.name='E'; e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=0; g.t.links.new(e.outputs[0],next(n for n in g.t.nodes if n.type=='OUTPUT_MATERIAL').inputs[0]); return g.m,e
    ga,gold=(.05,.95,.62),(1.,.60,.20); LN={}
    for k,b in zip('abc',(-.10,.06,.13)): gm,e=glow_('Ln'+k,ga); pts=line(A,S[k],b); o,_=tube('L'+k,pts,.0042,gm); L_=D.lights.new('Li'+k,'POINT'); L_.color=gold; L_.shadow_soft_size=.02; l=D.objects.new('Li'+k,L_); sc.collection.objects.link(l); x,y=S[k]; l.location=(x,y,zz(x,y)+.10); rm,re=glow_('Rg'+k,gold); r_=lathe('Rg'+k,[(.050,-.004),(.050,.006),(.058,.006),(.058,-.004)],(x,y,zz(x,y)+.004),rm,96); LN[k]=(o,e,L_,re,r_,pts)
    bk=inst(block_mesh('3'),concrete('Vol','cement'),(0,0,0),name='Bk'); bk.scale=(.30,)*3; bk.location=(A[0],A[1],zz(*A)+.032); bk.rotation_euler=(0,0,.45); gm,e0=glow_('Rg0',ga); lathe('Rg0',[(.088,-.004),(.088,.005),(.094,.005),(.094,-.004)],(A[0],A[1],zz(*A)+.003),gm,96); e0.inputs[1].default_value=5
    hs_=Swarm('Run',[bk.data],bk.data.materials[0] if bk.data.materials else concrete('V2','cement'),3,9)
    C=cams([(0,(-.55,-1.55,.62),(A[0]+.05,A[1]+.03,.02),42,3.2,(A[0],A[1],.03)),(46,(.10,-1.65,.95),(.22,.02,.02),34,4,(.3,0,.03)),(95,(.42,-1.95,1.30),(.33,.02,-.02),32,5,(.4,0,.03))],[(0,(-.50,-1.9,.85),(A[0]+.05,A[1]+.03,.02),36,3.2,(A[0],A[1],.03)),(46,(.18,-2.4,1.7),(.25,.02,.02),32,4,(.3,0,.03)),(95,(.36,-2.7,2.5),(.33,.05,-.02),33,5,(.4,0,.03))],off=[(0,.08,0)],offP=[(0,0,-.08)])
    def upd(f):
        C(f); R_=[];Q=[];Sx=[]
        for k in 'abc':
            o,e,L_,re,r_,pts=LN[k]; u=eio(T0[k]-14,T0[k]+10,f); o.data.bevel_factor_end=max(.0001,u); e.inputs[1].default_value=6.5*(u>0); w=ss(T0[k]+7,T0[k]+18,f); L_.energy=1.5*w; re.inputs[1].default_value=9*w; s_=.35+.65*w; r_.scale=(s_ if w>0 else 0,)*2+(1,); i=min(len(pts)-1,int(u*(len(pts)-1))); p=pts[i]; j=pts[min(len(pts)-1,i+2)]; i0=pts[max(0,i-2)]; Q.append((p[0],p[1],p[2]+.012)); R_.append((0,0,math.atan2(j[1]-i0[1],j[0]-i0[0]))); Sx.append(.10*(u>0))
        hs_.set(np.array(Q),np.array(R_),np.array(Sx))
    go(N,upd,{'relief':(95,{'plant':(A[0],A[1],.10),**{n:(*S[k],zz(*S[k])+.06) for n,k in(('one','a'),('two','b'),('three','c'))}})})
if SHOT=='relief': relief()
