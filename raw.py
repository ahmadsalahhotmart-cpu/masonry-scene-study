# raw: from a pinch of dust up to the two heaps, black volcanic scoria and grey crushed stone. mix: inside the drum while everything tumbles and turns wet.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from base import *
def raw():
    N=122; rng=np.random.default_rng(4); GL=Vector((-1,-.10,.34)); kit.sky('klippad_sunrise_2',.70,-79,seen=.85); sun_from(GL,11,'ffc890',.7); nk=area('NearK',(-1.1,-1.5,.75),(-.1,-.8,.05),9,'ffdcb0',.35)
    ridge('Gr',-420,420,-60,520,120,120,lambda u,v:-.004+.35*noise2(u*.05,v*.05,2)*vss(7,60,np.hypot(u,v)),soil('Gd','dry_ground_rocks',2.4,(.92,.84,.76),.05,.7))
    def H(x,y): 
        w=.05*noise2(np.asarray(x)*1.3,np.asarray(y)*1.3,6); a=1.02-np.hypot(x+.98,(y-.55)*1.0)*.66; b=.98-np.hypot(x-.72,(y-.62))*.66; k=.05; return np.maximum(-.06,k*np.log(np.exp((a+w)/k)+np.exp((b+w)/k)))+.022*noise2(x*4,y*4,3)
    n=16000 if LQ else 95000; near=rng.random(n)<.36; x=np.where(near,rng.uniform(-.85,.75,n),np.where(rng.random(n)<.60,rng.uniform(-2.75,-.1,n),rng.uniform(-.1,2.6,n))); y=np.where(near,rng.uniform(-1.12,.2,n),rng.uniform(-1.25,1.3,n)); side=(x+.10*noise2(y*3,x*3,9)*2+.12)<0; s=np.where(near,.0080,.0135)*(.45+1.25*rng.random(n)**2.2)*(1.6 if LQ else 1); hz_=H(x,y); keep=(hz_>.012)|(rng.random(n)<.10*np.exp((hz_-.0)*9)); x,y,side,s,near=x[keep],y[keep],side[keep],s[keep],near[keep]; z=np.maximum(H(x,y),0)
    g=G('CoreM'); P=g.n('NewGeometry').outputs['Position']; px,py,_=g.xyz(P); a_=tmap(g,P,1/.75); d_=g.n('RGBToBW',{0:tx(g,'gravel_stones','Diffuse',a_,False)}).outputs[0]; h_=g.xyz(tx(g,'gravel_stones','Displacement',a_,False))[0]; f_=g.rng(g.add(px,g.mul(g.noise(3,3,.6,v=P),.4)),.02,.16); g.bsdf(g.mix(1.,g.mix(f_,(.30,.27,.26),(3.0,2.8,2.6)),d_,'MULTIPLY'),0.,.95,g.bump(h_,.02,1.),spec=.2)
    ridge('Core',-3.2,3.2,-1.6,2.2,260,170,lambda u,v:np.where(H(u,v)>.004,H(u,v)-.012,-.05),g.m)
    V=[stone_mesh(i,3,.42,6) for i in range(6)]; G_=[stone_mesh(20+i,3,.24,13) for i in range(6)]; vm=stone_mat('Scoria',(.018,.014,.013),(.070,.038,.030),1.,.92,.14); gm=[stone_mat('Grey',(.24,.235,.225),(.50,.485,.46)),stone_mat('Grey2',(.34,.29,.23),(.56,.50,.42))]
    for nm,me,m,k in(('SV',V,vm,side),('SG',G_,gm,~side)):
        q=k.sum(); w=Swarm(nm,me,m,int(q),3); w.set(np.stack([x[k],y[k],z[k]+s[k]*.35],1),rng.uniform(0,6.28,(q,3)),s[k])
    # two streams keep feeding the heaps
    M=900; ph=rng.random(M); sd=rng.random(M)<.5; X0=np.where(sd,-.98,.72)+rng.normal(0,.035,M); Y0=.55+rng.normal(0,.035,M); ks=.012*(.6+rng.random(M)); R0=rng.uniform(0,6.28,(M,3)); fs=[Swarm('FV',V,vm,M,5),Swarm('FG',G_,gm,M,6)]
    du=Dust('Dust',46,dustmat('DustM','f6d6ae',.16)); dp=rng.random((46,5)); fl=Dust('Mote',420,dustmat('MoteM','ffd9a8',.9,1.2)); mp=rng.random((420,4))
    C=cams([(0,(-.10,-1.17,.075),(-.10,-.80,.055),62,2.0,(-.10,-.97,.045)),(16,(-.16,-1.45,.17),(-.10,-.4,.14),50,2.4,(-.1,-.75,.08)),(38,(-.18,-2.75,.52),(-.12,.3,.42),34,4,(-.1,-.2,.3)),(55,(-.12,-3.35,.62),(-.12,.4,.47),32,5.6,(-.1,0,.4))],
           [(0,(-.10,-1.17,.075),(-.10,-.80,.055),52,2.0,(-.10,-.97,.045)),(16,(-.16,-1.45,.17),(-.10,-.4,.14),42,2.4,(-.1,-.75,.08)),(38,(-.18,-3.2,.62),(-.12,.3,.50),34,4,(-.1,-.2,.3)),(55,(-.12,-4.3,.78),(-.12,.4,.62),36,5.6,(-.1,0,.4))],off=[(0,0,0),(30,.12,0),(55,.13,0)],offP=[(0,0,0),(30,0,-.10),(55,0,-.12)])
    def upd(f):
        t=f/25; C(f); nk.data.energy=26*(1-ss(18,40,f)); q=np.mod(ph+f/28,1); d=.5*6.5*(q*.72)**2; top=2.55; Z=top-d; end=H(X0,Y0); Z=np.maximum(Z,end)
        P=np.stack([X0,Y0,Z],1); rr_=R0+q[:,None]*14
        fs[0].set(P,rr_,np.where(sd,ks,0)); fs[1].set(P,rr_,np.where(sd,0,ks))
        a=np.mod(dp[:,0]+t*(.05+.08*dp[:,1]),1); du.set(np.stack([np.where(dp[:,4]<.5,-.98,.72)+(dp[:,2]-.5)*(.5+2*a),.55+(dp[:,3]-.5)*(.4+1.2*a)-.3*a,.95+a*.5*(dp[:,1]-.2)],1),(.12+.40*a)*(np.minimum(1,(1-a)*4)))
        fl.set(np.stack([-1.6+3.2*mp[:,0]+.05*t*mp[:,1],-2.6+3*mp[:,1],.03+1.1*np.mod(mp[:,2]+t*.02,1)],1),.0011+.0022*mp[:,3]**3)
    go(N,upd,{'raw':(55,{'volcanic':(-.98,.1,.80),'grey':(.72,.1,.78)})})
