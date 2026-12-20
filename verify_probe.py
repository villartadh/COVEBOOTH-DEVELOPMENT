"""Import the actual diagnostic serializer output with deliberately synthetic device fields."""
import json,os
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_wait import ready
source=Path(os.environ['COVE_FIXTURE_DIR'])/'synthetic-probe.json'
fixture=json.loads(source.read_bytes())
assert fixture['files']==[True,False,False,False,False,False]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.getenv('CHROME'))
    page=b.new_page()
    page.goto(Path('Windows-Checks.html').resolve().as_uri())
    page.set_input_files('#windowsSource',source)
    ready(page,'!!evidence.windows')
    assert page.evaluate('evidence.windows')==fixture
    assert 'Pending 38' in page.inner_text('#summary')
    assert 'Missing or changed' in page.inner_text('#windowsInfo')
    assert 'CoveSetup.exe' in page.inner_text('#windowsInfo')
    print('PASS native serializer to browser, synthetic Windows data, manual states unchanged')
    b.close()
