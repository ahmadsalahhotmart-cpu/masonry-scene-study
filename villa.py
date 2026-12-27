# facade: the house at dusk. hub: its skin has opened over three bays and shows what it is made of: blocks (right), steel (middle), formwork and site materials (left).
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from heritage import *; import heritage as R
import yardkit as Y
W2,BAY,H=6.3,4.2,3.5; XB=(-4.2,0.,4.2)      # half width, bay width, floor height, bay centres
PLAS=(.84,.76,.63)
def around():
    kit.sky('qwantani_dusk_2_puresky',.42,float(os.environ.get('ROT','200')),seen=.50,sat=.95,tint='c9d2ff'); hz=(tuple(lin('6a6684')[:3]),2300,.26); rm=crag('Rock',26,tint=(.74,.69,.64),sat=.45,haze=hz)
    h0=lambda x,y:vss(70,340,np.hypot(x,y))*(rugged(x,y,8,.0052)*78)-.4; ridge('Near',-460,460,20,460,320,220,lambda u,v:h0(u,v)-.2,rm); range_('Hills',15,13000,340,rm,-1700,1700,330,2300,760,600,(.28,.22),shape=lambda x,y:vss(330,800,np.hypot(x,y)),z=-4)
    Y.daytown(2400,4,52,430,h0,lambda x,y:(y<34)|(np.abs(x)<30)&(y<48),lit=1.5)
