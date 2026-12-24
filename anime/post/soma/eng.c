// Motor "Soma": sombreado de cuerpos blandos translúcidos por campos de distancia. Luz lineal, float.
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef struct { float type, op, k, cx, cy, a, b, ang, r, x2, y2, r2; int off, n; } Prim;
typedef struct {
  float ox, oy, ang, scl;            // marco local de la textura
  float T;                           // grosor del relieve (px)
  float deep[3], base[3], rim[3];
  float ac, ae;                      // alfa centro / borde
  float rimk, sss, spec, gloss;      // borde luminoso, subsuperficie, especular
  float wob, wobf, wobt;             // ondulación del borde
  float bump, bumpf;                 // rugosidad
  float tex, texf, text;             // textura citoplasma
  float gran, granf;                 // gránulos
  float halo, halor;                 // resplandor exterior
  float blur, op, refr, emis;
  float stripe, stripef, stripea;    // estrías (crestas, fibras)
  float Lx, Ly, Lz;
  float shade;                       // oscurecimiento por profundidad 0..1
  float chrom;
  float mode;                        // 0 normal, 1 sombra (oscurece), 2 plano
} Body;
static int W, H; static float *S; static float *Dm=0, *Tmp=0; static float *N4,*N5; 
#define NS 512
void eng_init(int w, int h, float *scene, float *noise4){ N5=noise4+4*512*512; W=w; H=h; S=scene; N4=noise4;
  free(Dm); free(Tmp); Dm=aligned_alloc(64,((size_t)(w+64)*(h+64)*4+63)/64*64); Tmp=aligned_alloc(64,((size_t)w*h*16+63)/64*64); }
static inline float clampf(float x,float a,float b){ return x<a?a:(x>b?b:x); }
static inline void nz4(float x,float y,float*o){ // bilineal en textura 512x512x4 en mosaico
  x*=NS; y*=NS; float fx=floorf(x), fy=floorf(y); int ix=(int)fx&(NS-1), iy=(int)fy&(NS-1); fx=x-fx; fy=y-fy;
  int jx=(ix+1)&(NS-1), jy=(iy+1)&(NS-1); const float*a=N4+4*(iy*NS+ix),*b=N4+4*(iy*NS+jx),*c=N4+4*(jy*NS+ix),*d=N4+4*(jy*NS+jx);
  float w00=(1-fx)*(1-fy),w10=fx*(1-fy),w01=(1-fx)*fy,w11=fx*fy;
  for(int i=0;i<4;i++) o[i]=a[i]*w00+b[i]*w10+c[i]*w01+d[i]*w11; }
