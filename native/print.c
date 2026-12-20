#define UNICODE
#define _UNICODE
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <commdlg.h>
#include <shellapi.h>
#include <winspool.h>
#include <wchar.h>
#include "receipt.h"
static void error(const wchar_t *s){MessageBoxW(NULL,s,L"Cove Print",MB_OK|MB_ICONERROR);}
static int save_receipt(HANDLE file,const Job *j,int queue){
 SYSTEMTIME now;GetSystemTime(&now);
 char utc[48],json[256];DWORD written=0;
 snprintf(utc,sizeof utc,"%04u-%02u-%02uT%02u:%02u:%02u.%03uZ",
   (unsigned)now.wYear,(unsigned)now.wMonth,(unsigned)now.wDay,(unsigned)now.wHour,
   (unsigned)now.wMinute,(unsigned)now.wSecond,(unsigned)now.wMilliseconds);
 int n=receipt_json(json,sizeof json,j,queue,utc);
 return n&&WriteFile(file,json,(DWORD)n,&written,NULL)&&written==(DWORD)n&&FlushFileBuffers(file);
}
static int submit(Job *j,wchar_t *path){
 HANDLE receipt=INVALID_HANDLE_VALUE;
 PRINTDLGW pd={0};int result=1,job=0;
 wchar_t info[1024],name[96],id[37];
 for(int i=0;i<37;i++)id[i]=(wchar_t)j->id[i];
 wchar_t *base=wcsrchr(path,L'\\');
 if(!base||base-path>32680){error(L"Choose a file in a shorter local folder.");return 1;}
 base++;
 swprintf(base,80,L"Cove-%.36ls.covequeue",id);
 pd.lStructSize=sizeof(pd);pd.nCopies=1;pd.nMinPage=1;pd.nMaxPage=(WORD)j->copies;
 pd.Flags=PD_RETURNDC|PD_NOSELECTION|PD_NOPAGENUMS|PD_HIDEPRINTTOFILE|PD_DISABLEPRINTTOFILE;
 if(!PrintDlgW(&pd)){
  if(CommDlgExtendedError())error(L"Could not open printer settings. Check the printer driver.");
  goto cleanup;
 }
 if(!pd.hDC||pd.nCopies!=1){error(L"Choose one driver copy. The Cove job already includes all requested sheets.");goto cleanup;}
 if(pd.hDevMode){
  DEVMODEW *m=GlobalLock(pd.hDevMode);
  int conflict=!m||((m->dmFields&DM_COPIES)&&m->dmCopies>1);
  if(m)GlobalUnlock(pd.hDevMode);
  if(conflict){error(L"Check the printer copy setting. Use one copy.");goto cleanup;}
 }
 HDC dc=pd.hDC;Box box;
 int dx=GetDeviceCaps(dc,LOGPIXELSX),dy=GetDeviceCaps(dc,LOGPIXELSY);
 if(!fit_page(GetDeviceCaps(dc,PHYSICALWIDTH),GetDeviceCaps(dc,PHYSICALHEIGHT),
   GetDeviceCaps(dc,HORZRES),GetDeviceCaps(dc,VERTRES),dx,dy,&box)){
  error(L"Select portrait 4 x 6 inch photo paper in the printer properties. Nothing was sent.");goto cleanup;
 }
 DEVNAMES *names=pd.hDevNames?GlobalLock(pd.hDevNames):NULL;
 if(!names){error(L"Cannot identify the selected printer.");goto cleanup;}
 const wchar_t *printer=(wchar_t*)names+names->wDeviceOffset;
 swprintf(info,1024,L"Printer: %.220ls\nRequest: %.36ls\nSheets: %u\nImage area: %.2f x %.2f inches\n\nSend once and save a .covequeue receipt beside this file? Check the queue first.",printer,id,j->copies,(double)box.width/dx,(double)box.height/dy);
 GlobalUnlock(pd.hDevNames);
 if(MessageBoxW(NULL,info,L"Cove Print - Confirm",MB_YESNO|MB_DEFBUTTON2|MB_ICONQUESTION)!=IDYES)goto cleanup;
 swprintf(name,96,L"Cove %.36ls",id);
 DOCINFOW doc={0};doc.cbSize=sizeof(doc);doc.lpszDocName=name;
 BITMAPINFO bmi={0};bmi.bmiHeader.biSize=sizeof(BITMAPINFOHEADER);
 bmi.bmiHeader.biWidth=WIDTH;bmi.bmiHeader.biHeight=-HEIGHT;
 bmi.bmiHeader.biPlanes=1;bmi.bmiHeader.biBitCount=24;bmi.bmiHeader.biCompression=BI_RGB;
 // Reserve a unique name before spooling. A crash leaves a visible empty marker.
 receipt=CreateFileW(path,GENERIC_WRITE,0,NULL,CREATE_NEW,FILE_ATTRIBUTE_NORMAL,NULL);
 if(receipt==INVALID_HANDLE_VALUE){
  DWORD code=GetLastError();
  error(code==ERROR_FILE_EXISTS||code==ERROR_ALREADY_EXISTS||code==ERROR_SHARING_VIOLATION?
    L"This request already has a receipt or an interrupted attempt. Nothing sent. Inspect the queue and paper. Do not retry this packet.":
    L"Cannot reserve the receipt beside this file. Nothing sent. Check folder permissions and free space.");
  goto cleanup;
 }
 job=StartDocW(dc,&doc);
 if(job<=0){error(L"Windows did not accept the request. An empty receipt marks this attempt. Check the queue before reserving a new job.");goto cleanup;}
 for(unsigned i=0;i<j->copies;i++){
  if(StartPage(dc)<=0)goto abort_job;
  SetStretchBltMode(dc,HALFTONE);SetBrushOrgEx(dc,0,0,NULL);
  int lines=StretchDIBits(dc,box.left,box.top,box.width,box.height,0,0,WIDTH,HEIGHT,
    j->data,&bmi,DIB_RGB_COLORS,SRCCOPY);
  if(lines<=0||EndPage(dc)<=0)goto abort_job;
 }
 if(EndDoc(dc)<=0){error(L"Could not confirm submission. Inspect the Windows queue and paper before retrying.");goto cleanup;}
 int saved=save_receipt(receipt,j,job);
 CloseHandle(receipt);receipt=INVALID_HANDLE_VALUE;
 swprintf(info,1024,L"Windows accepted queue job %d.\nCove request %.36ls\n\n%ls\n\nCheck the paper before confirming output in Cove. Do not resubmit.",job,id,
   saved?L"Import the .covequeue file from the same folder in Print log.":L"Receipt write failed. Record this number manually and inspect the queue.");
 MessageBoxW(NULL,info,L"Cove Print",MB_OK|(saved?MB_ICONINFORMATION:MB_ICONWARNING));result=saved?0:3;
 goto cleanup;
abort_job:
 AbortDoc(dc);error(L"Printing interrupted. Some sheets may already have printed. Check the queue before retrying.");
cleanup:
 if(receipt!=INVALID_HANDLE_VALUE)CloseHandle(receipt);
 if(pd.hDC)DeleteDC(pd.hDC);
 if(pd.hDevMode)GlobalFree(pd.hDevMode);
 if(pd.hDevNames)GlobalFree(pd.hDevNames);
 return result;
}
int WINAPI wWinMain(HINSTANCE a,HINSTANCE b,LPWSTR cmd,int show){
 (void)a;(void)b;(void)cmd;(void)show;
 SetProcessDPIAware();
 int argc=0;LPWSTR *argv=CommandLineToArgvW(GetCommandLineW(),&argc);
 if(!argv)return 1;
 if(argc==2&&!wcscmp(argv[1],L"--check")){
  Box box;LocalFree(argv);return fit_page(1200,1800,1200,1800,300,300,&box)?0:1;
 }
 LocalFree(argv);
 wchar_t path[32768]={0};OPENFILENAMEW of={0};of.lStructSize=sizeof(of);
 of.lpstrFilter=L"Cove print jobs\0*.coveprint\0\0";of.lpstrFile=path;of.nMaxFile=32768;
 of.Flags=OFN_FILEMUSTEXIST|OFN_PATHMUSTEXIST|OFN_NOCHANGEDIR;
 of.lpstrTitle=L"Select an outstanding Cove print job";
 if(!GetOpenFileNameW(&of))return 1;
 FILE *f=_wfopen(path,L"rb");Job *j=malloc(sizeof(Job));int valid=j&&read_job(f,j);
 if(f)fclose(f);
 if(!valid){free(j);error(L"Invalid or incomplete print job. No sheets sent.");return 2;}
 int rc=submit(j,path);free(j);return rc;
}
