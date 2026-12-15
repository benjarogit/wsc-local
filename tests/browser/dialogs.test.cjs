const {test,before,after}=require('node:test');
const assert=require('node:assert/strict');
const {chromium}=require('playwright');
const {spawn}=require('node:child_process');
const fs=require('node:fs');const os=require('node:os');const path=require('node:path');const net=require('node:net');
let browser,server,base,temp;
before(async()=>{
 temp=fs.mkdtempSync(path.join(os.tmpdir(),'wsc-ui-'));
 const socket=net.createServer();await new Promise(r=>socket.listen(0,'127.0.0.1',r));const port=socket.address().port;await new Promise(r=>socket.close(r));base=`http://127.0.0.1:${port}`;
 server=spawn(process.env.PYTHON || (process.platform==='win32'?'python':'python3'),['scripts/panel_server.py'],{cwd:path.resolve(__dirname,'../..'),env:{...process.env,PANEL_PORT:String(port),WSC_LOCAL_HOME:temp,XDG_CONFIG_HOME:temp},stdio:'ignore'});
 let ready=false;for(let i=0;i<100;i++){try{if((await fetch(base+'/api/version')).ok){ready=true;break;}}catch{}await new Promise(r=>setTimeout(r,50));}assert.ok(ready,'Isolated dashboard server must start');
 browser=await chromium.launch({headless:true,...(process.env.WSC_TEST_BROWSER?{executablePath:process.env.WSC_TEST_BROWSER}:{})});
});
after(async()=>{await browser?.close();server?.kill();if(server)await new Promise(r=>{if(server.exitCode!==null)return r();server.once('exit',r)});fs.rmSync(temp,{recursive:true,force:true});});
async function fixture(options={}){
 const context=await browser.newContext({viewport:{width:1440,height:1000},colorScheme:'light',locale:options.browserLocale || 'de-DE'});const page=await context.newPage();const calls=[],errors=[];let removed=false,recovery=false,upgraded=false,restarted=false,updatePolls=0;const jobs=new Map();
 page.on('pageerror',e=>errors.push(e.message));page.on('dialog',d=>{errors.push('Native browser dialog: '+d.type());d.dismiss();});
 await page.route('**/api/**',async route=>{
  const req=route.request(),url=new URL(req.url());let data={};let status=200;
  if(url.pathname==='/api/instances')data={items:removed?[]:[{name:'e2e-project',suite:'6.3',php:'8.5',webserver:'nginx-php-fpm',database:options.database,url:options.projectUrl || 'https://e2e-project.localhost:8081',running:!options.prepared,site_ready:!options.prepared,files_available:!options.prepared,core_available:!!options.prepared,experimental:true,tls_enabled:true,recovery_enabled:recovery,installation:{state:options.prepared?'prepared':'ready'},services:[{name:'web',state:'running'},{name:'php',state:'running'},{name:'database',state:'running'}],code:options.code || {enabled:false,git_available:true,gh_available:true,gh_authenticated:false,signup_url:'https://github.com/signup',worktrees:[]}}]};
  else if(url.pathname==='/api/system')data={ready:!options.missingHost,host:{label:options.hostLabel || 'Test Linux',architecture:'x64',kind:options.hostKind || 'linux'},checks:[],installation:{supported:true,steps:['Install packages'],command:'bash ./setup.sh --install-deps'}};
  else if(url.pathname==='/api/updates'){
   if(options.updatesOffline)return route.fulfill({status:503,contentType:'application/json',body:JSON.stringify({error:'GitHub offline',guide:{steps:['Download the release ZIP']}})});
   data={current:upgraded?'1.2.1':'1.2.0',latest:options.updatesAvailable?'1.2.1':'1.2.0',available:!!options.updatesAvailable&&!upgraded,can_apply:!!options.updatesAvailable&&!options.updatesBlocked&&!upgraded,problems:options.updatesBlocked?['Lokale Codeänderungen gefunden. Sichere sie und nutze die Anleitung.']:[],mode:'git',release_url:'https://github.com/benjarogit/wsc-local/releases/tag/v1.2.1',notes:'Release notes',guide:{steps:['Lokale Codeänderungen separat sichern oder committen. Keine Dateien oder Änderungen löschen.']},state:{}};
   if(options.updatesMismatch){data.runtime_mismatch={files:'1.2.1',running:'1.2.0'};data.can_apply=false;}
   if(options.updatesStale){data={...data,current:'1.2.1',latest:'1.2.1',available:false,can_apply:false,runtime_mismatch:{files:'1.2.1',running:'1.2.0'}};}
  }else if(url.pathname==='/api/updates/apply'){
   calls.push({action:'self_update',...req.postDataJSON()});data={update_id:'update-1',target:'1.2.1'};status=202;
  }else if(url.pathname==='/api/updates/state'){
   updatePolls++;
   if(options.updatesFail)data={phase:'rolled_back',error:'Das neue Dashboard konnte nicht starten. Der bisherige Programmstand wurde wiederhergestellt.'};
   else if(updatePolls===2)return route.abort('connectionrefused');
   else{upgraded=updatePolls>=3;data={phase:upgraded?'done':'installing',target:'1.2.1'};}
  }else if(url.pathname==='/api/server/restart'){calls.push({action:'restart'});restarted=true;data={ok:true};status=202;}
  else if(url.pathname==='/api/version')data={version:restarted?'restarted-build':'updated-build',release_version:(upgraded||restarted)?'1.2.1':'1.2.0'};
  else if(url.pathname==='/api/catalog')data={profiles:options.profiles || []};
  else if(url.pathname.endsWith('/snapshots'))data={items:[{name:'20261028_120000'}]};
  else if(url.pathname.endsWith('/exports'))data={items:[{name:'e2e-project-20261028_120000.tar.gz',size:1024}]};
  else if(url.pathname.endsWith('/acp-login')||url.pathname==='/api/system/install'){
   const action=url.pathname.endsWith('/acp-login')?'acp_login':'host_install';calls.push({action});const id=String(jobs.size+1).padStart(32,'0');jobs.set(id,{action,polls:0});data={job_id:id,name:'e2e-project',action};status=202;
  }else if(url.pathname==='/api/workbench'){
   const body=req.postDataJSON();calls.push(body);
   if(body.action==='uploads_preview')data={ok:true,output:'upload_max_filesize = 256M\npost_max_size = 320M'};
   else{const id=String(jobs.size+1).padStart(32,'0');const error=body.action==='install'&&![...jobs.values()].some(job=>job.action==='install')?options.firstInstallError:undefined;jobs.set(id,{action:body.action,polls:0,error});if(options.dropResponse){options.dropResponse=false;return route.abort('connectionaborted');}data={job_id:id,name:body.name,action:body.action};status=202;}
  }else if(url.pathname==='/api/jobs')data={items:[...jobs.entries()].map(([job_id,job])=>({job_id,action:job.action,name:'e2e-project',state:job.polls>=2?'done':'running'}))};
  else if(url.pathname.startsWith('/api/jobs/')){
   const job=jobs.get(url.pathname.split('/').pop());job.polls++;const done=job.polls>=2;
   if(done&&job.action==='remove')removed=true;if(done&&job.action==='recovery_install')recovery=true;if(done&&job.action==='recovery_remove')recovery=false;
   data={name:'e2e-project',action:job.action,state:done?'done':'running',stage:'Sicherung und Werkzeug werden vorbereitet',output:'Sicherung: /isolated/snapshot\nhttps://manual.woltlab.com/de/',error:'',result:job.action==='acp_login'?{url:(options.projectUrl || 'https://e2e-project.localhost:8081')+'/wsc-local-acp-test.php',token:'one-use-token'}:{completed:true}};if(done&&job.action==='host_install')options.missingHost=false;if(options.failAcp&&job.action==='acp_login'){data.state='failed';data.error='Admin password changed';}
   if(done&&job.error){data.state='failed';data.error=job.error;}
   if(done&&options.failSnapshotRestart&&job.action==='snapshot'){
    const networkFailure=options.failSnapshotRestart==='network';
    data.state='failed';
    data.error=[
     'Snapshot ohne Copy-on-Write (geschätzt): 1.0 MiB. Am Ziel frei: 10.0 MiB.',
     'Fehler: Sicherung erstellt: /isolated/snapshot',
     'Der vorherige Projektzustand konnte nicht wiederhergestellt werden.',
     networkFailure
      ? 'Docker hat im Standard-Adresspool keine freien Subnetze. Prüfe die Docker-Netze und versuche es danach mit demselben Projekt erneut.'
      : 'Ein lokaler Projektport ist belegt. Projekte mit HTTPS auf Port 443 behalten ihre Portzuordnung.',
     'runtime.log: /isolated/runtime.log',
     '',
     networkFailure?'all predefined address pools have been fully subnetted':'bind: address already in use',
    ].join('\n');
   }
  }else if(url.pathname.endsWith('/recovery'))data={url:'https://e2e-project.localhost:8081/wsc-recovery.php',directory:'/isolated/project/site'};
  else if(url.pathname.endsWith('/credentials'))data={admin:{username:options.username||'admin',email:'admin@example.test',password:options.password||'test-password'},database:{host:'database',name:'woltlab',username:'wsc',password:'test-db-password'}};
  else if(url.pathname.endsWith('/installed'))data={ready:true,reason:'',packages:[{identifier:'com.woltlab.wcf',name:'WoltLab Suite Core',version:'6.2.8',author:'WoltLab GmbH',application:true}],styles:[{identifier:'com.woltlab.wcf.style',name:'Core Stil',version:'6.0.0',author:'',default:true,disabled:false},{identifier:'com.example.meer',name:'Meer',version:'1.0.0',author:'',default:false,disabled:false}]};
  else return route.fulfill({status:404,contentType:'application/json',body:JSON.stringify({error:'Unmocked route '+url.pathname})});
  return route.fulfill({status,contentType:'application/json',body:JSON.stringify(data)});
 });
 await page.goto(base,{waitUntil:'networkidle'});const card=page.locator('[data-project=e2e-project]');await card.waitFor();await card.locator('[data-project-open]').first().click();await card.locator('[data-tab=tools]').click();
 return {context,page,card,calls,errors};
}
async function completed(page){await page.waitForFunction(()=>!document.querySelector('#operation-result').hidden);assert.equal(await page.locator('#operation-result').evaluate(e=>e.classList.contains('error')),false);await page.waitForFunction(()=>document.querySelector('#operation-status').hidden);}