static inline void nz5(float x,float y,float*o){ float*t=N4; N4=N5; nz4(x,y,o); N4=t; }
static void eval(const Prim*P,int np,const float*ex,int x0,int y0,int w,int h,float mar){
  for(int i=0;i<w*h;i++) Dm[i]=1e4f;
  for(int q=0;q<np;q++){ const Prim*p=P+q; int ty=(int)p->type; float ca=cosf(p->ang), sa=sinf(p->ang), k=p->k<1e-3f?1e-3f:p->k;
    float bx0,by0,bx1,by1; float m=mar+k+2;
    if(ty==2){ float r=fmaxf(p->a,p->r2)+m; bx0=fminf(p->cx,p->x2)-r; bx1=fmaxf(p->cx,p->x2)+r; by0=fminf(p->cy,p->y2)-r; by1=fmaxf(p->cy,p->y2)+r; }
    else if(ty==3){ bx0=p->cx-p->a-m; bx1=p->cx+p->a+m; by0=p->cy-p->a-m; by1=p->cy+p->a+m; }
    else { float ex_=sqrtf(p->a*p->a*ca*ca+p->b*p->b*sa*sa), ey_=sqrtf(p->a*p->a*sa*sa+p->b*p->b*ca*ca); if(ty==1){ ex_=p->a*fabsf(ca)+p->b*fabsf(sa); ey_=p->a*fabsf(sa)+p->b*fabsf(ca);} bx0=p->cx-ex_-m; bx1=p->cx+ex_+m; by0=p->cy-ey_-m; by1=p->cy+ey_+m; }
    if((int)p->op==1){ }
    int ix0=(int)clampf(floorf(bx0)-x0,0,w), ix1=(int)clampf(ceilf(bx1)-x0,0,w), iy0=(int)clampf(floorf(by0)-y0,0,h), iy1=(int)clampf(ceilf(by1)-y0,0,h);
    float ik=1.f/k;
    for(int y=iy0;y<iy1;y++){ float*D=Dm+(size_t)y*w; float py=y+y0+.5f-p->cy; static float d[8192];
      if(ty==0){ float ia=1/p->a, ib=1/p->b;
        for(int x=ix0;x<ix1;x++){ float px=x+x0+.5f-p->cx; float u=px*ca+py*sa, v=-px*sa+py*ca; float ax=u*ia, ay=v*ib; float k0=sqrtf(ax*ax+ay*ay); float bx=ax*ia, by=ay*ib; float k1=sqrtf(bx*bx+by*by)+1e-9f; d[x]= k0*(k0-1)/k1; if(k0<1e-3f) d[x]=-fminf(p->a,p->b); }
      } else if(ty==1){ float a=p->a-p->r, b=p->b-p->r, r=p->r;
        for(int x=ix0;x<ix1;x++){ float px=x+x0+.5f-p->cx; float u=fabsf(px*ca+py*sa)-a, v=fabsf(-px*sa+py*ca)-b; float mu=u>0?u:0, mv=v>0?v:0; float mx=u>v?u:v; d[x]=sqrtf(mu*mu+mv*mv)+(mx<0?mx:0)-r; }
      } else if(ty==2){ float ex_=p->x2-p->cx, ey_=p->y2-p->cy, il=1.f/(ex_*ex_+ey_*ey_+1e-6f), r1=p->a, dr=p->r2-p->a;
        for(int x=ix0;x<ix1;x++){ float px=x+x0+.5f-p->cx; float t=(px*ex_+py*ey_)*il; t=t<0?0:(t>1?1:t); float u=px-t*ex_, v=py-t*ey_; d[x]=sqrtf(u*u+v*v)-(r1+dr*t); }
      } else { float kr=p->r<.5f?.5f:p->r, ikr=1/kr; for(int x=ix0;x<ix1;x++) d[x]=-1e4f;
        for(int j=0;j<p->n;j++){ const float*e=ex+p->off+3*j; float A=e[0],B=e[1],C=e[2];
          for(int x=ix0;x<ix1;x++){ float px=x+x0+.5f-p->cx; float v=A*px+B*py-C; float hh=kr-fabsf(v-d[x]); hh=hh>0?hh*ikr:0; float mx=v>d[x]?v:d[x]; d[x]=mx+hh*hh*kr*.25f; } }
      }
      if((int)p->op==0) for(int x=ix0;x<ix1;x++){ float a=D[x],b=d[x]; float hh=k-fabsf(a-b); hh=hh>0?hh*ik:0; D[x]=(a<b?a:b)-hh*hh*k*.25f; }
      else for(int x=ix0;x<ix1;x++){ float a=D[x],b=-d[x]; float hh=k-fabsf(a-b); hh=hh>0?hh*ik:0; D[x]=(a>b?a:b)+hh*hh*k*.25f; }
    } } }
