"""preview with the store textures: python3 pv.py out.png fov ex,ey,ez tx,ty,tz name:x:y:z:turn[:s] ..."""
import sys; sys.path[:0]=["/root/ax","/root/lo","/root/mp","/root/lb"]
from ax import *; import axv as view, look; L=view.L
def texmat(key,base=None):
    """box projected texture times painted colour"""
    n='T'+key
    if n in bpy.data.materials: return bpy.data.materials[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; N,K=m.node_tree.nodes,m.node_tree.links; b=N['Principled BSDF']; v=N.new('ShaderNodeVertexColor'); v.layer_name='c'
    im=N.new('ShaderNodeTexImage'); im.image=bpy.data.images.load('/root/ax/tex/'+look.IMG[key]+'.png',check_existing=True); im.projection='BOX'; im.projection_blend=.25; co=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); s=1/look.MAT[key][1]; mp.inputs['Scale'].default_value=(s,s,s); K.new(co.outputs['Object'],mp.inputs['Vector']); K.new(mp.outputs[0],im.inputs[0])
    x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs['Factor'].default_value=1; K.new(v.outputs[0],x.inputs[6]); K.new(im.outputs[0],x.inputs[7]); K.new(x.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.75
    bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.5; bu.inputs['Distance'].default_value=.25; K.new(im.outputs[0],bu.inputs['Height']); K.new(bu.outputs[0],b.inputs['Normal']); return m

FOG=(.0052,'#4b4759')
def fog(k=None,col=None):
    """mist in every material: the farther the paler"""
    k=k or FOG[0]; col=col or FOG[1]
    for m in bpy.data.materials:
        if not m.use_nodes or m.get('fog'): continue
        N,K=m.node_tree.nodes,m.node_tree.links; o=[n for n in N if n.type=='OUTPUT_MATERIAL'][0]
        if not o.inputs[0].links: continue
        src=o.inputs[0].links[0].from_socket; cam=N.new('ShaderNodeCameraData'); a=N.new('ShaderNodeMath'); a.operation='MULTIPLY'; a.inputs[1].default_value=-k; K.new(cam.outputs['View Distance'],a.inputs[0]); e=N.new('ShaderNodeMath'); e.operation='EXPONENT'; K.new(a.outputs[0],e.inputs[0]); s=N.new('ShaderNodeMath'); s.operation='SUBTRACT'; s.inputs[0].default_value=1; K.new(e.outputs[0],s.inputs[1])
        em=N.new('ShaderNodeEmission'); em.inputs[0].default_value=(*[c**2.2 for c in H(col)],1); mx=N.new('ShaderNodeMixShader'); K.new(s.outputs[0],mx.inputs[0]); K.new(src,mx.inputs[1]); K.new(em.outputs[0],mx.inputs[2]); K.new(mx.outputs[0],o.inputs[0]); m['fog']=1
if __name__=='__main__':
    out,fov,e,t=sys.argv[1:5]; I=[]; L.clear(); f=lambda q:tuple(map(float,q.split(',')))
    for q in sys.argv[5:]:
        n,x,y,z,tu,*r=q.split(':'); D=pickle.load(open(f'/root/ax/out/{n}.pkl','rb'))[0]; s=A(*f(r[0])) if r and ',' in r[0] else float(r[0]) if r else 1.
        b=set(bpy.data.objects); L.add({k:(v[0]*s,v[1],v[2],look.grade(n,k,v[3])) for k,v in D.items()},f(f'{x},{y},{z}'),float(tu)); [o.data.materials.__setitem__(0,texmat(look.tex(n,k))) for o,k in zip([o for o in bpy.data.objects if o not in b],D) if look.tex(n,k)]
    F=view.floor(); b=set(bpy.data.objects); L.add({k:(v[0],v[1],v[2],look.grade('Ground',k,v[3])) for k,v in F.items()}); [o.data.materials.__setitem__(0,texmat('ArcFloor')) for o in bpy.data.objects if o not in b]
    c=L.clear; L.clear=lambda:None
    view.shot([],f(e),f(t),float(fov),out,1100,640,24,.62,1.4,(.36,.35,.46))
