from flick import *; import repack,sys
NR={r[0]:r for r in repack.moved()}
def sc():
    T,W,C,nm=scene(); P=[]; f=glob.glob('/tmp/claude-tool-results/*/*566861cf.txt')[0]; i=0; keep=np.ones(len(nm),bool)
    for l in open(f):
        a=l.split()
        if len(a)<18: continue
        k,n=a[0],a[1]; c=np.array(a[2:14],float); s=np.array(a[14:17],float); R=c[3:].reshape(3,3); q=W==i; t=T[q]
        loc=(t-c[:3])@R/s
        c2,s2=c[:3].copy(),s.copy()
        if k=='M' and n in repack.MOVE: o,w=ROW[n],NR[n]; r=s/o[6]; c2=c2+R@((w[5]-o[5])*r); s2=s*(w[6]/o[6])
        if n=='Floor': s2=s-np.array([.55,0,.4]) 
        if n=='Path': s2=s+np.array([0,.05,0]); c2=c2+[0,.025,0]
        if n=='PathEdge': keep[i]=False
        if n=='InnerGround': c2=c2-[0,.08,0]
        if n=='Arrival': c2=c2+[0,.17,0]
        if n=='CounterTop': s2=s+np.array([.4,0,.6])
        if n.startswith('Wheel') or n.startswith('Gift'): keep[i]=False
        T[q]=(loc*s2)@R.T+c2; i+=1
    m=keep[W]; return T[m],W[m],C[m],nm
if __name__=='__main__':
    T,W,C,nm=sc(); g=np.random.default_rng(0); m=6000; R=np.sqrt(g.uniform(0,165**2,m)); a=g.uniform(0,6.28,m); E=np.stack([R*np.sin(a),np.full(m,5.),-R*np.cos(a)],1); O=np.repeat(E,200,0); O[:,1]+=g.uniform(-1,9,len(O)); d=g.normal(size=(len(O),3)); d[:,1]*=.45; d/=np.linalg.norm(d,axis=1,keepdims=True)
    o,_=flicker(T,W,C,O,d,lambda w:nm[w][1]+'<'+nm[w][2])
    for k,v in sorted(o.items(),key=lambda x:-x[1][0])[:45]: print(v[0],' / '.join(k),v[1],'gap',v[2])