CREAM=(.90,.80,.64)
def shell(front=True):
    """An ordinary modern villa: concrete frame and block under plaster and sawn stone, bronze aluminium windows, laser-cut arches."""
    pl=skinm('Plas','painted_plaster_wall',2.3,CREAM,.30,1.,.0018,1.,norm=2.05,grime=.28); st=skinm('Ston','brushed_concrete',2.6,(1.42,1.24,.98),.10,1.,.0012,.85,norm=1.95,pan=(1.20,.60),strata=.16,grime=.12); dk=skinm('DkSt','brushed_concrete',2.2,(.26,.225,.19),.2,1.,.0010,.70,norm=1.9,pan=(1.20,.60),joint=.005,strata=.10); al=mat('Alu_','231b15',.38,.75); al=wrapm('AluB',(.030,.022,.016),.75,.36); wd=skinm('WdSl','black_walnut_veneer_02',1.1,(.62,.36,.19),1.0,1.,.0008,.8,rot=math.pi/2,norm=1.5); cut=cutm('Cut'); D_=11.; top=2*H; PH=1.05
    cap=wrapm('Cap',(.40,.36,.30),0.,.75)
    # body with parapet
    K=Kit(); K.box(-W2,W2,0,D_,0,top+PH); K.make('Body',pl,smooth=False); K=Kit(); K.box(-W2-.05,W2+.05,-.05,.25,top+PH,top+PH+.07); K.box(-W2-.05,-W2+.25,0,D_,top+PH,top+PH+.07); K.box(W2-.25,W2+.05,0,D_,top+PH,top+PH+.07); K.make('CapO',cap,.01)
    # left: the box that steps out over the majlis
    x0,x1,z0,z1,d=-W2-.22,-1.62,H-.12,top+.52,1.15; K=Kit(); K.box(x0,x1,-d,0,z0,z0+.32); K.box(x0,x1,-d,0,z1-.32,z1); K.box(x0,x0+.34,-d,0,z0+.32,z1-.32); K.box(x1-.34,x1,-d,0,z0+.32,z1-.32); K.make('Frame',st,.006); a,b=x0+.34,x1-.34; za,zb=z0+.32,z1-.32
    G1=roomglass('Rm1','ffb066',2.3,za,zb); K=Kit(); K.box(a,b,-.10,-.095,za,zb); K.make('GlU',G1,smooth=False); K=Kit()
    for i in range(5): x=a+(b-a)*i/4; K.box(x-.028,x+.028,-.17,-.06,za,zb)
    for z in(za+.03,zb-.03,za+(zb-za)*.70): K.box(a,b,-.17,-.06,z-.028,z+.028)
    [K.box(a,b,-d+.10,-d+.13,za+q,za+q+.018) for q in(.98,)]; K.make('AlU',al,.004); K=Kit(); K.box(a,b,-d+.105,-d+.117,za+.04,za+.98); K.make('Bal',glassm('BalG'),smooth=False); K=Kit(); [K.box(x-.022,x+.022,-d+.16,-d+.34,za,zb) for x in np.arange(b-1.35,b-.02,.115)]; K.make('Fins',wd,.004)
    # below it the majlis window
    G2=roomglass('Rm2','ffb873',2.6,.45,2.95,.7,60.); a,b=-5.65,-2.45; K=Kit(); K.box(a,b,-.05,-.045,.50,2.95); K.make('GlM',G2,smooth=False); K=Kit(); [K.box(x-.03,x+.03,-.12,-.01,.50,2.95) for x in np.linspace(a,b,4)]; [K.box(a-.03,b+.03,-.12,-.01,z-.03,z+.03) for z in(.50,2.95)]; K.make('AlM',al,.004); K=Kit(); K.box(a-.16,b+.16,-.14,0,.34,.47); K.make('Sill',st,.006)
    K=Kit(); K.box(-W2-.04,a-.16,-.05,0,0,z0); K.box(b+.16,-1.62,-.05,0,0,z0); K.box(a-.16,b+.16,-.05,0,0,.34); K.box(a-.16,b+.16,-.05,0,3.08,z0); K.make('StL',st,smooth=False)
    # middle: dark stone, stair window, entrance under a thin canopy
    K=Kit(); K.box(-1.62,1.30,-.32,0,0,.0+top+1.75) if False else [K.box(*q) for q in((-1.62,-.78,-.32,0,3.05,top+1.75),(.46,1.30,-.32,0,3.05,top+1.75),(-.78,.46,-.32,0,top+.65,top+1.75),(-.78,.46,-.32,0,3.05,3.75),(-1.62,-.92,-.32,0,0,3.05),(1.06,1.30,-.32,0,0,3.05))]; K.make('Pyl',dk,smooth=False)
    G3=roomglass('Rm3','ffc58c',1.7,3.75,top+.65,.10); K=Kit(); K.box(-.78,.46,-.10,-.095,3.75,top+.65); K.make('GlS',G3,smooth=False); K=Kit(); [K.box(-.78,.46,-.20,-.06,z-.025,z+.025) for z in np.linspace(3.75,top+.65,6)]; [K.box(x-.028,x+.028,-.20,-.06,3.75,top+.65) for x in(-.75,-.16,.43)]; K.make('AlS',al,.004)
    K=Kit(); K.box(-1.9,1.55,-1.75,0,3.06,3.20); K.make('Can',wrapm('CanM',(.045,.036,.028),.5,.4),.01); K=Kit(); K.box(-1.84,1.49,-1.70,-.05,3.045,3.062); K.make('CanW',wd,smooth=False)
    K=Kit(); [K.box(-.86+.105*i,-.86+.105*i+.090,-.17,-.10,.32,2.78) for i in range(13)]; K.make('Door',wd,.006); K=Kit(); K.box(-.92,1.06,-.13,-.05,.30,2.80) if False else [K.box(*q) for q in((-.95,-.87,-.22,0,.30,2.86),(.52,.58,-.22,0,.30,2.86),(1.0,1.06,-.22,0,.30,2.86),(-.95,1.06,-.22,0,2.80,3.05),(.40,.425,-.255,-.225,.75,2.15),(.40,.425,-.23,-.16,.80,.83),(.40,.425,-.23,-.16,2.07,2.10))]; K.make('DFr',al,.004); K=Kit(); K.box(.58,1.0,-.10,-.095,.32,2.80); K.make('GlD',roomglass('Rm4','ffc27e',2.6,.3,2.8,.1),smooth=False)
    K=Kit(); [K.box(-1.75-.0*i,1.45+.0*i,-1.55-.36*i,-.05,.0,.32-.105*i) for i in range(3)]; K.make('Steps',st,.008)
    # right: plaster above with three pointed arches behind cut metal, stone below
    K=Kit(); K.box(1.30,W2+.12,-.16,0,0,H-.05); K.make('StR',st,smooth=False); K=Kit(); K.box(1.30,W2+.16,-.22,0,H-.05,H+.09); K.make('Str2',cap,.01); G5=roomglass('Rm5','ffab5c',3.4,H+.8,top-.2,.15)
    for x in(2.42,3.80,5.18):
        A=Kit(); arch_plate(A,1.10,H+.62,top-.02,.40,top-1.02,-.10,0,k=.22); o=A.make('ArF',st,.004); o.location.x=x-0.; o.data.transform(Matrix.Translation((x,0,0))); o.location.x=0
        sp=top-1.02; n=20; E=Kit(); X=[-.40*math.cos(math.pi*i/n) for i in range(n+1)]
        for p,q in zip(X,X[1:]): E.add([(x+p,-.012,H+.62),(x+q,-.012,H+.62),(x+q,-.012,sp+arch(q,.40,.22)),(x+p,-.012,sp+arch(p,.40,.22))],[(0,1,2,3)])
        E.make('ArGl',G5,smooth=False)
        for yy in(-.050,-.056,-.062):
            C_=Kit(); [C_.add([(x+p,yy,H+.62),(x+q,yy,H+.62),(x+q,yy,sp+arch(q,.40,.22)),(x+p,yy,sp+arch(p,.40,.22))],[(0,1,2,3)]) for p,q in zip(X,X[1:])]; C_.make('ArCut',cut,smooth=False)
        S_=Kit(); S_.box(x-.62,x+.62,-.16,0,H+.50,H+.62); S_.make('ArS',st,.006)
    for x in(2.75,4.85): K=Kit(); K.box(x-.62,x+.62,-.175,-.17,1.05,2.55); K.make('GlR',roomglass('Rm6','ffae66',1.8,1.,2.6,.8),smooth=False); K=Kit(); [K.box(q-.028,q+.028,-.24,-.16,1.05,2.55) for q in(x-.62,x,x+.62)]; [K.box(x-.65,x+.65,-.24,-.16,z-.028,z+.028) for z in(1.05,2.55)]; K.make('AlR',al,.004)
    # side walls: ordinary windows, split units, a drain
    for sx in(-1,1):
        for y,f in((2.2,0),(5.4,0),(2.2,1),(5.4,1),(8.6,1)): X=sx*W2; z=f*H+1.05; K=Kit(); K.box(min(X,X+sx*.012),max(X,X+sx*.012),y-.55,y+.55,z,z+1.35); K.make('GlSd',roomglass(f'RmS{int(y*9+f)}','ffb061',1.6 if (y+f)%2>1 else .06,z,z+1.35),smooth=False); K=Kit(); [K.box(min(X,X+sx*.07),max(X,X+sx*.07),q-.028,q+.028,z,z+1.35) for q in(y-.55,y,y+.55)]; [K.box(min(X,X+sx*.07),max(X,X+sx*.07),y-.58,y+.58,q-.028,q+.028) for q in(z,z+1.35)]; K.make('AlSd',al,.004)
        for y,z in((3.8,H+.55),(7.0,H+.55)): K=Kit(); a=sx*(W2+.08); b=sx*(W2+.42); K.box(min(a,b),max(a,b),y-.42,y+.42,z,z+.62); K.make('AC',wrapm('ACm',(.60,.59,.56),0.,.45),.03); q=cyl('Fan',(b+sx*.004,y+.12,z+.31),.23,.012,'X',wrapm('Fan_',(.05,.05,.05),.3,.5),32)
    # on the roof: stair room, tanks
    K=Kit(); K.box(-1.62,1.30,.0,5.2,top,top+3.0); K.make('Rf',pl,smooth=False); K=Kit(); K.box(-1.72,1.40,-.42,5.3,top+3.0,top+3.12); K.make('RfC',cap,.01)
    tk=wrapm('Tnk',(.74,.73,.70),0.,.42)
    for x,y in((3.6,7.6),(5.1,7.8)): lathe('Tank',[(0,0),(.68,0),(.70,.05),(.70,.35),(.715,.38),(.70,.41),(.70,.80),(.715,.83),(.70,.86),(.70,1.22),(.66,1.34),(.30,1.50),(.26,1.60),(0,1.62)],(x,y,top+1.0),tk,40)
    return None
