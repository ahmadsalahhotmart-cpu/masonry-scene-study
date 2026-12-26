# proj: the finished building steps back into a whole valley of white housing blocks and white tents, between bare granite hills, morning light.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from base import *
N=78; rng=np.random.default_rng(8); GL=Vector((-.8,.6,.16)); grad('4f86bd','f6dcc0','6a5644',1.1,(GL,'ffd2a0',3.,.86)); sun_from((-.80,.10,.40),13,'ffdcb0',.7); hz=(tuple(lin('d6c3b2')[:3]),3000,.95); rm=rock_mat('Rock',(.10,.072,.053),(.31,.22,.155),.05,hz)
def vy(y): return 26*np.sin(np.asarray(y)*.0062)                       # the valley bends gently
def land(u,v): d=np.abs(u-vy(v)); return -.4+vss(118,215,d)*rugged(u,v,21,.0075)*120+vss(190,600,d)*rugged(u,v,5,.0032)*190+vss(560,1000,v)*rugged(u,v,33,.004)*190
ridge('HillsN',-820,820,-160,1500,300,300,land,rm); ridge('Floor',-150,150,-160,1000,40,160,lambda u,v:0*u-.02,ground_mat('Fl',(.26,.225,.185),(.42,.375,.315),.12,.95,.6))
# --- housing block: white render, deep window bays, stair cores, roof plant
def bldg(nm,L,W,F):
    H=3.4; V=[];FA=[];M=[]
    def b(x0,x1,y0,y1,z0,z1,m):
        k=len(V); V.extend([(x,y,z) for z in(z0,z1) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))]); FA.extend([(k,k+1,k+5,k+4),(k+1,k+2,k+6,k+5),(k+2,k+3,k+7,k+6),(k+3,k,k+4,k+7),(k+4,k+5,k+6,k+7)]); M.extend([m]*5)
    b(-L/2+.45,L/2-.45,-W/2+.45,W/2-.45,0,F*H,1); nb=int(L/3.6); p=L/nb; nw=max(2,int(W/3.6)); pw=W/nw
    for f in range(F+1): b(-L/2,L/2,-W/2,W/2,f*H-.42 if f else 0,f*H+.62 if f<F else F*H+1.0,0)
    for i in range(nb+1): x=-L/2+i*p; wd=.55 if i%4 else 1.5; [b(max(-L/2+.07,x-wd/2),min(L/2-.07,x+wd/2),min(s*(W/2-.07),s*(W/2-.5)),max(s*(W/2-.07),s*(W/2-.5)),0,F*H+.8,0) for s in(-1,1)]
    for i in range(nw+1): y=-W/2+i*pw; [b(min(s*(L/2-.09),s*(L/2-.5)),max(s*(L/2-.09),s*(L/2-.5)),max(-W/2+.09,y-.5),min(W/2-.09,y+.5),0,F*H+.8,0) for s in(-1,1)]
    for s in(-1,1): b(s*L*.28-2.6,s*L*.28+2.6,-W/2-.35,W/2+.35,0,F*H+3.6,0); b(s*L*.28-.7,s*L*.28+.7,-W/2-.40,W/2+.40,2,F*H+2.6,1)
    for i in range(7): x=-L*.42+i*L*.14; b(x-1.1,x+1.1,-1.2,1.2,F*H+.6,F*H+2.1,2)
    me=D.meshes.new(nm); me.from_pydata(V,[],FA); me.materials.append(None); me.materials.append(None); me.materials.append(None); me.polygons.foreach_set('material_index',M); me['k']=1; return me
g=G('White'); P=g.n('NewGeometry').outputs['Position']; n=g.noise(.3,6,.6,v=P); st=g.noise(1.2,5,.7,v=P,st=(1,1,.12)); c=g.mix(n,(.66,.62,.56),(.80,.77,.71)); c=g.mix(g.mul(g.rng(st,.56,.8),.35),c,(.44,.39,.33)); g.bsdf(c,0.,.85,g.bump(g.noise(9,5,.6,v=P),.02,.3)); wh=g.m
g=G('Glas'); P=g.n('NewGeometry').outputs['Position']; x,y,z=g.xyz(P); fr=g.mx(g.at(g.ma('FRACT',g.mul(g.add(x,y),.55)),.5,.05),g.at(g.ma('FRACT',g.mul(z,1/3.4)),.55,.02)); g.bsdf(g.mix(fr,(.022,.034,.042),(.45,.44,.42)),0.,g.add(.08,g.mul(fr,.4)),g.bump(g.noise(.7,2,.5,v=P),.01,.2)); gl=g.m; ac=mat('AC','a9a9a4',.6,.3)
KB=[bldg('B0',62,17,7),bldg('B1',46,17,8),bldg('B2',74,17,6)]
for me in KB: me.materials[0]=wh; me.materials[1]=gl; me.materials[2]=ac
Bs=[(66+float(vy(14)),14,0,1),(64+float(vy(-34)),-34,math.radians(90),0),(-66+float(vy(-40)),-46,0,2)];y=52
r=0
while y<900:
    for s in(-1,1):
        if s*(1 if r%5<3 else -1)>0 or y>150:
            x=s*(62 if y<400 else 70)+vy(y); Bs.append((x,y,math.radians(90 if (r+s)%3 else 0)+.0,(r*2+s)%3))
    y+=40; r+=1
