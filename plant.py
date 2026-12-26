# mould: the press seen in section, mix pours round the cores, shakes, and the shoes come down. birth: the mould lifts and three fresh blocks stand on the pallet, ours marked.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from base import *
FI=.0034 if LQ else .0019; rng=np.random.default_rng(3); PIT=.245     # blocks side by side, long side along y
def steel(nm,a,b,r=.32,cake=.4,paint=None):
    g=G(nm); n=g.noise(5,7,.68); s=g.noise(4,5,.7,st=(1,1,18)); k=g.rng(g.noise(11,8,.74,dist=.6),.60-.12*cake,.70-.10*cake); c=g.mix(g.rng(n,.3,.7),a,b); me=1.
    if paint: chip=g.rng(g.noise(17,8,.78),.60,.63); c=g.mix(chip,paint,c); me=chip
    c=g.mix(g.mul(k,.85),c,(.34,.325,.30)); g.bsdf(c,g.mul(me,g.sub(1.,g.mul(k,.95))) if paint else g.sub(1.,g.mul(k,.95)),g.add(r,g.add(g.mul(k,.5),g.mul(g.sub(s,.5),.25))),g.bump(g.add(g.mul(k,.004),g.mul(s,.0008)),1.,.9)); return g.m
ST=steel('Tool',(.20,.195,.19),(.50,.48,.45)); PA=steel('Machine',(.2,.2,.2),(.45,.44,.42),.42,.25,(.012,.105,.098)); DK=steel('Dark',(.05,.05,.05),(.16,.155,.15),.45,.3); CH=mat('Chrome','d9dde0',.09,1.); RB=mat('Rubber','0d0d0e',.62); WD=wood('Pallet','6d4b2c','9b7347',(14,1,14),.7)
def rod(n,x,y,z0,z1,r,m=CH): return cyl(n,(x,y,(z0+z1)/2),r,z1-z0,'Z',m,48)
def machine(par):
    """Everything around the mould: columns, head beam, cylinders, hopper, hoses, lamps, hall."""
    for sx in(-1,1):
        for sy in(-1,1): rod(f'Col{sx}{sy}',sx*.62,sy*.40,-.6,2.3,.038)
        box(f'Side{sx}',sx*.62-.07,sx*.62+.07,-.50,.50,-.62,-.14,PA,.012)
    box('Table',-.72,.72,-.46,.46,-.30,-.045,PA,.012); box('Bed',-.50,.50,-.34,.34,-.045,-.022,ST,.003)
    H=[box('Head',-.70,.70,-.24,.24,.62,.80,PA,.015),box('Plate',-.46,.46,-.27,.27,.545,.585,ST,.004)]
    for sx in(-1,1): H+=[cyl(f'Sleeve{sx}a',(sx*.62,-.40,.71),.075,.24,'Z',PA,48,bevel=.006),cyl(f'Sleeve{sx}b',(sx*.62,.40,.71),.075,.24,'Z',PA,48,bevel=.006),box(f'Lug{sx}',sx*.62-.08,sx*.62+.08,-.42,.42,.66,.76,PA,.01)]
    H+=[cyl('Ram',(0,0,1.30),.050,1.02,'Z',CH,64),*[cyl(f'Bolt{i}',(-.6+.2*i,-.245,.71),.017,.03,'Y',ST,6) for i in range(7)]]
    for o in H: o.parent=par
    cyl('Cyl',(0,0,1.95),.11,.62,'Z',PA,64,bevel=.008); box('Crown',-.74,.74,-.46,.46,2.2,2.42,PA,.015)
    for i,(x,y) in enumerate(((-.16,-.10),(.16,-.12),(.20,.06))):
        p=[Vector((x*.7,y,1.75)),Vector((x*2.2,y*2.6,1.60)),Vector((x*3.4,y*3.0,1.95)),Vector((x*3.8,y*2.2,2.3))]; q=np.array([sum((c*b for c,b in zip(p,((1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3))),Vector()) for t in np.linspace(0,1,24)]); tubes(f'Hose{i}',[q],.013,RB,12).visible_shadow=True
def hall(day=1.):
    box('Floor',-14,14,-8,16,-.70,-.62,ground_mat('FloorM',(.075,.072,.068),(.17,.16,.15),1.5,.62)); wall=mat('Wall','2a3032',.8)
    for i in range(7): box(f'P{i}',-9+3*i-.12,-9+3*i+.12,7.6,7.9,-.62,6,wall)
    dr=emit('DoorM','ffcf98',1.5*day); [plane(f'Door{i}',(-7.5+3*i,8.2,1.7),2.4,4.4,dr) for i in range(6)]
    for i in range(3): box(f'Truss{i}',-12,12,1.5+2.4*i,1.6+2.4*i,4.3,4.6,wall)
    box('RackA',-4.2,-1.8,2.6,3.6,-.6,1.5,DK,.02); box('RackB',2.0,4.6,2.9,3.9,-.6,1.2,DK,.02)
    area('Back',(-2.2,3.6,2.2),(0,0,.1),190*day,'ffcf9a',1.8); area('BackR',(2.6,2.6,1.4),(0,0,.1),110*day,'bfe4ff',1.0,2.)
def mould():
    N=60; grad('0b0f10','11181a','050505',.35); hall(.7); head=D.objects.new('HeadE',None); sc.collection.objects.link(head); machine(head)
    cm=concrete('Mix','cement',True,wet=.55,amt=1.5); nt=cm.node_tree; o_=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')       # clip above the filling line, front cut flush
    lk=o_.inputs[0].links[0].from_socket; tr=nt.nodes.new('ShaderNodeBsdfTransparent'); mx=nt.nodes.new('ShaderNodeMixShader'); tc=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); ns=nt.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=26; ns.inputs['Detail'].default_value=4; ma=nt.nodes.new('ShaderNodeMath'); ma.operation='MULTIPLY_ADD'; ma.inputs[1].default_value=.05; lv=nt.nodes.new('ShaderNodeValue'); lv.name='LV'; gt=nt.nodes.new('ShaderNodeMath'); gt.operation='GREATER_THAN'; L=nt.links.new
    L(tc.outputs['Object'],sx.inputs[0]); L(tc.outputs['Object'],ns.inputs['Vector']); L(ns.outputs[0],ma.inputs[0]); L(sx.outputs[2],ma.inputs[2]); L(ma.outputs[0],gt.inputs[0]); L(lv.outputs[0],gt.inputs[1]); L(gt.outputs[0],mx.inputs[0]); L(lk,mx.inputs[1]); L(tr.outputs[0],mx.inputs[2]); L(mx.outputs[0],o_.inputs[0])
    bl=[inst(block_mesh('3',FI),cm,(PIT*(i-1),0,.10),(0,0,math.pi/2),name=f'M{i}') for i in range(3)]; vib=[]; HB=.27
    # mould box without its front plate, cores standing in the holes
    for i in range(4): vib.append(box(f'Web{i}',PIT*(i-1.5)-.0215,PIT*(i-1.5)+.0215,-.205,.212,-.02,.30,ST,.002))
    vib.append(box('BackPl',-.40,.40,.203,.235,-.02,.30,ST,.002)); [vib.append(box(f'Ear{s}',s*.40-.02,s*.40+.02,-.25,.27,.05,.26,PA,.004)) for s in(-1,1)]
    for i in range(3):
        for _,(x,y,l,w) in enumerate(CELLS['3']): vib.append(box(f'Core{i}{_}',PIT*(i-1)-w/2+.004,PIT*(i-1)+w/2-.004,x-l/2+.004,x+l/2-.004,-.02,.285,ST,.008))
    # the front face of the cut: mix against the missing plate
    for i in range(3):
        sh=box(f'Shoe{i}',PIT*(i-1)-.095,PIT*(i-1)+.095,-.197,.197,.40,.425,ST,.003); sh.parent=head; [setattr(cyl(f'Leg{i}{j}',(PIT*(i-1),-.13+.13*j,.485),.016,.13,'Z',ST,20),'parent',head) for j in range(3)]
    n=3500 if LQ else 15000; S=[stone_mesh(60+i,2,.3,8) for i in range(5)]; gm=stone_mat('Grain',(.13,.125,.12),(.36,.34,.31),0,.75,0.); fall=Swarm('Fall',S,gm,n,1); fp=rng.random((n,6)); fx=PIT*(rng.integers(0,3,n)-1); 
    ex=rng.uniform(-.098,.098,n); ey=rng.uniform(-.198,.198,n)
    for x,y,l,w in CELLS['3']:
        q=(abs(ey-x)<l/2)&(abs(ex-y)<w/2); ex[q]=np.where(ex[q]>0,1,-1)*rng.uniform(.076,.098,q.sum())
    top=Swarm('Top',S,gm,n,2); tz=rng.random(n); tr0=rng.uniform(0,6.28,(n,3)); ts_=.0034*(.6+1.5*rng.random(n)**2)*(1.5 if LQ else 1)
    area('Key',(-1.3,-1.9,1.2),(0,0,.12),62,'fff0dc',.5); area('Front',(1.2,-1.6,.25),(0,0,.1),20,'ffc890',.6); area('TopL',(.5,-.9,.52),(0,0,.12),7,'cfe8ff',.2)
    du=Dust('Dust',40,dustmat('DustM','eadfce',.14)); dp=rng.random((40,5))
    C=cams([(0,(.10,-.62,.52),(.02,0,.16),30,3.2,(0,-.18,.2)),(26,(-.18,-.98,.34),(0,0,.17),34,4,(0,-.2,.15)),(48,(-.30,-1.22,.27),(0,0,.19),35,5,(0,-.2,.12)),(59,(-.26,-1.10,.22),(0,0,.16),36,5,(0,-.2,.1))],[(0,(.10,-.72,.56),(.02,0,.16),28,3.2,(0,-.18,.2)),(26,(-.18,-1.5,.42),(0,0,.17),34,4,(0,-.2,.15)),(48,(-.24,-1.80,.36),(0,0,.20),35,5,(0,-.2,.12)),(59,(-.22,-1.70,.30),(0,0,.17),36,5,(0,-.2,.1))],off=[(0,.02,0),(24,.12,0)],offP=[(0,0,0),(24,0,-.12)])
    def upd(f):
        t=f/25; C(f); fill=ss(0,30,f); pr=ss(38,56,f); vb=(ss(14,20,f)-ss(52,58,f))*.0012; j=Vector((math.sin(f*2.7),math.cos(f*3.9),math.sin(f*5.1)))*vb
        lvl=lerp(-.05,.262,fill); lvl=lerp(lvl,.202,pr); [setattr(o,'location',j) for o in vib]
        for i,b in enumerate(bl): b.location=(PIT*(i-1)+j.x,j.y,.10*HB/.2*lerp(1,.2/HB,pr)); b.scale=(1,1,HB/.2*lerp(1,.2/HB,pr))
        lv.outputs[0].default_value=(lvl-(.135*lerp(1,.2/HB,pr)))/(HB/.2*lerp(1,.2/HB,pr))+.030 if f<56 else 1
        q=np.mod(fp[:,0]+t*1.5,1); on=(fp[:,1]<1.15*(1-ss(22,32,f)))*1.; z=.72-.9*q**1.8; hide_=z>max(lvl,0)
        fall.set(np.stack([fx+ex*(.6+.4*q),ey*(.5+.5*q),z],1),tr0+q[:,None]*9,ts_*1.35*on*hide_); top.set(np.stack([PIT*((np.arange(n)%3)-1)+ex+j.x,ey+j.y,lvl-.004+.012*(1-pr)*tz*np.abs(noise2(ex*22+np.arange(n)%3*5,ey*22,3))+vb*3*np.sin(tz*50+f*2.2)],1),tr0,ts_*(1 if lvl>.0 else 0)*(1-ss(54,57,f)))
        head.location.z=lerp(.02,-.400+.202,ss(30,53,f)) if f<56 else -.198
        a=np.mod(dp[:,0]+t*.35,1); du.set(np.stack([(dp[:,1]-.5)*.8,-.1+.4*(dp[:,2]-.5),.28+.35*a],1),(.05+.18*a)*np.minimum(1,(1-a)*3))
    go(N,upd,{'mould':(48,{'core':(PIT,-.115,.285),'mix':(-PIT,-.2,.10),'shoe':(0,-.197,.235)})})
