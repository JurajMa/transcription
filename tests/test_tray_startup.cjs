const {readFileSync} = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const source = readFileSync('static/app.js', 'utf8');

async function check({key='synthetic', mic=true, permission='granted', f4=true, tray=true, windows=true}={}) {
  const elements = new Map();
  const get = id => {
    if (!elements.has(id)) elements.set(id, {value:'',type:'password',classList:{toggle(){}},
      addEventListener(){},appendChild(){},innerHTML:''});
    return elements.get(id);
  };
  const calls = [];
  const api = {
    async get_saved_openai_key(){return key;},
    async should_start_in_tray(){return windows;},
    async set_hotkey_mode(enabled){calls.push(['f4',enabled]);return enabled && f4;},
    async finish_startup(hide){calls.push(['finish',hide]);return hide && tray;},
  };
  const context = vm.createContext({console,
    document:{getElementById:get,createElement(){return {};}},
    window:{pywebview:{api},addEventListener(){}},
    navigator:{permissions:{async query(){return {state:permission};}},mediaDevices:{async getUserMedia(){
      calls.push(['mic']); if(!mic) throw new Error('denied');
      return {getTracks(){return [{stop(){calls.push(['stop']);}}];}};
    }}}
  });
  vm.runInContext(source, context);
  await new Promise(setImmediate);
  const hidden = calls.some(c=>c[0]==='finish' && c[1]);
  assert.equal(hidden, Boolean(windows && key && mic && f4));
  const enabled = Boolean(windows && key && mic && f4 && tray);
  assert.equal(vm.runInContext('hotkeyModeEnabled',context),enabled);
  if(windows && !enabled) assert.deepEqual(calls.at(-1),['finish',false]);
  if(!windows || !key) assert(!calls.some(c=>c[0]==='mic'));
  if(windows && key && permission!=='granted') assert.deepEqual(calls[0],['finish',false]);
  if(enabled) assert.deepEqual(calls.at(-1),['finish',true]);
}
(async()=>{
  await check(); await check({key:null}); await check({mic:false});
  await check({f4:false}); await check({tray:false});
  await check({permission:'prompt'}); await check({windows:false});
  console.log('7 tray startup scenarios passed');
})().catch(e=>{console.error(e);process.exitCode=1;});
