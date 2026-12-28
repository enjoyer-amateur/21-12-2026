#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef float F;
static inline F mx(F a,F b){return a>b?a:b;} static inline F mn(F a,F b){return a<b?a:b;}
/* sun depth map */
void sun(const F*T,const int*own,int n,const F*S,F cx,F cy,F ps,int SW,F*z){for(int i=0;i<SW*SW;i++)z[i]=1e9;for(int t=0;t<n;t++){F p[3][3];for(int k=0;k<3;k++){const F*v=T+t*9+k*3;p[k][0]=(S[0]*v[0]+S[1]*v[1]+S[2]*v[2]-cx)*ps+SW/2;p[k][1]=(S[3]*v[0]+S[4]*v[1]+S[5]*v[2]-cy)*ps+SW/2;p[k][2]=S[6]*v[0]+S[7]*v[1]+S[8]*v[2];}
 F A=(p[1][0]-p[0][0])*(p[2][1]-p[0][1])-(p[1][1]-p[0][1])*(p[2][0]-p[0][0]);if(fabsf(A)<1e-6)continue;int x0=mx(0,floorf(mn(p[0][0],mn(p[1][0],p[2][0])))),x1=mn(SW-1,ceilf(mx(p[0][0],mx(p[1][0],p[2][0])))),y0=mx(0,floorf(mn(p[0][1],mn(p[1][1],p[2][1])))),y1=mn(SW-1,ceilf(mx(p[0][1],mx(p[1][1],p[2][1]))));
 for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){F X=x+.5,Y=y+.5,a=((p[1][0]-X)*(p[2][1]-Y)-(p[1][1]-Y)*(p[2][0]-X))/A,b=((p[2][0]-X)*(p[0][1]-Y)-(p[2][1]-Y)*(p[0][0]-X))/A,c=1-a-b;if(a<0||b<0||c<0)continue;F d=a*p[0][2]+b*p[1][2]+c*p[2][2];if(d<z[y*SW+x])z[y*SW+x]=d;}}}
