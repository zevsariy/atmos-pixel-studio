import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {languages,messages,setLocale,t,presetName} from '../public/i18n.js';
import {parseProject} from '../public/core.js';

test('four complete locales have matching interpolation parameters',()=>{
 assert.deepEqual(Object.keys(languages),['en','ru','ms','zh']);
 for(const [key,values] of Object.entries(messages)){
  assert.equal(values.length,4,key);
  const placeholders=s=>[...s.matchAll(/\{(\w+)\}/g)].map(m=>m[1]).sort();
  for(const value of values){assert.ok(value.trim(),key);assert.deepEqual(placeholders(value),placeholders(values[0]),key);}
 }
 for(const lang of Object.keys(languages)){
  setLocale(lang);assert.ok(!t('meta',{n:48,s:'3.84'}).includes('{'));
  assert.throws(()=>parseProject('null'),{message:t('errProject')});
  assert.throws(()=>parseProject('{'),{message:t('errProject')});
 }
 assert.equal(setLocale('not-a-language'),'en');assert.equal(t('play'),'Play');
});

test('HTML translation bindings exist and preserve accessible labels',async()=>{
 const html=await readFile(new URL('../public/index.html',import.meta.url),'utf8');
 for(const match of html.matchAll(/data-i18n(?:-aria|-placeholder)?="([^"]+)"/g))assert.ok(messages[match[1]],match[1]);
 assert.match(html,/<html lang="en">/);
 assert.match(html,/<select id="language">/);
});

test('240 localized preset names, seven packs of 20 and four fan packs of 10',async()=>{
 const list=JSON.parse(await readFile(new URL('../public/presets/index.json',import.meta.url),'utf8'));
 for(const item of list){
  for(const lang of Object.keys(languages)){assert.ok(item.names?.[lang],`${item.id}:${lang}`);setLocale(lang);assert.equal(presetName(item),item.names[lang]);}
 }
 for(const category of ['bts','china','space','ocean','animals','arcade','abstract'])assert.equal(list.filter(i=>i.category===category).length,20,category);
 for(const category of ['bts-logo','bt21','suga','suga-names'])assert.equal(list.filter(i=>i.category===category).length,10,category);
 setLocale('en');
});