for(const [language,failure] of [['de','port'],['en','port'],['en','network']])test(`verified snapshot and failed ${failure} restart are both visible in ${language}`,async()=>{
 const {context,page,card,calls,errors}=await fixture({failSnapshotRestart:failure});
 try{
  if(language==='en'){
   await page.locator('#language-toggle').click();
   await page.waitForFunction(()=>document.documentElement.lang==='en');
  }
  await card.locator('[data-tab=backups]').click();
  await card.locator('[data-action=snapshot]').click();
  await page.locator('#action-accept').click();
  const result=page.locator('#operation-result.error');
  await result.waitFor({state:'visible'});
  const message=await page.locator('#output').textContent();
  assert.ok(message.includes(language==='en'?'Backup created: /isolated/snapshot':'Sicherung erstellt: /isolated/snapshot'));
  assert.ok(message.includes(language==='en'?'The previous project state could not be restored.':'Der vorherige Projektzustand konnte nicht wiederhergestellt werden.'));
  assert.ok(message.includes(language==='en'?'Free space at destination: 10.0 MiB.':'Am Ziel frei: 10.0 MiB.'));
  assert.match(message,/runtime.log: \/isolated\/runtime.log/);
  if(failure==='network'){
   assert.match(message,/Docker has no free subnets in its default address pool/);
   assert.match(message,/all predefined address pools have been fully subnetted/);
  }else{
   assert.ok(message.includes(language==='en'?'Projects using HTTPS on port 443 keep their port assignment.':'Projekte mit HTTPS auf Port 443 behalten ihre Portzuordnung.'));
   assert.match(message,/bind: address already in use/);
  }
  assert.equal(calls.filter(item=>item.action==='snapshot').length,1);
  assert.deepEqual(errors,[]);
 }finally{await context.close();}
});

