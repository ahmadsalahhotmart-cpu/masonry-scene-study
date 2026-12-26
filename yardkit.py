"""Bigger parts reused by several scenes: stacked pallets, the truck, the building that is taken apart and put together again, the town around it."""
from base import *
def stack_mesh(nm,k,seed,miss=0,layers=6,wide=1.2):
    r=np.random.default_rng(seed); w=WIDTH[k]; me=block_mesh(k); V=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); F=[tuple(p.vertices) for p in me.polygons]; nv=len(V); out=[];fs=[];c=0; m=int(round(wide/w))
    for z in range(layers):
        for i in range(m):
            for j in range(3):
                if z==layers-1 and r.random()<miss: continue
                a=r.normal(0,.012); x=(i-(m-1)/2)*(w+.003)+r.normal(0,.002); y=(j-1)*.403+r.normal(0,.003); q=np.stack([V[:,1],V[:,0],V[:,2]],1); q=np.stack([q[:,0]*math.cos(a)-q[:,1]*math.sin(a),q[:,0]*math.sin(a)+q[:,1]*math.cos(a),q[:,2]],1)
                if z%2: q=q[:,[1,0,2]]; x,y=y,x
                out.append(q+(x,y,.1+z*.2005)); fs+=[tuple(v+c for v in f) for f in F]; c+=nv
    me=D.meshes.new(nm); me.from_pydata(np.concatenate(out).tolist(),[],fs); me.shade_smooth(); me.set_sharp_from_angle(angle=.6); return me