CL=[]
for i,(x,y,a,k) in enumerate(Bs):
    if a<.1 : x=x+math.copysign(4,x-vy(y))
    o=inst(KB[k],None,(x,y,0),(0,0,a+.0062*26*math.cos(y*.0062)*-1),name='Bld'); CL.append((x,y))
# --- tents: pointed white cones in rows, thousands
def tent():
    n=12; V=[(0,0,5.6)];F=[]
    prof=[(.30,4.7),(.95,3.6),(2.1,2.65),(3.35,2.15),(3.55,2.0),(3.45,.0)]
    for r_,z in prof:
        for i in range(n*2):
            a=i*math.pi/n; q=max(abs(math.cos(a)),abs(math.sin(a))); w=r_*(1/q if r_>1.2 else 1+(1/q-1)*r_/1.2); V.append((w*math.cos(a),w*math.sin(a),z-(.10*abs(math.sin(a*2)) if 1<r_<3.7 else 0)))
    m=n*2; F+=[(0,1+i,1+(i+1)%m) for i in range(m)]+[(1+j*m+i,1+(j+1)*m+i,1+(j+1)*m+(i+1)%m,1+j*m+(i+1)%m) for j in range(len(prof)-1) for i in range(m)]; me=D.meshes.new('Tent'); me.from_pydata(V,[],F); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); me.shade_smooth(); me.set_sharp_from_angle(angle=.5); return me
tm=mat('TentM','f3efe6',.55,0); bsdf(tm).inputs['Subsurface Weight'].default_value=.0
Tp=[(u*8.4+vy(v*8.4),v*8.4,0) for v in range(-9,112) for u in range(-14,15) if u%5!=2 and v%9!=4]; CL=np.array(CL); Tp=np.array([p for p in Tp if abs(p[0]-vy(p[1]))<47 and abs(p[0]-vy(p[1]))>7.5 and not(abs(p[0]+36)<14 and -8<p[1]<52)]); w=Swarm('Tents',[tent()],tm,len(Tp),1); w.set(Tp,np.zeros((len(Tp),3)),np.ones(len(Tp)))
# road in the middle, palms-free, with lamp posts
def strip(nm,x0,x1,z,m): ys=np.linspace(-150,1000,240); V=[(vy(a)+x,a,z) for a in ys for x in(x0,x1)]; mesh(nm,V,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(ys)-1)],m,False)
strip('Rd',-6.4,6.4,.03,ground_mat('As',(.045,.045,.047),(.085,.083,.080),.5,.85,.3)); strip('Md',-.5,.5,.22,wh); [strip(f'Ln{s}',s*6-.08,s*6+.08,.045,mat('Ln','d9d6cd',.7)) for s in(-1,1)]
po=mat('Pole','b8bcbe',.35,.8); [cyl('Lp',(vy(18+26*i),18+26*i,5),.09,10,'Z',po,10) for i in range(26)]; [box('La',vy(18+26*i)-1.7,vy(18+26*i)+1.7,18+26*i-.05,18+26*i+.05,9.95,10.05,po) for i in range(26)]
# the building we watched being built, first on the left, nearest
hero=inst(KB[1],None,(-37+vy(18),22,0),(0,0,math.radians(90)),name='Hero')
C=cams([(0,(-6,-9,8.5),(-30,14,11),26,8,(-28,15,10)),(34,(6,-46,27),(-10,60,9),26,11,(-20,60,8)),(77,(20,-104,58),(6,190,-2),27,16,(0,120,5))],[(0,(-4,-16,8.5),(-28,14,13),26,8,(-28,15,10)),(34,(4,-60,30),(-9,60,14),26,11,(-20,60,8)),(77,(12,-122,64),(2,190,14),30,16,(0,120,5))],off=[(0,0,0),(40,.05,0)],offP=[(0,0,0),(40,0,-.10)],clip=(.1,5000)); du=Dust('Mist',26,dustmat('MistM','f1dcc4',.10)); dp=rng.random((26,4))
def upd(f): C(f); t=f/25; du.set(np.stack([-160+320*dp[:,0]+t*1.5,220+600*dp[:,1],14+34*dp[:,2]],1),50+60*dp[:,3])
go(N,upd,{'proj':(77,{'a':(-37,22,30),'b':(62+float(vy(212)),212,28),'c':(float(vy(330)),330,6)})})
