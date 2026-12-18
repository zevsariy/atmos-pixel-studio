import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {parseProject,encodeAnimation,packets} from '../public/core.js';
const root=new URL('../public/presets/',import.meta.url);
test('all 200 presets are animated projects accepted by the upload encoder',async()=>{
  const items=JSON.parse(await readFile(new URL('index.json',root),'utf8'));
  assert.equal(items.length,200);assert.equal(new Set(items.map(p=>p.id)).size,200);
  for(const item of items){
    const p=parseProject(await readFile(new URL(item.project,root),'utf8'));
    assert.equal(p.frames.length,item.frames);assert.equal(p.delay,item.delay);
    assert.ok(new Set(p.frames.map(f=>Buffer.from(f).toString('base64'))).size>1,item.id);
    const stream=encodeAnimation(p.frames,p.delay,54);
    assert.ok(packets(stream,64).length>0);
    const gif=await readFile(new URL(item.gif,root));
    assert.match(gif.toString('ascii',0,6),/^GIF8[79]a$/);assert.equal(gif.readUInt16LE(6),51);assert.equal(gif.readUInt16LE(8),5);
    assert.ok((await readFile(new URL(item.poster,root))).length>0);
  }
});
