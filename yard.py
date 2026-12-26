# yard: our block on its stack before dawn; the camera climbs until thousands of blocks run to the hills, and the sun comes up over them.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from base import *
N=75; rng=np.random.default_rng(2); GL=Vector((-.62,1,.045)); W_=grad('3d5f86','ffb98a','2a2320',1.,(GL,'ffb06a',6.,.86)); BG=W_.nodes['BG']; GS=W_.nodes['GS']; S=sun_from((-.62,1,.13),0,'ffb87c',.8)
low={k:block_mesh(k) for k in('3','7','15','10')}; cem=concrete('Cem'); vol=concrete('Vol','volcanic')
def stack(nm,k,seed,miss=0):
    """A cube of stacked blocks as one mesh: 3 long, layers crossed like on a real pallet."""
    r=np.random.default_rng(seed); w=WIDTH[k]; me=low[k]; V=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); F=[tuple(p.vertices) for p in me.polygons]; nv=len(V); out=[];fs=[];c=0; m=int(round(1.2/w))
    for z in range(6):
        for i in range(m):
            for j in range(3):
                if z==5 and r.random()<miss: continue
                a=r.normal(0,.012); x=(i-(m-1)/2)*(w+.003)+r.normal(0,.002); y=(j-1)*.403+r.normal(0,.003); q=np.stack([V[:,1],V[:,0],V[:,2]],1)
                q=np.stack([q[:,0]*math.cos(a)-q[:,1]*math.sin(a),q[:,0]*math.sin(a)+q[:,1]*math.cos(a),q[:,2]],1); 
                if z%2: q=q[:,[1,0,2]]; x,y=y,x
                out.append(q+(x,y,.1+z*.2005)); fs+=[tuple(v+c for v in f) for f in F]; c+=nv
    me=D.meshes.new(nm); me.from_pydata(np.concatenate(out).tolist(),[],fs); me.shade_smooth(); me.set_sharp_from_angle(angle=.6); return me
