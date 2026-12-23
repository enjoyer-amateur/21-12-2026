#include <math.h>
#include <stdlib.h>
/* droplets that carry earth down the slopes */
static unsigned s=1; static float rnd(){ s=s*1664525u+1013904223u; return (s>>8)/16777216.0f; }
void erode(float*h,float*flow,const float*hard,int n,int drops,float scale){
  int R=2; 
  for(int k=0;k<drops;k++){ float x=rnd()*(n-3)+1,y=rnd()*(n-3)+1,dx=0,dy=0,v=1,w=1,sed=0;
    for(int t=0;t<70;t++){ int i=(int)x,j=(int)y; float u=x-i,z=y-j; float*a=h+j*n+i; float h00=a[0],h10=a[1],h01=a[n],h11=a[n+1];
      float gx=(h10-h00)*(1-z)+(h11-h01)*z,gy=(h01-h00)*(1-u)+(h11-h10)*u,H=h00*(1-u)*(1-z)+h10*u*(1-z)+h01*(1-u)*z+h11*u*z;
      dx=dx*.08f-gx*.92f; dy=dy*.08f-gy*.92f; float l=sqrtf(dx*dx+dy*dy); if(l<1e-6f)break; dx/=l;dy/=l; flow[j*n+i]+=w; x+=dx;y+=dy; if(x<1||y<1||x>=n-2||y>=n-2)break;
      int i2=(int)x,j2=(int)y; float u2=x-i2,z2=y-j2; float*b=h+j2*n+i2; float H2=b[0]*(1-u2)*(1-z2)+b[1]*u2*(1-z2)+b[n]*(1-u2)*z2+b[n+1]*u2*z2,dh=H2-H;
      float cap=fmaxf(-dh,.01f*scale)*v*w*5.f/scale; if(cap>3.f)cap=3.f;
      if(sed>cap||dh>0){ float d=dh>0?fminf(dh,sed):(sed-cap)*.3f; sed-=d; a[0]+=d*(1-u)*(1-z);a[1]+=d*u*(1-z);a[n]+=d*(1-u)*z;a[n+1]+=d*u*z; }
      else{ float e=fminf((cap-sed)*.3f,-dh)*hard[j*n+i],W=0; for(int q=-R;q<=R;q++)for(int p=-R;p<=R;p++){ float r=R-sqrtf(p*p+q*q); if(r>0&&i+p>=0&&i+p<n&&j+q>=0&&j+q<n)W+=r; }
        for(int q=-R;q<=R;q++)for(int p=-R;p<=R;p++){ float r=R-sqrtf(p*p+q*q); if(r>0&&i+p>=0&&i+p<n&&j+q>=0&&j+q<n)h[(j+q)*n+i+p]-=e*r/W; } sed+=e; }
      v=sqrtf(fmaxf(0,v*v-dh*4.f/scale)); w*=.985f; if(w<.02f)break; } } }
/* earth slides where it is steeper than m */
void slide(float*h,const float*m,int n,int it){ for(int k=0;k<it;k++) for(int j=1;j<n-1;j++)for(int i=1;i<n-1;i++){ int c=j*n+i; int o[4]={1,-1,n,-n}; for(int q=0;q<4;q++){ float d=h[c]-h[c+o[q]]-m[c]; if(d>0){ h[c]-=d*.22f; h[c+o[q]]+=d*.22f; } } } }
