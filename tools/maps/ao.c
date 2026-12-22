#include <stdlib.h>
#include <math.h>
#include <string.h>
typedef struct{float lo[3],hi[3];int a,n;}Nd; // n>0 leaf, else children a,a+1
static Nd*nd;static int nn;static const float*T;static int*ix;static float*cen;
static int cax;static int cmp(const void*p,const void*q){float a=cen[*(int*)p*3+cax],b=cen[*(int*)q*3+cax];return(a>b)-(a<b);}
static void build(int k,int s,int e){Nd*o=&nd[k];for(int i=0;i<3;i++){o->lo[i]=1e9;o->hi[i]=-1e9;}
 for(int j=s;j<e;j++)for(int v=0;v<3;v++)for(int i=0;i<3;i++){float x=T[ix[j]*9+v*3+i];if(x<o->lo[i])o->lo[i]=x;if(x>o->hi[i])o->hi[i]=x;}
 if(e-s<=6){o->a=s;o->n=e-s;return;}int a=0;float m=0;for(int i=0;i<3;i++)if(o->hi[i]-o->lo[i]>m){m=o->hi[i]-o->lo[i];a=i;}
 cax=a;qsort(ix+s,e-s,sizeof(int),cmp);int c=nn;nn+=2;o->a=c;o->n=0;int h=(s+e)/2;build(c,s,h);build(c+1,h,e);}
static float hit(const float*O,const float*D,float mx){int st[64],sp=0;st[sp++]=0;float best=mx;float iv[3];for(int i=0;i<3;i++)iv[i]=1/(fabsf(D[i])<1e-7f?1e-7f:D[i]);
 while(sp){Nd*o=&nd[st[--sp]];float a=0,b=best;for(int i=0;i<3;i++){float p=(o->lo[i]-O[i])*iv[i],q=(o->hi[i]-O[i])*iv[i];if(p>q){float t=p;p=q;q=t;}if(p>a)a=p;if(q<b)b=q;}if(a>b)continue;
 if(!o->n){st[sp++]=o->a;st[sp++]=o->a+1;continue;}
 for(int j=o->a;j<o->a+o->n;j++){const float*t=T+ix[j]*9;float e1[3],e2[3],p[3],s[3],q[3];for(int i=0;i<3;i++){e1[i]=t[3+i]-t[i];e2[i]=t[6+i]-t[i];s[i]=O[i]-t[i];}
 p[0]=D[1]*e2[2]-D[2]*e2[1];p[1]=D[2]*e2[0]-D[0]*e2[2];p[2]=D[0]*e2[1]-D[1]*e2[0];float d=e1[0]*p[0]+e1[1]*p[1]+e1[2]*p[2];if(fabsf(d)<1e-9f)continue;d=1/d;
 float u=(s[0]*p[0]+s[1]*p[1]+s[2]*p[2])*d;if(u<0||u>1)continue;q[0]=s[1]*e1[2]-s[2]*e1[1];q[1]=s[2]*e1[0]-s[0]*e1[2];q[2]=s[0]*e1[1]-s[1]*e1[0];
 float v=(D[0]*q[0]+D[1]*q[1]+D[2]*q[2])*d;if(v<0||u+v>1)continue;float r=(e2[0]*q[0]+e2[1]*q[1]+e2[2]*q[2])*d;if(r>1e-3f&&r<best)best=r;}}
 return best;}
