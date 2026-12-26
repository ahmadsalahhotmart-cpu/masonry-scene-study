# rewind (intro): out of the wall, the finished building at night comes apart floor by floor and spins back to dust. wall / lay: our block finds its place on site.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from base import *
import yardkit as Y
def rewind():
    N=170; SK=heaven('kiara_1_dawn',55); S=sun_from((.7,.9,.3),0,'ffc48c',.8)
    hz=(tuple(lin('5b6684')[:3]),2600,.30); rm=crag('Rock',26,tint=(.74,.69,.64),sat=.40,haze=hz); HZ=next(n for n in rm.node_tree.nodes if n.type=='EMISSION')
    h0=lambda x,y:vss(60,330,np.hypot(x,y))*(rugged(x,y,8,.0042)*62); ridge('Near',-440,440,-440,440,300,300,lambda u,v:h0(u,v)-.15,rm); range_('Hills',15,13000,320,rm,-1500,1500,-1500,1500,760,760,(.28,.22),shape=lambda x,y:vss(380,800,np.hypot(x,y)),z=-1)
    T=Y.daytown(2600,4,40,430,h0,lambda x,y:np.hypot(x+13,y+27)<27,lit=1.); H=Y.house(3,1.5); gd=soil('Site','dry_ground_rocks',2.2,(.92,.86,.80),.05,.6); ridge('SiteG',-26,26,-26,26,160,160,lambda u,v:-.09+.10*noise2(u*.35,v*.35,2)*vss(7,12,np.hypot(u,v))+.0*u,gd)
    wl=[point(f'WL{i}',(math.cos(i*2.1)*11,math.sin(i*2.1)*11-3,5.5),0,'ffd6a0',.3) for i in range(3)]; ky=area('Moon',(-16,-20,22),(0,0,6),9000,'9db8ff',9); co=[point(f'Core{i}',(3.2*(i-.5),0,2.0+3.2*k),0,'ffad5c',.5) for i in(0,1) for k in range(4)]; pk=point('PileK',(-2.2,.9,1.7),0,'ffcf98',.35); pr=point('PileR',(1.8,1.8,1.3),0,'9fc0ff',.35)
    n=4000 if LQ else 14000; dp=np.random.default_rng(3).random((n,6)); gr=Swarm('Grain',[stone_mesh(70+i,2,.3,7) for i in range(4)],stone_mat('GrM',(.16,.15,.14),(.42,.38,.33),0,.85,.2),n,2); du=Dust('Dust',44,dustmat('DustM','c9ab86',.13)); pp=np.random.default_rng(6).random((44,5))
    fx=(-6.57+3.285*1+.40+.205,-4.93)      # the camera leaves from a wall next to a window on the second floor
    x0,z0=4.93,4.62
    C=cams([(0,(x0,-5.75,z0),(x0,-4.9,z0),30,2.8,(x0,-5.05,z0)),(26,(x0-1.6,-9.0,z0+.3),(x0-.9,-4.9,z0),28,4),(66,(-13.0,-27.0,9.0),(0,0,7.0),30,8),(112,(-13.5,-18.5,6.4),(0,0,4.6),30,5.6),(150,(-4.2,-7.4,1.5),(0,0,.7),32,4),(169,(-.4,-1.55,.42),(0,.2,.16),36,2.8,(0,-.3,.1))],
           [(0,(x0,-5.75,z0),(x0,-4.9,z0),30,2.8,(x0,-5.05,z0)),(26,(x0-1.6,-10.5,z0+.3),(x0-1.0,-4.9,z0+.3),28,4),(66,(-11.0,-27.5,8.6),(0,0,7.0),30,8),(112,(-11.5,-20.5,6.4),(0,0,5.2),30,5.6),(150,(-4.0,-8.8,1.8),(0,0,1.2),32,4),(169,(-.4,-1.75,.46),(0,.2,.20),34,2.8,(0,-.3,.1))],off=[(0,0,0)],offP=[(0,0,0)],clip=(.03,3000))
    def upd(f):
        t=f/25; C(f); u=ss(44,140,f); d=math.sin(math.pi*cl((f-55)/95))**1.2; SK.set(.16+.85*d,.17+.85*d,tuple(v3((.50,.68,1.10),(1,1,1),d))); S.data.energy=8*d; S.rotation_quaternion=Vector((math.cos(1.9-1.6*cl((f-55)/95)),.8,.12+.55*d)).to_track_quat('Z','Y'); HZ.inputs[1].default_value=.10+.42*d; ky.data.energy=9000*(1-.7*d)*(1-.7*ss(140,169,f)); [setattr(l.data,'energy',520*ss(34,62,f)*(1-ss(66+(3-i%4)*17,84+(3-i%4)*17,f))) for i,l in enumerate(co)]; pk.data.energy=260*ss(132,160,f); pr.data.energy=120*ss(132,160,f); T.lit.outputs[0].default_value=1.1*(1-.85*d)
        skin=lerp(18.5,-6,ss(20,78,f)); b=lerp(1.0,-.42,ss(52,146,f)); H.set(b,t,skin=skin if f>1 else 18.5,frame=lerp(15,-1.5,ss(70,142,f)))
        q=np.clip((t*25-60-60*dp[:,0])/46,0,1); r=(7.5*(1-q)**1.3+.9*dp[:,1])*(1+.0*q); a=dp[:,2]*6.28+q*5; r=np.where(q>=1,1.35*np.sqrt(dp[:,1]),r); z=np.where(q>=1,np.maximum(.0,.30-.23*r)+.02*dp[:,3],(.3+6.5*dp[:,3])*np.sin(np.pi*np.minimum(1,q*.96+.02))**.8*(1-q*.6)); gr.set(np.stack([r*np.cos(a),r*np.sin(a),z],1),dp[:,:3]*6+q[:,None]*12,(.006+.016*dp[:,4]**3)*(q>0)*(1+.8*(f>150)*0))
        v=ss(66,150,f)*(1-.55*ss(156,169,f)); aa=np.mod(pp[:,0]+t*.12,1); R=(1.2+7.5*pp[:,1])*(1-.45*ss(110,169,f)); th=pp[:,2]*6.28+t*.9; du.set(np.stack([R*np.cos(th),R*np.sin(th),.4+4.5*aa*pp[:,3]*(1-.6*ss(120,169,f))],1),(.9+1.7*pp[:,4])*v*(1-.75*ss(136,150,f)))
    go(N,upd)
