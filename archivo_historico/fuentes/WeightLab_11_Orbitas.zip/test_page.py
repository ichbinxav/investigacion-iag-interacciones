from pathlib import Path
import sys,json
from playwright.sync_api import sync_playwright
def test(path):
 with sync_playwright() as w:
  b=w.chromium.launch(executable_path=__import__('os').getenv('WL11_CHROME','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'])
  for width in [390,1030]:
   tab=b.new_page(viewport=dict(width=width,height=960))
   err=[];tab.on('pageerror',lambda e:err.append(e))
   tab.goto(Path(path).absolute().as_uri())
   print('Viewport',width,'errors',err,flush=True)
   assert not err
   print(tab.inner_text('#verdict'))
   assert tab.locator('#grid tr').count()==16
   assert tab.locator('#refine tr').count()==5
   assert tab.locator('svg circle').count()==16
   assert tab.evaluate('document.documentElement.scrollWidth')<=width
   tab.locator('#weight').fill('100');assert tab.locator('#grid tr.sel td').first.inner_text()=='2,5'
   tab.locator('#weight').fill('0');assert tab.locator('#grid tr.sel td').first.inner_text()==tab.evaluate('window.currentBestName')
   tab.locator('#tol').fill('5');assert tab.inner_text('#ot')=='5,0 %'
   assert not err
   tab.close()
  b.close()
if __name__=='__main__':test(sys.argv[1])
