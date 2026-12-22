"""The six crates after Kyrylo's picture. Units: studs, about 5-6 wide, y=0 is the ground, front +Z."""
from forge import *
def mir(P): return [(-x,y) for x,y in P][::-1]
def grad(lo,hi,y0,y1): # lighter towards the top
    return lambda P,C: C*(lo+(hi-lo)*np.clip((P[:,:,1:2]-y0)/(y1-y0),0,1))
def lit(col,y0,y1,k=.75): # walls inside catch the light that comes out
    c=H(col); return lambda P,C: C+(c*k)*np.clip((P[:,:,1:2]-y0)/(y1-y0),0,1)**1.5
def inner(p,F_,y,col,zone='Glow',th=.06): p.loft([[A(x,y,z) for x,z in F_],[A(x,y+th,z) for x,z in F_]],zone,col,0)
def common():
    B,L=Part(),Part(); st,sd,me,md='#44464f','#30323a','#c6c9d2','#989ba6'; h=2.75; Q=[(-2.55,2.0),(2.55,2.0),(2.55,-2.0),(-2.55,-2.0)]; F=prism(Q,Q,0,h); C=range(1,4)
    shell(B,off(Q,-.14),off(Q,-.14),0,h,.3,st,inn=('#d6deee',.62),tint=grad(.8,1.12,0,h)); inner(B,off(Q,-.42),h-1.0,'#ffffff')
    for i in range(4): # raised panel, base strip and top strip of stone on every side
        w=F.w[i]/2; M=lambda d,i=i:F.M(i,d); q=w-1.02
        B.wrap([(M(-w),.86),(M(w),.86),(M(w),1.0),(M(-w),1.0)],F,.0,'Stone',sd,o=0,bevel=.03); B.wrap([(M(-w),.0),(M(w),.0),(M(w),.135),(M(-w),.135)],F,.02,'Stone',sd,bevel=.03)
        B.wrap([(M(-q),.2),(M(q),.2),(M(q),.79),(M(-q),.79)],F,.07,'Stone',st,o=-.14,bevel=.05)
    for i in range(4): # corner posts: one bent piece each, wider at the foot, with a cap and a foot plate
        S=lambda d,i=i:F.S(i+4,d); post=[(S(-1.22),0),(S(1.22),0),(S(1.22),.2),(S(.8),.36),(S(.8),.99),(S(-.8),.99),(S(-.8),.36),(S(-1.22),.2)]
        B.wrap(post,F,.13,'Metal',me,cs=[i+4],bevel=.055,tint=grad(.82,1.06,0,h)); B.wrap([(S(-1.02),0),(S(1.02),0),(S(1.02),.15),(S(.86),.22),(S(-.86),.22),(S(-1.02),.15)],F,.22,'Metal',md,cs=[i+4],bevel=.05)
        B.wrap([(S(-.62),.46),(S(.62),.46),(S(.62),.8),(S(-.62),.8)],F,.18,'Metal',me,cs=[i+4],bevel=.04)
        for d in(-.4,.4):
            for t in(.1,.89): c=F(S(d),t,.13 if t>.5 else .22); n=A(0,0,1) if (i+(d<0)*3)%4==0 else None
    B.rim(Q,[(.17,h-.1),(.17,h+.1),(.08,h+.19),(-.3,h+.19),(-.4,h+.1),(-.4,h-.22),(-.1,h-.22)],'Metal',me,bevel=.035); B.rim(Q,[(-.32,h+.17),(-.32,h+.225),(-.41,h+.225),(-.425,h+.1),(-.36,h+.1)],'Glow','#ffffff',bevel=0)
    # lock: shield on a stone step, keyhole
    Z=2.0; B.slab([(-.74,.05),(.74,.05),(.74,-.72),(.42,-1.12),(-.42,-1.12),(-.74,-.72)],-.1,.13,'Stone',sd,at=(0,h-.05,Z),bevel=.04); B.slab([(-.64,.2),(.64,.2),(.64,-.55),(.34,-.93),(-.34,-.93),(-.64,-.55)],0,.33,'Metal',me,at=(0,h-.05,Z),bevel=.09,seg=2)
    B.slab([(-.4,.02),(.4,.02),(.4,-.45),(.2,-.7),(-.2,-.7),(-.4,-.45)],.2,.39,'Metal',md,at=(0,h-.05,Z),bevel=.045); B.slab([(-.07,-.1),(.07,-.1),(.05,-.42),(-.05,-.42)],.3,.41,'Glow','#ffffff',at=(0,h-.05,Z),bevel=0)
    # lid: cross-section with five sides, wrapped with bands
    y=h+.22; pr=[(2.12,0),(2.12,.78),(1.3,1.72),(-1.3,1.72),(-2.12,.78),(-2.12,0)]; d=[0]+list(np.cumsum([math.dist(pr[i],pr[i+1]) for i in range(5)])); X=2.62
    def G(s,x,o=0): # s: way along the cross-section, x: along the chest
        i=min(max(int(np.searchsorted(d,s+1e-6)-1),0),4); f=(s-d[i])/(d[i+1]-d[i]); n=[]
        P=[np.array(p) for p in pr]; e=lambda j:(P[j+1]-P[j])/np.linalg.norm(P[j+1]-P[j]); no=lambda j:np.array([-e(j)[1],e(j)[0]])*-1
        def c(j):
            if j==0: return P[0]+o*no(0)
            if j==5: return P[5]+o*no(4)
            m=no(j-1)+no(j); m/=np.linalg.norm(m); return P[j]+m*o/(m@no(j))
        q=c(i)*(1-f)+c(i+1)*f; return A(x,y+q[1],q[0])
    if (G(1.0,0,.1)-G(1.0,0,0))[2]<0: raise SystemExit('lid inside out')
    cut=d[1:5]; full=d[5]
    ins=[(a*.87,b*.9-(.0 if b==0 else .02)) for a,b in pr] # hollow
    for sx in(0,): L.loft([[A(-X+.1,y+b,a) for a,b in pr]+[A(-X+.1,y+b,a) for a,b in ins[::-1]],[A(X-.1,y+b,a) for a,b in pr]+[A(X-.1,y+b,a) for a,b in ins[::-1]]],'Stone',st,.03,cap=(0,0),tint=grad(.85,1.12,y,y+1.7))
    for sx in(-1,1):
        T=np.array([[0,0,sx],[0,1,0],[-sx,0,0]],float).T if 0 else np.stack([A(0,0,-sx),A(0,1,0),A(sx,0,0)],1); L.slab(pr,-.3,0,'Stone',st,T=T,at=(sx*(X-.05),y,0),bevel=.03,tint=grad(.8,1.1,y,y+1.7))
        big=[(a,b) for a,b in pr]; sm=[(1.68,.36),(1.68,.68),(1.1,1.34),(-1.1,1.34),(-1.68,.68),(-1.68,.36)]; f=lambda P,z:[T@A(a,b,z)+A(sx*(X-.05),y,0) for a,b in P]
        L.loft([f(big,-.2),f(big,.12),f(sm,.12),f(sm,-.2)],'Metal',me,.05,closed=True,tint=grad(.85,1.08,y,y+1.7)); L.slab([(a*.86,.36+(b-.36)*.86+.03) for a,b in sm],-.1,.05,'Stone',sd,T=T,at=(sx*(X-.05),y,0),bevel=.05)
        x0,x1=sorted((sx*(X+.07),sx*(X-.86))); w=sx*(X-1.15); L.wrap([(0,x0),(full,x0),(full,x1),(0,x1)],G,.12,'Metal',me,cs=cut,bevel=.05,tint=grad(.85,1.08,y,y+1.7))
        k=.42 # the band gets wider at the front and back foot
        for s0,s1 in((0,1),(full,-1)): a,b=sorted((sx*(X-.8),sx*(X-1.3))); xs=sx*(X-.8); xe=sx*(X-1.28); L.wrap([(s0,xs),(s0+s1*.62,xs),(s0+s1*.36,xe),(s0,xe)],G,.12,'Metal',me,bevel=.05)
    for s0,s1 in((0,.3),(full-.3,full)): L.wrap([(s0,-X+.8),(s1,-X+.8),(s1,X-.8),(s0,X-.8)],G,.09,'Metal',md,bevel=.045)
    L.wrap([(d[2]+.42,-1.42),(d[3]-.42,-1.42),(d[3]-.42,1.42),(d[2]+.42,1.42)],G,.07,'Stone',st,bevel=.05) # raised stone on top
    L.wrap([(d[2]-.5,-.98),(d[2]+.4,-.98),(d[2]+.4,.98),(d[2]-.5,.98)],G,.1,'Metal',md,cs=cut,bevel=.05); L.wrap([(.0,-.72),(.5,-.72),(d[1]+.45,-.5),(d[1]+.45,.5),(.5,.72),(.0,.72)],G,.2,'Metal',me,cs=cut,bevel=.06)
    for x in(-1.45,1.45):
        L.lathe([(0,-.62),(.2,-.62),(.24,-.56),(.24,.56),(.2,.62),(0,.62)],'Metal',md,16,T=Rz(90),at=(x,h+.12,-2.24),closed=False,cap=0) if 0 else L.loft([[A(x+e,h+.12+r*math.cos(a),-2.26+r*math.sin(a)) for a in np.arange(14)*2*math.pi/14] for r,e in((.17,-.6),(.23,-.55),(.23,-.22),(.17,-.18),(.17,.18),(.23,.22),(.23,.55),(.17,.6))],'Metal',md,.02,grid=False,ang=50)
        B.slab([(-.42,-.62),(.42,-.62),(.42,.0),(-.42,.0)],0,.14,'Metal',md,T=Ry(180),at=(x,h+.1,-2.1),bevel=.04)
    return dict(Body=B,LidA=L)