class truck:
    """Rigid flatbed, nose toward +y, bed from y=-6 to y=2.4. Everything hangs on .root"""
    def __init__(s):
        root=s.root=D.objects.new('Truck',None); sc.collection.objects.link(root); K=[]
        pt=mat('Cab','dfe2df',.26,0,Coat_Weight=.9,Coat_Roughness=.05); dk=steel('Frame',(.03,.03,.032),(.10,.098,.095),.5,.35); rub=mat('Tyre','121213',.82); al=steel('Alu',(.42,.42,.42),(.68,.68,.67),.30,.18); gl=mat('Glass','0a1013',.04,0,Coat_Weight=1.); tl=steel('Stripe',(.2,.2,.2),(.45,.44,.42),.35,.12,(.010,.24,.20)); red=emit('Tail','ff2412',9); amb=emit('Amb','ff9a2a',5); wd=deck('Deck',1.1,'b9aa98',1.,.6,.5)
        for x in(-.42,.42): K.append(box('Beam',x-.05,x+.05,-6,5.1,.72,.98,dk,.01))
        K+=[box('Deck',-1.24,1.24,-6,2.4,1.10,1.18,wd,.004),box('EdgeL',-1.28,-1.22,-6.03,2.42,1.0,1.20,tl,.01),box('EdgeR',1.22,1.28,-6.03,2.42,1.0,1.20,tl,.01),box('Tailb',-1.28,1.28,-6.09,-6.0,.96,1.20,dk,.01),box('Headb',-1.26,1.26,2.42,2.50,1.1,2.35,tl,.02)]+[box('Cross',-1.2,1.2,-5.6+.8*i-.04,-5.6+.8*i+.04,.98,1.10,dk) for i in range(10)]
        # cab: a drawn profile pushed out sideways, corners rounded
        pr=[(2.72,.62),(4.62,.62),(4.86,.86),(4.88,1.55),(4.60,2.62),(4.32,2.86),(2.95,2.90),(2.72,2.74)]; bm=bmesh.new(); a=[bm.verts.new((-1.2,y,z)) for y,z in pr]; f=bm.faces.new(a); e=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,vec=(2.4,0,0),verts=[v for v in e['geom'] if isinstance(v,bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bmesh.ops.bevel(bm,geom=[q for q in bm.edges if q.calc_face_angle(0)>.3],offset=.075,segments=4,profile=.5,affect='EDGES'); me=D.meshes.new('Cab'); bm.to_mesh(me); bm.free(); me.shade_smooth(); me.set_sharp_from_angle(angle=.7); K.append(ob('Cab',me,pt))
        for sx in(-1,1):
            q=[(3.28,1.62),(4.60,1.62),(4.42,2.42),(3.28,2.42)]; K.append(mesh(f'SideW{sx}',[(sx*1.206,y,z) for y,z in q],[(0,1,2,3)],gl,False)); K.append(box(f'Door{sx}',sx*1.2-.008,sx*1.2+.008,3.20,3.215,.95,2.5,dk)); K.append(box(f'Door2{sx}',sx*1.2-.008,sx*1.2+.008,4.60,4.612,.95,1.6,dk)); K.append(box(f'Hnd{sx}',sx*1.21-.02,sx*1.21+.02,3.30,3.50,1.38,1.42,dk,.006)); K.append(box(f'Mir{sx}',sx*1.52-.10,sx*1.52+.10,4.62,4.70,1.70,2.22,dk,.03)); K.append(box(f'MirA{sx}',min(sx*1.18,sx*1.5),max(sx*1.18,sx*1.5),4.60,4.63,2.16,2.20,dk)); K.append(box(f'Tl{sx}',sx*1.02-.20,sx*1.02+.20,-6.115,-6.085,1.0,1.13,red,.01)); K.append(box(f'Am{sx}',sx*.66-.08,sx*.66+.08,-6.115,-6.085,1.0,1.13,amb,.01)); K.append(box(f'Belt{sx}',sx*1.204-.006,sx*1.204+.006,2.76,4.84,1.18,1.34,tl))
            K+=[box(f'Mk{sx}{i}',sx*1.285-.01,sx*1.285+.01,-5.4+1.7*i,-5.3+1.7*i,1.06,1.12,amb) for i in range(5)]+[box(f'Gd{sx}{i}',sx*1.16-.02,sx*1.16+.02,-3.0,2.0,.48+.22*i,.56+.22*i,al,.01) for i in range(2)]
        K+=[box('Visor',-1.05,1.05,4.44,4.72,2.60,2.68,dk,.02),box('Bump',-1.24,1.24,4.80,5.12,.42,.86,dk,.05),box('Grl',-.86,.86,4.86,4.92,.95,1.48,dk,.02),box('Cat',-.62,.62,-6.13,-6.08,.93,.97,al,.004)]+[box(f'Gs{i}',-.84,.84,4.91,4.94,1.0+.09*i,1.03+.09*i,al,.004) for i in range(5)]+[box(f'Bk{i}',-1.18,1.18,2.505,2.53,1.18+.16*i,1.24+.16*i,dk,.006) for i in range(7)]
        dfl=[(2.76,2.86),(4.28,2.86),(3.35,3.52),(2.76,3.60)]; bm=bmesh.new(); f=bm.faces.new([bm.verts.new((-1.02,y,z)) for y,z in dfl]); e=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,vec=(2.04,0,0),verts=[v for v in e['geom'] if isinstance(v,bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bmesh.ops.bevel(bm,geom=[q for q in bm.edges if q.calc_face_angle(0)>.3],offset=.09,segments=4,profile=.5,affect='EDGES'); me=D.meshes.new('Dfl'); bm.to_mesh(me); bm.free(); me.shade_smooth(); me.set_sharp_from_angle(angle=.7); K.append(ob('Dfl',me,pt))
        for sx in(-1,1): K+=[box(f'St{sx}{i}',min(sx*1.02,sx*1.24),max(sx*1.02,sx*1.24),4.36,4.80,.50+.26*i,.54+.26*i,al,.006) for i in range(2)]+[box(f'Fl{sx}',sx*.98-.30,sx*.98+.30,-5.36,-5.33,.16,.80,rub,.004),cyl(f'Air{sx}',(sx*.78,-.6,.74),.13,1.1,'Y',al,32,bevel=.03),box(f'Bx{sx}',min(sx*.66,sx*1.18),max(sx*.66,sx*1.18),-2.05,-1.25,.46,.96,dk,.02),cyl(f'Rs{sx}',(sx*1.30,2.60,2.02),.055,1.0,'Z',dk,20)]+[box(f'Rf{sx}{i}',sx*.62-.02+.0,sx*.62+.02,-6.10,-6.095,1.02+.0,1.10,red) for i in range(1)]
        K+=[cyl('Tank',(-.98,1.4,.78),.27,1.0,'Y',al,40,bevel=.02),cyl('Exh',(.86,2.62,1.9),.075,2.2,'Z',al,32),box('Flap',-1.22,1.22,-5.95,-5.92,.38,.98,rub),box('Plate',-.26,.26,-6.12,-6.10,.78,.90,mat('Pl','e6e4da',.5))]
        s.wheels=[]; tp=[(.27,-.15),(.30,-.16),(.47,-.155),(.51,-.13),(.52,-.09),(.505,-.05),(.52,-.04),(.52,.04),(.505,.05),(.52,.09),(.51,.13),(.47,.155),(.30,.16),(.27,.15)]; rp=[(0,.06),(.10,.06),(.12,.11),(.16,.11),(.18,.02),(.24,.0),(.27,.14),(.285,.14),(.285,-.14)]
        for y,db in((3.75,0),(-3.35,1),(-4.62,1)):
            for sx in(-1,1):
                for d in range(1+db):
                    e=D.objects.new('Wh',None); sc.collection.objects.link(e); e.parent=root; e.location=(sx*(1.05-.34*d),y,.52); t=lathe('Ty',tp,(0,0,0),rub,56); r=lathe('Rim',rp,(0,0,0),al,48); L=[t,r]+[box('Tr',.512*math.cos(k*math.pi/24)-.018,.512*math.cos(k*math.pi/24)+.018,.512*math.sin(k*math.pi/24)-.018,.512*math.sin(k*math.pi/24)+.018,z-.036,z+.036,rub) for k in range(48) for z in(-.088,0,.088)]+[cyl('Nut',(.14*math.cos(k*.785),.14*math.sin(k*.785),.115),.014,.03,'Z',al,6) for k in range(8)]
                    for o in L: o.parent=e; o.rotation_euler=(0,sx*math.pi/2,0); o.location=Matrix.Rotation(sx*math.pi/2,3,'Y')@o.location
                    s.wheels.append(e)
                K.append(lathe('Fend',[(.60,-.2),(.62,-.2),(.62,.2),(.60,.2)],(0,0,0),dk,48)); f=K[-1]; f.rotation_euler=(0,math.pi/2,0); f.location=(sx*.98,y,.52); f.scale=(1,1,1.0); 
                me=f.data; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.x>-.12],context='VERTS'); bm.to_mesh(me); bm.free()
        cem=concrete('Cem'); vol=concrete('Vol','volcanic'); FI=.0045 if LQ else .003; ST=[stack_mesh('TS0','3',1,0,6),stack_mesh('TS1','3',2,.3,6),stack_mesh('TS2','15',3,0,6)]; pw=deck('PalW',.9,'c4b6a4',1.,.72,.5); st=mat('Strap','e08a1c',.6)
        for i in range(4):
            for j in(-1,1): 
                v=(i==1); o=inst(ST[(i+j)%3] if not v else ST[0],vol if v else cem,(j*.615,-5.3+1.27*i,1.30),(0,0,0),name='Load'); o.parent=root; p=box('Pal',j*.615-.6,j*.615+.6,-5.3+1.27*i-.6,-5.3+1.27*i+.6,1.18,1.295,pw); p.parent=root
            yy=-5.3+1.27*i; V=[(-1.25,yy,1.15),(-1.23,yy,2.512),(1.23,yy,2.512),(1.25,yy,1.15)]; m=[]; [m.extend([(x,y-.025,z+.004),(x,y+.025,z+.004)]) for x,y,z in V]; q=mesh('Strap',m,[(0,2,3,1),(2,4,5,3),(4,6,7,5)],st,False); q.parent=root
        rb=mat('Rebar','4b3b33',.55,.85); r=np.random.default_rng(1); 
        for k,(cx,cz) in enumerate(((-.72,1.38),(-.30,1.38))):
            for i in range(46): a=r.uniform(0,6.28); q=.15*math.sqrt(r.random()); o=cyl('Rb',(cx+q*math.cos(a),1.05,cz+q*math.sin(a)),.0085,2.5,'Y',rb,8); o.parent=root
        tw=deck('Timber',1.2,'ffffff',1.,1.05,.75)
        for i in range(5):
            for j in range(6): o=box('Tb',.10+.18*i,.27+.18*i,-.15+.02*r.random(),2.3-.05*r.random(),1.24+.105*j,1.335+.105*j,tw,.003); o.parent=root
        for o in K: o.parent=root
# ---------------------------------------------------------------- the building
class house:
    """Concrete frame with block walls. .set(b,fly,plaster): b = how many blocks (0..1) stand, floor by floor; the rest are on their way."""
    NX,NY,FL,H=(4,3,4,3.2); BX,BY=3.285,3.285
    def __init__(s,seed=1,glow=6.):
        NX,NY,FL,H,BX,BY=s.NX,s.NY,s.FL,s.H,s.BX,s.BY; s.LX,s.LY=NX*BX,NY*BY; X0,Y0=-s.LX/2,-s.LY/2; cm=mat('Conc','8d8a84',.88); fr=paintw('Frame','brushed_concrete',1.6,(1.75,1.85,2.1),.006); s.frame=[]; P=[];R=[]; s.win=[]
        for f in range(FL+1): s.frame.append((f*H-.25 if f else -.1,box(f'Slab{f}',X0-.22,-X0+.22,Y0-.22,-Y0+.22,f*H-.25,f*H,fr,.01)))
        for f in range(FL):
            for i in range(NX+1):
                for j in range(NY+1): s.frame.append((f*H,box('Col',X0+i*BX-.17,X0+i*BX+.17,Y0+j*BY-.17,Y0+j*BY+.17,f*H,f*H+H-.25,fr,.008)))
        rng=np.random.default_rng(seed)
        def bay(o,ax,f,win,nrm):       # one opening between two columns: o = its left end, ax = direction
            n=14
            for r in range(n):
                z=f*H+.10+r*.2085
                cnt=7
                for k in range(cnt):
                    d=.17+.21+k*.41+(-.0 if r%2 else 0)-.0; 
                    if win and 4<=r<=10 and 2<=k<=4: continue
                    P.append((o[0]+ax[0]*(d+.0),o[1]+ax[1]*(d+.0),z)); R.append(0 if ax[0] else math.pi/2)
            if win: s.win.append((o,ax,f,nrm))
        for f in range(FL):
            for i in range(NX):
                for y,n in((Y0,-1),(-Y0,1)): bay((X0+i*BX,y),(1,0),f,(i+f)%5!=4,(0,n))
            for j in range(NY):
                for x,n in((X0,-1),(-X0,1)): bay((x,Y0+j*BY),(0,1),f,j!=1,(n,0))
        s.P=np.array(P); s.R=np.array(R); s.n=len(P); s.cem=concrete('HCem'); s.vol=concrete('HVol','volcanic'); pr=block_mesh('3'); s.sw=Swarm('HB',[pr],s.cem,s.n,seed); s.ph=rng.random(s.n); s.rn=rng.normal(0,1,(s.n,6)); o=s.P[:,2]+.9*(s.ph-.5)+.25*np.sin(s.P[:,0]); s.order=np.argsort(np.argsort(o))/s.n
        # plaster skin with window openings; it burns away from the top through a noise edge
        g=G('Skin'); PP=g.n('NewGeometry').outputs['Position']; x,y,z=g.xyz(PP); lv=g.t.nodes.new('ShaderNodeValue'); lv.name='LV'; n=g.noise(1.1,6,.62,v=PP); e=g.sub(g.add(z,g.mul(g.sub(n,.5),5.)),lv.outputs[0]); n1=g.noise(.8,6,.6,v=PP); c=g.mix(g.rng(n1,.3,.7),(.52,.47,.40),(.68,.63,.55)); b=g.bsdf(c,0.,.92,g.bump(g.noise(30,6,.6,v=PP),.01,.4)); tr=g.n('BsdfTransparent'); mx=g.n('MixShader',{0:g.ma('GREATER_THAN',e,0.)}); g.L(b.outputs[0],mx.inputs[1]); g.L(tr.outputs[0],mx.inputs[2]); g.L(mx.outputs[0],g.out.inputs[0]); s.skin=g.m; s.lv=lv; T=.115; SK=[]
        def wallp(o,ax,L,nrm,wins):
            q=lambda u,z:(o[0]+ax[0]*u+nrm[0]*(T+.12),o[1]+ax[1]*u+nrm[1]*(T+.12),z); us=sorted({0.,L,*[v for a,b_,_,_ in wins for v in(a,b_)]}); zs=sorted({0.,FL*H+.9,*[v for _,_,a,b_ in wins for v in(a,b_)]}); V=[];F=[]
            for a,b_ in zip(us,us[1:]):
                for c_,d in zip(zs,zs[1:]):
                    if any(a>=w[0]-1e-4 and b_<=w[1]+1e-4 and c_>=w[2]-1e-4 and d<=w[3]+1e-4 for w in wins): continue
                    k=len(V); V+=[q(a,c_),q(b_,c_),q(b_,d),q(a,d)]; F.append((k,k+1,k+2,k+3))
            return mesh('Skin',V,F,s.skin,False)
        def ws(ax,o,nrm): return [((w[0][0]-o[0])*ax[0]+(w[0][1]-o[1])*ax[1]+.99,(w[0][0]-o[0])*ax[0]+(w[0][1]-o[1])*ax[1]+2.24,w[2]*H+.83,w[2]*H+2.29) for w in s.win if w[3]==nrm]
        e=.24
        for o,ax,L,nrm in(((X0,Y0),(1,0),s.LX,(0,-1)),((X0,-Y0),(1,0),s.LX,(0,1)),((X0,Y0),(0,1),s.LY,(-1,0)),((-X0,Y0),(0,1),s.LY,(1,0))): 
            w=ws(ax,o,nrm); w=[(a+e,b+e,c,d) for a,b,c,d in w]; SK.append(wallp((o[0]-ax[0]*e,o[1]-ax[1]*e),ax,L+2*e,nrm,w))
        s.skins=SK; wf=mat('WinF','2b2622',.4,.5); s.lit=[]; s.wobj=[]
        for i,(o,ax,f,nrm) in enumerate(s.win):
            z0,z1=f*H+.83,f*H+2.29; a=(o[0]+ax[0]*.99+nrm[0]*.02,o[1]+ax[1]*.99+nrm[1]*.02); b=(o[0]+ax[0]*2.24+nrm[0]*.02,o[1]+ax[1]*2.24+nrm[1]*.02); on=rng.random()<.62; m=s.pane(f'Lit{i}',('ffb066','ff9c4a','ffc68c')[i%3] if on else '1c2634',glow*rng.uniform(.4,1.) if on else .05,z0,z1); s.lit.append(m); p=mesh('Win',[(*a,z0),(*b,z0),(*b,z1),(*a,z1)],[(0,1,2,3)],m,False); bx=lambda u0,u1,zz0,zz1:box('WF',min(a[0]+ax[0]*u0,a[0]+ax[0]*u1)-.03*abs(nrm[0]),max(a[0]+ax[0]*u0,a[0]+ax[0]*u1)+.05*abs(nrm[0]),min(a[1]+ax[1]*u0,a[1]+ax[1]*u1)-.03*abs(nrm[1]),max(a[1]+ax[1]*u0,a[1]+ax[1]*u1)+.05*abs(nrm[1]),zz0,zz1,wf); s.wobj.append((f*H+2.29,[p,bx(0,.05,z0,z1),bx(1.20,1.25,z0,z1),bx(.6,.65,z0,z1),bx(0,1.25,z0,z0+.05),bx(0,1.25,z1-.05,z1)]))
    def pane(s,nm,col,e,z0,z1):
        g=G(nm); P=g.n('NewGeometry').outputs['Position']; x,y,z=g.xyz(P); u=g.add(x,y); fold=g.add(.72,g.mul(g.ma('SINE',g.add(g.mul(u,58.),g.mul(g.noise(3.,2,.5,v=P),5.))),.28)); up=g.rng(z,z0,z1,.35,1.15); e_=g.mul(g.mul(fold,up),e); b=g.bsdf((.02,.025,.03),0.,.12,emit=tuple(lin(col)[:3]),est=e_); return g.m
    def set(s,b,t=0.,skin=99.,frame=99.,centre=(0,0,0)):
        """b: standing share 0..1; a block leaves over a short stretch of b, spiralling out and down to the centre as it shrinks to dust."""
        s.lv.outputs[0].default_value=skin; [setattr(k,'hide_render',skin<-3) for k in s.skins]
        for z,o in s.frame: h=lerp(0,1,cl((frame-z)/1.2)); o.hide_render=h<=0; o.scale=(1,1,1); o.location.z=-(1-h)*.0
        for z,L in s.wobj: [setattr(o,'hide_render',skin<z+1.2) for o in L]
        q=np.clip((s.order-b)/.34,0,1); e=q*q*(3-2*q); a=e*(2.6+1.2*s.rn[:,0]*.3); C_=np.array(centre); d=s.P-C_; r=np.hypot(d[:,0],d[:,1]); th=np.arctan2(d[:,1],d[:,0])+a; out=r*(1+.75*np.sin(np.pi*np.minimum(1,e*1.25)))*(1-.93*vss(.45,1,e))+.5*e*s.rn[:,1]*(1-e); z=s.P[:,2]+np.sin(np.pi*np.minimum(1,e*1.5))*(1.5+.8*s.rn[:,2])*(e>0); z=z*(1-vss(.35,1,e))+(.15+.5*s.ph)*vss(.35,1,e)
        s.sw.set(np.stack([C_[0]+out*np.cos(th),C_[1]+out*np.sin(th),z],1),np.stack([s.rn[:,3]*e*3,s.rn[:,4]*e*3,s.R+a+s.rn[:,5]*e*2],1),(1-.92*vss(.62,1,e))*(e<.995)); return e
def town(n=900,seed=4,rmin=34,rmax=420,h0=lambda x,y:0*x,lit=1.,avoid=None,day=False):
    """Quiet blocks of flats around: one box, many sizes, windows drawn in the shader and some of them lit."""
    r=np.random.default_rng(seed); q=r.random(n)**.62; R=rmin+(rmax-rmin)*q; a=r.uniform(0,6.283,n); x,y=R*np.cos(a),R*np.sin(a); k=np.ones(n,bool) if avoid is None else ~avoid(x,y); x,y=x[k],y[k]; m=len(x); w=r.uniform(9,17,m); d=r.uniform(9,17,m); h=3.2*r.integers(3,8,m)+1; z=h0(x,y)-1
    g=G('Town'); info=g.n('ObjectInfo'); P=g.n('NewGeometry').outputs['Position']; px,py,pz=g.xyz(P); nx,ny,nz=g.xyz(g.n('NewGeometry').outputs['True Normal']); u=g.add(g.mul(px,g.ma('ABSOLUTE',ny)),g.mul(py,g.ma('ABSOLUTE',nx))); cu=g.ma('FRACT',g.mul(u,1/2.7)); cz=g.ma('FRACT',g.mul(pz,1/3.2)); wn=g.mul(g.mul(g.rng(cu,.30,.33),g.rng(cu,.70,.67)),g.mul(g.rng(cz,.30,.33),g.rng(cz,.76,.73))); wn=g.mul(wn,g.rng(g.ma('ABSOLUTE',nz),.5,.4))
    cell=g.n('TexWhiteNoise',{'Vector':g.vec(g.ma('FLOOR',g.mul(u,1/2.7)),g.ma('FLOOR',g.mul(pz,1/3.2)),g.mul(info.outputs['Random'],91.))}).outputs[0]; on=g.mul(wn,g.ma('GREATER_THAN',cell,.60)); base=g.mix(info.outputs['Random'],(.30,.255,.205),(.56,.50,.42)); base=g.mix(g.mul(g.noise(.25,6,.65,v=P),.35),base,(.2,.17,.14)); c=g.mix(wn,base,(.03,.04,.05)); LN=g.t.nodes.new('ShaderNodeValue'); LN.name='LIT'; LN.outputs[0].default_value=lit; warm=g.mix(g.rng(cell,.6,1.),(1,.40,.12),(1,.66,.34)); g.bsdf(c,0.,g.sub(.92,g.mul(wn,.75)),emit=warm,est=g.mul(on,g.mul(LN.outputs[0],g.add(.35,g.mul(g.sub(cell,.6),2.4)))))
    b=box('TB',-.5,.5,-.5,.5,0,1,g.m); me=b.data; D.objects.remove(b); s=Swarm('TownS',[me],g.m,m,seed); s.set(np.stack([x,y,z],1),np.stack([0*x,0*x,r.choice([0,.12,-.2,.4],m)+0*x],1),np.stack([w,d,h],1)); s.lit=LN; return s

def dayblock(seed):
    """One block of flats seen by day: real openings with depth, balconies, wooden screens, wall units, tanks on the roof. Face attribute 'kd': 0 wall 1 glass 2 trim 3 wood 4 machine."""
    r=np.random.default_rng(seed); bay=r.uniform(2.9,3.6); nx,ny=int(r.integers(4,7)),int(r.integers(3,6)); L,W=nx*bay,ny*bay; F=int(r.integers(4,9)); H=3.2; V=[];FA=[];K=[];WR=[];rw=np.random.default_rng(seed+900)
    def q(a,b,c,d,k,w=-1.): n=len(V); V.extend((a,b,c,d)); FA.append((n,n+1,n+2,n+3)); K.append(k); WR.append(w)
    def bx(f,u0,u1,d0,d1,z0,z1,k): 
        c=[f(u,d,z) for z in(z0,z1) for u,d in((u0,d0),(u1,d0),(u1,d1),(u0,d1))]; [q(c[a],c[b],c[e],c[g],k) for a,b,e,g in((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0))]
    fs=[(nx,L,lambda u,d,z:(u-L/2,-W/2-d,z)),(ny,W,lambda u,d,z:(L/2+d,u-W/2,z)),(nx,L,lambda u,d,z:(L/2-u,W/2+d,z)),(ny,W,lambda u,d,z:(-L/2-d,W/2-u,z))]; ww=r.uniform(1.1,1.7); style=int(r.integers(0,3)); bal=[set(np.flatnonzero(r.random(n)<.36)) for n,_,_ in fs]; scr=r.random()<.45
    for s,(n,Lx,f) in enumerate(fs):
        bx(f,0,Lx,-.02,0,-9,0,0)
        for j in range(F):
            z0=j*H; band=.07 if style==1 else 0
            for i in range(n):
                a,b=i*bay,(i+1)*bay; m=(a+b)/2; B=i in bal[s] and j>0; w=(ww+.55 if B else ww)/2; lo=z0+(.12 if B else 1.0); hi=z0+2.55
                if j==0 and s==0: w,lo,hi=bay*.40,z0+.15,z0+2.75
                u0,u1=m-w,m+w; D_=.30
                q(f(a,0,z0),f(b,0,z0),f(b,0,lo),f(a,0,lo),0); q(f(a,0,hi),f(b,0,hi),f(b,0,z0+H),f(a,0,z0+H),0); q(f(a,0,lo),f(u0,0,lo),f(u0,0,hi),f(a,0,hi),0); q(f(u1,0,lo),f(b,0,lo),f(b,0,hi),f(u1,0,hi),0)
                q(f(u0,0,lo),f(u0,-D_,lo),f(u0,-D_,hi),f(u0,0,hi),0); q(f(u1,-D_,lo),f(u1,0,lo),f(u1,0,hi),f(u1,-D_,hi),0); q(f(u0,0,lo),f(u1,0,lo),f(u1,-D_,lo),f(u0,-D_,lo),0); q(f(u0,-D_,hi),f(u1,-D_,hi),f(u1,0,hi),f(u0,0,hi),0); q(f(u0,-D_,lo),f(u1,-D_,lo),f(u1,-D_,hi),f(u0,-D_,hi),1,rw.random())
                bx(f,m-.035,m+.035,-D_,-D_+.05,lo,hi,2); bx(f,u0,u1,-D_,-D_+.05,hi-.62,hi-.56,2); t=r.random()
                if B:
                    bx(f,a+.18,b-.18,0,1.15,z0-.16,z0,2); 
                    if style==2: bx(f,a+.18,b-.18,1.07,1.15,z0,z0+1.0,0); [bx(f,x,x+.08,0,1.15,z0,z0+1.0,0) for x in(a+.18,b-.26)]
                    else: bx(f,a+.18,b-.18,1.10,1.15,z0+.98,z0+1.04,4); [bx(f,x,x+.03,1.11,1.14,z0,z0+1.,4) for x in np.linspace(a+.2,b-.23,11)]
                else:
                    bx(f,u0-.12,u1+.12,0,.12,lo-.10,lo,2)
                    if scr and t<.55 and j>0: bx(f,u0-.10,u1+.10,0,.42,lo-.05,hi+.10,3); [bx(f,u0-.12,u1+.12,.42,.45,z,z+.07,2) for z in np.linspace(lo,hi,5)]
                    elif t>.68 and j>0: bx(f,m-.45,m+.45,.02,.36,lo-.78,lo-.18,4); bx(f,m-.30,m+.12,.36,.37,lo-.72,lo-.26,1)
            if band and j: bx(f,0,Lx,0,.09,z0-.14,z0+.06,2)
        bx(f,-.06,Lx+.06,-.22,.06,F*H-.05,F*H+1.05,0); bx(f,-.12,Lx+.12,-.28,.12,F*H+1.05,F*H+1.17,2)
    f=lambda u,d,z:(u,d,z); q((-L/2,-W/2,F*H),(L/2,-W/2,F*H),(L/2,W/2,F*H),(-L/2,W/2,F*H),2); cx=r.uniform(-L*.25,L*.25); bx(f,cx-1.7,cx+1.7,-1.6,1.9,F*H,F*H+2.9,0); bx(f,cx-1.85,cx+1.85,-1.75,2.05,F*H+2.9,F*H+3.05,2)
    for i in range(int(r.integers(2,5))):
        x,y,R_=r.uniform(-L*.4,L*.4),r.uniform(-W*.38,W*.38),r.uniform(.55,.8); z=F*H+.5; n=16; [q((x+R_*math.cos(a),y+R_*math.sin(a),z),(x+R_*math.cos(b),y+R_*math.sin(b),z),(x+R_*math.cos(b),y+R_*math.sin(b),z+1.5),(x+R_*math.cos(a),y+R_*math.sin(a),z+1.5),5) for a,b in((k*6.2832/n,(k+1)*6.2832/n) for k in range(n))]; [q((x,y,z+1.85),(x+R_*math.cos(a),y+R_*math.sin(a),z+1.5),(x+R_*math.cos(b),y+R_*math.sin(b),z+1.5),(x,y,z+1.85),5) for a,b in((k*6.2832/n,(k+1)*6.2832/n) for k in range(n))]; bx(f,x-R_*.8,x+R_*.8,y-R_*.8,y+R_*.8,F*H,z,4)
    for i in range(int(r.integers(2,6))): x,y=r.uniform(-L*.42,L*.42),r.uniform(-W*.40,W*.40); bx(f,x-.5,x+.5,y-.45,y+.45,F*H+.1,F*H+1.0,4)
    me=D.meshes.new(f'Day{seed}'); me.from_pydata(V,[],FA); assert not me.validate(); a=me.attributes.new('kd','FLOAT','FACE'); a.data.foreach_set('value',np.array(K,np.float32)); a=me.attributes.new('wr','FLOAT','FACE'); a.data.foreach_set('value',np.array(WR,np.float32)); a=me.attributes.new('wz','FLOAT','CORNER'); a.data.foreach_set('value',np.tile(np.array([0,0,1,1],np.float32),len(FA))); return me,max(L,W)
def daytown(n,seed,rmin,rmax,h0,avoid=None,lit=0.):
    r=np.random.default_rng(seed); q=r.random(n)**.62; R=rmin+(rmax-rmin)*q; a=r.uniform(0,6.283,n); x,y=R*np.cos(a),R*np.sin(a); k=np.ones(n,bool) if avoid is None else ~avoid(x,y); x,y=x[k],y[k]; keep=[]
    for i in np.argsort(np.hypot(x,y)):
        if all((x[i]-x[j])**2+(y[i]-y[j])**2>19.5**2 for j in keep): keep.append(i)
    x,y=x[keep],y[keep]; m=len(x); g=G('Day'); at=g.t.nodes.new('ShaderNodeAttribute'); at.attribute_name='kd'; kd=at.outputs['Fac']; rd=g.n('ObjectInfo').outputs['Random']; P=g.n('NewGeometry').outputs['Position']; isk=lambda v:g.mul(g.ma('GREATER_THAN',kd,v-.5),g.ma('LESS_THAN',kd,v+.5))
    ra=g.n('ValToRGB',{0:rd}); ra.color_ramp.interpolation='CONSTANT'; e=ra.color_ramp.elements; cs=[(.60,.53,.43),(.50,.40,.29),(.68,.64,.57),(.43,.33,.24),(.62,.50,.36),(.55,.52,.48),(.66,.58,.46),(.38,.31,.25)]; e[0].position=0; e[0].color=(*cs[0],1); e[1].position=1/8; e[1].color=(*cs[1],1)
    for i,c in enumerate(cs[2:],2): e.new(i/8).color=(*c,1)
    n1=g.noise(.35,6,.65,v=P); st=g.noise(1.6,5,.7,v=P,st=(1,1,.10)); c=g.mix(g.mul(g.rng(n1,.35,.75),.30),ra.outputs[0],(.25,.20,.155)); c=g.mix(g.mul(g.rng(st,.54,.80),.34),c,(.20,.165,.13)); c=g.mix(isk(2),c,(.58,.54,.47)); c=g.mix(isk(3),c,(.17,.085,.04)); c=g.mix(isk(4),c,(.50,.50,.48)); c=g.mix(isk(5),c,(.74,.73,.70)); c=g.mix(isk(1),c,(.025,.034,.040)); em={}
    if lit:      # evening: about four windows in ten are lit, each with its own warmth, brighter towards the ceiling lamp, some behind a curtain
        fa=lambda nm:(lambda q:(setattr(q,'attribute_name',nm),q.outputs['Fac'])[1])(g.t.nodes.new('ShaderNodeAttribute')); wr,wz=fa('wr'),fa('wz'); wh=g.n('TexWhiteNoise',{'Vector':g.vec(g.mul(wr,973.),g.mul(rd,517.),3.)}); cell=wh.outputs['Value']; c2=g.xyz(wh.outputs['Color'])[1]
        LN=g.t.nodes.new('ShaderNodeValue'); LN.outputs[0].default_value=lit; on=g.mul(g.ma('GREATER_THAN',wr,-.5),g.ma('GREATER_THAN',cell,.60)); cur=g.ma('GREATER_THAN',c2,.55); inside=g.add(g.mul(g.sub(1.,cur),g.add(.30,g.mul(g.ma('POWER',wz,2.),1.1))),g.mul(cur,.55))
        em=dict(emit=g.mix(c2,(1,.40,.13),(1,.68,.38)),est=g.mul(on,g.mul(LN.outputs[0],g.mul(inside,g.add(.6,g.mul(g.sub(cell,.6),2.6))))))
    g.bsdf(c,0.,g.sub(.90,g.mul(isk(1),.80)),g.bump(g.noise(7,5,.6,v=P),.012,.3),**em)
    B=[dayblock(100+i) for i in range(5 if LQ else 12)]; s=Swarm('DayS',[b[0] for b in B],g.m,m,seed); s.set(np.stack([x,y,h0(x,y)-.3],1),np.stack([0*x,0*x,r.choice([0,.12,-.2,.4],m)+np.pi/2*r.integers(0,4,m)],1),np.ones(m)); print('daytown',m); s.lit=LN if lit else None; return s
