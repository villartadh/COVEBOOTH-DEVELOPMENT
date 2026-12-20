"""Run all local Python checks from a checkout. See README for prerequisites."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from argparse import ArgumentParser
import subprocess, sys, os, json, hashlib
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
E=ROOT/'evidence'
E.mkdir(exist_ok=True)
names={'tests':'run3','designer':'design3','layers':'layers3','operations':'ops3','sharing':'sharing3',
       'response':'responses','gallery_benchmark':'benchmark','large_event':'large','video':'video-retake'}
def logfile(script):
    key=script.stem.removesuffix('_test')
    return E/(names.get(key,key.replace('_','-'))+'.log')
def run(script):
    log=logfile(script)
    with log.open('wb') as out:
        result=subprocess.run([sys.executable,'-u',script.name],stdout=out,stderr=subprocess.STDOUT)
    lines=log.read_text(errors='replace').splitlines()
    count=sum(line.startswith('PASS ') for line in lines)
    skipped=[line for line in lines if line.startswith('SKIP')]
    if skipped: print(script.name,skipped,flush=True)
    passed=result.returncode==0 and count>0 and not any(line.startswith(('FAIL ','Traceback ')) for line in lines)
    print('OK' if passed else 'FAILED',script.name,count,flush=True)
    if not passed: print('\n'.join(lines[-10:]),flush=True)
    return dict(suite=script.name,passed=passed,checks=count,skipped=skipped,log=log.name,log_sha256=hashlib.sha256(log.read_bytes()).hexdigest())
def main():
    parser=ArgumentParser()
    parser.add_argument('--jobs',type=int,default=1)
    args=parser.parse_args()
    if args.jobs<1 or sys.flags.optimize: parser.error('Use positive concurrency and enable Python assertions.')
    scripts=sorted(set(ROOT.glob('*_test.py'))|{ROOT/n for n in ('tests.py','guest_demo.py','gallery_benchmark.py','animation_compare.py')})
    if len(set(map(logfile,scripts)))!=len(scripts): raise ValueError('Duplicate log paths')
    scripts.sort(key=lambda x:x.name not in ('video_test.py','upgrade_test.py','session_test.py','guest_setup_test.py'))
    report=E/'regression.json'
    report.unlink(missing_ok=True)
    digest=lambda:hashlib.sha256((ROOT/'Cove.html').read_bytes()).hexdigest()
    before=digest()
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        rows=list(pool.map(run,scripts))
    assert before==digest(),'Application changed during tests'
    summary=dict(html_sha256=before,suites=rows,passed=sum(r['passed'] for r in rows),
                 checks=sum(r['checks'] for r in rows if r['passed']))
    report.write_text(json.dumps(summary,indent=2)+'\n')
    print(summary['passed'],'of',len(rows),'suites passed,',summary['checks'],'checks')
    return int(summary['passed']!=len(rows))
if __name__=='__main__':
    sys.exit(main())
