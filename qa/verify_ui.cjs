// Local UI QA only. Fixtures contain no face; this does not evaluate CV accuracy.
const { chromium } = require('playwright');
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const {waitForVisuals} = require('./browser_helpers.cjs');
const qa = __dirname;
const output = path.join(qa, 'latest-c');
const baseURL = process.env.SKIN_CV_URL || 'http://127.0.0.1:8502';
const report = {startedAt:new Date().toISOString(), baseURL, tests:[], errors:[], consoleErrors:[], httpErrors:[], requestFailures:[], captures:[], audits:[], keyboard:[], metrics:[], limitations:['Synthetic non-face images; no real model weights or inference.', 'DOM audit covers names, headings, focus and sampled contrast; axe-core and a screen-reader pass remain pending.', 'Viewport emulation in Edge is not a physical-phone test.', 'Performance values are local lab observations, not field Core Web Vitals.']};
fs.mkdirSync(output, {recursive:true});
report.sourceHashes=Object.fromEntries(['app/app.py','app/pipeline.py','app/pipeline_dummy.py','app/model_config.json','.streamlit/config.toml','requirements.txt','qa/verify_ui.cjs','qa/browser_helpers.cjs'].map(file=>[file,crypto.createHash('sha256').update(fs.readFileSync(path.join(qa,'..',file))).digest('hex')]));
let browser;
(async()=>{
 browser = await chromium.launch({channel:'msedge',headless:true});
 report.browserVersion=browser.version();
 const page = await browser.newPage({viewport:{width:1440,height:900}, reducedMotion:'reduce'});
 page.on('pageerror',e=>report.errors.push(e.message));
 page.on('console',m=>{if(m.type()==='error')report.consoleErrors.push(m.text())});
 page.on('response',r=>{if(r.status()>=400)report.httpErrors.push({url:r.url(),status:r.status()})});
 page.on('requestfailed',r=>report.requestFailures.push({url:r.url(),error:r.failure()?.errorText}));
 await page.addInitScript(()=>{
  window.qaCompletedReruns=0;window.qaRunningSeen=false;let wasRunning=false;
  new MutationObserver(records=>{
   for(const record of records){
    if(record.target.getAttribute('data-testid')!=='stApp')continue;
    const state=record.target.getAttribute('data-test-script-state');
    if(state==='running'){wasRunning=true;window.qaRunningSeen=true}
    if(state==='notRunning'&&wasRunning){window.qaCompletedReruns++;wasRunning=false}
   }
  }).observe(document,{subtree:true,attributes:true,attributeOldValue:true,attributeFilter:['data-test-script-state']});
  window.qaPerf={lcpMs:null,cls:0,maxObservedInteractionMs:null};
  for(const [type,handler] of [
   ['largest-contentful-paint',e=>window.qaPerf.lcpMs=e.startTime],
   ['layout-shift',e=>{if(!e.hadRecentInput)window.qaPerf.cls+=e.value}],
   ['event',e=>{if(e.interactionId)window.qaPerf.maxObservedInteractionMs=Math.max(window.qaPerf.maxObservedInteractionMs||0,e.duration)}]
  ])try{new PerformanceObserver(list=>list.getEntries().forEach(handler)).observe({type,buffered:true,durationThreshold:16})}catch{}
 });
 const assert=(ok,name)=>{if(!ok)throw Error(name);report.tests.push(name);console.log('PASS',name)};
 const text=()=>page.locator('body').innerText();
 const stable=async()=>{
  await page.waitForFunction(()=>document.querySelector('[data-testid="stApp"]')?.getAttribute('data-test-script-state')==='notRunning');
  // A rerun may finish before the last delta has been painted. Wait for two frames.
  await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
  await waitForVisuals(page);
 };
 const rerun=async action=>{
  const before=await page.evaluate(()=>window.qaCompletedReruns);
  await action();
  await page.waitForFunction(previous=>window.qaCompletedReruns>previous,before);
  await stable();
 };
 const button=()=>page.getByRole('button',{name:'Analisis',exact:true});
 const checkbox=name=>page.getByRole('checkbox',{name,exact:true});
 const setCheckbox=async(name,value)=>{
  if(await checkbox(name).isChecked()!==value)await page.getByText(name.replace(/^\d+\.\s*/,''),{exact:true}).click();
  await page.waitForFunction(({name,value})=>[...document.querySelectorAll('input[type="checkbox"]')].find(el=>el.getAttribute('aria-label')===name)?.checked===value,{name,value});
  assert(await checkbox(name).isChecked()===value,`form: ${name}=${value}`);
 };
 const allergy=()=>page.getByRole('textbox',{name:'6. Alergi bahan yang sudah diketahui',exact:true});
 const image=async name=>{await rerun(()=>page.locator('input[type=file]').setInputFiles(path.join(qa,'fixtures',name)))};
 const capture=async(name,heading)=>{
  if(heading)await page.getByRole('heading',{name:heading,exact:true}).evaluate(el=>el.scrollIntoView({block:'start'}));
  else await page.getByTestId('stMain').evaluate(el=>el.scrollTop=0);
  await waitForVisuals(page);
  await page.screenshot({path:path.join(output,`${name}.png`)});
  report.captures.push({name,viewport:`${page.viewportSize().width}x${page.viewportSize().height}`});
 };
 const submit=async()=>{
  await rerun(()=>button().click());
  await page.getByRole('heading',{name:'Rutinitas yang lolos filter',exact:true}).waitFor();
 };
 const scenario=async name=>{
  await page.getByTestId('stSelectbox').first().click();
  await rerun(()=>page.getByRole('option',{name,exact:true}).click());
 };
 const audit=async state=>{
  const result=await page.evaluate(()=>{
   const visible=el=>!!(el.getClientRects().length&&getComputedStyle(el).visibility!=='hidden'&&!(el.type==='file'&&el.tabIndex===-1));
   const name=el=>el.getAttribute('aria-label')||el.getAttribute('aria-labelledby')?.split(/\s+/).map(id=>document.getElementById(id)?.textContent||'').join(' ')||el.getAttribute('title')||el.getAttribute('alt')||[...el.labels||[]].map(l=>l.innerText).join(' ')||el.innerText||'';
   const controls=[...document.querySelectorAll('button,input:not([type=hidden]),select,textarea,[role=combobox]')].filter(visible);
   const missingNames=controls.filter(el=>!name(el).trim()).map(el=>el.outerHTML.slice(0,200));
   const color=css=>css.match(/[\d.]+/g)?.map(Number);
   const lum=rgb=>rgb.slice(0,3).map(n=>n/255).map(v=>v<=0.04045?v/12.92:((v+0.055)/1.055)**2.4).reduce((s,v,i)=>s+v*[.2126,.7152,.0722][i],0);
   const contrast=[];
   for(const el of [...document.querySelectorAll('[data-testid="stMain"] p,[data-testid="stMain"] h1,[data-testid="stMain"] h2,[data-testid="stMain"] a')].filter(visible)){
    const style=getComputedStyle(el);const fg=color(style.color);let parent=el,bg;
    while(parent){const c=color(getComputedStyle(parent).backgroundColor);if(c&&(c.length<4||c[3]===1)){bg=c;break}parent=parent.parentElement}
    if(!fg)continue;const a=lum(fg),b=lum(bg||[255,255,255]);const ratio=(Math.max(a,b)+.05)/(Math.min(a,b)+.05);
    const large=parseFloat(style.fontSize)>=24||(parseFloat(style.fontSize)>=18.66&&parseInt(style.fontWeight)>=700);
    if(ratio<(large?3:4.5))contrast.push({text:el.innerText.slice(0,90),ratio:Number(ratio.toFixed(2))});
   }
   const main=document.querySelector('[data-testid="stMain"]');
   return {missingNames,lowSampledContrast:contrast,h1Count:document.querySelectorAll('h1').length,positiveTabindex:document.querySelectorAll('[tabindex]:not([tabindex="0"]):not([tabindex="-1"])').length,mainOverflow:main.scrollWidth>main.clientWidth+2,bodyOverflow:document.documentElement.scrollWidth>innerWidth+2,viewport:`${innerWidth}x${innerHeight}`};
  });
  report.audits.push({state,...result});
  assert(result.missingNames.length===0,`${state}: visible controls have names`);
  assert(result.lowSampledContrast.length===0,`${state}: sampled text contrast`);
  assert(result.h1Count===1&&result.positiveTabindex===0,`${state}: heading and tabindex structure`);
  assert(!result.mainOverflow&&!result.bodyOverflow,`${state}: no horizontal overflow`);
 };
 await page.goto(baseURL,{waitUntil:'networkidle'});
 await page.getByRole('heading',{name:'Analisis kulit',exact:true}).waitFor();await stable();
 await capture('desktop-empty');await audit('desktop-empty');
 assert(await button().isDisabled(),'empty: Analisis disabled');
 assert(await checkbox('4. Sedang menyusui').count()===1&&await allergy().count()===1,'six-question form present');
 report.metrics.push({state:'desktop-empty',...await page.evaluate(()=>window.qaPerf)});
 // Exercise the actual native upload button from keyboard.
 const chooserPromise=page.waitForEvent('filechooser');
 await page.getByRole('button',{name:'Browse files',exact:true}).focus();
 await page.keyboard.press('Enter');
 await rerun(async()=>{await (await chooserPromise).setFiles(path.join(qa,'fixtures/synthetic.png'))});
 assert(await button().isEnabled(),'keyboard: Enter opens upload chooser and enables Analisis');
 await page.evaluate(()=>{window.qaRunningSeen=false});
 await submit();
 assert((await text()).includes('HASIL SIMULASI'),'result: explicit simulation label');
 report.loadingStateObserved=await page.evaluate(()=>window.qaRunningSeen);
 await capture('desktop-result','3. Hasil dan kandidat perawatan');await audit('desktop-result');
 await capture('desktop-routine','Rutinitas yang lolos filter');
 await setCheckbox('3. Sedang hamil',true);await submit();
 assert(await page.getByText('Treatment opsional',{exact:true}).count()===0&&(await text()).includes('Hamil/menyusui:'),'pregnant: deferred treatment and message');
 await setCheckbox('3. Sedang hamil',false);await setCheckbox('4. Sedang menyusui',true);await submit();
 assert(await page.getByText('Treatment opsional',{exact:true}).count()===0&&(await text()).includes('Hamil/menyusui:'),'breastfeeding: deferred treatment and message');
 await setCheckbox('4. Sedang menyusui',false);await setCheckbox('5. Kulit mudah iritasi atau perih',true);await submit();
 assert((await text()).includes('produk berpewangi')&&!(await text()).includes('Serum Avoskin Your Skin Bae Salicylic Acid 30ml'),'sensitive: rule warning and exclusions');
 await setCheckbox('5. Kulit mudah iritasi atau perih',false);await allergy().fill('niacinamide');await submit();
 assert((await text()).includes('Sensatia Botanicals Unscented Soapless Facial Cleanser')&&!(await text()).includes('Cetaphil Gentle Skin Cleanser'),'allergy: alternative cleanser excludes niacinamide');
 await allergy().fill('');await scenario('Jerawat level tinggi');await submit();
 assert(await page.getByText('Treatment opsional',{exact:true}).count()===0&&(await text()).includes('konsultasikan ke dokter kulit'),'high acne: basics and consultation message');
 await scenario('Flek di atas ambang');await submit();
 assert((await text()).includes('2.5%')&&(await text()).includes('Sunscreen pagi'),'pigmentation: fixed area and sunscreen');
 await scenario('Model opsional belum tersedia');await submit();
 assert((await text()).includes('Hasil parsial: prediksi tipe kulit dari foto dan area flek belum tersedia')&&!(await text()).includes('0.0%'),'partial: both optional outputs unknown, never zero');
 await capture('desktop-partial','3. Hasil dan kandidat perawatan');
 // Known INCI string shared by every catalog entry, to exercise no-match state.
 await allergy().fill('aqua');await submit();
 assert((await text()).includes('Belum ada kandidat yang lolos.'),'catalog: no-match state has recovery text');
 await capture('desktop-no-candidates','Rutinitas yang lolos filter');await allergy().fill('');
 for(const [file,expected] of [['dark.png','Foto terlalu gelap'],['small.png','Sisi terpendek foto minimal'],['broken.png','Foto tidak dapat dibaca']]){
  await image(file);await rerun(()=>button().click());
  assert((await text()).includes('Analisis belum selesai:')&&(await text()).includes(expected),`error: ${file} rejected with recovery`);
  assert(await page.getByRole('heading',{name:'3. Hasil dan kandidat perawatan',exact:true}).count()===0,`error: ${file} does not retain old results`);
 }
 await capture('desktop-invalid-image','2. Enam pertanyaan singkat');
 await rerun(()=>page.getByText('Model lokal',{exact:true}).click());await image('synthetic.png');await rerun(()=>button().click());
 assert((await text()).includes('Model jerawat belum ada')&&!(await text()).includes('HASIL SIMULASI'),'model: missing required weights error without simulation fallback');
 await capture('desktop-missing-model','2. Enam pertanyaan singkat');
 await rerun(()=>page.getByText('Simulasi',{exact:true}).click());
 for(const viewport of [{width:390,height:844},{width:768,height:1024},{width:375,height:812}]){
  await page.setViewportSize(viewport);await page.reload({waitUntil:'networkidle'});
  await page.getByRole('heading',{name:'Analisis kulit',exact:true}).waitFor();await stable();
  const prefix=`${viewport.width}`;await capture(`${prefix}-empty`);await audit(`${prefix}-empty`);
  report.metrics.push({state:`${prefix}-empty`,...await page.evaluate(()=>window.qaPerf)});
  await image('synthetic.png');await scenario('Model opsional belum tersedia');await submit();
  await capture(`${prefix}-result`,'3. Hasil dan kandidat perawatan');await audit(`${prefix}-result`);
  await page.getByTestId('stMetric').first().evaluate(el=>el.scrollIntoView({block:'start'}));
  await waitForVisuals(page);
  await page.screenshot({path:path.join(output,`${prefix}-metrics.png`)});
  report.captures.push({name:`${prefix}-metrics`,viewport:`${viewport.width}x${viewport.height}`});
  await capture(`${prefix}-routine`,'Rutinitas yang lolos filter');
  if(viewport.width===390){
   // Use one locator throughout; inspect actual checked state before/after, then verify server output.
   const check=checkbox('3. Sedang hamil');
   for(let iteration=0;iteration<5;iteration++){
    const before=await check.isChecked();await check.focus();
    assert(await check.evaluate(el=>el===document.activeElement),`keyboard ${iteration+1}: checkbox focus`);
    await page.keyboard.press('Space');
    await page.waitForFunction(expected=>document.querySelector('input[aria-label="3. Sedang hamil"]')?.checked===expected,!before);
    const after=await check.isChecked();report.keyboard.push({iteration:iteration+1,before,after});
    assert(after===!before,`keyboard ${iteration+1}: Space toggles checked state`);
   }
   await capture('390-keyboard-focus','2. Enam pertanyaan singkat');
   await check.focus();await page.keyboard.press('Tab');
   assert(await checkbox('4. Sedang menyusui').evaluate(el=>el===document.activeElement),'keyboard: Tab follows pregnancy to breastfeeding');
   await page.keyboard.press('Tab');
   assert(await checkbox('5. Kulit mudah iritasi atau perih').evaluate(el=>el===document.activeElement),'keyboard: Tab reaches sensitivity');
   await page.keyboard.press('Tab');
   assert(await allergy().evaluate(el=>el===document.activeElement),'keyboard: Tab reaches allergy input');
   await page.keyboard.type('niacinamide');await page.keyboard.press('Tab');
   assert(await button().evaluate(el=>el===document.activeElement),'keyboard: Tab reaches submit');
   await rerun(()=>page.keyboard.press('Enter'));
   assert((await text()).includes('Hamil/menyusui:')&&await page.getByText('Treatment opsional',{exact:true}).count()===0,'keyboard: checked pregnancy reaches rule engine on Enter submit');
   assert((await text()).includes('Sensatia Botanicals Unscented Soapless Facial Cleanser'),'keyboard: typed allergy reaches rule engine');
   const age=page.getByTestId('stNumberInput').locator('input');
   await age.focus();await page.keyboard.press('ArrowUp');
   assert(await age.inputValue()==='21','keyboard: age responds to ArrowUp');
   await page.keyboard.press('ArrowDown');
   assert(await age.inputValue()==='20','keyboard: age responds to ArrowDown');
   await page.getByTestId('stSelectbox').last().getByRole('combobox').focus();await page.keyboard.press('ArrowDown');
   await page.getByRole('option',{name:'Kering atau terasa tertarik',exact:true}).waitFor();
   await page.keyboard.press('ArrowDown');
   await page.waitForFunction(()=>[...document.querySelectorAll('[role="option"]')].some(el=>el.textContent==='Kering atau terasa tertarik'&&el.getAttribute('aria-selected')==='true'));
   await page.keyboard.press('Enter');
   report.skinSelectionBeforeSubmit=await page.getByTestId('stSelectbox').last().innerText();
   await button().focus();await rerun(()=>page.keyboard.press('Enter'));
   report.skinSelectionAfterSubmit=await page.getByTestId('stMetricValue').first().innerText();
   assert((await page.getByTestId('stMetricValue').first().innerText())==='Kering','keyboard: skin dropdown selection submitted');
   await capture('390-keyboard-result','3. Hasil dan kandidat perawatan');
   report.metrics.push({state:'mobile-after-interactions',...await page.evaluate(()=>window.qaPerf)});
  }
 }
 assert(report.errors.length===0,'browser: no uncaught JavaScript errors');
 assert(report.consoleErrors.length===0,'browser: no console errors');
 assert(report.httpErrors.length===0,'browser: no HTTP 4xx/5xx');
 assert(report.requestFailures.length===0,'browser: no failed HTTP requests');
 report.status='pass';
})().catch(e=>{report.status='fail';report.failure=e.stack;console.error(e);process.exitCode=1}).finally(async()=>{
 report.finishedAt=new Date().toISOString();
 fs.writeFileSync(path.join(output,'browser-results.json'),JSON.stringify(report,null,2));
 if(browser)await browser.close();
});