static void pinta(const Body*B,int x0,int y0,int x1,int y1,float mar);
void eng_body(const Prim*P,int np,const float*ex,const Body*B){
  float x0f=1e9,y0f=1e9,x1f=-1e9,y1f=-1e9; float mar=(B->halo>0?B->halor*3.2f:0)+B->blur+B->wob*1.2f+4; { float mk=0; for(int q=0;q<np;q++) if(q>0&&P[q].k>mk) mk=P[q].k; mar+=mk*.27f; }
  for(int q=0;q<np;q++){ const Prim*p=P+q; if((int)p->op==1) continue; int ty=(int)p->type; float r;
    if(ty==2){ r=fmaxf(p->a,p->r2); x0f=fminf(x0f,fminf(p->cx,p->x2)-r); x1f=fmaxf(x1f,fmaxf(p->cx,p->x2)+r); y0f=fminf(y0f,fminf(p->cy,p->y2)-r); y1f=fmaxf(y1f,fmaxf(p->cy,p->y2)+r); }
    else { r=ty==1?p->a+p->b:fmaxf(p->a,p->b); if(ty==3) r=p->a; if(ty==0){ float c=cosf(p->ang),s=sinf(p->ang); float ex_=sqrtf(p->a*p->a*c*c+p->b*p->b*s*s),ey_=sqrtf(p->a*p->a*s*s+p->b*p->b*c*c); x0f=fminf(x0f,p->cx-ex_);x1f=fmaxf(x1f,p->cx+ex_);y0f=fminf(y0f,p->cy-ey_);y1f=fmaxf(y1f,p->cy+ey_);} else { if(ty==1){ float c=fabsf(cosf(p->ang)),s=fabsf(sinf(p->ang)); float ex_=p->a*c+p->b*s, ey_=p->a*s+p->b*c; x0f=fminf(x0f,p->cx-ex_);x1f=fmaxf(x1f,p->cx+ex_);y0f=fminf(y0f,p->cy-ey_);y1f=fmaxf(y1f,p->cy+ey_);} else { x0f=fminf(x0f,p->cx-r);x1f=fmaxf(x1f,p->cx+r);y0f=fminf(y0f,p->cy-r);y1f=fmaxf(y1f,p->cy+r);} } } }
  int x0=(int)clampf(floorf(x0f-mar),0,W), x1=(int)clampf(ceilf(x1f+mar),0,W), y0=(int)clampf(floorf(y0f-mar),0,H), y1=(int)clampf(ceilf(y1f+mar),0,H);
  int w=x1-x0,h=y1-y0; if(w<2||h<2||B->op<=.002f) return;
  eval(P,np,ex,x0,y0,w,h,mar); pinta(B,x0,y0,x1,y1,mar); }
