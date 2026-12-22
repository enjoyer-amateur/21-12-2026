import sys,pickle,os; from forge import *; import models as M, cv2
def build(i):
    P=M.ALL[i](); return {f'Crate{i+1}_{a}|{z}':v for a,p in P.items() for z,v in finish(p).items()}
def pose(i,name,V,q):
    a=name.split('_')[1].split('|')[0]; mv=M.MOVE[i].get(a)
    if a=='Core': return V+A(*mv[0])+A(*mv[2])*q
    if not mv: return V
    h,t,s=[A(*x) for x in mv]; R=Rx(t[0]*q)@Ry(t[1]*q)@Rz(t[2]*q); return (V-h)@R.T+h+s*q
def mat(z,glow):
    m=bpy.data.materials.new(z); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']; c=n.new('ShaderNodeVertexColor'); c.layer_name='c'
    if z in('Glow','Gem'):
        e=n.new('ShaderNodeEmission'); x=n.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; l.new(c.outputs[0],x.inputs[6]); x.inputs[7].default_value=(*[(v**2.2) for v in(H(glow) if z=='Glow' else (1,1,1))],1); l.new(x.outputs[2],e.inputs[0]); e.inputs[1].default_value=3.2 if z=='Glow' else 1.25; l.new(e.outputs[0],n['Material Output'].inputs[0])
    else: l.new(c.outputs[0],b.inputs['Base Color']); b.inputs['Metallic'].default_value={'Metal':.5,'Pearl':.08}.get(z,0); b.inputs['Roughness'].default_value={'Metal':.38,'Pearl':.2}.get(z,.55)
    return m
def render(items,eye,to,fov,W,Hh,out,samples=40):
    """items: list of (dict of pieces, crate number, how far open, offset, turn)"""
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    sc=bpy.context.scene
    for D,i,q,at,turn in items:
        extra=[]
        for k,(V,N,F,C) in D.items():
            z=k.split('|')[1]; R=Ry(turn); reps=[(np.eye(3),A(0,0,0))]
            if 'Shard' in k: reps=[(Rz(r)@Ry(r*3),A(*p)) for r,p in(((8,(-3.9,3.9,.6)),(-10,(3.9,4.0,.4)),(-6,(-3.8,1.5,.8)),(9,(3.85,1.6,.7))) if i==3 else ((20,(-3.3,6.6,.5)),(-15,(4.2,6.0,.3)),(-30,(-4.8,4.3,.4)),(12,(4.6,1.6,.6)),(40,(-3.2,1.0,1))))]
            for r_,p_ in reps:
                n=len(F); me=bpy.data.meshes.new('x'); X=(pose(i,k,V@r_.T*(1 if i==3 or 'Shard' not in k else .8)+p_,q))@R.T+A(*at); me.from_pydata(X.tolist(),[],F.tolist()); a=me.color_attributes.new('c','FLOAT_COLOR','CORNER'); a.data.foreach_set('color',np.c_[C[F].reshape(-1,3)**2.2,np.ones(n*3)].ravel().astype(np.float32)); me.polygons.foreach_set('use_smooth',[True]*n)
                mv=M.MOVE[i].get(k.split('_')[1].split('|')[0]); NN=N@r_.T
                if mv and 'Core' not in k: t=A(*mv[1])*q; NN=NN@(Rx(t[0])@Ry(t[1])@Rz(t[2])).T
                me.normals_split_custom_set((NN@R.T)[F].reshape(-1,3).tolist()); o=bpy.data.objects.new('x',me); o.data.materials.append(mat(z,M.GLOW[i])); bpy.context.collection.objects.link(o)
        lt=bpy.data.lights.new('g','POINT'); lt.energy=160*q+20; lt.color=tuple(H(M.GLOW[i])**2.2); lt.shadow_soft_size=.8; lo=bpy.data.objects.new('g',lt); lo.location=A(*at)+A(0,3.2,0); bpy.context.collection.objects.link(lo)
    def area(loc,e,s,c): l=bpy.data.lights.new('a','AREA'); l.energy=e; l.size=s; l.color=c; o=bpy.data.objects.new('a',l); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(o)
    k=np.linalg.norm(A(*eye)-A(*to))/14; area(A(*to)+A(-9,12,9)*k,1500*k*k,7*k,(1,.97,.93)); area(A(*to)+A(11,7,3)*k,700*k*k,6*k,(.8,.88,1)); area(A(*to)+A(0,8,-12)*k,900*k*k,8*k,(.85,.9,1))
    w=bpy.data.worlds.get('w') or bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.022,.023,.028,1); w.node_tree.nodes['Background'].inputs[1].default_value=1
    cam=bpy.data.cameras.new('c'); cam.angle=math.radians(fov); co=bpy.data.objects.new('c',cam); co.location=eye; co.rotation_euler=(Vector(to)-Vector(eye)).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(co); sc.camera=co
    # Blender's own up is z, so the camera is turned by hand
    f=(A(*to)-A(*eye)); f/=np.linalg.norm(f); r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r); u=np.cross(r,f); from mathutils import Matrix; co.matrix_world=Matrix([[r[0],u[0],-f[0],eye[0]],[r[1],u[1],-f[1],eye[1]],[r[2],u[2],-f[2],eye[2]],[0,0,0,1]])
    sc.render.engine='CYCLES'; sc.cycles.samples=samples; sc.cycles.use_denoising=True; sc.cycles.max_bounces=4; sc.render.resolution_x,sc.render.resolution_y=W,Hh; sc.view_settings.view_transform='Standard'; sc.render.filepath=out; sc.render.image_settings.file_format='PNG'; bpy.ops.render.render(write_still=True); im=cv2.imread(out).astype(np.float32); b=np.clip(im-175,0,80)*1.0; g=cv2.GaussianBlur(b,(0,0),7)*.9+cv2.GaussianBlur(b,(0,0),22)*.9; cv2.imwrite(out,np.clip(im+g,0,255).astype(np.uint8))
if __name__=='__main__':
    ids=[int(a) for a in sys.argv[1:]] or range(1,7); TURN=[-26,-6,-30,0,0,0]; CAM=[(3.5,18.5),(3.0,17.5),(2.7,19),(3.4,20),(3.0,18),(4.1,23)]
    for i in ids:
        D=build(i-1); pickle.dump(D,open(f'/root/cr/c{i}.pkl','wb')); print(i,{k.split('_')[1]:len(v[2]) for k,v in D.items()},sum(len(v[2]) for v in D.values()),flush=True)
        for q in(1,0): y,d=CAM[i-1]; render([(D,i-1,q,(-.9*(i==3)*q,0,0),-TURN[i-1])],(0,y+d*.36,d),(0,y-(0 if q else .5),0),34,900,760,f'/root/cr/s{i}{q}.png',64)
