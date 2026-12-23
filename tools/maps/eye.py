import sys; from view import *; from multiprocessing import Pool
V=dict(rail_yard=[((-150,14,60),(-250,16,-120)),((60,26,40),(120,20,-200)),((0,120,190),(40,0,-160))],frost_valley=[((-60,6,110),(-108,9,60)),((40,8,130),(110,16,60)),((-40,10,-10),(-130,14,-70))],
 rocket_base=[((60,16,-40),(150,16,-110)),((-60,8,80),(-300,50,200)),((0,26,130),(60,30,-300))],hydro_dam=[((0,8,140),(-170,26,60)),((-190,44,40),(200,60,-100)),((60,8,120),(150,20,90))],airport=[((100,10,60),(250,20,200)),((0,40,100),(-200,20,-300)),((0,60,0),(200,10,300))])
def f(n):
    F=[f for f in MM.MAPS if f.__name__==n][0]; m=chk.ready(F); S=scene(m); print(n,len(S[0])); k=dict(sky=SKY[m.name][0],hor=SKY[m.name][1],light=(.45,.7,.35),R=330); I=[]
    for i,(e,t) in enumerate(V[n]): pic(S,e,t,66,1000,460,f'e_{n}{i}.png',**k); I.append(cv2.imread(f'e_{n}{i}.png'))
    cv2.imwrite(f'e_{n}.png',np.vstack(I))
if __name__=='__main__':
    with Pool(2) as p: p.map(f,sys.argv[1:] or list(V),chunksize=1)