static void pinta(const Body*B,int x0,int y0,int x1,int y1,float mar){
  int w=x1-x0,h=y1-y0; float ca=cosf(B->ang), sa=sinf(B->ang), is=1.f/(B->scl>1e-3f?B->scl:1e-3f);
  float Ll=1/sqrtf(B->Lx*B->Lx+B->Ly*B->Ly+B->Lz*B->Lz); float Lx=B->Lx*Ll,Ly=B->Ly*Ll,Lz=B->Lz*Ll;
  float hx=Lx,hy=Ly,hz=Lz+1; float hl=1/sqrtf(hx*hx+hy*hy+hz*hz); hx*=hl;hy*=hl;hz*=hl;
  float aa=1.f/(1.2f+2*B->blur), iT=1.f/(B->T>1?B->T:1); float haloK=B->halo>0?1.f/B->halor:0; int mode=(int)B->mode;
  float detail=1.f/(1+B->blur*.25f); int refr=B->refr>.3f; 
  if(refr) for(int y=y0;y<y1;y++) memcpy(Tmp+(size_t)4*(y*(size_t)W+x0),S+(size_t)4*(y*(size_t)W+x0),(size_t)w*16);
  if(B->wob>0.05f) for(int y=0;y<h;y++) for(int x=0;x<w;x++){ float*D=Dm+(size_t)y*w+x; if(*D>mar+B->wob) continue; float lx=(x+x0-B->ox)*is, ly=(y+y0-B->oy)*is; float u=lx*ca+ly*sa, v=-lx*sa+ly*ca; float n[4]; nz5(u*B->wobf*.55f+B->wobt*.021f,v*B->wobf*.55f-B->wobt*.016f,n); *D+=B->wob*(n[0]*2-1); }
  for(int y=0;y<h;y++){ float*Dr=Dm+(size_t)y*w; float*O=S+(size_t)4*((y+y0)*(size_t)W+x0);
    int yu=y>0?y-1:y, yd=y<h-1?y+1:y; const float*Du=Dm+(size_t)yu*w,*Dd=Dm+(size_t)yd*w; float iy=1.f/(yd-yu);
    for(int x=0;x<w;x++,O+=4){ float d=Dr[x]; float a=.5f-d*aa; 
      if(mode==1){ // sombra
        a=clampf(a,0,1); a=a*a*(3-2*a)*B->op; float k=1-a*B->ac; O[0]*=k;O[1]*=k;O[2]*=k; continue; }
      if(a<1&&haloK>0){ float o=d>0?d:0; float e=o*haloK; if(e<3.4f){ float g=B->halo*B->op/(1+e*e*3.2f)*(1-e/3.4f); O[0]+=g*B->rim[0];O[1]+=g*B->rim[1];O[2]+=g*B->rim[2]; } }
      if(a<=0) continue; if(a>1)a=1; if(B->blur>1) a=a*a*(3-2*a);
      int xl=x>0?x-1:x, xr=x<w-1?x+1:x; float gx=(Dr[xr]-Dr[xl])/(xr-xl), gy=(Dd[x]-Du[x])*iy;
      float u=-d*iT; u=u<0?0:(u>1?1:u); float s=1-u; float gl=gx*gx+gy*gy; if(gl>1){ gl=1/sqrtf(gl); gx*=gl; gy*=gl; }
      float nx=gx*s, ny=gy*s;
      float lx=(x+x0-B->ox)*is, ly=(y+y0-B->oy)*is; float tu=lx*ca+ly*sa, tv=-lx*sa+ly*ca; float n[4]={.5f,.5f,0,0}, n2[4]={.5f,.5f,0,0};
      float tx=1; float gr=0;
      if(B->tex>0||B->gran>0){ nz4(tu*B->texf+B->text*.05f+nx*.03f,tv*B->texf-B->text*.035f+ny*.03f,n); float n3[4]; nz4(tu*B->texf*2.1f-B->text*.04f,tv*B->texf*2.1f+B->text*.05f,n3); tx=1+B->tex*detail*((n[0]+n3[0]*.6f)*1.25f-1.f)*1.6f; if(tx<.05f)tx=.05f;
        if(B->gran>0){ float n5[4]; nz4(tu*B->granf+B->text*.02f,tv*B->granf+B->text*.015f,n5); gr=n5[1]; gr=gr>.62f?(gr-.62f)*2.6f:0; gr*=B->gran*detail; } }
      if(B->bump>0){ nz4(tu*B->bumpf+.37f,tv*B->bumpf+.11f,n2); float bx=n2[2]*ca-n2[3]*sa, by=n2[2]*sa+n2[3]*ca; nx+=B->bump*detail*bx; ny+=B->bump*detail*by; }
      float mx=gx*s,my=gy*s; float mz=sqrtf(clampf(1-mx*mx-my*my,0,1)); float nn=nx*nx+ny*ny; if(nn>.998f){ float q=sqrtf(.998f/nn); nx*=q; ny*=q; nn=.998f; } float nz=sqrtf(1-nn);
      float ndl=nx*Lx+ny*Ly+nz*Lz; float df=ndl*.5f+.5f; df*=df; 
      float back=-(nx*Lx+ny*Ly); back=back>0?back:0; float cau=back*back*(1-s*s*s)*2.2f*B->sss;
      float f=s*s; float fr=f*f*f*(.35f+.75f*s*s)*B->rimk;
      float key=(ndl>0?ndl:0)*.5f+.5f; fr*=.10f+1.05f*key*key;
      float sx=mx+(nx-mx)*.25f, sy=my+(ny-my)*.25f; float ndh=sx*hx+sy*hy+mz*hz; ndh=ndh>0?ndh:0; float p2=ndh*ndh,p4=p2*p2,p8=p4*p4,p16=p8*p8,p32=p16*p16,p64=p32*p32,p128=p64*p64; float wx=(sx*2*mz-Lx*.92f), wy=(sy*2*mz-Ly*.92f); float wa=wx*.78f-wy*.62f, wb=wx*.62f+wy*.78f; float we=sqrtf(wa*wa*18.f+wb*wb*52.f); float win=clampf((1.05f-we)*3.2f*detail,0,1); win=win*win*(3-2*win); (void)p128;
      float sp=(p32*.07f+win*.62f*B->gloss)*B->spec;
      if(B->chrom>0){ float q[4]; nz5(tu*1.15f+B->text*.012f,tv*1.15f,q); float z=clampf((q[1]-.47f)*7,0,1); tx*=1+B->chrom*detail*(z*1.5f-.85f); if(tx<.08f)tx=.08f; }
      float st=1; if(B->stripe>0){ float c=cosf(B->stripea),q=sinf(B->stripea); st=1-B->stripe*(.5f+.5f*sinf((tu*c+tv*q)*B->stripef+n[0]*3.f)); }
      float al=(B->ac+(B->ae-B->ac)*f)*B->op*a; float sh=B->shade; float col[3];
      for(int c=0;c<3;c++){ float b=B->deep[c]+(B->base[c]-B->deep[c])*df*1.35f; b=b*tx*st+B->base[c]*(cau+gr*.9f)+B->base[c]*B->emis; if(mode==2) b=B->base[c]*tx; col[c]=b*sh; }
      if(refr){ float rx=x+x0-nx*B->refr*s, ry=y+y0-ny*B->refr*s; int ix=(int)clampf(rx,x0,x1-1), iyy=(int)clampf(ry,y0,y1-1); const float*q=Tmp+(size_t)4*(iyy*(size_t)W+ix); O[0]+=(q[0]-O[0])*a*B->op;O[1]+=(q[1]-O[1])*a*B->op;O[2]+=(q[2]-O[2])*a*B->op; }
      float ia=1-al, add=a*B->op*sh; for(int c=0;c<3;c++) O[c]=O[c]*ia+col[c]*al+B->rim[c]*fr*add+(sp*add)*(.9f+.1f*c);
    } } }
