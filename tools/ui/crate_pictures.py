"""Pictures of the six crates for the HUD: transparent, thick dark outline like the other icons"""
import sys; sys.path.insert(0,'/root/cr'); import pickle,bpy,cv2,numpy as np,types; show=types.ModuleType('show'); exec(open('/root/cr/show.py').read().split("if __name__")[0].replace("file_format='PNG'","file_format='PNG'; sc.render.image_settings.color_mode='RGBA'").replace("write_still=True); ","write_still=True); return; "),show.__dict__)

TURN=[-30,-24,-30,-24,-24,-20]; CAM=[(2.0,15.5),(2.0,15.5),(1.6,15.5),(2.6,18.5),(2.0,16.5),(3.6,22.5)]
for i in range(1,7):
    D=pickle.load(open(f'/root/cr/c{i}.pkl','rb')); D={k:v for k,v in D.items() if 'Shard' not in k}
    sc=bpy.context.scene; sc.render.film_transparent=True; sc.render.image_settings.color_mode='RGBA'; y,d=CAM[i-1]
    w=bpy.data.worlds.get('w'); 
    show.render([(D,i-1,.0,(0,0,0),-TURN[i-1])],(0,y+d*.42,d),(0,y,0),30,640,640,f'/root/cr/i{i}.png',48)
    a=cv2.imread(f'/root/cr/i{i}.png',cv2.IMREAD_UNCHANGED); print(i,a.shape,(a[...,3]>20).mean().round(2),flush=True)
