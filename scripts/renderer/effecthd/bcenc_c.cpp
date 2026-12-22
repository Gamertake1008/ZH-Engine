// Same encoder as bcenc.py, one block at a time. cl /O2 /LD bcenc_c.cpp ; loaded by bcenc_fast.py.
#include <cmath>
#include <cstdint>
#include <cstring>
#include <cfloat>
#define API extern "C" __declspec(dllexport)
static int q(float v){ int i=(int)std::nearbyint(v); return i<0?0:i>255?255:i; }
static int to565(const float*c){ return ((q(c[0])*31+127)/255<<11)|((q(c[1])*63+127)/255<<5)|((q(c[2])*31+127)/255); }
static void from565(int v,float*p){ int r=v>>11&31,g=v>>5&63,b=v&31; p[0]=float(r<<3|r>>2); p[1]=float(g<<2|g>>4); p[2]=float(b<<3|b>>2); }
static void order(int&a,int&b,bool three){
	if(three?a>b:a<b){int t=a;a=b;b=t;}
	if(!three&&a==b){ if(b>0) b--; else a=1; } }
struct Best{int c0,c1;int idx[16];float err;};
static void tryPair(const float px[16][3],const bool*tr,bool three,int c0,int c1,Best&best){
	order(c0,c1,three); float p[4][3]; from565(c0,p[0]); from565(c1,p[1]);
	for(int c=0;c<3;c++){ if(three){p[2][c]=(p[0][c]+p[1][c])/2;p[3][c]=0;} else {p[2][c]=(2*p[0][c]+p[1][c])/3;p[3][c]=(p[0][c]+2*p[1][c])/3;} }
	Best n; n.c0=c0;n.c1=c1;n.err=0;
	for(int i=0;i<16;i++){ if(tr[i]){n.idx[i]=3;continue;}
		float bd=FLT_MAX;int bi=0; for(int k=0;k<(three?3:4);k++){ float d=0; for(int c=0;c<3;c++){float e=px[i][c]-p[k][c];d+=e*e;} if(d<bd){bd=d;bi=k;} }
		n.idx[i]=bi;n.err+=bd; }
	if(n.err<best.err) best=n; }
static void color(const uint8_t*b,bool useAlpha,uint8_t*out){
	float px[16][3]; bool tr[16]; bool three=false; int cnt=0; float mean[3]={0,0,0};
	for(int i=0;i<16;i++){ tr[i]=useAlpha&&b[i*4+3]<128; three|=tr[i]; for(int c=0;c<3;c++) px[i][c]=b[i*4+c]; if(!tr[i]){cnt++;for(int c=0;c<3;c++)mean[c]+=px[i][c];} }
	for(int c=0;c<3;c++) mean[c]/=(cnt?cnt:1);
	float cov[3][3]={}; for(int i=0;i<16;i++) if(!tr[i]) for(int a=0;a<3;a++) for(int c=0;c<3;c++) cov[a][c]+=(px[i][a]-mean[a])*(px[i][c]-mean[c]);
	float v[3]={1,1,1}; for(int k=0;k<8;k++){ float w[3]; for(int a=0;a<3;a++) w[a]=cov[a][0]*v[0]+cov[a][1]*v[1]+cov[a][2]*v[2]; float l=sqrtf(w[0]*w[0]+w[1]*w[1]+w[2]*w[2]); if(l<1e-9f)l=1e-9f; for(int a=0;a<3;a++) v[a]=w[a]/l; }
	Best best; memset(&best,0,sizeof best); best.err=FLT_MAX;
	if(!cnt){ best.c0=best.c1=0; for(int i=0;i<16;i++)best.idx[i]=3; }
	else {
		int lo=-1,hi=-1; float tl=0,th=0,mn[3]={1e9f,1e9f,1e9f},mx[3]={-1e9f,-1e9f,-1e9f};
		for(int i=0;i<16;i++) if(!tr[i]){ float t=0; for(int c=0;c<3;c++){t+=(px[i][c]-mean[c])*v[c]; if(px[i][c]<mn[c])mn[c]=px[i][c]; if(px[i][c]>mx[c])mx[c]=px[i][c];} if(lo<0||t<tl){tl=t;lo=i;} if(hi<0||t>th){th=t;hi=i;} }
		tryPair(px,tr,three,to565(px[hi]),to565(px[lo]),best);
		float h2[3],l2[3]; for(int c=0;c<3;c++){h2[c]=v[c]>=0?mx[c]:mn[c];l2[c]=v[c]>=0?mn[c]:mx[c];}
		tryPair(px,tr,three,to565(h2),to565(l2),best);
		static const float w4[4]={1,0,2/3.f,1/3.f},w3[4]={1,0,.5f,0};
		for(int r=0;r<8;r++){ float aa=0,bb=0,ab=0,ax[3]={},bx[3]={};
			for(int i=0;i<16;i++) if(!tr[i]){ float a=(three?w3:w4)[best.idx[i]],d=1-a; aa+=a*a;bb+=d*d;ab+=a*d; for(int c=0;c<3;c++){ax[c]+=a*px[i][c];bx[c]+=d*px[i][c];} }
			float det=aa*bb-ab*ab; if(fabsf(det)<=1e-6f) break; float e0[3],e1[3]; for(int c=0;c<3;c++){e0[c]=(ax[c]*bb-bx[c]*ab)/det;e1[c]=(bx[c]*aa-ax[c]*ab)/det;}
			float old=best.err; tryPair(px,tr,three,to565(e0),to565(e1),best); if(!(best.err<old)) break; }
	}
	uint32_t bits=0; for(int i=0;i<16;i++) bits|=(uint32_t)best.idx[i]<<(2*i);
	out[0]=best.c0&255;out[1]=best.c0>>8;out[2]=best.c1&255;out[3]=best.c1>>8; memcpy(out+4,&bits,4); }
