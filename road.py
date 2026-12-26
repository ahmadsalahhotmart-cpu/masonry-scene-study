# road: out of the block's hole into the evening; a loaded truck runs between the granite hills.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from base import *
import yardkit as Y
N=130; rng=np.random.default_rng(12); GL=Vector((-.42,1,.10)); SK=heaven('goegap_road',112.8,.80,.85); sun_from((-.42,1,.20),13,'ffc48c',.8)
hz=(tuple(lin('d9a684')[:3]),5200,.62); rm=crag('Rock',30,tint=(.74,.69,.64),sat=.42,haze=hz)
range_('HillsN',15,9000,150,rm,-900,900,-200,2100,720,860,(.25,.12),shape=lambda x,y:vss(150,620,np.abs(x-1.8)),z=-.6)
br=np.random.default_rng(3); q=br.uniform((-1,-60),(1,420),(420,2)); boulders('Bo',[(1.8+math.copysign(10.5+34*abs(a)**1.6,a),b,-.05) for a,b in q],1.5,4)
g=G('Asph'); P=g.n('NewGeometry').outputs['Position']; x,y,z=g.xyz(P); n=g.noise(1.1,6,.6,v=P); gr=g.noise(210,3,.6,v=P); tr=g.mul(g.line(g.sub(x,.9),3.6,1.3),.22); as_=g.mix(g.rng(n,.42,.58),tx(g,'asphalt_pit_lane','Diffuse',tmap(g,P,1/1.6),False),tx(g,'asphalt_pit_lane','Diffuse',tmap(g,P,1/2.3,(.3,.2,0),.8),False)); c=hs(g,as_,.5,g.rng(g.noise(.25,6,.65,v=P),.3,.7,.80,1.35,False)); ck=tx(g,'asphalt_02','Displacement',tmap(g,P,1/5.5),False); c=g.mix(g.mul(g.rng(g.xyz(ck)[0],.30,.18),.6),c,(.012,.012,.012)); c=g.mix(tr,c,(.018,.018,.019)); dash=g.mul(g.mx(g.at(x,3.6,.09),g.at(x,0.,.09)),g.rng(g.ma('PINGPONG',y,5.625),2.7,2.8)); ln=g.mx(dash,g.mx(g.at(x,-3.7,.10),g.at(x,7.3,.10))); c=g.mix(g.mul(ln,g.rng(g.noise(9,6,.7,v=P),.30,.42)),c,(.74,.73,.70)); g.bsdf(c,0.,g.sub(.97,g.mul(tr,.35)),g.bump(g.mul(gr,.003),1.,.8),spec=.22)
plane('Road',(1.8,390,0),14.4,1020,g.m,'Z'); plane('Verge',(1.8,390,-.05),110,1020,soil('VergeM','dry_ground_rocks',2.6,(.95,.86,.78),.05,.65,id2='rocky_trail'),'Z')
gal=mat('Galv','a9adb0',.35,.9); 
for s,x in((0,-4.7),(1,8.3)): 
    pr=[(0,.42),(.05,.46),(0,.52),(0,.60),(.05,.66),(0,.72)]; V=[(x+(p if s==0 else -p),yy,zz) for yy in(-110,900) for p,zz in pr]; mesh(f'Rail{s}',V,[(i,i+1,i+7,i+6) for i in range(5)],gal,False)
po=box('Post',-.05,.05,-.06,.06,-.1,.70,gal); me=po.data; D.objects.remove(po); w=Swarm('Posts',[me],gal,500,1); w.set(np.array([(x,-99+4.5*i,0) for i in range(250) for x in(-4.78,8.38)]),np.zeros((500,3)),np.ones(500))
for i in range(12): cyl('LP',(9.4,-40+45*i,5),.09,10,'Z',gal,16,r2=.05); box('LA',7.2,9.4,-40+45*i-.04,-40+45*i+.04,9.9,9.98,gal); box('LL',7.0,7.8,-40+45*i-.14,-40+45*i+.14,9.84,9.92,emit('LLm','ffd9a0',14))
T=Y.truck(); W_=T.wheels
sg=box('SignB',-3.9,-3.8,0,0.01,0,0.01,gal)
V0=45/54
def at(q,f): return (q[0],q[1]+V0*f,q[2])
Kl=[(0,(1.45,-14.5,2.05),(1.55,0,1.7),62,4,(1.55,-6.5,2.0)),(20,(4.9,-12.4,1.35),(1.6,-1.2,1.75),36,4,(2.4,-5,1.8)),(44,(6.4,-6.5,1.15),(1.7,1.4,1.75),29,5,(2.8,-1.5,1.7)),(65,(6.6,-7.8,1.55),(1.6,1.8,1.95),30,6,(2.8,-1.5,1.7))]
Kp=[(0,(1.45,-14.5,2.05),(1.55,0,1.7),62,4,(1.55,-6.5,2.0)),(20,(4.6,-14.8,1.5),(1.6,-1.2,1.9),34,4,(2.4,-5,1.8)),(44,(5.6,-12.5,1.35),(1.7,1.4,2.0),30,5,(2.8,-1.5,1.7)),(65,(5.9,-13.6,1.75),(1.6,1.8,2.1),31,6,(2.8,-1.5,1.7))]
fx=lambda K:K
C=cams(fx(Kl),fx(Kp),off=[(0,0,0),(30,.10,0)],offP=[(0,0,0),(30,0,-.11)],clip=(.05,4000),shake=.004); fl=area('Fill',(5,-12,4),(1.6,-3,2),420,'ffd2a8',4); fl.data.specular_factor=.2; fl.parent=None; du=Dust('Dust',44,dustmat('DustM','c9a98c',.045)); dp=rng.random((44,5))
def upd(f):
    fl.location.y=-12+V0*f; C(f); kit.CAM.location.y+=V0*f; T.root.location=(1.6,V0*f,.012*math.sin(f*.9)); [setattr(w,'rotation_euler',(-(V0*f)/.52,0,0)) for w in W_]
    a=np.mod(dp[:,0]+f/25*.8,1); du.set(np.stack([1.6+(dp[:,1]-.5)*(3+3*a),V0*f-6.5-11*a,.25+1.3*a*dp[:,2]],1),(.3+1.7*a)*np.minimum(1,(1-a)*3))
go(N,upd,{'road':(65,{'load':lambda f:(2.8,V0*f-2.2,2.9)})})
