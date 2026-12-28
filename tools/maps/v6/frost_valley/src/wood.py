"""Things people built in Frost Valley: cabins, chapel, bridges, tower, headframe, lift, camp, small things."""
from models import *
SNOW='#f1f6fc'; DK='#33383f'; ST='#8b97a5'; IRON='#4a4f57'
sh=lambda c,k:np.clip(H(c)*k,0,1)
def mk(f,dist=5,k=.6,**a):
    def g():
        m=M(**a); m.fix=False; f(m); m.S=[]; return m.done(dist=dist,k=k)
    return g
def reg(n,**a):
    def d(f): MAKE[n]=mk(f,**a); return f
    return d
def logx(m,a,b,r,c,n=8,ends=True):
    """log from a to b"""
    a,b=np.array(a,float),np.array(b,float); d=b-a; l=np.linalg.norm(d); d/=l; u=np.array([0,1.,0]) if abs(d[1])<.9 else np.array([1.,0,0]); e=np.cross(d,u); e/=np.linalg.norm(e); T=np.stack([e,d,np.cross(e,d)],1); m.lathe([(r,0),(r,l)],c,n,a,'y','W',40,T)
    if ends: m.lathe([(0,0),(r,0)],'#c89a63',n,a,'y','W',40,T); m.lathe([(r,l),(0,l)],'#c89a63',n,a,'y','W',40,T)
def snowcap(m,x,y,z,w,d,h=.45,T=None,seed=0):
    """soft snow lying on a flat thing"""
    nx,nz=max(3,min(12,int(w/1.2)+2)),max(3,min(8,int(d/1.0)+2)); u,v=np.meshgrid(np.linspace(-1,1,nx),np.linspace(-1,1,nz)); k=np.clip(1-abs(u)**7,0,1)**.5*np.clip(1-abs(v)**5,0,1)**.5; Y=k*h*(1+.25*np.sin(u*4+seed)+.2*np.sin(v*3+seed*2)); P=np.stack([u*w/2,Y,v*d/2],-1); P=P@(np.eye(3) if T is None else np.asarray(T)).T+[x,y,z]; m.sheet(P,SNOW,'S')
