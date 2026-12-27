// Run the real panel's handlers against a minimal DOM and simulated HA responses.
const assert = require('node:assert/strict');
const elements = {};
class Element {
  constructor(){this.value='';this.options=[];}
  add(o){this.options.push(o);if(this.options.length===1||o.selected)this.value=String(o.value);}
  get selectedOptions(){return this.options.filter(o=>String(o.value)===this.value);}
  replaceChildren(){this.options=[];this.value='';}
  reset(){el('pass').value='';el('target').value='';}
  append(){}
  scrollIntoView(){}
  focus(){}
  setPointerCapture(){}
  reportValidity(){return true;}
  showModal(){this.open=true;}
  close(){this.open=false;}
}
const el=id=>elements[id]??=new Element();
global.location={protocol:'https:'};
global.document={createElement:()=>({dataset:{},content:{cloneNode(){}},append(){}})};
global.customElements={get(){},define(k,c){global.Panel=c;}};
global.HTMLElement=class{attachShadow(){return this.shadowRoot={getElementById:el,querySelector:el,append(){}};}};
global.Option=class{constructor(text,value,d,selected){Object.assign(this,{text,value,selected});}};
require('./custom_components/matter_wifi_manager/frontend/panel.js');
(async()=>{
 const p=new Panel(), calls=[];
 p.ha={callApi:async(method,url,d)=>{
   calls.push(d.op);
   return {servers:[{id:'one',name:'Home'},{id:'two',name:'Lab'}],
   devices:[{id:2,name:'Bulb',online:true},{id:4,name:'Light',online:true}],
   details:{secure:true,fabric:'Studio',ssid:'Home',saved:1,slots:1,limit:300,supported:true},change:{committed:true,operation:{outcome:'Success',steps:[],started:1,reason:'Verified'}}}[d.op];
 }};
 await p.systems();
 assert.equal(el('settings').href,'/config/integrations/integration/matter#config_entry=one');
 el('system').value='two';await el('system').onchange();
 el('device').value='4';await el('device').onchange();
 await el('refresh').onclick();
 assert.equal(el('system').selectedOptions[0].text,'Lab · two · Studio');
 assert.equal(el('settings').href,'/config/integrations/integration/matter#config_entry=two');
 assert(el('identity').textContent.includes('Fabric: Studio'));
 assert.equal(el('ssid').textContent,'Home');
 el('target').value='IoT';el('pass').value='dummy1234';
 const eye=el('eye'),pass=el('pass');
 const hold=()=>eye.onpointerdown({isPrimary:true,button:0,pointerId:1,preventDefault(){}});
 for (const end of ['onpointerup','onpointercancel','onlostpointercapture','onblur']){
   hold(); assert.equal(pass.type,'text'); eye[end](); assert.equal(pass.type,'password');
 }
 eye.onkeydown({key:' ',preventDefault(){}}); assert.equal(pass.type,'text');
 eye.onkeyup(); assert.equal(pass.type,'password');
 hold();
 const review=()=>el('review').onclick();
 review();
 assert.equal(pass.type,'password');
 assert(el('apply').disabled);
 assert(!el('reviewText').textContent.includes('dummy1234'));
 assert(el('reviewText').textContent.includes('Node 4'));
 assert(el('reviewText').textContent.includes('Lab'));
 el('cancel').onclick();
 assert.equal(pass.value,'');pass.value='dummy1234';
 assert(!calls.includes('change'));
 review();el('ack').checked=true;el('ack').onchange();
 el('apply').onclick();await new Promise(r=>setImmediate(r));
 assert.equal(calls.filter(o=>o==='change').length,1);
 assert.equal(el('phase').textContent,'Success. Verified');
 assert.equal(el('pass').value,'');
 p.ha.callApi=async()=>({supported:true,read_only:true,seconds:240,limit:120});
 await p.read();
 assert(el('change').hidden);
 assert.equal(el('seconds').value,'120');
 p.ha.callApi=async()=>[];
 await p.devices();
 assert(!el('identity').textContent.includes('Studio'));
 assert(!el('reference').hidden);
 await p.systems();
 assert(el('reference').hidden);
 const auditCalls=[];
 p.ha.callApi=async(method,url,d)=>{auditCalls.push(d);return [{outcome:'Success',steps:[],started:1}]};
 el('device').value='4';el('system').value='two';
 el('scope').value='device';await p.history();
 assert.equal(auditCalls[0].scope,'device');assert.equal(auditCalls[0].node,4);
 assert.equal(auditCalls[0].server,'two');
 el('scope').value='all';await p.history();
 assert.equal(auditCalls[1].scope,'all');
 assert.equal(el('events').textContent,'');
 console.log('Panel handler checks passed');
})().catch(err=>{console.error(err);process.exitCode=1;});
