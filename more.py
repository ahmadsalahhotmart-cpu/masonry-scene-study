# more.py : beam (two beams, one with steel and one without, loaded until one breaks) | nail (macro: a nail goes home in three blows) | deck (a whole slab form rises on its props)
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from stories import *; from turn_parts import smooth
r=np.random.default_rng(17)
BL,BW,BT,BSX,CXX=1.70,.24,.135,.75,.03
def jag(y,z): y=np.asarray(y,float); z=np.asarray(z,float); return CXX+.016*noise2(y*21+3,z*21,4,3)+.006*noise2(y*80,z*80+7,6,3)+.10*(z-BT/2)*.35
def beam_half(nm,s,m,y0=0.,z0=0.):
    """one side of the beam, from its end to the broken face; both sides share the same broken face, so before the break nothing shows"""
    V=[];F=[]; nu,ny,nz=64,26,14
    def grid(f,a,b):
        k=len(V); [V.append(f(i/(a-1),j/(b-1))) for i in range(a) for j in range(b)]; F.extend([(k+i*b+j,k+(i+1)*b+j,k+(i+1)*b+j+1,k+i*b+j+1) for i in range(a-1) for j in range(b-1)])
    def p(u,y,z): x=lerp(s*BL/2,float(jag(y,z)),u); e=.0; return (x,y,z)
    Y_=lambda v:-BW/2+BW*v; Z_=lambda v:BT*v; uu=lambda u:1-(1-u)**1.6
    grid(lambda u,v:p(uu(u),Y_(v),0),nu,ny); grid(lambda u,v:p(uu(u),Y_(v),BT),nu,ny); grid(lambda u,v:p(uu(u),-BW/2,Z_(v)),nu,nz); grid(lambda u,v:p(uu(u),BW/2,Z_(v)),nu,nz); grid(lambda u,v:p(0,Y_(u),Z_(v)),ny,nz); grid(lambda u,v:p(1,Y_(u),Z_(v)),ny,nz)
    me=D.meshes.new(nm); me.from_pydata(V,[],F); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); me.shade_smooth(); me.set_sharp_from_angle(angle=.7); return ob(nm,me,m)
def crackline(nm,fx,m,n=26):
    """a hairline that climbs the front face"""
    o=mesh(nm,np.zeros((n*2,3)).tolist(),[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n-1)],m,smooth=False); z=np.linspace(0,1,n)
    def upd(h,w):
        q=z*max(h,1e-4); x=fx(q); k=w*(1-z)**.5*np.clip(h/BT*4,0,1); V=np.zeros((n*2,3)); V[0::2,0]=x-k/2; V[1::2,0]=x+k/2; V[:,1]=-BW/2-.0007; V[0::2,2]=V[1::2,2]=q; o.data.vertices.foreach_set('co',V.astype(np.float32).ravel()); o.data.update(); o.hide_render=h<=1e-3
    return o,upd
