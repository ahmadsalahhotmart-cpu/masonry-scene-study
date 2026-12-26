# press: the solid block between the plates. crush: the load climbs until it gives way. fire: flames on one side of the wall, a quiet room on the other.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from base import *
FI=.0030 if LQ else .0016; rng=np.random.default_rng(6)
def metal(nm,a,b,r=.25,st=(1,1,16),dirt=.15):
    g=G(nm); n=g.noise(4,6,.65); s=g.noise(6,5,.7,st=st); k=g.rng(g.noise(9,8,.72),.62,.75); c=g.mix(g.rng(n,.3,.7),a,b); c=g.mix(g.mul(k,dirt*3),c,(.30,.285,.26)); g.bsdf(c,g.sub(1.,g.mul(k,dirt*3)),g.add(r,g.add(g.mul(g.sub(s,.5),.22),g.mul(k,.3*dirt*3))),g.bump(g.mul(s,.0006),1.,.8)); return g.m
def rig():
    ST=metal('Tool',(.30,.29,.28),(.62,.60,.57)); PA=mat('Paint','0c3f3b',.34,0,Coat_Weight=.4); CH=mat('Chrome','dfe3e6',.07,1.); DK=metal('Dark',(.05,.05,.05),(.15,.15,.145),.4)
    box('Base',-.46,.46,-.26,.26,-.36,-.085,PA,.02); cyl('Low',(0,0,-.055),.245,.06,'Z',ST,128,bevel=.004); cyl('Low2',(0,0,-.0125),.232,.025,'Z',ST,128,bevel=.002); [cyl(f'Ring{i}',(0,0,.0004),.03+.028*i,.0006,'Z',DK,96) for i in range(0)]
    for sx in(-1,1):
        for sy in(-1,1): cyl(f'C{sx}{sy}',(sx*.36,sy*.17,.32),.030,1.0,'Z',CH,64); cyl(f'N{sx}{sy}',(sx*.36,sy*.17,-.07),.052,.03,'Z',ST,6)
    e=D.objects.new('Ram',None); sc.collection.objects.link(e); H=[cyl('Up',(0,0,.2255),.232,.05,'Z',ST,128,bevel=.004),lathe('Ball',[(0,.30),(.05,.298),(.10,.288),(.14,.272),(.165,.2505)],(0,0,0),ST,96),cyl('RamR',(0,0,.52),.088,.46,'Z',CH,96)]
    for o in H: o.parent=e
    box('Crown',-.46,.46,-.26,.26,.72,1.02,PA,.02); cyl('Gland',(0,0,.71),.13,.05,'Z',ST,64,bevel=.004); return e
def lights(k=1.):
    grad('0b1214','131c1d','050607',.45); box('Bench',-3,3,-2,3,-.40,-.36,mat('BenchM','15191a',.35),.0); wl=mat('WallM','20302f',.7); box('BackW',-5,5,2.6,2.7,-.4,3,wl)
    area('Key',(-1.2,-1.5,1.1),(0,0,.1),66*k,'fff0dd',.5); area('Rim',(1.3,.9,.8),(0,0,.1),70*k,'8fe6dc',.4,1.); area('RimL',(-1.3,1.0,.5),(0,0,.1),46*k,'ffc68d',.35,1.); area('WallG',(-.6,1.6,.2),(-.6,2.6,.7),26*k,'2fb7a8',1.2); area('Soft',(.6,-2.2,.3),(0,0,.1),14*k,'dfeaf2',1.)
CA=dict(L=[(0,(.55,-.62,.30),(0,0,.12),50,2.8,(0,-.05,.12)),(24,(.02,-1.05,.24),(0,0,.12),44,3.2,(0,-.05,.12)),(47,(-.42,-1.22,.22),(0,0,.125),42,4,(0,-.05,.12))],P=[(0,(.55,-.80,.34),(0,0,.12),46,2.8,(0,-.05,.12)),(24,(.02,-1.6,.30),(0,0,.12),44,3.2,(0,-.05,.12)),(47,(-.50,-1.72,.30),(0,0,.14),42,4,(0,-.05,.12))])
def press():
    N=48; lights(); ram=rig(); sol=concrete('Sol','cement',True); b=inst(block_mesh('solid',FI),sol,(0,0,.10),(0,0,.0)); C=cams(CA['L'],CA['P'],off=[(0,0,0),(28,.13,0)],offP=[(0,0,0),(28,0,-.12)])
    def upd(f): C(f); ram.location.z=lerp(.20,.012,ss(4,44,f))
    go(N,upd,{'press':(47,{'block':(.0,-.05,.17),'plate':(-.18,-.15,.0)})})