def mix():
    N=104; rng=np.random.default_rng(8); grad('0b0f12','11161a','050505',.10); R=.78
    st=G('Steel'); P=st.P; n=st.noise(6,7,.7); sc_=st.noise(3,6,.7,st=(1,14,1)); cake=st.rng(st.noise(9,8,.72,dist=.5),.50,.60); c=st.mix(st.rng(n,.3,.7),(.22,.21,.20),(.46,.44,.41)); c=st.mix(st.mul(cake,.92),c,(.36,.345,.32)); st.bsdf(c,st.sub(.95,st.mul(cake,.95)),st.add(.26,st.add(st.mul(cake,.55),st.mul(sc_,.15))),st.bump(st.add(st.mul(cake,.006),st.mul(sc_,.0012)),1.,.9))
    drum=D.objects.new('Drum',None); sc.collection.objects.link(drum); th=np.linspace(0,2*np.pi,97)[:-1]; ys=[(-.98,.0),(-.95,.40),(-.9,.62),(-.55,R),(.75,R),(1.25,.40),(1.34,.40),(1.34,.44)]; V=[(r*math.cos(a),y,r*math.sin(a)) for y,r in ys for a in th]; F=[(j*96+i,(j+1)*96+i,(j+1)*96+(i+1)%96,j*96+(i+1)%96) for j in range(len(ys)-1) for i in range(96)]; o=mesh('Shell',V,F,st.m); o.data.set_sharp_from_angle(angle=.35); o.parent=drum
    for k in range(6):      # helical blades
        a0=k*math.pi/3; V=[];m=26
        for i in range(m):
            y=-.7+1.75*i/(m-1); a=a0+1.0*i/(m-1); ro=R if y<.75 else R-(y-.75)*.76; ri=ro-.17
            for r_ in(ro,ri): V+=[(r_*math.cos(a)-.006*math.sin(a),y,r_*math.sin(a)+.006*math.cos(a)),(r_*math.cos(a)+.006*math.sin(a),y,r_*math.sin(a)-.006*math.cos(a))]
        F=[]; 
        for i in range(m-1): b=4*i; F+=[(b,b+4,b+6,b+2),(b+1,b+3,b+7,b+5),(b+2,b+6,b+7,b+3)]
        q=mesh(f'Blade{k}',V,F,st.m); q.parent=drum
    WET=0.
    def wetmat(nm,a,b,pores=0):
        m=stone_mat(nm,a,b,pores,.85,.0); nt=m.node_tree; p=bsdf(m); v=nt.nodes.new('ShaderNodeValue'); v.name='WET'; mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; l=p.inputs['Base Color'].links[0]; nt.links.new(l.from_socket,mx.inputs[6]); mx.inputs[7].default_value=(.085,.080,.074,1); mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=.86; nt.links.new(v.outputs[0],mu.inputs[0]); nt.links.new(mu.outputs[0],mx.inputs[0]); nt.links.new(mx.outputs[2],p.inputs['Base Color']); s=nt.nodes.new('ShaderNodeMath'); s.operation='MULTIPLY_ADD'; s.inputs[1].default_value=-.50; s.inputs[2].default_value=.88; nt.links.new(v.outputs[0],s.inputs[0]); nt.links.new(s.outputs[0],p.inputs['Roughness']); return m
    mats=[wetmat('W1',(.13,.125,.12),(.34,.33,.31)),wetmat('W2',(.02,.016,.015),(.075,.05,.04),1.),wetmat('W3',(.22,.19,.16),(.42,.37,.31))]; S=[stone_mesh(40+i,3,.3,9) for i in range(6)]
    n=6000 if LQ else 26000; ph=rng.random(n); lay=rng.random(n)**.7; yy=rng.uniform(-.75,.85,n); sp=.8+.4*rng.random(n); sz=.0125*(.5+1.3*rng.random(n)**2)*(1.5 if LQ else 1); jit=rng.normal(0,1,(n,3)); R0=rng.uniform(0,6.28,(n,3)); w=Swarm('Mass',S,mats,n,2)
    paste=ridge('Bed',-1,1,0,1,90,60,lambda u,v:u*0,mats[0]); bu,bv=np.meshgrid(np.linspace(0,1,90),np.linspace(-.8,.9,60))
    wt=Swarm('Water',[stone_mesh(77,2,.05,0)],mat('Wat','dfeff5',.02,0,Transmission_Weight=1.,IOR=1.33),1500,1); wp=rng.random((1500,4))
    area('Mouth',(0,1.6,.1),(0,0,0),70,'ffe0b8',.5); area('Lamp',(-.35,-.75,.45),(.2,.3,-.4),34,'cfe6ff',.18); area('Key',(.35,1.1,.30),(.1,-.1,-.4),40,'ffd7a2',.2)
    du=Dust('Dust',60,dustmat('DustM','e9ddca',.22)); dp=rng.random((60,5))
    C=cams([(0,(0,1.30,.05),(0,0,-.05),24,2.8,(0,.3,-.2)),(26,(-.12,.95,.16),(.08,-.1,-.16),20,3.5,(.1,.1,-.3)),(53,(-.16,.80,.22),(.10,-.35,-.20),19,5.6,(.1,-.05,-.3))],[(0,(0,1.30,.05),(0,0,-.05),17,2.8,(0,.3,-.2)),(53,(-.10,.80,.22),(.08,-.3,-.18),16,4,(.1,0,-.3))],off=[(0,0,0),(30,.08,0)],offP=[(0,0,0),(30,0,-.06)])
    def upd(f):
        t=f/25; C(f); drum.rotation_euler=(0,-f*math.pi/40*2/3,0); wet=float(ss(12,46,f)); [setattr(m.node_tree.nodes['WET'].outputs[0],'default_value',wet) for m in mats]
        u=np.mod(ph+t*.42*sp,1); a0,a1=math.radians(-128),math.radians(18); up=np.clip(u/.56,0,1); r=R-.03-.34*lay*np.sin(np.pi*np.clip(up*.86+.10,0,1))**.6; A=a0+(a1-a0)*up**.92; X=r*np.cos(A); Z=r*np.sin(A)
        q=np.clip((u-.56)/.44,0,1); xe,ze=(R-.03-.3*lay)*math.cos(a1),(R-.03-.3*lay)*math.sin(a1); xb,zb=(R-.05-.05*lay)*math.cos(a0),(R-.05-.05*lay)*math.sin(a0); fall=u>.56
        X=np.where(fall,xe+(xb-xe)*q**.9,X); Z=np.where(fall,ze+.10*np.sin(np.pi*np.minimum(1,q*1.6))+(zb-ze)*q**1.9,Z); rr2=np.hypot(X,Z); k=np.minimum(1,(R-.02)/np.maximum(rr2,1e-3)); sc2=.012+.030*fall
        w.set(np.stack([X*k+jit[:,0]*sc2,yy+jit[:,1]*.012,Z*k+jit[:,2]*sc2],1),R0+np.where(fall,u*16,0)[:,None],sz*(1-.25*wet))
        aa=math.radians(-122)+math.radians(128)*bu; dep=.27*np.sin(np.pi*np.clip(bu*.9+.06,0,1))**.7*(1+.12*np.sin(bv*9+t*5)); rr3=R-.01-dep+.02*noise2(bu*9+t*1.5,bv*7,5); paste.data.vertices.foreach_set('co',np.stack([rr3*np.cos(aa),bv,rr3*np.sin(aa)],-1).astype(np.float32).ravel()); paste.data.update()
        g=np.mod(wp[:,0]+t*1.6,1); on=(ss(10,18,f)*(1-ss(40,50,f))); wt.set(np.stack([-.15+.5*(wp[:,1]-.5)*(.2+g)+.10*g,.15+.9*(wp[:,2]-.5),.62-1.05*g**1.6],1),np.zeros((1500,3)),np.stack([.0022+.002*wp[:,3]]*2+[.010+.012*wp[:,3]],1)*on)
        a=np.mod(dp[:,0]+t*.25,1); du.set(np.stack([(dp[:,1]-.5)*1.1,-.6+1.5*dp[:,2],-.35+.8*a],1),(.08+.25*a)*np.minimum(1,(1-a)*3)*max(0,1-1.5*wet))
    go(N,upd,{'mix':(53,{'water':(-.12,.15,.25),'mass':(.30,0,-.38)})})
{'raw':raw,'mix':mix}[SHOT]()