test('contextual help, keyboard dismissal, and theme icons persist',async()=>{const {context,page,errors}=await fixture();await page.locator('[data-info=recovery]').click();await page.locator('#action-dialog').waitFor({state:'visible'});assert.match(await page.locator('#action-heading').innerText(),/Recovery/);await page.keyboard.press('Escape');assert.equal(await page.locator('[data-info=recovery]').evaluate(e=>e===document.activeElement),true);assert.equal(await page.locator('.theme-switch select, .header-controls [data-info=theme]').count(),0);assert.equal(await page.locator('.theme-switch button').count(),3);await page.locator('[data-color-mode=dark]').click();assert.equal(await page.locator('[data-color-mode=dark]').getAttribute('aria-pressed'),'true');assert.equal(await page.locator('html').getAttribute('data-theme'),'dark');await page.reload({waitUntil:'networkidle'});assert.equal(await page.locator('[data-color-mode=dark]').getAttribute('aria-pressed'),'true');await page.locator('[data-color-mode=system]').click();await page.emulateMedia({colorScheme:'light'});await page.waitForFunction(()=>document.documentElement.dataset.theme==='light');assert.equal(await page.locator('html').getAttribute('data-theme'),'light');await page.emulateMedia({colorScheme:'dark'});await page.waitForFunction(()=>document.documentElement.dataset.theme==='dark');assert.equal(await page.locator('html').getAttribute('data-theme'),'dark');await page.locator('[data-color-mode=light]').focus();await page.keyboard.press('Enter');assert.equal(await page.locator('html').getAttribute('data-theme'),'light');await page.setViewportSize({width:390,height:844});await page.waitForFunction(()=>document.documentElement.scrollWidth<=innerWidth);assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);assert.deepEqual(errors,[]);await context.close();});

for(const action of ['guide_domain','guide_directory','guide_migration','recovery_install','recovery_remove'])test(`${action}: modal confirmation, background status, explained result`,async()=>{const {context,page,card,calls,errors}=await fixture();if(action==='recovery_remove'){await card.locator('[data-action=recovery_install]').click();await page.locator('#action-accept').click();await completed(page);await page.locator('#action-dialog').waitFor({state:'visible'});await page.locator('#action-accept').click();}
 await card.locator(`[data-action=${action}]`).click();await page.locator('#action-dialog').waitFor({state:'visible'});await page.locator('#action-cancel').click();assert.equal(calls.filter(c=>c.action===action).length,0);
 await card.locator(`[data-action=${action}]`).click();await page.locator('#action-accept').click();await page.locator('#operation-status').waitFor({state:'visible'});if(action==='guide_domain')await page.reload({waitUntil:'networkidle'});await completed(page);
 if(action!=='recovery_remove'){await page.locator('#action-dialog').waitFor({state:'visible'});assert.ok((await page.locator('#action-description').innerText()).length>40);if(action==='guide_migration')assert.equal(await page.locator('#action-content a[download]').count(),1);await page.locator('#action-accept').click();}
 assert.equal(calls.filter(c=>c.action===action).length,1);assert.deepEqual(errors,[]);await context.close();});

