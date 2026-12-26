/* Run with node test_controls.cjs. Executes the shipped controller logic
   in a small simulated DOM with a recording WebSocket. No npm packages. */
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const js = fs.readFileSync(__dirname+'/ThumbDeck.py','utf8').split('<script>')[1].split('</script>')[0];
const fake = {
  console, assert, crypto:require('node:crypto').webcrypto,
  performance: require('node:perf_hooks').performance,
  document: {hidden:false, querySelector:get, querySelectorAll:()=>[], createElement:()=>new Element(),
             addEventListener(){}},
  window: {addEventListener(){}}, location:{host:'127.0.0.1:8765'},
  sessionStorage: storage(), localStorage: storage(), setInterval(){}, setTimeout(){}, clearTimeout(){},
  requestAnimationFrame(cb){cb(); return 0},
  WebSocket:class {constructor(url){this.url=url;this.readyState=1;this.bufferedAmount=0;this.frames=[]}
     send(packet){this.frames.push(JSON.parse(packet))}
     close(){this.readyState=3}
  }
};
function storage(){
  const data=new Map();
  return {getItem:k=>data.get(k)||null,setItem:(k,v)=>data.set(k,String(v))};
}
const dom={};
function get(id){return dom[id]||(dom[id]=new Element())}
class Element {
  constructor(){
    this.dataset={};this.hidden=false;this.classList={toggle(){},remove(){},add(){}};
    this.style={setProperty(k,v){this[k]=v}};
    this.children=[];this.firstChild={style:{}};this.value='';this.clientWidth=800;this.clientHeight=320;
  }
  closest(s){
    if (s==='.key.swipeable') return this.className?.split(' ').includes('swipeable')?this:null;
    return s==='.key'&&this.dataset.i!==undefined?this:null
  }
  appendChild(el){el.parentNode=this;this.children.push(el)}
  replaceChildren(){this.children=[]}
  setAttribute(){}
  setPointerCapture(){}
  blur(){}
  focus(){}
  querySelector(s){return s==='.knob'?get('.knob'):this.children[Number(s.split('"')[1])]||get(s)}
  querySelectorAll(){return []}
  get offsetWidth(){return parseFloat(this.style['--w'])}
  get offsetHeight(){return parseFloat(this.style['--h'])}
  get offsetLeft(){return parseFloat(this.style.left)}
  get offsetTop(){return parseFloat(this.style.top)}
  getBoundingClientRect(){return {x:this.offsetLeft,y:this.offsetTop,width:this.offsetWidth,height:this.offsetHeight}}
}
const ctx=vm.createContext(fake);
function run(src){return vm.runInContext(src,ctx)}
run(js);
run(String.raw`$('#overlay').hidden=true;
connect('123456');
ws.onopen();
assert.equal(ws.frames[0].pin,'123456');
ws.onmessage({data:JSON.stringify({epoch:7,state:'live'})});
assert.equal($('#pair').hidden,true);
assert.equal(current.name,'Vanilla');
assert.equal(db.layouts.length,1);
assert.equal(current.buttons.length,10);
assert.equal(localAddress('192.168.4.2'),'192.168.4.2:8765');
assert.equal(localAddress('http://10.0.0.4:8020/'),'10.0.0.4:8020');
assert.equal(localAddress('127.0.0.1'),'127.0.0.1:8765');
for(const addr of ['127.0.0.2','https://example.com','8.8.8.8','192.168.1.256','172.32.0.2','10.0.1.2:99999','192.168.4.3:80','10.2.0.1/evil'])assert.equal(localAddress(addr),'');
const oldProfile=factory(false);oldProfile.name='Classic';oldProfile.buttons[4].label='Bag';
const myProfile=clone(oldProfile);myProfile.buttons[4].label='Backpack';
const migrated=upgrade({layouts:[oldProfile,myProfile],index:1});
assert.equal(migrated.layouts[0].name,'Vanilla');assert.equal(migrated.layouts[migrated.index].buttons[4].label,'Backpack');
assert(valid(current));assert(valid(factory(false)));
assert.equal(valid({...current,buttons:[{key:'Super_L'}]}),false);
function event(i,x,y,target,type='pointerdown'){
 return {pointerType:'touch',pointerId:i,target,clientX:x,clientY:y,type,preventDefault(){}}
}
function last(){return ws.frames[ws.frames.length-1]}
function expectKeys(s){assert.equal([...last().k].sort().join(' '),s)}
const [joy,bar]=surface.children;
const hit=surface.children.find(el=>current.buttons[el.dataset.i].key==='mouse1');
const box=joy.getBoundingClientRect();
pointerDown(event(1,box.x+box.width*.87,box.y+box.height*.13,joy));
expectKeys('d w');
pointerDown(event(2,555,128,hit));
expectKeys('d mouse1 w');
pointerMove(event(2,575,118,hit));
assert.equal(last().x,27);assert.equal(last().y,-13);
pointerDown(event(3,400,180,surface));
pointerUp(event(2,575,118,hit,'pointerup'));expectKeys('d w');
pointerMove(event(3,440,190,surface));
assert.equal(last().x,54);
pointerUp(event(1,0,0,joy,'pointerup'));expectKeys('');
pointerUp(event(3,0,0,surface,'pointerup'));
const slot={closest:s=>s==='i'?slot:bar,parentNode:bar,dataset:{slot:8},classList:{add(){}}};
pointerDown(event(4,0,0,slot));expectKeys('9');pointerUp(event(4,0,0,slot,'pointerup'));expectKeys('');
// Two independent touches, with the swipe target changing under captured events.
const [, ,sprint,sneak,bag]=surface.children;
assert.equal(current.buttons[2].mode,'swipe');
assert.equal(current.buttons[3].mode,'swipe');
assert.equal(oldProfile.buttons[2].mode,'hold');
const savedV12={version:2,index:0,layouts:[factory(false)]};
assert.equal(upgrade(savedV12).layouts[0].buttons[2].mode,'hold');
assert(valid(savedV12.layouts[0]));
assert.equal(valid({...current,buttons:[{...current.buttons[3],mode:'typo'}]}),false);
function dragOver(id,target){
 document.elementFromPoint=()=>target;
 pointerMove(event(id,20,10,surface,'pointermove'));
}
pointerDown(event(11,box.x+box.width*.87,box.y+box.height*.13,joy));
pointerDown(event(12,10,10,sprint));expectKeys('ctrl d w');
const before=ws.frames.length;
dragOver(12,sprint);assert.equal(ws.frames.length,before);
dragOver(12,sneak);expectKeys('d shift w');assert.equal(last().x,0);
dragOver(12,bag);expectKeys('d w');
dragOver(12,null);expectKeys('d w');
dragOver(12,hit);expectKeys('d w');
dragOver(12,sprint);expectKeys('ctrl d w');
pointerDown(event(13,20,10,sneak));expectKeys('ctrl d shift w');
dragOver(12,sneak);expectKeys('d shift w');
pointerUp(event(13,20,10,surface,'pointerup'));expectKeys('d shift w');
pointerUp(event(12,20,10,surface,'pointerup'));expectKeys('d w');
pointerUp(event(11,0,0,joy,'pointerup'));expectKeys('');
pointerDown(event(14,10,10,surface));dragOver(14,sneak);expectKeys('');
pointerUp(event(14,20,10,surface,'pointerup'));
pointerDown(event(15,10,10,sprint));dragOver(15,sneak);
pointerUp(event(15,20,10,surface,'lostpointercapture'));expectKeys('');
assert.equal(touches.size,0);
console.log('PASS  swipe transfer with joystick, gaps, re-entry, two fingers, look and lost capture');
current.buttons[2].mode='toggle';
pointerDown(event(5,0,0,surface.children[2]));
pointerUp(event(5,0,0,surface.children[2],'pointerup'));expectKeys('ctrl');
pointerDown(event(6,0,0,hit));pointerUp(event(6,0,0,hit,'pointercancel'));expectKeys('');
console.log('PASS  pairing, diagonal movement, attack, look, hotbar, toggle and cancel');
startEdit();
const oldX=draft.buttons[0].x;
pointerDown(event(7,50,80,surface.children[0]));
pointerMove(event(7,200,105,surface.children[0]));pointerUp(event(7,200,105,surface.children[0],'pointerup'));
assert(draft.buttons[0].x>oldX);
$('#cancel').onclick();assert.equal(current.buttons[0].x,oldX);
startEdit();
$('#add').onclick();$('#keyBtn').onclick();
const n=draft.buttons.length;
for(const [id,value] of Object.entries({caption:'Storm',key:'r',icon:'bolt',shape:'round',behavior:'swipe',tone:'Rose',scale:'70',opacity:'75'}))$('#'+id).value=value;
$('#behavior').onchange();assert.equal($('#swipeHelp').hidden,false);
$('#apply').onclick();
assert.equal(draft.buttons[n-1].mode,'swipe');
assert.equal(draft.buttons[n-1].key,'r');
assert.equal(draft.buttons[n-1].opacity,75);
$('#done').onclick();assert.equal(JSON.parse(localStorage.getItem(storeKey)).layouts[0].buttons[n-1].label,'Storm');
assert(valid(current));assert.equal(valid({...current,buttons:[{...current.buttons[2],key:'Control+Alt+Delete'}]}),false);
assert.equal(JSON.parse(localStorage.getItem(storeKey)).layouts[0].buttons[n-1].mode,'swipe');
startEdit();openControl(n-1);$('#trash').onclick();$('#done').onclick();
assert.equal(current.buttons.length,n-1);
$('#profile').onclick();$('#copy').onclick();assert.equal(current.name,'Vanilla copy');
assert.equal(current.buttons.length,10);selectLayout(0);
console.log('PASS  dragging, cancellation, editing, remapping, local save, removal, layout switch');
for(const [w,h] of [[640,236],[760,294],[812,315],[854,348],[960,354],[1024,620],[1366,660]]){
 surface.clientWidth=w;surface.clientHeight=h;draw();
 const rectangles=surface.children.map(el=>el.getBoundingClientRect());
 rectangles.forEach((r,i)=>{
  assert(r.x>=0&&r.y>=0&&r.x+r.width<=w&&r.y+r.height<=h);
  for(const s of rectangles.slice(i+1))assert(s.x>=r.x+r.width||s.x+s.width<=r.x||s.y>=r.y+r.height||s.y+s.height<=r.y,'Overlapping defaults at '+w+'x'+h);
 });
}
console.log('PASS  default layout geometry at seven landscape sizes');
`);