def site(): 
    heaven('klippad_sunrise_2',150,.62,.75); S=sun_from((-.74,-.58,.44),5.6,'ffd3a2',.7); hz=(tuple(lin('c9a88c')[:3]),3800,.55); rm=crag('Rock',26,tint=(.74,.69,.64),sat=.40,haze=hz)
    h0=lambda x,y:vss(60,330,np.hypot(x,y))*(rugged(x,y,8,.006)*85)-16; ridge('Near',-440,440,20,440,300,200,lambda u,v:h0(u,v)-.2,rm); range_('Hills',15,13000,340,rm,-1300,1300,330,2100,700,600,(.28,.22),shape=lambda x,y:vss(330,800,np.hypot(x,y)),z=-6); Y.daytown(2600,4,48,420,h0,lambda x,y:y<30)
    fr=paintw('Fr','brushed_concrete',1.6,(1.85,1.95,2.2),.006); box('Slab',-4.2,4.2,-6,3.4,-.25,0,soil('SlabM','brushed_concrete',2.4,(1.5,1.55,1.75),.012,.6),.01); [box(f'Col{i}',x-.2,x+.2,-.2,.2,0,3.2,fr,.008) for i,x in enumerate((-2.15,2.15))]; box('Beam',-4.2,4.2,-.2,.2,2.95,3.3,fr,.01); [box(f'ColB{i}',x-.2,x+.2,3.0,3.4,0,3.2,fr,.008) for i,x in enumerate((-4,4))]
    r=np.random.default_rng(4); rb=mat('Rebar','4a382e',.6,.8); [cyl('Rb',(x+dx,dy,3.75),.009,1.0,'Z',rb,8) for x in(-2.15,2.15) for dx in(-.13,0,.13) for dy in(-.13,.13)]
    sc_=steel('Scaf',(.30,.30,.30),(.55,.55,.54),.42,.35); [cyl('Sc',(x,.95,1.6),.024,3.6,'Z',sc_,16) for x in(-1.8,0,1.8)]; [cyl('Sh',(0,.95,z),.022,4.6,'X',sc_,16) for z in(1.0,2.0)]
    st=Y.stack_mesh('Stk','3',2,.3,5); inst(st,concrete('SCem'),(3.35,-1.5,.12),(0,0,.2)); box('SPal',2.75,3.95,-2.1,-.9,0,.115,deck('PalW',.9,'c4b6a4',1.,.72,.5))