test('delete requires matching project name in the modal',async()=>{const {context,page,card,calls,errors}=await fixture();await card.locator('[data-action=remove]').click();await page.locator('#action-input').fill('wrong');await page.locator('#action-accept').click();assert.equal(await page.locator('#action-input-error').isVisible(),true);assert.equal(calls.length,0);await page.locator('#action-input').fill('e2e-project');await page.locator('#action-accept').click();await completed(page);await card.waitFor({state:'detached'});assert.equal(calls[0].action,'remove');assert.deepEqual(errors,[]);await context.close();});

test('unknown database profiles never display as MariaDB',async()=>{
 const {context,page,card,errors}=await fixture({database:'future'});
 try {
  await card.locator('[data-tab=services]').click();
  assert.match(await card.locator('[data-panel=services]').innerText(),/Unbekanntes Datenbankprofil/);
  assert.doesNotMatch(await card.innerText(),/MariaDB/);
  await page.locator('#language-toggle').click();
  await page.waitForFunction(()=>document.documentElement.lang==='en');
  await card.locator('[data-tab=services]').click({timeout:3000});
  assert.match(await card.locator('[data-panel=services]').innerText(),/Unknown database profile/);
  assert.deepEqual(errors,[]);
 }finally{await context.close();}
});

test('the 6.3 hint follows the catalogue minimum in both languages', async () => {
 const {context,page,errors}=await fixture({profiles:[{suite:'6.3',php_min:'8.4.31',php_choices:['8.5','8.6']}]});
 try {
  for(const [language,expected] of [['de','PHP ab 8.4.31.'],['en','PHP 8.4.31 or later.']]){
   if(language==='en'){
    await page.locator('#language-toggle').click();
    await page.waitForFunction(()=>document.documentElement.lang==='en');
    await page.waitForLoadState('networkidle');
   }
   await page.locator('[data-create-open]:visible').first().click({timeout:3000});
   await page.locator('#suite-version').selectOption('6.3',{timeout:3000});
   assert.ok((await page.locator('#suite-hint').innerText()).includes(expected));
   assert.deepEqual(await page.locator('#php-version option').evaluateAll(items=>items.map(item=>item.value)),['8.5','8.6']);
   await page.locator('#suite-version').selectOption('6.2');
   assert.doesNotMatch(await page.locator('#suite-hint').innerText(),/8\.4\.31/);
   await page.keyboard.press('Escape');
  }
  assert.deepEqual(errors,[]);
 }finally{await context.close();}
});

test('upload dialog validates size and shows a separate change preview',async()=>{const {context,page,card,calls,errors}=await fixture();await card.locator('[data-action=uploads]').click();await page.locator('#action-input').fill('invalid');await page.locator('#action-accept').click();assert.equal(await page.locator('#action-input-error').isVisible(),true);assert.equal(calls.length,0);await page.locator('#action-input').fill('256M');await page.locator('#action-accept').click();await page.locator('.change-preview').waitFor();assert.match(await page.locator('.change-preview').innerText(),/upload_max_filesize/);await page.locator('#action-accept').click();await page.waitForFunction(()=>document.querySelector('#operation-status').hidden);assert.deepEqual(calls.map(c=>c.action),['uploads_preview','uploads_apply']);assert.deepEqual(errors,[]);await context.close();});

 test('reload discovers a started tool even when its initial response was lost',async()=>{const {context,page,card,errors}=await fixture({dropResponse:true});await card.locator('[data-action=guide_directory]').click();await page.locator('#action-accept').click();await page.waitForFunction(()=>document.querySelector('#operation-result').classList.contains('error'));await page.reload({waitUntil:'networkidle'});await page.locator('#action-dialog').waitFor({state:'visible'});assert.match(await page.locator('#action-heading').innerText(),/Sicherung erstellt/);await page.locator('#action-accept').click();assert.deepEqual(errors,[]);await context.close();});

