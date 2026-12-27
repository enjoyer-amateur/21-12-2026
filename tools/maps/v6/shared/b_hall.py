"""Hall kit. hall_model('Hall44x40x20BOWXbrick12') -> Part with the same size, openings and roof height as the old hall (walls 1.4 thick, roof top h+1, 1 stud wider all round).
Looks (STYLE by name, else by colour): brick works, steel shed, ship house, rig module, concrete bunker, timber, glass."""
import re
from lib import *
RX=re.compile(r'Hall([\d.]+)x([\d.]+)x([\d.]+?)([DOWBX]{4})(brick|concrete2|concrete|metal|cargo2|cargo|yellow|white|glassw|wood|wall|light|dark)(\d+)(n?)$')
STYLE={'Hall40x64x12WDWDwhite12':'ship','Hall26x38x11DWDWwhite9':'ship','Hall20x22x10WDWDwhite9':'ship','Hall42x34x12WDWDwhite12':'rig','Hall22x18x11WDWDyellow9':'rig','Hall26x22x11DWWByellow10':'rig','Hall18x16x10WWDWwhite7':'signal'}
BYC=dict(brick='brick',concrete='conc',concrete2='conc',metal='steel',cargo='steel',cargo2='steel',yellow='steel',white='steel',glassw='glass',wood='wood')
COL=dict(brick='#a8604a',concrete='#b9b1a2',concrete2='#a9adb0',metal='#8c9aa5',cargo='#bd5238',cargo2='#2f6ea6',yellow='#dba52f',white='#dfe3e0',glassw='#e6eaec',wood='#8f6440',wall='#d8dee6',light='#e6e9ea',dark='#4a535d')
#            trim      trim2     inside    wainscot  roof (zone,col)    floor
LOOK=dict(brick=('#d9d0bd','#3f5a52','#ded6c4','#6f8577',('C','#a69d8f'),('C','#9a958c')),steel=('#eef0ef','#46525d','#d5dadc','#9aa5ad',('R','#a4aeb2'),('C','#a3a7a8')),ship=('#2d5f8f','#2d5f8f','#e6e2d6','#7fa3a0',('R','#79a296'),('R','#7e9a94')),
  rig=('#e6e9e8','#3c4650','#dfe2df','#8b98a1',('R','#9aa7ac'),('Q','#8f989e')),conc=('#8f8a80','#54606a','#d9d3c6','#a89c88',('C','#c0b6a0'),('C','#a7a196')),wood=('#6d4a30','#4f6f5c','#a97b52','#8a6040',('W','#7b5638'),('W','#94704c')),glass=('#f0f2f2','#5a6873','#dfe4e6','#b9c2c8',('R','#c3cacc'),('C','#c4c6c4')),signal=('#f0ece0','#3f6a58','#e5dfd0','#8fa394',('M','#7f9a90'),('W','#9b7650')))
def rects(k,ln,h,dw):
    """solid pieces of one wall x0,x1,y0,y1 and its openings"""
    H2=ln/2
    if k=='D': t=min(10,h-1); return [(-H2,-dw/2,0,h),(dw/2,H2,0,h),(-dw/2,dw/2,t,h)],[(-dw/2,dw/2,0,t)]
    if k=='O': return [(-H2,-H2+2,0,h),(H2-2,H2,0,h),(-H2+2,H2-2,h-2,h)],[(-H2+2,H2-2,0,h-2)]
    if k=='W': return [(-H2,H2,0,3.4),(-H2,H2,8,h)],[(-H2,H2,3.4,8)]
    if k=='B': return [(-H2,-1.3,0,h),(1.3,H2,0,h),(-1.3,1.3,0,3.3),(-1.3,1.3,5.9,h)],[(-1.3,1.3,3.3,5.9)]
    return [(-H2,H2,0,h)],[]
def parse(n):
    m=RX.match(n); return None if not m else (float(m[1]),float(m[2]),float(m[3]),m[4],m[5],float(m[6]),m[7])
