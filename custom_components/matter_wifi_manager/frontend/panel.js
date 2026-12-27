const template = document.createElement('template');
template.innerHTML = `
<style>
:host{display:block;color:var(--primary-text-color);background:var(--primary-background-color);height:100%;overflow:auto;--accent:var(--primary-color,#039be5);--line:var(--divider-color,#8884)}
*{box-sizing:border-box}header{display:flex;gap:14px;align-items:center;padding:10px 18px;border-bottom:1px solid var(--line);font-size:19px;background:var(--card-background-color)}
main{max-width:980px;margin:32px auto;padding:0 18px 56px}
section,dialog{background:var(--card-background-color);color:inherit;border:1px solid var(--line);border-radius:18px;padding:24px;margin-bottom:16px}
.row,.title{display:flex;align-items:center;gap:16px}.row>*{flex:1;min-width:0}.title{justify-content:space-between;flex-wrap:wrap}
h2{font-size:19px;margin:0;font-weight:550}h3{margin:0 0 10px;font-size:16px}p,small,dt{color:var(--secondary-text-color);line-height:1.55}small{display:block;margin-top:8px}
label{display:block;font-weight:500;font-size:14px;margin:12px 0}
input,select,button{font:inherit;color:inherit;border:1px solid var(--line);border-radius:10px;padding:12px;background:var(--card-background-color);cursor:pointer}
input:not([type=checkbox]),select{display:block;width:100%;margin-top:7px;min-height:48px}input{cursor:text}input[type=checkbox]{accent-color:var(--accent);cursor:pointer}
button{color:var(--accent);font-weight:550}button:disabled,fieldset:disabled{opacity:.55;cursor:default}
.primary{color:var(--text-primary-color,white);background:var(--accent);border:0}#menu{border:0;padding:7px;color:inherit}
dl{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px;margin:18px 0 0}dd{font-size:17px;margin:4px 0;overflow-wrap:anywhere;white-space:pre-wrap}dt{font-size:13px}
#ssid{font-size:24px;overflow-wrap:anywhere;white-space:pre-wrap;margin:8px 0}
fieldset{border:0;padding:0;margin:0;min-width:0}
#notice:not(:empty),.warning{padding:14px;border-radius:10px;background:color-mix(in srgb,var(--accent) 10%,transparent);margin:14px 0;line-height:1.5}
.warning{background:color-mix(in srgb,#ffa000 14%,transparent)}
#badge{font-size:13px;background:var(--secondary-background-color);padding:6px 12px;border-radius:18px}
dialog{max-width:min(440px,92vw);margin:auto;background:var(--card-background-color,#222)}dialog::backdrop{background:#0009}
#reviewText{white-space:pre-wrap;overflow-wrap:anywhere;color:inherit}
@media(max-width:620px){main{margin:16px auto;padding:0 10px 32px}.row{display:block}section{padding:17px}dl{grid-template-columns:1fr 1fr}.row button{width:100%;margin:5px 0}}
#reference:not([hidden]){display:flex;align-items:center;gap:8px 18px;flex-wrap:wrap;font-size:14px}
#settings,#managerSettings{color:var(--accent);font-weight:550;text-underline-offset:3px;padding:6px 0}
#identity{color:var(--secondary-text-color);overflow-wrap:anywhere}
.secret{position:relative;font-size:14px;margin:12px 0}
.secret label{margin:0}
#pass{padding-right:52px}
#eye{position:absolute;right:2px;bottom:2px;width:44px;height:44px;padding:0;border:0;background:transparent;touch-action:none;user-select:none;-webkit-touch-callout:none}
#pass::-ms-reveal{display:none}
.events details{padding:14px 0;border-bottom:1px solid var(--line);overflow-wrap:anywhere}
.events summary{cursor:pointer;line-height:1.6}
.events b{margin-right:12px}
.events [data-result=Success]{color:var(--success-color,#169961)}
.events [data-result=Failed]{color:var(--error-color,#dc5656)}
.events [data-result=Unconfirmed]{color:var(--warning-color,#d8971a)}
.events pre{white-space:pre-wrap;overflow-wrap:anywhere;line-height:1.7;font-size:13px}
#progress{width:min(560px,92vw);max-width:92vw}
@media(max-width:600px){#progress{width:100%;height:100%;max-width:100%;max-height:100%;border-radius:0}}
#radios{max-height:320px;overflow:auto}
#radios button{display:block;width:100%;text-align:left;margin:6px 0;overflow-wrap:anywhere}
#radios strong{white-space:pre-wrap;unicode-bidi:isolate}
#radios button:hover{border-color:var(--accent)}
#survey{margin-top:16px}
#events{margin:16px 0;color:var(--secondary-text-color)}
#clearHistory{margin-top:16px;color:var(--error-color);font-size:13px}
#survey .title{justify-content:flex-start;gap:12px}
#survey label{display:flex;align-items:center;gap:10px;margin:0}
#duration{margin:0;width:auto}
#unavailable{margin-bottom:0}
</style>
<header><button id="menu" aria-label="Toggle sidebar"><ha-icon icon="mdi:menu"></ha-icon></button>Matter WiFi Manager</header>
<main>
<div id="notice" role="status" aria-live="polite"></div>
<fieldset id="controls">
<section>
<div class="title"><h2>Choose a device</h2><button id="reload">Reload systems</button></div>
<div class="row"><label>Matter system<select id="system"></select></label>
<label>Wi-Fi device<select id="device"></select></label></div>
<div id="reference" hidden>
<a id="settings" target="_blank" rel="noopener noreferrer">Open system settings ↗</a>
<span id="identity"></span>
</div>
</section>
<section id="live" hidden>
<div class="title"><h2>Current Wi-Fi</h2><button id="refresh">Refresh details</button></div>
<div id="ssid"></div><span id="badge"></span>
<dl></dl><small id="stamp"></small>
</section>
<section id="edit" hidden>
<h2>Nearby Wi-Fi</h2>
<small id="scanSource"></small>
<div id="survey" hidden>
<div class="title"><button id="scan">Scan nearby Wi-Fi</button>
<label>Sampling<select id="duration"><option value="0">Single scan</option><option value="5">5 seconds</option><option value="10">10 seconds</option><option value="20">20 seconds</option></select></label>
<button id="stop" hidden>Stop</button><button id="clearScan" hidden>Clear results</button></div>
<small>Select a radio to fill only the network name, or type it below. The device chooses the access point.</small>
<small id="scanStatus" role="status"></small><div id="radios"></div>
</div>
<label>Network name (SSID)<input id="target" form="change" autocomplete="off" required maxlength="32" autocapitalize="off" spellcheck="false"></label>
</section>
<section id="credentials" hidden>
<div class="title"><h2>Change Wi-Fi</h2>
<a id="managerSettings" target="_blank" rel="noopener noreferrer">Manager settings ↗</a></div>
<p id="accessState" role="status"></p>
<button type="button" id="checkAccess">Recheck settings</button>
<p id="unavailable" hidden></p>
<p class="warning" id="lanWarning" hidden>Trusted LAN mode is active. Your Wi-Fi password can travel unencrypted.</p>
<form id="change" autocomplete="off">
<div><div class="secret"><label for="pass">Wi-Fi password</label>
<input id="pass" type="password" autocomplete="off" data-1p-ignore data-lpignore="true" data-bwignore="true" autocorrect="off" autocapitalize="off" spellcheck="false" minlength="8" maxlength="63" required>
<button id="eye" type="button" aria-label="Hold to show Wi-Fi password" title="Hold to show Wi-Fi password"><ha-icon id="eyeIcon" icon="mdi:eye-outline"></ha-icon></button></div></div>
<small>Use a different SSID and an 8–63 character printable ASCII passphrase. Prefer HTTPS and a trusted Matter Server. Keep both networks available.</small>
<hr style="border:0;border-top:1px solid var(--line);margin:22px 0">
<h3>Fail-safe</h3>
<label>Recovery window<select id="seconds"></select></label>
<p id="risk" class="warning"></p>
<small>Live verification is required. If it fails, the manager leaves the change uncommitted. Recovery depends on device firmware.</small>
<p><button class="primary" id="review" type="button">Review change</button></p>
</form>
</section>
</fieldset>
<section>
<div class="title"><h2>Wi-Fi change history</h2><button id="refreshHistory">Refresh history</button></div>
<label>Device history<select id="scope"></select></label>
<div id="events" class="events"></div>
<small>Latest 100 attempts across all systems. Unconfirmed means the final network could not be verified.</small>
<button id="clearHistory" hidden></button>
</section>
<dialog><h2>Confirm Wi-Fi change</h2><p id="reviewText"></p>
<div class="warning">Experimental. The device may go offline. Keep it powered and within reach. Do not restart Home Assistant during the change. The timer may expire without restoring access. A power cycle or, as a last resort, a factory reset and re-pairing may be needed.</div>
<label><input id="ack" type="checkbox"> I can access the device if recovery fails.</label>
<div class="row"><button id="cancel">Cancel</button><button id="apply" class="primary" disabled>Change Wi-Fi</button></div>
</dialog>
<dialog id="progress"><h2>Wi-Fi change</h2><p id="phase" role="status"></p>
<div id="trace" class="events"></div><button id="dismiss" disabled>Close</button></dialog>
</main>`;