test('German is default; English persists and leaves credentials untouched',async()=>{
 const username='Sicherung erstellen',password='Projekt vorbereiten " <&';
 const {context,page,card,calls,errors}=await fixture({browserLocale:'en-US',username,password});
 assert.equal(await page.locator('html').getAttribute('lang'),'de');
 await page.locator('#language-toggle').click();await page.waitForFunction(()=>document.documentElement.lang==='en');await page.waitForLoadState('networkidle');
 assert.equal(await page.locator('#page-title').innerText(),'Your WoltLab projects');
 await card.locator('[data-tab=tools]').waitFor({state:'visible'});
 assert.match(await card.locator('[data-panel=tools]').innerText(),/Diagnostics and settings/);
 await card.locator('[data-action=guide_domain]').click();assert.equal(await page.locator('#action-heading').innerText(),'Prepare a domain change');await page.locator('#action-cancel').click();assert.equal(calls.length,0);
 await card.locator('[data-tab=credentials]').click();await card.locator('.credential-grid').first().waitFor();
 assert.equal(await card.locator('.credential-grid dd span').first().innerText(),username);
 assert.equal(await card.locator('.credential-value input').first().inputValue(),password);
 await page.reload({waitUntil:'networkidle'});assert.equal(await page.locator('html').getAttribute('lang'),'en');
 await page.locator('#language-toggle').click();await page.waitForFunction(()=>document.documentElement.lang==='de');assert.equal(await page.locator('#page-title').innerText(),'Deine WoltLab-Projekte');assert.deepEqual(errors,[]);await context.close();
});

test('language is an icon switch with an explicit saved state',async()=>{const {context,page}=await fixture();const button=page.locator('#language-toggle');assert.equal(await button.getAttribute('role'),'switch');assert.equal(await button.getAttribute('aria-checked'),'false');assert.equal(await button.locator('use').getAttribute('href'),'/icons.svg#globe');await button.click();await page.waitForFunction(()=>document.documentElement.lang==='en');assert.equal(await button.getAttribute('aria-checked'),'true');await context.close();});

for (const projectUrl of ['https://e2e-project.localhost:8081', 'https://127.0.0.2']) {
 test('Website and one-use ACP POST use ' + projectUrl, async () => {
  const {context,page,card,errors}=await fixture({projectUrl});
  try {
   assert.equal(await card.getByRole('link',{name:'Website öffnen'}).getAttribute('href'),projectUrl+'/');
   let posted;
   await context.route('**/wsc-local-acp-test.php',async route=>{
    posted=route.request();
    await route.fulfill({body:'ACP session received',contentType:'text/plain'});
   });
   const popupPromise=page.waitForEvent('popup');
   await card.locator('[data-action=acp_login]').click();
   const popup=await popupPromise;
   await popup.waitForURL(projectUrl+'/wsc-local-acp-test.php',{timeout:5000});
   assert.equal(posted.method(),'POST');
   assert.equal(posted.postData(),'token=one-use-token');
   assert.equal(posted.url(),projectUrl+'/wsc-local-acp-test.php');
   assert.deepEqual(errors,[]);
  } finally {await context.close();}
 });

 test('Failed login offers the manual ACP link for ' + projectUrl,async()=>{
  const {context,page,card,errors}=await fixture({failAcp:true,projectUrl});
  try {
   await card.locator('[data-action=acp_login]').click();
   await page.locator('#action-dialog').waitFor({state:'visible'});
   assert.match(await page.locator('#action-description').innerText(),/password changed/);
   assert.equal(await page.locator('#action-content a').getAttribute('href'),projectUrl+'/acp/');
   assert.deepEqual(errors,[]);
  } finally {await context.close();}
 });
}


test('missing prerequisites require preview before launching the terminal',async()=>{const {context,page,calls,errors}=await fixture({missingHost:true});await page.locator('.app-nav [data-view=system]').click();await page.locator('[data-action=host_install]').click();assert.match(await page.locator('#action-content').innerText(),/Install packages/);await page.locator('#action-cancel').click();assert.equal(calls.length,0);await page.locator('[data-action=host_install]').click();await page.locator('#action-accept').click();await completed(page);assert.equal(calls[0].action,'host_install');assert.equal(await page.locator('[data-action=host_install]').count(),0);assert.deepEqual(errors,[]);await context.close();});

for(const language of ['de','en'])test(`automatic installation passes the selected ${language} dashboard language`,async()=>{const {context,page,card,calls,errors}=await fixture({prepared:true,browserLocale:'en-US'});if(language==='en'){await page.locator('#language-toggle').click();await page.waitForFunction(()=>document.documentElement.lang==='en');await page.waitForLoadState('networkidle');}await card.locator('[data-tab=credentials]').click();await card.locator('[data-action=install]').click();await page.locator('#operation-status').waitFor({state:'visible'});if(language==='en'){await page.locator('#language-toggle').click();await page.waitForFunction(()=>document.documentElement.lang==='de');await page.waitForLoadState('networkidle');}await completed(page);const install=calls.find(call=>call.action==='install');assert.ok(install);assert.equal(install.language,language);assert.equal(calls.filter(call=>call.action==='install').length,1);assert.deepEqual(errors,[]);await context.close();});