// polilínea luminosa. pts: x,y,w,i por punto
void eng_line(const float*p,int n,const float*col,float inten,float halo,float halor,float alpha){
  float x0f=1e9,y0f=1e9,x1f=-1e9,y1f=-1e9,mw=0; for(int i=0;i<n;i++){ const float*q=p+4*i; x0f=fminf(x0f,q[0]);x1f=fmaxf(x1f,q[0]);y0f=fminf(y0f,q[1]);y1f=fmaxf(y1f,q[1]);mw=fmaxf(mw,q[2]);}
  float m=mw+halor*4+3; int x0=(int)clampf(x0f-m,0,W),x1=(int)clampf(x1f+m,0,W),y0=(int)clampf(y0f-m,0,H),y1=(int)clampf(y1f+m,0,H); int w=x1-x0,h=y1-y0; if(w<1||h<1) return;
  float*D=Dm,*I=Tmp; for(size_t i=0;i<(size_t)w*h;i++){D[i]=1e4f;I[i]=0;}
  for(int s=0;s<n-1;s++){ const float*a=p+4*s,*b=a+4; float ex=b[0]-a[0],ey=b[1]-a[1],il=1/(ex*ex+ey*ey+1e-6f); int X0=(int)clampf(fminf(a[0],b[0])-m-x0,0,w),X1=(int)clampf(fmaxf(a[0],b[0])+m-x0,0,w),Y0=(int)clampf(fminf(a[1],b[1])-m-y0,0,h),Y1=(int)clampf(fmaxf(a[1],b[1])+m-y0,0,h);
    for(int y=Y0;y<Y1;y++){ float*d=D+(size_t)y*w,*ii=I+(size_t)y*w; float py=y+y0+.5f-a[1]; for(int x=X0;x<X1;x++){ float px=x+x0+.5f-a[0]; float t=(px*ex+py*ey)*il; t=t<0?0:(t>1?1:t); float u=px-t*ex,v=py-t*ey; float q=sqrtf(u*u+v*v)-(a[2]+(b[2]-a[2])*t); float it=a[3]+(b[3]-a[3])*t; int c=q<d[x]; d[x]=c?q:d[x]; ii[x]=c?it:ii[x]; } } }
  for(int y=0;y<h;y++){ float*O=S+(size_t)4*((y+y0)*(size_t)W+x0); for(int x=0;x<w;x++,O+=4){ float d=D[(size_t)y*w+x]; if(d>halor*4) continue; float in=I[(size_t)y*w+x]; float a=clampf(.5f-d,0,1)*in; float o=d>0?d:0; float e=o/halor; float g=halo*in/(1+e*e*3)*(1-e/4); float al=a*alpha; for(int c=0;c<3;c++) O[c]=O[c]*(1-al)+col[c]*(inten*a+g); } } }
