import os,sys; os.environ['MAPMODELS']='/root/v8/Models/'; sys.path[:0]=['/root/v7']
from gv import *
M=models(); 
class T(Scene):
    def __init__(s,items):
        s.key='RocketBase'; s.size=(60,60); s.T=[];s.N=[];s.C=[];s.O=[];s.F=[];s.obj=[];s.inst=[];s.parts=[];s.G=None
        for i in items: s.model(*i)
        s.add('g',np.array([[-60,0,-60],[-60,0,60],[60,0,60],[60,0,-60]],float),np.array([[0,1,0]]*4,float),np.array([[.45,.43,.4]]*4),np.array([[0,1,2],[0,2,3]]),1); s.finish()
one=(1,1,1); s=T([('MeshMeteorA',-14,0,0,0,None,one),('MeshMeteorB',14,0,-4,0,None,one),('MeshTankTrap',-4,0,14,20,None,one),('MeshRuinWall',9,0,13,-20,None,one),('Fence20',0,0,-20,0,None,one)])
save([s.pic((0,9,34),(0,2,0),62,900,560,2,amb=.5,sun=.8),s.pic((-20,6,18),(-14,2,0),60,900,560,2,amb=.5,sun=.8),s.pic((4,6,24),(3,3,13),50,900,560,2,amb=.5,sun=.8),s.pic((20,5,14),(13,2,-4),55,900,560,2,amb=.5,sun=.8)],'v1.jpg',2)