def wallset(FI):
    ROW=.2115; P=[]; hole=None
    for k in range(8):
        for i in range(-5,6):
            x=i*.41+(k%2)*.205
            if abs(x)>1.76: continue
            if k>=6 and x>.5: continue           # the top courses are still stepping up
            if k==5 and abs(x-.205)<.01: hole=(x,0,.112+k*ROW); continue
            if k>=6: continue
            P.append((x,0,.112+k*ROW))
    return np.array(P),hole,ROW
def mortar(P,hole,ROW,m):
    """Rough bed under every block and in the joints, squeezed out a little."""
    r=np.random.default_rng(9); V=[];F=[]
    def bed(x0,x1,z,h):
        n=26; k0=len(V)
        for i in range(n):
            u=i/(n-1); x=x0+(x1-x0)*u; e=.006*r.random()+.002; hh=h/2
            for y,dz in((-.1-e,-hh*.6),(-.1-e*.7,hh*.7),(.1+e*.7,hh*.7),(.1+e,-hh*.6)): V.append((x,y,z+dz+.0015*r.normal()))
        for i in range(n-1): 
            a=k0+4*i; F.extend([(a+j,a+4+j,a+4+(j+1)%4,a+(j+1)%4) for j in range(4)])
    for x,y,z in P:
        bed(x-.205,x+.205,z-.106,.0125); k0=len(V); n=14      # and the upright joint, struck a little behind the face
        for i in range(n):
            u=i/(n-1); e=.004+.004*r.random(); [V.append((x+.205+dx,yy,z-.1+.2*u)) for dx,yy in((-.0065,-.1+e),(.0065,-.1+e*.8),(.0065,.1-e),(-.0065,.1-e*.8))]
        for i in range(n-1): a=k0+4*i; F.extend([(a+j,a+4+j,a+4+(j+1)%4,a+(j+1)%4) for j in range(4)])
    return mesh('Mort',V,F,m)
def wall():
    N=60; site(); FI=.0040 if LQ else .0024; P,hole,ROW=wallset(FI); me=block_mesh('3',FI); cem=concrete('Cem','cement',True); n=len(P); sw=Swarm('W',[me],cem,n,1); r=np.random.default_rng(5); rn=r.normal(0,1,(n,6)); mm=mat('Mortar','8b867c',.95); mo=mortar(P,hole,ROW,mm); order=(P[:,2]-.1)/1.3*.75+.25*(P[:,0]+1.8)/3.6
    g=G('MortM'); nn=g.noise(60,6,.7); z=g.xyz()[2]; lv=g.t.nodes.new('ShaderNodeValue'); lv.name='LV'; x_=g.xyz()[0]; b=g.bsdf(g.mix(nn,(.20,.19,.175),(.36,.345,.32)),0.,.95,g.bump(nn,.004)); tr=g.n('BsdfTransparent'); e=g.add(g.mul(g.sub(z,.1),.577),g.mul(g.add(x_,1.8),.0694)); mx=g.n('MixShader',{0:g.ma('GREATER_THAN',e,lv.outputs[0])}); g.L(b.outputs[0],mx.inputs[1]); g.L(tr.outputs[0],mx.inputs[2]); g.L(mx.outputs[0],g.out.inputs[0]); mo.data.materials.clear(); mo.data.materials.append(g.m)
    our=inst(me,concrete('Our','cement',True,mark=True,fix=.42),hole,name='Ours'); hx,_,hz_=hole
    C=cams([(0,(-1.9,-1.05,.35),(-.6,0,.30),30,3.2,(-1.2,0,.25)),(28,(-1.35,-1.75,.85),(0,0,.72),30,4),(59,(-.55,-1.95,1.42),(hx,0,hz_+.02),36,1.6,(hx,-.1,hz_+.1))],[(0,(-1.7,-1.25,.35),(-.6,0,.32),28,3.2,(-1.2,0,.25)),(28,(-1.1,-2.4,.95),(0,0,.80),30,4),(59,(-.40,-2.6,1.55),(hx,0,hz_+.06),36,1.6,(hx,-.1,hz_+.1))],off=[(0,.04,0),(40,.12,0)],offP=[(0,0,-.05),(40,0,-.12)])
    def upd(f):
        C(f); u=lerp(-.22,1.02,ss(-6,50,f)); lv.outputs[0].default_value=u+.02; q=1-np.clip((u-order)/.20,0,1); e=q**2.2; d=e*(1+0*rn[:,0]); sw.set(P+np.stack([d*(.5*rn[:,1]-.3),-d*(.9+.5*np.abs(rn[:,2])),d*(1.5+.6*rn[:,3])],1),np.stack([d*rn[:,3]*1.1,d*rn[:,4]*1.1,np.pi*(rn[:,5]>0)+d*rn[:,5]*1.2],1),(1.*(q<.999)))
        k=eio(26,58,f); our.location=Vector((lerp(-1.6,hx,k),lerp(-1.3,-.10,k),lerp(2.6,hz_+.34,k)+.012*math.sin(f*.25)*0)); our.rotation_euler=(lerp(1.4,.10,k),lerp(-.8,-.05,k),lerp(1.2,.14,k))
    go(N,upd,{'wall':(59,{'slot':(hx,-.11,hz_),'ours':(hx-.05,-.2,hz_+.36)})})