// puntos: x,y,r,blur,cr,cg,cb,alpha,modo(0 aditivo suave,1 esfera sombreada,2 disco bokeh)
void eng_dots(const float*p,int n){ for(int i=0;i<n;i++,p+=9){ float r=p[2],bl=p[3],R=r+bl+1.5f; int md=(int)p[8]; int x0=(int)clampf(p[0]-R,0,W),x1=(int)clampf(p[0]+R+1,0,W),y0=(int)clampf(p[1]-R,0,H),y1=(int)clampf(p[1]+R+1,0,H); if(x1<=x0||y1<=y0) continue; float ib=1/(1+2*bl), ir=1/r;
  for(int y=y0;y<y1;y++){ float*O=S+(size_t)4*(y*(size_t)W+x0); float dy=y+.5f-p[1]; for(int x=x0;x<x1;x++,O+=4){ float dx=x+.5f-p[0]; float q=sqrtf(dx*dx+dy*dy); float a=clampf(.5f-(q-r)*ib,0,1); if(a<=0) continue; if(bl>1)a=a*a*(3-2*a); a*=p[7];
     if(md==0){ O[0]+=p[4]*a;O[1]+=p[5]*a;O[2]+=p[6]*a; }
     else if(md==1){ float nx=dx*ir,ny=dy*ir; float nn=nx*nx+ny*ny; float nz=nn<1?sqrtf(1-nn):0; float l=(-.5f*nx-.62f*ny+.6f*nz)*.5f+.5f; l=l*l*1.5f; float hh=-.29f*nx-.36f*ny+.89f*nz; hh=hh>0?hh:0; hh*=hh;hh*=hh;hh*=hh;hh*=hh;hh*=hh; float f=nn*nn*.45f; for(int c=0;c<3;c++) O[c]=O[c]*(1-a)+a*(p[4+c]*(l+.12f+f)+hh*.4f); }
     else { float e=q*ir; float g=.55f+.45f*e*e*e; O[0]+=p[4]*a*g;O[1]+=p[5]*a*g;O[2]+=p[6]*a*g; } } } } }
// fondo a 1/4 de resolución, escalado bilineal
void eng_bg(const float*c0,const float*c1,const float*c2,const float*li,float t,float ox,float oy,float zoom,float amt){
  int w=W/4+2,h=H/4+2; float*b=Tmp; for(int y=0;y<h;y++) for(int x=0;x<w;x++){ float X=x*4.f/W-.5f, Y=(y*4.f-H*.5f)/W; float n[4],m[4]; float u=X*zoom+ox, v=Y*zoom+oy; nz5(u*.20f+t*.0016f,v*.20f-t*.0012f,n); nz5(u*.47f-t*.0021f+n[0]*.16f,v*.47f+t*.0018f+n[1]*.05f,m); float k=clampf((n[0]*.65f+m[0]*.45f-.30f)*2.1f,0,1); float dx=X-li[0],dy=Y-li[1]; float g=1/(1+(dx*dx+dy*dy)*li[2]); float*q=b+3*((size_t)y*w+x); for(int c=0;c<3;c++) q[c]=(c0[c]+(c1[c]-c0[c])*k*amt)+c2[c]*g*(.55f+.9f*m[0]); }
  for(int y=0;y<H;y++){ float fy=y*.25f; int iy=(int)fy; fy-=iy; float*O=S+(size_t)4*y*W; for(int x=0;x<W;x++,O+=4){ float fx=x*.25f; int ix=(int)fx; fx-=ix; const float*a=b+3*((size_t)iy*w+ix),*c=a+3*w; for(int k=0;k<3;k++){ float A=a[k]+(a[k+3]-a[k])*fx, C=c[k]+(c[k+3]-c[k])*fx; O[k]=A+(C-A)*fy; } } } }