def cells(n,seed):
    """Voronoi pieces of the solid block, all in the block's own coordinates so the texture runs through."""
    r=np.random.default_rng(seed); S=np.stack([r.uniform(-.2,.2,n),r.uniform(-.05,.05,n),r.uniform(-.1,.1,n)],1); out=[]
    for i,p in enumerate(S):
        bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); [setattr(v,'co',Vector((v.co.x*.398,v.co.y*.0985,v.co.z*.1985))) for v in bm.verts]
        for j in np.argsort(np.linalg.norm(S-p,axis=1))[1:22]:
            q=S[j]; no=q-p; mid=(p+q)/2; res=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=mid,plane_no=no/np.linalg.norm(no),clear_outer=True,dist=1e-6); ed=[e for e in res['geom_cut'] if isinstance(e,bmesh.types.BMEdge)]
            if ed: bmesh.ops.contextual_create(bm,geom=ed)
        if not bm.verts: bm.free(); continue
        bmesh.ops.triangulate(bm,faces=bm.faces); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=2,use_grid_fill=True); c=sum((v.co for v in bm.verts),Vector())/len(bm.verts); inside=lambda v:abs(v.co.x)<.197 and abs(v.co.y)<.0485 and abs(v.co.z)<.097
        for v in bm.verts:
            if inside(v): k=v.co*90; v.co+=Vector((math.sin(k.y*1.3+k.z),math.sin(k.z*1.7+k.x),math.sin(k.x*1.1+k.y)))*.0016
        me=D.meshes.new(f'Cell{i}'); bm.to_mesh(me); bm.free(); me.shade_smooth(); me.set_sharp_from_angle(angle=.5); out.append((me,np.array(c)))
    return out
def crush():
    N=64; lights(); ram=rig(); sol=concrete('Sol','cement',True); b=inst(block_mesh('solid',FI),sol,(0,0,.10)); cm=concrete('Chip','cement'); Q=[(inst(me,cm,(0,0,.10),name='Cell'),c) for me,c in cells(70,5)]; rs=rng.normal(0,1,(len(Q),6)); BR=46; OUT=[abs(c[0])*(1+1.1*.42*.6)>.185 for _,c in Q]
    n=2600; S=[stone_mesh(60+i,2,.35,8) for i in range(5)]; ch=Swarm('Chips',S,stone_mat('Grain',(.15,.148,.143),(.40,.38,.35),0,.85,0.),n,1); cp=rng.random((n,7)); sd=np.where(cp[:,0]<.5,-1,1); du=Dust('Dust',90,dustmat('DustM','e6dccb',.24)); dp=rng.random((90,6)); ds=np.where(dp[:,0]<.5,-1,1)
    L=CA['L'][-1]; P=CA['P'][-1]; C=cams([(0,*L[1:]),(BR,(-.38,-1.13,.205),(0,0,.12),42,4,(0,-.05,.12)),(63,(-.36,-1.10,.20),(0,0,.12),42,4,(0,-.05,.12))],[(0,*P[1:]),(63,(-.46,-1.62,.28),(0,0,.14),42,4,(0,-.05,.12))],off=[(0,.13,0)],offP=[(0,0,-.12)])
    def upd(f):
        C(f); cr=ss(26,BR,f); g=max(0.,(f-BR)/25); sh=(.0004+.0011*cr)*(f<BR)*ss(6,20,f); br=eo(BR,BR+9,f); 
        kit.CAM.location+=Vector((math.sin(f*2.9),0,math.cos(f*3.7)))*(sh*.7+.007*math.exp(-g*9)*(g>0)*math.sin(f*2.4))
        ram.location.z=lerp(.012,.0,ss(0,6,f))-.0010*cr-.026*br; b.hide_render=f>=28
        for i,(o,c) in enumerate(Q):
            o.hide_render=f<28; edge=abs(c[0])/.2; face=abs(c[1])/.05; top=1-abs(c[2])/.1; w=(.25+.75*top)*(.3+.7*max(edge,face)); dr=Vector((c[0]*1.1+rs[i,0]*.02,c[1]*4+rs[i,1]*.03,0)); q=.0011*cr*w; off=dr*(q/.05)*1.0+dr*(.42*w*br)*(1+.5*rs[i,2]); fz=-min(.5*9.8*(max(0,g-.02))**2*(w>.52 or edge>.72),(.10+c[2]-.012)+(.085 if OUT[i] else 0)) if g>0 else 0
            if OUT[i]: off+=Vector((math.copysign(max(.272+.012*math.sin(i*2.3)-abs(c[0]+off.x),0),c[0]),-.03-.05*abs(math.sin(i*1.7)),0))*br
            o.location=Vector((0,0,.10))+off+Vector((0,0,fz-.012*br*(1-abs(c[2])/.2))); o.rotation_euler=[rs[i,3+k]*(.006*cr*w+.34*w*br+.5*(fz<-.02)) for k in range(3)]
        v=np.stack([(cp[:,1]-.5)*2.4+(cp[:,2]-.5),sd*(.3+1.9*cp[:,3]),.2+1.2*cp[:,4]],1); q=np.maximum(0,g-.04*cp[:,5]); p=np.stack([(cp[:,1]-.5)*.38,sd*.05,.03+.15*cp[:,2]],1)+v*q[:,None]; p[:,2]-=4.9*q*q; p[:,2]=np.maximum(p[:,2],np.where(np.hypot(p[:,0],p[:,1])<.23,.004,np.where((abs(p[:,0])<.46)&(abs(p[:,1])<.26),-.083,-.355))); pre=(cp[:,6]<.05*cr)
        ch.set(p,cp[:,:3]*6+q[:,None]*20*cp[:,3:6],(.0014+.0075*cp[:,6]**5)*(g>0))
        a=np.clip(g*1.5-.15*dp[:,5],0,1); du.set(np.stack([(dp[:,1]-.5)*(.4+.6*a),ds*(.06+.42*a**.6*dp[:,2]),.10+(dp[:,3]-.5)*.16+.16*a*dp[:,4]],1),(.03+.24*a**.6)*(a>0)*(1-.45*vss(.5,1,a)))
    go(N,upd)
