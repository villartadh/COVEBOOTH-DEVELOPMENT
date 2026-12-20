#define COBJMACROS
#define UNICODE
#define _UNICODE
#include <windows.h>
#include <shlobj.h>
#include <shellapi.h>
#include <oleauto.h>
#include <stdio.h>
#include <wchar.h>
static const wchar_t shutter[]=L"{AF933CAC-ACAD-11D2-A093-00C04F72DC3C}";
static const wchar_t jpeg[]=L"{B96B3CAE-0728-11D3-9D7B-0000F81EF32E}";
static void error(const wchar_t *s){MessageBoxW(NULL,s,L"Cove Camera",MB_OK|MB_ICONERROR);}
static int invoke(IDispatch *d,LPOLESTR name,WORD flags,VARIANT *args,UINT n,VARIANT *out){
 DISPID id; DISPPARAMS dp={args,NULL,n,0};
 VariantClear(out);
 if(!d||FAILED(IDispatch_GetIDsOfNames(d,&IID_NULL,&name,1,LOCALE_USER_DEFAULT,&id)))return 0;
 return SUCCEEDED(IDispatch_Invoke(d,id,&IID_NULL,LOCALE_USER_DEFAULT,flags,&dp,out,NULL,NULL));
}
static int object(VARIANT v){return v.vt==VT_DISPATCH&&v.pdispVal;}
static int matches(IDispatch *d,LPOLESTR name,const wchar_t *expected){
 VARIANT v={0};
 int ok=invoke(d,name,DISPATCH_PROPERTYGET,NULL,0,&v)&&v.vt==VT_BSTR&&v.bstrVal&&!_wcsicmp(v.bstrVal,expected);
 VariantClear(&v);return ok;
}
static int supports(IDispatch *device){
 VARIANT cmds={0},count={0},index={0},cmd={0};int ok=0;
 if(!invoke(device,L"Commands",DISPATCH_PROPERTYGET,NULL,0,&cmds)||!object(cmds))goto done;
 if(!invoke(cmds.pdispVal,L"Count",DISPATCH_PROPERTYGET,NULL,0,&count)||count.vt!=VT_I4||count.lVal>4096)goto done;
 index.vt=VT_I4;
 for(index.lVal=1;index.lVal<=count.lVal;index.lVal++){
  if(invoke(cmds.pdispVal,L"Item",DISPATCH_PROPERTYGET|DISPATCH_METHOD,&index,1,&cmd)&&object(cmd)&&
    matches(cmd.pdispVal,L"CommandID",shutter)){ok=1;break;}
 }
done:
 VariantClear(&cmd);VariantClear(&cmds);VariantClear(&count);return ok;
}
static int call(IDispatch *d,LPOLESTR name,const wchar_t *text,VARIANT *out){
 VARIANT arg={0};arg.vt=VT_BSTR;arg.bstrVal=SysAllocString(text);
 int ok=arg.bstrVal&&invoke(d,name,DISPATCH_METHOD,&arg,1,out);
 VariantClear(&arg);return ok;
}
static int capture(IDispatch *d,const wchar_t *folder){
 VARIANT item={0},image={0},result={0};GUID guid;
 wchar_t id[40],stage[MAX_PATH],dest[MAX_PATH];int ok=0;
 if(FAILED(CoCreateGuid(&guid))||!StringFromGUID2(&guid,id,40)||wcslen(folder)+52>=MAX_PATH){
  error(L"Cannot prepare a new file. Choose a shorter folder path.");return 0;
 }
 swprintf(stage,MAX_PATH,L"%ls\\Cove-%ls.tmp",folder,id);
 swprintf(dest,MAX_PATH,L"%ls\\Cove-%ls.jpg",folder,id);
 if(!call(d,L"ExecuteCommand",shutter,&item)||!object(item)){
  error(L"Camera did not return a new picture. Check the device before retrying.");goto done;
 }
 if(!call(item.pdispVal,L"Transfer",jpeg,&image)||!object(image)||!matches(image.pdispVal,L"FormatID",jpeg)){
  error(L"JPEG transfer failed. Check camera storage and format settings.");goto done;
 }
 if(!call(image.pdispVal,L"SaveFile",stage,&result)||!MoveFileW(stage,dest)){
  error(L"Could not publish the photo. Check permissions, disk space and any private .tmp file.");goto done;
 }
 ok=1;
done:
 VariantClear(&result);VariantClear(&image);VariantClear(&item);return ok;
}
int WINAPI wWinMain(HINSTANCE a,HINSTANCE b,LPWSTR command,int show){
 (void)a;(void)b;(void)command;(void)show;
 // Parse the process arguments like CovePrint. Never open WIA for automation.
 int argc=0;
 LPWSTR *argv=CommandLineToArgvW(GetCommandLineW(),&argc);
 if(!argv)return 1;
 int check=argc==2&&!wcscmp(argv[1],L"--check");
 LocalFree(argv);
 if(check)return 0;
 if(argc!=1)return 2;
 if(FAILED(CoInitializeEx(NULL,COINIT_APARTMENTTHREADED))){error(L"COM initialization failed.");return 1;}
 CLSID cls;IDispatch *dlg=NULL;VARIANT device={0},args[3]={0};int rc=1;
 if(FAILED(CLSIDFromProgID(L"WIA.CommonDialog",&cls))||
    FAILED(CoCreateInstance(&cls,NULL,CLSCTX_INPROC_SERVER|CLSCTX_LOCAL_SERVER,&IID_IDispatch,(void**)&dlg))){
  error(L"WIA Automation is unavailable. Use the camera's tether utility.");goto done;
 }
 // COM arguments are reversed. Camera only, always select, cancel without error.
 args[0].vt=VT_BOOL;args[0].boolVal=VARIANT_FALSE;
 args[1].vt=VT_BOOL;args[1].boolVal=VARIANT_TRUE;
 args[2].vt=VT_I4;args[2].lVal=2;
 if(!invoke(dlg,L"ShowSelectDevice",DISPATCH_METHOD,args,3,&device)){
  error(L"Camera selection failed. Check the WIA camera driver and USB connection.");goto done;
 }
 if(!object(device))goto done;
 if(!supports(device.pdispVal)){error(L"No advertised Take Picture command. Use tether software and Watch folder.");goto done;}
 BROWSEINFOW bi={0};wchar_t folder[MAX_PATH],prompt[512];
 bi.lpszTitle=L"Choose the private folder watched by Cove";
 bi.ulFlags=BIF_RETURNONLYFSDIRS|BIF_NEWDIALOGSTYLE;
 PIDLIST_ABSOLUTE pidl=SHBrowseForFolderW(&bi);
 if(!pidl)goto done;
 int valid=SHGetPathFromIDListW(pidl,folder);CoTaskMemFree(pidl);
 if(!valid){error(L"Select a local filesystem folder.");goto done;}
 swprintf(prompt,512,L"Start watching this folder in Cove before capture:\n%ls\n\nTake one photo and save it here?",folder);
 rc=0;
 while(MessageBoxW(NULL,prompt,L"Cove Camera",MB_YESNO|MB_DEFBUTTON2|MB_ICONQUESTION)==IDYES){
  if(!capture(device.pdispVal,folder)){rc=1;break;}
  swprintf(prompt,512,L"JPEG saved in %ls\n\nTake another photo?",folder);
 }
done:
 VariantClear(&device);if(dlg)IDispatch_Release(dlg);CoUninitialize();return rc;
}