def uncommon():
    B=Part(); g,gd,gl,au,ad='#23875a','#175f40','#2f9f6d','#d8c68a','#a8935a'; h=2.7
    T=[(-1.4,2.3),(1.4,2.3),(2.95,1.05),(2.95,-1.05),(1.4,-2.3),(-1.4,-2.3),(-2.95,-1.05),(-2.95,1.05)]; b=[(x*.83,z*.83) for x,z in T]; F=prism(b,T,0,h)
    shell(B,off(b,-.08),off(T,-.08),0,h,.32,gd,inn=('#7dffb8',.46),tint=grad(.8,1.15,0,h)); inner(B,off(T,-.7),h-1.45,'#ffffff')
    for i in range(8):
        S0,S1=F.S(i,0),F.S(i+1,-1e-6); w=F.w[i]; e=.14/w
        B.wrap([(i+e,.13),(i+1-e,.13),(i+1-e,.93),(i+e,.93)],F,.05,'Stone',g if i%4==0 else gl if i%2 else g,bevel=.06,tint=grad(.82,1.1,0,h)) # stone plates
    for i in range(8): B.wrap([(F.S(i+8,-.1),.1),(F.S(i+8,.1),.1),(F.S(i+8,.1),.95),(F.S(i+8,-.1),.95)],F,.13,'Metal',au,cs=[i+8],bevel=.035) # gold on every edge
    for i in(1,3,5,7): # crossed strips on the slanted sides
        up=i in(1,5); a,c=((i+.06,.12),(i+.94,.9)) if not up else ((i+.94,.12),(i+.06,.9)); q=.055; s=1 if a[0]<c[0] else -1
        B.wrap([(a[0]-s*q*.6,a[1]+.035),(a[0]+s*q*.6,a[1]-.0),(c[0]+s*q*.6,c[1]-.035),(c[0]-s*q*.6,c[1]+.0)],F,.1,'Metal',au,bevel=.03)
    for i in(2,6): # a small diamond on the short sides
        M=lambda d:F.M(i,d); B.wrap([(M(-.42),.5),(M(0),.28),(M(.42),.5),(M(0),.72)],F,.12,'Metal',au,bevel=.03); B.wrap([(M(-.25),.5),(M(0),.37),(M(.25),.5),(M(0),.63)],F,.17,'Stone',gl,bevel=.03)
    B.rim(T,[(.1,h-.34),(.2,h-.24),(.2,h+.0),(.12,h+.13),(-.28,h+.13),(-.42,h+.03),(-.42,h-.2),(-.05,h-.34)],'Metal',au,bevel=.03); B.rim(T,[(.14,h-.44),(.14,h-.33),(-.1,h-.33),(-.1,h-.44)],'Metal',ad,bevel=.02,seg=1)
    B.rim(b,[(.06,.42),(.16,.34),(.22,.08),(.18,-.02),(-.2,-.02),(-.2,.42)],'Metal',au,bevel=.035); B.rim(b,[(.05,.5),(.12,.5),(.12,.4),(.05,.4)],'Metal',ad,bevel=.015,seg=1)
    B.rim(T,[(-.3,h+.11),(-.3,h+.165),(-.4,h+.165),(-.45,h+.03),(-.38,h+.03)],'Glow','#ffffff',bevel=0)
    for f in(0,4): # hexagon badge
        o=F(F.M(f,0),.53,.05); n=F(F.M(f,0),.53,1.05)-o; u=np.cross([0,1,0],n); u/=np.linalg.norm(u); v=np.cross(n,u); R=np.stack([u,v,n],1); hx=lambda r:[(r*math.sin(a)*.93,r*math.cos(a)) for a in np.arange(6)*math.pi/3]
        B.kite(hx(.78),hx(.68),hx(.55),0,.17,.1,au,R,o,bevel=.02); B.slab(hx(.56),-.05,.05,'Stone',gd,T=R,at=o,bevel=0); B.slab(hx(.46),0,.13,'Stone',gl,T=R,at=o,bevel=.06)
    L=[]
    for s in(1,-1): # two flaps: gold frame, stone field, a second line in it
        p=Part(); y=h+.16; raise_=.62; hp=[(.004,2.42),(1.46,2.42),(3.1,1.1),(3.1,-1.1),(1.46,-2.42),(.004,-2.42)]; hp=[(s*x,z) for x,z in hp]; Y=lambda x:raise_*(1-min(abs(x)/3.1,1))
        def lay(P,z0,z1,zone,col,bv,**k): p.loft([[A(x,y+Y(x)+z0,z) for x,z in P],[A(x,y+Y(x)+z1,z) for x,z in P]],zone,col,bv,**k)
        def ring(P,a,c,prof,zone,col,bv): p.loft([[A(x,y+Y(x)+q,z) for x,z in off(P,d)] for d,q in prof],zone,col,bv,closed=True)
        lay(off(hp,-.12),.06,.3,'Stone',gd,.02); ring(hp,0,0,[(0,.0),(0,.34),(-.07,.43),(-.3,.43),(-.38,.34),(-.38,.0)],'Metal',au,.03); lay(off(hp,-.46),.2,.38,'Stone',g,.06,tint=lambda P,C:C*1.08); ring(off(hp,-.66),0,0,[(0,.36),(0,.41),(-.06,.41),(-.06,.36)],'Metal',ad,0); lay(off(hp,-.78),.3,.43,'Stone',gl,.05)
        ring(hp,0,0,[(-.03,-.02),(-.03,.05),(-.3,.05),(-.3,-.02)],'Metal',ad,.015)
        # wall under the flap that closes the gap to the box
        W=[hp[0],hp[1],hp[2],hp[3],hp[4],hp[5]]; W=[(x*.97,z*.97) for x,z in W]; I=[(x*.93,z*.93) for x,z in W]
        for a in range(5): q=[W[a],W[a+1]]; r=[I[a],I[a+1]]; p.loft([[A(q[0][0],y-.02,q[0][1]),A(q[1][0],y-.02,q[1][1]),A(q[1][0],y+Y(q[1][0])+.1,q[1][1]),A(q[0][0],y+Y(q[0][0])+.1,q[0][1])],[A(r[0][0],y-.02,r[0][1]),A(r[1][0],y-.02,r[1][1]),A(r[1][0],y+Y(r[1][0])+.1,r[1][1]),A(r[0][0],y+Y(r[0][0])+.1,r[0][1])]],'Stone',gd,.02)
        cyl=lambda q,prof,zone,col: q.loft([[A(s*3.2+r*math.cos(a),h+.1+r*math.sin(a),e) for a in np.arange(18)*2*math.pi/18] for r,e in prof],zone,col,.025,grid=False,ang=50)
        cyl(p,[(.18,-.62),(.27,-.56),(.27,-.2),(.27,.2),(.27,.56),(.18,.62)],'Stone','#1c4a35')
        for e in(-.5,0,.5): cyl(p,[(.25,e-.09),(.33,e-.06),(.33,e+.06),(.25,e+.09)],'Metal',au)
        cyl(p,[(.0,-.7),(.12,-.7),(.15,-.6),(.15,.6),(.12,.7),(0,.7)],'Metal',ad); B.loft([[A(s*(2.85),h-.5+a,e) for a,e in((0,-.45),(0,.45),(.5,.45),(.5,-.45))],[A(s*(3.28),h-.28+a,e) for a,e in((0,-.4),(0,.4),(.32,.4),(.32,-.4))]],'Metal',ad,.04); L.append(p)
    return dict(Body=B,LidA=L[0],LidB=L[1])
