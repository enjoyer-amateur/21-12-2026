"""Landscape of the dam: the old Alps without what lies under the new terrain (ground region +-336 x +-256)."""
from mk import *
Z,h=pickle.load(open('/root/nat/BackHydroDam.pkl','rb')); out={}
for z,(V,N,F,C) in Z.items():
    c=V[F]; inn=(np.abs(c[:,:,0])<326).all(1)&(np.abs(c[:,:,2])<246).all(1); f=F[~inn]
    if len(f): u,i=np.unique(f,return_inverse=True); out[z]=(V[u],N[u],i.reshape(-1,3),C[u])
    print(z,len(F),len(f))
pickle.dump((out,h),open('/root/v6/hydro_dam/Back.pkl','wb')); print(h.shape,type(h))
