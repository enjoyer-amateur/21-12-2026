#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef float F;
static inline F mx(F a,F b){return a>b?a:b;} static inline F mn(F a,F b){return a<b?a:b;}
static void depth(const F*T,int n,const F*S,F ps,int SW,F*z){ for(int i=0;i<SW*SW;i++)z[i]=1e9; for(int t=0;t<n;t++){F p[3][3];for(int k=0;k<3;k++){const F*v=T+t*9+k*3;p[k][0]=(S[0]*v[0]+S[1]*v[1]+S[2]*v[2])*ps+SW/2;p[k][1]=(S[3]*v[0]+S[4]*v[1]+S[5]*v[2])*ps+SW/2;p[k][2]=S[6]*v[0]+S[7]*v[1]+S[8]*v[2];}
 F A=(p[1][0]-p[0][0])*(p[2][1]-p[0][1])-(p[1][1]-p[0][1])*(p[2][0]-p[0][0]); if(fabsf(A)<1e-9)continue; int x0=mx(0,floorf(mn(p[0][0],mn(p[1][0],p[2][0])))),x1=mn(SW-1,ceilf(mx(p[0][0],mx(p[1][0],p[2][0])))),y0=mx(0,floorf(mn(p[0][1],mn(p[1][1],p[2][1])))),y1=mn(SW-1,ceilf(mx(p[0][1],mx(p[1][1],p[2][1]))));
 for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){F X=x+.5,Y=y+.5,a=((p[1][0]-X)*(p[2][1]-Y)-(p[1][1]-Y)*(p[2][0]-X))/A,b=((p[2][0]-X)*(p[0][1]-Y)-(p[2][1]-Y)*(p[0][0]-X))/A,c=1-a-b;if(a<0||b<0||c<0)continue;F d=a*p[0][2]+b*p[1][2]+c*p[2][2];if(d<z[y*SW+x])z[y*SW+x]=d;}}}
/* T n*9, N n*9, C n*9, m n (0 cloth 1 metal 2 glow 3 crystal) */
void ras(const F*T,const F*N,const F*C,const int*m,int n,const F*V,const F*eye,F fl,int W,int H,const F*S,F ps,int SW,F*out,F*glow){
 F*z=malloc(sizeof(F)*W*H),*sz=malloc(sizeof(F)*SW*SW); for(int i=0;i<W*H;i++)z[i]=1e9; depth(T,n,S,ps,SW,sz); F L[3]={-S[6],-S[7],-S[8]};
 for(int t=0;t<n;t++){F p[3][3];int bad=0;for(int k=0;k<3;k++){F q[3];for(int j=0;j<3;j++)q[j]=T[t*9+k*3+j]-eye[j];F x=V[0]*q[0]+V[1]*q[1]+V[2]*q[2],y=V[3]*q[0]+V[4]*q[1]+V[5]*q[2],w=V[6]*q[0]+V[7]*q[1]+V[8]*q[2];if(w<.2)bad=1;p[k][0]=W/2.f+x*fl/w;p[k][1]=H/2.f-y*fl/w;p[k][2]=1/w;}
 if(bad)continue; F A=(p[1][0]-p[0][0])*(p[2][1]-p[0][1])-(p[1][1]-p[0][1])*(p[2][0]-p[0][0]); if(A>=-1e-7)continue; /* back faces are not drawn, like in the game */
 int x0=mx(0,floorf(mn(p[0][0],mn(p[1][0],p[2][0])))),x1=mn(W-1,ceilf(mx(p[0][0],mx(p[1][0],p[2][0])))),y0=mx(0,floorf(mn(p[0][1],mn(p[1][1],p[2][1])))),y1=mn(H-1,ceilf(mx(p[0][1],mx(p[1][1],p[2][1]))));
 for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){F X=x+.5,Y=y+.5,a=((p[1][0]-X)*(p[2][1]-Y)-(p[1][1]-Y)*(p[2][0]-X))/A,b=((p[2][0]-X)*(p[0][1]-Y)-(p[2][1]-Y)*(p[0][0]-X))/A,c=1-a-b;if(a<0||b<0||c<0)continue;F iw=a*p[0][2]+b*p[1][2]+c*p[2][2],d=1/iw;if(d>=z[y*W+x])continue;z[y*W+x]=d;a=a*p[0][2]*d;b=b*p[1][2]*d;c=c*p[2][2]*d;
 F nn[3],cc[3],q[3];for(int j=0;j<3;j++){nn[j]=a*N[t*9+j]+b*N[t*9+3+j]+c*N[t*9+6+j];cc[j]=a*C[t*9+j]+b*C[t*9+3+j]+c*C[t*9+6+j];q[j]=a*T[t*9+j]+b*T[t*9+3+j]+c*T[t*9+6+j];}
 F l=sqrtf(nn[0]*nn[0]+nn[1]*nn[1]+nn[2]*nn[2])+1e-9;for(int j=0;j<3;j++)nn[j]/=l; F*o=out+(y*W+x)*3,*g=glow+(y*W+x)*3;
 if(m[t]==2){for(int j=0;j<3;j++){o[j]=mn(1.4,cc[j]*1.25);g[j]=cc[j];}continue;}
 F u[3];for(int j=0;j<3;j++)u[j]=q[j]+nn[j]*.02;F sx=(S[0]*u[0]+S[1]*u[1]+S[2]*u[2])*ps+SW/2,sy=(S[3]*u[0]+S[4]*u[1]+S[5]*u[2])*ps+SW/2,sd=S[6]*u[0]+S[7]*u[1]+S[8]*u[2],lit=0;for(int e=-1;e<2;e++)for(int f=-1;f<2;f++){int i=sx+e*1.6,k=sy+f*1.6;if(i<0||k<0||i>=SW||k>=SW||sz[k*SW+i]>sd-.012)lit+=1/9.f;}
 F nl=nn[0]*L[0]+nn[1]*L[1]+nn[2]*L[2];F vd[3]={eye[0]-q[0],eye[1]-q[1],eye[2]-q[2]};l=sqrtf(vd[0]*vd[0]+vd[1]*vd[1]+vd[2]*vd[2]);F h[3],hl=0,nv=0;for(int j=0;j<3;j++){vd[j]/=l;h[j]=vd[j]+L[j];hl+=h[j]*h[j];nv+=vd[j]*nn[j];}hl=sqrtf(hl);F nh=0;for(int j=0;j<3;j++)nh+=nn[j]*h[j]/hl;nh=mx(nh,0);nv=mx(nv,0);
 F amb=.50+.22*nn[1]+.05*nn[0],dif=mx(nl,0)*lit*.62,sp=m[t]==1?powf(nh,22)*.55*lit:m[t]==3?powf(nh,40)*.7*lit:powf(nh,8)*.03*lit,rim=powf(1-nv,3)*(m[t]==1?.25:.10)*(.5+.5*nn[1]);
 for(int j=0;j<3;j++){o[j]=cc[j]*(amb+dif)+sp*(m[t]==1?mn(1,cc[j]*2):1)+rim*.6;g[j]=0;}}}
 free(z);free(sz);}
