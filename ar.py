# ar.py PRODUCT : one product at its real size as GLB and USDZ for "see it in your space". The hand-built materials are baked onto a light mesh.
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import kit; kit.AS=os.environ.get('AS',kit.AS)
exec(compile(open(HERE+'/turn.py').read().split('\nfor f in S:')[0],'turn.py','exec'))
import numpy as np
T=int(os.environ.get('TEX','2048')); TRI=int(os.environ.get('TRI','36000')); O=os.path.dirname(d_)+'/ar_'+K; os.makedirs(O,exist_ok=True); t0=time.time()
H.rotation_euler=(0,0,0); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
src=[o for o in H.children_recursive if o.type in('MESH','CURVE')]; bm=bmesh.new()
for o in src: me=D.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); bm.from_mesh(me)
lo=D.meshes.new('Low'); bm.to_mesh(lo); bm.free(); L=D.objects.new(K,lo); sc.collection.objects.link(L); lo.materials.clear()
def only(o,extra=()):
    bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in(*extra,o)]; bpy.context.view_layer.objects.active=o
only(L); lo.calc_loop_triangles(); n=len(lo.loop_triangles)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.object.mode_set(mode='OBJECT')
if n>TRI: m=L.modifiers.new('Dec','DECIMATE'); m.ratio=TRI/n; m.use_collapse_triangulate=True; bpy.ops.object.modifier_apply(modifier='Dec')
bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38)); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT')
pm=D.materials.new('Product'); pm.use_nodes=True; nt=pm.node_tree; pb=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'); lo.materials.append(pm); slot=nt.nodes.new('ShaderNodeTexImage')
def img(nm,s,col=False): i=D.images.new(nm,s,s,alpha=False); i.colorspace_settings.name='sRGB' if col else 'Non-Color'; return i
mats={s.material for o in src for s in o.material_slots if s.material}; keep={}
def emit(name):      # show one input of the hand-built material as plain light, so it can be baked as it is
    for m in mats:
        q=m.node_tree; out=next(x for x in q.nodes if x.type=='OUTPUT_MATERIAL' and x.is_active_output); keep.setdefault(m.name,out.inputs[0].links[0].from_socket)
        p=next(x for x in q.nodes if x.type=='BSDF_PRINCIPLED'); e=q.nodes.new('ShaderNodeEmission'); i=p.inputs[name]
        if i.is_linked: q.links.new(i.links[0].from_socket,e.inputs[0])
        else: v=i.default_value; e.inputs[0].default_value=tuple(v) if hasattr(v,'__len__') else (v,v,v,1)
        q.links.new(e.outputs[0],out.inputs[0])
def back():
    for m in mats: q=m.node_tree; q.links.new(keep[m.name],next(x for x in q.nodes if x.type=='OUTPUT_MATERIAL' and x.is_active_output).inputs[0])
def bake(i,kind,spp):
    slot.image=i; nt.nodes.active=slot; sc.cycles.samples=spp; only(L,src); b=r.bake; b.use_selected_to_active=True; b.cage_extrusion=.004; b.max_ray_distance=.012; b.margin=12
    bpy.ops.object.bake(type=kind,use_selected_to_active=True,cage_extrusion=.004,max_ray_distance=.012,margin=12); print('BAKED',kind,round(time.time()-t0,1),flush=True)
fl.hide_render=True; L.hide_render=False
c=img('color',T,True); ro=img('rough',T//2); nm=img('normal',T//2); ao=img('ao',T//2)
emit('Base Color'); bake(c,'EMIT',4); emit('Roughness'); bake(ro,'EMIT',4); back(); bake(nm,'NORMAL',8)
for o in src: o.hide_render=True
slot.image=ao; nt.nodes.active=slot; only(L); sc.cycles.samples=48; sc.world.light_settings.distance=.25; bpy.ops.object.bake(type='AO',use_selected_to_active=False,margin=12)
def px(i): a=np.empty(i.size[0]*i.size[1]*4,np.float32); i.pixels.foreach_get(a); return a.reshape(i.size[1],i.size[0],4)
A=np.kron(px(ao)[...,:3],np.ones((2,2,1),np.float32)); C_=px(c); C_[...,:3]*=.30+.70*A; c.pixels.foreach_set(C_.ravel()); c.update()       # the inside of the cells stays dark
for i in(c,ro,nm): i.filepath_raw=f'{O}/{i.name}.jpg'; i.file_format='JPEG'; i.save(quality=88)
nt.nodes.remove(slot)
def tx(i): x=nt.nodes.new('ShaderNodeTexImage'); x.image=i; return x
nt.links.new(tx(c).outputs[0],pb.inputs['Base Color']); nt.links.new(tx(ro).outputs[0],pb.inputs['Roughness']); q=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tx(nm).outputs[0],q.inputs['Color']); nt.links.new(q.outputs[0],pb.inputs['Normal'])
only(L); L.location=(0,0,-min(v.co.z for v in lo.vertices)); bpy.ops.object.transform_apply(location=True)
bpy.ops.export_scene.gltf(filepath=f'{O}/{K}.glb',use_selection=True,export_image_format='JPEG',export_image_quality=82,export_yup=True,export_animations=False)
bpy.ops.wm.usd_export(filepath=f'{O}/{K}.usdz',selected_objects_only=True,export_animation=False,export_materials=True,convert_orientation=True,export_global_forward_selection='NEGATIVE_Z',export_global_up_selection='Y')
print('DONE',K,'size',[round(x,3) for x in L.dimensions],'tris',len(lo.polygons),round(time.time()-t0,1),{f:os.path.getsize(f'{O}/{f}')//1024 for f in os.listdir(O)},flush=True)