const networkFailures = [
 {name: 'exhausted pool', raw: 'all predefined address pools have been fully subnetted',
  german: 'Docker hat im Standard-Adresspool keine freien Subnetze. Prüfe die Docker-Netze und versuche es danach mit demselben Projekt erneut.',
  english: 'Docker has no free subnets in its default address pool. Check the Docker networks, then retry with the same project.'},
 {name: 'overlapping subnet', raw: 'Pool overlaps with other one on this address space',
  german: 'Das Docker-Subnetz überschneidet sich mit einem vorhandenen Netz. Prüfe die Adressbereiche und versuche es danach mit demselben Projekt erneut.',
  english: 'The Docker subnet overlaps with an existing network. Check the address ranges, then retry with the same project.'},
];
for (const [language, failure] of [['de', networkFailures[0]], ['en', networkFailures[0]], ['en', networkFailures[1]]]) {
 test(`Docker ${failure.name} remains retryable in ${language}`, async () => {
  const details = 'runtime.log: /isolated/logs/runtime.log\n' + failure.raw;
  const firstInstallError = 'Fehler: ' + failure.german + '\n' + details;
  const {context, page, card, calls, errors} = await fixture({prepared: true, firstInstallError});
  try {
   if (language === 'en') {
    await page.locator('#language-toggle').click();
    await page.waitForFunction(() => document.documentElement.lang === 'en');
   }
   await card.locator('[data-tab=credentials]').click();
   const install = card.locator('[data-action=install]');
   await install.click();
   const result = page.locator('#operation-result.error');
   await result.waitFor();
   const message = await result.textContent();
   const expected = language === 'en' ? 'Error: ' + failure.english : 'Fehler: ' + failure.german;
   assert.equal(message, expected + '\n' + details);
   await install.click();
   await completed(page);
   assert.deepEqual(calls.filter(call => call.action === 'install').map(call => call.name), ['e2e-project', 'e2e-project']);
   assert.deepEqual(errors, []);
  } finally {
   await context.close();
  }
 });
}

 test('update notice opens preview; cancel is harmless; restart reconnects without an old job',async()=>{const {context,page,calls,errors}=await fixture({updatesAvailable:true});await page.locator('#update-notice').waitFor({state:'visible'});await page.locator('#update-notice [data-view=updates]').click();await page.locator('#updates-install').click();await page.locator('#action-dialog').waitFor({state:'visible'});assert.match(await page.locator('#action-description').innerText(),/Prüfsummenkontrolle/);await page.locator('#action-cancel').click();assert.equal(calls.length,0);await page.locator('#updates-install').click();await page.locator('#action-accept').click();await page.waitForFunction(()=>location.search.includes('ui=updated-build'),{},{timeout:20000});await page.waitForFunction(()=>document.querySelector('#operation-result').textContent.includes('1.2.1'));assert.equal(calls.filter(call=>call.action==='self_update').length,1);assert.equal(calls[0].confirm,true);assert.equal(await page.locator('#update-notice').isVisible(),false);assert.deepEqual(errors,[]);await context.close();});
 test('local code changes offer manual instructions instead of overwrite',async()=>{const {context,page,calls,errors}=await fixture({updatesAvailable:true,updatesBlocked:true});await page.locator('.app-nav [data-view=updates]').click();await page.locator('#updates-status').waitFor();assert.equal(await page.locator('#updates-install').isDisabled(),true);assert.match(await page.locator('#updates-status').innerText(),/Codeänderungen/);await page.locator('#updates-guide').click();assert.match(await page.locator('#action-content').innerText(),/sichern oder committen/);assert.equal(calls.length,0);assert.deepEqual(errors,[]);await context.close();});
 test('offline update check keeps project controls usable and offers a guide',async()=>{const {context,page,card,errors}=await fixture({updatesOffline:true});await page.locator('.app-nav [data-view=updates]').click();await page.locator('#updates-guide').click();assert.match(await page.locator('#action-content').innerText(),/Download the release ZIP/);await page.locator('#action-accept').click();await page.locator('.app-nav [data-view=projects]').click();assert.equal(await card.locator('[data-action=stop]').isEnabled(),true);assert.deepEqual(errors,[]);await context.close();});
 test('runtime version mismatch asks for a dashboard restart and blocks the update',async()=>{const {context,page,calls,errors}=await fixture({updatesAvailable:true,updatesMismatch:true});await page.locator('.app-nav [data-view=updates]').click();await page.locator('#updates-status').waitFor();const text=await page.locator('#updates-status').innerText();assert.match(text,/Neustart erforderlich/);assert.match(text,/zuerst neu starten/);assert.match(text,/1\.2\.1/);assert.match(text,/1\.2\.0/);assert.equal(await page.locator('#updates-install').isDisabled(),true);assert.equal(await page.locator('#updates-restart').isVisible(),true);assert.equal(calls.length,0);await page.locator('#language-toggle').click();await page.waitForFunction(()=>document.documentElement.lang==='en');await page.locator('.app-nav [data-view=updates]').click();await page.waitForFunction(()=>document.querySelector('#updates-status').innerText.includes('Dashboard restart required'));assert.deepEqual(errors,[]);await context.close();});
 test('files that already match the release do not claim the old process is current',async()=>{const {context,page,calls,errors}=await fixture({updatesStale:true});await page.locator('.app-nav [data-view=updates]').click();await page.locator('#updates-status').waitFor();const text=await page.locator('#updates-status').innerText();assert.match(text,/liegt bereit/);assert.match(text,/Läuft: 1\.2\.0/);assert.match(text,/Dateien: 1\.2\.1/);assert.doesNotMatch(text,/ist aktuell/);assert.equal(await page.locator('#updates-install').isDisabled(),true);await page.locator('#updates-restart').click();await page.locator('#action-cancel').click();assert.equal(calls.filter(call=>call.action==='restart').length,0);await page.locator('#updates-restart').click();await page.locator('#action-accept').click();await page.waitForFunction(()=>location.search.includes('ui=restarted-build'),{},{timeout:20000});assert.equal(calls.filter(call=>call.action==='restart').length,1);assert.deepEqual(errors,[]);await context.close();});
 test('failed replacement shows the restored version without claiming update success',async()=>{const {context,page,errors}=await fixture({updatesAvailable:true,updatesFail:true});await page.locator('.app-nav [data-view=updates]').click();await page.locator('#updates-install').click();await page.locator('#action-accept').click();await page.waitForFunction(()=>document.querySelector('#operation-result').classList.contains('error'));assert.match(await page.locator('#operation-result').innerText(),/wiederhergestellt/);assert.equal(await page.locator('#operation-status').isVisible(),false);assert.deepEqual(errors,[]);await context.close();});
 test('English update instructions and narrow navigation remain usable',async()=>{const {context,page,errors}=await fixture({updatesAvailable:true,updatesBlocked:true});await page.locator('#language-toggle').click();await page.waitForFunction(()=>document.documentElement.lang==='en');await page.locator('.app-nav [data-view=updates]').click();assert.equal(await page.locator('#updates-heading').innerText(),'Update the Workbench');assert.match(await page.locator('#updates-status').innerText(),/Local code changes/);await page.locator('#updates-guide').click();assert.match(await page.locator('#action-content').innerText(),/Save or commit/);await page.keyboard.press('Escape');await page.setViewportSize({width:390,height:844});await page.waitForFunction(()=>document.documentElement.scrollWidth<=innerWidth);assert.deepEqual(errors,[]);await context.close();});