def wrapm(nm,c,metal,rough): g=G(nm); W=g.n('NewGeometry').outputs['Position']; n=g.noise(3.,5,.6,v=W); b=g.bsdf(g.mix(n,tuple(.82*x for x in c),tuple(1.18*x for x in c)),metal,g.rng(n,.3,.7,rough*.85,rough*1.2,False),g.bump(g.noise(70,3,.6,v=W),.0003),spec=.5); return fin(g,b)
def glassm(nm): g=G(nm); tr=g.n('BsdfTransparent',{'Color':(.86,.92,.90)}); gl=g.n('BsdfAnisotropic',{'Roughness':.01}); fr=g.n('Fresnel',{'IOR':1.45}); mx=g.n('MixShader',{0:fr.outputs[0]}); g.L(tr.outputs[0],mx.inputs[1]); g.L(gl.outputs[0],mx.inputs[2]); g.L(mx.outputs[0],g.out.inputs[0]); return fin(g,mx)
YW=-5.3      # the wall on the street
def street():
    """Boundary wall with its gates, pavement edged with precast curbs, asphalt, neighbours."""
    R.WALL[0]=True; st=skinm('WSt','brushed_concrete',2.6,(1.38,1.20,.95),.10,1.,.0012,.85,norm=1.95,pan=(1.20,.60),strata=.16,grime=.30); pl=skinm('WPl','painted_plaster_wall',2.3,CREAM,.30,1.,.0018,1.,norm=2.05,grime=.45); al=wrapm('WAl',(.030,.022,.016),.75,.36); wd=skinm('WWd','black_walnut_veneer_02',1.1,(.60,.35,.19),1.,1.,.0008,.8,norm=1.5); cap=wrapm('WCap',(.40,.36,.30),0.,.75); cut=cutm('WCut',tile=.36); L=[]
    K=Kit(); S=Kit(); C_=Kit()
    for a,b,k in((-9.6,-6.7,'p'),(-6.7,-6.25,'s'),(-2.35,-1.0,'s'),(1.0,2.2,'s'),(2.2,9.6,'p')): (S if k=='s' else K).box(a,b,YW-.12-(.05 if k=='s' else 0),YW+.12,0,2.55 if k=='p' else 2.75); C_.box(a-.04,b+.04,YW-.22,YW+.18,2.55 if k=='p' else 2.75,2.62 if k=='p' else 2.83)
    S.box(-1.0,1.0,YW-.35,YW+.25,2.75,3.05); S.box(-1.25,-.72,YW-.35,YW+.25,0,2.75); S.box(.72,1.25,YW-.35,YW+.25,0,2.75); [K.box(s*9.6-.12,s*9.6+.12,YW,12,0,2.55) for s in(-1,1)]; K.make('WP',pl,smooth=False); S.make('WS',st,.008); C_.make('WC',cap,.01)
    K=Kit(); [K.box(-6.24,-2.36,YW-.03,YW+.03,.12+.115*i,.12+.115*i+.092) for i in range(22)]; K.make('Gar',wd,.004); K=Kit(); [K.box(-6.25+1.29*i,-6.19+1.29*i,YW-.07,YW+.05,.04,2.70) for i in range(4)]; K.box(-6.25,-2.35,YW-.07,YW+.05,.04,.12); K.box(-6.25,-2.35,YW-.07,YW+.05,2.64,2.72); K.box(-.72,.72,YW-.10,YW-.02,2.60,2.75); [K.box(x-.04,x+.04,YW-.12,YW,.05,2.62) for x in(-.70,0.02,.70)]; K.box(-.70,.70,YW-.12,YW,.05,.16); K.box(.10,.13,YW-.20,YW-.17,.85,1.75); K.make('GAl',al,.004); [plane('GCut',(0,YW-.06+.006*i,1.38),1.40,2.46,cut) for i in range(3)]; K=Kit(); K.box(-.70,.70,YW-.03,YW-.01,.1,2.6); K.make('GBk',al,smooth=False)
    for x in(3.35,5.55,7.75): [plane('WCt',(x,YW-.128-.004*i,1.45),1.50,1.35,cut) for i in range(3)]; K=Kit(); K.box(x-.75,x+.75,YW-.125,YW-.121,.775,2.125); K.make('WBk',roomglass('WGl','ffb35e',.9,0,3,.0),smooth=False); K=Kit(); [K.box(x+q-.03,x+q+.03,YW-.16,YW-.11,.75,2.15) for q in(-.75,.75)]; [K.box(x-.78,x+.78,YW-.16,YW-.11,q-.03,q+.03) for q in(.775,2.125)]; K.make('WFr',al,.004)
    lm=wrapm('LmpB',(.02,.018,.015),.6,.4)
    for x in(-1.68,1.60,-6.48,6.65): cyl('Lm',(x,YW-.235,1.95),.05,.24,'Z',lm,24,bevel=.004); L.append(spot((x,YW-.24,2.08),(x,YW-.19,3.4),26)); L.append(spot((x,YW-.24,1.82),(x,YW-.19,0),34))
    R.WALL[0]=False
    # pavement and the precast curb that edges it
    g=G('Pav'); P=g.n('NewGeometry').outputs['Position']; v=tmap(g,P,1/1.7); c=gain(g,hs(g,tx(g,'interlocking_concrete_pavers','Diffuse',v,False),.35),(1.25,1.18,1.08)); c=hs(g,c,1.,g.rng(g.noise(.5,6,.62,v=P),.3,.7,.70,1.12,False)); c=g.mix(g.mul(g.rng(g.noise(1.3,6,.7,v=P),.55,.75),.35),c,(.20,.16,.12)); g.bsdf(c,0.,g.xyz(tx(g,'interlocking_concrete_pavers','Rough',v,False))[0],g.bump(g.xyz(tx(g,'interlocking_concrete_pavers','Displacement',v,False))[0],.012),spec=.4); floor('Walk',-40,40,YW-2.45,YW+.2,g.m,.15); floor('Yard',-9.6,9.6,YW,14,soil('YardM','patio_tiles',2.6,(1.2,1.15,1.05),.006,.4),.012)
    cm=concrete('CurbM'); cl=concrete('CurbD',vary=1.); K=Kit(); K2=Kit(); r=np.random.default_rng(4)
    for i in range(80): x=-40+i*1.0; q=[(YW-2.47,-.1),(YW-2.47,.155),(YW-2.60,.150),(YW-2.625,.115),(YW-2.65,-.1)]; o=r.normal(0,.003); (K if i%2 else K2).prism([(y+o,z+r.normal(0,.001)) for y,z in q],x+.004,x+.996,'x')
    K.make('Cu1',cm,.008); K2.make('Cu2',cl,.008)
    g=G('Asph'); P=g.n('NewGeometry').outputs['Position']; v=tmap(g,P,1/3.1); v2=tmap(g,P,1/4.7,(.3,.1,0),.8); f=g.rng(g.noise(.35,5,.6,v=P),.44,.56); c=g.mix(f,tx(g,'asphalt_02','Diffuse',v,False),tx(g,'asphalt_02','Diffuse',v2,False)); y=g.xyz(P)[1]; x=g.xyz(P)[0]; du=g.mul(g.rng(y,YW-4.6,YW-2.6),g.rng(g.noise(1.2,6,.65,v=P),.38,.66)); c=g.mix(g.mul(du,.40),hs(g,c,.6,1.05),(.30,.24,.18)); wet=g.rng(g.noise(.21,6,.6,v=P,st=(.5,1,1)),.52,.63); c=g.mix(g.mul(wet,.55),c,(.012,.012,.013)); h=g.xyz(tx(g,'asphalt_02','Displacement',v,False))[0]; g.bsdf(c,0.,g.sub(.86,g.mul(wet,.66)),g.bump(g.mul(h,g.sub(1.,g.mul(wet,.75))),.010,.9),spec=.5); floor('Road',-70,70,-60,YW-2.55,g.m,0.)
    floor('Lot',-90,90,YW-.1,70,soil('LotM','gravelly_sand',2.8,(.95,.86,.76),.04,.6),-.03)
    # neighbours: the same kind of street on both sides
    for sx,sd in((-1,105),(1,108)):
        me,Lm=Y.dayblock(sd); o=inst(me,D.materials.get('Day'),(sx*(Lm/2+13.5),8,0),(0,0,math.pi if sx>0 else 0),name='Nb'); K=Kit(); a,b=sorted((sx*9.9,sx*40)); K.box(a,b,YW-.1,YW+.1,0,2.4); K.make('NbW',paintw('NbWm','painted_plaster_wall',2.3,(1.45,1.22,.95),.002,1.,.3,grime=.4),smooth=False)
    for x in(-19,17): pole(x)
    return L