def hall_part(name):
    w,d,h,sides,cn,dw,nr=parse(name); st=STYLE.get(name) or BYC.get(cn,'steel'); t=1.4; p=Part(); wc=COL[cn]; tr,tr2,ins,wain,rf,fl=LOOK[st]; g=np.random.default_rng(int(w*7+d*3+h)); solid=[]
    if cn in('white','metal') and st=='steel': tr='#4c5a66' if cn=='white' else '#e6e9ea'
    big=h>=20
    for i,k in enumerate(sides):
        ln=w if i%2==0 else d-2*t; T=Ry((180,90,0,-90)[i]); O=[A(0,0,-d/2),A(w/2,0,0),A(0,0,d/2),A(-w/2,0,0)][i]; R,op=rects(k,ln,h,dw); W=lambda x,y,z:T@A(x,0,z)+A(0,y,0)+O
        def bx(x,y,z,ww,hh,dd,zn,c,b=0,**q): v=W(x,y,z); p.box(v[0],v[1],v[2],ww,hh,dd,zn,c,b,T@q.pop('T',I3),**q)
        def face(x0,x1,y0,y1,z,zn,c,out,cell=8,mark=None):
            nu,nv=max(1,round((x1-x0)/cell)),max(1,round((y1-y0)/cell)); p.quad(W(x0,y0,z),W(x1,y0,z),W(x1,y1,z),W(x0,y1,z),zn,c,T@A(0,0,out),nu,nv,.8 if cell<9 else 0)
        for (x0,x1,y0,y1) in R:
            x0_,x1_=x0,x1; full=y0==0 and y1==h
            # outside skin
            if x1-x0>.3:
                if st in('steel','rig'):
                    b0=max(y0,1.1) if y0==0 else y0
                    if y0==0: face(x0,x1,0,1.1,.05,'C','#a9aaa6',1,9); bx((x0+x1)/2,1.05,.03,x1-x0,.16,.2,'M',tr2 if cn!='metal' else '#5a6670',skip='xXz')
                    p.corr(x1-x0,y1-b0,'R',wc,T,W((x0+x1)/2,b0,0),(2.1 if st=='steel' else 2.6)*(1.6 if big else 1),.2 if st=='steel' else .34,3,None,seed=int(x0+90),vary=.035,flat=.42 if st=='steel' else .3)
                elif st=='brick':
                    b0=y0
                    if y0==0: b0=1.5; face(x0,x1,0,1.35,.12,'C','#a39f97',1,9); bx((x0+x1)/2,1.35,.06,x1-x0,.2,.3,'C','#c9c4b8',skip='xXz')
                    if y1>b0: face(x0,x1,b0,y1,0,'B',sh(wc,g.uniform(.96,1.04)),1)
                elif st=='conc':
                    face(x0,x1,y0,y1,0,'C',wc,1)
                    if x1-x0>7: [bx(x0+(x1-x0)*j/round((x1-x0)/7),y0,.03,.16,y1-y0,.08,'C',sh(wc,.72),skip='zyY') for j in range(1,round((x1-x0)/7))]
                    if y0==0: face(x0,x1,0,1.2,.09,'C',sh(wc,.8),1,9); bx((x0+x1)/2,1.18,.03,x1-x0,.08,.3,'C',sh(wc,.8),skip='xXz')
                elif st=='ship':
                    face(x0,x1,max(y0,1.3) if y0==0 else y0,y1,0,'R',wc,1)
                    if y0==0: face(x0,x1,0,1.3,.08,'R',tr,1,9); bx((x0+x1)/2,1.24,.03,x1-x0,.1,.1,'R',tr,skip='xXz')
                    if x1-x0>6: [bx(x0+(x1-x0)*j/round((x1-x0)/6),max(y0,1.4),.0,.14,y1-max(y0,1.4),.16,'R',sh(wc,.9),skip='zyY') for j in range(1,round((x1-x0)/6))]
                    if full and x1-x0>7: # port holes, only to look at
                        for x in np.arange(x0+3.5,x1-3,7): p.lathe([(1.05,-.05),(1.35,-.05),(1.35,.22),(1.05,.22)],'M','#c3a052',14,W(x,6.3,0),'z',T); p.cyl(*W(x,6.3,.1),1.06,.02,'R','#27465c',14,'z',cap=(0,1),T=T)
                elif st=='wood':
                    n=max(1,round((x1-x0)/1.6)); q=(x1-x0)/n; [bx(x0+q*(j+.5),y0+(.7 if y0==0 else 0),-.1,q-.05,y1-y0-(.7 if y0==0 else 0),.2,'W',sh(wc,g.uniform(.84,1.12)),skip='zyY') for j in range(n)]; face(x0,x1,y0,y1,-.12,'W',sh(wc,.5),1,9)
                    if y0==0: bx((x0+x1)/2,0,-.05,x1-x0,.8,.5,'K','#8b8f94',skip='xXz')
                elif st=='signal':
                    n=max(1,round((y1-y0)/.85)); q=(y1-y0)/n; [bx((x0+x1)/2,y0+q*j,-.12+.0,x1-x0,q-.02,.24,'W',sh('#e9e3d2',g.uniform(.95,1.02)),T=Rx(-5),skip='zxX') for j in range(n)]
                elif st=='glass':
                    if k=='X' or full and x1-x0>6: y_=3.4; face(x0,x1,0,y_,0,'R','#cfd6d9',1); face(x0,x1,y_,y1,-.4,'V','#86b4c8',1,30); n=max(1,round((x1-x0)/6)); [bx(x0+(x1-x0)*j/n,y_,-.35,.35,y1-y_,.7,'R',tr,skip='yY') for j in range(n+1)]; [bx((x0+x1)/2,y,-.35,x1-x0,.35,.6,'R',tr,skip='xX') for y in np.linspace(y_,y1-.35,max(2,round((y1-y_)/4.5)+1))]
                    else: face(x0,x1,y0,y1,0,'R','#e3e7e8',1); n=round((x1-x0)/6); [bx(x0+(x1-x0)*j/max(n,1),y0,.02,.14,y1-y0,.12,'R','#aeb8be',skip='zyY') for j in range(1,n)]
            # inside skin: painted wall with a darker lower part
            if x1-x0>.3 and not(st=='glass' and (k=='X' or full and x1-x0>6)):
                zi=-t; m=min(y1,3.2)
                if y0<3.1: face(x0,x1,y0,m,zi,'L' if st!='wood' else 'W',wain,-1)
                if y1>3.3: face(x0,x1,max(y0,m),y1,zi,'L' if st!='wood' else 'W',ins,-1)
            elif st=='glass' and x1-x0>.3: face(x0,x1,0,3.4,-t,'R','#d6dcde',-1)
        if k=='X' and st in('steel','brick','rig') and ln>14:
            nb=max(2,round(ln/11)); [bx(-ln/2+ln*(j+.5)/nb,0,-t-.22,.6,h-.9,.5,'M','#5d6972',skip='zyY') for j in range(nb)]
            if h>=20: [bx(0,y,-t-.12,ln,.34,.3,'M','#77838b',skip='zxX') for y in np.arange(7,h-4,6)]
        if k=='W': v=W(0,7.85,1.45); solid.append((1,v,T@Rx(12),A(ln-3,.3,2.3)))
        if k=='D' and (h>11.4 or st!='rig'): v=W(0,min(min(10,h-1.3)+1.1,h-.6)+.08,1.0); solid.append((1,v,T,A(dw+1.4,.3,2.1)))
        # openings
        fz=-t/2; dd=t+.36
        if k=='D':
            tp=min(10,h-1.3); [bx(s*(dw/2+.05),0,fz,.62,tp+.5,dd,'M' if st in('steel','rig','ship') else 'W' if st in('wood','signal') else 'C',tr2 if st!='brick' else '#cfc8b8',.06,skip='y') for s in(-1,1)]; bx(0,tp-.05,fz,dw+.86,.62,dd+.2,'M' if st in('steel','rig','ship') else 'W' if st in('wood','signal') else 'C',tr2 if st!='brick' else '#cfc8b8',.06)
            bx(0,.0,fz,dw,.27,t+.5,'M','#7b858d'); e=(ln-dw)/2; lw=dw/2+.4
            dc={'brick':'#3f6a58','steel':'#d9e0e4' if cn in('cargo','cargo2','metal') else '#3f6f96','rig':'#c2452d','ship':'#8a4a32','conc':'#5f7380','wood':'#55745f','glass':'#5a6873','signal':'#3f6a58'}[st]
            if e>lw+.8 and h>10.5: # two sliding leaves, open, on a rail
                bx(0,tp+.62,.46,min(dw+2*lw+1,ln-1.2),.3,.3,'M','#59636c')
                for s in(-1,1):
                    x=s*(dw/2+lw/2+.35); bx(x,.35,.42,lw,tp+.1,.24,'W' if st in('brick','wood') else 'R',dc,.05,skip='z'); [bx(x,y,.58,lw-.3,.35,.14,'W' if st in('brick','wood') else 'R',sh(dc,1.18),skip='z') for y in(.7,tp*.5,tp-.4)]; bx(x-s*(lw/2-.45),3.6,.64,.2,1.3,.2,'M','#cfd5d9')
                    if st!='wood': bx(x,tp*.62,.55,lw*.5,1.5,.12,'R','#2b4152',skip='z')
                    [bx(x+q*lw*.3,tp+.25,.6,.2,.5,.16,'M','#39424a') for q in(-1,1)]
            if h>11.4 or st!='rig': bx(0,min(tp+1.1,h-.6),1.0,dw+1.4,.16,2.1,'M',tr2,T=Rx(6)); bx(0,min(tp+.95,h-.8),.35,2.2,.16,.7,'G','#ffe9bd'); 
        if k=='O':
            tp=h-2; [bx(s*(ln/2-1),0,fz,2.05,tp,t+.2,'M' if st!='wood' else 'W',tr2,.08,skip='y') for s in(-1,1)]; [bx(s*(ln/2-2.12),0,fz,.24,tp,.6,'M','#b9c1c7') for s in(-1,1)]; [bx(s*(ln/2-1),0,.55,1.5,3.4,.5,'R','#e2b02e',.08) for s in(-1,1)]
            bx(0,tp-.9,fz,ln-4.2,1.0,.22,'R','#c7ced2'); [bx(0,tp-.78+j*.3,fz,ln-4.2,.06,.4,'R','#98a2a9',skip='xX') for j in range(3)]; bx(0,tp-1.05,fz,ln-4.2,.2,.42,'R','#d9a62e'); p.hc=0; v=W(-(ln-6)/2,h-1.0,.1); p.lathe([(0,0),(.75,0),(.75,ln-6),(0,ln-6)],'M','#7f8a93',10,v,'x',T)
            n=max(1,round(ln/24)); [bx((j-(n-1)/2)*24,h-.15,.75,2.4,.3,.9,'M','#4b555e') or bx((j-(n-1)/2)*24,h-.28,.75,2,.14,.7,'G','#ffe9bd') for j in range(n)]
        if k=='W':
            n=max(2,round(ln/14)+1); zf='W' if st in('wood','signal') else 'M' if st!='brick' else 'C'; cf=tr if st not in('steel','rig','ship') else '#e9edee' if cn!='white' else '#4c5a66'
            if st=='brick': cf='#cfc8b8'
            bx(0,3.18,fz+.08,ln,.34,t+.5,zf,cf,.05,skip='xX'); bx(0,7.86,fz,ln,.32,t+.56,zf,cf,skip='xX')
            for j in range(n): x=-ln/2+.6+j*(ln-1.2)/(n-1); bx(x,3.4,fz,1.24,4.6,t+.06,'M' if st not in('wood','signal','brick') else 'B' if st=='brick' else 'W',cf if st!='brick' else sh(wc,.95),skip='yY')
            for j in range(n-1): # opened windows, hinged at the top
                a=-ln/2+1.2+j*(ln-1.2)/(n-1)+.05; b=a+(ln-1.2)/(n-1)-1.25; m=max(1,round((b-a)/5.5)); q=(b-a)/m
                for u in range(m):
                    x=a+q*(u+.5); X=Rx(-78); c0=A(x,7.95,.35); f=lambda y,z:c0+A(0,0,0)+A(0,X[1,1]*y+X[1,2]*z,X[2,1]*y+X[2,2]*z)
                    v=f(-1.15,0); 
                    for yy,hh in((-.12,.2),(-2.2,.2)): r=f(yy,0); bx(r[0],r[1]-hh/2,r[2],q-.25,hh,.16,'R',cf if st!='brick' else '#3f5a52',T=X)
                    for s in(-1,1): bx(v[0]+s*(q/2-.2),v[1]-1.0,v[2],.18,2.0,.3,'R',cf if st!='brick' else '#3f5a52',T=X)
                    bx(v[0],v[1]-1.0,v[2],q-.5,2.0,.05,'V','#9cc6d6',T=X)
        if k=='B':
            for s in(-1,1): bx(s*1.42,3.0,fz,.4,3.2,t+.34,'M','#6a757e'); bx(0,4.6+s*1.42-.2,fz,2.44,.4,t+.34,'M','#6a757e')
        # pilasters, pipes
        if st=='brick':
            nb=max(1,round(ln/9)); X=[-ln/2+ln*j/nb for j in range(1,nb)]
            for x in X:
                if any(o[0]-.9-(dw/2+1.2 if k=='D' else 0)<x<o[1]+.9+(dw/2+1.2 if k=='D' else 0) for o in op if k!='W'): continue
                for y0,y1 in(((0,3.1),(8.25,h)) if k=='W' else ((0,h),)): bx(x,y0,.2,1.3,y1-y0,.42,'B',sh(wc,.93),skip='zyY'); 
                if k!='W': bx(x,0,.24,1.6,1.7,.55,'C','#b0aba0',skip='zy')
            bx(0,h-1.5,.16,ln,.34,.36,'B',sh(wc,1.12),skip='xXz'); bx(0,h-1.05,.28,ln,.5,.6,'B',sh(wc,1.12),skip='xXz')
            m=round(ln/1.5); [bx(-ln/2+ln*(j+.5)/m,h-1.95,.12,.6,.46,.3,'B',sh(wc,.9),skip='zY') for j in range(m)] if ln<80 else 0
        if k in 'XB' and ln>12:
            for s in(-1,1): x=s*(ln/2-2.2); p.tube([W(x,h-.2,.75),W(x,h-1.0,.4),W(x,1.0,.4),W(x,.45,.85)],.2,'M','#a4adb3',6); [bx(x,y,.3,.55,.16,.5,'M','#6e7982') for y in(2.6,h*.6)]
        if st=='rig': bx(0,h-1.15,.42,ln,.14,.8,'M','#9aa5ac'); [p.tube([W(-ln/2,h-.92,.25+q*.17),W(ln/2,h-.92,.25+q*.17)],.075,'R',c,4,False) for q,c in enumerate(('#2b3138','#c2452d','#2b3138'))]
    # corners
    for a in(-1,1):
        for b in(-1,1):
            z,c,s={'brick':('B',sh(wc,.93),2.3),'conc':('C',sh(wc,.9),1.9),'wood':('W',tr,1.9),'signal':('W','#f3efe4',1.7)}.get(st,('R',tr if st!='ship' else wc,1.75)); p.box(a*(w/2-t/2),0,b*(d/2-t/2),s,h,s,z,c,.0 if st in('brick','conc') else .12,skip='yY')
            if st in('brick',): p.box(a*(w/2-t/2),0,b*(d/2-t/2),s+.3,1.75,s+.3,'C','#b0aba0',skip='y')
    p.box(0,0,0,w-2*t+.05,.17,d-2*t+.05,fl[0],fl[1],g=9,skip='yxXzZ')
    jn=max(2,round(w/10)); [p.box(-w/2+w*j/jn,.17,0,.12,.09,d-2.9,fl[0],sh(fl[1],.72),skip='yzZ') for j in range(1,jn)]
    if nr: return p,solid
    # roof: light sheet with seams, edge board, gutter, upstand
    hw,hd=w/2+1,d/2+1; p.box(0,h+.96,0,w+1.2,.04,d+1.2,rf[0],rf[1],g=10,skip='yxXzZ')
    ns=max(2,round(w/(5 if st!='wood' else 3))); [p.box(-w/2-.5+(w+1)*j/ns,1+h,0,.22,.1,d+.9,rf[0],sh(rf[1],1.1 if st!='conc' else .84),skip='yzZ') for j in range(ns+1)] if st not in('brick',) else [p.box(0,1+h,-d/2+d*j/3,w+.9,.09,.5,rf[0],sh(rf[1],.86),skip='yxX') for j in(1,2)]
    if st=='wood': # snow blanket
        X,Z=np.linspace(-hw+.6,hw-.6,15),np.linspace(-hd+.6,hd-.6,11); Y=lambda x,z:h+1.02+.34*(1-min(1,max(abs(x)/hw,abs(z)/hd)**14))+.09*math.sin(x*.5+z*.3)+.07*math.sin(z*.9-x*.2)
        Q=lambda i,j:A(X[i],Y(X[i],Z[j]),Z[j]); nr_=lambda q:un(A(-(Y(q[0]+.3,q[2])-Y(q[0]-.3,q[2]))/.6,1,-(Y(q[0],q[2]+.3)-Y(q[0],q[2]-.3))/.6)); T_=[t for i in range(14) for j in range(10) for t in((Q(i,j),Q(i+1,j),Q(i+1,j+1)),(Q(i,j),Q(i+1,j+1),Q(i,j+1)))]; p.raw('S',T_,[[nr_(q) for q in t] for t in T_],H('#eef3f8'))
    fc,fz_={'brick':('#cfc7b6','C'),'conc':('#a89f8e','C'),'wood':(tr,'W'),'signal':('#f3efe4','W')}.get(st,(tr2 if st=='steel' else tr if st!='ship' else '#eceeea','R'))
    for s in(-1,1):
        p.box(0,h-.14,s*(hd-.62),w+1.0,.5,.4,fz_,sh(fc,.86)); p.box(s*(hw-.62),h-.14,0,.4,.5,d+.4,fz_,sh(fc,.86),skip='zZ')
        p.box(0,h+.3,s*(hd-.3),w+2,.62,.6,fz_,fc); p.box(s*(hw-.3),h+.3,0,.6,.62,d+.8,fz_,fc,skip='zZ')
        p.box(0,h+.9,s*(hd-.32),w+2.12,.33,.76,'M',sh(tr2 if st!='steel' else '#b9c2c8',1.05),.05); p.box(s*(hw-.32),h+.86,0,.8,.32,d+.6,'M',sh(tr2 if st!='steel' else '#b9c2c8',1.05),.05,skip='zZ')
    if st in('brick','steel','signal','conc'):
        for s in(-1,1): p.lathe([(.0,0),(.42,0),(.42,w+1.6),(0,w+1.6)],'M','#a4adb3',8,(-w/2-.8,h+.5,s*(hd+.18)),'x',a0=0 if s>0 else 0)
    # ceiling, beams, light
    cz,cc=('W','#8a6646') if st in('wood','signal') else ('R','#c9ced0'); p.box(0,h-.06,0,w-2*t,.06,d-2*t,cz,cc,g=10,skip='YxXzZ')
    along=w>=d; L,S=(w,d) if along else (d,w); nb=max(1,round(L/11)); T=I3 if along else Ry(90)
    def bb(x,y,z,a,b,c,zn,cl,**q): v=T@A(x,y,z); p.box(v[0],v[1],v[2],a,b,c,zn,cl,0,T,**q)
    bm,bc=('W','#6d4a30') if st in('wood','signal') else ('M','#5d6972' if st!='ship' else '#c9cdc6')
    for j in range(1,nb+1):
        x=-L/2+L*(j-.5)/nb if nb>1 else 0
        if big: # steel truss
            y1,y0=h-.5,h-3.4; [bb(x,y,0,.5,.4,S-2*t,bm,bc,skip='zZ') for y in(y0,y1)]; m=max(4,round(S/5))//2*2; X=np.linspace(-S/2+t,S/2-t,m+1)
            for a,b,u in zip(X,X[1:],range(m)): q0,q1=T@A(x,y0+.2 if u%2 else y1+.2,a),T@A(x,y1+.2 if u%2 else y0+.2,b); p.bar(q0,q1,.24,bm,bc)
            v=T@A(x,0,0); solid.append((0,h-3.4,0,x,S,along))
        else: solid.append((0,h-1.0,0,x,S,along)); bb(x,h-.95,0,.42,.9,S-2*t,bm,bc,skip='zZ'); bb(x,h-1.0,0,.9,.12,S-2*t,bm,sh(bc,1.15),skip='zZ')
    for j in range(max(1,nb-0)): # light strips between the beams
        x=-L/2+L*j/nb if j else (0 if nb==1 else None)
        if x is None: continue
        for s in((-1,1) if S>24 else (0,)): bb(x if nb>1 else 2.2,h-(.75 if not big else 3.6),s*S*.23,1.0,.2,6,'R','#eef1f2'); bb(x if nb>1 else 2.2,h-(.83 if not big else 3.68),s*S*.23,.7,.1,5.6,'G','#fff3d6')
    return p,solid
