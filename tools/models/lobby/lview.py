"""quick looks: Cycles, few samples"""
from forge import *; import cv2
from mathutils import Matrix
MATS={'Metal':(.45,.4),'Gold':(.6,.32),'Stone':(0,.75),'Plain':(0,.5),'Wood':(0,.7),'Cloth':(0,.9),'Roof':(0,.6),'Leaf':(0,.9)}
def mat(z):
    m=bpy.data.materials.get('v'+z)
    if m: return m
    m=bpy.data.materials.new('v'+z); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']; c=n.new('ShaderNodeVertexColor'); c.layer_name='c'
    if z in('Glow','Glow2','Gem'): l.new(c.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1.6; l.new(c.outputs[0],b.inputs['Base Color'])
    else:
        l.new(c.outputs[0],b.inputs['Base Color']); me,ro=MATS.get(z,(0,.5)); b.inputs['Metallic'].default_value=me; b.inputs['Roughness'].default_value=ro
        if z=='Glass': b.inputs['Alpha'].default_value=.35; b.inputs['Roughness'].default_value=.05
    return m
def add(D,at=(0,0,0),turn=0):
    R=Ry(turn)
    for z,(V,N,F,C) in D.items():
        z=z.split('|')[-1]; n=len(F); me=bpy.data.meshes.new('x'); me.from_pydata((V@R.T+A(*at)).tolist(),[],np.asarray(F).tolist()); a=me.color_attributes.new('c','FLOAT_COLOR','CORNER'); a.data.foreach_set('color',np.c_[C[F].reshape(-1,3)**2.2,np.ones(n*3)].ravel().astype(np.float32)); me.polygons.foreach_set('use_smooth',[True]*n); me.normals_split_custom_set((N@R.T)[F].reshape(-1,3).tolist()); o=bpy.data.objects.new('x',me); o.data.materials.append(mat(z)); bpy.context.collection.objects.link(o)
def clear():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
def shot(eye,to,fov,W,Hh,out,samples=20,sun=(-.5,.9,.6),sky=(.5,.68,.95),ground=(.33,.55,.24)):
    sc=bpy.context.scene
    if ground is not None:
        me=bpy.data.meshes.new('g'); me.from_pydata([(-600,-.05,-600),(-600,-.05,600),(600,-.05,600),(600,-.05,-600)],[],[(0,1,2,3)]); o=bpy.data.objects.new('g',me); m=bpy.data.materials.get('gr') or bpy.data.materials.new('gr'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*[c**2.2 for c in ground],1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=1; me.materials.append(m); bpy.context.collection.objects.link(o)
    l=bpy.data.lights.new('s','SUN'); l.energy=3.4; l.angle=.03; l.color=(1,.95,.86); o=bpy.data.objects.new('s',l); d=-A(*sun); o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(o)
    w=bpy.data.worlds.get('w') or bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(*[c**2.2 for c in sky],1); w.node_tree.nodes['Background'].inputs[1].default_value=.9
    cam=bpy.data.cameras.new('c'); cam.angle=math.radians(fov); cam.clip_end=4000; co=bpy.data.objects.new('c',cam); bpy.context.collection.objects.link(co); sc.camera=co; f=(A(*to)-A(*eye)); f/=np.linalg.norm(f); r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r); u=np.cross(r,f); co.matrix_world=Matrix([[r[0],u[0],-f[0],eye[0]],[r[1],u[1],-f[1],eye[1]],[r[2],u[2],-f[2],eye[2]],[0,0,0,1]])
    sc.render.engine='CYCLES'; sc.cycles.samples=samples; sc.cycles.use_denoising=True; sc.cycles.max_bounces=3; sc.render.resolution_x,sc.render.resolution_y=W,Hh; sc.view_settings.view_transform='Standard'; sc.render.filepath=out; bpy.ops.render.render(write_still=True)
