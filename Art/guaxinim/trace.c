// DEU BICHO! / GATEON Games. Path tracer de previa: triangulos + fios de pelo.  gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef struct{float x,y,z;}V;
static inline V v(float a,float b,float c){V r={a,b,c};return r;}
static inline V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);} static inline V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline V mul(V a,float s){return v(a.x*s,a.y*s,a.z*s);} static inline V had(V a,V b){return v(a.x*b.x,a.y*b.y,a.z*b.z);}
static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} static inline V cross(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline V nrm(V a){return mul(a,1.f/sqrtf(dot(a,a)+1e-20f));}
static inline float mx(float a,float b){return a>b?a:b;} static inline float mn(float a,float b){return a<b?a:b;}
typedef struct{float lo[3],hi[3];int a,n;}Node; // n>0 folha; senao filhos a,a+1
static const float *P,*N,*C;static const int *F,*M;static int nt;      // malha: pos, normal, cor, faces, material por face
static const float *H;static int nh;                                   // fio: p0 p1 r0 r1 cor(3) = 11 floats
static const float *UV;static const unsigned char*TX;static int tw,th; // textura opcional (uv<0 = sem)
void textura(const float*u,const unsigned char*x,int w,int h){UV=u;TX=x;tw=w;th=h;}
static const float *MT;                                                // material: rough, f0, metal, emissao, tipo(0 padrao,1 piso molhado)
static Node*B;static int*ix;static int nn;static float*cen,*bb;
static void prim(int i,float*b){
  if(i<nt){for(int k=0;k<3;k++){float a=P[3*F[3*i]+k],c=P[3*F[3*i+1]+k],d=P[3*F[3*i+2]+k];b[k]=mn(a,mn(c,d))-1e-6f;b[3+k]=mx(a,mx(c,d))+1e-6f;}}
  else{const float*h=H+11*(i-nt);float r=mx(h[6],h[7]);for(int k=0;k<3;k++){b[k]=mn(h[k],h[3+k])-r;b[3+k]=mx(h[k],h[3+k])+r;}}}
static void build(int me,int a,int n){
  Node*o=B+me;float cl[3]={1e9,1e9,1e9},ch[3]={-1e9,-1e9,-1e9};for(int k=0;k<3;k++){o->lo[k]=1e9;o->hi[k]=-1e9;}
  for(int i=a;i<a+n;i++){float*b=bb+6*ix[i],*c=cen+3*ix[i];for(int k=0;k<3;k++){o->lo[k]=mn(o->lo[k],b[k]);o->hi[k]=mx(o->hi[k],b[3+k]);cl[k]=mn(cl[k],c[k]);ch[k]=mx(ch[k],c[k]);}}
  o->a=a;o->n=n;if(n<=4)return;
  float best=1e30;int bk=-1;float bs=0;
  for(int k=0;k<3;k++){if(ch[k]-cl[k]<1e-7f)continue;float L[16][6];int ct[16]={0};for(int j=0;j<16;j++)for(int q=0;q<3;q++){L[j][q]=1e9;L[j][3+q]=-1e9;}
    float s=15.99f/(ch[k]-cl[k]);for(int i=a;i<a+n;i++){int j=(cen[3*ix[i]+k]-cl[k])*s;ct[j]++;float*b=bb+6*ix[i];for(int q=0;q<3;q++){L[j][q]=mn(L[j][q],b[q]);L[j][3+q]=mx(L[j][3+q],b[3+q]);}}
    float ra[16];int rc[16];float t[6]={1e9,1e9,1e9,-1e9,-1e9,-1e9};int c=0;
    #define GR for(int q=0;q<3;q++){t[q]=mn(t[q],L[j][q]);t[3+q]=mx(t[3+q],L[j][3+q]);}c+=ct[j];float dx=t[3]-t[0],dy=t[4]-t[1],dz=t[5]-t[2];float ar=c?dx*dy+dy*dz+dz*dx:0;
    for(int j=15;j>0;j--){GR ra[j]=ar;rc[j]=c;}
    for(int q=0;q<3;q++){t[q]=1e9;t[3+q]=-1e9;}c=0;
    for(int j=0;j<15;j++){GR float cost=ar*c+ra[j+1]*rc[j+1];if(c&&rc[j+1]&&cost<best){best=cost;bk=k;bs=cl[k]+(j+1)/s;}}}
  if(bk<0){if(n<=8)return;}
  int i=a,j=a+n-1;if(bk>=0){while(i<=j){if(cen[3*ix[i]+bk]<bs)i++;else{int t=ix[i];ix[i]=ix[j];ix[j--]=t;}}}
  int l=i-a;if(l<=0||l>=n)l=n/2;
  int c=nn;nn+=2;o->a=c;o->n=0;build(c,a,l);build(c+1,a+l,n-l);}
void setup(const float*p,const float*n,const float*c,const int*f,const int*m,int t,const float*h,int hh,const float*mt){
  P=p;N=n;C=c;F=f;M=m;nt=t;H=h;nh=hh;MT=mt;int q=t+hh;free(B);free(ix);free(cen);free(bb);
  B=malloc(sizeof(Node)*(2*q+4));ix=malloc(4*q);cen=malloc(12L*q);bb=malloc(24L*q);
  for(int i=0;i<q;i++){prim(i,bb+6L*i);ix[i]=i;for(int k=0;k<3;k++)cen[3L*i+k]=.5f*(bb[6L*i+k]+bb[6L*i+3+k]);}
  nn=1;build(0,0,q);}
typedef struct{float t,u,w;int id;}Hit;
static inline int hitbox(const Node*n,V o,V i,float tm,float*t){
  float a=(n->lo[0]-o.x)*i.x,b=(n->hi[0]-o.x)*i.x,c=(n->lo[1]-o.y)*i.y,d=(n->hi[1]-o.y)*i.y,e=(n->lo[2]-o.z)*i.z,f=(n->hi[2]-o.z)*i.z;
  float l=mx(mx(mn(a,b),mn(c,d)),mn(e,f)),h=mn(mn(mx(a,b),mx(c,d)),mx(e,f));*t=l;return h>=mx(l,0)&&l<tm;}
static inline int htri(int i,V o,V d,Hit*h){const float*a=P+3*F[3*i],*b=P+3*F[3*i+1],*c=P+3*F[3*i+2];V A=v(a[0],a[1],a[2]),e=sub(v(b[0],b[1],b[2]),A),f=sub(v(c[0],c[1],c[2]),A);
  V p=cross(d,f);float D=dot(e,p);if(fabsf(D)<1e-14f)return 0;float I=1/D;V s=sub(o,A);float u=dot(s,p)*I;if(u<0||u>1)return 0;V q=cross(s,e);float w=dot(d,q)*I;if(w<0||u+w>1)return 0;float t=dot(f,q)*I;
  if(t>1e-5f&&t<h->t){h->t=t;h->u=u;h->w=w;h->id=i;return 1;}return 0;}
static inline int hhair(int i,V o,V d,Hit*h){const float*g=H+11*(i-nt);V a=v(g[0],g[1],g[2]),e=sub(v(g[3],g[4],g[5]),a),w=sub(o,a);
  float b=dot(d,e),c=dot(e,e),D=dot(d,w),E=dot(e,w),den=c-b*b;float s=den>1e-14f?(E-b*D)/den:0;s=s<0?0:s>1?1:s;float t=s*b-D;if(t<2e-4f||t>=h->t)return 0;
  V q=sub(add(o,mul(d,t)),add(a,mul(e,s)));float r=g[6]+(g[7]-g[6])*s;if(dot(q,q)>r*r)return 0;h->t=t;h->u=s;h->id=i;return 1;}
static int trace(V o,V d,Hit*h){V i=v(1/d.x,1/d.y,1/d.z);int st[96],sp=0;float t;h->id=-1;st[sp++]=0;
  while(sp){Node*n=B+st[--sp];if(!hitbox(n,o,i,h->t,&t))continue;
    if(n->n){for(int k=0;k<n->n;k++){int q=ix[n->a+k];if(q<nt)htri(q,o,d,h);else hhair(q,o,d,h);}}
    else{float a,b;int x=hitbox(B+n->a,o,i,h->t,&a),y=hitbox(B+n->a+1,o,i,h->t,&b);if(x&&y){int s=a<b;st[sp++]=n->a+s;st[sp++]=n->a+1-s;}else if(x)st[sp++]=n->a;else if(y)st[sp++]=n->a+1;}}
  return h->id>=0;}
static float shadow(V o,V d,float mxt){V i=v(1/d.x,1/d.y,1/d.z);int st[96],sp=0;float t,T=1;st[sp++]=0;
  while(sp){Node*n=B+st[--sp];if(!hitbox(n,o,i,mxt,&t))continue;
    if(n->n){for(int k=0;k<n->n;k++){Hit h;h.t=mxt;int q=ix[n->a+k];if(q<nt){if(MT[5*M[q]+3]<=0&&htri(q,o,d,&h))return 0;}else if(hhair(q,o,d,&h)){T*=.72f;if(T<.02f)return 0;}}}
    else{st[sp++]=n->a;st[sp++]=n->a+1;}}
  return T;}
typedef struct{uint64_t s;}R;static inline float rn(R*r){r->s=r->s*6364136223846793005ULL+1442695040888963407ULL;uint32_t x=((r->s>>18)^r->s)>>27;int k=r->s>>59;x=(x>>k)|(x<<((-k)&31));return (x>>8)*(1/16777216.f);}
static void basis(V n,V*a,V*b){*a=nrm(cross(fabsf(n.z)<.9f?v(0,0,1):v(1,0,0),n));*b=cross(n,*a);}
static float hs(int x,int y,int z){uint32_t h=x*374761393u+y*668265263u+z*2147483647u;h=(h^(h>>13))*1274126177u;return ((h^(h>>16))&65535)/65535.f;}
static float noise(V p){int X=floorf(p.x),Y=floorf(p.y),Z=floorf(p.z);float a=p.x-X,b=p.y-Y,c=p.z-Z;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);float s=0;
  for(int i=0;i<8;i++)s+=hs(X+(i&1),Y+((i>>1)&1),Z+(i>>2))*((i&1)?a:1-a)*((i&2)?b:1-b)*((i&4)?c:1-c);return s;}
