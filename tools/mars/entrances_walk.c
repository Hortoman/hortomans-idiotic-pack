// walks the whole of Mars: components of covered floors, and where they meet the open surface
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#define W 8192
#define H 4096
typedef uint32_t u;
static u *first; static uint8_t *Y,*C; static u *par; static u n;
static u find(u a){while(par[a]!=a){par[a]=par[par[a]];a=par[a];}return a;}
static void join(u a,u b){a=find(a);b=find(b);if(a!=b){if(a<b)par[b]=a;else par[a]=b;}}
int main(int c,char**v){int up=atoi(v[1]); first=malloc(4ul*(W*(u)H+1)); 
 // pass 1: counts
 uint8_t *cnt=malloc(W*(size_t)H); uint8_t **raw=malloc(256*sizeof*raw); size_t tot=0; uint8_t**pp=malloc(256*sizeof*pp);
 u *off=malloc(4ul*W*H);
 for(int cz=0;cz<256;cz++){char f[64];sprintf(f,getenv("FL")?"%s/fl_%d.bin":"%s/fl_%d.bin",getenv("FL")?getenv("FL"):"/tmp",cz);FILE*F=fopen(f,"rb");if(!F){fprintf(stderr,"no %s\n",f);return 1;}fseek(F,0,SEEK_END);long s=ftell(F);rewind(F);raw[cz]=malloc(s);fread(raw[cz],1,s,F);fclose(F);u o=0;
  for(int cx=0;cx<512;cx++)for(int z=0;z<16;z++)for(int x=0;x<16;x++){size_t k=((size_t)cz*16+z)*W+cx*16+x;cnt[k]=raw[cz][o];off[k]=o+1;o+=1+2*raw[cz][o];tot+=cnt[k];}}
 Y=malloc(tot);C=malloc(tot);par=malloc(4*tot);n=0;
 for(size_t k=0;k<(size_t)W*H;k++){first[k]=n;uint8_t*r=raw[k/W/16]+off[k];for(int i=0;i<cnt[k];i++){Y[n]=r[2*i];C[n]=r[2*i+1];par[n]=n;n++;}}first[(size_t)W*H]=n;
 fprintf(stderr,"%u floors\n",n);
 for(size_t z=0;z<H;z++)for(size_t x=0;x<W;x++){size_t k=z*W+x,q[2]={z*W+(x+1)%W,k+W};for(int e=0;e<2;e++){if(e&&z==H-1)continue;for(u a=first[k];a<first[k+1];a++)for(u b=first[q[e]];b<first[q[e]+1];b++)if(C[a]==C[b]&&abs(Y[a]-Y[b])<=up)join(a,b);}}
 u*sz=calloc(n,4);for(u i=0;i<n;i++)sz[find(i)]++; u big=0;for(u i=0;i<n;i++)if(!C[i]&&sz[i]>sz[big])big=i; fprintf(stderr,"surface %u\n",sz[big]);
 // open pockets that the surface does not reach (the rubble under a hole in a roof) belong to the caves
 uint8_t*pk=calloc(n,1);for(u i=0;i<n;i++)if(!C[i]&&sz[find(i)]<20000)pk[i]=1;for(u i=0;i<n;i++)if(pk[i])C[i]=1;
 for(size_t z=0;z<H;z++)for(size_t x=0;x<W;x++){size_t k=z*W+x,q[2]={z*W+(x+1)%W,k+W};for(int e=0;e<2;e++){if(e&&z==H-1)continue;for(u a=first[k];a<first[k+1];a++)for(u b=first[q[e]];b<first[q[e]+1];b++)if(C[a]&&C[b]&&abs(Y[a]-Y[b])<=up)join(a,b);}}
 memset(sz,0,4ul*n);for(u i=0;i<n;i++)sz[find(i)]++;
 // doors: covered floor beside an open one that belongs to a surface of at least 20000
 FILE*D=fopen("/tmp/doors.bin","wb"),*S=fopen("/tmp/comps.bin","wb"); u nd=0;
 for(size_t z=0;z<H;z++)for(size_t x=0;x<W;x++){size_t k=z*W+x,q[4]={z*W+(x+1)%W,z*W+(x+W-1)%W,z<H-1?k+W:k,z?k-W:k};for(u a=first[k];a<first[k+1];a++)if(C[a]){int hit=0;for(int e=0;e<4&&!hit;e++)for(u b=first[q[e]];b<first[q[e]+1];b++)if(!C[b]&&abs(Y[a]-Y[b])<=up&&sz[find(b)]>=20000){hit=1;break;}if(hit){u r[4]={find(a),x,z,Y[a]};fwrite(r,4,4,D);nd++;}}}
 // for every covered component: size, lowest floor, highest, bounding numbers, and how many of its cells lie in the underworld's storey (y<=40)
 u*lo=malloc(4ul*n),*low=calloc(n,4);uint8_t*mn=malloc(n),*mx=calloc(n,1);memset(mn,255,n);for(u i=0;i<n;i++){u r=find(i);if(Y[i]<mn[r])mn[r]=Y[i];if(Y[i]>mx[r])mx[r]=Y[i];if(Y[i]<=40)low[r]++;}
 for(u i=0;i<n;i++)if(C[i]&&par[i]==i&&sz[i]>=8){u r[5]={i,sz[i],mn[i],mx[i],low[i]};fwrite(r,4,5,S);}
 fprintf(stderr,"%u door cells\n",nd);return 0;}
