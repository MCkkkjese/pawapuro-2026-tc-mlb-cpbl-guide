#include <math.h>
#include <string.h>
// tris: n*9 floats; cam: pos[3], R[9] rows right,up,fwd ; f px; out id(int) z(float)
void ras2(const float*T,int n,const unsigned char*skip,const float*c,const float*R,float f,int W,int H,int cull,int*id,float*zb){
 for(int i=0;i<W*H;i++){id[i]=-1;zb[i]=1e9f;}
 for(int t=0;t<n;t++){ if(skip&&skip[t]==1)continue; if(skip&&skip[t]==2){const float*a=T+t*9;float e[3],g[3],d[3];for(int j=0;j<3;j++){e[j]=a[3+j]-a[j];g[j]=a[6+j]-a[j];d[j]=c[j]-a[j];} if(d[0]*(e[1]*g[2]-e[2]*g[1])+d[1]*(e[2]*g[0]-e[0]*g[2])+d[2]*(e[0]*g[1]-e[1]*g[0])<=0)continue;} float p[4][3],q[3][3];
  for(int k=0;k<3;k++){float d[3]={T[t*9+k*3]-c[0],T[t*9+k*3+1]-c[1],T[t*9+k*3+2]-c[2]};
   for(int a=0;a<3;a++)q[k][a]=R[a*3]*d[0]+R[a*3+1]*d[1]+R[a*3+2]*d[2];}
  const float N=0.1f;int m=0;
  for(int k=0;k<3;k++){float*a=q[k],*b=q[(k+1)%3];int ia=a[2]>N,ib=b[2]>N;
   if(ia){memcpy(p[m++],a,12);} if(ia!=ib){float s=(N-a[2])/(b[2]-a[2]);for(int j=0;j<3;j++)p[m][j]=a[j]+s*(b[j]-a[j]);m++;}}
  if(m<3)continue; float x[4],y[4],w[4];for(int k=0;k<m;k++){w[k]=1/p[k][2];x[k]=W*.5f+f*p[k][0]*w[k];y[k]=H*.5f-f*p[k][1]*w[k];}
  for(int k=1;k+1<m;k++){float A=(x[k]-x[0])*(y[k+1]-y[0])-(x[k+1]-x[0])*(y[k]-y[0]);
   if(A==0||(cull>0&&A>0)||(cull<0&&A<0))continue;
   float mx=fminf(x[0],fminf(x[k],x[k+1])),Mx=fmaxf(x[0],fmaxf(x[k],x[k+1])),my=fminf(y[0],fminf(y[k],y[k+1])),My=fmaxf(y[0],fmaxf(y[k],y[k+1]));
   if(Mx<0||My<0||mx>W||my>H)continue;int x0=mx<0?0:(int)mx,x1=Mx>=W?W-1:(int)Mx,y0=my<0?0:(int)my,y1=My>=H?H-1:(int)My;
   for(int Y=y0;Y<=y1;Y++)for(int X=x0;X<=x1;X++){float u=X+.5f,v=Y+.5f;
    float b1=((u-x[0])*(y[k+1]-y[0])-(x[k+1]-x[0])*(v-y[0]))/A,b2=((x[k]-x[0])*(v-y[0])-(u-x[0])*(y[k]-y[0]))/A,b0=1-b1-b2;
    if(b0<0||b1<0||b2<0)continue;float z=1/(b0*w[0]+b1*w[k]+b2*w[k+1]);if(z<zb[Y*W+X]){zb[Y*W+X]=z;id[Y*W+X]=t;}}}}
}
