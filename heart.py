# The heart of the block: a dark studio. The family of sizes hangs in the air, the two hollow patterns open up, and the camera leaves through a hole.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from base import *
N=72; grad('0b1012','10181a','050708',.6); bk=plane('Back',(0,5.5,.6),15,11,emit('BackM','17766c',1.),'Y'); nt=D.materials['BackM'].node_tree; e=next(n for n in nt.nodes if n.type=='EMISSION'); tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Location'].default_value=(-1.0,-1.0,0); mp.inputs['Scale'].default_value=(2,2,2); gr=nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type='SPHERICAL'; mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=.34; nt.links.new(tc.outputs['UV'],mp.inputs[0]); nt.links.new(mp.outputs[0],gr.inputs[0]); nt.links.new(gr.outputs[1],mu.inputs[0]); nt.links.new(mu.outputs[0],e.inputs[1]); bk.visible_glossy=False
FI=.0032 if LQ else .0017
cem=concrete('Cem','cement',True); vol=concrete('Vol','volcanic',True); our=concrete('Our','cement',True,mark=True,fix=.42)
A=inst(block_mesh('3',FI),our,name='A'); B=inst(block_mesh('7',FI),vol,name='B'); fam=[inst(block_mesh('15',FI),cem,name='C'),inst(block_mesh('10',FI),vol,name='D'),inst(block_mesh('solid',FI),cem,name='E')]
mo=Dust('Mote',260,dustmat('MoteM','ffe6c4',.8,.9)); mp_=np.random.default_rng(3).random((260,4))
area('Key',(-2.3,-1.05,1.25),(0,0,0),96,'fff1df',.55,.55); area('Rim',(1.6,1.6,1.1),(0,0,0),120,'9fe8df',.4,1.4,spec=.0); area('RimL',(-1.9,1.2,.7),(0,0,0),95,'ffd2a0',.4,1.4,spec=0); area('Top',(0,.2,2.2),(0,0,0),70,'dfe9f2',1.6); area('Low',(.6,-2.4,-.2),(0,0,0),16,'ffb978',1.4,.4)
hole=point('Hole',(0,0,0),0,'ffe2bd',.05)
glow=plane('Beyond',(0,2.2,0),5,5,emit('BeyondM','ffd9a6',1.)); GM=next(n for n in D.materials['BeyondM'].node_tree.nodes if n.type=='EMISSION'); glow.visible_diffuse=False; glow.visible_glossy=False
# what waits behind the block is the morning road, out of focus: sand, a dark hill, a pale sky with the sun in it
def beyond():
    nt=D.materials['BeyondM'].node_tree; n=nt.nodes.new; L=nt.links.new; em=GM; out=next(q for q in nt.nodes if q.type=='OUTPUT_MATERIAL')
    ge=n('ShaderNodeNewGeometry'); sx=n('ShaderNodeSeparateXYZ'); L(ge.outputs['Position'],sx.inputs[0])
    no=n('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=1.1; no.inputs['Detail'].default_value=5; L(ge.outputs['Position'],no.inputs['Vector'])
    def m(op,x,y):
        q=n('ShaderNodeMath'); q.operation=op
        for i,v in enumerate((x,y)):
            if isinstance(v,(int,float)): q.inputs[i].default_value=v
            else: L(v,q.inputs[i])
        return q.outputs[0]
    z=sx.outputs['Z']; x=sx.outputs['X']; hill=m('ADD',m('MULTIPLY',m('SUBTRACT',x,-.3),.42),m('MULTIPLY',m('SUBTRACT',no.outputs[0],.5),.5)); up=m('GREATER_THAN',z,.06); sky=m('GREATER_THAN',z,m('ADD',hill,.10))
    r=n('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.40; e[0].color=(.95,.80,.58,1); e[1].position=.95; e[1].color=(.42,.56,.70,1); L(m('ADD',m('MULTIPLY',z,.5),.4),r.inputs[0])
    def mix(f,c0,c1):
        q=n('ShaderNodeMix'); q.data_type='RGBA'; L(f,q.inputs[0])
        for i,c in((6,c0),(7,c1)):
            if isinstance(c,tuple): q.inputs[i].default_value=(*c,1)
            else: L(c,q.inputs[i])
        return q.outputs[2]
    ground=mix(no.outputs[0],(.20,.13,.08),(.52,.37,.23)); land=mix(up,ground,(.085,.075,.05)); col=mix(sky,land,r.outputs[0])
    dx=m('SUBTRACT',x,-.62); dz=m('SUBTRACT',z,.42); d=m('ADD',m('MULTIPLY',dx,dx),m('MULTIPLY',dz,dz)); sun=m('DIVIDE',.05,m('ADD',d,.02))
    q=n('ShaderNodeMix'); q.data_type='RGBA'; q.blend_type='ADD'; q.clamp_result=False; L(m('MINIMUM',m('MULTIPLY',sun,.9),1.),q.inputs[0]); L(col,q.inputs[6]); q.inputs[7].default_value=(1.5,1.15,.75,1); L(q.outputs[2],em.inputs[0])
    tr=n('ShaderNodeBsdfTransparent'); ms=n('ShaderNodeMixShader'); L(tr.outputs[0],ms.inputs[1]); L(em.outputs[0],ms.inputs[2]); L(ms.outputs[0],out.inputs[0]); return ms.inputs[0]
SEE=beyond()
def place_(o,p,r): o.location=p; o.rotation_euler=[math.radians(x) for x in r]
C=cams([(0,(.10,-1.25,.42),(0,0,0),50,2.8,(0,-.08,.05)),(24,(-.24,-1.62,.66),(.04,0,-.03),44,4),(46,(-.12,-1.86,.46),(.02,0,-.045),43,5.6),(60,(-.27,-.80,.13),(-.27,0,.11),44,4,(-.27,0,.11)),(71,(-.27,-.02,.11),(-.27,1,.11),30,4,(-.27,.6,.11))],
       [(0,(.05,-1.7,.55),(0,0,-.02),56,2.8,(0,-.08,.05)),(24,(-.22,-2.5,1.0),(0,0,-.06),52,4),(46,(-.10,-2.75,.84),(0,0,-.06),51,5.6),(60,(-.1,-1.0,.10),(-.16,0,.06),46,4),(71,(-.20,-.02,.12),(-.20,1,.12),30,4,(-.2,.6,.12))],off=[(0,.10,0),(46,.045,0),(62,0,0),(71,0,0)],offP=[(0,0,-.12),(46,0,-.12),(62,0,0),(71,0,0)])
def upd(f):
    a=ss(0,30,f); e=ss(42,60,f); tl=1.0 if TALL else 0.
    # both face us with their holes: tilt 90 so the hollow axis looks at the camera
    pA=v3((0,0,0),(-.27,0,.11) if not TALL else (-.20,0,.12),ss(6,34,f)); pB=v3((.9,.6,.1),(.22,0,.11) if not TALL else (.24,0,.12),ss(4,34,f))
    place_(A,pA,(lerp(18,90,a),lerp(-6,0,a),lerp(38,0,a)+6*math.sin(f/18)*(1-e)*a)); place_(B,pB,(lerp(60,90,a),0,lerp(-50,0,a)-6*math.sin(f/18+.6)*(1-e)))
    for i,o in enumerate(fam):
        q=ss(12+4*i,40+3*i,f); t=((-.40+.41*i,-.16,-.21) if not TALL else (-.29+.29*i,-.10,-.23)); p=v3((1.3,1.0,-.4+.3*i),t,q); r=72
        place_(o,p,(lerp(20,r,q),0,lerp(80,-22+4*math.sin(f/20+i),q)*(1-e*.4)))
    hole.location=A.location+Vector((0,.35,0)); hole.data.energy=14*ss(40,66,f); SEE.default_value=ss(47,58,f); GM.inputs[1].default_value=.8+1.3*ss(50,71,f); glow.hide_render=f<48
    C(f); mo.set(np.stack([-1.4+2.8*mp_[:,0]+.02*f/25,-1.2+3*mp_[:,1],-.8+1.7*np.mod(mp_[:,2]+f/25*.02,1)],1),.0012+.0028*mp_[:,3]**3)
go(N,upd,{'heart':(46,{'three':(-.27,-.10,.21),'seven':(.22,-.1,.21),'sizes':(.46,-.02,-.13)})})
