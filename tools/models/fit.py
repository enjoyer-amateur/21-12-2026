from p2 import *
F={}
for n in (1,2,3): F.update(load(f'outfits{n}.glb')[0])
FC=dict(Recruit=('5b7a45','3a4430',None),Ranger=('8a4b2a','4b3524',None),Polar=('5db4ea','f4f8fc','ffb347'),Ronin=('b3202c','2b2b36',None),Astro=('f2f5fa','ff8a1f','4fd8ff'),Shadow=('23243a','6a3fd0','c77bff'),Agent=('f2b632','b01e38','4fe0ff'),Dragon=('7d1420','f0d9a8','ff7a1f'))
def man(id,off,rot):
    o=[]
    for x,y,z,w,h,d,c in [(0,4,0,1.2,1.2,1.2,'ffcf9f'),(0,2,0,2,2,1,'8fa3c8'),(1.5,1.6,0,1,2.4,1,'ffcf9f'),(-1.5,1.6,0,1,2.4,1,'ffcf9f'),(.5,0,0,.98,2,1,'39415e'),(-.5,0,0,.98,2,1,'39415e')]:
        V=np.array([[a,b,e] for a in(-.5,.5) for b in(0,1) for e in(-.5,.5)],float)*[w,h,d]+[x,y,z]
        I=np.array([[0,1,3],[0,3,2],[4,6,7],[4,7,5],[0,4,5],[0,5,1],[2,3,7],[2,7,6],[0,2,6],[0,6,4],[1,5,7],[1,7,3]]); o.append(tri((V,None,I,None),c,off,rot))
    for k,v in F.items():
        a,slot,z=k.split('_')
        if a!=id: continue
        c=FC[id]['ABG'.index(z)]
        o.append(tri(v,c,off,rot))
        if slot in('Shoulder','Wrist','Boot'): o.append(tri((v[0]*[-1,1,-1],*v[1:]),c,off,rot))
    return o
if __name__=='__main__':
    o=[]
    for i,k in enumerate(FC): x=(i-3.5)*6.4; o+=man(k,(x,0,0),20)+man(k,(x,-8,3),205)
    o=[tuple(a.astype(np.float32) for a in t) for t in o]
    pic(o,(0,1,58),(0,-1.2,0),48,1800,720,'fit.png')