def beam():
    N=66; BR=40; PL.under(); S=np.load(os.path.join(HERE,'beam.npz')); SM,SP=S['m'],S['p']; FI=.0045 if LQ else .0032
    A=((-1.08,0.,2),(1.08,0.,2)) if not TALL else ((0.,0.,2),(.10,1.25,7)); cem=concrete('Cem','cement',True); bmk=concrete('Our','cement',True,mark=True,fix=.42); me=block_mesh('3',FI); bc=smooth('BeamC',(.29,.285,.272),(.45,.44,.42)); ck=mat('Crk','0b0a09',1.); HB=[]; ROOT=[]
    for x0,y0,n in A:
        h=D.objects.new('Rt',None); sc.collection.objects.link(h); h.location=(x0,y0,n*.2115); ROOT.append(h)
        for s in(-1,1):
            for k in range(n): o=inst(me,cem,(x0+s*BSX,y0,.1+k*.2115+.003),(0,0,math.pi/2+r.normal(0,.012)),name='Pier')
    K=Kit(); [K.box(x0+s*BSX-.095,x0+s*BSX+.095,y0-.19,y0+.19,k*.2115-.009,k*.2115+.004) for x0,y0,n in A for s in(-1,1) for k in range(1,n+1)]; K.make('Mo',mat('MoM','8b867c',.95),smooth=False)
    H1=[beam_half(f'P{i}',s,bc) for i,s in enumerate((-1,1))]; [setattr(o,'parent',ROOT[0]) for o in H1]; R1=[beam_half(f'R{i}',s,bc) for i,s in enumerate((-1,1))]; [setattr(o,'parent',ROOT[1]) for o in R1]
    bm=barm('BA',.35); rb=rebar(2.04,.0095,14,True); st=[inst(rb,bm,(0,y,z),(i*1.3,0,0),name='Bar') for i,(y,z) in enumerate(((-.082,.030),(-.028,.030),(.028,.030),(.082,.030),(-.078,.105),(.078,.105)))]; [setattr(o,'parent',ROOT[1]) for o in st]
    c0,u0=crackline('Ck',lambda z:jag(np.full_like(z,-BW/2),z),ck); c0.parent=ROOT[0]; HL=[]
    for i,x in enumerate((-.36,-.17,.02,.21,.39)): o,u=crackline(f'H{i}',lambda z,x=x,i=i:x+.007*noise2(z*60+i*9,z*0+i,3,3)+(.0-x)*z*.5,ck,18); o.parent=ROOT[1]; HL.append(u)
    B=[]      # the load: the same twelve blocks on both
    for q in(0,1):
        for i in range(12): o=inst(me,bmk if i==(9 if q==0 else 10) else cem,(0,0,0),name='Ld'); B.append((o,q,i))
    order=[1,2,0,3,5,6,4,7,9,10,8,11]; t_={b:2+2.55*j for j,b in enumerate(order)}; rn=r.normal(0,1,(24,4))
    k=900; cp=r.random((k,7)); ch=Swarm('Chips',[stone_mesh(60+i,2,.35,8) for i in range(4)],stone_mat('Grain',(.15,.148,.143),(.40,.38,.35),0,.85,0.),k,1); du=Dust('Dust',110,dustmat('DustM','ddd0bd',.09)); dp=r.random((110,6)); X0,Y0,n0=A[0]; hh=n0*.2115
    C=cams([(0,(-1.55,-5.6,1.34),(-.08,0,.70),33,2.6,(0,-.1,.6)),(BR,(-1.35,-5.05,1.20),(-.10,0,.68),33,2.6,(0,-.1,.6)),(65,(-1.28,-4.9,1.14),(-.12,0,.66),33,2.6,(0,-.1,.6))],[(0,(-.80,-4.3,1.75),(.02,.4,1.12),29,3.2,(0,.2,.9)),(BR,(-.66,-3.85,1.62),(.02,.4,1.12),29,3.2,(0,.2,.9)),(65,(-.60,-3.7,1.56),(.02,.4,1.10),29,3.2,(0,.2,.9))],off=[(0,.115,0)],offP=[(0,0,-.12)])
    def upd(f):
        C(f); g=max(0.,(f-BR)/25); kit.CAM.location+=Vector((math.sin(f*2.9),0,math.cos(f*3.7)))*(.012*math.exp(-g*7)*(g>0)); i=min(len(SM)-1.001,max(0.,f-BR)); a=int(i); w=i-a; M=SM[a]*(1-w)+SM[a+1]*w if g>0 else None; pr=ss(4,BR,f); sag=.0075*pr
        for j,o in enumerate(H1): o.matrix_local=(Matrix.Translation((0,0,-hh))@Matrix(M[j].tolist())@Matrix.Translation((0,0,hh))) if g>0 else Matrix.Translation((0,0,-.0022*ss(26,BR,f)))
        for o in R1: o.location=(0,0,0)
        u0(BT*1.02*ss(27,BR,f) if g<=0 else 0,.0030); [u(BT*(.58-.10*abs(q-2))*ss(20+3*abs(q-2),44,f),.0010) for q,u in enumerate(HL)]
        for b,(o,q,i_) in enumerate(B):
            x0,y0,n=A[q]; P=Matrix(SP[i_].tolist()); up=Matrix.Translation((x0,y0,n*.2115-.423)); t0=t_[i_]+q*.8; k_=cl((f-t0)/8); e=(1-k_)**1.7; o.hide_render=k_<=0
            if q==0 and g>0: o.matrix_world=Matrix.Translation((x0,y0,0))@Matrix(M[2+i_].tolist())@P
            else: o.matrix_world=Matrix.Translation((.10*e*rn[b,0],.06*e*rn[b,1],1.25*e-(.0020*ss(26,BR,f) if q==0 else .004*pr)+.006*math.sin(math.pi*cl((f-t0-8)/4))))@up@P@Matrix.Rotation(.22*e*rn[b,2],4,'Y')@Matrix.Rotation(.18*e*rn[b,3],4,'X')
        q=np.maximum(0,g-.05*cp[:,5]); v=np.stack([(cp[:,1]-.5)*2.2,(cp[:,2]-.62)*2.0,.1+1.1*cp[:,4]],1); p=np.stack([X0+CXX+(cp[:,1]-.5)*.10,Y0+(cp[:,2]-.5)*.2,hh+BT*cp[:,3]],1)+v*q[:,None]; p[:,2]-=4.9*q*q; p[:,2]=np.maximum(p[:,2],.004); ch.set(p,cp[:,:3]*6+np.minimum(q,.4)[:,None]*20*cp[:,3:6],(.0016+.011*cp[:,6]**5)*(g>0))
        aa=np.clip(g*1.25-.10*dp[:,5]-.18*(dp[:,0]>.45),0,1); low=dp[:,0]>.45; an=dp[:,1]*6.283; du.set(np.stack([X0+CXX+np.where(low,np.cos(an)*(.15+.8*aa),(dp[:,1]-.5)*(.2+.5*aa)),Y0+np.where(low,np.sin(an)*(.12+.6*aa)-.1,-.10-.25*aa*dp[:,2]),np.where(low,.05+.35*aa*dp[:,3],hh+.10*(dp[:,3]-.3)-.10*aa)],1),(.05+.42*aa**.7)*(aa>0)*(1-aa)**.5)
    go(N,upd,{'beam':(0,{'plain':(A[0][0],A[0][1]-.1,A[0][2]*.2115-.10),'steel':(A[1][0],A[1][1]-.1,A[1][2]*.2115-.10)}),'beamed':(65,{'plain':(A[0][0],A[0][1]-.1,A[0][2]*.2115-.10),'steel':(A[1][0],A[1][1]-.1,A[1][2]*.2115-.10)})})