def flame(nm,s=1.):
    """Fire painted on a card: noise rushing upward, thin at the tips, hot at the root."""
    m=new(nm); nt=m.node_tree; nt.nodes.clear(); g=G(nm); g.t.nodes.remove(g.tc); g.tc=g.t.nodes.new('ShaderNodeTexCoord'); uv=g.tc.outputs['UV']; u,v,_=g.xyz(uv); T=g.t.nodes.new('ShaderNodeValue'); T.name='T'; r=g.mul(g.n('ObjectInfo').outputs['Random'],37.)
    x=g.add(g.mul(u,2.2),r); y=g.sub(g.mul(v,1.5),g.mul(T.outputs[0],1.55)); w=g.noise(1.3,3,.5,v=g.vec(x,g.sub(g.mul(v,1.1),g.mul(T.outputs[0],.95)),g.mul(T.outputs[0],.35))); x2=g.add(x,g.mul(g.sub(w,.5),g.add(.35,g.mul(v,1.5)))); n=g.noise(2.0,6,.56,v=g.vec(x2,y,g.add(r,g.mul(T.outputs[0],.55))))
    edge=g.mul(g.rng(u,0,.22),g.rng(u,1,.78)); k=g.sub(g.add(n,g.mul(edge,.42)),g.add(.40,g.mul(v,.62))); a=g.mul(g.rng(k,.0,.17),edge); hot=g.rng(k,.02,.36); R=g.n('ValToRGB',{0:hot}); e=R.color_ramp.elements; e[0].color=(.42,.030,.002,1); e[1].color=(1,.62,.20,1); q=e.new(.42); q.color=(1,.19,.018,1)
    em=g.n('Emission',{'Color':R.outputs[0],'Strength':g.mul(g.add(.7,g.mul(g.ma('POWER',hot,1.6),7.)),s)}); tr=g.n('BsdfTransparent'); mx=g.n('MixShader',{0:g.mul(a,.82)}); g.L(tr.outputs[0],mx.inputs[1]); g.L(em.outputs[0],mx.inputs[2]); g.L(mx.outputs[0],g.out.inputs[0]); return g.m,T