// Exercise the Android-only paths in the same controller with a fresh app context.
for (const id of Object.keys(dom)) delete dom[id];
const app=vm.createContext({...fake,localStorage:storage(),sessionStorage:storage()});
vm.runInContext(js.replace('const android=false;', 'const android=true;'),app);
vm.runInContext(String.raw`
$('#overlay').hidden=true;
$('#preview').onclick();
assert(preview && live && !ws && $('#pair').hidden);
assert.equal(current.name,'Vanilla');
$('#pause').onclick();
$('#pairAgain').onclick();
assert(!preview && !live && !$('#pair').hidden);
$('#computer').value='8.8.8.8';
connect('123456');
assert(!ws);
$('#cable').onclick();
assert.equal($('#computer').value,'127.0.0.1');
connect('123456');
assert.equal(ws.url,'ws://127.0.0.1:8765/android');
ws.onopen();
assert.equal(ws.frames[0].pin,'123456');
ws.onmessage({data:JSON.stringify({epoch:3,state:'demo'})});
assert.equal($('#status').textContent,'Demo');
assert.equal(localStorage.getItem('last-host'),'127.0.0.1');
$('#pause').onclick();
$('#pairAgain').onclick();
assert(!live && !ws && !paired && !$('#pair').hidden);
$('#computer').value='192.168.4.17:8800';
connect('012345');
assert.equal(ws.url,'ws://192.168.4.17:8800/android');
console.log('PASS  Android offline preview, USB, disconnect and LAN pairing');
`,app);
