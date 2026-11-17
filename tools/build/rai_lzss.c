/* Okumura LZSS (lzss.c, 1989) as used by Artdink RAIC blocks:
   N=4096 F=18 THRESHOLD=2, ring prefilled with `fill` (0x00 for RAIC), r=N-F,
   flag byte LSB-first (1=literal), match = lo | (hi&0xF0)<<4, len=(hi&0x0F)+3.
   Encoder is Okumura's binary-tree matcher, unchanged apart from the fill byte. */
#include <stdlib.h>
#include <string.h>
#define N 4096
#define F 18
#define THRESHOLD 2
#define NIL N
typedef struct { unsigned char tb[N+F-1]; int mpos, mlen, lson[N+1], rson[N+257], dad[N+1]; } St;
static void ins(St*s,int r){
  int i,p,cmp=1; unsigned char*key=&s->tb[r];
  p=N+1+key[0]; s->rson[r]=s->lson[r]=NIL; s->mlen=0;
  for(;;){
    if(cmp>=0){ if(s->rson[p]!=NIL)p=s->rson[p]; else {s->rson[p]=r;s->dad[r]=p;return;} }
    else      { if(s->lson[p]!=NIL)p=s->lson[p]; else {s->lson[p]=r;s->dad[r]=p;return;} }
    for(i=1;i<F;i++) if((cmp=key[i]-s->tb[p+i])!=0) break;
    if(i>s->mlen){ s->mpos=p; if((s->mlen=i)>=F) break; }
  }
  s->dad[r]=s->dad[p]; s->lson[r]=s->lson[p]; s->rson[r]=s->rson[p];
  s->dad[s->lson[p]]=r; s->dad[s->rson[p]]=r;
  if(s->rson[s->dad[p]]==p) s->rson[s->dad[p]]=r; else s->lson[s->dad[p]]=r;
  s->dad[p]=NIL;
}
static void del(St*s,int p){
  int q;
  if(s->dad[p]==NIL) return;
  if(s->rson[p]==NIL) q=s->lson[p];
  else if(s->lson[p]==NIL) q=s->rson[p];
  else { q=s->lson[p];
    if(s->rson[q]!=NIL){ do{q=s->rson[q];}while(s->rson[q]!=NIL);
      s->rson[s->dad[q]]=s->lson[q]; s->dad[s->lson[q]]=s->dad[q];
      s->lson[q]=s->lson[p]; s->dad[s->lson[p]]=q; }
    s->rson[q]=s->rson[p]; s->dad[s->rson[p]]=q; }
  s->dad[q]=s->dad[p];
  if(s->rson[s->dad[p]]==p) s->rson[s->dad[p]]=q; else s->lson[s->dad[p]]=q;
  s->dad[p]=NIL;
}
/* returns compressed length; out must hold n*9/8+16 bytes */
long lzss_encode(const unsigned char*in,long n,unsigned char*out,int fill){
  St*s=calloc(1,sizeof(St)); long ip=0,op=0; int i,c,len,r,sp,lml,mask; unsigned char cb[17]; int cbp;
  if(!s) return -1;
  for(i=N+1;i<=N+256;i++) s->rson[i]=NIL; for(i=0;i<N;i++) s->dad[i]=NIL;
  cb[0]=0; cbp=mask=1; sp=0; r=N-F;
  for(i=sp;i<r;i++) s->tb[i]=(unsigned char)fill;
  for(len=0;len<F && ip<n;len++) s->tb[r+len]=in[ip++];
  if(len==0){ free(s); return 0; }
  for(i=1;i<=F;i++) ins(s,r-i);
  ins(s,r);
  do{
    if(s->mlen>len) s->mlen=len;
    if(s->mlen<=THRESHOLD){ s->mlen=1; cb[0]|=mask; cb[cbp++]=s->tb[r]; }
    else { cb[cbp++]=(unsigned char)s->mpos; cb[cbp++]=(unsigned char)(((s->mpos>>4)&0xf0)|(s->mlen-(THRESHOLD+1))); }
    if((mask=(mask<<1)&0xff)==0){ memcpy(out+op,cb,cbp); op+=cbp; cb[0]=0; cbp=mask=1; }
    lml=s->mlen;
    for(i=0;i<lml && ip<n;i++){ c=in[ip++];
      del(s,sp); s->tb[sp]=(unsigned char)c; if(sp<F-1) s->tb[sp+N]=(unsigned char)c;
      sp=(sp+1)&(N-1); r=(r+1)&(N-1); ins(s,r); }
    while(i++<lml){ del(s,sp); sp=(sp+1)&(N-1); r=(r+1)&(N-1); if(--len) ins(s,r); }
  }while(len>0);
  if(cbp>1){ memcpy(out+op,cb,cbp); op+=cbp; }
  free(s); return op;
}
/* returns bytes of input consumed, or -1 on overrun; writes exactly usize bytes */
long lzss_decode(const unsigned char*in,long inlen,unsigned char*out,long usize,int fill){
  unsigned char ring[N]; int r=N-F; unsigned flags=0; long i=0,o=0; int k;
  memset(ring,fill,N);
  while(o<usize){
    flags>>=1;
    if(!(flags&0x100)){ if(i>=inlen) return -1; flags=in[i++]|0xff00; }
    if(flags&1){ if(i>=inlen) return -1; unsigned char c=in[i++]; out[o++]=c; ring[r]=c; r=(r+1)&(N-1); }
    else { if(i+1>=inlen) return -1; int lo=in[i],hi=in[i+1]; i+=2; int pos=lo|((hi&0xf0)<<4), ln=(hi&0x0f)+3;
      for(k=0;k<ln && o<usize;k++){ unsigned char c=ring[(pos+k)&(N-1)]; out[o++]=c; ring[r]=c; r=(r+1)&(N-1);} }
  }
  return i;
}
/* XOR helper */
void xor72(unsigned char*b,long n){ for(long i=0;i<n;i++) b[i]^=0x72; }
