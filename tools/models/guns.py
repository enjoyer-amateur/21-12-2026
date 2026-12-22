from flick import *
S=open('/mnt/user-data/uploads/21-12-2026/src/shared/Skins.luau').read(); hx=lambda s:np.array([int(s[i:i+2],16)/255 for i in(0,2,4)])
def parts(id):
    l=re.search(r'\n\t%s = \{ body.*'%id,S)[0]; g=lambda k:hx(re.search(k+r' = hex\("(\w+)"',l)[1]); P=[('Rifle_Base_Body',g('body')),('Rifle_Base_Metal',g('metal')),('Rifle_Base_Scope',g('scope')),('Rifle_Base_Butt',g('accent')),('Rifle_Base_Lens',g('lens'))]
    for k in('extra','glow'):
        q=re.search(k+r' = \{ "(\w+)", hex\("(\w+)"',l); P+=[('Rifle_'+q[1],hx(q[2]))] if q else []
    q=re.search(r'muzzle = "(\w+)"',l); P+=[('Rifle_'+q[1],g('accent'))] if q else ([('Rifle_Base_Muzzle',g('accent'))] if 'muzzle = true' in l else [])
    return P
def tris(P,s=1):
    T=[];W=[];C=[]
    for i,(n,c) in enumerate(P): V,F,_,_=mesh(raw,ROW[n]); T.append((V*ROW[n][6]+ROW[n][5])[F]*s); W.append(np.full(len(F),i)); C.append(np.broadcast_to(c,(len(F),3)))
    return np.concatenate(T),np.concatenate(W),np.concatenate(C)
if __name__=='__main__':
    ids=re.findall(r'\n\t(\w+) = \{ body',S); g=np.random.default_rng(1)
    def go(P,name,s,r):
        T,W,C=tris(P,s); m=160000; u=g.normal(size=(m,3)); u/=np.linalg.norm(u,axis=1,keepdims=True); lo,hi=T.reshape(-1,3).min(0),T.reshape(-1,3).max(0); O=u*r+(lo+hi)/2; Q=lo+(hi-lo)*g.random((m,3)); d=Q-O; d/=np.linalg.norm(d,axis=1,keepdims=True); o,n=flicker(T,W,C,O,d,lambda w:P[w][0])
        print(name,sorted([(v[0],' / '.join(k),v[1],v[2]) for k,v in o.items() if v[0]>8],reverse=True)[:5])
    for id in ids: go(parts(id),id,.74,16)
    for b in range(1,13): go([(r[0],np.array(c)) for r,c in zip([r for r in rows if r[0].startswith(f'Bullet{b}_')],([1,0,0],[0,1,0],[0,0,1]))],b,1.25,12)