ST=[stack(f'S{i}',k,i,.35*(i%2)) for i,k in enumerate(('3','3','15','10'))]; SV=[stack(f'V{i}',k,9+i,.35*(i%2)) for i,k in enumerate(('3','7','10'))]
P=[];K=[]
for i in range(-26,27):
    for j in range(0,70):
        if i%7==3 or j%11==8: continue            # lanes for the forklifts
        P.append((i*1.62+rng.normal(0,.03),j*1.62+rng.normal(0,.03),.13)); K.append(((i+400)//7+(j//11)*2)%3==1)
P=np.array(P); K=np.array(K); n0=np.argmin(np.hypot(P[:,0],P[:,1])); C0=P[n0].copy(); P=np.delete(P,n0,0); K=np.delete(K,n0)
R=np.zeros((len(P),3)); R[:,2]=rng.integers(0,4,len(P))*math.pi/2+rng.normal(0,.02,len(P))
for nm,ms,mt,k in(('SC',ST,cem,~K),('SV',SV,vol,K)): w=Swarm(nm,ms,mt,int(k.sum()),4); w.set(P[k],R[k],np.ones(k.sum()))
pal=box('PalSrc',-.62,.62,-.62,.62,-.13,-.012,wood('PalW','5b4026','8b6a45',(14,1,14),.75)); pm=pal.data; D.objects.remove(pal); w=Swarm('Pal',[pm],pm.materials[0],len(P)+1,1); w.set(np.vstack([P,C0]),np.zeros((len(P)+1,3)),np.ones(len(P)+1))
inst(ST[0],cem,tuple(C0),(0,0,0),name='Home'); FI=.0034 if LQ else .0022; our=inst(block_mesh('3',FI),concrete('Our','cement',True,mark=True),(C0[0]-.02,C0[1]-.40,C0[2]+1.303),(0,0,.09),name='Ours')
near=[inst(block_mesh('3',FI),concrete(f'N{i}','cement',True),(C0[0]+x,C0[1]+y,C0[2]+1.302),(0,0,a),name=f'Nr{i}') for i,(x,y,a) in enumerate(((.40,-.405,-.04),(-.42,-.19,1.60),(.02,-.19,.02)))]
hz=(tuple(lin('c98f78')[:3]),1500,.7); rm=rock_mat('Rock',haze=hz); HZ=next(n for n in rm.node_tree.nodes if n.type=='EMISSION')
ridge('Hills',-1300,1300,300,1500,320,150,lambda u,v:-8+vss(300,700,v)*rugged(u,v,11,.0040)*(120+.13*v),rm); ridge('Gr',-300,300,-40,260,80,60,lambda u,v:.0*u-.002+.25*noise2(u*.05,v*.05,2)*vss(46,90,np.hypot(u,v*.4)),ground_mat('Gd',(.15,.125,.10),(.30,.255,.205),.35,.9,.6))
lm=emit('LampM','ffd9a0',30); LP=[]
for x in(-12.2,10.5,-34.8,33):
    for y in(12.8,48.5): cyl('Pole',(x,y,4),.06,8,'Z',mat('PoleM','30363a',.5,.7),16); box('Lh',x-.5,x+.5,y-.1,y+.1,7.9,8.02,lm); LP.append(point('L',(x,y-.2,7.6),0,'ffcf8e',.25))
key=area('Pre',(C0[0]-1.8,C0[1]-2.2,3.0),(C0[0],C0[1],1.5),30,'9fc4ff',1.2); warm=area('PreW',(C0[0]+1.6,C0[1]-.6,1.9),(C0[0],C0[1]-.4,1.45),11,'ffc27e',.3)
du=Dust('Mist',40,dustmat('MistM','e8c9ae',.10)); dp=rng.random((40,4))
x0,y0,z0=our.location
C=cams([(0,(x0-.42,y0-1.05,z0+.42),(x0,y0,z0),46,2.4,(x0,y0-.08,z0+.05)),(18,(x0-.70,y0-1.6,z0+.75),(x0,y0+.15,z0-.02),38,3.4,(x0,y0-.08,z0)),(44,(x0-1.9,y0-6.2,z0+5.2),(x0+.2,y0+9,z0-.6),30,6,(x0,y0+4,z0)),(74,(x0-3.6,y0-12.5,z0+10.2),(x0+1.6,y0+24,z0+3.6),27,9,(x0,y0+14,z0))],
       [(0,(x0-.42,y0-1.35,z0+.52),(x0,y0,z0),46,2.4,(x0,y0-.08,z0+.05)),(18,(x0-.70,y0-2.2,z0+1.0),(x0,y0+.15,z0-.02),38,3.4,(x0,y0-.08,z0)),(44,(x0-1.2,y0-6.8,z0+6.2),(x0+.2,y0+9,z0+.4),30,6,(x0,y0+4,z0)),(74,(x0-1.6,y0-12.5,z0+11.5),(x0+1.0,y0+26,z0+5.0),28,9,(x0,y0+14,z0))],off=[(0,.10,0),(40,.03,0),(74,0,.02)],offP=[(0,0,-.10),(74,0,-.10)],clip=(.05,4000))
def upd(f):
    t=f/25; C(f); d=ss(20,70,f); BG.inputs[1].default_value=lerp(.055,1.7,d**1.4); GS.inputs[1].default_value=lerp(1.5,6,d); S.data.energy=26*ss(34,70,f); el=lerp(.10,.24,ss(30,74,f)); S.rotation_quaternion=Vector((-.62,1,el)).to_track_quat('Z','Y'); HZ.inputs[1].default_value=lerp(.02,1.25,d**1.5)
    for l in LP: l.data.energy=1500*(1-ss(40,62,f))
    next(n for n in lm.node_tree.nodes if n.type=='EMISSION').inputs[1].default_value=30*(1-ss(40,62,f))+.3
    key.data.energy=34*(1-.9*d); warm.data.energy=13*(1-.8*d)
    du.set(np.stack([-30+60*dp[:,0],14+80*dp[:,1]+t*.5,1.0+1.6*dp[:,2]],1),(5+8*dp[:,3])*ss(26,50,f))
go(N,upd,{'yard':(74,{'ours':(x0,y0,z0+.12)})})