test('custom code tools stay optional and confirm before creating a repository',async()=>{
 const {context,page,card,calls,errors}=await fixture();
 assert.match(await card.locator('[data-panel=tools]').innerText(),/Eigener Code/);
 assert.equal(await card.locator('[data-action=code_init]').count(),1);
 assert.equal(await card.locator('[data-action=code_push]').count(),0);
 await card.locator('[data-action=code_init]').click();
 await page.locator('#action-dialog').waitFor({state:'visible'});
 await page.locator('#action-cancel').click();
 assert.equal(calls.filter(call=>call.action==='code_init').length,0);
 await card.locator('[data-action=code_init]').click();
 await page.locator('#action-accept').click();
 await completed(page);
 assert.equal(calls.filter(call=>call.action==='code_init').length,1);
 const enabled=await fixture({code:{enabled:true,path:'/isolated/project/code',git_available:true,gh_available:true,gh_authenticated:false,signup_url:'https://github.com/signup',github:null,worktrees:[],dirty:false}});
 assert.match(await enabled.card.locator('[data-panel=tools]').innerText(),/packages\/ und styles/);
 await enabled.card.locator('[data-info=code]').click();
 assert.match(await enabled.page.locator('#action-description').innerText(),/GitHub-Zugangsdaten/);
 assert.match(await enabled.page.locator('#action-content').innerText(),/cli\.github\.com/);
 await enabled.page.locator('#action-accept').click();
 await enabled.card.locator('[data-action=code_github_login]').click();
 assert.match(await enabled.page.locator('#action-description').innerText(),/GitHub-Zugangsdaten/);
 assert.match(await enabled.page.locator('#action-content').innerText(),/auf github\.com/);
 await enabled.page.locator('#action-cancel').click();
 assert.equal(enabled.calls.filter(call=>call.action==='code_github_login').length,0);
 assert.equal(await enabled.card.locator('[data-action=code_commit]').count(),1);
 assert.equal(await enabled.card.locator('[data-action=code_push]').isDisabled(),true);
 await enabled.card.locator('[data-action=code_push]').evaluate(button=>button.disabled=false);
 await enabled.card.locator('[data-action=code_push]').click();
 await enabled.page.locator('#action-dialog').waitFor({state:'visible'});
 await enabled.page.locator('#action-cancel').click();
 assert.equal(enabled.calls.filter(call=>call.action==='code_push').length,0);
 assert.deepEqual(errors,[]);
 assert.deepEqual(enabled.errors,[]);
 await context.close();
 await enabled.context.close();
});