def roofvent(): # turning ventilator
    p=Part(); p.box(0,0,0,2.2,.5,2.2,'M','#8d989f',.08,skip='y'); p.cyl(0,.5,0,.62,.9,'M','#b8c0c5',12,cap=(0,0)); p.lathe([(.7,1.35),(1.1,1.7),(1.15,2.2),(.85,2.7),(0,2.95)],'M','#c6cdd1',14); [p.bar((math.cos(a)*.75,1.4,math.sin(a)*.75),(math.cos(a)*1.17,2.0,math.sin(a)*1.17),.1,'M','#7c878e') for a in np.arange(10)*math.pi/5]; return p
def roofac(): # cooling unit on feet, two fans
    p=Part(); [p.box(x,0,z,.5,.45,.7,'R','#30363c',skip='yY') for x in(-2.2,2.2) for z in(-1,1)]; p.box(0,.4,0,5.6,2.4,3.2,'R','#d5dadc',.1); [p.box(0,.65+i*.32,s*1.62,4.9,.17,.12,'M','#8d989f',T=I3,skip='z' if s>0 else 'Z') for i in range(6) for s in(-1,1)]
    for x in(-1.35,1.35): p.lathe([(1.22,0),(1.22,.3),(1.0,.3),(1.0,0)],'R','#7d8890',16,(x,2.78,0)); p.cyl(x,2.86,0,1.0,.02,'R','#22272c',16,cap=(0,1)); [p.box(x,2.95,0,.24,.1,1.9,'M','#aab3b8',T=Ry(a),skip='y') for a in(0,60,120)]
    p.tube([(2.8,1.4,.8),(3.5,1.4,.8),(3.5,.1,.8)],.16,'M','#c4a052',6); p.box(-2.83,1.0,0,.12,1,1.2,'R','#3f6f96'); return p
