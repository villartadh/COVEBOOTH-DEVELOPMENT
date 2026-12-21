"""Compare output with the preceding Cove build using identical offline fixtures."""
import io,os,tempfile
from pathlib import Path
from ci_fixture import fixture
from playwright.sync_api import sync_playwright
from PIL import Image
from browser_wait import ready
with tempfile.TemporaryDirectory() as root,sync_playwright() as pw:
 d=Path(root);path=d/'Cove.html'
 b=pw.chromium.launch(executable_path=os.getenv('CHROME'))
 photos=[]
 for i in range(3):
  f=d/f'pose{i}.png'
  Image.linear_gradient('L').resize((480,360)).rotate(180 if i==1 else 0).convert('RGB').save(f)
  img=Image.open(f)
  img.putpixel((240,180),[(255,0,0),(0,255,0),(0,0,255)][i]);img.save(f)
  photos.append(f)
 results=[]
 for version,src in [('0.13.0',fixture('v0.13.0-eng.1')),('0.47.0',Path('Cove.html').read_bytes())]:
  path.write_bytes(src)
  p=b.new_page();p.goto(path.as_uri());ready(p,'!!db')
  p.select_option('#layout','strips');p.set_input_files('#files',photos)
  with p.expect_download() as dl:p.click('#gif')
  raw=dl.value.path().read_bytes()
  with Image.open(io.BytesIO(raw)) as gif:
   frames=[]
   for i in range(gif.n_frames):
    gif.seek(i);frames.append((gif.convert('RGB').tobytes(),gif.info['duration']))
   print(version,len(raw),'bytes',gif.size,gif.n_frames,'frames')
   results.append((len(raw),gif.size,gif.info['loop'],frames))
  p.close()
 old,new=results
 assert old[1:]==new[1:] and len(new[-1])==3
 print('PASS matching decoded pixels, dimensions, timing and loop flag')
 assert new[0]<old[0]
 print('PASS smaller file on synthetic gradient sequence')
 b.close()
