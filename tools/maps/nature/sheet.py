import sys; sys.path.insert(0,'/root/lo'); import lview as v,pickle,cv2,numpy as np
v.MATS.update(P=(0,.9),A=(0,.9),B=(0,.9),T=(0,.8),H=(0,.8),W=(0,.8),C=(0,.9),K=(0,.95),S=(0,.7),D=(0,1),R=(0,.5),V=(.3,.12),N=(0,.9))
O=pickle.load(open('/root/nat/things.pkl','rb')); PC={'HouseCottage':'#e9ddc2','HouseVilla':'#c9d6dc','HouseFlats':'#dcc6a6'}
def put(n,x,z=0,turn=0,y=0):
    D={}
    for k,(V,N,F,C) in O[n].items(): c=C*np.array([int(PC[n][i:i+2],16)/255 for i in(1,3,5)]) if k=='P' and n in PC else C; D[k+'|'+(k if k!='G' else 'Glow')]=(V,N,F,c)
    v.add(D,(x,y,z),turn)
def sheet(L,eye,to,fov,f,W=1500,H=620,**k): v.clear(); [put(*q) for q in L]; v.shot(eye,to,fov,W,H,f,16,**k)
if __name__=='__main__':
    sheet([('HouseCottage',-75,0,20),('HouseVilla',-38,0,20),('HouseRow',5,0,20),('HouseFlats',58,-10,20),('HouseChurch',105,-10,30),('HouseWorks',10,-75,20)],(10,34,120),(14,12,0),62,'h.png')
    sheet([('Cabin34x26x11DWDW',-22,0,28),('Cabin30x24x11WDWD',24,0,-30),('SnowFir',0,-22),('SnowFir',52,-12,80),('SnowBank',-2,14,10),('SnowBush',-46,4),('Rock0snow',44,14),('Rock1snow',-52,-14,30)],(0,16,62),(0,6,0),62,'c.png',ground=(.95,.97,1))
    sheet([('HillW',-52,-10),('HillE',52,-10,0)],(0,42,110),(0,3,-8),62,'w.png',ground=(.95,.97,1))
    sheet([('HillR',-40,-20),('Rock0sand',18,6),('Rock1sand',36,8,20),('Cactus',52,0),('DryBush',44,14),('Pebblessand',26,18),('Cliff48x48',90,-20),('Rock0grey',60,14)],(20,26,86),(14,6,0),66,'d.png',ground=(.88,.74,.52))