def lay():
    N=44; site(); FI=.0040 if LQ else .0024; P,hole,ROW=wallset(FI); me=block_mesh('3',FI); cem=concrete('Cem','cement',True); n=len(P); sw=Swarm('W',[me],cem,n,1); r=np.random.default_rng(5); rn=r.normal(0,1,(n,6)); sw.set(P,np.stack([0*rn[:,0],0*rn[:,0],np.pi*(rn[:,5]>0)],1),np.ones(n)); g=G('MortM'); nn=g.noise(60,6,.7); g.bsdf(g.mix(nn,(.20,.19,.175),(.36,.345,.32)),0.,.95,g.bump(nn,.004)); mortar(P,hole,ROW,g.m)
    hx,_,hz_=hole; our=inst(me,concrete('Our','cement',True,mark=True,fix=.42),hole,name='Ours'); sq=mortar(np.array([hole]),hole,ROW,g.m); sd=[box(f'J{s}',hx+s*.205-.005,hx+s*.205+.005,-.099,.099,hz_-.09,hz_+.09,g.m) for s in(-1,1)]
    k=700; cp=r.random((k,6)); cr=Swarm('Crumb',[stone_mesh(60+i,2,.3,8) for i in range(3)],stone_mat('CrM',(.20,.19,.175),(.40,.38,.35),0,.9,0.),k,1); du=Dust('Dust',70,dustmat('DustM','cfc6b8',.045)); dp=r.random((70,5))
    a=(-.55,-1.95,1.42); ap=(-.40,-2.6,1.55); C=cams([(0,a,(hx,0,hz_+.02),36,1.6,(hx,-.1,hz_+.1)),(43,(-.62,-1.62,1.36),(hx,0,hz_),38,1.6,(hx,-.1,hz_))],[(0,ap,(hx,0,hz_+.06),36,1.6,(hx,-.1,hz_+.1)),(43,(-.42,-2.2,1.48),(hx,0,hz_+.04),38,1.6,(hx,-.1,hz_))],off=[(0,.12,0)],offP=[(0,0,-.12)])
    def upd(f):
        C(f); q=ss(0,30,f); s=ss(27,33,f); our.location=(hx,lerp(-.10,0,ss(0,16,f)),lerp(hz_+.34,hz_+.012,q)-.012*s); our.rotation_euler=(lerp(.10,0,ss(0,20,f)),lerp(-.05,0,ss(0,22,f)),lerp(.14,0,ss(0,18,f))); sq.scale=(1,lerp(.95,1.03,s),1); g_=max(0,(f-30)/25)
        kk=np.maximum(0,g_-.10*cp[:,0]); z=hz_-.11-.06*cp[:,1]*0-4.9*kk*kk-.25*kk*cp[:,2]; cr.set(np.stack([hx-.22+.44*cp[:,3],-.105-.30*kk*cp[:,4],np.maximum(.004,z)],1),cp[:,:3]*6+kk[:,None]*12,(.0012+.0042*cp[:,5]**3)*(g_>0)); aa=np.clip(g_*1.8-.2*dp[:,0],0,1); du.set(np.stack([hx-.30+.60*dp[:,1],-.11-.26*aa*dp[:,2],hz_-.11+.16*(dp[:,3]-.5)-.07*aa],1),(.03+.15*aa)*(aa>0)*(1-aa)**.5)
    go(N,upd)
{'rewind':rewind,'wall':wall,'lay':lay}[SHOT]()
