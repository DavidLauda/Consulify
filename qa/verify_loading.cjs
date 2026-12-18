// Run against qa/slow_simulation.py on 8503, not the normal app server.
const {chromium}=require('playwright');
const fs=require('node:fs');
const path=require('node:path');
const {waitForVisuals}=require('./browser_helpers.cjs');
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true});
 const report={harness:'qa/slow_simulation.py; 2 seconds of synthetic delay; not a performance measurement',tests:[]};
 try{
  const p=await browser.newPage({viewport:{width:1440,height:900},reducedMotion:'reduce'});
  await p.goto(process.env.SKIN_CV_LOADING_URL||'http://127.0.0.1:8503');
  await p.getByRole('heading',{name:'Analisis kulit',exact:true}).waitFor();
  await p.locator('input[type=file]').setInputFiles(path.join(__dirname,'fixtures/synthetic.png'));
  await p.getByRole('button',{name:'Analisis',exact:true}).click();
  const spinner=p.getByText('Memproses foto dan menyaring katalog…',{exact:true});
  await spinner.waitFor();await spinner.scrollIntoViewIfNeeded();
  if(!await spinner.isVisible())throw Error('Spinner not visible');
  await waitForVisuals(p);
  report.tests.push('Controlled loading: progress text visible while simulation is delayed');
  await p.screenshot({path:path.join(__dirname,'latest-c/loading-controlled.png')});
  await p.getByRole('heading',{name:'Rutinitas yang lolos filter',exact:true}).waitFor();
  report.tests.push('Controlled loading: transitions to completed results');
  await p.getByRole('radio',{name:'Simulasi',exact:true}).focus();await p.keyboard.press('ArrowRight');
  await p.getByText('Mode model lokal memerlukan acne.pt dari Jalur A. Model tipe kulit dan flek bersifat opsional.',{exact:true}).waitFor();
  report.tests.push('Keyboard: ArrowRight switches source radio to Model lokal');
  await p.getByRole('button',{name:'Analisis',exact:true}).click();
  await p.getByText(/Analisis belum selesai: Model jerawat belum ada/).waitFor();
  report.tests.push('Keyboard-selected model source actually reaches missing-weight error');
  report.status='pass';
 }catch(e){report.status='fail';report.error=e.stack;throw e}
 finally{
  report.finishedAt=new Date().toISOString();
  fs.writeFileSync(path.join(__dirname,'latest-c/loading-results.json'),JSON.stringify(report,null,2));
  console.log(JSON.stringify(report,null,2));await browser.close();
 }
})().catch(e=>{console.error(e);process.exitCode=1});