def rare():
    B,L=Part(),Part(); bl,bd,lb,me,md='#2a4fc0','#1b358c','#3a66da','#b9bdc8','#8d929f'; h=2.45; T=[(-2.8,1.42),(2.8,1.42),(2.8,-1.42),(-2.8,-1.42)]; b=[(-3.3,1.95),(3.3,1.95),(3.3,-1.95),(-3.3,-1.95)]; F=prism(b,T,0,h)
    shell(B,off(b,-.1),off(T,-.1),0,h,.28,bd,inn=('#5fe2ff',.55),tint=grad(.85,1.12,0,h)); inner(B,off(T,-.4),h-1.1,'#ffffff')
    line=lambda pts,w:(lambda P:P)(pts)
    def strip(P,w): # line -> outline, in studs (d,y)
        P=np.array(P,float); e=np.diff(P,axis=0); e/=np.linalg.norm(e,axis=1,keepdims=True); n=np.stack([-e[:,1],e[:,0]],1); m=[n[0]]+[(n[i]+n[i+1])/(1+n[i]@n[i+1]) for i in range(len(n)-1)]+[n[-1]]; m=np.array(m)*w/2; return np.concatenate([P+m,(P-m)[::-1]])
    for f in(0,2):
        c=lambda P:[(F.M(f,x),y/h) for x,y in P]
        V=[(-1.72,h-.02),(-.92,.62),(.92,.62),(1.72,h-.02)]; oV=[(-1.98,h),(-1.12,.02),(1.12,.02),(1.98,h),(1.3,h),(.66,.72),(-.66,.72),(-1.3,h)]
        B.wrap(c(oV),F,.2,'Metal',me,bevel=.055,tint=grad(.85,1.08,0,h)); B.wrap(c([(-.98,.0),(.98,.0),(.82,.34),(-.82,.34)]),F,.27,'Metal',md,bevel=.05); B.wrap(c([(-1.16,h-.1),(1.16,h-.1),(.6,.86),(-.6,.86)]),F,.1,'Stone',bl,bevel=.06)
        B.wrap(c([(-.78,h-.34),(.78,h-.34),(.42,1.1),(-.42,1.1)]),F,.15,'Stone',lb,bevel=.05)
        for q in(-1,1):
            P=[(q*2.2,1.9),(q*2.62,1.9),(q*1.72,.42) if 0 else (q*1.75,1.35),(q*1.5,.0+.5)]; pan=[(q*3.05,.44),(q*3.0,1.12),(q*2.32,1.12),(q*1.98,.44)]; B.wrap(c(pan if q>0 else pan[::-1]),F,.1,'Stone',bl,bevel=.05)
            up=[(q*2.9,1.62),(q*2.72,h-.3),(q*2.1,h-.3),(q*1.86,1.62)]; B.wrap(c(up),F,.05,'Stone',lb,bevel=.04)
    for i in range(4): # light that runs round every corner; corner feet
        S=lambda d,i=i:F.S(i+4,d); long_=i%2==0; g1=[(0,1.38),(.72,1.38),(1.22,.5)]; g2=[(0,1.38),(-.75,1.95),(-1.3,h-.05)] # right of the corner, left of the corner
        a,b_=(g1,g2) if long_ else ([(-x,y) for x,y in g2],[(-x,y) for x,y in g1]); P=[(x,y) for x,y in b_[::-1]]+a[1:]; o=strip(P,.2)
        B.wrap([(S(x),y/h) for x,y in o],F,.1,'Glow','#ffffff',cs=[i+4],bevel=.02,seg=1); 
        e=[(-1.35,0),(1.5,0),(1.28,.4),(-1.15,.4)] if long_ else [(-1.5,0),(1.35,0),(1.15,.4),(-1.28,.4)]; B.wrap([(S(x),y/h) for x,y in e],F,.24,'Metal',me,cs=[i+4],bevel=.055); e=[(-.7,.0),(.7,0),(.52,.62),(-.52,.62)]; B.wrap([(S(x),y/h) for x,y in e],F,.3,'Metal',md,cs=[i+4],bevel=.045)
    for f in(1,3): c=lambda P:[(F.M(f,x),y/h) for x,y in P]; B.wrap(c([(-.8,.5),(.8,.5),(.8,1.15),(0,1.75),(-.8,1.15)]),F,.1,'Stone',bl,bevel=.05); B.wrap(c([(-.42,.66),(.42,.66),(.42,1.05),(0,1.38),(-.42,1.05)]),F,.17,'Metal',md,bevel=.045)
    B.rim(T,[(.12,h-.36),(.26,h-.26),(.26,h+.06),(.17,h+.17),(-.26,h+.17),(-.36,h+.08),(-.36,h-.2),(0,h-.36)],'Metal',me,bevel=.04); B.rim(T,[(-.27,h+.14),(-.27,h+.2),(-.35,h+.2),(-.385,h+.08),(-.33,h+.08)],'Glow','#ffffff',bevel=0)
    # lid: long slab with sloping shoulders
    y=h+.2; pr=[(1.72,0),(1.72,.46),(1.18,1.02),(-1.18,1.02),(-1.72,.46),(-1.72,0)]; d=[0]+list(np.cumsum([math.dist(pr[i],pr[i+1]) for i in range(5)])); mid=d[5]/2
    P=[np.array(p) for p in pr]; e=[(P[j+1]-P[j])/np.linalg.norm(P[j+1]-P[j]) for j in range(5)]; no=[np.array([q[1],-q[0]]) for q in e]
    def G(s,x,o=0):
        i=min(max(int(np.searchsorted(d,s+1e-6)-1),0),4); f=(s-d[i])/(d[i+1]-d[i])
        def c(j):
            if j in(0,5): return P[j]+o*no[0 if j==0 else 4]
            m=no[j-1]+no[j]; m/=np.linalg.norm(m); return P[j]+m*o/(m@no[j])
        q=c(i)*(1-f)+c(i+1)*f; return A(x,y+q[1],q[0])
    cut=d[1:5]; full=d[5]; X=3.05; ins=[(a*.84,b*.8) for a,b in pr]
    L.loft([[A(x,y+b_,a) for a,b_ in pr] for x in(-X+.1,X-.1)],'Stone',bl,.04,tint=grad(.85,1.1,y,y+1))
    L.wrap([(0,-X),(full,-X),(full,-1.95),(mid,-1.1),(0,-1.95)],G,.17,'Metal',me,cs=cut+[mid],bevel=.055,tint=grad(.85,1.08,y,y+1)) # nose cap with a point
    L.wrap([(d[2]+.1,-X+.25),(d[3]-.1,-X+.25),(d[3]-.35,-2.0),(mid,-1.72),(d[2]+.35,-2.0)],G,.24,'Metal',md,cs=[mid],bevel=.05)
    T_=lambda s:np.stack([A(0,0,-s),A(0,1,0),A(s,0,0)],1)
    q=[(1.72+.16,-.02),(1.72+.16,.52),(1.24,1.18),(-1.24,1.18),(-1.88,.52),(-1.88,-.02)]; f=lambda k,x,dy=0:[A(x,y+dy+b_*k,a*k) for a,b_ in q]; L.loft([f(1,-X+.05),f(1,-X-.1),f(.72,-X-.34,.12)],'Metal',me,.045,cap=(1,1)); L.loft([f(.46,-X-.3,.24),f(.4,-X-.4,.27)],'Metal',md,.03)
    for x0,x1,o,zone,col in((-.92,-.62,.13,'Metal',md),(-.62,-.28,.09,'Glow','#ffffff'),(-.28,.02,.13,'Metal',md)): # shining band, bent like the point
        k=.0; L.wrap([(0,x0),(full,x0),(full,x1),(0,x1)],G,o,zone,col,cs=cut,bevel=.035 if zone=='Metal' else 0)
    L.wrap([(d[2]+.22,.35),(d[3]-.22,.35),(d[3]-.22,2.1),(mid,2.45),(d[2]+.22,2.1)],G,.08,'Stone',lb,cs=[mid],bevel=.055)
    for s0,s1 in((0,.24),(full-.24,full)): L.wrap([(s0,.0),(s1,.0),(s1,X-.4),(s0,X-.4)],G,.12,'Metal',me,bevel=.045)
    L.wrap([(0,X-.62),(full,X-.62),(full,X),(0,X)],G,.15,'Metal',me,cs=cut,bevel=.05); L.loft([f(1,X-.05),f(1,X+.06),f(.86,X+.2,.05)],'Metal',me,.045); L.loft([f(.6,X+.1,.17),f(.56,X+.27,.18)],'Stone',bl,.04)
    L.rim([(-X+.1,1.6),(X-.1,1.6),(X-.1,-1.6),(-X+.1,-1.6)],[(.0,y-.06),(.0,y+.08),(-.25,y+.08),(-.25,y-.06)],'Metal',md,bevel=.02,seg=1)
    return dict(Body=B,LidA=L)