def spot(p,t,e,ang=70,col='ffbe78'):
    l=D.lights.new('Spot','SPOT'); l.energy=e; l.color=lin(col)[:3]; l.spot_size=math.radians(ang); l.spot_blend=.75; l.shadow_soft_size=.03; o=D.objects.new('Spot',l); sc.collection.objects.link(o); o.location=p; aim(o,t); return o
def pole(x):
    m=mat('Pole','8d8f8c',.45,.8); y=YW-2.1; lathe('Pole',[(.11,0),(.11,.3),(.085,.32),(.055,7.4)],(x,y,.15),m,20); K=Kit(); P=bez([(x,y,7.5),(x,y,8.1),(x,y-.5,8.3),(x,y-1.7,8.35)],16); [K.bar(p,q,.035,8) for p,q in zip(P,P[1:])]; K.box(x-.12,x+.12,y-2.35,y-1.65,8.30,8.40); K.make('PolA',m); q=box('PolL',x-.09,x+.09,y-2.30,y-1.72,8.285,8.30,emit('PolE','ffd9a8',40)); area('PolG',(x,y-2.0,8.2),(x,y-2.2,0),420,'ffd3a0',.35)
def bez(p,n=22): p=[np.array(q,float) for q in p]; t=np.linspace(0,1,n)[:,None]; return (1-t)**3*p[0]+3*t*(1-t)**2*p[1]+3*t*t*(1-t)*p[2]+t**3*p[3]
def lanterns():
    """Light on the finished house: canopy spots, a line under the box, washers on the stone."""
    L=[spot((x,-1.0,3.03),(x,-.95,0),34,85) for x in(-1.2,-.2,.8)]+[spot((x,-.55,H-.14),(x,-.35,0),30,80) for x in(-5.6,-4.05,-2.5)]+[area('BoxL',(-4.05,-.62,top_-.02),(-4.05,-.5,3),30,'ffc383',4.0,.12)]
    for x in(1.72,3.11,4.49,5.88): L.append(spot((x,-.42,H+.16),(x,-.05,top_+.4),44,46))
    for x in(-6.05,-2.0): L.append(spot((x,-.55,.12),(x,-.03,3.3),30,60))
    return L