/* own: index of the object per triangle. flag per triangle: 1 double sided, 2 glow, 4 glass(see-through, tint) . debug: back sides of single sided things are painted magenta and win like a surface */
void gv(const F*T,const F*N,const F*C,const int*own,const int*flag,int n,const F*V,const F*eye,F fl,int W,int H,const F*S,F cx,F cy,F ps,int SW,const F*sz,const F*fog,F fd,F*out,F*z,int*id,int debug,F amb0,F sunp){
 F L[3]={-S[6],-S[7],-S[8]};for(int i=0;i<W*H;i++){z[i]=1e9;id[i]=-1;}
 for(int t=0;t<n;t++){F q[4][3],nn[4][3],cc[4][3],w[3][3];for(int k=0;k<3;k++){F d[3];for(int j=0;j<3;j++)d[j]=T[t*9+k*3+j]-eye[j];for(int j=0;j<3;j++)w[k][j]=V[j*3]*d[0]+V[j*3+1]*d[1]+V[j*3+2]*d[2];}
  if(w[0][2]<.25&&w[1][2]<.25&&w[2][2]<.25)continue;int m=0;
  for(int k=0;k<3;k++){int e=(k+1)%3;if(w[k][2]>=.25){memcpy(q[m],w[k],12);memcpy(nn[m],N+t*9+k*3,12);memcpy(cc[m],C+t*9+k*3,12);m++;}
   if((w[k][2]>=.25)!=(w[e][2]>=.25)){F u=(.25f-w[k][2])/(w[e][2]-w[k][2]);for(int j=0;j<3;j++){q[m][j]=w[k][j]+(w[e][j]-w[k][j])*u;nn[m][j]=N[t*9+k*3+j]+(N[t*9+e*3+j]-N[t*9+k*3+j])*u;cc[m][j]=C[t*9+k*3+j]+(C[t*9+e*3+j]-C[t*9+k*3+j])*u;}m++;}}
  for(int s=1;s+1<m;s++){int I[3]={0,s,s+1};F p[3][3];for(int k=0;k<3;k++){F*v=q[I[k]];p[k][0]=W/2.f+v[0]*fl/v[2];p[k][1]=H/2.f-v[1]*fl/v[2];p[k][2]=1/v[2];}
  F A=(p[1][0]-p[0][0])*(p[2][1]-p[0][1])-(p[1][1]-p[0][1])*(p[2][0]-p[0][0]);if(fabsf(A)<1e-7)continue;int back=A>0;int fgl=flag[t];if(back&&!(fgl&1)&&!debug)continue;int mag=back&&!(fgl&1);
  int x0=mx(0,floorf(mn(p[0][0],mn(p[1][0],p[2][0])))),x1=mn(W-1,ceilf(mx(p[0][0],mx(p[1][0],p[2][0])))),y0=mx(0,floorf(mn(p[0][1],mn(p[1][1],p[2][1])))),y1=mn(H-1,ceilf(mx(p[0][1],mx(p[1][1],p[2][1]))));
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){F X=x+.5,Y=y+.5,a=((p[1][0]-X)*(p[2][1]-Y)-(p[1][1]-Y)*(p[2][0]-X))/A,b=((p[2][0]-X)*(p[0][1]-Y)-(p[2][1]-Y)*(p[0][0]-X))/A,c=1-a-b;if(a<0||b<0||c<0)continue;F iw=a*p[0][2]+b*p[1][2]+c*p[2][2],d=1/iw;if(d>=z[y*W+x])continue;a=a*p[0][2]*d;b=b*p[1][2]*d;c=c*p[2][2]*d;F*o=out+(y*W+x)*3;
   z[y*W+x]=d;id[y*W+x]=mag?-2-own[t]:own[t];if(mag){o[0]=1;o[1]=0;o[2]=.8;continue;}
   F u[3],k3[3];for(int j=0;j<3;j++){u[j]=a*nn[I[0]][j]+b*nn[I[1]][j]+c*nn[I[2]][j];k3[j]=a*cc[I[0]][j]+b*cc[I[1]][j]+c*cc[I[2]][j];}F l=sqrtf(u[0]*u[0]+u[1]*u[1]+u[2]*u[2])+1e-9;if(back)l=-l;for(int j=0;j<3;j++)u[j]/=l;
   if(fgl&2){for(int j=0;j<3;j++)o[j]=mn(1.3,k3[j]*1.35);continue;}
   F cam[3]={(X-W/2.f)/fl*d,-(Y-H/2.f)/fl*d,d},P[3];for(int j=0;j<3;j++)P[j]=eye[j]+V[j]*cam[0]+V[3+j]*cam[1]+V[6+j]*cam[2];
   F lit=0,nl=u[0]*L[0]+u[1]*L[1]+u[2]*L[2];if(nl>0){F g[3];for(int j=0;j<3;j++)g[j]=P[j]+u[j]*.35f;F sx=(S[0]*g[0]+S[1]*g[1]+S[2]*g[2]-cx)*ps+SW/2,sy=(S[3]*g[0]+S[4]*g[1]+S[5]*g[2]-cy)*ps+SW/2,sd=S[6]*g[0]+S[7]*g[1]+S[8]*g[2];for(int e=-1;e<2;e++)for(int f=-1;f<2;f++){int i=sx+e,k=sy+f;if(i<0||k<0||i>=SW||k>=SW||sz[k*SW+i]>sd-.25f)lit+=1/9.f;}}
   F am=amb0*(1+.28f*u[1]+.05f*u[0]),di=mx(nl,0)*lit*sunp,h=1-expf(-powf(d*fd,1.4f));for(int j=0;j<3;j++)o[j]=k3[j]*(am+di*(j==0?1.06f:j==2?.90f:1))*(1-h)+fog[j]*h;}}}}
