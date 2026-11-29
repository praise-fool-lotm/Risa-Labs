from playwright.sync_api import sync_playwright
from pathlib import Path
p=str(Path(__file__).resolve().parent/'Growth_Center.html')
# Run: pip install playwright; install Chromium or set CHROMIUM_PATH.
import os
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox']);page=b.new_page(viewport={'width':1500,'height':1000}); errs=[];page.on('pageerror',lambda e:errs.append(str(e)));page.set_content(open(p).read().replace('<script>','<script>Object.defineProperty(window,"localStorage",{value:{getItem:k=>window.__saved||null,setItem:(k,v)=>window.__saved=v}});</script><script>',1));page.wait_for_selector('#campaignTable tbody tr');
 def ev(expr):return page.evaluate(expr)
 def check(name,expr):
  assert ev(expr), (name,ev('snapshot()'));print('PASS',name)
 check('Historical totals','(()=>{let s=snapshot();return s.total.att===2050&&s.total.reg===2800&&s.total.confirmed===2500&&s.total.spend===274000&&s.total.identified===3625})()')
 check('Historical campaign CPA','historical("2025-04-20").rows.find(r=>r.id==="C02").att===340')
 check('As-of no leakage','historical("2025-03-01").total.att===0&&historical("2025-03-01").target.registration_goal===2800')
 check('Target revision','historical("2025-03-15").target.registration_goal===3200')
 check('Budget arithmetic','answer("remaining budget",snapshot()).includes("26,000")')
 check('Unknown evidence','answer("What was ticket revenue?",snapshot()).includes("does not contain")')
 check('Comparison','answer("Compare Paid Social and College Partnerships cost per attendee",snapshot()).includes("274")')
 check('Follow-up','answer("What about their registrations?",snapshot()).includes("680")')
 check('No fake future date','answer("What changed in last 999 days?",snapshot()).includes("outside")')
 page.select_option('#mode','plan');check('Plan base targets','snapshot().total.targetAtt===2350&&snapshot().total.stretch===2900&&snapshot().total.budget===269000')
 check('Scenario cap','answer("what if capacity is 1800",snapshot()).includes("1,800")')
 page.select_option('#editCampaign','C02');old=ev('snapshot().forecast');page.fill('#f_reg','350');page.click('#saveCampaign');assert ev('snapshot().forecast')>old;print('PASS edit recalc')
 page.evaluate("state=JSON.parse(localStorage.getItem('risa-growth-v3'));render()");check('Persistence','state.rows.find(r=>r.id==="C02").reg===350')
 page.fill('#question','Draft a task for Paid Social');page.click('#ask');page.wait_for_selector('#confirmDraft');n=ev('state.tasks.length');page.click('#confirmDraft');assert ev('state.tasks.length')==n+1;print('PASS confirm task')
 page.evaluate("state=JSON.parse(localStorage.getItem('risa-growth-v3'));render()");assert ev('state.tasks.length')==n+1;print('PASS task persistence')
 page.select_option('#editCampaign','C02');page.fill('#f_reg','999999');page.click('#saveCampaign');check('Invalid input rejected','state.rows.find(r=>r.id==="C02").reg===350');page.fill('#f_reg','350');page.fill('#budgetCap','100000');page.click('#saveCampaign');check('Budget cap prevents scale','snapshot().rows.filter(r=>r.id!=="W").every(r=>decision(r,snapshot())[0]!=="Scale")');page.fill('#budgetCap','300000');page.click('#saveCampaign');page.select_option('#phase','post');check('Closed event forecast','snapshot().forecast===snapshot().total.att');page.select_option('#phase','pre');print('Page errors',errs);assert not errs
 b.close()
