"""Loading and voting pictures for the game: small files, sharp pictures. Same idea as a JPEG: 8 x 8 blocks, cosine waves, colours at half size.
pics/<Map>.png (cyc.py) -> <OUT>/MapPictures/<Map>.luau. Read in the game by src/client/UI/Picture.luau"""
import sys,os,cv2,numpy as np,zstandard,base64
QY=np.array([16,11,10,16,24,40,51,61,12,12,14,19,26,58,60,55,14,13,16,24,40,57,69,56,14,17,22,29,51,87,80,62,18,22,37,56,68,109,103,77,24,35,55,64,81,104,113,92,49,64,78,87,103,121,120,101,72,92,95,98,112,100,103,99],float).reshape(8,8)
QC=np.array([17,18,24,47,99,99,99,99,18,21,26,66,99,99,99,99,24,26,56,99,99,99,99,99,47,66,99,99,99,99,99,99]+[99]*32,float).reshape(8,8)
ZZ=sorted(range(64),key=lambda i:((i//8+i%8),(i//8 if (i//8+i%8)%2 else i%8)))
def D(n=8): k=np.arange(n)[:,None]; x=np.arange(n)[None]; M=np.sqrt(2/n)*np.cos((2*x+1)*k*np.pi/2/n); M[0]/=np.sqrt(2); return M
def qt(Q,q): s=5000/q if q<50 else 200-2*q; return np.clip(np.floor((Q*s+50)/100),1,255)
def plane(P,Q):
    h,w=P.shape; B=P.reshape(h//8,8,w//8,8).transpose(0,2,1,3)-128.; M=D(); C=np.einsum('ij,abjk,lk->abil',M,B,M); C=np.sign(C)*np.floor(abs(C)/Q+np.where(np.arange(64).reshape(8,8)<1,.5,.40)); C=C.reshape(-1,64)[:,ZZ].astype(int); return C
def pack(im,q=62):
    y=cv2.cvtColor(im,cv2.COLOR_RGB2YCrCb).astype(float); Y=y[:,:,0]; small=lambda c:cv2.resize(c,(c.shape[1]//2,c.shape[0]//2),interpolation=cv2.INTER_AREA); raw=b''; keep=[]
    for P,Q in((Y,qt(QY,q)),(small(y[:,:,2]),qt(QC,q)),(small(y[:,:,1]),qt(QC,q))):
        C=plane(P,Q); K=max([k for k in range(64) if abs(C[:,k]).max()>0]+[0])+1; keep.append(K); dc=np.diff(C[:,0],prepend=0)%65536; raw+=(dc%256).astype(np.uint8).tobytes()+(dc//256).astype(np.uint8).tobytes()
        for k in range(1,K): raw+=(np.clip(C[:,k],-127,127)%256).astype(np.uint8).tobytes()
    return raw,keep
def grade(im,k):
    f=im.astype(np.float32)/65535 if im.dtype==np.uint16 else im.astype(np.float32)/255
    lo,hi=np.percentile(f.max(2),[.3,99.2]); f=np.clip((f-lo*.7)/(max(hi,.55)-lo*.7),0,1); f=f**.92; f=f+.10*(f-.5)*(1-abs(2*f-1)); g=f.mean(2,keepdims=True); f=g+(f-g)*1.12; b=cv2.GaussianBlur(f,(0,0),1.0); f=f+.45*(f-b); return (np.clip(f,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    O=os.environ.get('OUT','/root/v7/out/')+'MapPictures/'; os.makedirs(O,exist_ok=True); total=0; sheet=[]
    names={'OilRig':'Oil Rig','HydroDam':'Hydro Dam','Airport':'Airport','RocketBase':'Rocket Base','RailYard':'Rail Yard','CargoShip':'Cargo Ship','FrostValley':'Frost Valley'}
    for k in names:
        f=f'/root/v7/pics/{k}.png'
        if not os.path.exists(f): print('missing',k); continue
        im=cv2.cvtColor(cv2.imread(f,-1)[:,:,:3],cv2.COLOR_BGR2RGB); im=grade(im,k); sheet.append(im); h,w=im.shape[:2]; q=76
        while True:
            raw,keep=pack(im,q); z=base64.b64encode(zstandard.ZstdCompressor(level=22).compress(raw)).decode()
            if len(z)<190000 or q<30: break
            q-=4
        total+=len(z); s=qt(QY,q).ravel()[ZZ],qt(QC,q).ravel()[ZZ]; print(k,im.shape,'quality',q,'letters',len(z),keep)
        open(O+k+'.luau','w').write('-- Made by tools/maps/pictures.py\nreturn { Width = %d, Height = %d, Keep = { %s }, Light = { %s }, Color = { %s }, Data = "%s" }\n'%(w,h,', '.join(map(str,keep)),', '.join(str(int(a)) for a in s[0]),', '.join(str(int(a)) for a in s[1]),z)); cv2.imwrite(f'/root/v7/pics/{k}_final.jpg',cv2.cvtColor(im,cv2.COLOR_RGB2BGR),[1,92])
    print('all',total)
