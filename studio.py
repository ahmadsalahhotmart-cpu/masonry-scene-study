"""Still lives with concrete blocks in a colour studio: hard sun, seamless paper, one pigmented block.  SHOT: helix | plinth | stairs"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from base import *
import random
sc.view_settings.view_transform='Khronos PBR Neutral'; sc.view_settings.look='None'; sc.render.image_settings.quality=98
sc.cycles.diffuse_bounces=4; sc.cycles.max_bounces=8
def tone(m,val,pig=None,k=.8):
    nt=m.node_tree; b=bsdf(m); s=b.inputs['Base Color']; src=s.links[0].from_socket; h=nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Value'].default_value=val; h.inputs['Saturation'].default_value=.75; nt.links.new(src,h.inputs['Color']); o=h.outputs[0]
    e=nt.nodes.new('ShaderNodeMix'); e.data_type='RGBA'; e.inputs[0].default_value=.5; nt.links.new(o,e.inputs[6]); e.inputs[7].default_value=(.50,.485,.455,1) if not pig else (.62,.62,.62,1); o=e.outputs[2]
    if pig:
        x=nt.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; h.inputs['Saturation'].default_value=0; h.inputs['Value'].default_value=val*k; nt.links.new(o,x.inputs[6]); x.inputs[7].default_value=lin(pig); o=x.outputs[2]
    nt.links.new(o,s); return m
FI=.0045 if LQ else .0024
def pale(n,v=2.15): return tone(concrete(n,'cement',True),v)
def green(n,c='00c49a',v=3.4): return tone(concrete(n,'cement',True),v,c)
def cove(col,rough=.95,y=2.2,r=1.6):
    P=[(-1,-8.)]+[(0,0)]*0; pr=[(-9.,0.)]+[(y-r+r*math.sin(a),r-r*math.cos(a)) for a in [math.pi/2*i/24 for i in range(25)]]+[(y,12.)]
    V=[(x,p,z) for p,z in pr for x in(-14,14)]; F=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(pr)-1)]; o=mesh('Cove',V,F,mat('Cove',col,rough,Specular_IOR_Level=.2)); return o
def sun(e,rot,ang=.6,col='fff3e2'):
    l=bpy.data.lights.new('Sun','SUN'); l.energy=e; l.angle=math.radians(ang); l.color=lin(col)[:3]; o=bpy.data.objects.new('Sun',l); sc.collection.objects.link(o); o.rotation_euler=[math.radians(a) for a in rot]; return o
random.seed(5); H=.2
if SHOT=='helix':
    cove('006a57',y=1.7); world('bfe9dd',.55); sun(4.6,(48,-34,0))
    N=11
    for i in range(N):
        g_=i==6; inst(block_mesh('3',FI),green('G') if g_ else pale(f'P{i%4}',2.0+.12*(i%3)),(0,0,H/2+i*(H+.001)),(0,0,math.radians(-18+i*15.5)),name=f'B{i}')
    camera(62,16); look((0,-5.6,1.25),(.0,0,1.07)); kit.CAM.data.shift_x=.17
if SHOT=='plinth':
    cove('e9e6df',y=2.4); world('ffffff',.62); sun(4.2,(50,-42,0),.5)
    st=mat('St','005a4b',.55); box('P1',-.42,.42,-.42,.42,0,.62,st,.004); box('P2',-.31,.31,-.31,.31,.62,.72,mat('S2','e9e6df',.8),.004)
    inst(block_mesh('3',FI),pale('A',2.0),(0,0,.72+.2),(0,math.pi/2,math.radians(28)),name='A')
    camera(60,16); look((0,-5.2,1.15),(0,0,.66)); kit.CAM.data.shift_x=.17
if SHOT=='stairs':
    cove('6fbfa6',y=2.1); world('ffffff',.42); sun(4.2,(46,-38,0),.5); W_=.66
    for c in range(5):
        for k in range(c+1):
            t=c==4 and k==4; inst(block_mesh('3',FI),green('G','009a7c') if t else pale(f'P{(c+k)%4}',2.0+.1*((c*k)%3)),((2-c)*W_,0,H/2+k*(H+.001)),(0,0,math.pi if (c+k)%2 else 0),name=f'B{c}{k}')
    camera(50,16); look((0,-5.6,1.5),(0,0,.52)); 
def upd(t): pass
anch={f'c{c}':((2-c)*.66,-.1,(c+1)*.2) for c in range(5)}; anch.update({f'b{c}':((2-c)*.66,-.1,0.) for c in range(5)})
run(SHOT,1,upd,anch)