class MatterWifiManager extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({mode:'open'}).append(template.content.cloneNode(true));
    const el = this.el = id => this.shadowRoot.getElementById(id);
    const dialog = this.shadowRoot.querySelector('dialog');
    el('checkAccess').onclick=()=>this.recheckAccess();
    el('scan').onclick=()=>this.survey();
    el('stop').onclick=()=>{this.stopping=true;el('scanStatus').textContent='Stopping after the current scan…';};
    el('clearScan').onclick=()=>this.clearSurvey();
    el('scope').onchange=el('refreshHistory').onclick=()=>this.history();
    el('clearHistory').onclick=async()=>{
      if(this.busy || !el('system').value || !confirm('Clear completed history for '+el('system').selectedOptions[0].text+'? Pending recovery records stay.'))return;
      try{await this.api('clear_history',{confirmed:true});await this.history();}
      catch(e){el('notice').textContent=e.safe||'Could not clear history.';}
    };
    el('dismiss').onclick=()=>el('progress').close();
    el('progress').oncancel=e=>{if(this.busy)e.preventDefault();};
    el('menu').onclick = () => this.dispatchEvent(new CustomEvent('hass-toggle-menu',{bubbles:true,composed:true}));
    el('reload').onclick = () => this.run(() => this.systems());
    el('system').onchange = () => this.run(() => this.devices());
    el('device').onchange = () => {
      el('scope').value=el('device').value;
      return this.run(() => this.read());
    };
    el('refresh').onclick = () => this.run(() => this.read());
    const eye=el('eye'), pass=el('pass');
    const show = visible => {
      pass.type=visible?'text':'password';
      el('eyeIcon').icon=visible?'mdi:eye-off-outline':'mdi:eye-outline';
    };
    this.mask=()=>show(false);
    eye.onpointerdown=e=>{
      if (!e.isPrimary || e.button!==0) return;
      e.preventDefault();
      eye.setPointerCapture(e.pointerId);
      show(true);
    };
    eye.onpointerup=eye.onpointercancel=eye.onlostpointercapture=eye.onblur=this.mask;
    eye.oncontextmenu=e=>{e.preventDefault();this.mask();};
    eye.onkeydown=e=>{
      if (e.key===' ' || e.key==='Enter') {
        e.preventDefault();
        if (!e.repeat) show(true);
      }
    };
    eye.onkeyup=this.mask;
    el('change').onsubmit=e=>e.preventDefault();
    el('review').onclick = () => {
      this.mask();
      if (!el('change').reportValidity()) return;
      const ssid = el('target').value;
      if (new TextEncoder().encode(ssid).length > 32 || ssid === this.info.ssid || !/^[ -~]{8,63}$/.test(el('pass').value)) {
        el('notice').textContent = 'Enter a different SSID of up to 32 bytes and a valid passphrase.';
        el('target').focus();
        return;
      }
      this.replaceSaved=!!this.info.saved_ssids?.includes(ssid);
      if(this.info.slots>1 && this.info.saved>=this.info.slots && !this.replaceSaved){
        el('notice').textContent='All slots are full. Enter a saved network name.';return;
      }
      el('reviewText').textContent = [el('system').selectedOptions[0].text,el('device').selectedOptions[0].text,
        '',JSON.stringify(this.info.ssid)+' → '+JSON.stringify(ssid),el('seconds').selectedOptions[0].text,this.info.lan?'Trusted LAN mode. Your password can travel unencrypted.':'',this.replaceSaved?'Replace the saved password for this network.':el('risk').textContent].join('\n');
      el('ack').checked = false;
      el('apply').disabled = true;
      dialog.showModal();
    };
    el('ack').onchange = () => el('apply').disabled = !el('ack').checked;
    this.clearSecret=()=>{this.mask();pass.value='';};
    dialog.oncancel=this.clearSecret;
    el('cancel').onclick = () => {this.clearSecret();dialog.close();};
    el('apply').onclick = () => {
      if (!el('ack').checked || this.busy) return;
      dialog.close();
      const payload = {ssid:el('target').value,password:el('pass').value,seconds:Number(el('seconds').value),
        lan_ack:this.info.lan===true,replace_saved:this.replaceSaved,previous:this.info.ssid,slots:this.info.slots,confirmed:true};
      el('pass').value='';
      el('trace').replaceChildren();
      el('phase').textContent='Starting verification…';
      el('dismiss').disabled=true;
      el('progress').showModal();
      this.run(async () => {
        let message='Change unconfirmed. Check history and refresh the device before retrying.';
        let operation;
        const timer=setInterval(()=>this.history(true),2000);
        try {
          const result=await this.api('change',payload);
          operation=result.operation;
          if(operation) message=operation.outcome+'. '+operation.reason;
        } catch (e) {
          message=e.safe || message;
        } finally {
          clearInterval(timer);
          this.seq=(this.seq||0)+1;
          el('trace').replaceChildren();
          if(operation)this.renderRows(el('trace'),[operation],true);
          el('phase').textContent=message;
          el('dismiss').disabled=false;
          await this.history();
        }
        try {
          await this.read();
          if(operation?.pending_until){
            const latest=(await this.api('history',{scope:'device'})).find(r=>r.id===operation.id);
            if(latest){
              this.renderRows(el('trace'),[latest],true);
              message=latest.outcome+'. '+latest.reason;
            }
          }
        } catch { message+=' Device details unavailable. Reload systems later.'; }
        el('phase').textContent=message;
        return message;
      },'Changing Wi-Fi…');
    };
  }
  renderRows(container,rows,expanded=false) {
    container.replaceChildren();
    if (!rows.length) {container.textContent='No Wi-Fi changes recorded yet.';return;}
    container.textContent='';
    const time=t=>new Date(t*1000).toLocaleString();
    for (const r of rows) {
      const item=document.createElement('details'), head=document.createElement('summary');
      const badge=document.createElement('b'), body=document.createElement('pre');
      badge.dataset.result=r.outcome;
      badge.textContent=r.outcome;
      const title=time(r.started)+' · '+r.system+' · Node '+r.node+' · '+JSON.stringify(r.previous)+' → '+JSON.stringify(r.target);
      head.append(badge,title);
      const lines=[r.reason,'Window: '+r.seconds+' s · '+(r.ended?Math.round(r.ended-r.started)+' s elapsed':'No end time'),
        'Operation: '+r.id,'HA user ID: '+r.actor];
      if(r.observed) lines.push('Observed '+JSON.stringify(r.observed)+' at '+time(r.observed_at));
      if(r.outcome==='Running' && r.armed) lines.push('Estimated window remaining: '+Math.max(0,Math.ceil(r.armed+r.seconds-Date.now()/1000))+' s');
      for(const step of r.steps) lines.push(time(step.started)+' · '+step.command+' → '+step.result+
          (step.status==null?'':' ('+step.status+')')+(step.ms==null?'':' · '+step.ms+' ms'));
      body.textContent=lines.join('\n');
      item.open=expanded;
      item.append(head,body);container.append(item);
    }
  }
  async history(progress=false) {
    const el=this.el, filter=el('scope').value;
    const scope=!progress && filter==='all'?'all':'device';
    const node=Number(progress || !filter || filter==='device'?el('device').value:filter);
    const seq=this.seq=(this.seq||0)+1;
    const container=el(progress?'trace':'events');
    if(scope==='device' && !el('device').value){container.textContent='Select a device or choose all systems.';return;}
    try {
      const rows=await this.api('history',{scope,node});
      if(seq!==this.seq || !Array.isArray(rows)) return;
      if(progress && rows[0]?.outcome!=='Running') return;
      if(!progress){
        el('clearHistory').hidden=!rows.length || !el('system').value || scope==='all';
        el('clearHistory').textContent='Clear all device history for '+(el('system').selectedOptions[0]?.text||'this system');
      }
      this.renderRows(container,progress?rows.slice(0,1):rows,progress);
      if(progress) el('phase').textContent='Changing Wi-Fi. Keep this page open.';
    } catch {if(seq===this.seq) container.textContent='History unavailable. Refresh to retry.';}
  }
  connectedCallback(){
    window.addEventListener('blur',this.mask);
    window.addEventListener('pagehide',this.clearSecret);
    document.addEventListener('visibilitychange',this.mask);
  }
  disconnectedCallback(){
    this.clearSurvey();
    this.mask();
    this.el('pass').value='';
    window.removeEventListener('blur',this.mask);
    window.removeEventListener('pagehide',this.clearSecret);
    document.removeEventListener('visibilitychange',this.mask);
  }
  set hass(value) {
    this.ha = value;
    if (!this.started) {
      this.started = true;
      this.run(() => this.systems());
    }
  }
  async run(fn, message='Reading Matter data…') {
    if (this.busy) return;
    const el=this.el;
    this.busy=el('controls').disabled=true;
    el('notice').textContent=message;
    try { el('notice').textContent=await fn() || ''; }
    catch (e) { el('notice').textContent=e.safe || 'Request interrupted. Reload systems and check live status before retrying.'; }
    finally { this.busy=el('controls').disabled=false; await this.history(); }
  }
  clearSurvey(){
    this.scanToken=null;
    this.samples=new Map();
    this.rounds=0;
    this.el('radios').replaceChildren();
    this.el('scanStatus').textContent='';
    this.scanControls(false);
  }
  scanControls(active){
    for(const id of ['scan','review','duration','clearScan'])this.el(id).disabled=active;
    this.el('stop').hidden=!active;
    this.el('clearScan').hidden=!this.rounds;
  }
  async survey(){
    if(this.busy || this.scanToken || this.el('survey').hidden)return;
    const el=this.el, token=this.scanToken={}, start=Date.now();
    const duration=Number(el('duration').value)*1000;
    this.stopping=false;
    this.scanControls(true);
    el('scanStatus').textContent='Scanning from the selected device…';
    try{
      do{
        const rows=await this.api('scan');
        if(this.scanToken!==token)return;
        this.addSamples(rows);
        const elapsed=Date.now()-start;
        el('scanStatus').textContent=this.rounds+' scans total · '+(elapsed/1000).toFixed(1)+' s this run · '+
          (rows.length?rows.length+' results in last scan':'No networks found in last scan');
        if(this.stopping || elapsed+1000>=duration)break;
        await new Promise(resolve=>setTimeout(resolve,1000));
      }while(this.scanToken===token && !this.stopping && Date.now()-start<duration);
    }catch(e){
      if(this.scanToken===token)el('scanStatus').textContent=e.safe||'Scan failed. Enter the SSID manually.';
    }finally{
      if(this.scanToken===token){this.scanToken=null;this.scanControls(false);}
    }
  }
  addSamples(rows){
    this.rounds++;
    const seen=new Set();
    for(const [key,r] of this.samples)if(!r.bssid)this.samples.delete(key);
    for(const [i,row] of rows.entries()){
      const key=JSON.stringify([row.ssid,row.bssid??i,row.band]);
      if(seen.has(key))continue;
      seen.add(key);
      const r=this.samples.get(key)||{count:0,sum:0,min:Infinity,max:-Infinity,hits:0};
      Object.assign(r,row);
      r.hits++;
      if(Number.isFinite(r.signal)){
        r.count++;r.sum+=r.signal;
        r.min=Math.min(r.min,r.signal);r.max=Math.max(r.max,r.signal);
      }
      this.samples.set(key,r);
    }
    const box=this.el('radios');
    box.replaceChildren();
    for(const r of [...this.samples.values()].sort((a,b)=>(a.ssid||'').localeCompare(b.ssid||'') ||
        (b.signal??-200)-(a.signal??-200))){
      const button=document.createElement('button'), title=document.createElement('strong'), meta=document.createElement('small');
      button.type='button';
      button.disabled=!r.ssid;
      title.textContent=r.ssid||'Hidden or unsupported SSID';
      const stats=r.count?' · min / avg / max '+r.min+' / '+(r.sum/r.count).toFixed(1)+' / '+r.max+' dBm ('+r.count+' samples)':'';
      meta.textContent=[r.band||'Unknown band','Ch '+(r.channel??'—'),r.bssid||'Unknown radio',
        r.signal==null?'No signal reading':r.signal+' dBm',r.hits+'/'+this.rounds+' scans'].join(' · ')+stats;
      button.append(title,meta);
      button.onclick=()=>{
        if(!r.ssid)return;
        this.el('target').value=r.ssid;
        this.el('target').focus();
      };
      box.append(button);
    }
  }
  async api(op,extra={}) {
    const r=await this.ha.callApi('POST','matter_wifi_manager/query',
      {op,server:this.el('system').value,node:Number(this.el('device').value),...extra});
    if (r.error) throw {safe:r.error};
    return r;
  }
  reset() {
    this.clearSurvey();
    this.mask();
    this.el('change').reset();
    this.el('credentials').hidden=this.el('live').hidden=this.el('edit').hidden=true;
    this.info=null;
  }
  async systems() {
    this.reset();
    const el=this.el, last=el('system').value;
    el('reference').hidden=true;
    this.historyChoices([]);
    el('system').replaceChildren(); el('device').replaceChildren();
    const list=await this.api('servers');
    list.forEach((s,i)=>el('system').add(new Option(s.name+(list.length>1?' · '+s.id.slice(-6):''),s.id,false,s.id===last)));
    this.systemNames = new Map(Array.from(el('system').options, o => [o.value, o.text]));
    if (!list.length) return 'No loaded Matter systems found.';
    return this.devices();
  }
  reference(fabric) {
    const el=this.el, key=el('system').value;
    const title=this.systemNames.get(key);
    const option=el('system').selectedOptions[0];
    option.text=fabric && fabric !== title ? title+' · '+fabric : title;
    el('settings').href='/config/integrations/integration/matter#config_entry='+encodeURIComponent(key);
    el('settings').title='Open '+title+' in Home Assistant (new tab)';
    el('identity').textContent='Integration: '+title+(fabric?'  /  Fabric: '+fabric:'');
    el('reference').hidden=false;
  }
  historyChoices(list){
    const picker=this.el('scope'), system=this.el('system').value;
    const last=this.historySystem===system?picker.value:'';
    this.historySystem=system;
    picker.replaceChildren();
    for(const d of list)picker.add(new Option(d.name+' · Node '+d.id,String(d.id),false,String(d.id)===last));
    picker.add(new Option('All systems and devices','all',false,last==='all'));
    this.el('clearHistory').hidden=true;
  }
  async devices() {
    this.reset();
    this.reference();
    const select=this.el('device'), last=select.value;
    select.replaceChildren();
    this.historyChoices([]);
    const list=await this.api('devices');
    list.forEach(d=>select.add(new Option(d.name+' · Node '+d.id+(d.online?'':' · Offline'),d.id,false,String(d.id)===last)));
    this.historyChoices(list);
    this.el('scope').value=select.value||'all';
    if (!list.length) return 'No Matter Wi-Fi devices found on this system.';
    return this.read();
  }
  async recheckAccess(){
    const d=this.info, el=this.el;
    if(!d || this.busy)return;
    el('checkAccess').disabled=true;
    try{
      const access=await this.api('access');
      if(d!==this.info)return;
      Object.assign(d,access);
      this.showAccess(d);
    }catch{
      if(d===this.info){
        this.clearSecret();
        el('change').hidden=true;
        el('accessState').textContent='Could not check settings. Try again.';
      }
    }finally{el('checkAccess').disabled=false;}
  }
  showAccess(d){
    const el=this.el, reasons=[];
    el('managerSettings').href='/config/integrations/integration/matter_wifi_manager'+
      (d.manager_id?'#config_entry='+encodeURIComponent(d.manager_id):'');
    el('accessState').textContent='Read-only mode '+(d.read_only?'on':'off')+
      ' · Trusted LAN mode '+(d.trusted_lan||d.lan?'on':'off');
    if(d.pending)reasons.push('Recovery pending. Refresh device details after the timer expires.');
    if(d.manager_id===null)reasons.push('Add this Matter system in Manager settings.');
    else if(d.read_only)reasons.push('In Manager settings, open the gear, turn off read-only mode and submit. Then recheck settings here.');
    if(!d.lan && (!d.secure || globalThis.location?.protocol!=='https:')){
      if(d.browser_ok===false)reasons.push('Open Home Assistant over HTTPS or directly by private IP without a proxy.');
      if(d.server_ok===false)reasons.push('Check the Matter Server URL. Use WSS, localhost, numeric loopback, a private IP with Trusted LAN mode, or the managed add-on.');
      if(!d.trusted_lan)reasons.push('For local HTTP or private IP Matter Server WS, enable Trusted LAN mode only on a trusted network.');
      else if(d.browser_ok!==false && d.server_ok!==false)reasons.push('Connection check failed. Verify HTTPS and proxy settings.');
    }
    if(!d.supported)reasons.push('This device or Matter Server does not meet the Wi-Fi change requirements.');
    el('change').hidden=!!reasons.length;
    if(reasons.length)this.clearSecret();
    el('lanWarning').hidden=!d.lan || !!reasons.length;
    el('unavailable').hidden=!reasons.length;
    el('unavailable').textContent=reasons.join(' ');
  }
  async read() {
    this.reset();
    const el=this.el;
    this.reference();
    const d=this.info=await this.api('details');
    this.reference(d.fabric);
    el('ssid').textContent=d.ssid || 'No connected SSID reported';
    el('badge').textContent=d.ssid?'Connected':'Unknown';
    const grid=this.shadowRoot.querySelector('dl');
    grid.replaceChildren();
    for (const [label,val] of [['Access point',d.bssid],['Channel',d.channel],['Signal',d.signal==null?null:d.signal+' dBm'],
      ['Node',el('device').value],['Saved networks',d.saved+' / '+d.slots],['Last network status',d.status===0?'Success':d.status]]) {
      const box=document.createElement('div'), term=document.createElement('dt'), value=document.createElement('dd');
      term.textContent=label; value.textContent=val??'Unavailable'; box.append(term,value); grid.append(box);
    }
    el('stamp').textContent='Read at '+new Date().toLocaleTimeString();
    el('credentials').hidden=el('live').hidden=el('edit').hidden=false;
    const name=el('device').selectedOptions[0]?.text||'Device';
    el('survey').hidden=!!d.pending || !d.scan_supported;
    el('scanSource').textContent=name+(d.pending?' · Scan paused during recovery.':
      !d.scan_supported?' · Scan unavailable. Enter a network name manually.':'');
    this.showAccess(d);
    el('seconds').replaceChildren();
    const windows=[90,120,180,240,300].filter(n=>n<=d.limit);
    const preferred=Math.min(d.seconds || 180,windows[windows.length-1]);
    for (const n of windows) el('seconds').add(new Option(n+' seconds',n,n===preferred,n===preferred));
    el('risk').textContent=d.slots===1?'One network slot. The existing network must be removed before the new one can be added.':(d.saved>=d.slots?'All slots full. Update a saved network only.':'The current network stays saved.')+' Other saved networks: '+(d.saved_ssids||[]).filter(n=>n!==d.ssid).map(n=>JSON.stringify(n)).join(', ');
  }
}
if (!customElements.get('matter-wifi-manager')) customElements.define('matter-wifi-manager',MatterWifiManager);
