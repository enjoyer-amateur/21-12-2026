"""Buildings of the Rail Yard."""
from kr import *
BR='#a9624a'; ST='#cfc4ae'; PLA='#d9d2c0'; GRN='#3f5f55'; TIM='#7a5a3e'; STE='#46525a'; CRE='#e9dfc6'
def corner(s,w,d,h,c,zone='B',sz=2.6,y=0): [s.box(a*(w/2-sz/2+.35),y,b*(d/2-sz/2+.35),sz,h,sz,c,.12,zone=zone) for a in(-1,1) for b in(-1,1)]
def sideboxes(s,w,d,y,h,out,c,zone,skip=()):
    """band round a building"""
    for i,(x,z,L,q) in enumerate(((0,-d/2,w,0),(w/2,0,d,1),(0,d/2,w,0),(-w/2,0,d,1))):
        if i in skip: continue
        s.b(x,y,z,(L+2*out) if not q else 2*out,h,2*out if not q else L-2*out,c,zone)
def truss(s,x,w,y,h,c=STE,ax='z'):
    s=s.soften()
    """roof truss across z at x; lower chord at y"""
    f=lambda z,yy:(x,yy,z); a=w/2
    s.beam4(f(-a,y),f(a,y),.45,.5,c,'M'); s.beam4(f(-a,y+h),f(a,y+h),.45,.5,c,'M'); n=max(4,2*round(w/9)); 
    for i in range(n): z0,z1=-a+w*i/n,-a+w*(i+1)/n; s.beam4(f(z0,y if i%2 else y+h),f(z1,y+h if i%2 else y),.28,.28,c,'M')
