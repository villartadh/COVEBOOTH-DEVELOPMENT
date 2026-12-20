typedef unsigned short W;
extern unsigned GetModuleFileNameW(void*,W*,unsigned);
extern long long ShellExecuteW(void*,const W*,const W*,void*,void*,int);
extern int MessageBoxW(void*,const W*,const W*,unsigned);
extern void ExitProcess(unsigned);
static W path[32768];
void entry(void){
 unsigned i=GetModuleFileNameW(0,path,32768);
 if(i && i<32750){
  while(i && path[i-1]!=92)i--;
  const W *name=L"Cove.html";
  while((* (path+i++)=*name++)){}
  if(ShellExecuteW(0,L"open",path,0,0,1)>32) ExitProcess(0);
 }
 MessageBoxW(0,L"Open Cove.html from the extracted folder in Edge or Chrome.",L"Cove Booth",16);
 ExitProcess(1);
}
