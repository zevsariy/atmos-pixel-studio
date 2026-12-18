import {test} from 'node:test';
import assert from 'node:assert/strict';
import {encodeAnimation,packets,sampleTimeline,fitRect,parseProject,FRAME_BYTES} from '../public/core.js';
import {exchange} from '../public/hid.js';
test('RGB rows and little-endian loop header survive packet roundtrip',()=>{
  const f=new Uint8Array(FRAME_BYTES);f.set([255,0,0]);f.set([0,255,0],150);f.set([0,0,255],612);f.set([255,255,255],762);
  const bytes=encodeAnimation([f,f],100);
  assert.deepEqual([...bytes.slice(0,4)],[2,0,10,0]);
  const ps=packets(bytes,64),all=Uint8Array.from(ps.flatMap(p=>[...p.slice(8)]));
  assert.deepEqual(all.slice(0,bytes.length),bytes);assert.ok(all.slice(bytes.length).every(x=>x===0));
  assert.deepEqual([...ps[1].slice(0,8)],[170,65,0,1,0,28,0,0]);
});
test('stock header retains exact-boundary quirk and big-endian sequence',()=>{
  assert.deepEqual([...packets(new Uint8Array(56),64)[0].slice(0,8)],[170,65,0,0,0,2,0,0]);
  assert.deepEqual([...packets(new Uint8Array(56*257),64)[256].slice(2,6)],[1,0,1,2]);
});
test('invalid lengths, timing and board limit rejected',()=>{
  assert.throws(()=>encodeAnimation([new Uint8Array(12)],100));
  assert.throws(()=>encodeAnimation([new Uint8Array(FRAME_BYTES)],25));
  assert.throws(()=>encodeAnimation([new Uint8Array(FRAME_BYTES)],100,0));
});
test('variable GIF delays resampled with holds and skips, trimming respected',()=>{
  assert.deepEqual(sampleTimeline([100,300,100],100),[0,1,1,1,2]);
  assert.deepEqual(sampleTimeline([20,20,20,20,20],100),[0]);
  assert.deepEqual(sampleTimeline([100,300,100],100,200,450),[1,1,2]);
  assert.throws(()=>sampleTimeline([100],100,200));
});
test('fit modes preserve geometry',()=>{
  assert.deepEqual(fitRect(100,100,'contain'),[23,0,5,5]);
  assert.deepEqual(fitRect(100,100,'cover'),[0,-23,51,51]);
  assert.deepEqual(fitRect(100,100,'stretch'),[0,0,51,5]);
});
test('projects reject out of range bytes instead of wrapping',()=>{
  const p={format:'atmos-pixel-studio/1',width:51,height:5,delay:100,frames:[Array(FRAME_BYTES).fill(0)]};
  assert.equal(parseProject(JSON.stringify(p)).frames[0].length,765);
  p.frames[0][0]=256;assert.throws(()=>parseProject(JSON.stringify(p)));
});
class MockHid extends EventTarget{
  sendReport(id,data){this.sent=data;const ignored=new Event('inputreport');ignored.data=new DataView(Uint8Array.from([85,16,0,0,0,0,0,0]).buffer);this.dispatchEvent(ignored);const e=new Event('inputreport');e.data=new DataView(Uint8Array.from([85,65,0,0,0,0,0,0]).buffer);this.dispatchEvent(e);return Promise.resolve();}
}
test('HID waiter installed before send and ignores unrelated commands',async()=>{
  const d=new MockHid();const result=await exchange(d,{id:0},Uint8Array.from([170,65]),50);assert.equal(result[1],65);
});
test('HID timeout fails rather than reporting success',async()=>{
  const d=new EventTarget();d.sendReport=async()=>{};await assert.rejects(exchange(d,{id:0},Uint8Array.from([170,65]),10),/did not respond/);
});
