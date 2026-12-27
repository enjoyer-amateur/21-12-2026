"""height of the lift cable along the line, t 0..1"""
import numpy as np; from land import LIFT,MASTS
def liftline():
    a,b=np.array(LIFT[0]),np.array(LIFT[1]); return a,b,(b-a)/np.linalg.norm(b-a)
def cable_y(t,ya,yb): # through station, masts (35.2 over the ground at 0), station
    a,b,u=liftline(); L=np.linalg.norm(b-a); k=[0]+[float((np.array(p)-a)@u)/L for p in MASTS]+[1]; y=[ya]+[35.2]*len(MASTS)+[yb]; i=min(max(np.searchsorted(k,t)-1,0),len(k)-2); f=(t-k[i])/(k[i+1]-k[i]); s=(k[i+1]-k[i])*L; return y[i]*(1-f)+y[i+1]*f-s*.045*4*f*(1-f)*.5
