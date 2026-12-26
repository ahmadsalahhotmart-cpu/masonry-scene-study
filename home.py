# home (intro): a quiet room at night; the plaster opens and shows the block everyone leans on; the camera goes into it. night: the same room at the end, pulling away from the wall.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from base import *
import yardkit as Y
FI=.0034 if LQ else .0020; ROW=.2115; CX,CZ=-.205,.112+5*ROW
def art(e):
    """Layered desert ridges, printed, in the empty frame."""
    bpy.context.view_layer.update(); B=np.array([list(o.matrix_world@Vector(c)) for o in kids(e) if o.type=='MESH' and not o.hide_render for c in o.bound_box]); a,b=B.min(0),B.max(0); w,h=(b-a)[[0,2]]
    g=G('Art'); u,v,_=g.xyz(g.tc.outputs['UV']); c=g.mix(v,(.72,.50,.34),(.80,.72,.58))
    for i,(y,k,col) in enumerate(((.62,.22,(.50,.36,.27)),(.50,.26,(.20,.30,.29)),(.36,.24,(.055,.17,.155)),(.20,.20,(.018,.050,.048)))): t=g.add(y,g.mul(g.sub(g.noise(2.2+i*.7,6,.55,v=g.vec(u,i*3.7,0.)),.5),k*1.6)); c=g.mix(g.rng(g.sub(t,v),0.,.006),c,col)
    d=g.ma('SQRT',g.add(g.ma('POWER',g.sub(u,.64),2.),g.ma('POWER',g.mul(g.sub(v,.76),h/w),2.))); c=g.mix(g.mul(g.rng(d,.092,.088),g.rng(v,.60,.64)),c,(.78,.30,.10)); g.bsdf(c,0.,.55,spec=.4)
    m=.135*w; y=a[1]-.0015; o=mesh('ArtP',[(a[0]+m,y,a[2]+m),(b[0]-m,y,a[2]+m),(b[0]-m,y,b[2]-m),(a[0]+m,y,b[2]-m)],[(0,1,2,3)],g.m); uv=o.data.uv_layers.new(); [setattr(uv.data[i],'uv',q) for i,q in enumerate(((0,0),(1,0),(1,1),(0,1)))]; print('ART',a.round(3),b.round(3))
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
    pl=paintw('PlS','painted_plaster_wall',2.1,(1.50,1.48,1.36),.0022); floor('Pq',-3.4,3.4,-6.6,0,kit.pbr('Fl','herringbone_parquet',1/1.45,coord='World',rough=.62,val=.95,sat=.85),0.); box('Ceil',-3.4,3.4,-6.4,0,2.95,3.05,pl); box('RW',3.3,3.4,-6.4,0,0,3,pl); box('Skt',-3.3,3.3,-.035,-.012,0,.09,mat('SkM','3a2b20',.4),.004)
    X=-3.3; box('LWa',X-.2,X,-.65,0,0,3,pl); box('LWb',X-.2,X,-6.4,-3.7,0,3,pl); box('LWc',X-.2,X,-3.7,-.65,0,.42,pl); box('LWd',X-.2,X,-3.7,-.65,2.62,3,pl); fr=mat('WinF','1b1d1f',.35,.7); [box(f'Wf{i}',X-.13,X-.07,y-.03,y+.03,.42,2.62,fr,.004) for i,y in enumerate((-3.67,-2.68,-1.68,-.68))]; [box(f'Wh{i}',X-.13,X-.07,-3.7,-.65,z-.03,z+.03,fr,.004) for i,z in enumerate((.45,2.59))]
    cu=kit.pbr('Curt','rough_linen',5.,tint='e6d8c2',trans=.42,sat=.5); 
    for i,(y0,y1) in enumerate(((-.72,-.10),(-4.35,-3.62))): grid(f'Cu{i}',120,14,lambda u,v,t,y0=y0,y1=y1:(X+.10+.035*np.sin(u*46+.8*np.sin(v*3))*(1-.25*v),y0+(y1-y0)*u,.03+2.75*v),cu)
    cyl('Rod',(X+.10,-2.2,2.80),.014,4.6,'Y',mat('Brass','8f6a34',.3,.95),24); rug=kit.pbr('Rug','caban',1/.42,coord='World',tint='b9c4bb',sat=.55,val=1.25,bump=3.,sheen=.25); [box(f'Fr{s}{i}',min(s*1.75-.25,s*1.75-.25+s*.05),max(s*1.75-.25,s*1.75-.25+s*.05),-3.0+.03*i+.008,-3.0+.03*i+.020,.002,.008,mat('Frg','d8cdb8',.95)) for s in(-1,1) for i in range(65)]; box('RugB',-2.0,1.5,-3.0,-1.05,0,.014,rug,.006)
    sx=-.45
    place('sofa_03',(sx,-.62,0),0); place('modern_coffee_table_02',(sx,-2.05,.012),0); place('side_table_01',(-2.12,-.55,0),0); place('potted_plant_01',(1.62,-.55,0),30,1.15); art(place('hanging_picture_frame_01',(1.62,-.03,1.62),0)); place('modern_arm_chair_01',(1.75,-1.9,0),-65); place('ceramic_vase_01',(sx-.32,-2.02,.42),0)
    lm=lathe('Lamp',[(.0,0),(.075,.0),(.082,.02),(.045,.06),(.035,.14),(.05,.20),(.02,.25),(.012,.30)],(-2.12,-.55,.56),mat('LampB','7a5a3a',.35),64); sh=fabric('Shade','f0dcb8',700,.75); lathe('ShadeO',[(.15,.27),(.105,.50)],(-2.12,-.55,.56),sh,72)
    LA=[point('LL',(-2.12,-.55,.93),30,'ffbe78',.045)]; cv=emit('Cove','ffc488',5); box('CoveB',-3.2,3.2,-.16,-.10,2.90,2.945,cv); LA.append(area('CoveL',(0,-.16,2.86),(0,-.02,1.2),34,'ffc084',5.8,.08)); LA.append(area('Fill',(1.6,-4.6,2.5),(-.3,-.3,.9),62,'ffdcb4',1.6)); LA.append(area('Moon',(-4.6,-2.2,2.6),(-.5,-1.6,.3),75,'7ea2ea',2.2)); key=area('Key',(-1.2,-1.0,2.3),(CX,.1,CZ),0,'fff0da',.35); return LV,LA,our,key,cv
