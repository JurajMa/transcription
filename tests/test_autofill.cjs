// Run the real UI script in a minimal DOM; never use an actual API key.
const { readFileSync } = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const source = readFileSync('static/app.js', 'utf8');

async function scenario({ key = 'synthetic-test-value', manual, reject = false, bridge = true } = {}) {
  const elements = new Map();
  const element = id => {
    if (!elements.has(id)) elements.set(id, {
      value: '', type: 'password', classList: { toggle() {} }, handlers: {},
      addEventListener(name, fn) { this.handlers[name] = fn; },
    });
    return elements.get(id);
  };
  let resolve, fail, calls = 0;
  const pending = new Promise((r, f) => { resolve = r; fail = f; });
  const window = { addEventListener() {} };
  if (bridge) window.pywebview = { api: { get_saved_openai_key() { calls++; return pending; } } };
  const context = vm.createContext({ document: { getElementById: element }, window, console });
  vm.runInContext(source, context);
  if (manual !== undefined) {
    element('apiKeyInput').value = manual;
    element('apiKeyInput').handlers.input();
  }
  if (bridge && reject) fail(new Error('synthetic failure')); else resolve(key);
  await new Promise(setImmediate);
  await vm.runInContext('setupDesktopBridge()', context);
  assert.equal(calls, bridge ? 1 : 0);
  assert.equal(element('apiKeyInput').value, manual !== undefined ? manual : (bridge && !reject && key ? key : ''));
  assert.equal(element('apiKeyInput').type, 'password');
  assert.equal(element('recordButton').disabled, !element('apiKeyInput').value);
}

(async () => {
  await scenario();
  await scenario({ key: null });
  await scenario({ manual: 'user-entered' });
  await scenario({ manual: '' }); // User typed then cleared: respect that decision.
  await scenario({ reject: true });
  await scenario({ bridge: false });
  console.log('6 autofill scenarios passed');
})().catch(error => { console.error(error); process.exitCode = 1; });
