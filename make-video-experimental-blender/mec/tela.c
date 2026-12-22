/* tela.c — ropa dentro de un tambor (dinámica basada en posiciones, en el sistema que gira con el tambor).
   x,z = plano del tambor; y = eje. Fuerzas: gravedad girada, centrífuga, Coriolis, Euler, flotación y arrastre del agua. */
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef struct{int n,m;float*x,*v,*p;int*ci;float*cl,*ck;float R,y0,y1,rho,lh,lw;int nl;float fr;} T;
static int*hd,*nx;static int H=1<<15;
static inline unsigned hs(int a,int b,int c){return ((unsigned)(a*73856093)^(unsigned)(b*19349663)^(unsigned)(c*83492791))&((1<<15)-1);}
/* paso: avanza dt con ns subpasos. th,om,al = ángulo, velocidad y aceleración del tambor; cap = velocidad angular máxima que siente la tela; nivel = altura del agua (z del mundo, relativa al eje) */
void paso(T*s,float dt,int ns,float th,float om,float al,float cap,float nivel,float amort){
  int n=s->n;float h=dt/ns,g=9.81f,ro=s->rho,d2=2*ro;if(!hd)hd=malloc(sizeof(int)*(1<<15));nx=realloc(nx,sizeof(int)*n);
  float oc=om>cap?cap:om;if(om>cap)al=0;
  for(int k=0;k<ns;k++){
    float a=th+om*h*(k+.5f),c=cosf(a),q=sinf(a),gx=-g*q,gz=-g*c;
    for(int i=0;i<n;i++){float*x=s->x+3*i,*v=s->v+3*i,*p=s->p+3*i;p[0]=x[0];p[1]=x[1];p[2]=x[2];
      float wz=x[0]*q+x[2]*c,f=1.f,dr=.15f;if(wz<nivel){float u=(nivel-wz)/.03f;if(u>1)u=1;f=1-.72f*u;dr=.15f+3.2f*u;}
      float ax=gx*f+oc*oc*x[0]+2*oc*v[2]+al*x[2],az=gz*f+oc*oc*x[2]-2*oc*v[0]-al*x[0];
      /* arrastre respecto al agua/aire quietos en el mundo: velocidad del fluido en el sistema del tambor = -om×r */
      float fx=oc*x[2],fz=-oc*x[0];ax+=dr*(fx-v[0])*(wz<nivel?1:.3f);az+=dr*(fz-v[2])*(wz<nivel?1:.3f);
      v[0]+=h*ax;v[1]+=h*(-dr*v[1]);v[2]+=h*az;float V=sqrtf(v[0]*v[0]+v[1]*v[1]+v[2]*v[2]);if(V>6){float r=6/V;v[0]*=r;v[1]*=r;v[2]*=r;}
      x[0]+=h*v[0];x[1]+=h*v[1];x[2]+=h*v[2];}
    for(int e=0;e<s->m;e++){int e2=(k&1)?s->m-1-e:e;float*A=s->x+3*s->ci[2*e2],*B=s->x+3*s->ci[2*e2+1];float dx=B[0]-A[0],dy=B[1]-A[1],dz=B[2]-A[2],l=sqrtf(dx*dx+dy*dy+dz*dz)+1e-9f,w=.5f*s->ck[e2]*(l-s->cl[e2])/l;dx*=w;dy*=w;dz*=w;A[0]+=dx;A[1]+=dy;A[2]+=dz;B[0]-=dx;B[1]-=dy;B[2]-=dz;}
    memset(hd,-1,sizeof(int)*(1<<15));float iv=1/d2;
    for(int i=0;i<n;i++){float*x=s->x+3*i;unsigned b=hs((int)floorf(x[0]*iv),(int)floorf(x[1]*iv),(int)floorf(x[2]*iv));nx[i]=hd[b];hd[b]=i;}
    for(int i=0;i<n;i++){float*x=s->x+3*i;int a0=(int)floorf(x[0]*iv),b0=(int)floorf(x[1]*iv),c0=(int)floorf(x[2]*iv);
      for(int A=a0-1;A<=a0+1;A++)for(int B=b0-1;B<=b0+1;B++)for(int C=c0-1;C<=c0+1;C++)for(int j=hd[hs(A,B,C)];j>=0;j=nx[j])if(j<i){float*y=s->x+3*j;float dx=x[0]-y[0],dy=x[1]-y[1],dz=x[2]-y[2],l2=dx*dx+dy*dy+dz*dz;
        if(l2<d2*d2&&l2>1e-12f){float l=sqrtf(l2),w=.5f*.8f*(d2-l)/l;x[0]+=dx*w;x[1]+=dy*w;x[2]+=dz*w;y[0]-=dx*w;y[1]-=dy*w;y[2]-=dz*w;
          float*P=s->p+3*i,*Q=s->p+3*j;float ux=(x[0]-P[0])-(y[0]-Q[0]),uy=(x[1]-P[1])-(y[1]-Q[1]),uz=(x[2]-P[2])-(y[2]-Q[2]);ux*=.05f;uy*=.05f;uz*=.05f;x[0]-=ux;x[1]-=uy;x[2]-=uz;y[0]+=ux;y[1]+=uy;y[2]+=uz;}}}
    for(int i=0;i<n;i++){float*x=s->x+3*i,*p=s->p+3*i;float hit=0;
      if(x[1]<s->y0+ro){x[1]=s->y0+ro;hit=.25f;}if(x[1]>s->y1-ro){x[1]=s->y1-ro;hit=.4f;}
      for(int L=0;L<s->nl;L++){float an=6.2831853f*L/s->nl,ex=cosf(an),ez=sinf(an);float u=x[0]*ex+x[2]*ez,w=-x[0]*ez+x[2]*ex;if(u<s->R-s->lh-s->lw-ro||fabsf(w)>s->lw+ro+.05f)continue;
        float t=u<s->R-s->lh?s->R-s->lh:u,du=u-t,k2=(t-(s->R-s->lh))/s->lh,rr=s->lw*(1+.9f*k2*k2)+ro,D=sqrtf(du*du+w*w);if(D<rr){if(D<1e-6f){w=1e-6f;D=1e-6f;}float m=rr/D;du*=m;w*=m;u=t+du;x[0]=u*ex-w*ez;x[2]=u*ez+w*ex;hit=.7f;}}
      float r=sqrtf(x[0]*x[0]+x[2]*x[2]);if(r>s->R-ro){float m=(s->R-ro)/r;x[0]*=m;x[2]*=m;hit=s->fr;}
      if(hit>0){x[0]-=(x[0]-p[0])*hit;x[1]-=(x[1]-p[1])*hit;x[2]-=(x[2]-p[2])*hit;r=sqrtf(x[0]*x[0]+x[2]*x[2]);if(r>s->R-ro){float m=(s->R-ro)/r;x[0]*=m;x[2]*=m;}}}
    float dm=1-amort*h;for(int i=0;i<3*n;i++)s->v[i]=(s->x[i]-s->p[i])/h*dm;
  }
}
