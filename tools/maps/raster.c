#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef float f;
/* fill triangles (camera space x,y,z) into inverse-depth buffer; persp=0 -> orthographic, z stored directly as -z */
static void tri(const f*a,const f*b,const f*c,int id,f*Z,int*I,int W,int H,f fl,int persp){
  f X[3],Y[3],Q[3];const f*p[3]={a,b,c};
  for(int i=0;i<3;i++){f iz=persp?1/p[i][2]:1;X[i]=W*.5f+p[i][0]*fl*iz;Y[i]=H*.5f-p[i][1]*fl*iz;Q[i]=persp?iz:-p[i][2];}
  f d=(X[1]-X[0])*(Y[2]-Y[0])-(X[2]-X[0])*(Y[1]-Y[0]);if(fabsf(d)<1e-7f)return;
  int x0=fmaxf(0,floorf(fminf(X[0],fminf(X[1],X[2])))),x1=fminf(W-1,ceilf(fmaxf(X[0],fmaxf(X[1],X[2]))));
  int y0=fmaxf(0,floorf(fminf(Y[0],fminf(Y[1],Y[2])))),y1=fminf(H-1,ceilf(fmaxf(Y[0],fmaxf(Y[1],Y[2]))));
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){f px=x+.5f,py=y+.5f;
    f u=((px-X[0])*(Y[2]-Y[0])-(X[2]-X[0])*(py-Y[0]))/d,v=((X[1]-X[0])*(py-Y[0])-(px-X[0])*(Y[1]-Y[0]))/d;
    if(u<-1e-5f||v<-1e-5f||u+v>1.00001f)continue;f q=Q[0]+u*(Q[1]-Q[0])+v*(Q[2]-Q[0]);int k=y*W+x;if(q>Z[k]){Z[k]=q;I[k]=id;}}
}
static void cam(const f*T,int i,const f*M,const f*o,f v[3][3]){for(int k=0;k<3;k++){f p[3];for(int j=0;j<3;j++)p[j]=T[i*9+k*3+j]-o[j];for(int j=0;j<3;j++)v[k][j]=M[j*3]*p[0]+M[j*3+1]*p[1]+M[j*3+2]*p[2];}}
void render(const f*T,const f*N,const f*C,int n,const f*M,const f*o,f fl,int W,int H,const f*S,const f*so,f sf,int SW,const f*L,const f*sky,const f*hor,f fog,f*out,f*depth){
  f*Z=malloc(4L*W*H),*SZ=malloc(4L*SW*SW);int*I=malloc(4L*W*H),*SI=malloc(4L*SW*SW);
  for(long i=0;i<(long)W*H;i++){Z[i]=0;I[i]=-1;}for(long i=0;i<(long)SW*SW;i++)SZ[i]=-1e9f;
  for(int i=0;i<n;i++){f v[3][3];cam(T,i,S,so,v);tri(v[0],v[1],v[2],i,SZ,SI,SW,SW,sf,0);
    cam(T,i,M,o,v);const f nz=.4f;f P[5][3];int m=0;
    for(int k=0;k<3;k++){f*a=v[k],*b=v[(k+1)%3];if(a[2]>nz)memcpy(P[m++],a,12);if((a[2]>nz)!=(b[2]>nz)){f t=(nz-a[2])/(b[2]-a[2]);for(int j=0;j<3;j++)P[m][j]=a[j]+t*(b[j]-a[j]);m++;}}
    for(int k=1;k+1<m;k++)tri(P[0],P[k],P[k+1],i,Z,I,W,H,fl,1);}
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){int k=y*W+x;f t=(f)y/H;if(I[k]<0){for(int j=0;j<3;j++)out[k*3+j]=sky[j]+(hor[j]-sky[j])*t;depth[k]=1e9;continue;}
    f z=1/Z[k],cx=(x+.5f-W*.5f)*z/fl,cy=(H*.5f-y-.5f)*z/fl,w[3];depth[k]=z;const f*nn=N+I[k]*3;f dv=0;
    for(int j=0;j<3;j++){w[j]=M[j]*cx+M[3+j]*cy+M[6+j]*z;dv+=w[j]*nn[j];}f sg=dv>0?-1:1;
    f nl=0;for(int j=0;j<3;j++)nl+=sg*nn[j]*L[j];f lit=0;
    if(nl>0){f p[3],q[3];for(int j=0;j<3;j++)p[j]=w[j]+o[j]+sg*nn[j]*.25f-so[j];for(int j=0;j<3;j++)q[j]=S[j*3]*p[0]+S[j*3+1]*p[1]+S[j*3+2]*p[2];
      f sx=SW*.5f+q[0]*sf,sy=SW*.5f-q[1]*sf;int c=0;for(int a=-1;a<=1;a++)for(int b=-1;b<=1;b++){int X=sx+a,Y=sy+b;if(X<0||Y<0||X>=SW||Y>=SW||-q[2]>=SZ[Y*SW+X]-.35f)c++;}lit=c/9.f;}
    f up=.5f+.5f*sg*nn[1],g=.40f+.16f*up+.58f*nl*lit*(nl>0),fg=1-expf(-z*fog);
    for(int j=0;j<3;j++)out[k*3+j]=fminf(1,C[I[k]*3+j]*g*(j==2?1.03f:1))*(1-fg)+hor[j]*fg;}
  /* contact edges */
  for(int y=1;y<H;y++)for(int x=1;x<W;x++){int k=y*W+x;if(I[k]<0)continue;f z=depth[k],e=fmaxf(depth[k-1]-z,depth[k-W]-z),e2=fmaxf(z-depth[k-1],z-depth[k-W]);if(fmaxf(e,e2)>.6f+z*.012f)for(int j=0;j<3;j++)out[k*3+j]*=.72f;}
  free(Z);free(SZ);free(I);free(SI);}
