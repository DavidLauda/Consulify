const {chromium}=require('playwright');
const fs=require('node:fs');
const path=require('node:path');
const {waitForVisuals}=require('./browser_helpers.cjs');
const qa=__dirname;
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true});
 const report={tests:[],fixture:'Constant-color non-face PNGs and a synthetic PNG padded in memory. No real inference.',limitBytes:10000000};
 const assert=(ok,name)=>{if(!ok)throw Error(name);report.tests.push(name);console.log('PASS',name)};
 const newPage=async()=>{
  const page=await browser.newPage({viewport:{width:1440,height:900},reducedMotion:'reduce'});
  await page.goto(process.env.SKIN_CV_URL||'http://127.0.0.1:8502');
  await page.getByRole('heading',{name:'Analisis kulit',exact:true}).waitFor();
  await page.waitForFunction(()=>document.querySelector('[data-testid="stApp"]')?.getAttribute('data-test-script-state')==='notRunning');
  await waitForVisuals(page);
  return page;
 };
 try{
  for(const [name,accepted] of [['exact-20mp.png',true],['over-20mp.png',false]]){
   const page=await newPage();
   await page.locator('input[type=file]').setInputFiles(path.join(qa,'fixtures',name));
   await page.getByRole('button',{name:'Analisis',exact:true}).click();
   if(accepted){
    await page.getByRole('heading',{name:'Rutinitas yang lolos filter',exact:true}).waitFor();
    assert((await page.locator('body').innerText()).includes('HASIL SIMULASI'),'Exactly 20,000,000 pixels accepted for simulation');
   }else{
    const message=page.getByText(/Analisis belum selesai: Resolusi foto maksimal 20 megapiksel/);
    await message.waitFor();await message.scrollIntoViewIfNeeded();await waitForVisuals(page);
    assert(await message.isVisible(),'20,005,000 pixels rejected with resize guidance');
    await page.screenshot({path:path.join(qa,'latest-c/limits-resolution.png')});
   }
   await page.close();
  }
  const synthetic=fs.readFileSync(path.join(qa,'fixtures/synthetic.png'));
  for(const [bytes,accepted] of [[report.limitBytes,true],[report.limitBytes+1,false]]){
   const page=await newPage();const buffer=Buffer.alloc(bytes);synthetic.copy(buffer);
   await page.locator('input[type=file]').setInputFiles({name:`synthetic-${bytes}.png`,mimeType:'image/png',buffer});
   if(accepted){
    await page.getByRole('button',{name:'Analisis',exact:true}).click();
    await page.getByRole('heading',{name:'Rutinitas yang lolos filter',exact:true}).waitFor();
    assert((await page.locator('body').innerText()).includes('HASIL SIMULASI'),'Exactly 10,000,000 bytes (10 MB) accepted for simulation');
   }else{
    const message=page.getByText('Ukuran foto maksimal 10 MB (10.000.000 byte). Kecilkan foto lalu unggah ulang.',{exact:true});
    await message.waitFor();await message.scrollIntoViewIfNeeded();await waitForVisuals(page);
    assert(await message.isVisible()&&await page.getByRole('button',{name:'Analisis',exact:true}).isDisabled(),'10,000,001 bytes rejected immediately; Analisis stays disabled');
    await page.screenshot({path:path.join(qa,'latest-c/limits-upload.png')});
   }
   await page.close();
  }
  report.status='pass';
 }catch(e){report.status='fail';report.failure=e.stack;throw e}
 finally{report.finishedAt=new Date().toISOString();fs.writeFileSync(path.join(qa,'latest-c/limits-results.json'),JSON.stringify(report,null,2));await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