def hammer():
    H=D.objects.new('Hm',None); sc.collection.objects.link(H); st=S_.castm('HmS',(.11,.11,.115),(.32,.32,.33),.92,.30,60,(.62,.61,.60)); K=Kit()      # origin: the middle of the striking face, face looks down
    prof=[(0,0),(.0118,0),(.0132,.0014),(.0132,.013),(.0108,.017),(.0100,.028),(.0125,.034)]; o=lathe('HmF',prof,(0,0,0),st,48); o.parent=H; K.box(-.0125,.0145,-.0115,.0115,.033,.058); K.prism([(-.0115,.056),(.0115,.056),(.0125,.080),(.0150,.104),(.0055,.112),(-.0055,.112),(-.0150,.104),(-.0125,.080)],-.010,.0105,'x'); o=S_.cast('HmB',K,st,.0011,4); o.parent=H
    g=G('Hick'); n=g.noise(8,6,.65,st=(.08,1,1)); g.bsdf(g.mix(g.rng(n,.3,.7),(.36,.20,.09),(.62,.42,.22)),0.,.42,g.bump(g.noise(60,4,.7,st=(.04,1,1)),.0004),spec=.5,coat=.25); K=Kit(); X=np.linspace(-.016,.36,40); R_=lambda x:.0100+.0045*vss(.16,.30,x)-.0016*vss(.02,.12,x)*(1-vss(.14,.26,x)); m=28; V=[(x,.80*R_(x)*math.cos(2*math.pi*j/m),.0455+1.18*R_(x)*math.sin(2*math.pi*j/m)) for x in X for j in range(m)]; K.add(V,[(a*m+j,a*m+(j+1)%m,(a+1)*m+(j+1)%m,(a+1)*m+j) for a in range(len(X)-1) for j in range(m)]+[tuple(range(m))[::-1],tuple(range((len(X)-1)*m,len(X)*m))]); o=K.make('HmH',g.m); o.parent=H; return H
