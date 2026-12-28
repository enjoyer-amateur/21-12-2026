#include <math.h>
#include <stdint.h>
/* every triangle hits the columns of a grid (cells s, middle). out: cell, y, triangle. returns count */
long cols(const float*T,long n,float x0,float z0,float s,int nx,int nz,int32_t*cell,float*yo,int32_t*tri,long max){long m=0;for(long t=0;t<n;t++){const float*p=T+t*9;float A=(p[3]-p[0])*(p[8]-p[2])-(p[5]-p[2])*(p[6]-p[0]);if(fabsf(A)<1e-7)continue;
 float lx=fminf(p[0],fminf(p[3],p[6])),hx=fmaxf(p[0],fmaxf(p[3],p[6])),lz=fminf(p[2],fminf(p[5],p[8])),hz=fmaxf(p[2],fmaxf(p[5],p[8]));int i0=fmaxf(0,ceilf((lx-x0)/s-.5f)),i1=fminf(nx-1,floorf((hx-x0)/s-.5f)),k0=fmaxf(0,ceilf((lz-z0)/s-.5f)),k1=fminf(nz-1,floorf((hz-z0)/s-.5f));
 for(int i=i0;i<=i1;i++)for(int k=k0;k<=k1;k++){float X=x0+(i+.5f)*s,Z=z0+(k+.5f)*s;float a=((p[3]-X)*(p[8]-Z)-(p[5]-Z)*(p[6]-X))/A,b=((p[6]-X)*(p[2]-Z)-(p[8]-Z)*(p[0]-X))/A,c=1-a-b;if(a<0||b<0||c<0)continue;if(m>=max)return -1;cell[m]=i*nz+k;yo[m]=a*p[1]+b*p[4]+c*p[7];tri[m]=t;m++;}}return m;}