// luz: centro3 raio cor3 (discos esfericos)
static V hairf(V T,V L,V W,V c,float g){float sl=dot(T,L),so=dot(T,W),cl=sqrtf(mx(0,1-sl*sl)),co=sqrtf(mx(0,1-so*so));
  V lp=nrm(sub(L,mul(T,sl))),wp=nrm(sub(W,mul(T,so)));float cp=dot(lp,wp);
  float a=sl+so;float r=expf(-(a+.07f)*(a+.07f)/.018f)*.13f*g*(.6f+.4f*cp);      // brilho
  float tt=expf(-(a-.03f)*(a-.03f)/.05f)*expf((-cp-1)*4.f)*1.3f;                 // contraluz atravessa o fio
  float d=.30f*(.62f+.38f*cp);
  V k=v(sqrtf(c.x),sqrtf(c.y),sqrtf(c.z));V o=add(mul(c,d),had(k,mul(k,tt*.7f)));return mul(add(o,v(r,r,r)),cl);}
void render(float*img,int w,int h,int spp,const float*cam,const float*L,int nl,const float*sky,int depth,int seed){
  V o=v(cam[0],cam[1],cam[2]),f=nrm(sub(v(cam[3],cam[4],cam[5]),o)),r=nrm(cross(f,v(0,0,1))),u=cross(r,f);float s=cam[6],ap=cam[7],fd=cam[8]>0?cam[8]:1,fog=cam[9];
  #pragma omp parallel for schedule(dynamic,4)
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){R q={(uint64_t)(y*w+x)*7919u+seed*104729u+17};for(int i=0;i<4;i++)rn(&q);V sum=v(0,0,0);
    for(int k=0;k<spp;k++){float px=(x+rn(&q)-.5f*w)/h*2*s,py=-(y+rn(&q)-.5f*h)/h*2*s;V d=nrm(add(f,add(mul(r,px),mul(u,py))));V O=o;
      if(ap>0){float a=6.2831853f*rn(&q),e=ap*sqrtf(rn(&q));V foc=add(o,mul(d,fd/dot(d,f)));O=add(o,add(mul(r,e*cosf(a)),mul(u,e*sinf(a))));d=nrm(sub(foc,O));}
      V T=v(1,1,1),res=v(0,0,0);int sp_=0;
      for(int b=0;b<depth;b++){Hit g;g.t=1e9;if(!trace(O,d,&g)){V c=v(sky[0],sky[1],sky[2]);res=add(res,had(T,c));break;}
        if(b==0&&fog>0){float a=1-expf(-fog*g.t);res=add(res,mul(v(sky[3],sky[4],sky[5]),a));T=mul(T,1-a);}
        V p=add(O,mul(d,g.t)),W=mul(d,-1);
        if(g.id>=nt){const float*z=H+11*(g.id-nt);V t=nrm(sub(v(z[3],z[4],z[5]),v(z[0],z[1],z[2]))),c=v(z[8],z[9],z[10]);
          for(int i=0;i<nl;i++){const float*l=L+7*i;float zz=1-2*rn(&q),a=6.2831853f*rn(&q),e=sqrtf(1-zz*zz);V lp=v(l[0]+l[3]*e*cosf(a),l[1]+l[3]*e*sinf(a),l[2]+l[3]*zz),D=sub(lp,p);float d2=dot(D,D);D=mul(D,1/sqrtf(d2));
            float sh=shadow(add(p,mul(D,6e-4f)),D,sqrtf(d2));if(sh>0){V e2=hairf(t,D,W,c,z[6]>.00019f&&z[6]<.00025f?0:mn(1,.22f+5*(c.x+c.y+c.z)*.33f));res=add(res,had(T,mul(had(e2,v(l[4],l[5],l[6])),sh/d2)));}}
          float zz=1-2*rn(&q),a=6.2831853f*rn(&q),e=sqrtf(1-zz*zz);V D=v(e*cosf(a),e*sinf(a),zz);T=mul(had(T,hairf(t,D,W,c,z[6]>.00019f&&z[6]<.00025f?0:mn(1,.22f+5*(c.x+c.y+c.z)*.33f))),12.566f*.55f);O=add(p,mul(D,8e-4f));d=D;sp_=0;}
        else{const int*q3=F+3*g.id;const float*m=MT+5*M[g.id];float a=1-g.u-g.w;
          #define IP(A) v(A[3*q3[0]]*a+A[3*q3[1]]*g.u+A[3*q3[2]]*g.w,A[3*q3[0]+1]*a+A[3*q3[1]+1]*g.u+A[3*q3[2]+1]*g.w,A[3*q3[0]+2]*a+A[3*q3[1]+2]*g.u+A[3*q3[2]+2]*g.w)
          V n=nrm(IP(N)),c=IP(C);if(dot(n,W)<0)n=mul(n,-1);float ro=m[0],f0=m[1],me=m[2];
          if(m[3]>0){float e=mx(c.x,mx(c.y,c.z));if(b>0&&!sp_)break;if(b>0&&e>4)c=mul(c,4/e);res=add(res,had(T,mul(c,m[3])));break;}
          if(TX){float u=UV[2*q3[0]]*a+UV[2*q3[1]]*g.u+UV[2*q3[2]]*g.w,vv=UV[2*q3[0]+1]*a+UV[2*q3[1]+1]*g.u+UV[2*q3[2]+1]*g.w;if(u>=0){u=u*tw-.5f;vv=vv*th-.5f;int x0=u<0?0:u>tw-2?tw-2:(int)u,y0=vv<0?0:vv>th-2?th-2:(int)vv;float fx=u-x0,fy=vv-y0;V s=v(0,0,0);
            for(int z=0;z<4;z++){const unsigned char*t=TX+3*((y0+(z>>1))*tw+x0+(z&1));float w=((z&1)?fx:1-fx)*((z>>1)?fy:1-fy);s=add(s,mul(v(t[0]*t[0],t[1]*t[1],t[2]*t[2]),w/65025.f));}c=had(c,s);}}
          if(m[4]==1){float z=noise(mul(p,2.3f))*.65f+noise(mul(p,7.1f))*.35f;float wet=mn(1,mx(0,(z-.40f)*6));ro=.34f*(1-wet)+.035f;f0=.045f;c=mul(c,1-.45f*wet);
            float e=.03f*(1-wet)+.004f;n=nrm(add(n,v(e*(noise(mul(p,90))-.5f),e*(noise(add(mul(p,90),v(9,9,9)))-.5f),0)));}
          if(m[4]==2){V z=mul(p,650);n=nrm(add(n,mul(v(noise(z)-.5f,noise(add(z,v(5,1,7)))-.5f,noise(add(z,v(2,8,3)))-.5f),.55f)));}
          if(m[4]==4){V z=mul(p,170),y=mul(p,520);float A1=noise(z),B1=noise(y);n=nrm(add(n,add(mul(v(A1-.5f,noise(add(z,v(5,1,7)))-.5f,noise(add(z,v(2,8,3)))-.5f),.42f),mul(v(B1-.5f,noise(add(y,v(5,1,7)))-.5f,noise(add(y,v(2,8,3)))-.5f),.5f))));ro=.27f+.4f*A1;c=mul(c,.80f+.75f*B1*A1);}
          if(m[4]==3){V z=mul(p,420);n=nrm(add(n,mul(v(noise(z)-.5f,noise(add(z,v(5,1,7)))-.5f,noise(add(z,v(2,8,3)))-.5f),.28f)));}
          V F0=add(mul(v(f0,f0,f0),1-me),mul(c,me)),dc=mul(c,(1-me)/3.14159f);float al=mx(ro*ro,1e-3f),a2=al*al,nv=mx(dot(n,W),1e-3f);
          for(int i=0;i<nl;i++){const float*l=L+7*i;float zz=1-2*rn(&q),an=6.2831853f*rn(&q),e=sqrtf(1-zz*zz);V lp=v(l[0]+l[3]*e*cosf(an),l[1]+l[3]*e*sinf(an),l[2]+l[3]*zz),D=sub(lp,p);float d2=dot(D,D);D=mul(D,1/sqrtf(d2));float nl_=dot(n,D);
            float wr=(m[4]==2)?(nl_+.25f)/1.5625f:nl_;if(wr<=0)continue;float sh=shadow(add(p,mul(n,2e-4f)),D,sqrtf(d2)-1e-3f);if(sh<=0)continue;V hv=nrm(add(D,W));float nh_=mx(0,dot(n,hv)),dd=nh_*nh_*(a2-1)+1,Dg=a2/(3.14159f*dd*dd+1e-9f);nl_=mx(nl_,0);
            float k=al*.5f,G=1/((nv*(1-k)+k)*(nl_*(1-k)+k)*4),fr=powf(1-mx(0,dot(hv,W)),5);V S=mul(add(F0,mul(sub(v(1,1,1),F0),fr)),mn(Dg*G,60)*nl_);
            res=add(res,had(T,mul(had(add(mul(dc,wr),S),v(l[4],l[5],l[6])),sh/d2)));}
          float fr=f0+(1-f0)*powf(1-nv,5),ps=me>0.5f?1:mn(.9f,mx(fr,.05f));V A_,B_;basis(n,&A_,&B_);float r1=rn(&q),r2=6.2831853f*rn(&q);
          if(rn(&q)<ps){float ct=sqrtf((1-r1)/(1+(a2-1)*r1)),st=sqrtf(1-ct*ct);V hv=add(add(mul(A_,st*cosf(r2)),mul(B_,st*sinf(r2))),mul(n,ct));d=sub(mul(hv,2*dot(hv,W)),W);if(dot(d,n)<=0)break;sp_=ro<.4f;T=me>.5f?had(T,c):mul(T,fr/ps);}
          else{sp_=0;float e=sqrtf(r1);d=add(add(mul(A_,e*cosf(r2)),mul(B_,e*sinf(r2))),mul(n,sqrtf(1-r1)));T=mul(had(T,mul(c,1-me)),(1-fr)/(1-ps));}
          O=add(p,mul(n,2e-4f));}
        if(b>1){float pc=mn(.95f,mx(T.x,mx(T.y,T.z)));if(rn(&q)>pc)break;T=mul(T,1/pc);}}
      float m=mx(res.x,mx(res.y,res.z));{uint32_t bi;memcpy(&bi,&m,4);if((bi>>23&255)==255)continue;}if(m>12)res=mul(res,12/m);if(m<1e6f)sum=add(sum,res);}
    float*z=img+3*(y*w+x);z[0]=sum.x/spp;z[1]=sum.y/spp;z[2]=sum.z/spp;}}