top_=2*H+.18
def ribbed():
    g=G('Rib'); x,y,z=g.xyz(); n=g.noise(7,6,.7); g.bsdf(g.mix(g.rng(n,.36,.66),(.115,.108,.104),(.27,.135,.075)),g.rng(n,.40,.66,.95,.35),g.rng(n,.4,.66,.34,.78),g.bump(g.ma('PINGPONG',g.add(g.add(x,y),z),.012),1.,1.)); return g.m
class Woods:
    """square timber: every piece is its own board, with the grain running along it"""
    def __init__(s,seed=2): s.B=[]; s.k=seed
    def box(s,*b): s.B.append(b)
    def make(s,nm):
        import stock; bpy.context.view_layer.update(); L=[]; X=[]
        for x0,x1,y0,y1,z0,z1 in s.B:
            d=(x1-x0,y1-y0,z1-z0); a=int(np.argmax(d)); l=d[a]; o=[d[i] for i in range(3) if i!=a]; w,h=(o[0],o[1]) if a!=2 else (o[1],o[0]); L.append((-l/2,l/2,-w/2,w/2,-h/2,h/2)); X.append((a,((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)))
        for o,(a,c) in zip(stock.timber(nm,L,val=1.12,sat=.62,seed=s.k),X):      # x: as it is; y: turned level; z: stood on end (its two widths stay on x and y)
            o.rotation_euler=(0,0,0) if a==0 else (0,0,math.pi/2) if a==1 else (math.pi/2,0,math.pi/2) if False else (0,-math.pi/2,0); o.location=c
def bones():
    """What stands inside the three bays."""
    fr=paintw('Fr','brushed_concrete',1.6,(1.85,1.95,2.2),.006); bk=paintw('Inner','painted_plaster_wall',2.,(1.0,.94,.84),.003); dk=2*H
    box('BackW',-W2+.1,W2-.1,4.6,4.75,0,dk,bk); [box('Div',x-.10,x+.10,.35,4.7,0,dk,bk) for x in(-2.1,2.1)]; box('SideR',W2-.32,W2-.1,.4,4.7,0,dk,bk) if False else None
    # ---- right: concrete frame and block walls
    x0,x1=2.1,6.3
    for f in(0,1): box(f'SlR{f}',x0,x1,.05,4.6,f*H+H-.28,f*H+H,fr,.012); [box('CoR',x-.2,x+.2,.05,.45,f*H,f*H+H-.28,fr,.012) for x in(x0+.1,x1-.22)]; box('BmR',x0,x1,.06,.36,f*H+H-.62,f*H+H-.2,fr,.012)
    box('GrR',x0,x1,.05,4.6,-.05,.02,fr)
    r=np.random.default_rng(7); ROW=.2115
    def wallb(z0,rows,mt,seed,win,kind='3'):
        P=[]
        for k in range(rows):
            for i in range(-6,7):
                x=(x0+x1)/2-.06+i*.41+(k%2)*.205; z=z0+.112+k*ROW
                if x<x0+.52 or x>x1-.62: continue
                if win and win[2]<=k<win[3] and win[0]<x<win[1]: continue
                P.append((x,.20,z))
        P=np.array(P); a=np.zeros((len(P),3)); a[:,2]=np.pi*(r.random(len(P))<.5)+r.normal(0,.006,len(P)); s=Swarm(f'WB{seed}',[block_mesh(kind)],mt,len(P),seed); s.set(P+np.stack([0*a[:,0],r.normal(0,.002,len(P)),0*a[:,0]],1),a,np.ones(len(P))); K=Kit()
        for x,y,z in P: K.box(x-.205,x+.205,.108,.292,z-.108,z-.098); K.box(x+.2,x+.21,.112,.288,z-.1,z+.1)
        g=G('MortR'); n=g.noise(60,6,.7); g.bsdf(g.mix(n,(.20,.19,.175),(.36,.345,.32)),0.,.95,g.bump(n,.004)); K.make('MoR',g.m,smooth=False)
    cem=concrete('Cem','cement'); vol=concrete('Vol','volcanic'); wallb(.02,13,cem,1,(3.75,4.85,5,10)); box('Lint',3.42,5.12,.10,.30,.02+10*ROW+.005,.02+11*ROW-.004,fr,.008); wallb(H,9,vol,2,None); P=[(x0+.75+.41*i,.20,H+.112+9*ROW) for i in range(5)]; s=Swarm('WBt',[block_mesh('3')],vol,len(P),3); s.set(np.array(P),np.zeros((len(P),3)),np.ones(len(P)))
    st=Y.stack_mesh('Stk','3',2,.25,4); [inst(st,m,p,(0,0,a)) for m,p,a in((cem,(3.2,2.2,.14),.1),(vol,(4.9,2.9,.14),-.2),(vol,(5.0,2.2,H+.02),.3))]
    # ---- middle: the steel skeleton, nothing else
    box('BackM',-1.98,1.98,3.30,3.42,0,dk,paintw('InnerD','brushed_concrete',1.6,(.34,.40,.38),.006)); rb=ribbed(); K=Kit(); T_=Kit(); J=Kit(); cx=(-1.55,0.,1.55); yy=(.28,2.5)
    for y in yy:
        for x in cx:
            c=[(x+dx,y+dy) for dx in(-.15,.15) for dy in(-.15,.15)]+[(x,y-.15),(x,y+.15)]; [K.bar((a,b,.0),(a+r.normal(0,.006),b,2*H-.05+r.uniform(-.1,.1)),.019,8) for a,b in c]
            for z in np.arange(.12,2*H-.1,.17): q=[(x-.17,y-.17),(x+.17,y-.17),(x+.17,y+.17),(x-.17,y+.17)]; [T_.bar((*q[i],z+.002*i),(*q[(i+1)%4],z+.002*i),.010,6) for i in range(4)]; J.box(x-.162,x-.145,y-.178,y-.160,z-.012,z+.014)
        for zb in(H-.42,2*H-.42):
            for dy,dz in((-.10,0),(.10,0),(-.10,.30),(.10,.30),(0,0)): K.bar((-2.02,y+dy,zb+dz),(2.02,y+dy,zb+dz),.017,8)
            for x in np.arange(-1.95,1.96,.18): q=[(y-.125,zb-.02),(y+.125,zb-.02),(y+.125,zb+.32),(y-.125,zb+.32)]; [T_.bar((x,*q[i]),(x,*q[(i+1)%4]),.008,6) for i in range(4)]
    for z in(H-.12,2*H-.12):
        for y in np.arange(.2,4.5,.20): K.bar((-2.05,y,z),(2.05,y,z),.011,6)
        for x in np.arange(-2.0,2.01,.20): K.bar((x,.15,z+.016),(x,3.28,z+.016),.011,6)
    K.make('Bars',rb,smooth=True); T_.make('Ties',rb,smooth=True); J.make('Knots',mat('TieW','3a3634',.45,.9),smooth=False); box('GrM',-2.1,2.1,.05,4.6,-.05,.02,fr)
    B=Kit(); rr_=np.random.default_rng(3); [B.bar((-1.6,1.5+.45*math.sqrt(q)*math.cos(a)*.4,.10+.05*math.sqrt(q)*abs(math.sin(a))*2),(1.5+rr_.normal(0,.05),1.5+.45*math.sqrt(q)*math.cos(a)*.4,.10+.05*math.sqrt(q)*abs(math.sin(a))*2),.010,6) for q,a in rr_.random((60,2))*(1,6.28)]; B.make('Bund',rb)
    # ---- left: formwork, props, scaffold
    x0,x1=-6.3,-2.1; ply=skin0('Ply','plywood',1.4,(.12,.29,.155),.30,1.45); tw=deck('Tim',1.2,'ffe6bd',1.,1.65,.62); red=steel('Prop',(.2,.2,.2),(.45,.44,.42),.35,.10,(.44,.022,.016)); gal=steel('Galv',(.42,.43,.44),(.66,.67,.68),.36,.12); wn=mat('WingN','a98236',.55,.75); blue=mat('Nyl','0b52b8',.22,0,Coat_Weight=.5)
    K=Kit();PR=Kit();PL=Kit();TI=Kit();GA=Kit();WN=Kit(); TI=Woods()
    for f in(0,1):
        z=f*H; zt=z+H-.30; PL.box(x0+.1,x1-.12,.10,4.5,zt,zt+.021)
        for y in np.arange(.3,4.5,.42): TI.box(x0+.12,x1-.14,y-.04,y+.04,zt-.09,zt)
        for x in np.arange(x0+.55,x1,.92): TI.box(x-.045,x+.045,.12,4.5,zt-.21,zt-.09)
        for x in np.arange(x0+.55,x1,.92):
            for y in(.45,1.6,2.75,3.9):
                if x<x0+.8 and f==0 and y<1: continue
                PR.bar((x,y,z+.02),(x,y,z+1.9),.030,14); PR.bar((x,y,z+1.88),(x,y,z+1.97),.042,14); PR.bar((x,y,z+1.9),(x,y,zt-.21),.024,14); PR.box(x-.075,x+.075,y-.075,y+.075,z+.02,z+.03); PR.box(x-.07,x+.07,y-.07,y+.07,zt-.22,zt-.21); GA.bar((x-.10,y,z+1.99),(x+.10,y,z+1.99),.007,8)
        # a column box: plywood, timber studs, clamps, tie rods with wing nuts
        for cx_,w in((x1-.62,.30),)+(((x0+.62),.30),):
            y=.74; a,b=cx_-w,cx_+w; PL.box(a,b,y-w,y-w+.021,z+.03,zt-.25); PL.box(a,b,y+w-.021,y+w,z+.03,zt-.25); PL.box(a,a+.021,y-w,y+w,z+.03,zt-.25); PL.box(b-.021,b,y-w,y+w,z+.03,zt-.25)
            for xx in(a+.05,cx_,b-.05): TI.box(xx-.04,xx+.04,y-w-.085,y-w,z+.03,zt-.22)
            for sx in(a-.085,b): TI.box(sx,sx+.085,y-w+.05,y-w+.13,z+.03,zt-.22); TI.box(sx,sx+.085,y+w-.13,y+w-.05,z+.03,zt-.22)
            for zz in np.arange(z+.38,zt-.35,.62):
                TI.box(a-.22,b+.22,y-w-.165,y-w-.087,zz-.045,zz+.045)
                for xx in(a-.14,b+.14): GA.bar((xx,y-w-.30,zz),(xx,y+w+.25,zz),.0085,8); WN.put(wingnut(.052),Matrix.Translation((xx,y-w-.170,zz))@Matrix.Rotation(math.pi/2,4,'X')@Matrix.Rotation(.5+xx*3+zz,4,'Z'))
    for x in np.linspace(x0+1.55,x1-1.4,2): [GA.bar((x,y,H),(x,y,2*H-.6),.024,12) for y in(.2,1.1)]
    PL.make('PlyO',ply,.002,smooth=False); TI.make('TimO'); PR.make('PropO',red); GA.make('GalO',gal); WN.make('WnO',wn,.003); box('GrL',x0,x1,.05,4.6,-.05,.02,fr)
    [cyl('NyR',(-4.25+.17*i,1.35+.05*(i%2),.12+(.145 if i>2 else 0)-(0 if i<3 else 0)),.085,1.7,'Y',blue,32,bevel=.01).__setattr__('location',(0,0,0)) for i in range(3)]; TS=Woods(9); [TS.box(-3.55+.12*i,-3.44+.12*i,1.0,4.0,.04+.11*j,.14+.11*j) for i in range(5) for j in range(5)]; TS.make('TimS')
    for x,e,c in((4.2,330,'ffd9ae'),(0.,300,'ffe2c2'),(-4.2,330,'ffd9ae')):
        for f in(0,1): area('BayL',(x,-.0+1.1,f*H+H-.75),(x,1.6,f*H+.8),e*.30,c,2.6,1.2);
    LK=[area(f'Bay{i}',(x*1.0-.4,-7.5,5.6),(x,.2,3.3),0,'ffe3bd',1.6,spread=50) for i,x in enumerate(XB)]; return LK
def skin0(nm,id,m,tint,sat,norm): g=G(nm); v=tmap(g,g.P,1/m); c=gain(g,hs(g,tx(g,id,'Diffuse',v),sat),tuple(norm*t for t in tint)); g.bsdf(c,0.,.30,g.bump(g.xyz(tx(g,id,'Displacement',v))[0],.0006),spec=.5,coat=.35); return g.m
def garden(front=True):
    for (x,y,h,s) in((-8.05,-2.6,6.9,1),(8.0,-3.3,6.0,2),(-13.4,YW-1.25,7.4,3),(12.9,YW-1.25,6.6,4)): palm(Matrix.Translation((x,y,.0)),h,s)
    for i,(x,y,k) in enumerate(((7.6,-2.2,1.),(-8.6,-4.4,.8))+(((3.4,-4.5,.8),(5.0,-4.4,.75)) if front else ())): place('searsia_burchellii',(x,y,0),i*70,k)
    for x,y in((-2.05,-1.9),(1.75,-1.9)): place('potted_plant_01',(x,y,0),x*57,1.25)
    place('covered_car',(8.8,YW-4.4,0),90)
    R_=[place('modular_electricity_poles',(0,0,-99),0)] if False else 0
r_=lambda x:x*57
def close():
    """check view: one bay window and the door"""
    R.OPEN[:]=[]; around(); shell(); street(); garden(); lanterns(); C=cams([(0,(5.6,-13.5,2.1),(2.2,0,4.2),36,8,(2,-.5,3)),(9,(-2.8,-9.5,3.0),(-2.6,0,3.6),30,8,(-2.6,-.7,4))],off=[(0,0,0)]); go(10,lambda f:C(f))
def facade():
    N=80; R.OPEN[:]=[]; around(); shell(); street(); garden(); lanterns()
    C=cams([(0,(-8.6,-21.5,1.65),(-.4,0,4.3),27,5.6,(0,0,3)),(79,(-.6,-11.0,1.65),(-.2,0,3.0),27,4,(0,0,3))],[(0,(-7.5,-24,1.55),(-.2,0,5.6),27,5.6,(0,0,3)),(79,(-1.2,-11.5,1.55),(0,0,3.6),27,4,(0,0,3))],off=[(0,.10,-.04)],offP=[(0,0,0)],clip=(.05,6000)); go(N,lambda f:C(f))
def hub():
    N=110; R.OPEN[:]=[(x,3.45,2.02,3.50) for x in XB]; around(); shell(); street(); garden(False); lanterns(); LK=bones()
    C=cams([(0,(-1.2,-15.0,1.7),(0,0,4.4),27,5.6,(0,0,3)),(70,(0,-16.6,3.5),(0,0,4.45),27,8,(0,0,3)),(109,(0,-16.2,3.5),(0,0,4.45),27,8,(0,0,3))],[(0,(-1.2,-21,1.7),(0,0,4.6),27,5.6,(0,0,3)),(70,(0,-23,3.6),(0,0,4.6),27,8,(0,0,3)),(109,(0,-22.4,3.6),(0,0,4.6),27,8,(0,0,3))],off=[(0,0,0)],offP=[(0,0,0)],clip=(.05,6000))
    def upd(f): C(f); v=[lerp(-.6,1.0,ss(8+14*i,60+14*i,f)) for i in(2,1,0)]; opened(v); R.wallsink(lerp(4.6,-1.6,ss(0,40,f))); [setattr(l.data,'energy',420*max(0,q)) for l,q in zip(LK,v)]
    go(N,upd,{'hub':(100,{'cement':(4.2,0,3.4),'steel':(0,0,3.4),'materials':(-4.2,0,3.4)})})
def tour():
    """One walk along the opened house, no choice to make. 0-40 into the block wall; 40-100 that bay is finished, on to the steel; 100-160 steel finished, on to the formwork; 160-224 the last bay closes and the house stands whole behind its wall."""
    N=224; R.OPEN[:]=[(x,3.45,2.02,3.50) for x in XB]; around(); shell(); street(); garden(False); lanterns(); LK=bones(); W_=(0,-16.2,3.5) if not TALL else (0,-22.4,3.6); T_=(0,0,4.45) if not TALL else (0,0,4.6); y_=0. if not TALL else -1.5
    K=[(0,W_,T_,27,8,(0,0,3)),(22,(3.0,-6.6+y_,1.9),(3.9,.1,1.9),28,5,(4.1,.1,1.4)),(40,(4.10,-.78,.72),(4.14,.12,.70),30,2.8,(4.14,.10,.70)),
       (62,(2.7,-6.8+y_,2.3),(3.1,0,2.5),28,5.6,(3.6,0,2.5)),(80,(.95,-5.2+y_,2.1),(.6,0,2.3),28,5,(.2,.2,2.2)),(100,(.42,-1.15,1.62),(.02,.28,1.66),32,2.8,(0,.12,1.66)),
       (122,(-1.0,-6.6+y_,2.3),(-.9,0,2.5),28,5.6,(-.6,0,2.5)),(140,(-3.0,-5.2+y_,2.0),(-3.4,0,2.1),28,5,(-3.8,.2,2.)),(160,(-3.72,-1.45,1.72),(-3.02,.42,1.50),32,2.8,(-2.95,.20,1.50)),
       (190,(-3.2,-9.0+y_,2.2),(-2.0,0,3.4),27,5.6,(-2,0,3)),(223,(-1.2,-15.0,1.7) if not TALL else (-1.2,-21,1.7),(0,0,4.4) if not TALL else (0,0,4.6),27,5.6,(0,0,3))]
    C=cams(K,K,off=[(0,0,0)],offP=[(0,0,0)],clip=(.05,6000))
    def upd(f): C(f); v=[lerp(1.,-.6,ss(162,204,f)),lerp(1.,-.6,ss(102,136,f)),lerp(1.,-.6,ss(43,78,f))]; opened(v); R.wallsink(lerp(-1.6,4.6,ss(188,221,f))); [setattr(l.data,'energy',420*max(0,q)) for l,q in zip(LK,v)]
    go(N,upd)
{'close':close,'facade':facade,'hub':hub,'tour':tour}[SHOT]()