VI=('#a35cf5','#c08bff','#6a2bd6','#9a55f0','#8a45ea','#b87dff','#dcb4ff','#efd9ff')
def kitepts(w,h,up,k=1,s=0): return [(0,h*up*k+s),(w/2*k,s),(0,-h*(1-up)*k+s),(-w/2*k,s)]
def bigkite(p,w,h,up,col,T,at,cols,z=.3,fw=.62,glow=None,inn='#120d1c',gz=.42):
    """frame with a ridge, dark inside, stone with facets"""
    p.kite(kitepts(w,h,up),kitepts(w,h,up,.84),kitepts(w,h,up,fw+.04),0,z,z*.45,col,T,at); p.slab(kitepts(w,h,up,fw+.1),-.1,z*.2,'Stone',inn,T=T,at=at,bevel=0)
    if glow: p.kite(kitepts(w,h,up,fw+.05),kitepts(w,h,up,fw),kitepts(w,h,up,fw-.06),z*.3,z*.62,z*.3,'#ffffff',T,at,zone='Glow',bevel=0)
    q=fw-(.12 if glow else 0); p.gem(kitepts(w,h,up,q),(0,h*(up-.5)*.2),gz,np.asarray(T),A(*at)+np.asarray(T)@A(0,0,z*.2),cols,table=.36)