def rooflight(): # glass ridge 9 long, 4 wide, 2 high
    p=Part(); L=9; p.box(0,0,0,L,.6,4.2,'M','#8d989f',.06,skip='y'); a=math.degrees(math.atan2(1.5,2)); 
    for s in(-1,1): p.quad((-L/2+.2,.6,s*2),(L/2-.2,.6,s*2),(L/2-.2,2.1,0),(-L/2+.2,2.1,0),'R','#a9cfdf',(0,1,s)); [p.bar((x,.62,s*2.02),(x,2.16,0),.18,'M','#eef0f0') for x in np.linspace(-L/2+.2,L/2-.2,6)]; 
    for e in(-1,1): P=[A(e*(L/2-.2),.6,-2),A(e*(L/2-.2),.6,2),A(e*(L/2-.2),2.1,0)]; p.raw('R',[P],A(e,0,0),H('#dfe4e6'))
    p.box(0,2.02,0,L,.2,.4,'M','#eef0f0'); return p
def roofsaw(): # one saw tooth of a brick works, glass to -z. 12 long, 7 deep, 4.6 high
    p=Part(); L=12; p.slab([(-3.5,0),(3.5,0),(3.5,.5),(-3.1,4.5),(-3.5,4.5)],-L/2+.2,L/2-.2,'B','#a05a45',Ry(-90)@I3,(0,0,0)); 
    p.quad((-L/2,.62,3.7),(L/2,.62,3.7),(L/2,4.72,-3.2),(-L/2,4.72,-3.2),'R','#7f8d92',(0,1,.3),1,1); [p.bar((x,.66,3.72),(x,4.78,-3.2),.2,'R','#93a1a6') for x in np.linspace(-L/2+.1,L/2-.1,7)]
    p.box(0,4.45,-3.45,L+.2,.4,.7,'R','#6d7b80'); p.box(0,.7,-3.58,L-1,3.5,.16,'R','#b9dbe6',skip='Z'); [p.box(x,.6,-3.66,.2,3.8,.16,'M','#e8eaea',skip='Z') for x in np.linspace(-L/2+.4,L/2-.4,8)]; [p.box(0,y,-3.66,L-.8,.2,.36,'M','#e8eaea',skip='Z') for y in(.6,2.4,4.2)]; p.box(0,.3,3.7,L+.1,.35,.3,'R','#6d7b80'); return p
