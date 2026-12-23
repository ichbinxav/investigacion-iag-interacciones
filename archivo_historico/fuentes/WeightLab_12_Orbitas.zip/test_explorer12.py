from pathlib import Path
import sys,os
from playwright.sync_api import sync_playwright
def test(path):
 with sync_playwright() as w:
  b=w.chromium.launch(executable_path=os.getenv('W12_CHROME','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'])
  for width in (375,1040):
   t=b.new_page(viewport=dict(width=width,height=890))
   err=[];t.on('pageerror',lambda e:err.append(str(e)))
   t.goto(Path(path).resolve().as_uri())
   print(width,t.locator('#summary').inner_text(),flush=True)
   assert not err,err
   assert t.locator('#grid tr').count()==5 and t.locator('#unc tr').count()==5
   assert t.locator('svg circle').count()==14 and t.locator('#rates tr').count()==7
   assert t.locator('#bars button').count()==28
   assert t.evaluate('document.documentElement.scrollWidth')<=width
   for c in ('GPTQ','AWQ','GPTQ-E8','wl11','all'):
    t.locator('#ref').select_option(c)
    assert 'NaN' not in t.locator('body').inner_text()
   t.locator('#tol').fill('99');assert t.locator('#grid tr td:last-child').all_text_contents()==['Sí']*5
   t.locator('#route').select_option('S')
   t.locator('#quantity').select_option('1')
   t.locator('#bars button').nth(8).click()
   assert 'Bloque 8' in t.locator('#details').inner_text()
   assert not err,err
   t.close()
  b.close()
if __name__=='__main__':test(sys.argv[1])