def nail():
    N=62; dawn(.58,150,5.6,far=False); slab(-.30,5,-4,5); L_=.085; W=S_.timber('Bd',[(-.62,.62,-.150+i*.103,-.150+i*.103+.100,-.022,0) for i in range(4)],val=1.18,sat=.60); S_.timber('Js',[(x-.048,x+.048,-.60,.60,-.120,-.0225) for x in(-.40,0,.40)],val=1.0,sat=.72,seed=5); nm=S_.wirem('NlM',(.40,.43,.48),(.76,.79,.84),.20); me=S_.nail(L_,.0023).make('Nl0',nm).data; D.objects.remove(D.objects['Nl0'])
    [inst(me,nm,(x+r.normal(0,.002),y,.0009),(math.pi,0,r.uniform(0,6)),name='Dn') for x in(-.40,0,.40) for y in(-.125,-.075,.028,.080,.130,.185) if not(x==0 and y in(.028,))]      # already home
    for i in range(16): a=r.uniform(0,6.28); q=.10+.16*r.random(); inst(me,nm,(-.17+.07*r.normal(),-.02+.06*r.normal(),.0045+.004*(i%3)),(math.pi/2+r.normal(0,.03),0,a),name='Ls')
    A=D.objects.new('Nh',None); sc.collection.objects.link(A); n=inst(me,nm,(0,0,0),(math.pi,0,0),name='Nail'); n.parent=A; H=hammer(); T_=(20,33,46); HZ=(.074,.047,.019,.0010); y0=.028
    k=500; cp=r.random((k,7)); cr=Swarm('Chip',[stone_mesh(60+i,2,.3,7) for i in range(3)],stone_mat('ChM',(.30,.21,.11),(.70,.52,.31),0,.9,0.),k,1); du=Dust('Dust',36,dustmat('DustM','e0c69c',.06)); dp=r.random((36,5))
    C=cams([(0,(-.235,-.330,.150),(0,.01,.045),50,2.8,(0,y0-.003,.055)),(46,(-.185,-.270,.105),(0,.018,.026),52,2.8,(0,y0-.003,.015)),(61,(-.175,-.262,.110),(0,.022,.014),52,2.8,(0,y0-.003,.002))],[(0,(-.21,-.42,.21),(0,.01,.050),44,2.8,(0,y0-.003,.055)),(46,(-.165,-.35,.16),(0,.018,.030),46,2.8,(0,y0-.003,.015)),(61,(-.155,-.34,.165),(0,.022,.018),46,2.8,(0,y0-.003,.002))],off=[(0,0,0)],offP=[(0,0,0)])
    def head(f):
        if f<9: return HZ[0]+.30*(1-cl(f/9))**1.6
        z=HZ[0]
        for i,t in enumerate(T_): z=lerp(z,HZ[i+1],eo(t,t+1.6,f,2))
        return z
    def upd(f):
        C(f); z=head(f); sh=sum(math.exp(-(f-t)*.55)*math.sin((f-t)*2.6) for t in T_ if f>=t); kit.CAM.location+=Vector((0,0,.0011*sh)); A.location=(0,y0,z); q=1-cl(f/9); A.rotation_euler=(.35*q+.012*sh,.25*q+.035*(1-ss(T_[0],T_[1],f)),0); a=0.
        lift=math.radians(62); a=lift
        for i,t in enumerate(T_):
            if f>=t-7: a=lift*(1-cl((f-(t-7))/7)**2.2)
            if f>=t: a=lift*(.96 if i<2 else 1.5)*ss(t+.8,t+(6 if i<2 else 14),f)
        if f<T_[0]-7: a=lift*(1+.25*(1-ss(4,T_[0]-7,f)))
        pv=Vector((.335,y0,z+.0455)); H.matrix_world=Matrix.Translation(pv)@Matrix.Rotation(a,4,'Y')@Matrix.Translation((-.335,0,-.0455)); H.scale=(1,1,1)
        i=np.searchsorted(T_,f,side='right')-1; g_=0. if i<0 else (f-T_[i])/25; on=i>=0; an=cp[:,1]*6.283; sp=(.25+.9*cp[:,2]); qk=np.maximum(0,g_-.02*cp[:,0]); p=np.stack([np.cos(an)*(.004+sp*qk*.35),y0+np.sin(an)*(.004+sp*qk*.35),.001+(.35+.75*cp[:,3])*qk*.75-4.9*qk*qk],1); p[:,2]=np.maximum(p[:,2],.0006); cr.set(p,cp[:,:3]*6+np.minimum(qk,.2)[:,None]*30,(.0003+.0015*cp[:,4]**3)*(on and cp[:,5]<.45+.2*max(i,0)))
        aa=np.clip(g_*2.4-.25*dp[:,0],0,1); an=dp[:,1]*6.283; du.set(np.stack([np.cos(an)*(.006+.05*aa),y0+np.sin(an)*(.006+.05*aa),.003+.022*aa*dp[:,2]],1),(.006+.035*aa)*(aa>0)*on*(1-aa)**.7)
    go(N,upd,{'nail':(61,{'nail':(0,y0,.0)})})
