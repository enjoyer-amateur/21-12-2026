"""Every room from above, roof taken off"""
import sys; from rooms import *
def rooms(S): return [i for i in S.inst if WALL.match(i[0]) and abs(i[1])<S.size[0]/2+5 and abs(i[3])<S.size[1]/2+5]
def plan(S,i,W=400,H=330,cut=7.2):
    b=models().get(i[0]); lo=np.min([v[1].min(0) for v in b],0); hi=np.max([v[1].max(0) for v in b],0); y=i[2]; t=S.t; k=(t[:,:,1].max(1)<y+cut)&(t[:,:,1].max(1)>y-2)&(np.abs(t[:,:,0].mean(1)-i[1])<70)&(np.abs(t[:,:,2].mean(1)-i[3])<70); s=Scene.__new__(Scene); s.__dict__.update(S.__dict__); s.t,s.n,s.c,s.o,s.f=S.t[k],S.n[k],S.c[k],S.o[k],S.f[k]|1; a=math.radians(i[4]); c=np.array([i[1],y,i[3]]); w,d=hi[0]-lo[0],hi[2]-lo[2]; h=max(w*H/W*1.0,d)*1.12/2/math.tan(math.radians(20)); up=np.array([math.sin(a),0,math.cos(a)])
    e=c+[0,h+4,0]+up*h*.35; s.sz=np.full_like(S.sz[:1],0) if 0 else S.sz; return s.pic(e,c+[0,2,0],40*W/H,W,H,amb=1.0,sun=0.0,fog=0)
if __name__=='__main__':
    I=[];L=[]
    for k in sys.argv[2:] or KEYS:
        S=Scene(k)
        for i in rooms(S): I.append(plan(S,i)); L.append(f'{k[:6]} {i[0][:20]} {int(i[1])},{int(i[3])}')
    save(I,sys.argv[1],5,L); print(len(I))