void eng_down(float*o){ int w=W/4,h=H/4; for(int y=0;y<h;y++) for(int x=0;x<w;x++){ float r[3]={0,0,0}; for(int j=0;j<4;j++){ const float*q=S+(size_t)4*((y*4+j)*(size_t)W+x*4); for(int i=0;i<4;i++,q+=4){ r[0]+=q[0];r[1]+=q[1];r[2]+=q[2]; } } float*d=o+3*((size_t)y*w+x); float L=(r[0]*.3f+r[1]*.5f+r[2]*.2f)/16; float k=L>.28f?(L-.28f)/(L+.2f):0; for(int c=0;c<3;c++) d[c]=r[c]/16*k; } }
static uint8_t lut[4097]; static int lutok=0;
// final: bloom (1/4), tonemap, viñeta, grano, capa vectorial ARGB32 premultiplicada -> BGR24
void eng_final(const float*bl,float bk,float expo,float vig,float grain,uint32_t seed,const uint8_t*ov,const float*shm,const float*fade,uint8_t*out){
  if(!lutok){ for(int i=0;i<=4096;i++){ float x=i/4096.f; float s=x<=.0031308f?12.92f*x:1.055f*powf(x,1/2.4f)-.055f; lut[i]=(uint8_t)0; (void)s; } lutok=1; }
  static float sl[4097]; static int k0=0; if(!k0){ for(int i=0;i<=4096;i++){ float x=i/4096.f; x=x*x; sl[i]=255*(x<=.0031308f?12.92f*x:1.055f*powf(x,1/2.4f)-.055f);} k0=1; }
  int w=W/4,h=H/4; uint32_t r=seed*2654435761u+1;
  for(int y=0;y<H;y++){ float fy=clampf((y-1.5f)*.25f,0,h-1.001f); int iy=(int)fy; fy-=iy; const float*q=S+(size_t)4*y*W; uint8_t*o=out+(size_t)3*y*W; const uint8_t*v=ov?ov+(size_t)4*y*W:0; float Y=H>W?(y-H*.5f)/(H*.5f)*.5625f:(y-H*.5f)/(W*.5f);
    for(int x=0;x<W;x++,q+=4,o+=3){ float fx=clampf((x-1.5f)*.25f,0,w-1.001f); int ix=(int)fx; fx-=ix; const float*a=bl+3*((size_t)iy*w+ix),*c=a+3*w; float sh=1; if(shm){ const float*m=shm+(size_t)iy*w+ix,*m2=m+w; float A=m[0]+(m[1]-m[0])*fx,C=m2[0]+(m2[1]-m2[0])*fx; sh=1-(A+(C-A)*fy); } float X=(x-W*.5f)/(W*.5f); float V=1-vig*(X*X*.75f+Y*Y*1.6f); if(V<0)V=0; r^=r<<13;r^=r>>17;r^=r<<5; float g=((r&1023)+((r>>10)&1023))*(1/1023.f)-1.f;
      for(int k=0;k<3;k++){ float A=a[k]+(a[k+3]-a[k])*fx, C=c[k]+(c[k+3]-c[k])*fx; float z=(q[k]+(A+(C-A)*fy)*bk)*expo*V*sh; z=z<0?0:z; z=z*(2.51f*z+.03f)/(z*(2.43f*z+.59f)+.14f); z=z>1?1:z; float s=sl[(int)(sqrtf(z)*4096)]; s=s*fade[0]+g*grain*(.6f+s*.006f); if(v){ float al=v[3]*(1/255.f); s=s*(1-al)+v[2-k]; } o[2-k]=(uint8_t)clampf(s+.5f,0,255); }
      if(v) v+=4; } } }

// forma libre: campo de distancia D (w×h, px, negativo dentro) ya calculado; misma materia que eng_body
void eng_shape(const float*D,int x0,int y0,int w,int h,float mar,const Body*B){ if(w<2||h<2||x0<0||y0<0||x0+w>W||y0+h>H||B->op<=.002f) return; memcpy(Dm,D,(size_t)w*h*4); pinta(B,x0,y0,x0+w,y0+h,mar); }
// relleno de una máscara 0-255 con degradado vertical de color y opacidad. g: y0,y1 y por extremo r,g,b,alfa. add: luz sumada
void eng_fill(const uint8_t*M,int stride,int x0,int y0,int w,int h,const float*g,float add){ for(int y=0;y<h;y++){ int Y=y+y0; if(Y<0||Y>=H) continue; float u=clampf((Y-g[0])/(g[1]-g[0]+1e-6f),0,1); float c[4]; for(int k=0;k<4;k++) c[k]=g[2+k]+(g[6+k]-g[2+k])*u; const uint8_t*m=M+(size_t)y*stride; for(int x=0;x<w;x++){ int X=x+x0; if(!m[x]||X<0||X>=W) continue; float a=m[x]*(1/255.f)*c[3]; float*O=S+(size_t)4*((size_t)Y*W+X); for(int k=0;k<3;k++) O[k]=O[k]*(1-a)+c[k]*a*(1+add); } } }