void ao(const float*tri,int nt,const float*P,const float*N,int nv,float dist,float ground,int rays,float*out){T=tri;ix=malloc(nt*4);cen=malloc(nt*12);nd=malloc(sizeof(Nd)*(2*nt+8));nn=1;
 for(int i=0;i<nt;i++){ix[i]=i;for(int k=0;k<3;k++)cen[i*3+k]=(tri[i*9+k]+tri[i*9+3+k]+tri[i*9+6+k])/3;}build(0,0,nt);
 for(int v=0;v<nv;v++){const float*n=N+v*3;float a[3]={0,0,0},b[3],c[3];a[fabsf(n[0])<.6f?0:1]=1;b[0]=n[1]*a[2]-n[2]*a[1];b[1]=n[2]*a[0]-n[0]*a[2];b[2]=n[0]*a[1]-n[1]*a[0];float l=sqrtf(b[0]*b[0]+b[1]*b[1]+b[2]*b[2]);for(int i=0;i<3;i++)b[i]/=l;
 c[0]=n[1]*b[2]-n[2]*b[1];c[1]=n[2]*b[0]-n[0]*b[2];c[2]=n[0]*b[1]-n[1]*b[0];float s=0;float O[3];for(int i=0;i<3;i++)O[i]=P[v*3+i]+n[i]*.04f;
 for(int r=0;r<rays;r++){float u=(r+.5f)/rays,ph=r*2.399963f+v*.7f,q=sqrtf(u),z=sqrtf(1-u);float D[3];for(int i=0;i<3;i++)D[i]=b[i]*q*cosf(ph)+c[i]*q*sinf(ph)+n[i]*z;float t=hit(O,D,dist);if(D[1]<-1e-4f){float g=(ground-O[1])/D[1];if(g>0&&g<t)t=g;}s+=1-t/dist;}
 out[v]=s/rays;}free(ix);free(cen);free(nd);}
static float hit3(const float*O,const float*D,float mn,float mx,int*id){int st[64],sp=0;st[sp++]=0;float best=mx;float iv[3];*id=-1;for(int i=0;i<3;i++)iv[i]=1/(fabsf(D[i])<1e-7f?1e-7f:D[i]);
 while(sp){Nd*o=&nd[st[--sp]];float a=mn,b=best;for(int i=0;i<3;i++){float p=(o->lo[i]-O[i])*iv[i],q=(o->hi[i]-O[i])*iv[i];if(p>q){float t=p;p=q;q=t;}if(p>a)a=p;if(q<b)b=q;}if(a>b)continue;
 if(!o->n){st[sp++]=o->a;st[sp++]=o->a+1;continue;}
 for(int j=o->a;j<o->a+o->n;j++){const float*t=T+ix[j]*9;float e1[3],e2[3],p[3],s[3],q[3];for(int i=0;i<3;i++){e1[i]=t[3+i]-t[i];e2[i]=t[6+i]-t[i];s[i]=O[i]-t[i];}
 p[0]=D[1]*e2[2]-D[2]*e2[1];p[1]=D[2]*e2[0]-D[0]*e2[2];p[2]=D[0]*e2[1]-D[1]*e2[0];float d=e1[0]*p[0]+e1[1]*p[1]+e1[2]*p[2];if(fabsf(d)<1e-9f)continue;d=1/d;
 float u=(s[0]*p[0]+s[1]*p[1]+s[2]*p[2])*d;if(u<0||u>1)continue;q[0]=s[1]*e1[2]-s[2]*e1[1];q[1]=s[2]*e1[0]-s[0]*e1[2];q[2]=s[0]*e1[1]-s[1]*e1[0];
 float v=(D[0]*q[0]+D[1]*q[1]+D[2]*q[2])*d;if(v<0||u+v>1)continue;float r=(e2[0]*q[0]+e2[1]*q[1]+e2[2]*q[2])*d;if(r>mn&&r<best){best=r;*id=ix[j];}}}
 return best;}
/* K hits after each other */
void trace(const float*tri,int nt,const float*O,const float*D,int nr,int K,float mx,float*tt,int*id){T=tri;ix=malloc(nt*4);cen=malloc(nt*12);nd=malloc(sizeof(Nd)*(2*nt+8));nn=1;
 for(int i=0;i<nt;i++){ix[i]=i;for(int k=0;k<3;k++)cen[i*3+k]=(tri[i*9+k]+tri[i*9+3+k]+tri[i*9+6+k])/3;}build(0,0,nt);
 for(int r=0;r<nr;r++){float m=1e-3f;for(int k=0;k<K;k++){int q;float t=hit3(O+r*3,D+r*3,m,mx,&q);tt[r*K+k]=t;id[r*K+k]=q;if(q<0){for(int l=k+1;l<K;l++){tt[r*K+l]=mx;id[r*K+l]=-1;}break;}m=t+1e-5f;}}
 free(ix);free(cen);free(nd);}