def epic():
    B,L,S=Part(),Part(),Part(); st,sd,sl,me,md='#2c2540','#1e182e','#3b3156','#8a77b4','#5f4f86'; h=2.8
    T=[(-1.3,2.45),(1.3,2.45),(2.8,1.15),(2.8,-1.15),(1.3,-2.45),(-1.3,-2.45),(-2.8,-1.15),(-2.8,1.15)]; b=[(x*.87,z*.87) for x,z in T]; F=prism(b,T,0,h)
    shell(B,off(b,-.1),off(T,-.1),0,h,.34,sd,inn=('#c987ff',.52),tint=grad(.85,1.2,0,h)); inner(B,off(T,-.7),h-1.35,'#ffffff')
    for i in range(8): e=.07; B.wrap([(i+e,.12),(i+1-e,.12),(i+1-e,.84),(i+e,.84)],F,.03,'Stone',st,o=-.05,bevel=.06,tint=grad(.8,1.12,0,h))
    for c in(2.5,6.5): # armour on the left and right: an arch that wraps over three sides
        o=[(-1.24,-.0),(-.86,-.0),(-.86,.44),(-.6,.6),(.6,.6),(.86,.44),(.86,0),(1.24,0),(1.24,.62),(.86,.86),(-.86,.86),(-1.24,.62)]; q=[k+(8 if 0 else 0) for k in(int(c-.5),int(c+.5))]
        B.wrap([(c+x,t) for x,t in o],F,.2,'Metal',md,cs=q,bevel=.055,tint=grad(.8,1.15,0,h)); o2=[(-1.16,.12),(-.95,.12),(-.95,.5),(-.64,.68),(.64,.68),(.95,.5),(.95,.12),(1.16,.12),(1.16,.58),(.82,.79),(-.82,.79),(-1.16,.58)]; B.wrap([(c+x,t) for x,t in o2],F,.27,'Metal',me,cs=q,bevel=.04)
        B.wrap([(c-.32,.1),(c+.32,.1),(c+.32,.42),(c,.52),(c-.32,.42)],F,.12,'Stone',sl,bevel=.05)
    B.rim(b,[(.05,.3),(.14,.24),(.18,.04),(.14,-.02),(-.2,-.02),(-.2,.3)],'Metal',md,bevel=.03)
    for i in range(8): B.wrap([(F.S(i+8,-.3),-.01),(F.S(i+8,.3),-.01),(F.S(i+8,.2),.13),(F.S(i+8,-.2),.13)],F,.24,'Metal',me,cs=[i+8],bevel=.035)
    B.rim(T,[(.07,h-.42),(.2,h-.32),(.2,h+.02),(.1,h+.15),(-.3,h+.15),(-.44,h+.05),(-.44,h-.2),(-.05,h-.42)],'Metal',md,bevel=.035); B.rim(T,[(.215,h-.2),(.215,h-.1),(.1,h-.1),(.1,h-.2)],'Metal',me,bevel=0); B.rim(T,[(-.31,h+.12),(-.31,h+.185),(-.41,h+.185),(-.465,h+.04),(-.4,h+.04)],'Glow','#ffffff',bevel=0)
    for s in(0,180): bigkite(B,1.5,3.3,.43,me,Ry(s)@Rx(7.5),Ry(s)@A(0,1.5,2.5),VI,z=.32)
    y=h+.18; Q=off(T,.12); n=8; r0=[A(x,y,z) for x,z in Q]; r1=[A(x*.985,y+.78,z*.985) for x,z in Q]; r2=[A(x*.74,y+1.42,z*.74) for x,z in Q]; r3=[A(x*.3,y+1.85,z*.3) for x,z in Q]
    hollow=[A(x*.8,y+.0,z*.8) for x,z in Q]; hol2=[A(x*.7,y+.8,z*.7) for x,z in Q]; hol3=[A(x*.3,y+1.4,z*.3) for x,z in Q]; L.loft([hol3,hol2,hollow,r0,r1,r2,r3],'Stone',st,.05,cap=(1,1),tint=grad(.85,1.25,y,y+1.9))
    K=prism([(x,z) for x,z in Q],[(x*.985,z*.985) for x,z in Q],y,y+.78); K2=prism([(x*.985,z*.985) for x,z in Q],[(x*.74,z*.74) for x,z in Q],y+.78,y+1.42); K3=prism([(x*.74,z*.74) for x,z in Q],[(x*.3,z*.3) for x,z in Q],y+1.42,y+1.85)
    L.rim(Q,[(.03,y+.24),(.09,y+.2),(.09,y+.0),(.03,y-.05),(-.35,y-.05),(-.35,y+.05),(-.05,y+.24)],'Metal',md,bevel=.03); L.rim(Q,[(.0,y-.03),(.0,y-.1),(-.12,y-.1),(-.12,y-.03)],'Glow','#ffffff',bevel=0)
    for i in range(8): # stone fields on band and slopes, metal over every second pair of edges
        L.wrap([(i+.06,.36),(i+.94,.36),(i+.94,.96),(i+.06,.96)],K,.05,'Stone',sl if i%2 else st,bevel=.05); L.wrap([(i+.08,.1),(i+.92,.1),(i+.92,.94),(i+.08,.94)],K2,.05,'Stone',[sl,st][i%2],bevel=.05); L.wrap([(i+.1,.08),(i+.9,.08),(i+.9,.8),(i+.1,.8)],K3,.05,'Stone',[st,sl][i%2],bevel=.04)
    for i in(1,2,5,6,3,4,7,8):
        w=.17; big=i in(2,3,6,7); w=.3 if big else .1; i+=8 if i<1 else 0
        L.wrap([(K.S(i+8,-w),.34),(K.S(i+8,w),.34),(K.S(i+8,w),1.0),(K.S(i+8,-w),1.0)],K,.12,'Metal',me if big else md,cs=[i+8],bevel=.035); L.wrap([(K2.S(i+8,-w),.0),(K2.S(i+8,w),.0),(K2.S(i+8,w*.8),1),(K2.S(i+8,-w*.8),1)],K2,.12,'Metal',me if big else md,cs=[i+8],bevel=.035); L.wrap([(K3.S(i+8,-w*.7),.0),(K3.S(i+8,w*.7),.0),(K3.S(i+8,w*.4),1),(K3.S(i+8,-w*.4),1)],K3,.11,'Metal',md,cs=[i+8],bevel=.03)
    L.rim([(x*.34,z*.34) for x,z in Q],[(.06,y+1.76),(.06,y+1.95),(-.05,y+2.03),(-.6,y+2.03),(-.6,y+1.76)],'Metal',md,bevel=.03)
    for s in(0,180): bigkite(L,2.1,3.3,.52,me,Ry(s)@Rx(-19),Ry(s)@A(0,y+1.12,2.3),VI,z=.4,gz=.62)
    for s in(0,180): L.loft([[Ry(s)@Rx(-19)@A(x,y_,z)+Ry(s)@A(0,y+1.12,2.3) for x,y_ in kitepts(2.1,3.3,.52,k)] for k,z in((.97,-.08),(.9,-.45),(.45,-1.3))],'Metal',md,.04)
    L.loft([[A(x*.34,y+1.9,z*.34) for x,z in Q],[A(x*.3,y+2.06,z*.3) for x,z in Q]],'Stone',st,.03); L.crystal(.5,.75,VI,n=8,at=(0,y+2.05,0),low=.1)
    for s in(90,270): bigkite(L,1.15,1.7,.5,me,Ry(s)@Rx(-14),Ry(s)@A(0,y+.72,2.78),VI,z=.26,gz=.34)
    S.crystal(.34,.95,VI,n=6,belly=.06); return dict(Body=B,LidA=L,Shard=S)
