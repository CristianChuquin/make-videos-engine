// relleno por parches (PatchMatch + votacion), un nivel
#include <stdlib.h>
#include <math.h>
#include <string.h>
static unsigned s_=12345; static inline unsigned R(){s_^=s_<<13;s_^=s_>>17;s_^=s_<<5;return s_;}
#define P 3
static int W,H,C; static float*I; static float dk,kyy;
static inline float dist(int ax,int ay,int bx,int by,float best){ float d=0; for(int j=-P;j<=P;j++){ const float*a=I+((ay+j)*W+ax-P)*C,*b=I+((by+j)*W+bx-P)*C; for(int k=0;k<(2*P+1)*C;k++){float t=a[k]-b[k];d+=t*t;} if(d>best)return d;} float dx=(ax-bx),dy=(ay-by); return d+dk*dx*dx+kyy*dy*dy; }
void nivel(float*im,unsigned char*hole,unsigned char*bad,int w,int h,int c,int iters,int pmit,float kd,float ky,int cf,int seed,int*nnx,int*nny,int useinit){
  W=w;H=h;C=c;I=im;dk=kd;kyy=ky;s_=seed*7919+1; int n=w*h; unsigned char*src=calloc(n,1),*act=calloc(n,1); int*vs=malloc(n*sizeof(int)); int ns=0;
  for(int y=P;y<h-P;y++)for(int x=P;x<w-P;x++){int ok=1,ac=0;for(int j=-P;j<=P;j++)for(int i=-P;i<=P;i++){int q=(y+j)*w+x+i; if(hole[q]||bad[q])ok=0; if(hole[q])ac=1;} if(ok){src[y*w+x]=1;vs[ns++]=y*w+x;} act[y*w+x]=ac;}
  if(!ns){free(src);free(act);free(vs);return;}
  float*D=malloc(n*4); float*acc=malloc(n*c*4),*wt=malloc(n*4);
  for(int y=P;y<h-P;y++)for(int x=P;x<w-P;x++){int q=y*w+x; if(!act[q])continue; if(!(useinit&&nnx[q]>=P&&nnx[q]<w-P&&nny[q]>=P&&nny[q]<h-P&&src[nny[q]*w+nnx[q]])){int v=vs[R()%ns]; nnx[q]=v%w;nny[q]=v/w;} }
  for(int it=0;it<iters;it++){
    for(int y=P;y<h-P;y++)for(int x=P;x<w-P;x++){int q=y*w+x; if(act[q]) D[q]=dist(x,y,nnx[q],nny[q],1e30f);}
    for(int p=0;p<pmit;p++){ int dir=(p+it)&1?-1:1; int y0=dir>0?P:h-P-1,x0=dir>0?P:w-P-1;
      for(int y=y0;y>=P&&y<h-P;y+=dir)for(int x=x0;x>=P&&x<w-P;x+=dir){int q=y*w+x; if(!act[q])continue; float b=D[q];int bx=nnx[q],by=nny[q];
        int nx=x-dir; if(nx>=P&&nx<w-P&&act[y*w+nx]){int u=nnx[y*w+nx]+dir,v=nny[y*w+nx]; if(u>=P&&u<w-P&&src[v*w+u]){float d=dist(x,y,u,v,b);if(d<b){b=d;bx=u;by=v;}}}
        int ny=y-dir; if(ny>=P&&ny<h-P&&act[ny*w+x]){int u=nnx[ny*w+x],v=nny[ny*w+x]+dir; if(v>=P&&v<h-P&&src[v*w+u]){float d=dist(x,y,u,v,b);if(d<b){b=d;bx=u;by=v;}}}
        int rr=w>h?w:h; while(rr>=1){int u=bx+(int)(R()%(2*rr+1))-rr,v=by+(int)(R()%(2*rr+1))-rr; if(u>=P&&u<w-P&&v>=P&&v<h-P&&src[v*w+u]){float d=dist(x,y,u,v,b);if(d<b){b=d;bx=u;by=v;}} rr/=2;}
        D[q]=b;nnx[q]=bx;nny[q]=by;}}
    memset(acc,0,n*c*4);memset(wt,0,n*4); double sm=0;int cn=0; for(int q=0;q<n;q++)if(act[q]){sm+=D[q];cn++;} float s2=(float)(sm/(cn+1))*.5f+1e-6f;
    for(int y=P;y<h-P;y++)for(int x=P;x<w-P;x++){int q=y*w+x; if(!act[q])continue; float wq=expf(-D[q]/(2*s2))+1e-6f; for(int j=-P;j<=P;j++)for(int i=-P;i<=P;i++){int t=(y+j)*w+x+i; if(!hole[t])continue; float g=wq*expf(-(i*i+j*j)/6.f); const float*b=im+((nny[q]+j)*w+nnx[q]+i)*c; for(int k=0;k<c;k++)acc[t*c+k]+=g*b[k]; wt[t]+=g;}}
    for(int t=0;t<n;t++)if(hole[t]&&wt[t]>0)for(int k=0;k<c-cf;k++)im[t*c+k]=acc[t*c+k]/wt[t];
  }
  // ultimo paso nitido: copia el centro del mejor parche
  if(useinit==2||iters==1){ } free(src);free(act);free(vs);free(D);free(acc);free(wt);
}