def snowroof(m,w,run,ri,top,seed=0,th=1.1,z0=0,over=.25,T=np.eye(3),at=(0,0,0)):
    """one soft blanket over a ridge along x, half length w/2, slopes fall ri over run"""
    n=17; xs=np.r_[-w/2,np.linspace(-w/2+.45,w/2-.45,9),w/2]; an=math.atan2(ri,run); R_=[]
    for i,x in enumerate(xs):
        q=.25 if i in(0,len(xs)-1) else 1; r=[]
        for t in np.linspace(-1,1,n): e=1-abs(t)**8; h=th*q*(.4+.6*e)*(1+.13*math.sin(x*.5+t*5+seed)); ny,nz=(math.cos(an),math.sin(an)*np.sign(t)) if abs(t)>.05 else (1,0); r.append((x,top-ri*abs(t)+h*ny-(.35*q if abs(t)==1 else 0),t*(run+over)+h*nz*.8))
        r=[(x,top-ri-.1,-run-over*.6)]+r+[(x,top-ri-.1,run+over*.6)]; R_.append(r)
    P=np.array(R_)@np.asarray(T).T+np.array(at); m.sheet(P[::-1],sh(SNOW,1.),'S')
    for i in(0,-1): r=P[i]; c=r.mean(0)*0+P[i][len(r)//2]-np.array([0,.3,0]); k=len(r); V=np.r_[r,[c]]; N=np.repeat((np.asarray(T)@np.array([-1. if i==0 else 1.,0,0]))[None],k+1,0); m.add(V,N,[(j,j+1,k) for j in range(k-1)],SNOW,'S')
# --- cabin ---------------------------------------------------------------------------------------------------
def cabin(m,w,d,h,sides,parts,trim='#5f7f6a',wood='#94633c',seed=1):
    g=d*.36; r_=np.random.default_rng(seed); col=lambda k=1:sh(wood,k*(.86+.24*r_.random()))
    for q in parts:
        if q.get('roof'): continue
        T=Ry(q['r'])
        if q['w']>1.6:
            n=max(1,round(q['h']/1.35)); r=q['h']/n/2
            for i in range(n): c=np.array([q['x'],q['y']+r+2*r*i,q['z']]); a=T@np.array([q['w']/2,0,0]); logx(m,c-a,c+a,r*1.04,col(),8,q['w']<8)
        else: m.box(q['x'],q['y'],q['z'],q['w']+.1,q['h'],q['d'],sh(wood,.72),.05,T,'W')
    n=round(h/1.35); r=h/n/2
    for a in(-1,1):
        for b in(-1,1):
            for i in range(n):
                c=np.array([a*(w/2-.7),r+2*r*i,b*(d/2-.7)]); e=np.array([2.0,0,0]) if i%2 else np.array([0,0,2.0]); o=np.array([a*.4,0,0]) if i%2 else np.array([0,0,b*.4]); logx(m,c+o-e,c+o+e,r*1.22,col(1.08),8)
            m.box(a*(w/2-.4),-1.2,b*(d/2-.4),3.8,1.9,3.8,'#77818f',.4,Ry(r_.uniform(-8,8)),'K')
    for s in(-1,1): m.box(0,-1.3,s*(d/2-.7),w-3,1.2,1.9,'#6f7987',.2,zone='K'); m.box(s*(w/2-.7),-1.3,0,1.9,1.2,d-3,'#6f7987',.2,zone='K')
    for i,(k,(px,pz,ln)) in enumerate(zip(sides,((0,-d/2+.7,w),(w/2-.7,0,d-2.8),(0,d/2-.7,w),(-w/2+.7,0,d-2.8)))):
        T=Ry({0:0,1:-90,2:180,3:90}[i])
        def Bx(x,y,z,W,Hh,D,c,zone='W',b=.08): q=T@np.array([x,0,z],float)+np.array([px,0,pz]); m.box(q[0],y,q[2],W,Hh,D,c,b,T,zone)
        if k=='D':
            [Bx(s*5.4,0,0,1,10,2.2,trim) for s in(-1,1)]; Bx(0,10,0,12.4,1,2.3,trim); Bx(0,-.6,-2.0,11.4,.85,3.4,'#8b95a3','C',.12); q=T@np.array([0,0,-2.5])+np.array([px,0,pz]); Bx(0,10.9,-2.2,13.2,.35,3.4,sh(wood,.8)); snowcap(m,q[0],11.2,q[2],13.4,3.8,.7,T,i+seed); [m.bar(tuple(T@np.array([s*5.8,8.6,-1.0])+np.array([px,0,pz])),tuple(T@np.array([s*5.8,10.9,-3.4])+np.array([px,0,pz])),.45,sh(wood,1.05),'W') for s in(-1,1)]
            Bx(4.0,7.6,-1.5,.75,1.2,.75,'#ffd68c','G',.05); Bx(4.0,8.8,-1.5,1.1,.25,1.1,DK,'R',.05); Bx(4.0,9.0,-1.1,.18,.18,1.0,DK,'R',.03)
        if k=='W': Bx(0,3.1,0,ln,.5,2.3,trim); Bx(0,7.7,0,ln,.5,2.3,trim); [Bx(-ln/2+ln*j/4,3.4,0,.45,4.5,1.7,trim) for j in range(1,4)]; q=T@np.array([0,0,-1.2])+np.array([px,0,pz]); snowcap(m,q[0],3.58,q[2],ln,.9,.3,T,i)
        if k=='H': [(Bx(s*(ln/4+2),3.1,0,ln/2-4,.5,2.3,trim),Bx(s*(ln/4+2),7.7,0,ln/2-4,.5,2.3,trim),Bx(s*4.1,3.1,0,.5,5.1,2.3,trim),Bx(s*(ln/4+2),3.4,0,.4,4.5,1.7,trim)) for s in(-1,1)]
        if k=='B': [Bx(s*1.55,2.9,0,.5,3.4,2.2,trim) for s in(-1,1)]; Bx(0,2.7,0,4,.5,2.3,trim); Bx(0,5.9,0,4,.5,2.3,trim)
    m.box(0,h,0,w+.5,.6,d+.5,sh(wood,.9),.08,zone='W')
    for x in np.linspace(-w/2+4,w/2-4,4): m.box(x,h-.9,0,.9,.9,d-2.6,sh(wood,.66),.08,zone='W') # ceiling beams
    k=max(8,int((d+.2)/2.2)); bw=(d+.2)/k; hh=lambda z:max(.05,(g+.55)*(1-abs(z)/(d/2+.35)))
    for s in(-1,1):
        for i in range(k):
            z0=-d/2-.1+i*bw; z1=z0+bw-.08; L_=[(z0,0),(z1,0),(z1,hh(z1))]+([(0,hh(0))] if z0<0<z1 else [])+[(z0,hh(z0))]; m.ext([(q,y) for q,y in L_],.6,sh(LOG2,.86+.24*r_.random()),b=.03,at=(s*(w/2-.55),h+.55,0),zone='W',T=Ry(-90))
        m.lathe([(1.05,-.2),(1.5,-.2),(1.5,.35),(1.05,.35)],trim,14,(s*(w/2-.2),h+g*.42,0),'x','W',a0=0,a1=360,T=np.diag([s,1,s])); m.lathe([(0,.1),(1.1,.1)],'#ffd58a',14,(s*(w/2-.2),h+g*.42,0),'x','G',T=np.diag([s,1,s]))
    run,ri=d/2+2.2,g+.9; an=math.degrees(math.atan2(ri,run)); L=math.hypot(run,ri); top=h+.5+g+.45
    for s in(-1,1):
        T=Rx(s*an); c=np.array([0,top-ri/2-.2,s*run/2]); m.box(c[0],c[1]-.3,c[2],w+3.6,.6,L+.2,sh(wood,.7),.04,T,'W')
        for e in(-1,1): q=np.array([e*(w/2+1.85),0,0])+c; m.box(q[0],q[1]-.8,q[2],.45,1.4,L+.3,trim,.06,T,'W')
        for j in range(6): x=-w/2-.4+(w+.8)*j/5; m.box(x,top-ri-.35,s*(run-1.2),.6,.7,2.6,LOG2,.08,T,'W')
        for j in range(7): x=-w/2+w*(j+.5)/7+r_.uniform(-1,1); l=r_.uniform(.9,2.4); m.lathe([(0,-l),(.18,0),(0,0)],'#cfe6f6',5,(x,top-ri-.1,s*(run+.15)),zone='I')
    snowroof(m,w+4,run,ri,top+.12,seed)
    cx_,cz=P2.chim(w,d,sides); H0=h+.3; N=int((g+3)/1.5)+1
    for i in range(N):
        for a,(x,z) in enumerate(((-.8,-.85),(.8,-.85),(.8,.85),(-.8,.85))): f=.93 if (i+a)%2 else 1.05; m.box(cx_+x*f,H0+i*1.5,cz+z,1.75,1.45,1.75,sh(('#8d8f96','#7d828c','#9a9893')[(i*3+a)%3],r_.uniform(.9,1.08)),.2,zone='K')
    y=H0+N*1.5; m.box(cx_,y,cz,4.2,.6,4.2,'#6b7079',.12,zone='K'); [m.box(cx_+a*1.35,y+.6,cz,.6,1.1,3.2,'#5d626b',.1,zone='K') for a in(-1,1)]; m.box(cx_,y+1.7,cz,4,.4,4,'#6b7079',.1,zone='K'); snowcap(m,cx_,y+2.05,cz,4.1,4.1,.7)
    # floor: broad boards
    b=6; ww=(d-1.4)/b
    m.box(0,-.25,0,w-1.4,.32,d-1.4,'#3a2a1e',.02,zone='W') # dark under the boards, otherwise the snow shines through the gaps
    for i in range(b): m.box(0,-.4,-d/2+.7+ww*(i+.5),w-1.4,.52,ww-.06,sh('#a87a4d',.9+.1*((i*5)%3)),.03,zone='W')
import kit as K, props2 as P2
CB={'34x26x11DHDW':('#4f7d6b','#94633c'),'30x24x11HDWD':('#b34a3a','#8a5a38'),'36x26x12DBDH':('#c08a3a','#9a6a42'),'30x24x11HDBD':('#4b6f96','#8f6240'),'28x24x11DHDB':('#a84b3c','#96683f'),'28x24x11DBDH':('#4b6f96','#8a5a38')}
for n,(tr,wd) in CB.items():
    a=n[:-4].split('x'); w_,d_,h_=map(int,a); si=n[-4:]
    MAKE['Cabin'+n]=mk(lambda m,w_=w_,d_=d_,h_=h_,si=si,tr=tr,wd=wd:cabin(m,w_,d_,h_,si,P2._H(0,0,w_,d_,h_,0,0,si,'wood','roof',10,1.4),tr,wd,w_+h_),dist=6,k=.55)
# --- fir -------------------------------------------------------------------------------------------------------
def fir(seed,H_=25.,R=6.6,tiers=14,snow=1.,lean=0,dead=False,nb=7.,far=False):
    def f():
        g=np.random.default_rng(seed); m=M(); m.fix=False; m.lathe([(1.15,-1.2),(.8,.4),(.6,H_*.3),(.22,H_*.8),(0,H_*.97)],'#5d4634',7,zone='W'); T_=[];C=[];N_=[];S_=[];SN=[]
        for t in range(tiers):
            f_=t/(tiers-1); y=2.6+(H_-4.4)*f_**.92; rr=R*(1-f_)**.78+.75; n=max(3,int(round((nb-.6)-3.2*f_))); a0=g.uniform(0,6.28)
            c0=np.array([0,y+.75,0]); k=9; an=np.linspace(0,2*np.pi,k+1) # dark inside
            for i in range(k): p=[(math.cos(q)*rr*.5,y-rr*.2,math.sin(q)*rr*.5) for q in(an[i],an[i+1])]; T_.append([p[0],p[1],(0,y+.3,0)]); C.append([.62,.62,.5]); N_.append(None)
            for i in range(n):
                a=a0+2*math.pi*i/n+g.uniform(-.22,.22); r=rr*g.uniform(.80,1.16); D=np.array([math.cos(a),0,math.sin(a)]); X=np.array([-math.sin(a),0,math.cos(a)]); dr=(.20+.30*(1-f_))*g.uniform(.8,1.2); w=(.30*r+.32)*g.uniform(.9,1.15); yo=g.uniform(-.35,.35)*(1-f_); P=lambda s,b,e=0:c0+D*r*s+X*b*w+np.array([0,yo-dr*r*(s**1.35)+.10*r*np.sin(s*3)*(1-f_*.5)-abs(b)*w*.52+e,0])
                sp=[P(0,0),P(.38,0),P(.72,0),P(1,0)]
                if far:
                    for q in(-1,1): a1,b1=P(.45,1.1*q),P(.80,.62*q); T_+=[(sp[0],a1,sp[2]),(a1,b1,sp[2]),(sp[2],b1,sp[3])]; C+=[(.6,.95,.9),(.95,1.0,.9),(.9,1.0,1.1)]; N_+=[D]*3; S_+=[(P(.1,0,.14),P(.45,.66*q,.14),P(.95,0,.14))]
                    continue
                for q in(-1,1):
                    o=[P(.22,.62*q),P(.50,1.0*q),P(.56,.55*q),P(.80,.62*q),P(.84,.28*q)]
                    for tri_,cc in(((sp[0],o[0],sp[1]),(.55,.72,.85)),((o[0],o[1],sp[1]),(.72,1.0,.85)),((sp[1],o[1],o[2]),(.85,1.0,.8)),((sp[1],o[2],sp[2]),(.85,.8,.95)),((o[2],o[3],sp[2]),(.8,1.05,.95)),((sp[2],o[3],o[4]),(.95,1.05,.9)),((sp[2],o[4],sp[3]),(.95,.9,1.12))): T_.append(tri_); C.append(cc); N_.append(D)
                    if snow>g.random()*.9: e=.12; z=.6; S_+=[(P(.12,0,e),P(.50,.95*q*z,e),P(.72,0,e+.03)),(P(.12,0,e),P(.26,.62*q*z,e),P(.50,.95*q*z,e)),(P(.50,.95*q*z,e),P(.95,0,e),P(.72,0,e+.03))]
        tip=np.array([0,H_,0]); T_=np.array(T_,float); C=np.array(C)
        def add(T_,col,z,up):
            f=np.cross(T_[:,1]-T_[:,0],T_[:,2]-T_[:,0]); b=f[:,1]<0; T_[b]=T_[b][:,::-1]; col[b]=col[b][:,::-1]; f[b]*=-1; f/=np.maximum(np.linalg.norm(f,axis=1,keepdims=True),1e-9); o=T_*[1,0,1]; o=o/np.maximum(np.linalg.norm(o,axis=2,keepdims=True),.4); N=f[:,None]*.45+o*.6+np.array([0,up,0]); N/=np.linalg.norm(N,axis=2,keepdims=True); m.z.setdefault(z,[]).append((T_.reshape(-1,3),N.reshape(-1,3),np.arange(3*len(T_)).reshape(-1,3),col.reshape(-1,3)))
        yk=np.clip(T_[:,:,1]/H_,0,1); base=H('#3b6b4c')*(1-yk[...,None]*.0)+np.array([.03,.05,0])*yk[...,None]; j=(1+.12*(np.arange(len(T_))*7%5-2)/2)[:,None,None]; rad=np.linalg.norm(T_[:,:,[0,2]],axis=2)/(R*(1-yk)**.78+.75); col=np.clip(base*C[...,None]*j*(.62+.5*np.clip(rad,0,1))[...,None],0,1)
        it=np.array([n is None for n in N_]); down=T_[it].copy(); dc=col[it]*.55; add(T_[~it].copy(),col[~it].copy(),'N',.35); lowb=(~it)&(T_[:,:,1].mean(1)<(8.5 if not far else 0)); u_=T_[lowb].copy(); uc=col[lowb]*.62; q_=np.cross(u_[:,1]-u_[:,0],u_[:,2]-u_[:,0]); b_=q_[:,1]>0; u_[b_]=u_[b_][:,::-1]; u_=u_-[0,.03,0]; m.z['N'].append((u_.reshape(-1,3),np.repeat([[0,-1.,0]],3*len(u_),0),np.arange(3*len(u_)).reshape(-1,3),uc.reshape(-1,3)))
        fn=np.cross(down[:,1]-down[:,0],down[:,2]-down[:,0]); b=fn[:,1]>0; down[b]=down[b][:,::-1]; m.z['N'].append((down.reshape(-1,3),np.repeat([[0,-1.,0]],3*len(down),0),np.arange(3*len(down)).reshape(-1,3),dc.reshape(-1,3)))
        if S_: S_=np.array(S_); add(S_,np.broadcast_to(H(SNOW),S_.shape).copy(),'S',.6)
        m.S=[]; return m.done(dist=3.5,k=.35)
    return f
MAKE['SoftFirA']=fir(3,25,6.6,11,nb=6.4); MAKE['SoftFirB']=fir(8,23,5.4,11,nb=6.2); MAKE['SoftFirC']=fir(14,26,7.4,10,nb=6.6); MAKE['SoftFirYoung']=fir(21,11,3.9,7); MAKE['SoftFirFar']=fir(5,25,6.8,8,far=True,nb=6)
def bush(m):
    from ml import ico
    g=np.random.default_rng(4)
    for x,z,r,h in((0,0,3.1,4.6),(2.0,1.4,2.2,3.5),(-1.9,1.1,2.1,3.2)):
        T_=[];C=[]; S_=[]
        for i in range(46):
            v=g.normal(size=3); v[1]=abs(v[1])*.9-.12; v/=np.linalg.norm(v); c=np.array([x,.5,z])+v*[r,h,r]*g.uniform(.74,.98); u=np.cross(v,[0.3,1,.2]); u/=np.linalg.norm(u); k=np.cross(v,u); s=g.uniform(.75,1.25); tip=c+v*s*.6+[0,-.25*s,0]; q=[c+u*s,c+k*s,c-u*s,c-k*s]
            for a,b in zip(q,q[1:]+q[:1]): T_.append([a,b,tip]); C.append(np.clip(.55+.5*(c[1]/h),.45,1.05)*g.uniform(.9,1.1))
            if v[1]>.45 and g.random()<.75: S_+=[[a+[0,.12,0],b+[0,.12,0],tip+[0,.16,0]] for a,b in zip(q,q[1:]+q[:1])]
        T_=np.array(T_); N=T_-[x,.3,z]; N/=np.linalg.norm(N,axis=2,keepdims=True); f=np.cross(T_[:,1]-T_[:,0],T_[:,2]-T_[:,0]); b=(f*N.mean(1)).sum(1)<0; T_[b]=T_[b][:,::-1]; N[b]=N[b][:,::-1]; col=np.clip(H('#3f7350')*np.array(C)[:,None,None]*np.ones((1,3,1)),0,1); m.z.setdefault('N',[]).append((T_.reshape(-1,3),N.reshape(-1,3),np.arange(3*len(T_)).reshape(-1,3),col.reshape(-1,3)))
        S_=np.array(S_); N=S_-[x,.3,z]; N/=np.linalg.norm(N,axis=2,keepdims=True); f=np.cross(S_[:,1]-S_[:,0],S_[:,2]-S_[:,0]); b=(f*N.mean(1)).sum(1)<0; S_[b]=S_[b][:,::-1]; N[b]=N[b][:,::-1]; m.z.setdefault('S',[]).append((S_.reshape(-1,3),N.reshape(-1,3),np.arange(3*len(S_)).reshape(-1,3),np.broadcast_to(H(SNOW),S_.shape).reshape(-1,3).copy()))
        V,F=ico(1); m.add(V*[r*.72,h*.8,r*.72]+[x,.4,z],V,F,'#24402f','N')
MAKE['SoftBush']=mk(bush,dist=3,k=.4)
if __name__=='__main__': main()