GO=('#ffb52e','#ffdf7a','#e8830f','#ffc23d','#ffa21c','#ffd45c','#ffe9a0','#fff4cc')
def legendary():
    B=Part(); st,sl,g,gl,gd='#2b2734','#3d3749','#d99a35','#f6c763','#a56c1c'; h=2.55; yc,R,ry=1.62,2.95,1.72
    rad=lambda y:R*math.sqrt(max(1-((y-yc)/ry)**2,.02)); y0=.3
    def Bw(a,t,o=0): # ball: a = angle in degrees from the front, t = height 0..1
        y=y0+(h-y0)*t; r=rad(y); n=A(ry*ry*0+1/R**2*r,(y-yc)/ry**2); n/=np.linalg.norm(n); r2,y2=r+n[0]*o,y+n[1]*o; w=math.radians(a); return A(r2*math.sin(w),y2,r2*math.cos(w))
    ca=list(range(-180,540,9)); ct=[i/9 for i in range(1,9)]; nb=lambda P:(lambda v:v/np.linalg.norm(v,axis=2,keepdims=True))((P-A(0,yc,0))/A(R*R,ry*ry,R*R)); O2=dict(grid=False,nrm=nb)
    ys=np.linspace(0,1,11); prof=[(rad(y0+(h-y0)*t),y0+(h-y0)*t) for t in ys]; B.lathe([(0.01,y0)]+prof+[(rad(h)-.3,h),(rad(h)-.35,1.15),(.01,1.0)],'Stone',st,40,0,closed=False,cap=(0,0),tint=grad(.85,1.2,0,h),nrm=nb); B.lathe([(.01,1.2),(rad(h)-.42,1.2),(rad(h)-.42,1.26),(.01,1.26)],'Glow','#ffffff',32,closed=False,cap=(0,0))
    ri=rad(h)-.42; B.lathe([(ri,h+.02),(ri,h-.3),(ri,h-.65),(ri,h-1.0),(ri,h-1.32)],'Stone','#c98a2a',36,0,closed=False,cap=(0,0),edge=1,inward=True,tint=lambda P,C:H('#a8701c')+(H('#ffe39a')-H('#a8701c'))*np.clip((h-P[:,:,1:2])/1.1,0,1)**1.2)
    B.lathe([(.01,0),(2.08,0),(2.2,.06),(2.24,.2),(2.12,.32),(2.02,.46),(1.86,.5),(1.7,.4),(.01,.4)],'Metal',g,40,.025,closed=False,cap=(0,0),seg=1); B.lathe([(2.2,.2),(2.29,.22),(2.29,.29),(2.18,.31)],'Metal',gl,40,0)
    r=rad(h); B.lathe([(r-.02,h-.2),(r+.12,h-.12),(r+.16,h+.06),(r+.06,h+.19),(r-.3,h+.19),(r-.44,h+.08),(r-.44,h-.15)],'Metal',g,44,.0,edge=1); B.lathe([(r+.05,h+.17),(r+.05,h+.24),(r-.08,h+.24),(r-.08,h+.17)],'Metal',gl,44,0); B.lathe([(r-.31,h+.16),(r-.31,h+.22),(r-.42,h+.215),(r-.465,h+.07),(r-.4,h+.07)],'Glow','#ffffff',44,0)
    for f in(0,180):
        for s in(-1,1): # big curved bands: along the edge, then down to the foot, close to the middle
            o=curve([(91,.93),(66,.90),(47,.76),(35,.5),(27.5,.22),(26,-.02)],7); i=curve([(91,.70),(70,.66),(56,.52),(47,.32),(42,.1),(41,-.02)],7); P=[(f+s*a,t) for a,t in np.concatenate([o,i[::-1]])]; P=P if s<0 else P[::-1]
            B.wrap(P,Bw,.17,'Metal',g,cs=ca,ct=ct,**O2,bevel=.05,seg=2,ang=35,tint=grad(.8,1.12,0,h)); o2=curve([(91,.865),(68,.835),(51,.70),(40,.46),(33,.2),(31.5,.04)],7); i2=curve([(91,.775),(69,.74),(54,.61),(44,.40),(37.5,.16),(36,.04)],7); P=[(f+s*a,t) for a,t in np.concatenate([o2,i2[::-1]])]; P=P if s<0 else P[::-1]; B.wrap(P,Bw,.225,'Metal',gl,cs=ca,ct=ct,**O2,bevel=.025,seg=1,ang=35)
            o3=curve([(91,.57),(74,.51),(64,.33),(59,.1),(58,.0)],8); i3=curve([(91,.51),(77,.455),(67.4,.3),(62.3,.1),(61.3,.0)],8); P=[(f+s*a,t) for a,t in np.concatenate([o3,i3[::-1]])]; P=P if s<0 else P[::-1]; B.wrap(P,Bw,.09,'Metal',g,cs=ca,ct=ct,**O2,bevel=0)
            P=[(f+s*a,t) for a,t in np.concatenate([curve([(20.6,.86),(16.6,.5),(13.6,.2),(12.6,.03)],8),curve([(22.8,.86),(18.8,.5),(15.8,.2),(14.8,.03)],8)[::-1]])]; P=P if s<0 else P[::-1]; B.wrap(P,Bw,.08,'Metal',g,cs=ca,ct=ct,**O2,bevel=0)
        Tk=Ry(f)@Rx(3); at=Ry(f)@A(0,2.0,2.93)
        stem=[(-.17,.34),(-.1,.2),(-.085,.02),(.085,.02),(.1,.2),(.17,.34)]; B.wrap([(f+x*20,t) for x,t in stem],Bw,.2,'Metal',gl,grid=False,cs=ca,ct=ct,bevel=.03,seg=1)
        bigkite(B,1.55,2.35,.47,gl,Tk,at,GO,z=.36,inn='#2a1a08',gz=.4,glow=1); B.slab([(-.36,-.18),(.36,-.18),(.26,.3),(-.26,.3)],-.2,.2,'Metal',gl,T=Ry(f),at=Ry(f)@A(0,.22,2.2),bevel=.05)
    O=[]; y=h+.2; rr,hh=rad(h)+.2,2.35
    for s in(1,-1): # half domes
        p=Part()
        def D(a,e,o=0): # a: 0 front seam .. 90 side .. 180 back, e: height angle 0..90
            w,q=math.radians(a),math.radians(e); n=A(math.sin(w)*math.cos(q),math.sin(q),math.cos(w)*math.cos(q)); m=n/A(rr,hh,rr); m/=np.linalg.norm(m); v=n*A(rr,hh,rr)+m*o; return A(s*v[0],y+v[1],v[2])
        def E(b,x,o=0): # b: along the opening edge 0 front .. 180 back, x: angle away from the opening
            w,q=math.radians(b),math.radians(x); n=A(math.sin(q),math.sin(w)*math.cos(q),math.cos(w)*math.cos(q)); m=n/A(rr,hh,rr); m/=np.linalg.norm(m); v=n*A(rr,hh,rr)+m*o; return A(s*(v[0]+.03),y+v[1],v[2])
        nd=lambda P:(lambda v:v/np.linalg.norm(v,axis=2,keepdims=True))((P-A(0,y,0))/A(rr*rr,hh*hh,rr*rr)); O3=dict(grid=False,nrm=nd)
        na,ne=24,10; og=[[E(180*i/na,88*j/ne) for i in range(na+1)] for j in range(ne+1)]; ig=[[E(180*i/na,88*j/ne,-.2) for i in range(na+1)] for j in range(ne+1)]; bm=bmesh.new(); VO=[[bm.verts.new(q) for q in r_] for r_ in og]; VI_=[[bm.verts.new(q) for q in r_] for r_ in ig]
        for j in range(ne):
            for i in range(na): bm.faces.new((VO[j][i],VO[j][i+1],VO[j+1][i+1],VO[j+1][i])); bm.faces.new((VI_[j][i],VI_[j+1][i],VI_[j+1][i+1],VI_[j][i+1]))
        for i in range(na): bm.faces.new((VO[0][i],VI_[0][i],VI_[0][i+1],VO[0][i+1]))
        for j in range(ne):
            for i,w in((0,1),(na,-1)): bm.faces.new((VO[j][i],VO[j+1][i],VI_[j+1][i],VI_[j][i]))
        p.put(bm,'Stone',st,0,tint=lambda P,C:np.where((((P-A(0,y,0))/A(rr,hh,rr))**2).sum(2,keepdims=True)<.92,C*0+H('#5a3d1a')+(H('#e8a13a')-H('#5a3d1a'))*np.clip(1-(P[:,:,1:2]-y)/1.5,0,1)*.6,grad(.9,1.35,y,y+hh)(P,C)),**O3)
        cb=list(range(-9,200,7)); cx=list(range(5,90,5))
        edge=[(0,0),(180,0),(180,9),(142,10),(125,21),(112,11),(68,11),(55,21),(38,10),(0,9)]; p.wrap(edge,E,.17,'Metal',g,**O3,cs=cb,ct=cx,bevel=.045,seg=2,ang=35); e2=[(0,2.6),(180,2.6),(180,6),(143,6.8),(125,16),(112.5,7.6),(67.5,7.6),(55,16),(37,6.8),(0,6)]; p.wrap(e2,E,.225,'Metal',gl,**O3,cs=cb,ct=cx,bevel=.02,seg=1,ang=35)
        cd=list(range(7,180,7)); p.wrap([(0,0),(180,0),(180,9),(108,9),(90,17),(72,9),(0,9)],D,.17,'Metal',g,**O3,cs=cd,ct=[6,12],bevel=.045,seg=2,ang=35); p.wrap([(4,2.8),(176,2.8),(176,6),(107,6),(90,13),(73,6),(4,6)],D,.225,'Metal',gl,**O3,cs=cd,ct=[6,12],bevel=.02,seg=1,ang=35)
        for a0,a1 in((42,63),(138,117)): # thin lines over the dome
            P=np.concatenate([curve([(a0,10),(a0+(a1-a0)*.5,32),(a1,52)],8),curve([(a0+2.3*(1 if a1>a0 else -1),10),(a0+(a1-a0)*.5+2.6*(1 if a1>a0 else -1),31),(a1+1.2*(1 if a1>a0 else -1),51)],8)[::-1]]); p.wrap([tuple(q) for q in P],D,.09,'Metal',g,**O3,cs=cd,ct=list(range(6,60,6)),bevel=0)
        ie=[(0,0),(180,0),(180,3),(0,3)]; p.wrap(ie,E,.03,'Metal',gl,o=-.24,**O3,cs=cb,bevel=0)
        X=s*(rr+.22); cyl=lambda q,prof,zone,col: q.loft([[A(X+r_*math.cos(a),h+.12+r_*math.sin(a),e) for a in np.arange(20)*2*math.pi/20] for r_,e in prof],zone,col,.025,grid=False,ang=50)
        cyl(p,[(.0,-.78),(.17,-.78),(.22,-.72),(.22,-.62),(.36,-.58),(.36,-.4),(.29,-.36),(.29,-.1),(.35,-.06),(.35,.06),(.29,.1),(.29,.36),(.36,.4),(.36,.58),(.22,.62),(.22,.72),(.17,.78),(0,.78)],'Metal',gl); B.loft([[A(s*(rr-.25),h-.42+a,e) for a,e in((0,-.4),(0,.4),(.55,.4),(.55,-.4))],[A(s*(rr+.3),h-.2+a,e) for a,e in((0,-.34),(0,.34),(.3,.34),(.3,-.34))]],'Metal',gd,.05); O.append(p)
    return dict(Body=B,LidA=O[0],LidB=O[1])
