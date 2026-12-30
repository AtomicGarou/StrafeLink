/* Run with node test_controls.cjs. Executes the shipped controller logic
   in a small simulated DOM with a recording WebSocket. No npm packages. */
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const js = fs.readFileSync(__dirname+'/StrafeLink.py','utf8').split('<script>')[1].split('</script>')[0];
const fake = {
  console, assert, crypto:require('node:crypto').webcrypto,
  performance:{now:()=>0},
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
performance.now=()=>10;
pointerMove(event(3,440,190,surface));
assert.equal(last().x,54);
pointerUp(event(1,0,0,joy,'pointerup'));expectKeys('');
pointerUp(event(3,440,190,surface,'pointerup'));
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
assert.equal(beacon.dataset.state,'Disconnected');
function swipeTools(x,y,dx,dy,end='pointerup',el=edge){
 const start={target:el,currentTarget:el,pointerId:8,clientX:x,clientY:y};
 el.onpointerdown(start);
 el.onpointerup({...start,type:end,clientX:x+dx,clientY:y+dy});
}
swipeTools(300,9,70,0);assert(!toolsOpen);
swipeTools(300,9,-90,0,'pointercancel');assert(!toolsOpen);
swipeTools(300,9,-40,90);assert(!toolsOpen);
swipeTools(300,9,-95,9);assert(toolsOpen);
swipeTools(200,90,-90,3,'pointerup',toolBar);assert(!toolsOpen);
beacon.onclick();assert(toolsOpen);scrim.onclick();assert(!toolsOpen);
intro.onclick();assert(intro.hidden);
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
assert.equal(beacon.dataset.state,'Connected');
ws.onmessage({data:JSON.stringify({epoch:4,state:'wait'})});
assert(!live&&beacon.dataset.state==='Connected'&&!$('#focusNote').hidden);
ws.onmessage({data:JSON.stringify({epoch:5,state:'live'})});
const moveKey=surface.children[2];
pointerDown({pointerId:7,target:moveKey,preventDefault(){}});
assert.deepEqual(ws.frames.at(-1).k.slice().join(''),'ctrl');
swipeTools(300,9,-95,9);assert(toolsOpen&&touches.size===0);
assert.equal(ws.frames.at(-1).k.length,0);
ws.onclose();assert.equal(beacon.dataset.state,'Disconnected');
console.log('PASS  toolbar gestures, released keys, disconnect, preview, focus and launch skip');
assert.equal(localStorage.getItem('last-host'),'127.0.0.1');
$('#pause').onclick();
$('#pairAgain').onclick();
assert(!live && !ws && !paired && !$('#pair').hidden);
$('#computer').value='192.168.4.17:8800';
connect('012345');
assert.equal(ws.url,'ws://192.168.4.17:8800/android');
console.log('PASS  Android offline preview, USB, disconnect and LAN pairing');
`,app);

// Exercise the built-in pad and a synthetic Mojo v3 file. No personal profiles.
for(const k of Object.keys(dom))delete dom[k];
const pad=vm.createContext({...fake,localStorage:storage(),sessionStorage:storage()});
vm.runInContext(js,pad);
vm.runInContext(String.raw`
$('#overlay').hidden=true;
connect('123456');ws.onopen();
ws.onmessage({data:JSON.stringify({epoch:1,state:'live'})});
$('#profile').onclick();$('#quickPad').onclick();
assert.equal(current.name,'Mojo pad');assert(valid(current));
function by(s){return surface.children[current.buttons.findIndex(b=>b.label===s)]}
function down(id,el){pointerDown({pointerId:id,target:el,preventDefault(){}})}
function lift(id){pointerUp({pointerId:id,type:'pointerup'})}
function matches(s){assert.equal(ws.frames.at(-1).k.slice().sort().join(' '),s)}
for (const [w,h] of [[620,230],[820,338],[1180,650]]){
 surface.clientWidth=w;surface.clientHeight=h;draw();
 const rects=surface.children.map(b=>b.getBoundingClientRect());
 for (const [i,r] of rects.entries()){
  assert(r.x>=0&&r.y>=0&&r.x+r.width<=w&&r.y+r.height<=h);
  for(const s of rects.slice(i+1))assert(s.x>=r.x+r.width||s.x+s.width<=r.x||s.y>=r.y+r.height||s.y+s.height<=r.y);
 }
}
assert(by('↖').className.split(' ').includes('panel'));
down(1,by('↖'));matches('a w');
down(2,by('PRI'));matches('a mouse1 w');
document.elementFromPoint=()=>by('↗');
pointerMove({pointerId:1,clientX:20,clientY:10});matches('d mouse1 w');
lift(2);matches('d w');lift(1);matches('');
assert(by('Debug').hidden);
down(2,by('More'));assert(!by('Debug').hidden);
down(3,by('GUI'));assert(by('Jump').hidden);assert(!by('GUI').hidden);
down(4,by('GUI'));assert(!by('Jump').hidden);
down(5,by('Keys'));assert(!$('#typing').hidden);
$('#closeKeys').onclick();assert($('#typing').hidden);
down(6,by('Mouse'));assert(precision);
$('#profile').onclick();$('#quickVanilla').onclick();assert(!precision);
const ref={version:3,mControlDataList:[
 {name:'Test',keycodes:[87,65,0,0],dynamicX:'0.6 * @screen_width - (px(40) /100.0 * @preferred_scale) - @margin',dynamicY:'-7.2E-4 * @screen_height',width:83,height:60},
 {name:'Test 2',keycodes:[293],x:520,y:1,width:60,height:50,isToggle:true},
 {name:'Test 3',keycodes:[-3],x:720,y:40,width:75,height:90,passThruEnabled:true}
]};
const restored=importMojo(ref,'Example.json');
assert(valid(restored));assert.equal(restored.name,'Example');
assert.equal(boundKeys(restored.buttons[0]).join('+'),'w+a');
assert.equal(restored.buttons[1].mode,'toggle');assert.equal(restored.buttons[1].key,'f4');
assert.equal(restored.buttons[2].look,true);
assert(valid(JSON.parse(JSON.stringify(restored))));
for(const bad of ['window.close()', '1/0', 'px(0);1', '@other', '(', '1+'.repeat(5000), '-'.repeat(50)+'1']){
 assert.throws(()=>mojoCoordinate(bad,{}));
}
assert.throws(()=>importMojo({...ref,mControlDataList:[{...ref.mControlDataList[0],keycodes:[-100]}]},'No.json'));
console.log('PASS  panel fit, diagonal chords, action drawer, keyboard, GUI, Mojo import and input validation');
`.replace(/@([a-z_]+)/g,(_,name)=>'$'+'{'+name+'}'),pad);

// Deterministic high-frequency input. No animation frame should be needed.
for(const id of Object.keys(dom))delete dom[id];
let clock=0,timer=0;
const timers=new Map(), pulses=[];
const motion=vm.createContext({...fake,localStorage:storage(),sessionStorage:storage(),
  performance:{now:()=>clock},navigator:{vibrate:n=>pulses.push(n)},pulses,
  requestAnimationFrame:()=>assert.fail('Motion should not wait on the display'),
  setTimeout(fn,delay){timers.set(++timer,{fn,time:clock+delay});return timer},
  clearTimeout(id){timers.delete(id)},
  advance(n){clock+=n;for(const [id,t] of timers)if(clock>=t.time){timers.delete(id);t.fn()}}
});
vm.runInContext(js,motion);
vm.runInContext(String.raw`
$('#overlay').hidden=true;
connect('123456');ws.onopen();
ws.onmessage({data:JSON.stringify({epoch:1,state:'live'})});
current.vibe=true;current.sensitivity=100;
function touch(x,type='pointermove',target=surface,id=1,button=0){
 return {clientX:x,clientY:100,pointerId:id,pointerType:'touch',type,target,button,preventDefault(){}};
}
const last=()=>ws.frames.at(-1);
const secondary=surface.children.find(el=>current.buttons[el.dataset.i].key==='mouse2');
const jump=surface.children.find(el=>current.buttons[el.dataset.i].key==='space');
ws.frames.length=0;
pointerDown(touch(10,'pointerdown'));
rawMove(touch(15));assert.equal(last().x,5);
advance(1);rawMove(touch(18));pointerMove(touch(15));
advance(1);rawMove(touch(23));pointerMove(touch(23));
assert.equal(ws.frames.length,1);advance(5);
assert.equal(last().x,8);assert.equal(ws.frames.length,2);
advance(1);rawMove(touch(25));pointerUp(touch(28,'pointerup'));
assert.equal(last().x,5);assert.equal(ws.frames.reduce((n,p)=>n+p.x,0),18);
assert(ws.frames.every(p=>!p.k.length));advance(20);assert.equal(ws.frames.length,3);
pointerDown(touch(0,'pointerdown'));pointerMove(touch(.5));pointerMove(touch(1.25));
assert.equal(last().x,1);pointerMove(touch(10));pointerUp(touch(10,'pointercancel'));
assert.equal(last().x,0);const afterCancel=ws.frames.length;advance(100);
assert.equal(ws.frames.length,afterCancel);
ws.frames.length=0;
pointerDown(touch(5,'pointerdown'));advance(1200);pointerUp(touch(5,'pointerup'));
pointerDown(touch(5,'pointerdown',surface,1,2));assert.equal(touches.size,0);
assert(ws.frames.every(p=>!p.k.length));assert.equal(pulses.length,0);
pointerDown(touch(5,'pointerdown',jump));assert.equal(last().k[0],'space');
advance(1200);pointerUp(touch(5,'pointerup',jump));assert.equal(pulses.length,0);
assert.equal(last().k.length,0);
pointerDown(touch(5,'pointerdown',secondary));assert.equal(last().k[0],'mouse2');
advance(100);pointerUp(touch(5,'pointerup',secondary));assert.equal(pulses.length,1);
assert.equal(last().k.length,0);
pointerDown(touch(50,'pointerdown'));advance(50);pointerUp(touch(50,'pointerup'));
assert.equal(ws.frames.at(-2).k[0],'mouse1');assert.equal(last().k.length,0);
assert.equal(pulses.length,1);
// Large flicks preserve overflow across intervals instead of dropping delta.
ws.frames.length=0;advance(20);
pointerDown(touch(0,'pointerdown'));rawMove(touch(700));
assert.equal(ws.frames.length,1);assert.equal(last().x,512);
advance(7);assert.equal(ws.frames.length,2);assert.equal(last().x,188);
pointerUp(touch(700,'pointerup'));
// Soft backpressure tolerates small queues and flushes cleanly once drained.
ws.frames.length=0;advance(20);ws.bufferedAmount=1024;
pointerDown(touch(0,'pointerdown'));rawMove(touch(6));
assert.equal(ws.frames.length,1);assert.equal(last().x,6);
advance(6.6);rawMove(touch(10));
assert.equal(ws.frames.length,2);assert.equal(last().x,4);
ws.bufferedAmount=2500;advance(7);rawMove(touch(15));
assert.equal(ws.frames.length,2);
ws.bufferedAmount=0;advance(7);
assert.equal(ws.frames.length,3);assert.equal(last().x,5);
pointerUp(touch(15,'pointerup'));
console.log('PASS  immediate motion, sample coalescing, overflow, backpressure, final delta, cancellation, quiet holds, left tap and SEC');
`,motion);
