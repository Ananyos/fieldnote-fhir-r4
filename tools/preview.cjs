const {chromium}=require('playwright');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env['ProgramFiles(x86)']+'\\Microsoft\\Edge\\Application\\msedge.exe',headless:true});
 try{
 const page=await browser.newPage({viewport:{width:1280,height:1050},deviceScaleFactor:1});
 await page.goto(process.env.FIELDNOTE_URL || 'http://127.0.0.1:8765');
 await page.getByRole('heading',{name:'Blood pressure',exact:true}).waitFor();
 await page.getByText('Export matches validated bundle').waitFor();
 await page.locator('.fields').getByText('payload.systolic').waitFor();
 await page.getByRole('button',{name:'Encounter/evt-002',exact:true}).click();
 await page.locator('#trace').filter({hasText:'Encounter/evt-002'}).waitFor();
 await page.getByRole('button',{name:'Patient/demo-01',exact:true}).click();
 await page.locator('#title').filter({hasText:'Patient registration'}).waitFor();
 await page.locator('#rows button').filter({hasText:'Blood pressure'}).first().click();
 await page.locator('#trace').filter({hasText:'Observation/evt-004'}).waitFor();
 await page.screenshot({path:'outputs/explorer.png',fullPage:true});
 await page.getByRole('button',{name:'FHIR JSON',exact:true}).click();
 await page.locator('#content pre').filter({hasText:'mm[Hg]'}).waitFor();
 await page.locator('#patient').selectOption('demo-02');
 await page.locator('#trace').filter({hasText:'evt-014'}).waitFor();
 await page.getByText('Run education query').click();
 await page.locator('#status').filter({hasText:'HTTP 200'}).waitFor();
 await page.getByText('Try research purpose').click();
 await page.locator('#status').filter({hasText:'HTTP 403'}).waitFor();
 console.log('Browser verified participant switch, FHIR JSON, allowed and denied searches.');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})

