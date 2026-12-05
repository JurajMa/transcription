const {readFileSync} = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const source = readFileSync('static/audio-monitor.js', 'utf8');

function harness({state='running', unavailable=false}={}) {
  let now=0, tick, amplitude=0, reads=0, closed=0, cleared=0, stoppedTracks=0;
  const events=new Map(), reports=[], connections=[];
  const track={readyState:'live', enabled:true, muted:false,
    addEventListener(name,fn){events.set(name,fn);},
    removeEventListener(name){events.delete(name);}, stop(){stoppedTracks++;}};
  const analyser={fftSize:0,getFloatTimeDomainData(data){reads++;data.fill(amplitude);},disconnect(){}};
  const context={state,createAnalyser(){return analyser;},
    createMediaStreamSource(){return {connect(node){connections.push(node);},disconnect(){}};},
    resume(){return Promise.resolve();},close(){closed++;return Promise.resolve();}};
  const window={AudioContext:class {constructor(){if(unavailable)throw new Error('unavailable');return context;}}};
  vm.runInNewContext(source, {window,Float32Array,Math,performance:{now:()=>now},
    setInterval(fn){tick=fn;return 1;},clearInterval(){cleared++;}});
  const monitor=window.createMicrophoneMonitor({getAudioTracks:()=>[track]},value=>reports.push(value));
  return {reports,track,events,context,monitor,connections,analyser,
    advance(ms,value=amplitude){now+=ms;amplitude=value;tick();},
    counts:()=>({reads,closed,cleared,stoppedTracks})};
}

{
  const h=harness();
  h.advance(4999); assert.deepEqual(h.reports,[]);
  h.advance(1); assert.deepEqual(h.reports,[true]);
  h.advance(250,.005); assert.deepEqual(h.reports,[true]);
  h.advance(250,.005); assert.deepEqual(h.reports,[true,false]);
  h.advance(4000,0); assert.deepEqual(h.reports,[true,false]);
  h.advance(250,.005); h.advance(4000,0); assert.deepEqual(h.reports,[true,false]);
  h.advance(1000,0); assert.deepEqual(h.reports,[true,false,true]);
  assert.deepEqual(h.connections,[h.analyser]); // No playback connection.
  h.monitor.stop(); h.monitor.stop(); h.advance(10000,.5);
  assert.deepEqual(h.reports,[true,false,true]);
  assert.equal(h.events.size,0);
  assert.deepEqual({...h.counts(),reads:0},{reads:0,closed:1,cleared:1,stoppedTracks:0});
}
for(const kind of ['muted','ended','disabled']) {
  const h=harness();
  if(kind==='muted'){h.track.muted=true;h.events.get('mute')();}
  if(kind==='ended'){h.track.readyState='ended';h.events.get('ended')();}
  if(kind==='disabled'){h.track.enabled=false;h.advance(250);}
  assert.deepEqual(h.reports,[true]);
  h.track.muted=false;h.track.readyState='live';h.track.enabled=true;
  h.advance(250,.005);h.advance(250,.005);
  assert.deepEqual(h.reports,[true,false]);
  h.monitor.stop();
}
{
  const h=harness({state:'suspended'});
  h.advance(5000,.5); assert.deepEqual(h.reports,[true]);assert.equal(h.counts().reads,0);
  h.context.state='running';h.advance(250,.005);h.advance(250,.005);
  assert.deepEqual(h.reports,[true,false]);h.monitor.stop();
}
{
  const h=harness({unavailable:true});h.advance(5000);
  assert.deepEqual(h.reports,[true]);h.monitor.stop();
}
{
  const h=harness();h.advance(250,.002);h.advance(250,.002);
  for(let n=0;n<30;n++)h.advance(250,.002);
  assert.deepEqual(h.reports,[]);h.monitor.stop();
}
console.log('7 audio monitor scenarios passed (silence, recovery, pauses, device loss, cleanup, suspended/unavailable analysis, quiet input)');
