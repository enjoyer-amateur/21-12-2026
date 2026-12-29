import sys; sys.path[:0]=["/root/ax","/root/lo","/root/mp","/root/lb"]
from ax import *
import lview as L
L.MATS.update(Stone=(0,.55),Trim=(.35,.35),Gold=(.35,.35),Floor=(0,.22),Mirror=(.6,.12),Wood=(0,.6),Cloth=(0,.9),Leaf=(0,.9))
L.MATS.update(Liquid=(0,.3))
def shot(items,eye,to,fov,out,W=960,Hh=600,sp=16,strength=.9,sun=1.1,sky=(.36,.30,.56),pre=None,solidsky=True):
    L.clear()
    for D,at,turn in items: L.add({('Gem' if z=='Gem' else z):v for z,v in D.items()},at,turn)
    for m in bpy.data.materials:
        if m.name.startswith('v') and m.use_nodes:
            b=m.node_tree.nodes.get('Principled BSDF')
            if b and m.name in('vGlow','vGem'): b.inputs['Emission Strength'].default_value=1.25 if m.name=='vGlow' else .8; b.inputs['Base Color'].default_value=(0,0,0,1)
    if pre: pre()
    sc=bpy.context.scene; _r=bpy.ops.render.render
    import mathutils
    # night light like in the game
    l=bpy.data.lights.new('s','SUN'); l.energy=sun; l.angle=.1; l.color=(.72,.7,1); o=bpy.data.objects.new('s',l); o.rotation_euler=mathutils.Vector((.35,-.8,-.45)).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(o)
    w=bpy.data.worlds.get('w') or bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(*[c**2.2 for c in sky],1); w.node_tree.nodes['Background'].inputs[1].default_value=strength*2.2
    cam=bpy.data.cameras.new('c'); cam.angle=math.radians(fov); cam.clip_end=6000; co=bpy.data.objects.new('c',cam); bpy.context.collection.objects.link(co); sc.camera=co; f=(A(*to)-A(*eye)); f/=np.linalg.norm(f); r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r); u=np.cross(r,f); co.matrix_world=L.Matrix([[r[0],u[0],-f[0],eye[0]],[r[1],u[1],-f[1],eye[1]],[r[2],u[2],-f[2],eye[2]],[0,0,0,1]])
    sc.render.engine='CYCLES'; sc.cycles.samples=sp; sc.cycles.use_denoising=True; sc.cycles.max_bounces=3; sc.cycles.transparent_max_bounces=6; sc.render.resolution_x,sc.render.resolution_y=W,Hh; sc.view_settings.view_transform='Standard'; sc.render.filepath=out; bpy.ops.render.render(write_still=True)
def load(n): return pickle.load(open(f'/root/ax/out/{n}.pkl','rb'))[0]
FL=None
def floor(r=70):
    p=Part(); p.box(0,-1,0,r*2,1,r*2,'Floor','#4a4560',0); D=finish(p,ao=0,rays=2,floor=False); return D
if __name__=='__main__':
    F=floor()
    for n in sys.argv[1:]: shot([(load(n),(0,0,0),0),(F,(0,0,0),0)],(-26,17,66),(0,17,-4),58,f'/root/ax/v_{n}.png',760,560,12)
