from pv import *; import pickle; from models import fvn; D=pickle.load(open('/root/v6/frost_valley/models.pkl','rb')); O='/root/v6/frost_valley/out/'
def sh(name,L,eye,to,fov=55,**k): show([tri(D[fvn(n)],at,r,L=1.0) for n,at,r in L],O+name+'.png',eye,to,fov,**k)
if __name__=='__main__':
    sh('w1',[('Cabin34x26x11DWDW',(0,0,0),25),('FirA',(-30,0,6),0),('FirB',(27,0,-12),0),('FirC',(33,0,6),40),('FirYoung',(-20,0,16),0),('FirFar',(-34,0,-16),0),('SoftBush',(16,0,16),0)],[6,6,58],[0,9,0],60)