static void alpha(const uint8_t*b,uint8_t*out){
	int a0=0,a1=255; for(int i=0;i<16;i++){int a=b[i*4+3]; if(a>a0)a0=a; if(a<a1)a1=a;}
	if(a0==a1){ if(a0<255) a0++; else a1=254; }
	float p[8]={(float)a0,(float)a1}; for(int i=1;i<7;i++) p[i+1]=((7-i)*a0+i*a1)/7.f;
	uint64_t bits=0; for(int i=0;i<16;i++){ float bd=1e9f;int bi=0; for(int k=0;k<8;k++){float d=fabsf(b[i*4+3]-p[k]); if(d<bd){bd=d;bi=k;}} bits|=(uint64_t)bi<<(3*i); }
	out[0]=(uint8_t)a0;out[1]=(uint8_t)a1; for(int i=0;i<6;i++) out[2+i]=(uint8_t)(bits>>(8*i)); }
API void encode_dxt(const uint8_t*img,int w,int h,int fmt,uint8_t*out){ // fmt 1, 3, 5
	for(int y=0;y<h;y+=4) for(int x=0;x<w;x+=4){ uint8_t b[64]; for(int r=0;r<4;r++) memcpy(b+16*r,img+4*((y+r)*(size_t)w+x),16);
		if(fmt==1){color(b,true,out);out+=8;continue;}
		if(fmt==5) alpha(b,out); else for(int i=0;i<8;i++){ int lo=(int)std::nearbyint(b[8*i+3]/17.f),hi=(int)std::nearbyint(b[8*i+7]/17.f); out[i]=(uint8_t)(lo|hi<<4); }
		color(b,false,out+8); out+=16; } }
// PNG row filters back to plain bytes, in place: src has h rows of 1+stride bytes, dst h*stride.
API int png_unfilter(const uint8_t*src,uint8_t*dst,int h,int stride,int bpp){
	for(int y=0;y<h;y++,src+=stride+1){ const uint8_t*s=src+1;uint8_t*d=dst+(size_t)y*stride;const uint8_t*u=y?d-stride:nullptr; int f=src[0]; if(f>4) return -1;
		for(int x=0;x<stride;x++){ int a=x>=bpp?d[x-bpp]:0,b=u?u[x]:0,c=(u&&x>=bpp)?u[x-bpp]:0,p=0;
			if(f==1)p=a; else if(f==2)p=b; else if(f==3)p=(a+b)/2; else if(f==4){int q=a+b-c,A=q>a?q-a:a-q,B=q>b?q-b:b-q,C=q>c?q-c:c-q; p=(A<=B&&A<=C)?a:(B<=C?b:c);}
			d[x]=(uint8_t)(s[x]+p); } } return 0; }