def deckform():
    N=148; CR,HZ_=PL.district(); fr=FR(); red=S_.redm(); H_=2.55; px=np.arange(-2.8,2.81,.80); py=np.arange(0.,4.81,.96); K=Kit(); K.bar((0,0,.006),(0,0,1.62),.030,20); K.bar((0,0,1.56),(0,0,1.66),.041,20); K.bar((0,0,1.6),(0,0,H_),.0235,18); K.box(-.075,.075,-.075,.075,0,.007); K.box(-.075,.075,-.075,.075,H_-.007,H_); [K.box(-.075,.075,s*.075-.004,s*.075+.004,H_-.004,H_+.055) for s in(-1,1)]; K.bar((-.10,0,1.72),(.10,0,1.72),.007,10); o=K.make('Prop',red); pm=o.data; D.objects.remove(o); n=len(px)*len(py); PR=Swarm('Pr',[pm],red,n,2); P0=np.array([(x+r.normal(0,.012),y+r.normal(0,.012),0.) for y in py for x in px]); R0=np.stack([r.normal(0,.004,n),r.normal(0,.004,n),r.uniform(0,3.1,n)],1); tp=np.array([1+j*4.4+abs(i-3.5)*.9 for j in range(len(py)) for i in range(len(px))]); rp=r.normal(0,1,(n,4))
    B1=S_.timber('Bm',[(-2.75,2.75,-.048,.048,-.048,.048)]*len(px),val=1.05,sat=.70); B2=S_.timber('Jo',[(-3.1,3.1,-.045,.045,-.045,.045)]*13,val=1.12,sat=.66,seed=3); yb=np.linspace(-.35,5.15,13); L1=[(o,Matrix.Translation((x,2.40,H_+.049))@Matrix.Rotation(math.pi/2,4,'Z'),30+i*1.7) for i,(o,x) in enumerate(zip(B1,px))]; L2=[(o,Matrix.Translation((r.normal(0,.03),y,H_+.144)),43+i*1.3) for i,(o,y) in enumerate(zip(B2,yb))]
    g=G('Fg'); nn=g.noise(3,6,.6); fi=g.noise(120,3,.6); sr=g.rng(g.noise(5,5,.8,st=(1,14,1)),.62,.70); g.bsdf(g.mix(g.mul(sr,.35),g.mix(g.rng(nn,.3,.7),(.018,.085,.022),(.030,.125,.034)),(.10,.22,.10)),0.,g.add(.36,g.mul(sr,.25)),g.bump(g.add(fi,g.mul(sr,-1.)),.00025),spec=.5,coat=.22,coat_r=.38); K=Kit(); K.box(-.608,.608,-1.218,1.218,0,.018); q=K.make('Pl',g.m,.001); pl=q.data; D.objects.remove(q); SH=[]
    for j in range(2):
        for i in range(5): SH.append(((i-2)*1.22,1.02+(j)*2.44+.16,H_+.190,57+(i+j*5)*2.35))
    PLY=[inst(pl,g.m,name='Sh') for _ in SH]; rs=r.normal(0,1,(10,4)); bm=barm('BA',.45); vm=rebar(1.0,.0085,10,True)
    for x in(-3.45,3.45):
        for y in(-.2,5.0): box('Co',x-.2,x+.2,y-.2,y+.2,0,H_+.12,fr,.010); [inst(vm,bm,(x+a,y+b,H_+.45),(0,math.pi/2,0)) for a in(-.14,0,.14) for b in(-.14,0,.14) if a or b]
    du=Dust('Dust',96,dustmat('DustM','d9c1a4',.05)); dp=r.random((96,5))
    C=cams([(0,(-2.35,-2.7,.55),(.1,1.2,1.15),27,5.6,(-.6,.2,1.)),(44,(-2.75,-3.9,1.75),(.05,1.4,1.75),28,6,(-.4,.4,1.8)),(89,(-3.35,-5.0,4.75),(.15,1.75,2.35),30,7,(0,.8,2.7))],[(0,(-1.6,-3.9,.7),(.1,1.2,1.5),25,5.6,(-.6,.2,1.)),(44,(-1.9,-5.4,2.2),(.05,1.4,1.9),26,6,(-.4,.4,1.8)),(89,(-2.2,-6.6,6.0),(.1,1.9,2.2),27,7,(0,.8,2.7))],off=[(0,0,0),(55,.02,0),(89,.10,0)],offP=[(0,0,-.03),(55,0,-.04),(89,0,-.10)],rest=True)
    def upd(f):
        C(f); HZ_.set(HZ_.P+np.array([.03*f,0,0]),HZ_.K); [setattr(e,'rotation_euler',(0,0,a+.0010*f*s)) for (e,_,_),a,s in zip(CR,(.5,2.7,-.4,3.6),(1,-1,1,-1))]; k=np.clip((f-tp)/13,0,1); e=(1-k)**2.1; b=.010*np.sin(np.pi*np.clip((f-tp-13)/5,0,1)); PR.set(P0+np.stack([.10*e*rp[:,0],.10*e*rp[:,1],2.6*e+b],1),R0+np.stack([.10*e*rp[:,2],.10*e*rp[:,3],1.5*e],1),(k>0)*1.)
        for i,(o,M,t0) in enumerate(L1+L2): k_=cl((f-t0)/14); e_=(1-k_)**2; s=(-1)**i; o.hide_render=k_<=0; o.matrix_world=Matrix.Translation((0,-1.2*e_ if i<len(L1) else 0,1.9*e_+.008*math.sin(math.pi*cl((f-t0-14)/5))))@M@Matrix.Rotation(.10*e_*s,4,'Y')@Matrix.Rotation(.12*e_*s,4,'Z')
        for i,(o,(x,y,z,t0)) in enumerate(zip(PLY,SH)): k_=cl((f-t0)/15); e_=(1-k_)**2.2; o.hide_render=k_<=0; o.location=(x+.0009*rs[i,3],y,z+2.2*e_); o.rotation_euler=(.16*e_*rs[i,0]-.25*e_,.14*e_*rs[i,1],.20*e_*rs[i,2])
        q=np.clip((f-np.repeat(tp,2)-12)/20,0,1); an=dp[:,0]*6.283; Q=np.repeat(P0,2,0); du.set(Q+np.stack([np.cos(an)*(.08+.30*q),np.sin(an)*(.08+.30*q),.04+.16*q*dp[:,1]],1),(.06+.34*q)*(q>0)*(q<1)*(1-q)**.7)
    go(N,upd,{'deck':(99,{'prop':(-2.0,0,1.6),'ply':(0,1.2,H_+.2),'wood':(-2.8,-.35,H_+.05)})})
{'beam':beam,'nail':nail,'deck':deckform}[SHOT]()