def birth():
    N=58; grad('0f1719','2a2a26','070707',.5); hall(1.); head=D.objects.new('HeadE',None); sc.collection.objects.link(head); machine(head); mk=D.objects.new('MouldE',None); sc.collection.objects.link(mk)
    cem=concrete('Cem','cement',True,wet=.35); our=concrete('Our','cement',True,wet=.25,mark=True); bl=[inst(block_mesh('3',FI),our if i==1 else cem,(PIT*(i-1),0,.10),(0,0,math.pi/2),name=f'M{i}') for i in range(3)]
    box('Pal',-.48,.48,-.30,.30,-.022,0,WD,.003)
    P=[box(f'Web{i}',PIT*(i-1.5)-.0215,PIT*(i-1.5)+.0215,-.205,.212,-.02,.30,ST,.002) for i in range(4)]+[box('BackPl',-.40,.40,.203,.235,-.02,.30,ST,.002),box('FrontPl',-.40,.40,-.235,-.203,-.02,.30,PA,.002)]+[box(f'Ear{s}',s*.42-.03,s*.42+.03,-.25,.27,.05,.26,PA,.004) for s in(-1,1)]+[cyl(f'BP{i}',(-.36+.12*i,-.24,.26),.011,.02,'Y',CH,6) for i in range(7)]
    for o in P: o.parent=mk
    for i in range(3):
        sh=box(f'Shoe{i}',PIT*(i-1)-.095,PIT*(i-1)+.095,-.197,.197,.40,.425,ST,.003); sh.parent=head; [setattr(cyl(f'Leg{i}{j}',(PIT*(i-1),-.13+.13*j,.485),.016,.13,'Z',ST,20),'parent',head) for j in range(3)]
    area('Key',(-1.5,-1.7,1.0),(0,0,.1),58,'fff0dc',.7); area('Front',(1.4,-1.8,.4),(0,0,.1),18,'9fe8df',.8)
    n=900; S=[stone_mesh(60+i,2,.3,8) for i in range(4)]; cr=Swarm('Crumb',S,stone_mat('Grain',(.13,.125,.12),(.36,.34,.31),0,.8,0.),n,1); cp=rng.random((n,6)); du=Dust('Dust',60,dustmat('DustM','f3e2c8',.17)); dp=rng.random((60,5))
    C=cams([(0,(-.10,-.85,.12),(0,0,.12),40,3.2,(0,-.2,.1)),(24,(-.34,-1.10,.24),(0,0,.14),38,3.2,(0,-.2,.12)),(57,(-.52,-1.16,.40),(0,0,.12),40,3.6,(0,-.2,.14))],[(0,(-.10,-1.1,.12),(0,0,.12),34,3.2,(0,-.2,.1)),(24,(-.34,-1.55,.28),(0,0,.16),38,3.2,(0,-.2,.12)),(57,(-.50,-1.60,.52),(0,0,.14),40,3.6,(0,-.2,.14))],off=[(0,0,0),(28,.13,0)],offP=[(0,0,0),(28,0,-.12)])
    def upd(f):
        t=f/25; C(f); up=ss(4,34,f); mk.location.z=.50*up; head.location.z=-.198+lerp(0,.55,ss(14,44,f)); 
        g=np.maximum(0,t-.25-cp[:,0]*1.0); z=np.maximum(.002,.30*cp[:,1]+.32*up*0+.05-2.6*g*g); cr.set(np.stack([(cp[:,2]-.5)*.82,np.where(cp[:,3]<.7,-.215-.05*cp[:,4]*np.minimum(1,g*3),.2),z],1),cp[:,:3]*6+g[:,None]*8,.0032*(.4+cp[:,5]**2*1.4)*(g>0))
        a=np.clip((t*.75-dp[:,0]*.6),0,1); du.set(np.stack([(dp[:,1]-.5)*(.9+.5*a),-.2+.5*dp[:,2],.04+.40*a*dp[:,3]],1),(.05+.26*a)*np.minimum(1,(1-a)*3)*(a>0))
    go(N,upd,{'birth':(57,{'mark':(0,-.20,.10),'pallet':(PIT*1.4,-.3,-.01)})})
{'mould':mould,'birth':birth}[SHOT]()
