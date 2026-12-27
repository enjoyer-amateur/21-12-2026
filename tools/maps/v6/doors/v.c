#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
typedef struct{int nx,ny,nz;float x0,y0,z0,s;}G;
#define AT(i,j,k) ((size_t)(i)*g->nz+(k))*g->ny+(j)
/* kinds 1 box 2 cyl(y) 3 wedge(high at -z) 4 ball. o=owner */
void rast(const G*g,int16_t*V,int kind,const float*c,const float*R,const float*sz,int o){
 float e[3];for(int a=0;a<3;a++)e[a]=(fabsf(R[a*3])*sz[0]+fabsf(R[a*3+1])*sz[1]+fabsf(R[a*3+2])*sz[2])/2;
 int i0=fmaxf(0,(c[0]-e[0]-g->x0)/g->s),i1=fminf(g->nx-1,(c[0]+e[0]-g->x0)/g->s),k0=fmaxf(0,(c[2]-e[2]-g->z0)/g->s),k1=fminf(g->nz-1,(c[2]+e[2]-g->z0)/g->s),j0=fmaxf(0,(c[1]-e[1]-g->y0)/g->s),j1=fminf(g->ny-1,(c[1]+e[1]-g->y0)/g->s);
 for(int i=i0;i<=i1;i++)for(int k=k0;k<=k1;k++)for(int j=j0;j<=j1;j++){
  float d[3]={g->x0+(i+.5f)*g->s-c[0],g->y0+(j+.5f)*g->s-c[1],g->z0+(k+.5f)*g->s-c[2]},p[3];
  for(int a=0;a<3;a++)p[a]=(R[a]*d[0]+R[3+a]*d[1]+R[6+a]*d[2]);
  float m=.22f; if(fabsf(p[0])>fmaxf(sz[0]/2,.0f)+(sz[0]<.6f?m:0)||fabsf(p[1])>sz[1]/2+(sz[1]<.6f?m:0)||fabsf(p[2])>sz[2]/2+(sz[2]<.6f?m:0))continue;
  if(kind==2){float q=sz[0]/2;if(p[0]*p[0]+p[2]*p[2]>q*q+.1f)continue;}
  if(kind==4){float q=sz[0]/2;if(p[0]*p[0]+p[1]*p[1]+p[2]*p[2]>q*q)continue;}
  if(kind==3&&p[1]>-sz[1]/2+sz[1]*(.5f-p[2]/sz[2]))continue;
  int16_t*v=V+AT(i,j,k); if(*v==0||(*v>1&&o==1))*v=o; }
}
/* free body at floor index j (top solid voxel): 2 studs step allowance, head 5 studs. mode0: only structure (1) counts, mode 1 all. returns first blocking owner */
static inline int body(const G*g,const int16_t*V,int i,int j,int k,int mode){
 if(i<0||k<0||i>=g->nx||k>=g->nz)return 1; const int16_t*c=V+AT(i,0,k);
 for(int a=j+4;a<=j+9&&a<g->ny;a++)if(c[a]&&(mode||c[a]==1))return c[a]; return 0;}
static inline int solid(int v,int mode){return v&&(mode||v==1);}
/* flood walkable floors. F: per column up to 6 floors */
#define NF 8
int flood(const G*g,const int16_t*V,int mode,int n0,const int*seed,int16_t*F){
 size_t N=(size_t)g->nx*g->nz;for(size_t q=0;q<N*NF;q++)F[q]=-1; int cap=1<<24;int*Q=malloc(cap*sizeof(int)*3);int h=0,t=0;
 for(int s=0;s<n0;s++){Q[t*3]=seed[s*3];Q[t*3+1]=seed[s*3+1];Q[t*3+2]=seed[s*3+2];t++;F[((size_t)seed[s*3]*g->nz+seed[s*3+2])*NF]=seed[s*3+1];}
 while(h<t){int i=Q[h*3],j=Q[h*3+1],k=Q[h*3+2];h++;
  for(int d=0;d<4;d++){int a=i+(d==0)-(d==1),b=k+(d==2)-(d==3);if(a<0||b<0||a>=g->nx||b>=g->nz)continue;const int16_t*c=V+AT(a,0,b);
   int f=-1;for(int y=j+4;y>=j-14&&y>=0;y--)if(solid(c[y],mode)&&!solid(c[y+1],mode)){f=y;break;}
   if(f<0)continue; if(f>j+4)continue; int ok=1;for(int y=f+1;y<=f+9&&y<g->ny;y++)if(solid(c[y],mode)){ok=0;break;} 
   if(!ok)continue; int16_t*e=F+((size_t)a*g->nz+b)*NF;int z=0;for(;z<NF&&e[z]>=0;z++)if(abs(e[z]-f)<=3)break; if(z==NF||e[z]>=0)continue; e[z]=f; if(t<cap){Q[t*3]=a;Q[t*3+1]=f;Q[t*3+2]=b;t++;}}}
 free(Q);return t;}
/* free run from point along dir at floor height; follows floor +-; limit L studs */
static float run(const G*g,const int16_t*V,float x,float z,int j,float ux,float uz,float L,int mode){
 for(float s=0;s<L;s+=.35f){int i=(x+ux*s-g->x0)/g->s,k=(z+uz*s-g->z0)/g->s;if(body(g,V,i,j,k,mode))return s;}return L;}
/* doors: for every floor cell the narrow gap. out: x,y,z,angle,width */
int doors(const G*g,const int16_t*V,const int16_t*F,float*out,int max){
 int n=0;for(int i=2;i<g->nx-2;i+=1)for(int k=2;k<g->nz-2;k+=1)for(int f=0;f<NF;f++){int j=F[((size_t)i*g->nz+k)*NF+f];if(j<0)break;if(body(g,V,i,j,k,0))continue;
  float x=g->x0+(i+.5f)*g->s,z=g->z0+(k+.5f)*g->s,bw=99;int ba=0;
  for(int a=0;a<12;a++){float t=a*M_PI/12,ux=cosf(t),uz=sinf(t);float r=run(g,V,x,z,j,ux,uz,15,0);if(r>=15)continue;float l=run(g,V,x,z,j,-ux,-uz,15,0);if(l>=15)continue;if(fabsf(l-r)>.8f)continue;if(l+r<bw){bw=l+r;ba=a;}}
  if(bw>15||bw<3)continue; float t=ba*M_PI/12,ux=cosf(t),uz=sinf(t),nx=-uz,nz=ux; int open=1;
  for(int s=-1;s<=1&&open;s+=2){float best=0;for(float q=1.5f;q<=5.1f;q+=.9f){float X=x+nx*q*s,Z=z+nz*q*s;int a=(X-g->x0)/g->s,b=(Z-g->z0)/g->s;if(body(g,V,a,j,b,0))break;float w=run(g,V,X,Z,j,ux,uz,22,0)+run(g,V,X,Z,j,-ux,-uz,22,0);if(w>best)best=w;}if(best<bw+4)open=0;}
  if(!open)continue; if(n<max){float*o=out+n*5;o[0]=x;o[1]=g->y0+(j+1)*g->s;o[2]=z;o[3]=ba*15;o[4]=bw;n++;}}
 return n;}
int bodyat(const G*g,const int16_t*V,float x,float y,float z,int mode){int j=roundf((y-g->y0)/g->s)-1;return body(g,V,(x-g->x0)/g->s,j,(z-g->z0)/g->s,mode);}