RE=('#e8203c','#ff6074','#a50d25','#e02a44','#c9142f','#f04a60','#ff7f8f','#ffb3bd')
def mythic():
    B,L,C,S=Part(),Part(),Part(),Part(); st,sd,sl,me,md='#2e2733','#1b161f','#463c50','#c3bdd2','#7d768b'; h=3.7; r=2.95; T=[(0,r),(r,0),(0,-r),(-r,0)]; b=[(x*.07,z*.07) for x,z in T]; F=prism(b,T,.1,h)
    shell(B,off(b,-.0),off(T,-.1),.1,h,.3,sd,inn=('#ff6a7c',.72),floor=1.6,tint=grad(.9,1.25,0,h)); inner(B,off(T,-.95),h-1.05,'#ffffff')
    CH=[ # layers that run round the front and back edge, pointing down: (height at the side corner, height at the middle), thickness
      (.86,.79,.74,.67,.13,'Metal',md),(.765,.70,.63,.565,.20,'Stone',sl),(.68,.62,.54,.48,.17,'Metal',me),(.60,.40,.46,.26,.10,'Stone',st),(.37,.33,.23,.19,.16,'Metal',md),(.30,.12,.16,.02,.09,'Stone',sl)]
    for c in(4,6):
        for a0,a1,b0,b1,t,zone,col in CH: B.wrap([(c-.985,a1),(c,b1),(c+.985,a1),(c+.985,a0),(c,b0),(c-.985,a0)],F,t,zone,col,cs=[c],bevel=.035,seg=2 if zone=='Metal' else 1,tint=grad(.85,1.2,0,h))
        for s in(-1,1): B.wrap([(c+s*.97,.655),(c+s*.35,.575),(c+s*.35,.555),(c+s*.97,.635)][::s],F,.13,'Glow','#ffffff',bevel=0) if 0 else None
    for c in(5,7): # side edges
        B.wrap([(F.S(c,-.09),.05),(F.S(c,.09),.05),(F.S(c,.2),.9),(F.S(c,-.2),.9)],F,.25,'Metal',md,cs=[c],bevel=.04)
    B.rim(T,[(.08,h-.36),(.24,h-.24),(.24,h+.02),(.13,h+.15),(-.34,h+.15),(-.5,h+.02),(-.5,h-.2),(-.05,h-.36)],'Metal',md,bevel=.035); B.rim(T,[(.265,h-.17),(.265,h-.05),(.1,h-.05),(.1,h-.17)],'Metal',me,bevel=.0); B.rim(T,[(-.35,h+.12),(-.35,h+.185),(-.46,h+.185),(-.525,h+.02),(-.46,h+.02)],'Glow','#ffffff',bevel=0)
    def pearlkite(p,w,hh,up,T_,at,z,k0=1,k1=.66,seed=0): # shimmering frame: two facets on every side
        T_=np.asarray(T_); at=A(*at); O,M_,I=[[T_@A(x,y,q)+at for x,y in kitepts(w,hh,up,k)] for k,q in((k0,0),((k0+k1)/2+.03,z),(k1,z*.35))]; K=[T_@A(x,y,-.2)+at for x,y in kitepts(w,hh,up,k0)]; t=[]
        for i in range(4):
            j=(i+1)%4; t+=[(O[i],O[j],M_[j]),(O[i],M_[j],M_[i]),(M_[i],M_[j],I[j]),(M_[i],I[j],I[i]),(K[i],K[j],O[j]),(K[i],O[j],O[i])]
        p.pearl(t,at-T_[:,2]*1.5,seed)
    for f,w,hh,yy,zz,k in((0,2.15,3.55,1.85,2.35,7),(180,2.15,3.55,1.85,2.35,7),(90,1.45,2.5,2.0,2.2,14),(270,1.45,2.5,2.0,2.2,14)):
        R_=Ry(f)@Rx(k); at=Ry(f)@A(0,yy,zz); z=.42*w/2.35; pearlkite(B,w,hh,.45,R_,at,z,seed=f/90); kp=lambda q,w=w,hh=hh:kitepts(w,hh,.45,q); B.slab(kp(.7),-.2,z*.3,'Stone','#12090d',T=R_,at=at,bevel=0); B.kite(kp(.62),kp(.57),kp(.52),z*.25,z*.7,z*.3,'#ffffff',R_,at,zone='Glow',bevel=0); B.gem(kp(.48),(0,.1),z*1.05,R_,at+R_@A(0,0,z*.28),RE,table=.36)
        B.loft([[R_@A(x,y_-o,z_)+at for x,y_ in kitepts(w,hh,.45,k_)] for k_,z_,o in((1.12,-.06,0),(1.12,-.3,0),(.7,-1.2,.15),(.3,-2.0,.1))],'Metal',md,.045)
    for f in(45,135,225,315): # small shimmering spikes low on the sides
        R_=Ry(f); q=lambda x,y,z:R_@A(x,y,z); a=[q(-.34,1.0,1.02),q(.34,1.0,1.02),q(0,1.62,1.36),q(0,1.12,1.62)]; B.pearl([(a[0],a[1],a[3]),(a[1],a[2],a[3]),(a[2],a[0],a[3]),(a[0],a[1],a[2])],q(0,1.15,1.2),f/60)
    # lid: flat pyramid, a big open diamond on the front and back edge, underside pointing down a little
    y=h+.3; rl=3.55; Q=[(0,rl),(rl,0),(0,-rl),(-rl,0)]; K=prism(Q,[(x*.04,z*.04) for x,z in Q],y+.24,y+2.35)
    low=[A(x*.8,y-.02,z*.8) for x,z in Q]; L.loft([[A(x*.3,y+.9,z*.3) for x,z in Q],[A(x*.72,y+.02,z*.72) for x,z in Q],[A(x*.84,y-.05,z*.84) for x,z in Q],[A(x,y+.24,z) for x,z in Q],[A(x*.04,y+2.35,z*.04) for x,z in Q]],'Stone',sd,.03,tint=grad(1,1.5,y,y+2.3))
    for i in range(4): # fields and edges
        L.wrap([(i+.09,.05),(i+.91,.05),(i+.91,.9),(i+.09,.9)],K,.05,'Stone',st,bevel=.04)
        c=i+4; w=.34; L.wrap([(K.S(c,-w),.0),(K.S(c,w),.0),(K.S(c,w*.5),1.0),(K.S(c,-w*.5),1.0)],K,.17,'Metal',me if i%2 else md,cs=[c],bevel=.045)
    L.rim(Q,[(-.02,y+.5),(.1,y+.36),(.1,y+.2),(-.3,y+.0),(-.62,y+.0),(-.62,y+.18),(-.2,y+.5)],'Metal',me,bevel=.035); L.rim(Q,[(-.06,y+.1),(-.1,y+.03),(-.24,y-.03),(-.24,y+.04)],'Glow','#ffffff',bevel=0)
    for f in(0,180):
        R_=Ry(f)@Rx(-50); at=Ry(f)@A(0,y+1.22,2.02); w,hh=3.5,3.0; kp=lambda q:kitepts(w,hh,.5,q); L.slab(kitepts(w,hh,.5,1.06),-.5,-.05,'Metal',md,T=R_,at=at,bevel=.05); L.kite(kp(1),kp(.9),kp(.74),0,.32,.16,me,R_,at,bevel=.02); L.slab(kp(.78),-.2,.04,'Stone','#12090d',T=R_,at=at,bevel=0); L.kite(kp(.73),kp(.69),kp(.65),.04,.22,.06,'#ffffff',R_,at,zone='Glow',bevel=0)
        L.kite(kp(.62),kp(.55),kp(.44),.04,.34,.16,md,R_,at,bevel=.015); g=[R_@A(x,y_,.12)+at for x,y_ in kp(.43)]; c=R_@A(0,.1,.72)+at; m=[(g[i]+g[(i+1)%4])/2*.62+c*.38+R_@A(0,0,.02) for i in range(4)]; t=[]
        for i in range(4): j=(i+1)%4; t+=[(g[i],g[j],m[i]),(g[j],c,m[i]),(c,g[i],m[i])]
        L.pearl(t,at-R_[:,2],f/40+1)
        for s in(-1,1): # shimmering wings left and right of the diamond
            a=[A(s*3.62,y+.34,.0),A(s*1.75,y+.42,1.9),A(s*1.5,y+1.42,.98),A(s*2.45,y+.86,.8)]; a=[Ry(f)@q for q in a]; L.pearl([(a[0],a[1],a[3]),(a[1],a[2],a[3]),(a[2],a[0],a[3])],(0,y,0),s+f/50)
    L.crystal(.3,.62,('#f4f2fa','#a9c9ee','#cfc4f2','#f1c3dd'),n=4,at=(0,y+2.3,0),low=.4,zone='Pearl')
    BL=[]
    for s in(1,-1): # blades: tall shimmering triangle with a ridge, black inner edge, red light in it
        p=Part(); X0=3.55; up,tip,dn=A(0,2.05,0),A(1.62,0,0),A(0,-2.05,0); q=lambda v,z=0:A(s*(X0+v[0]),2.55+v[1],v[2]+z); no=A(.62,0,0); rid=A(.98,0,0); t=[]; th=.42
        for z in(-1,1):
            R1=q(rid,z*th); I=q(no,z*.2); u,d_,e=q(up),q(dn),q(tip); hu,hd=q((up+rid)/2,z*th*.5),q((dn+rid)/2,z*th*.5); eu,ed=q((up+tip)/2),q((dn+tip)/2); t+=[(u,eu,hu),(eu,e,R1),(eu,R1,hu),(d_,ed,hd),(ed,e,R1),(ed,R1,hd)]
        p.pearl(t,q(A(.9,0,0)),s*1.3)
        for v in(up,dn): # inner edges
            a,b_=v*.94+no*.06,no; dr=(b_-a)/np.linalg.norm(b_-a); nn=A(-dr[1],dr[0],0); nn=nn if nn[0]<0 else -nn; w0,w1=.05,.34
            f=lambda k,z:[q(a+nn*0,z*.1),q(rid*.55+v*.45+0*nn,z*.24) ]
            P=[a,(a*.45+b_*.55),b_,rid,(v*.42+rid*.58)]; p.loft([[q(x,z*(.0 if i==0 else .36 if i>2 else .22)) for i,x in enumerate(P)] for z in(-1,1)],'Stone',sd,0)
            c=[a+nn*.0,b_+nn*.0]; p.loft([[q(c[0]+nn*e,z*.02) for e,z in((0,-1),(.03,-1),(.03,1),(0,1))],[q((c[0]+c[1])/2+nn*e,z*.07) for e,z in((-.02,-1),(.045,-1),(.045,1),(-.02,1))],[q(c[1]+nn*e,z*.09) for e,z in((-.02,-1),(.045,-1),(.045,1),(-.02,1))]],'Glow','#ffffff',0)
        BL.append(p)
    C.crystal(.52,1.35,('#ff8593','#ff4a5e','#ffd0d6','#ff6678','#e8203c'),n=6,belly=.12,low=.8)
    for a,tl,k in((25,30,.62),(140,34,.55),(255,28,.6)): R_=Ry(a)@Rx(tl); C.crystal(.3*k/.55,1.3*k,('#ffc9d0','#ff5a6c','#ff8a96','#ff3850'),T=R_,at=R_@A(0,.4,0)+A(0,-.45,0),n=5,belly=.06,low=.5)
    S.crystal(.26,.7,RE,n=5,belly=.04); return dict(Body=B,LidA=L,LidB=BL[0],LidC=BL[1],Core=C,Shard=S)
ALL=[common,uncommon,rare,epic,legendary,mythic]
GLOW=['e9eefa','6fe6a4','2fd0ff','b05cff','ffb638','ff2f48']
MOVE=[dict(LidA=((0,2.9,-2.26),(-66,0,0),(0,0,0))),dict(LidA=((3.2,2.8,0),(0,0,-58),(0,0,0)),LidB=((-3.2,2.8,0),(0,0,58),(0,0,0))),dict(LidA=((0,2.65,0),(0,0,4),(2.35,.32,0))),
 dict(LidA=((0,2.8,0),(0,0,0),(0,1.7,0))),dict(LidA=((3.12,2.67,0),(0,0,-62),(0,0,0)),LidB=((-3.12,2.67,0),(0,0,62),(0,0,0))),
 dict(LidA=((0,4,0),(0,0,0),(0,1.75,0)),LidB=((0,0,0),(0,0,0),(.75,.5,0)),LidC=((0,0,0),(0,0,0),(-.75,.5,0)),Core=((0,3.3,0),(0,0,0),(0,1.15,0)))]