def fire():
    N=124; grad('0a0d12','14171c','050505',.25); fm,T=flame('Flame',.72); cem=concrete('Cem'); vol=concrete('Vol','volcanic'); mor=mat('Mortar','5d5952',.95)
    low={k:block_mesh(k) for k in('3',)}; low['b']=low['3'].copy(); P1=[];P2=[]
    for r in range(9):      # left half grey, right half black, toothed where they meet
        for i in range(-6,7):
            x=i*.41+(r%2)*.205
            if abs(x)<2.46: (P1 if x<0.05 else P2).append((x,0,.10+r*.21))
    for nm,P,m,lk in(('W1',P1,cem,'3'),('W2',P2,vol,'b')): q=np.array(P); w=Swarm(nm,[low[lk]],m,len(q),1); R=rng.normal(0,.006,(len(q),3)); R[:,2]+=np.pi*(rng.random(len(q))<.5); w.set(q,R,np.ones(len(q)))
    [box(f'Mo{r}',-2.5,2.5,-.088,.088,.198+r*.21,.2125+r*.21,mor) for r in range(8)]
    box('Mid',-2.44,2.44,-.028,.028,0,1.885,mor); hot=ground_mat('Hot',(.03,.025,.022),(.10,.085,.07),2.); box('FlF',-7,7,.12,8,-.05,0,hot); wd=wood('Parq','4a2f1b','85572f',(1.5,16,16),.28); [box(f'Pq{i}',-6,6,-.10-.14*(i+1)+.0015,-.10-.14*i-.0015,-.05,.0,wd) for i in range(28)]
    try:
        place('modern_arm_chair_01',(-1.15,-.80,0),25); place('side_table_01',(-.35,-.55,0),0); place('potted_plant_01',(1.45,-.55,0),20,1.); place('desk_lamp_arm_01',(-.35,-.55,.55),200,.9)
    except Exception as x: print('Error: furniture',x)
    point('LampP',(-.35,-.62,1.12),40,'ffcf96',.06); point('LampQ',(-1.7,-1.0,1.9),40,'ffd9a8',.2); area('Cool',(-1.5,-4.4,3.0),(0,-.2,.8),330,'cfdcf0',2.4); 
    cards=[]
    for k in range(16 if not LQ else 12): 
        y=.42+.16*k; hgt=rng.uniform(1.7,2.7); wdt=rng.uniform(1.5,2.4); o=plane(f'Fl{k}',(0,0,0),wdt,hgt,fm); o.location=(rng.uniform(-2.2,2.2),y,hgt/2-.05); o.visible_shadow=False; cards.append(o)
    FL=[point(f'FP{i}',(-1.8+1.2*i,.75,.7),150,'ff7a22',.35) for i in range(4)]; tops=area('FT',(0,1.6,2.7),(0,0,1.9),120,'ff8a35',2.2,1.); tops.visible_glossy=False
    n=700; ep=rng.random((n,6)); em=Swarm('Ember',[stone_mesh(5,1,.2,3)],emit('EmberM','ff8a30',26),n,1); em.o.visible_shadow=False
    C=cams([(0,(-.9,3.2,.95),(-.1,0,.95),30,3.2,(0,.1,1)),(24,(-1.3,2.3,2.5),(0,-.1,1.25),26,4,(0,0,1.5)),(65,(-.95,-4.3,2.75),(.05,.1,1.22),27,5.6,(0,-.1,1.2))],[(0,(-.9,3.4,.95),(-.1,0,.95),26,3.2,(0,.1,1)),(24,(-1.3,2.3,2.7),(0,-.1,1.25),24,4,(0,0,1.5)),(65,(-.8,-5.2,3.0),(.05,.05,1.30),27,5.6,(0,-.1,1.2))],off=[(0,0,0),(40,.09,0)],offP=[(0,0,0),(40,0,-.10)])
    def upd(f):
        t=f/25; C(f); T.outputs[0].default_value=t; c=kit.CAM.location
        for i,o in enumerate(cards): o.rotation_euler=(0,0,math.atan2(c.x-o.location.x,-(c.y-o.location.y))*.55 if c.y<0 else math.atan2(c.x-o.location.x,-(c.y-o.location.y)))
        for i,l in enumerate(FL): l.data.energy=150*(1+.28*math.sin(f*1.3+i*2)+.16*math.sin(f*2.9+i))
        tops.data.energy=130*(1+.18*math.sin(f*1.7))
        a=np.mod(ep[:,0]+t*(.35+.4*ep[:,1]),1); em.set(np.stack([-2.4+4.8*ep[:,2]+.18*np.sin(a*9+ep[:,3]*20),.4+2.2*ep[:,3],3.4*a],1),ep[:,:3]*6,(.0022+.0034*ep[:,4])*(1-a)**.6)
    go(N,upd,{'fire':(65,{'cement':(-1.25,-.1,1.55),'volcanic':(1.25,-.1,1.55)})})
{'press':press,'crush':crush,'fire':fire}[SHOT]()
