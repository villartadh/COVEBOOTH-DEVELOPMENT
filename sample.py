"""Generate a test-only gallery export for import into an empty profile."""
import io,base64,json,uuid
from PIL import Image,ImageDraw
from pathlib import Path
def sample(i):
 image=Image.new('RGB',(1200,1800),['#14605a','#b54d31','#304065'][i])
 g=ImageDraw.Draw(image)
 g.ellipse((120,400,1080,1360),fill='#fee5bd')
 g.text((600,900),'TEST 0'+str(i+1),fill='#193733',anchor='mm',font_size=105)
 b=io.BytesIO()
 image.save(b,format='JPEG',dpi=(300,300))
 return dict(id=str(uuid.uuid5(uuid.NAMESPACE_URL,'cove-test-'+str(i))),date=f'2026-01-01T00:0{i}:00.000Z',prefs=dict(eventName='Sample event',layout='single',look='none',caption='',delay='3',custom=None),image='data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode())
Path('Sample.json').write_text(json.dumps(dict(version=1,prints=[sample(i) for i in range(3)])))