test('custom code explains missing git and gh and where GitHub credentials are entered',async()=>{
 const missingGit=await fixture({code:{enabled:false,git_available:false,gh_available:false,gh_authenticated:false,signup_url:'https://github.com/signup',worktrees:[]}});
 const gitText=await missingGit.card.locator('[data-panel=tools]').innerText();
 assert.match(gitText,/Git merkt sich/);
 assert.match(gitText,/dritte Schritt/);
 await missingGit.card.locator('[data-info=code]').click();
 assert.match(await missingGit.page.locator('#action-content').innerText(),/nicht von selbst/);
 assert.match(await missingGit.page.locator('#action-content').innerText(),/cli\.github\.com/);
 await missingGit.page.locator('#action-accept').click();
 await missingGit.card.locator('[data-action=code_git_help]').click();
 await missingGit.page.locator('#action-dialog').waitFor({state:'visible'});
 const gitDialog=await missingGit.page.locator('#action-content').innerText();
 assert.match(gitDialog,/sudo apt install git/);
 assert.match(gitDialog,/sudo dnf install git/);
 assert.match(gitDialog,/sudo pacman -S git/);
 assert.equal(await missingGit.page.locator('#action-content a').getAttribute('href'),'https://git-scm.com/downloads');
 assert.match(gitDialog,/Workbench neu/);
 assert.doesNotMatch(gitDialog,/winget/);
 await missingGit.page.locator('#action-cancel').click();
 await missingGit.card.locator('[data-action=code_git_help]').click();
 await missingGit.page.locator('#action-accept').click();
 assert.equal(missingGit.calls.length,0);

 const missingGh=await fixture({code:{enabled:true,path:'/isolated/project/code',git_available:true,gh_available:false,gh_authenticated:false,signup_url:'https://github.com/signup',github:null,worktrees:[],dirty:false}});
 const ghText=await missingGh.card.locator('[data-panel=tools]').innerText();
 assert.match(ghText,/öffnet die Anmeldung/);
 assert.match(ghText,/Konto und Passwort/);
 assert.equal(await missingGh.card.locator('a[href="https://github.com/signup"]').count(),1);
 assert.equal(await missingGh.card.locator('[data-action=code_github_login]').isDisabled(),true);
 await missingGh.card.locator('[data-action=code_gh_help]').click();
 const ghDialog=await missingGh.page.locator('#action-dialog').innerText();
 assert.match(ghDialog,/GitHub-Zugangsdaten/);
 assert.match(ghDialog,/Nicht im Standard-Archiv/);
 assert.match(ghDialog,/sudo dnf install gh/);
 assert.match(ghDialog,/github-cli/);
 assert.equal(await missingGh.page.locator('#action-content a').getAttribute('href'),'https://cli.github.com/');
 await missingGh.page.locator('#action-cancel').click();
 assert.equal(missingGh.calls.filter(call=>call.action==='code_github_login').length,0);
 assert.equal(missingGh.calls.length,0);

 const ready=await fixture({code:{enabled:true,path:'/isolated/project/code',git_available:true,gh_available:true,gh_authenticated:false,signup_url:'https://github.com/signup',github:null,worktrees:[],dirty:false}});
 await ready.card.locator('[data-action=code_github_login]').click();
 const login=await ready.page.locator('#action-dialog').innerText();
 assert.match(login,/Im Browser gibst du deine GitHub-Zugangsdaten ein/);
 assert.match(login,/speichert kein Passwort und kein Token/);
 assert.match(login,/auf github\.com/);
 assert.match(login,/Einmalcode/);
 await ready.page.locator('#action-cancel').click();
 assert.equal(ready.calls.filter(call=>call.action==='code_github_login').length,0);
 assert.deepEqual(missingGit.errors,[]);
 assert.deepEqual(missingGh.errors,[]);
 assert.deepEqual(ready.errors,[]);
 await missingGit.context.close();
 await missingGh.context.close();
 await ready.context.close();
});

test('project card opens installed packages and styles in a dialog', async () => {
 const {context, page, card, errors} = await fixture();
 const choice = card.locator('[data-style-choice]');
 await choice.getByText('Core Stil').waitFor();
 const glance = await choice.innerText();
 assert.match(glance, /Standard/);
 assert.match(glance, /Aktiv/);
 assert.match(glance, /Meer/);
 await card.locator('[data-installed-open]').click();
 const dialog = page.locator('#action-dialog');
 await dialog.waitFor({state: 'visible'});
 const german = await dialog.innerText();
 assert.match(german, /Installierte Pakete und Styles/);
 assert.match(german, /com\.woltlab\.wcf/);
 assert.match(german, /Anwendung/);
 assert.match(german, /Core Stil/);
 assert.match(german, /Standard/);
 await page.locator('#action-accept').click();
 await dialog.waitFor({state: 'hidden'});
 await page.locator('#language-toggle').click();
 await page.waitForFunction(() => document.documentElement.lang === 'en');
 const englishChoice = page.locator('[data-style-choice]');
 await englishChoice.getByText('Core Stil').waitFor();
 const englishGlance = await englishChoice.innerText();
 assert.match(englishGlance, /Default/);
 assert.match(englishGlance, /Active/);
 await page.locator('[data-installed-open]').click();
 const english = page.locator('#action-dialog');
 await english.waitFor({state: 'visible'});
 const englishText = await english.innerText();
 assert.match(englishText, /Installed packages and styles/);
 assert.match(englishText, /Application/);
 assert.deepEqual(errors, []);
 await context.close();
});
