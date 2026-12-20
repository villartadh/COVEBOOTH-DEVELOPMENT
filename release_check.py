"""Verify the candidate, packaged binaries and optional regression manifest on Linux."""
from pathlib import Path
import hashlib, json, os, re, struct, subprocess, sys
os.chdir(Path(__file__).resolve().parent)
def require(label, condition):
    if not condition:
        raise SystemExit('FAIL '+label)
    print('PASS',label)
def sha(data):
    return hashlib.sha256(data).hexdigest()
def pe(data):
    off=struct.unpack_from('<I',data,60)[0]
    if data[:2]!=b'MZ' or data[off:off+6]!=b'PE\0\0\x64\x86':
        raise ValueError('Expected AMD64 PE image')
    # Rebuilding in a different second changes the COFF timestamp.
    return data[:off+8]+bytes(4)+data[off+12:]
html=Path('Cove.html').read_bytes()
version=re.search(rb"latestCheck=\{build:'([^']+)'",html)[1].decode()
require('Field worksheet and app versions agree',version in Path('Windows-Checks.html').read_text())
setup=Path('setup.zig').read_text()
require('Installer identifies current build', 'Cove Booth '+version.split('-')[0]+' |' in setup)
prior=re.search(r'const recovery = "Cove-([\d.]+)\.recovery.html"',setup)[1]
tag='v'+prior+'-eng.1'
require('Build script and Windows workflow agree on predecessor',
        all(tag in Path(f).read_text() for f in ('build_setup.sh','.github/workflows/check.yml')))
from ci_fixture import fixture
previous=fixture(tag)
require('Previous version is distinct and matches installer fingerprint',
        previous!=html and 'const previous = "'+sha(previous)+'";' in setup)
require('Installer embeds exact application bytes',html in Path('CoveSetup.exe').read_bytes())
require('Rollback command uses native setup','CoveSetup.exe" --rollback' in Path('Rollback.cmd').read_text())
for name in ('Cove.exe','CoveSetup.exe','CoveCamera.exe','CovePrint.exe','CoveDiagnostics.exe'):
    data=Path(name).read_bytes()
    meta=subprocess.check_output(['objdump','-p',name],text=True)
    require(name+' is an x64 GUI image',pe(data) and 'Windows GUI' in meta)
    if '--compare-head' in sys.argv:
        require(name+' matches committed binary except timestamp',
                pe(data)==pe(subprocess.check_output(['git','show','HEAD:'+name])))
probe=Path('CoveDiagnostics.exe').read_bytes()
require('Diagnostic build agrees with application',version.encode() in probe)
for key in ['Cove.html','Cove.exe','CoveSetup.exe','CoveCamera.exe','CovePrint.exe','Windows-Checks.html']:
    require('Diagnostic fingerprint for '+key,sha(Path(key).read_bytes()).encode() in probe)
require('Worksheet targets supported upgrade source','original '+prior+' installation' in Path('Windows-Checks.html').read_text())
if '--evidence' in sys.argv:
    from regression import logfile
    manifest=json.loads(Path('evidence/regression.json').read_text())
    require('Evidence is for this application',manifest['html_sha256']==sha(html))
    rows=manifest['suites']
    expected={f.name for f in Path('.').glob('*_test.py')}|{'tests.py','guest_demo.py','gallery_benchmark.py','animation_compare.py'}
    require('All expected suites passed once',expected=={row['suite'] for row in rows}
            and len(expected)==len(rows)==manifest['passed'] and all(row['passed'] for row in rows))
    for row in rows:
        log=logfile(Path(row['suite']))
        if (log.name!=row['log'] or sha(log.read_bytes())!=row['log_sha256'] or
            sum(x.startswith('PASS ') for x in log.read_text().splitlines())!=row['checks']):
            raise SystemExit('Inconsistent evidence for '+row['suite'])
    require('All logs match recorded counts and hashes',sum(r['checks'] for r in rows)==manifest['checks'])
    print('Recorded skips:',[s for r in rows for s in r['skipped']])
