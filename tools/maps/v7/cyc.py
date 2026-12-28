"""Pictures of the maps for voting and loading: real light (Cycles). python3 cyc.py <Map> [w h samples]"""
import sys,time; sys.path[:0]=['/root/v7']
from gv import *; from cams import CAM; import bpy, gc
k=sys.argv[1]; W,Hh,SP=(int(a) for a in(sys.argv[2:5] or (1024,576,64))); t0=time.time(); S=Scene(k); e,to,f=CAM[k]
LOOK={'OilRig':(3.7,'#ffd0a4',1.1,.0005),'HydroDam':(3.6,'#fff0d8',1.0,.00055),'Airport':(3.4,'#ffd3a0',1.0,.0005),'RocketBase':(3.9,'#ffe2b0',.95,.00055),'RailYard':(2.6,'#fff3e2',1.15,.0007),'CargoShip':(3.7,'#fff2dc',1.0,.0005),'FrostValley':(2.7,'#ffe6c8',.85,.0007)}[k]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; c=sc.cycles; c.samples=SP; c.use_denoising=True; c.max_bounces=4; c.diffuse_bounces=3; c.glossy_bounces=2; c.transmission_bounces=0; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; sc.render.resolution_x,sc.render.resolution_y=W,Hh; sc.render.film_transparent=False; sc.view_settings.view_transform='AgX' if 'AgX' in [i.identifier for i in sc.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Filmic'
sc.view_settings.view_transform='Standard'
lin=lambda a:np.where(np.asarray(a)<=.04045,np.asarray(a)/12.92,((np.asarray(a)+.055)/1.055)**2.4)
def mat(n,kind):
    m=bpy.data.materials.new(n); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; b=N['Principled BSDF']; v=N.new('ShaderNodeVertexColor'); v.layer_name='c'
    if kind=='glow': b.inputs['Base Color'].default_value=(0,0,0,1); L.new(v.outputs['Color'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=2.2
    elif kind=='water':
        b.inputs['Base Color'].default_value=(*lin(hexc({'FrostValley':'#8fc6de','OilRig':'#2c6d80','CargoShip':'#2f86a8'}.get(k,'#2f7f92'))),1); b.inputs['Roughness'].default_value=.12; t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=.35; t.inputs['Detail'].default_value=4; g=N.new('ShaderNodeNewGeometry'); L.new(g.outputs['Position'],t.inputs['Vector']); u=N.new('ShaderNodeBump'); u.inputs['Strength'].default_value=.35; u.inputs['Distance'].default_value=.6; L.new(t.outputs['Fac'],u.inputs['Height']); L.new(u.outputs['Normal'],b.inputs['Normal'])
    else: L.new(v.outputs['Color'],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.62; b.inputs['Specular IOR Level'].default_value=.35
    out=N['Material Output']; cd=N.new('ShaderNodeCameraData'); mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=-LOOK[3]; L.new(cd.outputs['View Distance'],mu.inputs[0]); ex=N.new('ShaderNodeMath'); ex.operation='EXPONENT'; L.new(mu.outputs[0],ex.inputs[0]); em=N.new('ShaderNodeEmission'); em.inputs['Color'].default_value=(*lin(hexc(SKY[k][0])),1); em.inputs['Strength'].default_value=.95; mx=N.new('ShaderNodeMixShader'); L.new(ex.outputs[0],mx.inputs[0]); L.new(em.outputs[0],mx.inputs[1]); L.new(b.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],out.inputs['Surface'])
    return m
names=np.array(S.obj,dtype=object); wat=np.array([n=='water' for n in names])[S.o]; glow=(S.f&2)>0
eye=np.array(e,float)
# many thin things have two layers of triangles back to back: only the one that looks at the camera stays
c_=np.round(S.t.mean(1)*50).astype(np.int64); h_=((c_[:,0]+(1<<20))<<42)|((c_[:,1]+(1<<20))<<21)|(c_[:,2]+(1<<20)); far_=(abs(c_)>=(1<<20)).any(1); h_[far_]=-1-np.flatnonzero(far_); n_=np.cross(S.t[:,1]-S.t[:,0],S.t[:,2]-S.t[:,0]); front=((eye-S.t.mean(1))*n_).sum(1)>0; o_=np.lexsort((~front,h_)); first=np.r_[True,h_[o_][1:]!=h_[o_][:-1]]; one=np.zeros(len(h_),bool); one[o_[first]]=True; print('double',int((~one).sum()),'of',len(one)); wat&=one; glow&=one; hide_=~one
for n,sel,kind in(('solid',~wat&~glow&~hide_,'solid'),('glow',glow&~wat,'glow'),('water',wat,'water')):
    T=S.t[sel]; 
    if not len(T): continue
    me=bpy.data.meshes.new(n); V=T.reshape(-1,3)[:,[0,2,1]]*np.array([1,-1,1],np.float32); nt=len(T); me.vertices.add(nt*3); me.vertices.foreach_set('co',V.ravel()); me.loops.add(nt*3); me.loops.foreach_set('vertex_index',np.arange(nt*3,dtype=np.int32)); me.polygons.add(nt); me.polygons.foreach_set('loop_start',np.arange(0,nt*3,3,dtype=np.int32)); 
    a=me.color_attributes.new('c','FLOAT_COLOR','POINT'); C=lin(np.clip(S.c[sel].reshape(-1,3),0,1)); a.data.foreach_set('color',np.c_[C,np.ones(len(C))].astype(np.float32).ravel()); me.update(); me.polygons.foreach_set('use_smooth',np.ones(nt,bool)); No=S.n[sel].reshape(-1,3)[:,[0,2,1]]*np.array([1,-1,1],np.float32); No/=np.maximum(np.linalg.norm(No,axis=1,keepdims=True),1e-6); me.normals_split_custom_set(No.tolist()); me.materials.append(mat(n,kind)); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); del T,V,C,No
if k in('OilRig','CargoShip'):
    bpy.ops.mesh.primitive_plane_add(size=8000,location=(0,0,{'OilRig':-27.,'CargoShip':-31.}[k])); bpy.context.object.data.materials.append(mat('sea','water'))
hor,top=(lin(hexc(a)) for a in SKY[k]); w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; N,L=w.node_tree.nodes,w.node_tree.links; bg=N['Background']; bg.inputs['Strength'].default_value=LOOK[2]; tc=N.new('ShaderNodeTexCoord'); se=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'],se.inputs[0]); r=N.new('ShaderNodeValToRGB'); L.new(se.outputs['Z'],r.inputs[0]); r.color_ramp.elements[0].position=0.; r.color_ramp.elements[0].color=(*hor,1); r.color_ramp.elements[1].position=.55; r.color_ramp.elements[1].color=(*top,1); L.new(r.outputs[0],bg.inputs['Color'])
import mathutils
l=np.array(SUN[k],float); l/=np.linalg.norm(l); d=bpy.data.lights.new('sun','SUN'); d.energy=LOOK[0]; d.color=lin(hexc(LOOK[1])); d.angle=.02; o=bpy.data.objects.new('sun',d); sc.collection.objects.link(o); o.rotation_euler=mathutils.Vector((l[0],-l[2],l[1])).to_track_quat('Z','Y').to_euler()
ca=bpy.data.cameras.new('c'); ca.angle=math.radians(f); ca.clip_end=9000; ca.clip_start=.5; o=bpy.data.objects.new('c',ca); sc.collection.objects.link(o); o.location=(e[0],-e[2],e[1]); q_=mathutils.Vector((to[0]-e[0],-(to[2]-e[2]),to[1]-e[1])); o.rotation_euler=q_.to_track_quat('-Z','Y').to_euler(); sc.camera=o
sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_depth='16'
sc.render.filepath=f'/root/v7/pics/{k}.png'; print('scene',round(time.time()-t0,1)); del S; gc.collect(); bpy.ops.render.render(write_still=True); print('done',round(time.time()-t0,1))
