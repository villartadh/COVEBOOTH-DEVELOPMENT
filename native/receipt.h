#ifndef COVE_RECEIPT_H
#define COVE_RECEIPT_H
#include "job.h"
// Only called with IDs from read_job. No printer, user or photo data.
static int receipt_json(char *out,size_t cap,const Job *j,int queue,const char *utc){
 if(queue<=0||j->copies<1||j->copies>10||strlen(j->id)!=36||strlen(utc)!=24)return 0;
 int n=snprintf(out,cap,"{\"format\":\"CoveQueue1\",\"id\":\"%.36s\",\"sheets\":%u,\"queue\":%d,\"submitted\":\"%.24s\"}\n",j->id,j->copies,queue,utc);
 return n>0&&(size_t)n<cap?n:0;
}
#endif