ROOF=dict(RoofVent=roofvent,RoofAC=roofac,RoofLight=rooflight,RoofSaw=roofsaw)
def solids(name,s):
    w,d,h,*_=parse(name); o=[]
    for q in s:
        if q[0]==1: o.append(q); continue
        _,y,_,x,S,al=q; hh=h-y; c=(x,y+hh/2,0) if al else (0,y+hh/2,x); o.append((1,A(*c),I3,A(.5,hh,S) if al else A(S,hh,.5)))
    return o
def hall_model(name):
    p,s=hall_part(name); return finish(p,ao=.5,far=2.6,rays=40),solids(name,s)
ALL=[l.split('|')[0].strip() for l in open('/root/v6/rail_yard/w/count.txt') if l.startswith('Hall')]
if __name__=='__main__':
    if sys.argv[1:]==['roof']: save({k:f_() for k,f_ in ROOF.items()}); sys.exit()
    if sys.argv[1:]==['solid']: pickle.dump({n:solids(n,hall_part(n)[1]) for n in {*ALL,*[k for k in pickle.load(open(D+'auto.pkl','rb')) if k.startswith('Hall')]}},open(D+'halls_solid.pkl','wb')); sys.exit()
    want=[n for n in ALL if len(sys.argv)<2 or any(a in n for a in sys.argv[1:])]; f=D+'halls_solid.pkl'; Sd=pickle.load(open(f,'rb')) if os.path.exists(f) else {}; N={}
    for n in want: N[n],Sd[n]=hall_model(n)
    save({k:f_() for k,f_ in ROOF.items()}); save(N); pickle.dump(Sd,open(f,'wb'))
