#include "receipt.h"
int main(int argc,char **argv){
 if(argc==1){
  Box b;
  if(!fit_page(1200,1800,1200,1800,300,300,&b)||b.width!=1200||b.height!=1800)return 1;
  if(!fit_page(2400,1800,2160,1740,600,300,&b)||b.width!=2160||b.height!=1620||b.top!=60)return 2;
  return fit_page(1800,1200,1800,1200,300,300,&b)||fit_page(1200,1800,1200,1800,0,300,&b)
    ||fit_page(2550,3300,2500,3200,300,300,&b);
 }
 FILE *f=fopen(argv[1],"rb");static Job j;
 if(!f)return 2;
 int ok=read_job(f,&j);fclose(f);
 if(!ok)return 1;
 if(argc==3){
  char text[256];
  int n=receipt_json(text,sizeof text,&j,atoi(argv[2]),"2026-12-20T01:02:03.004Z");
  if(!n)return 3;
  fputs(text,stdout);return 0;
 }
 printf("%s %u",j.id,j.copies);
 for(int y=450;y<1800;y+=900){
  unsigned char *p=j.data+3*(y*WIDTH+600);
  printf(" %u %u %u",p[0],p[1],p[2]);
 }
 return 0;
}
