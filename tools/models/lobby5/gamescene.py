"""Draws what is really in the running game (a list of all parts), without a screenshot"""
import sys; sys.path[:0]=["/root/ax","/root/lo","/root/mp","/root/lb"]
from ax import *; import lib,glob,json,axv as view,scene
from mathutils import Matrix
B=view.L
def lines():
    out=[]
    for f in sys.argv[2].split(','):
        t=open(f).read()
        if f.endswith('.json'): t=json.loads(t)[0]['text']
        out+=[l for l in t.split('\n') if l[:2] in('M ','P ') and len(l.split())>=20]
    return out
lib.D='/mnt/user-data/outputs/gm/ModelData/'; raw,rows=lib.unpack(); ROW={r[0]:r for r in rows}
bpy.ops.wm.read_factory_settings(use_empty=True)
mats={}
def mat(kind):
    if kind in mats: return mats[kind]
    m=bpy.data.materials.new(kind); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; b=N['Principled BSDF']; v=N.new('ShaderNodeVertexColor'); v.layer_name='c'; o=N.new('ShaderNodeObjectInfo'); x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs['Factor'].default_value=1; L.new(v.outputs[0],x.inputs[6]); L.new(o.outputs['Color'],x.inputs[7]); L.new(o.outputs['Alpha'],b.inputs['Alpha'])
    if kind=='Neo': L.new(x.outputs[2],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1.35; b.inputs['Base Color'].default_value=(0,0,0,1); b.inputs['Specular IOR Level'].default_value=0
    else: L.new(x.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value={'Mar':.18,'Smo':.38,'Con':.75}.get(kind,.8)
    mats[kind]=m; return m
ME={}
def mesh(n,kind):
    if (n,kind) in ME: return ME[n,kind]
    if n=='lilac':
        V,N0,F,C=scene.load('Cherry')[0]['Leaf']; V=(V-(V.min(0)+V.max(0))/2)/(V.max(0)-V.min(0)); N=N0[F]
    elif n in ROW: V,F,N,C=lib.mesh(raw,ROW[n]); C=np.ones((len(V),3)) if C is None else C
    else:
        V=np.array([(x,y,z) for x in(-.5,.5) for y in(-.5,.5) for z in(-.5,.5)]); q=((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)); F=np.array([t for a,b,c,d in q for t in((a,b,c),(a,c,d))]); N=None; C=np.ones((8,3))
    me=bpy.data.meshes.new('x'); me.from_pydata(V.tolist(),[],F.tolist()); a=me.color_attributes.new('c','FLOAT_COLOR','CORNER'); a.data.foreach_set('color',np.c_[C[F].reshape(-1,3)**2.2,np.ones(len(F)*3)].ravel().astype(np.float32))
    if N is not None: me.polygons.foreach_set('use_smooth',[True]*len(F)); me.normals_split_custom_set(N.reshape(-1,3).tolist())
    me.materials.append(mat(kind)); ME[n,kind]=me; return me
def build():
    c=0
    for l in lines():
        a=l.split(); n=a[1]; p=np.array(a[2:14],float); s=np.array(a[14:17],float); R=p[3:].reshape(3,3); nm=n if a[0]=='M' else 'box'
        if n=='Leaves': nm='lilac'; a[17]='ffffff'
        if n=='Trunk': nm='ArcCypress_Wood'; s=s*[.12,.75,.12]
        if n=='Statue': a[17]='c9a45a'; s=s*[.4,1,.5]
        me=mesh(nm,a[18]); o=bpy.data.objects.new(n,me); T=np.eye(4); T[:3,:3]=R@np.diag(s); T[:3,3]=p[:3]; o.matrix_world=Matrix(T.tolist()); h=a[17]; o.color=(*[(int(h[i:i+2],16)/255)**2.2 for i in(0,2,4)],1-float(a[19])); bpy.context.collection.objects.link(o); c+=1
        if n=='ArcDome_Sky' or n=='ArcStars_Sky': o.visible_diffuse=False; o.visible_shadow=False; o.visible_transmission=False
    print('parts',c)
if __name__=='__main__':
    W,Hh,sp=map(int,sys.argv[1].split(':')); build()
    V=dict(scene.VIEWS); V.update(json.loads(os.environ.get('VIEWS','{}')))
    for n in sys.argv[3:]: e,to,f=V[n]; scene.view_shot(e,to,f,f'/root/ax/g_{n}.png',W,Hh,sp,None); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type in('LIGHT','CAMERA')]