def home():
    N=78; LV,LA,our,key,cv=room(); ey=CZ+.02; ho=CX-.0
    C=cams([(0,(.55,-5.1,1.42),(-.30,-.3,1.06),26,4,(-.3,-.5,1)),(30,(.10,-3.1,1.32),(CX,-.05,1.13),29,3.2,(CX,0,CZ)),(56,(CX+.10,-.95,CZ+.05),(CX,.05,CZ),34,2.8,(CX,.02,CZ)),(70,(ho,-.09,CZ+.005),(ho,.2,CZ),24,2.8,(ho,.06,CZ)),(77,(ho,.075,CZ),(ho,.3,CZ),20,4,(ho,.19,CZ))],[(0,(.10,-5.9,1.50),(-.35,-.3,1.15),26,4,(-.3,-.5,1)),(30,(0,-3.7,1.36),(CX,-.05,1.18),29,3.2,(CX,0,CZ)),(56,(CX+.08,-1.15,CZ+.05),(CX,.05,CZ),34,2.8,(CX,.02,CZ)),(70,(ho,-.09,CZ+.005),(ho,.2,CZ),24,2.8,(ho,.06,CZ)),(77,(ho,.075,CZ),(ho,.3,CZ),20,4,(ho,.19,CZ))],off=[(0,0,0)],offP=[(0,0,0)],clip=(.012,3000))
    n=1400; r=np.random.default_rng(5); cp=r.random((n,8)); cr=Swarm('Flake',[stone_mesh(60+i,2,.4,8) for i in range(4)],stone_mat('FlM',(.34,.31,.27),(.58,.52,.44),0,.9,0.),n,1); du=Dust('Dust',44,dustmat('DustM','e9d6b8',.16)); dp=r.random((44,6))
    def upd(f):
        C(f); t=f/25; g=lerp(-.42,1.05,ss(18,58,f)**.9); [setattr(l.outputs[0],'default_value',g) for l in LV]; key.data.energy=26*ss(24,48,f); a=cp[:,0]*6.283; rr_=1.0*np.sqrt(cp[:,1]); born=.80+1.55*rr_*(.8+.4*cp[:,2]); q=np.maximum(0,t-born); z=CZ+.76*rr_*np.sin(a)-4.9*q*q-.2*q; x=CX+rr_*np.cos(a)+.25*q*(cp[:,3]-.5); y=-.02-.55*q*cp[:,4]
        cr.set(np.stack([x,y,z],1),cp[:,2:5]*6+q[:,None]*14,(.002+.013*cp[:,6]**4)*(q>0)*(z>.02)); b=np.clip((t-.9-.9*dp[:,0])/1.7,0,1); du.set(np.stack([CX-.9+1.8*dp[:,1],-.08-.5*b*dp[:,2],CZ+.55*(dp[:,3]-.4)-.35*b],1),(.05+.34*b)*np.minimum(1,(1-b)*4)*(b>0))
    go(N,upd)
def night():
    N=64; LV,LA,our,key,cv=room(); [setattr(l.outputs[0],'default_value',-.6) for l in LV]
    C=cams([(0,(CX+.05,-.75,CZ+.05),(CX,0,CZ),34,3.2,(CX,0,CZ)),(63,(.75,-5.35,1.45),(-.25,-.3,1.10),26,5,(-.3,-.5,1))],[(0,(CX+.05,-.95,CZ+.05),(CX,0,CZ),34,3.2,(CX,0,CZ)),(63,(.10,-6.05,1.52),(-.35,-.3,1.16),26,5,(-.3,-.5,1))],off=[(0,0,0),(50,.10,0)],offP=[(0,0,0),(50,0,-.09)])
    def upd(f): C(f); g=lerp(.62,-.55,ss(2,34,f)); [setattr(l.outputs[0],'default_value',g) for l in LV]; key.data.energy=22*(1-ss(6,34,f))
    go(N,upd,{'night':(63,{'wall':(CX,0,CZ)})})
{'home':home,'night':night}[SHOT]()
