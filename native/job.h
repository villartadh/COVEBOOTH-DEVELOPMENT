#ifndef COVE_JOB_H
#define COVE_JOB_H
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
enum { WIDTH=1200, HEIGHT=1800, PIXELS=WIDTH*HEIGHT*3, HEADER=64 };
typedef struct { unsigned copies; char id[37]; unsigned char data[PIXELS]; } Job;
typedef struct { int left,top,width,height; } Box;
static int read_job(FILE *f,Job *j){
 unsigned char h[HEADER];
 if(!f||fread(h,1,HEADER,f)!=HEADER||memcmp(h,"COVEPR01",8)||h[8]<1||h[8]>10)return 0;
 for(int i=0;i<36;i++){
  unsigned char c=h[9+i];
  if(i==8||i==13||i==18||i==23){if(c!='-')return 0;}
  else if(!((c>='a'&&c<='f')||(c>='0'&&c<='9')))return 0;
 }
 for(int i=49;i<HEADER;i++)if(h[i])return 0;
 if(fread(j->data,1,PIXELS,f)!=PIXELS||fgetc(f)!=EOF||ferror(f))return 0;
 // FNV-1a detects accidental transfer corruption only.
 uint32_t sum=2166136261u;
 for(int i=0;i<45;i++)sum=(sum^h[i])*16777619u;
 for(int i=0;i<PIXELS;i++)sum=(sum^j->data[i])*16777619u;
 for(int i=0;i<4;i++)if((unsigned char)(sum>>(8*i))!=h[45+i])return 0;
 j->copies=h[8];memcpy(j->id,h+9,36);j->id[36]=0;return 1;
}
// Physical and printable dimensions come from the selected printer DC.
static int fit_page(int pw,int ph,int aw,int ah,int dx,int dy,Box *b){
 if(dx<=0||dy<=0||dx>20000||dy>20000||aw<=0||ah<=0||aw>pw||ah>ph)return 0;
 if(abs(pw-4*dx)>dx/10||abs(ph-6*dy)>dy/10)return 0;
 double sx=(double)aw/(4*dx),sy=(double)ah/(6*dy),scale=sx<sy?sx:sy;
 if(scale>1)scale=1;
 b->width=(int)(4*dx*scale+.5);b->height=(int)(6*dy*scale+.5);
 b->left=(aw-b->width)/2;b->top=(ah-b->height)/2;
 return b->width>0&&b->height>0;
}
#endif
