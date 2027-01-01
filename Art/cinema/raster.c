// Animatic: z-buffer, atraso de luz (primeiro o que se ve, depois a luz de cada ponto) e pele por osso. Metros, eixos do GLB: x, altura, z.
#include <math.h>
#include <stdlib.h>
typedef unsigned char u8;
void pele(int n,const float*V,const int*J,const float*W,const float*M,float*o){
  #pragma omp parallel for
  for(int i=0;i<n;i++){float m[12]={0};for(int k=0;k<4;k++){float w=W[i*4+k];if(w<=0)continue;const float*q=M+16*J[i*4+k];for(int a=0;a<12;a++)m[a]+=w*q[a];}
    const float*v=V+i*3;for(int a=0;a<3;a++)o[i*3+a]=m[a*4]*v[0]+m[a*4+1]*v[1]+m[a*4+2]*v[2]+m[a*4+3];}
}
// cam: origem, direita, cima, frente, foco em pixels. G: por ponto z, normal(3), cor(3), brilho
void desenha(int nt,const int*F,const float*V,const float*C,const float*U,const u8*T,int tw,int th,float brilho,const float*cam,int W,int H,float*Z,float*G){
  const float*o=cam,*r=cam+3,*u=cam+6,*f=cam+9;float k=cam[12];
  for(int t=0;t<nt;t++){
    float p[4][8];int n=0;float q[3][8];const float*w[3];
    for(int a=0;a<3;a++){int i=F[t*3+a];w[a]=V+i*3;float d[3]={w[a][0]-o[0],w[a][1]-o[1],w[a][2]-o[2]};
      q[a][0]=d[0]*r[0]+d[1]*r[1]+d[2]*r[2];q[a][1]=d[0]*u[0]+d[1]*u[1]+d[2]*u[2];q[a][2]=d[0]*f[0]+d[1]*f[1]+d[2]*f[2];
      for(int c=0;c<3;c++)q[a][3+c]=C?C[i*3+c]:.5f;q[a][6]=U?U[i*2]:0;q[a][7]=U?U[i*2+1]:0;}
    for(int a=0;a<3;a++){float*A=q[a],*B=q[(a+1)%3];int ia=A[2]>.04f,ib=B[2]>.04f;if(ia){for(int c=0;c<8;c++)p[n][c]=A[c];n++;}
      if(ia!=ib){float s=(.04f-A[2])/(B[2]-A[2]);for(int c=0;c<8;c++)p[n][c]=A[c]+(B[c]-A[c])*s;n++;}}
    if(n<3)continue;
    float e1[3],e2[3],N[3];for(int c=0;c<3;c++){e1[c]=w[1][c]-w[0][c];e2[c]=w[2][c]-w[0][c];}
    N[0]=e1[1]*e2[2]-e1[2]*e2[1];N[1]=e1[2]*e2[0]-e1[0]*e2[2];N[2]=e1[0]*e2[1]-e1[1]*e2[0];float l=sqrtf(N[0]*N[0]+N[1]*N[1]+N[2]*N[2]);if(l<1e-14f)continue;
    float lado=0;for(int c=0;c<3;c++){N[c]/=l;lado+=N[c]*(o[c]-w[0][c]);}if(lado<0)for(int c=0;c<3;c++)N[c]=-N[c];
    for(int h=1;h+1<n;h++){float*A=p[0],*B=p[h],*D=p[h+1],x[3],y[3],i[3];float*Q[3]={A,B,D};
      for(int a=0;a<3;a++){i[a]=1/Q[a][2];x[a]=W*.5f+Q[a][0]*i[a]*k;y[a]=H*.5f-Q[a][1]*i[a]*k;}
      float ar=(x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0]);if(fabsf(ar)<1e-6f)continue;ar=1/ar;
      int x0=floorf(fminf(x[0],fminf(x[1],x[2]))),x1=ceilf(fmaxf(x[0],fmaxf(x[1],x[2]))),y0=floorf(fminf(y[0],fminf(y[1],y[2]))),y1=ceilf(fmaxf(y[0],fmaxf(y[1],y[2])));
      if(x0<0)x0=0;if(y0<0)y0=0;if(x1>W)x1=W;if(y1>H)y1=H;
      for(int Y=y0;Y<y1;Y++)for(int X=x0;X<x1;X++){float a=X+.5f,b=Y+.5f,b1=((a-x[0])*(y[2]-y[0])-(x[2]-x[0])*(b-y[0]))*ar,b2=((x[1]-x[0])*(b-y[0])-(a-x[0])*(y[1]-y[0]))*ar,b0=1-b1-b2;
        if(b0<0||b1<0||b2<0)continue;float iz=b0*i[0]+b1*i[1]+b2*i[2];int s=Y*W+X;if(iz<=Z[s])continue;b0*=i[0]/iz;b1*=i[1]/iz;b2*=i[2]/iz;float cor[3];
        for(int c=0;c<3;c++)cor[c]=b0*A[3+c]+b1*B[3+c]+b2*D[3+c];
        if(T){float uu=b0*A[6]+b1*B[6]+b2*D[6],vv=b0*A[7]+b1*B[7]+b2*D[7];int tx=(int)((uu-floorf(uu))*tw)%tw,ty=(int)((vv-floorf(vv))*th)%th;const u8*c=T+(ty*tw+tx)*3;for(int d=0;d<3;d++){float g=c[d]/255.f;cor[d]=C?cor[d]*g*g:g*g;}}
        Z[s]=iz;float*g=G+s*7;g[0]=N[0];g[1]=N[1];g[2]=N[2];g[3]=cor[0];g[4]=cor[1];g[5]=cor[2];g[6]=brilho;}}
  }
}
// L: x,y,z, r,g,b, alcance. S: sombra de contato x,y,z,raio. ceu(3) neblina(cor 3, densidade)
void luz(const float*cam,int W,int H,const float*Z,const float*G,int nl,const float*L,int ns,const float*S,const float*amb,const float*nev,float*o){
  const float*c=cam,*r=cam+3,*u=cam+6,*f=cam+9;float k=cam[12];
  #pragma omp parallel for
  for(int Y=0;Y<H;Y++)for(int X=0;X<W;X++){int s=Y*W+X;float*q=o+s*3;if(Z[s]<=0){for(int d=0;d<3;d++)q[d]=nev[d];continue;}
    float z=1/Z[s],a=(X+.5f-W*.5f)*z/k,b=(H*.5f-Y-.5f)*z/k,p[3];for(int d=0;d<3;d++)p[d]=c[d]+r[d]*a+u[d]*b+f[d]*z;const float*g=G+s*7;float e[3];
    for(int d=0;d<3;d++)e[d]=amb[d]*(.65f+.35f*g[1]);
    for(int i=0;i<nl;i++){const float*l=L+i*7;float v[3]={l[0]-p[0],l[1]-p[1],l[2]-p[2]},d2=v[0]*v[0]+v[1]*v[1]+v[2]*v[2],m=1/sqrtf(d2+1e-6f),n=(g[0]*v[0]+g[1]*v[1]+g[2]*v[2])*m*.8f+.2f;if(n<=0)continue;float w=n/(1+d2/(l[6]*l[6]));w*=w>0;for(int d=0;d<3;d++)e[d]+=l[3+d]*w;}
    if(g[1]>.7f)for(int i=0;i<ns;i++){const float*l=S+i*4;float dy=p[1]-l[1];if(dy>.12f||dy<-.35f)continue;float d2=((p[0]-l[0])*(p[0]-l[0])+(p[2]-l[2])*(p[2]-l[2]))/(l[3]*l[3]);if(d2<1){float w=1-.65f*(1-d2)*(1-d2);for(int d=0;d<3;d++)e[d]*=w;}}
    float h=1-expf(-z*nev[3]);for(int d=0;d<3;d++)q[d]=(g[3+d]*(g[6]>0?g[6]:e[d]))*(1-h)+nev[d]*h;}
}