def lampshade(s,x,y,z,top): s=s.soften(); s.beam4((x,y+.7,z),(x,top,z),.1,.1,'#2a2f38','M'); s.lathe([(1.15,0),(.35,.7),(.2,.8)],'#3f5f55',10,(x,y,z),zone='M'); s.lathe([(0,.12),(.9,.12)],'#fff0c8',10,(x,y,z),zone='G')
def engine(w,d,h,gate,door,S,N,Wn,lad,lant,pit=None,top='#565b60'):
    """brick works hall, gate to the east. gate (u0,u1,height,arch), S/N/Wn: list of holes with a flag open|glass; lad: z of the ladder in the parapet; lant: (length,width,z) of the smoke lantern"""
    s=B(); t=1.5; H=h+1
    def side(L,x,z,r,holes,seed):
        HS=[q[:5] for q in holes]; s.wall(x,z,r,L,H,t,HS,BR,'B',ci='#cfc8b8',zi='L',lower=(3.4,'#6f8478'),seed=seed,top=False,ends=r in(0,180),solid=[i for i,q in enumerate(holes) if q[5]=='glass'])
        for q in holes:
            if q[5] in('glass','open'): s.window(x,z,r,q[:5],t,open_=3.7 if q[5]=='open' else 0,nu=4 if q[1]-q[0]>6 else 2,nv=2 if q[5]=='open' else 4); s.archring(x,z,r,q[:5],t,ST,wd=.7)
        # piers between the windows, corbel under the parapet
        T=Ry(r); xs=[-L/2+1.3]+[(a[1]+b[0])/2 for a,b in zip(sorted(holes),sorted(holes)[1:])]+[L/2-1.3]
        for u in xs: p=T@A(u,0,t/2+.2)+A(x,0,z); s.b(p[0],0,p[2],1.7,H-1.4,.55,sh(BR,.93),'B',T,skip='bn')
        for k,(yy,o) in enumerate(((H-1.9,.25),(H-1.4,.5),(H-.9,.75))): p=T@A(0,0,t/2+o/2)+A(x,0,z); s.b(p[0],yy,p[2],L+ (2*o if r in(0,180) else 0),.5,o,sh(BR,1.06 if k%2 else .9),'B',T,skip='n')
        p=T@A(0,0,t/2+.16)+A(x,0,z); 
        cuts=sorted((q[0],q[1]) for q in holes if q[2]<=.1); u=-L/2; 
        for a,b in cuts+[(L/2,L/2)]:
            if a-u>.3: p=T@A((u+a)/2,0,t/2+.2)+A(x,0,z); s.b(p[0],-.8,p[2],a-u,2,.7,'#8f887b','C',T,skip='bn')
            u=b
    side(w,0,d/2-t/2,0,S,3); side(w,0,-d/2+t/2,180,N,5); side(d-2*t,-w/2+t/2,0,-90,Wn,7); g=(gate[0],gate[1],0,gate[2],gate[3],'gate'); side(d-2*t,w/2-t/2,0,90,[g]+([(door[0],door[1],0,door[2],.5,'door')] if door else []),9); s.archring(w/2-t/2,0,90,g[:5],t,ST,wd=1.2,n=13,out=.2)
    # parapet with coping, open at the ladder
    for z0,z1 in((-d/2,lad-1.8),(lad+1.8,d/2)): s.wall(-w/2+.5,(z0+z1)/2,-90,z1-z0,1.4,1,(),BR,'B',y=H,top=False,ends=True,hull=True,dirt=0); s.b(-w/2+.5,H+1.4,(z0+z1)/2,1.5,.35,z1-z0+.2,ST,'C')
    for x,z,L,q in((0,d/2-.5,w-2,0),(0,-d/2+.5,w-2,0),(w/2-.5,0,d,1)): s.wall(x,z,90 if q else 0 if z>0 else 180,L,1.4,1,(),BR,'B',y=H,top=False,dirt=0); s.b(x,H+1.4,z,1.5 if q else L,.35,L+.2 if q else 1.5,ST,'C')
    s.b(w/2-.5,H+1.4,1 if gate[1]-gate[0]>17 else 0,1.2,2.2,9,BR,'B'); s.b(w/2-.4,H+3.6,1 if gate[1]-gate[0]>17 else 0,1.8,.4,10,ST,'C'); s.hp(w/2-.4,H+1.4,1 if gate[1]-gate[0]>17 else 0,1.3,2.6,9)
    # roof: bitumen sheets, gutters, lantern with louvres
    L_,W_,z0=lant; s.floor(-w/2+1,-d/2+1,w/2-1,d/2-1,H,top,'A',5,holes=[(-L_/2,L_/2,z0-W_/2,z0+W_/2)],noise=.09); [s.hp(0,h,(a+b)/2,w,1,b-a,c='roof') for a,b in((-d/2,z0-W_/2),(z0+W_/2,d/2))]; [s.hp(g*(w/2+L_/2)/2,h,z0,w/2-L_/2,1,W_,c='roof') for g in(-1,1)]
    for i in range(1,int(w//7)): x=-w/2+w*i/int(w//7); [s.b(x,H,(a+b)/2,.35,.12,b-a-.4,sh(top,.75),'A',skip='bns') for a,b in((-d/2+1,z0-W_/2),(z0+W_/2,d/2-1))]
    lh=4.2; 
    for g in(-1,1):
        z=z0+g*(W_/2-.2); s.b(0,H,z,L_,1.1,.5,'#8d8a80','C',skip='b'); s.b(0,H+lh-.5,z,L_,.6,.5,CRE,'W'); n=round(L_/3.2)
        for i in range(n+1): s.b(-L_/2+.2+(L_-.4)*i/n,H+1.1,z,.35,lh-1.5,.45,CRE,'W',skip='bt')
        for j in range(5): s.b(0,H+1.25+j*.52,z-g*.05,L_-.5,.12,.62,'#7d8a88','M',Rx(g*38),skip='we')
        s.b(0,H+1,z-g*.7,L_,lh-1.2,.1,'#1c2022','P',skip='bt')
    s.gable(0,z0,H+lh,L_,W_,W_*.24,1.1,.4,'#5b5f66','H',wallc=CRE,wz='W',t=.3,rows=4,end=.6)
    [s.quad([(g*L_/2,H,z0-W_/2),(g*L_/2,H,z0+W_/2),(g*L_/2,H+lh,z0+W_/2),(g*L_/2,H+lh,z0-W_/2)],CRE,'W',n=(g,0,0)) for g in(-1,1)]; [s.hp(0,h,z0+g*(W_/2-.3),L_,lh+1,.7,c='roof') for g in(-1,1)]; [s.hp(g*(L_/2-.2),h,z0,.5,lh+1,W_-1,c='roof') for g in(-1,1)]; s.P+=[K.ramp(0,z0+g*W_*.27,L_+1,W_*.54,W_*.25,'grate',H+lh+.1,0 if g>0 else 180) for g in(-1,1)]
    for x in(-w*.32,w*.3): # flue pipes and a skylight
        s.cyl(x,H,-d/2+5,.75,4.4,'#59626e',10,zone='M'); s.lathe([(1.3,0),(1.3,.25),(0,1)],'#59626e',10,(x,H+4.7,-d/2+5),zone='M'); s.cyl(x,H,-d/2+5,1.1,.5,'#8d8a80',10,zone='M')
    s.b(0,H,-d/2+5.5,8,1.0,4,'#8d8a80','C',skip='b'); s.quad([(-3.8,H+1.1,-d/2+3.7),(3.8,H+1.1,-d/2+3.7),(3.8,H+2,-d/2+7.3),(-3.8,H+2,-d/2+7.3)],'#7c9aa6','V',n=(0,1,.2)); s.quad([(-4,H+1,-d/2+7.4),(4,H+1,-d/2+7.4),(4,H+2,-d/2+7.4),(-4,H+2,-d/2+7.4)],'#8d8a80','C',n=(0,0,1)); [s.quad([(g*3.9,H+1,-d/2+3.6),(g*3.9,H+1,-d/2+7.4),(g*3.9,H+2,-d/2+7.4)]+[(g*3.9,H+1.05,-d/2+3.6)],'#8d8a80','C',two=True) for g in(-1,1)]; s.hp(0,H,-d/2+5.5,8,1.6,4,c='roof')
    # inside: ceiling boards, trusses, lamps, floor (with a pit under the rails)
    s.face((-w/2+t,h-.1,d/2-t),(1,0,0),(0,0,-1),w-2*t,d-2*t,'#8b8273','W',6,holes=[(w/2-t-L_/2,w/2-t+L_/2,d/2-t-z0-W_/2,d/2-t-z0+W_/2)],n=(0,-1,0)); n=max(3,round(w/11)); [truss(s,-w/2+w*i/n,d-2*t,h-3.2,2.6) for i in range(1,n)]
    for g in(-1,1): s.quad([(-L_/2,h-.1,z0+g*W_/2),(L_/2,h-.1,z0+g*W_/2),(L_/2,H+lh,z0+g*(W_/2-.9)),(-L_/2,H+lh,z0+g*(W_/2-.9))],'#3a3a38','W',n=(0,0,-g)); s.quad([(g*(L_/2-.1),h-.1,z0-W_/2),(g*(L_/2-.1),h-.1,z0+W_/2),(g*(L_/2-.1),H+lh,z0+W_/2),(g*(L_/2-.1),H+lh,z0-W_/2)],'#3a3a38','W',n=(-g,0,0))
    [lampshade(s,x,h-5.2,z,h-3) for x in(-w*.26,w*.24) for z in(-d*.27,d*.3)]
    if pit:
        pz,p0,p1=pit; y=.3
        for a,b in((-d/2+t,pz-2.2),(pz+2.2,d/2-t)): s.floor(-w/2+t,a,w/2-.2,b,y,'#8a857a','C',5,noise=.12); s.hp(0,y-1.3,(a+b)/2,w-t,1.3,b-a,c='concrete')
        s.floor(-w/2+t,pz-2.2,p0,pz+2.2,y,'#8a857a','C',5); s.floor(p1,pz-2.2,w/2-.2,pz+2.2,y,'#8a857a','C',5); s.floor(p0,pz-2.2,p1,pz+2.2,-1.1,'#4a4640','C',4); s.hp(0,-2,pz,w-t,.9,4.4,c='concrete')
        for g in(-1,1): s.quad([(p0,-1.1,pz+g*2.2),(p1,-1.1,pz+g*2.2),(p1,y,pz+g*2.2),(p0,y,pz+g*2.2)],'#8f7f6c','B',n=(0,0,-g)); s.quad([((p0,p1)[g>0],-1.1,pz-2.2),((p0,p1)[g>0],-1.1,pz+2.2),((p0,p1)[g>0],y,pz+2.2),((p0,p1)[g>0],y,pz-2.2)],'#8f7f6c','B',n=(-g,0,0)); s.b(0,y,pz+g*2.6,w-3,.82,.45,'#8a7f76','X',skip='b',top='#a9a6a0'); s.b(0,y-.02,pz+g*4.6,w-3,.1,.3,'#d9b13a','P',skip='b')
        for q in(-w/2+3.6,): s.b(q,y,pz,1.4,3.2,7.6,'#a8402c','P'); s.b(q-1,y,pz,2,1.6,6,'#6f695f','C')
    else: s.floor(-w/2+t,-d/2+t,w/2-.2,d/2-t,.3,'#8a857a','C',5,noise=.12); s.hp(0,-1,0,w-t,1.3,d-2*t,c='concrete')
    s.quad([(w/2-.2,-.8,-d/2+t),(w/2-.2,-.8,d/2-t),(w/2-.2,.3,d/2-t),(w/2-.2,.3,-d/2+t)],'#8a857a','C',n=(1,0,0))
    return s
def leaf(s,x,z,r,w,h,c=GRN):
    """leaf of a big wooden gate"""
    T=Ry(r); W=lambda u,v,q:T@A(u,v,q)+A(x,0,z); n=round(w/1.1)
    for i in range(n): u=-w/2+w*(i+.5)/n; p=W(u,.35,0); s.b(*p,w/n-.06,h,.28,sh(c,.94+.1*((i*3)%4)/3),'W',T,skip='')
    for g in(-1,1):
        for v in(1,h*.5,h-1): p=W(0,v,g*.24); s.b(*p,w,.8,.22,sh(c,.8),'W',T,skip='s' if g<0 else 'n')
        s.beam4(W(-w/2+.4,1.5,g*.24),W(w/2-.4,h*.5,g*.24),.18,.6,sh(c,.8),'W',up=None); s.beam4(W(-w/2+.4,h*.5+.6,g*.24),W(w/2-.4,h-.9,g*.24),.18,.6,sh(c,.8),'W')
    [s.b(*W(w/2-.2,v,.3),1.8,.3,.3,'#2f353a','M',T) for v in(1.2,h-1)]; p=W(0,0,0); s.hp(p[0],0,p[2],w,h+.3,.8,r,c='wood')
def shed():
    w,d,h=44,36,20; win=[(u-4.4,u+4.4,3.4,12.6,.75,'open') for u in(-13.4,0,13.4)]; s=engine(w,d,h,(-10,8,14.6,.55),(10.4,15.6,9),win,[(-17.6,-10,7,13.6,.8,'glass'),(-2.2,2.2,3.1,6.9,.6,'open_'),(10,17.6,7,13.6,.8,'glass')],[(-11.6,-5,7,13.8,.8,'glass'),(5,11.6,7,13.8,.8,'glass')],10,(32,11,1),(1,-17,16.5))
    leaf(s,22.9,15.2,90,8.6,13.4); leaf(s,26.2,-8.9,0,8.4,13.4); return furnish_shed(s)
def furnish_shed(s):
    # work benches on the south wall, wheel sets, tool wall, chain hoist
    for x in(-12,4): s.b(x,3.1,14.6,9,.4,3,'#8a6340','W'); [s.b(x+q,.3,14.6,.5,2.8,2.6,'#5a4632','W',skip='bt') for q in(-4,0,4)]; s.hp(x,.3,14.6,9,3.2,3,c='wood'); s.b(x-2.6,3.5,14.4,1.6,1.1,1.2,'#a8402c','M'); s.b(x+1.5,3.5,14.8,2.2,.7,1,'#48596a','M'); s.cyl(x+3.4,3.5,14.6,.4,1,'#c9b03a',8)
    s.b(-9,4,-15.9,13,5,.3,'#6e5337','W'); r=rng(3); [s.b(-14.4+i*.9,5.0+.35*((i*5)%3),-15.65,.25,r.uniform(1.4,3),.16,('#9aa4ab','#8b3a2c','#5a6a76')[i%3],'M') for i in range(13)]
    for i,x in enumerate((-18.5,-15.6)): # wheel sets
        for g in(-1,1): s.lathe([(1.0,-.3),(2.2,-.3),(2.2,.12),(2.5,.2),(2.5,.45),(1.2,.3),(.5,.6),(0,.6)] if g>0 else [(0,-.6),(.5,-.6),(1.2,-.3),(2.5,-.45),(2.5,-.2),(2.2,-.12),(2.2,.3),(1.0,.3)],'#6b5a50',16,(x,2.8,-9.5+g*2.6),'z',zone='X')
        s.cyl(x,2.8,-12.3,.42,5.6,'#8b929a',10,'z',zone='M'); s.hp(x,.3,-9.5,2.6,5,6.4,c='metal')
    s.beam4((-21,16.2,-9),(21,16.2,-9),.7,1.1,'#c79a2c','M'); s.b(3,15,-9,2.6,1.2,1.8,'#3b434e','M'); s.rod([(3,15,-9),(3,9,-9)],.09,'#23272f',5); s.rod([(3,9,-9),(3,8.2,-9),(3.6,7.7,-9),(3.9,8.4,-9)],.18,'#23272f',6); return s
def workshop():
    w,d,h=34,30,15; s=engine(w,d,h,(-8,8,12,.5),None,[],[(-13.4,-6,3.4,10.6,.7,'open'),(-3.7,3.7,3.4,10.6,.7,'open'),(6,13.4,3.4,10.6,.7,'open')],[(-9.4,-4.2,5.4,11,.8,'glass'),(-1.7,1.7,3.1,6.4,.6,'open_'),(4.2,9.4,5.4,11,.8,'glass')],9,(20,9,0),None)
    s.b(-2,3.2,12.4,12,.4,3,'#8a6340','W'); [s.b(-2+q,.3,12.4,.5,2.9,2.6,'#5a4632','W',skip='bt') for q in(-5.6,0,5.6)]; s.hp(-2,.3,12.4,12,3.3,3,c='wood'); s.b(-5,3.6,12.4,3,1.6,1.4,'#48708a','M'); s.cyl(-1,3.6,12.4,.7,.4,'#8b929a',10); s.b(-2,4.8,13.2,12,4,.2,'#6e5337','W'); [s.b(-7+i*1.1,5.4+.3*((i*5)%3),13.05,.25,1.8,.16,('#9aa4ab','#8b3a2c','#5a6a76')[i%3],'M') for i in range(10)]
    # lathe
    s.b(8,.3,11.6,10,2.4,2.6,'#5f7a6c','M'); s.b(4.4,2.7,11.6,2.6,2.2,2.6,'#5f7a6c','M'); s.cyl(5.7,3.9,11.6,.8,.6,'#aab2b8',12,'x',zone='M'); s.cyl(6.3,3.9,11.6,.4,4.6,'#c3c9ce',8,'x',zone='M'); s.b(11.6,2.7,11.6,1.4,1.7,1.4,'#5f7a6c','M'); s.hp(8,.3,11.6,10,4,2.6,c='metal'); return s
# --- ticket hall ---------------------------------------------------------------------------------------------
def tickethall():
    s=B(); w,d,h,t=70,24,17,1.5; H=h+1; wn=lambda u:(u-2.5,u+2.5,3.6,12,.9); SW=[wn(u) for u in(-29.5,-21.5,-13.5)]+[(-6,6,0,12.4,.72)]+[wn(u) for u in(13.5,21.5,29.5)]; NW=[wn(u) for u in(-27,-16,-5.5,5.5,16,27)]
    def side(L,x,z,r,hs,solid,seed,open_=()):
        s.wall(x,z,r,L,H,t,hs,'#a8604a','B',ci='#e4dccb',zi='L',lower=(4.4,'#5e7f78'),seed=seed,top=False,ends=r in(0,180),solid=solid); T=Ry(r)
        for i,q in enumerate(hs):
            s.archring(x,z,r,q,t,ST,wd=.8 if q[2]>0 else 1.3,n=9 if q[2]>0 else 11)
            if q[2]>0: s.window(x,z,r,q,t,c='#efe7d4',nu=2,nv=3,open_=3.4 if i in open_ else 0)
        p=T@A(0,0,t/2+.16)+A(x,0,z); u=-L/2
        for a,b in sorted((q[0],q[1]) for q in hs if q[2]<=.1)+[(L/2,L/2)]:
            p=T@A((u+a)/2,0,t/2+.2)+A(x,0,z); s.b(p[0],-.8,p[2],a-u,2.4,.7,'#a39a88','C',T,skip='bn'); u=b
        for y,hh,o in((12.9,.5,.3),(H-1.5,.5,.35),(H-1,1,.75)): p=T@A(0,0,t/2+o/2)+A(x,0,z); s.b(p[0],y,p[2],L+(2*o if r in(0,180) else 0),hh,o,ST,'C',T,skip='n')
        if r in(0,180): [s.b(*(T@A(-L/2+2+i*(L-4)/23,H-1.55,t/2+.3)+A(x,0,z)),.5,.55,.5,ST,'C',T,skip='n') for i in range(24)]
    side(w,0,d/2-t/2,0,SW,[0,1,2,4,5,6],3); side(w,0,-d/2+t/2,180,NW,range(6),5); side(d-2*t,w/2-t/2,0,90,[(-1.9,1.9,3.1,9,.8)],[],7,(0,)); side(d-2*t,-w/2+t/2,0,-90,[(-1.9,1.9,3.1,9,.8)],[],9,(0,))
    for a in(-1,1): # stone corners
        for b in(-1,1): [s.b(a*(w/2-(1.25 if i%2 else .55)),1.6+i*2.05,b*(d/2-(.55 if i%2 else 1.25)),2.8 if i%2 else 1.4,1.0,1.4 if i%2 else 2.8,ST,'C') for i in range(7)]
    # roof
    s.floor(-w/2+1,-d/2+1,w/2-1,d/2-1,H,'#73787a','A',5,holes=[(-8,8,-7,7)],noise=.08); s.hp(0,h,0,w,1,d,c='roof'); [s.b(x,H,0,.3,.14,d-2.4,'#5a5f62','M',skip='bns') for x in(-30,-24,-18,-12.5,12.5,18,24,30)]
    lad=-7 
    for x,z,L,q in((0,d/2-.4,w,0),(0,-d/2+.4,w,0),(w/2-.4,0,d-1.6,1)): s.b(x,H,z,.8 if q else L,1.2,L if q else .8,'#a8604a','B',skip='b'); s.b(x,H+1.2,z,1.3 if q else L+.4,.35,L if q else 1.3,ST,'C'); s.hp(x,H,z,.8 if q else L,1.5,L if q else .8)
    for z0,z1 in((-d/2+.8,lad-1.8),(lad+1.8,d/2-.8)): s.b(-w/2+.4,H,(z0+z1)/2,.8,1.2,z1-z0,'#a8604a','B',skip='b'); s.b(-w/2+.4,H+1.2,(z0+z1)/2,1.3,.35,z1-z0,ST,'C'); s.hp(-w/2+.4,H,(z0+z1)/2,.8,1.5,z1-z0)
    # middle house with the clock: gable to the platform
    for x,z,r,L in((0,6.4,0,16),(0,-6.4,180,16),(7.4,0,90,12),(-7.4,0,-90,12)): s.wall(x,z,r,L,7,1.2,[],'#a8604a','B',y=H,inner=False,top=False,dirt=.12,seed=int(r)%7,hull=False)
    s.hp(0,H,0,16,8,14); s.gable(0,0,H+7,14,16,5.4,1.2,.5,'#6a4a43','T',r=90,wallc='#a8604a',rows=6,end=1.4)
    s.b(0,H+5.8,6.9,16.8,.5,.7,ST,'C'); s.lathe([(0,.0),(2.5,.0),(2.5,.5),(2.1,.6)],ST,24,(0,H+7.1,7.1),'z',zone='C'); s.lathe([(0,0),(2.1,0)],'#f6f1e2',24,(0,H+7.1,7.66),'z',zone='G'); [s.b(*(A(math.sin(k*math.pi/6)*1.7,H+7.1+math.cos(k*math.pi/6)*1.7-.14,7.72)),.18,.3,.06,'#23272f','P') for k in range(12)]; s.beam4((0,H+7.1,7.78),(-.7,H+8.1,7.78),.24,.06,'#23272f','P'); s.beam4((0,H+7.1,7.8),(.5,H+8.7,7.8),.16,.06,'#23272f','P')
    [s.window(0,6.4,0,(u-1.2,u+1.2,1.6,4.8,.8),1.2,y=H,c='#efe7d4',nu=2,nv=2,back=-.65) for u in(-4.6,4.6)]; [s.archring(0,6.4,0,(u-1.2,u+1.2,1.6,4.8,.8),1.2,ST,y=H,wd=.5,n=7) for u in(-4.6,4.6)]
    for x in(-27,24): s.box(x,H,-8,3,6,2.2,'#a8604a',.1,zone='B'); s.box(x,H+6,-8,3.5,.5,2.7,ST,.08,zone='C'); [s.cyl(x+q,H+6.5,-8,.4,1.4,'#b5674a',8,zone='T') for q in(-.8,.8)]; s.hp(x,H,-8,3,6.5,2.2)
    # canopy over the door with iron brackets
    s.b(0,12.9,d/2+2.2,18,.35,4.2,'#54706a','M'); s.b(0,12.3,d/2+4.3,18.4,1,.25,CRE,'W'); [s.rod([(u,9.8,d/2+.3),(u,11.6,d/2+1),(u,12.8,d/2+3.6)],.16,'#33403d',6,'M') for u in(-8.4,8.4)]
    # inside: tiles, ceiling with beams, ticket office, lamps
    s.floor(-w/2+t,-d/2+t,w/2-t,d/2-.1,.3,'#c9bfa8','C',5,cell=(3.05,3.05),noise=.05); s.hp(0,-1,0,w-1,1.3,d-1,c='concrete'); s.quad([(-6,-.8,d/2+.1),(6,-.8,d/2+.1),(6,.3,d/2+.1),(-6,.3,d/2+.1)],ST,'C',n=(0,0,1))
    s.face((-w/2+t,h-.1,d/2-t),(1,0,0),(0,0,-1),w-2*t,d-2*t,'#d6cdb9','L',6,n=(0,-1,0)); [s.b(x,h-1.4,0,1,1.3,d-2*t,'#7a5a3e','W',skip='tns') for x in(-28,-19.4,-9.8,0,9.8,19.4,28)]; [lampshade(s,x,11.6,z,15.6) for x in(-14.6,14.6,0) for z in(0,)]
    px=-20; s.wall(px,-3.4,90,14.2,9.4,.7,[(-5.6,-2.6,3.6,6.8,.0),(-1.4,1.6,3.6,6.8,0),(2.8,5.8,3.6,6.8,0)],'#6f4d34','W',y=.3,dirt=.1,seed=4,ends=True); s.b(px+.8,3.5,-3.4,1.9,.35,13.6,'#4a3323','W'); s.b(px,9.7,-3.4,1.4,.6,14.8,'#4a3323','W'); s.hp(px+.8,3.4,-3.4,1.9,.4,13.6,c='wood'); [s.b(px+.42,7.2,-3.4+q,.1,1.2,2.8,'#d9b45a','P') for q in(-4.2,0,4.2)]
    [s.beam4((px,3.9,-3.4+q+k),(px,7.0,-3.4+q+k),.08,.08,'#c2a35a','M') for q in(-4.2,-.1,4.1) for k in(-1.1,1.1)]
    s.b(-31.4,.3,-3,3,6.6,9,'#6f4d34','W'); [s.b(-29.85,1+i*1.2,-3,.1,.14,8.6,'#3a281b','W') for i in range(5)]; s.hp(-31.4,.3,-3,3,6.6,9,c='wood')
    for x in(-10,10): # double benches
        for g in(-1,1): s.b(x,1.6,-3+g*1.1,9,.3,1.8,'#8a6340','W'); s.b(x,1.9,-3+g*.3,9,2.6,.22,'#8a6340','W',Rx(-g*8)); 
        [s.b(x+q,.3,-3,.4,1.4,3.8,'#33403d','M',skip='bt') for q in(-4,0,4)]; s.hp(x,.3,-3,9,1.7,4,c='seat'); s.hp(x,2,-3,9,2.4,.9,c='seat')
    s.b(0,3.2,-d/2+t+.15,9,6,.3,'#1d3d44','P'); s.b(0,9.2,-d/2+t+.2,9.6,.5,.4,'#c2a35a','M'); [s.b(-1.2+(i%2)*.4,3.9+i*.75,-d/2+t+.34,5.4-(i%3)*.8,.28,.06,'#e9dfc6','P',skip='n') for i in range(6)]; return s
# --- signal box ----------------------------------------------------------------------------------------------
def signalbox():
    s=B(); bw,bd=20,18; c='#a4604a'
    for x,z,r,L,hs in((0,bd/2-.7,0,bw,[(-8,-3.6,0,9.2,.6),(1,7.6,4,10.4,.6)]),(0,-bd/2+.7,180,bw,[(-7.6,-1.8,4,10.4,.6),(1.8,7.6,4,10.4,.6)]),(bw/2-.7,0,90,bd-2.8,[(-3.2,3.2,4,10.4,.6)]),(-bw/2+.7,0,-90,bd-2.8,[(-3.2,3.2,4,10.4,.6)])):
        s.wall(x,z,r,L,16,1.4,hs,c,'B',inner=False,top=False,ends=r in(0,180),seed=int(r)%9+2,hull=False); T=Ry(r)
        for q in hs:
            s.archring(x,z,r,q,1.4,ST,wd=.7,n=9)
            if q[2]>0: s.window(x,z,r,q,1.4,c='#efe7d4',nu=3,nv=4,glass=None); p=T@A((q[0]+q[1])/2,q[2],-.35)+A(x,0,z); s.b(*p,q[1]-q[0],q[3]-q[2],.1,'#2c3b44','P',T,skip='btns' if 0 else 'bt')
            else: p=T@A((q[0]+q[1])/2,0,-.2)+A(x,0,z); s.b(*p,q[1]-q[0],q[3],.3,GRN,'W',T,skip='b'); [s.b(*(T@A((q[0]+q[1])/2+u,v,.02)+A(x,0,z)),1.5,2.4,.12,sh(GRN,1.25),'W',T) for u in(-1,1) for v in(1,4)]; s.b(*(T@A((q[0]+q[1])/2+1.8,3.6,.1)+A(x,0,z)),.25,.5,.3,'#d9b45a','M',T)
        for y,hh,o in((11.6,.6,.3),(14.6,.7,.4),(15.3,.7,.7)): p=T@A(0,0,.7+o/2)+A(x,0,z); s.b(p[0],y,p[2],L+(2*o if r in(0,180) else 0),hh,o,sh(c,1.08) if y<15 else ST,'B' if y<15 else 'C',T,skip='n')
        p=T@A(0,0,.9)+A(x,0,z); hs0=[q for q in hs if q[2]<=0]; u=-L/2
        for a,b in [(q[0],q[1]) for q in hs0]+[(L/2,L/2)]:
            if a-u>.2: p=T@A((u+a)/2,0,.95)+A(x,0,z); s.b(p[0],-.8,p[2],a-u,2.4,.6,'#8f887b','C',T,skip='bn')
            u=b
    corner(s,bw,bd,16,sh(c,.94),sz=2.2); s.hp(0,0,0,bw,16,bd)
    # balcony: boards on brackets, railing
    W,D=34,32; s.b(0,15.95,0,W,.95,D,'#5b4632','W'); s.floor(-W/2+.2,-D/2+.2,W/2-.2,D/2-.2,17.38,'#8f7355','W',5,cell=(1.36,8),noise=.09); s.b(0,16.6,D/2,W+.5,.8,.4,CRE,'W'); s.b(0,16.6,-D/2,W+.5,.8,.4,CRE,'W'); [s.b(g*W/2,16.6,0,.4,.8,D,CRE,'W') for g in(-1,1)]; s.hp(0,16,0,W,1.4,D,c='stairs')
    for g in(-1,1):
        for q in(-8,0,8): s.beam4((q,10.6,g*(bd/2+.3)),(q,15.9,g*(D/2-1.2)),.7,.9,'#5b4632','W'); s.beam4((q,11,g*(bd/2+.35)),(q,16,g*(bd/2+.35)),.7,.6,'#5b4632','W')
        for q in(-6.5,6.5): s.beam4((g*(bw/2+.3),10.6,q),(g*(W/2-1.2),15.9,q),.7,.9,'#5b4632','W'); s.beam4((g*(bw/2+.35),11,q),(g*(bw/2+.35),16,q),.6,.7,'#5b4632','W')
    def rail_(a,b):
        L=math.dist(a,b); n=max(1,round(L/5)); f=lambda k,y:(a[0]+(b[0]-a[0])*k,17.4+y,a[1]+(b[1]-a[1])*k); s.beam4(f(0,3),f(1,3),.4,.3,CRE,'W'); s.beam4(f(0,1.1),f(1,1.1),.2,.25,CRE,'W')
        for i in range(n+1): p=f(i/n,0); s.b(*p,.4,3,.4,CRE,'W',skip='b')
        for i in range(n): s.beam4(f(i/n,1.1),f((i+1)/n,3),.14,.2,CRE,'W')
        s.hp((a[0]+b[0])/2,17.4,(a[1]+b[1])/2,max(abs(a[0]-b[0]),.4),3.1,max(abs(a[1]-b[1]),.4),c='rail')
    e=.4; rail_((-W/2+e,D/2-e),(W/2-e,D/2-e)); rail_((W/2-e,D/2-e),(W/2-e,-D/2+e)); rail_((W/2-e,-D/2+e),(-3.6,-D/2+e)); rail_((-W/2+e,D/2-e),(-W/2+e,-2)); rail_((-W/2+e,-8),(-W/2+e,-D/2+e))
    # cabin of timber and glass: 18 x 16 x 10 at 17.4
    y=17.4; w,d,h=18,16,10
    for x,z,r,L,n,door in((0,-d/2+.4,180,w,4,0),(w/2-.4,0,90,d-1.6,3,0),(0,d/2-.4,0,w,2,1),(-w/2+.4,0,-90,d-1.6,3,0)):
        if door: hs=[(-3.5,3.5,0,9,0)]+[(g*6.2-1.9,g*6.2+1.9,3.4,8.4,0) for g in(-1,1)]
        else: q=(L-1.2)/n; hs=[(-L/2+.6+q*i+.4,-L/2+.6+q*(i+1)-.4,3.4,8.4,0) for i in range(n)]
        s.wall(x,z,r,L,h,.8,hs,GRN,'W',ci='#b98f5f',zi='W',y=y,top=False,dirt=0,noise=.07,step=3,rc=CRE,seed=int(r)%5); T=Ry(r)
        for i,v in enumerate(hs):
            if v[2]>0: s.window(x,z,r,v,.8,y=y,c=CRE,nu=2,nv=2,open_=3.1,w=.22,sill=False)
        for yy,hh in((3.0,.45),(8.4,.5),(9.4,.6),(0,.4)):
            segs=[(-L/2,L/2)] if not(door and yy<9) else [(-L/2,-3.5),(3.5,L/2)]
            for a,b in segs: p=T@A((a+b)/2,yy+y,.5)+A(x,0,z); s.b(*p,b-a,hh,.24,CRE,'W',T,skip='n')
        m_=round(L/1.5); [s.b(*(T@A(-L/2+L*(i+.5)/m_,y+.4,.42)+A(x,0,z)),.12,2.6,.1,sh(GRN,.72),'W',T,skip='btn') for i in range(m_) if not(door and abs(-L/2+L*(i+.5)/m_)<3.8)]
    [s.box(a*(w/2-.4),y,b*(d/2-.4),1.3,h,1.3,CRE,.1,zone='W') for a in(-1,1) for b in(-1,1)]; s.hp(0,y+h,0,w+3,1,d+3,c='roof'); s.hp(0,y+h+1,0,w-2,3,d-2,c='roof')
    s.hip(0,0,y+h,w,d,6.4,3,.5,'#565e6c','H',CRE,6); [s.lathe([(0,0),(.45,.1),(.2,.8),(.42,1.3),(0,2.4)],CRE,8,(g*1,y+h+6.7,0)) for g in(-1,1)]; s.box(-5.5,y+h+2.6,-3,2,6,2,c,.1,zone='B'); s.box(-5.5,y+h+8.6,-3,2.5,.4,2.5,ST,.08,zone='C'); s.cyl(-5.5,y+h+9,-3,.45,1.1,'#b5674a',8,zone='T')
    [s.beam4((a*(w/2+.1),y+h-1.8,b),(a*(w/2+2.6),y+h,b),.35,.35,CRE,'W') for a in(-1,1) for b in(-7,0,7)]; [s.beam4((a,y+h-1.8,b*(d/2+.1)),(a,y+h,b*(d/2+2.6)),.35,.35,CRE,'W') for b in(-1,1) for a in(-8,0,8)]
    s.floor(-w/2+.8,-d/2+.8,w/2-.8,d/2,y+.12,'#8a6a48','W',4,cell=(1.2,6),noise=.09); s.face((-w/2+.8,y+h-.1,d/2-.8),(1,0,0),(0,0,-1),w-1.6,d-1.6,'#d8c9a8','W',4,n=(0,-1,0)); lampshade(s,0,y+7.6,0,y+h)
    # lever frame on the east side, desk, stove
    s.b(6.6,y,-1,1.7,1.7,9,'#3b434a','M'); cl=('#b8402c','#2c5f9a','#d9b13a','#b8402c','#23272f','#b8402c','#2c5f9a','#e9e2d0','#23272f')
    for i,k in enumerate(cl): z=-5+i*1.0; a=(-14 if i%3 else 16); T=Rz(a); s.b(6.6-(.5 if a>0 else -.5),y+1.6,z,.2,3,.3,k,'P',T); s.b(6.6-(1.05 if a>0 else -1.05)+0,y+4.3,z,.22,1,.32,'#c9d0d5','M',T)
    s.b(7.5,y+6.4,-1,1,.25,9,'#6f4d34','W'); [s.b(7.4,y+6.65,-4+i*3,.8,1.2,1.4,'#6f4d34','W') for i in range(3)]; s.hp(6.6,y,-1,1.7,3.4,9.4,c='metal')
    s.b(-7,y,5,2.4,3,3.4,'#6f4d34','W'); s.b(-7,y+3,5,2.8,.25,3.8,'#8a6340','W'); s.b(-7,y+3.25,5,1.2,.1,1.6,'#f1ece0','P'); s.hp(-7,y,5,2.6,3.2,3.6,c='wood'); return s
# --- footbridge ------------------------------------------------------------------------------------------------
def footbridge(L=186):
    s=B(); c='#94402f'; k='#4f5b63'; W=11
    s.floor(-W/2+.4,-L/2,W/2-.4,L/2,0,'#8a7458','W',5,cell=(W-.8,1.55),noise=.1); s.face((-W/2+.4,-.75,L/2),(1,0,0),(0,0,-1),W-.8,L,'#4a4238','W',12,n=(0,-1,0)); [s.quad([(-W/2+.4,-.75,g*L/2),(W/2-.4,-.75,g*L/2),(W/2-.4,0,g*L/2),(-W/2+.4,0,g*L/2)],'#6b5a45','W',n=(0,0,g)) for g in(-1,1)]
    n=31; f=lambda i:-L/2+.4+(L-.8)*i/n; ro=(-15,9)
    for g in(-1,1):
        x=g*(W/2-.15); s.b(x,-1.9,0,.5,1.9,L,c,'M'); s.b(x,-2.0,0,1.1,.22,L,sh(c,.85),'M'); s.b(x,-.1,0,1.0,.22,L,sh(c,.85),'M'); s.b(x,3.0,0,.7,.4,L,c,'M')
        for i in range(n+1): s.b(x,.1,f(i),.38,3,.38,c,'M',skip='bt'); s.b(x+g*.3,-1.8,f(i),.14,1.7,.5,sh(c,.9),'M',skip='bt')
        for i in range(n): s.beam4((x,.15,f(i)),(x,3.0,f(i+1)),.16,.26,c,'M'); s.beam4((x+g*.0,3.0,f(i)),(x,.15,f(i+1)),.12,.24,sh(c,.92),'M')
    for i in range(0,n+1,2): s.b(0,-1.7,f(i),W-1,.9,.4,sh(c,.8),'M',skip='tew')
    for z in(-84,-36,12,60,88): # trestles
        for g in(-1,1): s.box(g*4,-18,z,3.2,1.6,3.2,'#9b958a',.15,zone='C'); [s.b(g*4+q*.55,-16.4,z,.25,14.4,1.3,k,'M',skip='bt') for q in(-1,1)]; [s.b(g*4,-16+j*1.8,z+q*.5,1.1,.5,.12,k,'M',Rz(28 if j%2 else -28)) for j in range(8) for q in(-1,1)]; s.soften().beam4((g*4,-6.4,z),(g*4,-2,z+4.6),.45,.5,k,'M'); s.soft.beam4((g*4,-6.4,z),(g*4,-2,z-4.6),.45,.5,k,'M')
        s.b(0,-3,z,9.6,1.1,1.5,k,'M'); s.soften().beam4((-3.6,-15.4,z),(3.6,-4,z),.35,.35,k,'M'); s.soft.beam4((3.6,-15.4,z),(-3.6,-4,z),.35,.35,k,'M'); s.b(0,-9.9,z,7.4,.5,.5,k,'M')
    # small roof in the middle with side screens
    z0,z1=ro; m=(z0+z1)/2; R=z1-z0
    for g in(-1,1):
        x=g*(W/2-.15); [s.b(x,3.4,z,.45,5.4,.45,c,'M',skip='b') for z in(z0+.4,m,z1-.4)]; s.b(x,8.4,m,.5,.5,R,c,'M')
        for a,b in((z0+.6,m-4),(m+4,z1-.6)): s.b(x,3.4,(a+b)/2,.16,3.2,b-a,'#3f6a60','Y'); s.hp(x,3.2,(a+b)/2,.3,3.4,b-a,c='metal')
        [s.beam4((x,7.2,z),(g*3.4,8.7,z),.25,.25,c,'M') for z in(z0+.4,m,z1-.4)]
    s.gable(0,m,8.8,R,W+.2,2.6,1.2,.35,'#4d6b66','Y',r=90,wallc=CRE,wz='W',t=.2,rows=4,end=.9,trim=CRE); s.P+=[K.ramp(q*3.3,m,R+1.6,6.6,3.0,'grate',8.7,q*90) for q in(-1,1)]; s.b(0,8.2,m,1.2,.3,5,'#fff0c8','G')
    for z in(-80,-48,40,76): s.rod([(W/2-.2,3.2,z),(W/2-.2,8.2,z),(3.4,9,z)],.17,'#33403d',6,'M'); s.lathe([(.9,0),(.3,.6),(.2,.7)],'#33403d',10,(3,8.5,z),zone='M'); s.lathe([(0,.1),(.75,.1)],'#fff0c8',10,(3,8.5,z),zone='G')
    s.hp(0,-1.6,0,W,1.6,L,c='grate'); [s.hp(g*5.2,0,0,.5,3.3,L,c='rail') for g in(-1,1)]; [s.hp(g*4,-18,z,1.7,16.4,1.7,c='dark') for g in(-1,1) for z in(-84,-36,12,60,88)]; return s
# --- platform --------------------------------------------------------------------------------------------------
def platform(L=150,D=24):
    """top at 0, 2 high; the track lies on the +z side"""
    s=B(); s.floor(-L/2+.1,-D/2+.1,L/2-.1,D/2-4.4,0,'#a8a294','C',5,cell=(5,3.2),noise=.055); s.floor(-L/2,D/2-4.4,L/2,D/2-3.0,.02,'#d8b440','P',10,cell=(5,1.4),noise=.05); s.floor(-L/2,D/2-3.0,L/2,D/2,0,'#c3bcab','C',5,cell=(5,3),noise=.05)
    s.face((-L/2,-2.6,D/2-.4),(1,0,0),(0,1,0),L,2,'#8e5a48','B',6,n=(0,0,1),dirt=.3,noise=.1); s.b(0,-.6,D/2-.35,L,.6,1.0,'#c3bcab','C',skip='tn'); s.face((-L/2,-2.6,-D/2),(1,0,0),(0,1,0),L,2.6,'#8f897b','C',8,n=(0,0,-1),dirt=.3); [s.face((g*L/2,-2.6,-D/2),(0,0,1),(0,1,0),D,2.6,'#8f897b','C',6,n=(g,0,0),dirt=.3) for g in(-1,1)]
    [s.b(g*L/2+g*1.0,-2.0,-3,2,1.0,10,'#b5ae9f','C',skip='b') for g in(-1,1)]; [s.hp(g*L/2+g*1.0,-2.3,-3,2,1.3,10,c='concrete') for g in(-1,1)]; s.hp(0,-2.6,0,L,2.6,D,c='concrete'); return s
def canopy(L=150,D=16.4):
    """roof over the platform, foot 0, edge 13"""
    s=B(); g_='#3b5a50'; n=5
    for x in(-68,-34,0,34,68):
        s.lathe([(0,0),(1.15,0),(1.15,.7),(.75,1.2),(.62,1.6),(.5,8.6),(.85,9),(.85,9.4),(.5,9.6)],g_,10,(x,0,0),zone='M'); s.hp(x,0,0,1.6,13,1.6,c='dark')
        for q in(-1,1): s.rod([(x,8.2,0),(x,10.6,q*1.4),(x,12.2,q*4.2),(x,12.9,q*7.4)],.24,g_,6,'M'); s.beam4((x,12.9,0),(x,12.9,q*7.9),.4,.6,g_,'M'); s.rod([(x+q*0,8.4,0),(x+q*2.4,11,0),(x+q*5.6,12.8,0)],.22,g_,6,'M')
    [s.b(0,12.9,z,L,.5,.4,g_,'M') for z in(-5,0,5)]
    for q in(-1,1): # two sheets that rise to a glazed ridge
        z1,z0=q*D/2,q*2.2; y1,y0=13.5,15.0; V=A(0,y0-y1,z0-z1); l=np.linalg.norm(V); s.face((-L/2,y1,z1),(1,0,0),V/l,L,l,'#7f9a92','Y',6,n=(0,1,q*.25),noise=.08); s.face((-L/2,y1-.16,z1),(1,0,0),V/l,L,l,'#c9c2ae','W',15,n=(0,-1,-q*.25)); s.quad([(-L/2,y0,z0),(L/2,y0,z0),(L/2,16.3,0),(-L/2,16.3,0)],'#9ac0c4','V',two=True)
        m=50; 
        for i in range(m): x=-L/2+L*(i+.5)/m; e=L/m/2; P=[(x-e,13.7,z1),(x-e,12.3,z1),(x,11.7,z1),(x+e,12.3,z1),(x+e,13.7,z1)]; s.add(np.array(P)+[0,0,q*.12],np.tile([0,0,q],(5,1)),[(0,1,2),(0,2,3),(0,3,4)],CRE if i%2 else sh(CRE,.9),'W'); s.add(np.array(P)-[0,0,q*.05],np.tile([0,0,-q],(5,1)),[(0,1,2),(0,2,3),(0,3,4)],sh(CRE,.85),'W')
        s.b(0,13.5,z1,L+.4,.45,.6,g_,'M')
    for i in range(16): x=-L/2+L*i/15; [s.beam4((x,15.05,q*2.2),(x,16.35,0),.2,.2,CRE,'M') for q in(-1,1)]
    s.b(0,16.25,0,L,.25,.5,CRE,'M'); [s.b(0,14.9,q*2.2,L,.35,.35,CRE,'M') for q in(-1,1)]
    for g in(-1,1): s.add(np.array([(g*L/2,13.4,-D/2),(g*L/2,13.4,D/2),(g*L/2,15,2.2),(g*L/2,16.3,0),(g*L/2,15,-2.2)]),np.tile([g,0,0],(5,1)),[(0,1,2),(0,2,4),(2,3,4)],CRE,'W'); s.add(np.array([(g*(L/2-.2),13.4,-D/2),(g*(L/2-.2),13.4,D/2),(g*(L/2-.2),15,2.2),(g*(L/2-.2),16.3,0),(g*(L/2-.2),15,-2.2)]),np.tile([-g,0,0],(5,1)),[(0,1,2),(0,2,4),(2,3,4)],sh(CRE,.85),'W')
    [s.b(x,12.35,0,5,.25,.8,'#fff0c8','G') for x in(-51,-17,17,51)]; s.rod([(-17,12.4,2.4),(-17,10.6,2.4)],.12,'#23272f',5); s.b(-17,12.4,1.2,.3,.4,2.8,g_,'M'); s.lathe([(0,-.5),(1.4,-.5),(1.5,-.3),(1.5,.3),(1.4,.5),(0,.5)],'#f4f1e6',18,(-17,9.3,2.4),'z'); [s.b(-17,9.3,2.4+q*.53,.16,1.1,.05,'#23272f','P') for q in(-1,1)]; [s.b(-16.7,9.2,2.4+q*.53,.8,.14,.05,'#23272f','P') for q in(-1,1)]
    s.P+=[K.ramp(0,q*5.2,L,6,1.5,'grate',13.6,0 if q>0 else 180) for q in(-1,1)]+[K.ramp(0,q*1.1,L,2.2,1.3,'grate',15.1,0 if q>0 else 180) for q in(-1,1)]; return s
# --- underpass -------------------------------------------------------------------------------------------------
COVER=((-58,-30.5),(-18,66))
def underpass():
    s=B(); fl=-8; x0,x1=-120,120; wt='#dcd6c6'; bl='#3f7288'; co='#b9b2a3'
    s.floor(-96,-7,96,7,fl,'#7d7a72','C',4,cell=(4,3.5),noise=.07)
    for g in(-1,1): V=A(-g*24,-8,0); l=np.linalg.norm(V); s.face((g*120,0,-7),V/l,(0,0,1),l,14,'#85817a','C',4,n=(g*.3,1,0),cell=(3.2,3.5),noise=.07); [s.quad([(g*120-g*24*(i+.4)/12,-8*(i+.4)/12+.02,-6.6),(g*120-g*24*(i+.4)/12,-8*(i+.4)/12+.02,6.6),(g*120-g*24*(i+.62)/12,-8*(i+.62)/12+.02,6.6),(g*120-g*24*(i+.62)/12,-8*(i+.62)/12+.02,-6.6)],'#6a665e','C',n=(0,1,0)) for i in range(12)] if 0 else None
    for g in(-1,1): # walls: brick at the ramps, tiles below, blue band
        n=(0,0,-g); o=lambda x,y:(x,y,g*7)
        for a,b in((-120,-96),(96,120)): s.face(o(a,fl),(1,0,0),(0,1,0),b-a,8.1,'#a1614b','B',4,n=n,dirt=.3,noise=.1)
        s.face(o(-96,fl),(1,0,0),(0,1,0),192,3.4,sh(bl,.95),'L',6,n=n,cell=(3,1.7),noise=.05,dirt=.25); s.face(o(-96,fl+3.4),(1,0,0),(0,1,0),192,.5,'#d9b45a','L',12,n=n); s.face(o(-96,fl+3.9),(1,0,0),(0,1,0),192,4.2,wt,'L',6,n=n,cell=(3,2.1),noise=.035)
        s.b(0,fl-.05,g*6.5,192,.18,1,'#4a4843','M',skip='bns'); s.b(0,fl,g*6.95,192,.7,.2,'#55524c','C',skip='b')
        # pavement strip along the cut, parapet where it is open
        s.floor(-122,min(g*7,g*13.2),122,max(g*7,g*13.2),.1,'#a09a8d','C',5,cell=(4,3.1),noise=.06); s.quad([(-122,-1,g*13.2),(122,-1,g*13.2),(122,.1,g*13.2),(-122,.1,g*13.2)],'#8f897b','C',n=(0,0,g)); s.hp(0,-9,g*10.1,244,9.1,6.2,c='concrete2')
        last=-120
        for a,b in COVER+((120,120),):
            if a-last>3:
                p0,p1=last,a; s.wall((p0+p1)/2,g*7.7,0,p1-p0,3,1,(),'#a1614b','B',y=.1,dirt=.2,ends=True,top=False,seed=5); s.b((p0+p1)/2,3.1,g*7.7,p1-p0+.4,.4,1.5,co,'C')
            last=b
    for a,b in COVER: # slab with beams, lamps, pillars
        m,L=(a+b)/2,b-a; s.floor(a,-7,b,7,.1,'#a09a8d','C',5,cell=(4,3.5),noise=.06); s.hp(m,-1.2,0,L,1.3,14,c='concrete'); s.face((a,-1.2,7),(1,0,0),(0,0,-1),L,14,'#c9c4b6','C',5,n=(0,-1,0)); k=round(L/9)
        for i in range(k+1): x=a+.6+(L-1.2)*i/k; s.b(x,-2,0,1,.8,14,'#aaa597','C',skip='tns')
        for i in range(k): x=a+.6+(L-1.2)*(i+.5)/k; s.b(x,-1.45,-4.2,3.4,.22,.7,'#fff4d8','G'); s.b(x,-1.3,-4.2,3.8,.12,1.1,'#6e7278','M')
        for e,q in((a,-1),(b,1)): s.b(e+q*.2,-2.2,0,1.2,3.2,14,co,'C'); s.b(e+q*.35,1.0,0,1,2.4,15.4,'#a1614b','B'); s.b(e+q*.35,3.4,0,1.5,.4,16,co,'C'); s.hp(e+q*.35,-2.2,0,1.2,6,15.4,c='concrete')
    for x in(-44,2,46): s.lathe([(0,0),(1.3,0),(1.3,.5),(.95,.9),(.95,5),(1.4,5.8),(1.4,6.1)],'#c4bfb1',12,(x,fl,0),zone='C'); s.lathe([(.98,1.6),(1.02,1.6),(1.02,2.4),(.98,2.4)],'#d9b13a',12,(x,fl,0),zone='P'); s.hp(x,fl,0,1.9,7,1.9,c='concrete')
    r=rng(4)
    for i,x in enumerate((-52,-38,-12,8,30,58)): # posters
        g=1 if i%2 else -1; z=g*6.86; c0=('#c25a3a','#2f6f8f','#d9a93a','#3f7a5a','#8a4a6a','#c9c0a8')[i]; s.b(x,fl+3.1,z,4.4,3.6,.16,'#3b434a','M'); q=z-g*.12; s.quad([(x-2,fl+3.3,q),(x+2,fl+3.3,q),(x+2,fl+6.5,q),(x-2,fl+6.5,q)],c0,'P',n=(0,0,-g)); s.quad([(x-1.6,fl+4.6,q-g*.05),(x+1.6,fl+4.6,q-g*.05),(x+1.6,fl+6.1,q-g*.05),(x-1.6,fl+6.1,q-g*.05)],sh(c0,1.35),'P',n=(0,0,-g)); s.quad([(x-1.6,fl+3.7,q-g*.05),(x+.6,fl+3.7,q-g*.05),(x+.6,fl+4.0,q-g*.05),(x-1.6,fl+4.0,q-g*.05)],'#f1ece0','P',n=(0,0,-g))
    for x in(20,): s.b(x+18,fl+1.5,5.5,8,.3,1.8,'#8a6340','W'); [s.b(x+18+q,fl,5.6,.4,1.5,1.6,'#3b434a','M') for q in(-3.4,3.4)]; s.hp(x+18,fl,5.5,8,1.8,1.8,c='seat')
    s.hp(0,-9,0,192,1,14,c='road')
    for g in(-1,1): s.P.append(K.ramp(g*108,0,14,24,8,'road',-8,g*-90))
    [s.hp(g*121,-2,0,2,2.05,14,c='concrete2') for g in(-1,1)]; [s.floor(min(g*120,g*122),-7,max(g*120,g*122),7,.06,'#a09a8d','C',6) for g in(-1,1)]; return s
# --- turntable --------------------------------------------------------------------------------------------------
def turntable():
    """pit 1.7 deep, bridge at ground level along x"""
    s=B(); s.lathe([(25.4,-.7),(25.2,.22),(20.6,.22),(20.6,-2.4)],'#a49e93',40,zone='C'); s.lathe([(18.55,-1.75),(18.55,-1.3),(18.2,-1.3),(18.2,-1.75)],'#8a7f76',36,zone='X'); s.lathe([(1.8,-2),(1.6,-1.0),(0,-1.0)],'#8c867b',14,zone='C')
    for i in range(24): a=i*math.pi/12; s.b(math.cos(a)*18.4,-1.8,math.sin(a)*18.4,2.4,.25,.8,WOODS_,'W',Ry(-math.degrees(a)),skip='b')
    c='#5f6d74'
    for g in(-1,1): s.prof([(-20.2,.1),(-20.2,-.7),(-14,-1.35),(14,-1.35),(20.2,-.7),(20.2,.1)],-.25,.25,c,'M',at=(0,0,g*2.6)); [s.b(-18+i*4,-.95,g*2.95,.2,1,.3,sh(c,.85),'M',skip='b') for i in range(10)]; s.b(0,.55,g*2.6,40.8,.56,.42,'#6b4a36','X',top='#b9bcbd',skip='b')
    r=rng(2); [s.b(-19.8+i*1.65,.18,0,.95,.36,9.6,sh('#6d5642',r.uniform(.85,1.12)),'W',skip='b') for i in range(25)]
    for g in(-1,1): s.b(0,.5,g*4.4,40.6,.12,1.2,'#7d6a52','W'); s.beam4((-20,3.4,g*4.75),(20,3.4,g*4.75),.2,.2,'#d3a52e','M'); s.beam4((-20,2,g*4.75),(20,2,g*4.75),.14,.14,'#d3a52e','M'); [s.b(-20+i*5,.5,g*4.75,.2,2.9,.2,'#d3a52e','M',skip='b') for i in range(9)]; s.hp(0,.5,g*4.75,40.4,3,.3,c='rail')
    s.b(17.6,.6,-6.6,3.6,.3,3.2,'#6d5642','W'); s.b(17.6,.9,-6.6,3.2,5.6,2.8,'#3f5f55','W'); s.b(17.6,3.8,-6.6,3.3,1.9,2.9,'#2c3b44','P'); [s.b(17.6+q,3.7,-6.6,.3,2.2,3.05,CRE,'W') for q in(-1.55,0,1.55)]; s.gable(17.6,-6.6,6.5,3.2,2.8,1,.5,.2,'#565e6c','H',wallc=CRE,wz='W',t=.1,rows=2,end=.4); s.hp(17.6,.4,-6.6,3.4,7,3,c='wood')
    s.hp(0,-2,0,40.4,2.5,9.4,c='metal'); n=24
    for i in range(n): a=2*math.pi*(i+.5)/n; s.hp(math.cos(a)*22.9,-1.9,math.sin(a)*22.9,4.6,2.12,2*25.3*math.tan(math.pi/n),r=-math.degrees(a),c='concrete2')
    return s
WOODS_='#5d4b3b'
# --- far houses: seen over the roofs of the first row ---------------------------------------------------------
def far(w,d,fl,rise,c,rc,rz,seed=1,flat=False):
    s=B(); h=fl*6.2; r=rng(seed); n=max(3,round(w/5.4)); wx=lambda i:-w/2+w*(i+.5)/n
    for g in(-1,1): s.face((-w/2,-3,g*d/2),(1,0,0),(0,1,0),w,h+3,c,'L',8,n=(0,0,g),dirt=.0); s.face((g*w/2,-3,-d/2),(0,0,1),(0,1,0),d,h+3,sh(c,.95),'L',8,n=(g,0,0)); [s.quad([(wx(i)-1.2,k*6.2+1.8,g*(d/2+.1)),(wx(i)+1.2,k*6.2+1.8,g*(d/2+.1)),(wx(i)+1.2,k*6.2+4.8,g*(d/2+.1)),(wx(i)-1.2,k*6.2+4.8,g*(d/2+.1))],'#41525e' if r.random()<.8 else '#8fa5ae','P',n=(0,0,g)) for i in range(n) for k in range(fl)]; [s.b(0,k*6.2+1.2,g*d/2,w,.4,.3,'#e6dfcf','P',skip='bnswe'.replace('s' if g>0 else 'n','')) for k in range(fl)]; [s.quad([(g*(w/2+.1),k*6.2+1.8,z-1.1),(g*(w/2+.1),k*6.2+1.8,z+1.1),(g*(w/2+.1),k*6.2+4.8,z+1.1),(g*(w/2+.1),k*6.2+4.8,z-1.1)],'#41525e','P',n=(g,0,0)) for k in range(fl) for z in(-d*.22,d*.22)]
    if flat: s.b(0,h,0,w+.8,1.2,d+.8,'#c9c3b4','P'); s.b(-w*.2,h+1.2,0,6,3,5,'#a9a598','P'); s.b(w*.25,h+1.2,1,4,2.2,4,'#a9a598','P')
    else: s.gable(0,0,h,w,d,rise,1.2,.5,rc,rz,wallc=c,wz='L',t=.1,rows=3,end=.8); [s.b(x,h+rise*.5,0,2.2,rise*.5+2.6,2,'#9a5a44','B',skip='b') for x in(-w*.3,w*.28)]
    return s
MODELS={'EngineShed':shed,'Workshop':workshop,'TicketHall':tickethall,'SignalBox':signalbox,'Footbridge2':footbridge,'Platform':platform,'Canopy':canopy,'Underpass':underpass,'TurnPit':turntable,'HouseFar1':lambda:far(28,20,2,8,'#cdbb9b','#8f4a38','T',1),'HouseFar2':lambda:far(48,20,2,7,'#a9654e','#545b66','H',2),'HouseFar3':lambda:far(42,20,7,0,'#cfc8b8','','',3,True),'HouseFar4':lambda:far(30,22,3,9,'#d8cdb8','#7b4436','T',4)}
