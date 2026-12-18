import {t,setLocale,getLocale,languages,categoryKey,presetName} from './i18n.js';
import {WIDTH,HEIGHT,FRAME_BYTES,fitRect,sampleTimeline,encodeAnimation,parseProject} from './core.js';
import {AtmosDevice} from './hid.js';
const $=id=>document.getElementById(id),device=new AtmosDevice();
let frames=[],current=0,delay=100,playing=false,timer,source=null,busy=false;
let presetList=[],presetCategory='all',selectedPreset=null,filenameKey='demo',lastStatus={key:'ready',params:{},error:false};
try{setLocale(localStorage.getItem('atmos-language'));}catch{}
function showStatus(){const {key,params,error}=lastStatus;const values=key==='selected'&&selectedPreset?{...params,name:presetName(selectedPreset)}:params;$('status').textContent=t(key,values);$('status').classList.toggle('error',error);}
function notify(key,params={},error=false){lastStatus={key,params,error};showStatus();}
function applyLanguage(){
 document.documentElement.lang=getLocale();$('language').value=getLocale();
 document.querySelectorAll('[data-i18n]').forEach(e=>e.textContent=t(e.dataset.i18n));
 document.querySelectorAll('[data-i18n-aria]').forEach(e=>e.setAttribute('aria-label',t(e.dataset.i18nAria)));
 document.querySelectorAll('[data-i18n-placeholder]').forEach(e=>e.placeholder=t(e.dataset.i18nPlaceholder));
 $('play').textContent=t(playing?'pause':'play');$('delayValue').value=t('ms',{n:delay});
 $('connect').textContent=t(device.info?'reconnect':'connect');
 $('device').textContent=device.info?t('device',{version:device.info.firmware.toFixed(2),n:device.info.maxFrames}):t('noDevice');
 if(selectedPreset)$('filename').textContent=presetName(selectedPreset);else if(filenameKey)$('filename').textContent=t(filenameKey);
 $('libraryHint').textContent=t('libraryHint',{count:presetList.length||200});$('downloadAll').textContent=t('downloadAll',{count:presetList.length||200});
 renderCategories();renderPresets();refresh();showStatus();
}
$('language').onchange=()=>{setLocale($('language').value);try{localStorage.setItem('atmos-language',getLocale());}catch{}applyLanguage();};
function status(text,error=false){notify('errUnknown',{error:text},error);}
function stop(){playing=false;clearTimeout(timer);$('play').textContent=t('play');}
function paint(canvas,data,dots=false){
  const c=canvas.getContext('2d');c.fillStyle='#101b2c';c.fillRect(0,0,canvas.width,canvas.height);
  const w=canvas.width/WIDTH,h=canvas.height/HEIGHT;
  for(let y=0;y<HEIGHT;y++)for(let x=0;x<WIDTH;x++){
    const i=(y*WIDTH+x)*3;c.fillStyle=`rgb(${data[i]},${data[i+1]},${data[i+2]})`;
    const gap=dots?Math.max(1,w*.15):0;c.fillRect(x*w+gap,y*h+gap,w-gap*2,h-gap*2);
  }
}
function draw(){
  paint($('preview'),frames[current],true);$('scrub').value=current;$('counter').textContent=`${current+1} / ${frames.length}`;
  document.querySelectorAll('.frame').forEach((b,i)=>b.setAttribute('aria-pressed',String(i===current)));
}
function refresh(){
  current=Math.min(current,frames.length-1);$('scrub').max=frames.length-1;
  $('stats').textContent=t('stats',{n:frames.length});$('duration').textContent=t('seconds',{n:(frames.length*delay/1000).toFixed(2)});
  $('frames').replaceChildren();
  frames.forEach((f,i)=>{const b=document.createElement('button');b.className='frame';b.setAttribute('aria-label',t('frame',{n:i+1}));const c=document.createElement('canvas');c.width=WIDTH;c.height=HEIGHT;paint(c,f);const label=document.createElement('span');label.textContent=String(i+1).padStart(2,'0');b.append(c,label);b.onclick=()=>{stop();current=i;draw();};$('frames').append(b);});
  $('send').disabled=!device.info||busy||!device.info.maxFrames||frames.length>device.info.maxFrames;draw();
}
function tick(){if(!playing)return;current=(current+1)%frames.length;draw();timer=setTimeout(tick,delay);}
function setBusy(value){busy=value;document.querySelectorAll('button,input,select').forEach(e=>e.disabled=value);if(!value){$('conversion').disabled=!source;refresh();}}
async function action(fn){if(busy)return;setBusy(true);try{await fn();}catch(e){status(e.message||String(e),true);}finally{setBusy(false);}}
async function convert(){
  if(!source)throw Error(t('errSource'));
  if(!globalThis.ImageDecoder)throw Error(t('errDecoder'));
  stop();notify('converting',{});
  const decoder=new ImageDecoder({data:source.bytes.slice(0),type:source.type});
  try{
    await decoder.tracks.ready;const count=decoder.tracks.selectedTrack.frameCount;
    if(count>2000)throw Error(t('errSourceFrames'));
    const converted=[],durations=[],canvas=document.createElement('canvas');canvas.width=WIDTH;canvas.height=HEIGHT;
    const ctx=canvas.getContext('2d',{willReadFrequently:true});ctx.imageSmoothingEnabled=$('sampling').value==='smooth';ctx.imageSmoothingQuality='high';
    for(let i=0;i<count;i++){
      const {image}=await decoder.decode({frameIndex:i,completeFramesOnly:true});
      try{
        if(image.displayWidth*image.displayHeight>16000000)throw Error(t('errPixels'));
        ctx.fillStyle='#000';ctx.fillRect(0,0,WIDTH,HEIGHT);ctx.drawImage(image,...fitRect(image.displayWidth,image.displayHeight,$('fit').value));
        const rgba=ctx.getImageData(0,0,WIDTH,HEIGHT).data,rgb=new Uint8Array(FRAME_BYTES),brightness=+$('brightness').value/100;
        for(let p=0,j=0;p<rgba.length;p+=4)for(let k=0;k<3;k++)rgb[j++]=Math.min(255,Math.round(rgba[p+k]*brightness));
        converted.push(rgb);durations.push(Math.max(10,(image.duration||100000)/1000));
      }finally{image.close();}
    }
    const indices=count===1?[0]:sampleTimeline(durations,delay,+$('start').value*1000,$('end').value?+$('end').value*1000:Infinity);
    frames=indices.map(i=>converted[i].slice());current=0;selectedPreset=null;filenameKey=source.example?'exampleName':null;$('filename').textContent=source.example?t('exampleName'):source.name;refresh();
    notify('converted',{n:frames.length,source:count,s:(frames.length*delay/1000).toFixed(2)});if(device.info&&frames.length>device.info.maxFrames)status(t('limitWarning'),true);
  }finally{decoder.close();}
}
$('file').onchange=e=>action(async()=>{const f=e.target.files[0];if(!f)return;if(f.size>30*1024*1024)throw Error(t('errFile'));source={bytes:await f.arrayBuffer(),type:f.type||'image/gif',name:f.name};$('start').value=0;$('end').value='';$('conversion').disabled=false;await convert();});
$('convert').onclick=()=>action(convert);
$('example').onclick=()=>action(async()=>{source={bytes:await(await fetch('example.gif')).arrayBuffer(),type:'image/gif',name:'Timing demo',example:true};$('start').value=0;$('end').value='';await convert();});
$('brightness').oninput=()=>{$('brightnessValue').value=$('brightness').value+'%';};
$('delay').oninput=()=>{delay=+$('delay').value;$('delayValue').value=t('ms',{n:delay});$('duration').textContent=t('seconds',{n:(frames.length*delay/1000).toFixed(2)});if(source)notify('timingChanged',{});};
$('play').onclick=()=>{if(playing){stop();return;}playing=true;$('play').textContent=t('pause');timer=setTimeout(tick,delay);};
$('scrub').oninput=()=>{stop();current=+$('scrub').value;draw();};
$('duplicate').onclick=()=>{if(frames.length>=1000){notify('errMax',{},true);return;}stop();frames.splice(current+1,0,frames[current].slice());current++;refresh();};
$('remove').onclick=()=>{stop();if(frames.length>1)frames.splice(current,1);else frames[0].fill(0);refresh();};
$('clear').onclick=()=>{stop();frames[current].fill(0);refresh();};
function brush(e){if(busy)return;stop();const rect=$('preview').getBoundingClientRect(),x=Math.floor((e.clientX-rect.left)/rect.width*WIDTH),y=Math.floor((e.clientY-rect.top)/rect.height*HEIGHT);if(x<0||x>=WIDTH||y<0||y>=HEIGHT)return;const color=$('color').value;frames[current].set([1,3,5].map(i=>parseInt(color.slice(i,i+2),16)),(y*WIDTH+x)*3);draw();paint($('frames').children[current].querySelector('canvas'),frames[current]);}
$('preview').onpointerdown=e=>{$('preview').setPointerCapture(e.pointerId);brush(e);};$('preview').onpointermove=e=>{if(e.buttons===1)brush(e);};
function download(name,data,type){const u=URL.createObjectURL(new Blob([data],{type})),a=document.createElement('a');a.href=u;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(u),1000);}
$('save').onclick=()=>download('atmos-pixels.json',JSON.stringify({format:'atmos-pixel-studio/1',width:WIDTH,height:HEIGHT,delay,frames:frames.map(f=>Array.from(f))}),'application/json');
$('binary').onclick=()=>download('atmos-animation.rgb',encodeAnimation(frames,delay),'application/octet-stream');
$('project').onchange=e=>action(async()=>{const f=e.target.files[0];if(!f)return;if(f.size>5*1024*1024)throw Error(t('errProjectSize'));const p=parseProject(await f.text());stop();frames=p.frames;delay=p.delay;source=null;current=0;$('delay').value=delay;$('delayValue').value=t('ms',{n:delay});selectedPreset=null;filenameKey=null;$('filename').textContent=f.name;notify('projectOpened',{});});
$('connect').onclick=()=>action(async()=>{stop();const info=await device.connect();$('device').textContent=t('device',{version:info.firmware.toFixed(2),n:info.maxFrames});$('connect').textContent=t('reconnect');notify('connected',{});});
$('send').onclick=()=>action(async()=>{stop();$('progress').hidden=false;$('progress').value=0;notify('uploading',{});try{await device.write(frames,delay,(n,total)=>{$('progress').value=n/total;});notify('uploaded',{});}catch(e){throw Error(t('interrupted',{error:e.message}));}finally{$('progress').hidden=true;}});
navigator.hid?.addEventListener('disconnect',e=>{if(e.device===device.control||e.device===device.bulk){device.info=null;$('device').textContent=t('disconnected');$('send').disabled=true;notify('disconnected',{},true);}});
// Small, deliberately paused demo: useful before selecting a file.
frames=Array.from({length:12},(_,t)=>{const f=new Uint8Array(FRAME_BYTES);for(let x=0;x<WIDTH;x++){const y=Math.round(2+2*Math.sin(x*.27-t*.5));f.set([95,165+Math.round(x/51*80),240],(y*WIDTH+x)*3);}return f;});
$('conversion').disabled=true;refresh();


async function loadPreset(item){
  await action(async()=>{
    const response=await fetch(`presets/${item.project}`);
    if(!response.ok)throw Error(t('errPreset'));
    const p=parseProject(await response.text());
    stop();frames=p.frames;delay=p.delay;source=null;current=0;
    $('delay').value=delay;$('delayValue').value=t('ms',{n:delay});selectedPreset=item;filenameKey=null;$('filename').textContent=presetName(item);
    $('start').value=0;$('end').value='';
    notify('selected',{name:presetName(item),n:frames.length,s:(frames.length*delay/1000).toFixed(2)});if(device.info&&frames.length>device.info.maxFrames)status(t('limitWarning'),true);
  });
}
function renderPresets(){
 const search=$('search').value.trim().toLocaleLowerCase();
  $('presets').replaceChildren();
  for(const item of presetList.filter(p=>(presetCategory==='all'||categoryKey(p.category)===presetCategory)&&(!search||[...Object.values(p.names||{}),p.name,t(categoryKey(p.category))].join(' ').toLocaleLowerCase().includes(search)))){
    const card=document.createElement('article');card.className='preset-card';
    const image=document.createElement('img');image.src=`presets/${item.poster}`;image.alt=presetName(item);image.width=510;image.height=50;image.loading='lazy';
    const title=document.createElement('h3');title.textContent=presetName(item);
    const desc=document.createElement('p');desc.textContent=t('visualDesc',{category:t(categoryKey(item.category))});
    const meta=document.createElement('small');meta.textContent=t('meta',{n:item.frames,s:(item.frames*item.delay/1000).toFixed(2)});
    const controls=document.createElement('div');controls.className='preset-actions';
    const choose=document.createElement('button');choose.textContent=t('choose');choose.setAttribute('aria-label',t('chooseLabel',{name:presetName(item)}));choose.disabled=busy;choose.onclick=()=>loadPreset(item);
    const gif=document.createElement('a');gif.href=`presets/${item.gif}`;gif.download=item.gif;gif.textContent='GIF';gif.setAttribute('aria-label',t('gifLabel',{name:presetName(item)}));
    const project=document.createElement('a');project.href=`presets/${item.project}`;project.download=item.project;project.textContent=t('project');project.setAttribute('aria-label',t('projectLabel',{name:presetName(item)}));
    const animate=()=>{if(!matchMedia('(prefers-reduced-motion: reduce)').matches)image.src=`presets/${item.gif}`;};
    const pause=()=>{image.src=`presets/${item.poster}`;};
    card.onpointerenter=animate;card.onpointerleave=pause;choose.onfocus=animate;choose.onblur=pause;
    controls.append(choose,gif,project);card.append(image,title,desc,meta,controls);$('presets').append(card);
  }
 if(!$('presets').children.length)$('presets').textContent=t(presetList.length?'noResults':'loading');
}

function renderCategories(){
 $('categories').replaceChildren();
 for(const key of ['all',...new Set(presetList.map(p=>categoryKey(p.category)))]){
  const b=document.createElement('button');b.dataset.category=key;b.textContent=t(key);b.disabled=busy;b.setAttribute('aria-pressed',String(key===presetCategory));
  b.onclick=()=>{presetCategory=key;renderCategories();renderPresets();};$('categories').append(b);
 }
}
$('search').oninput=renderPresets;
applyLanguage();
fetch('presets/index.json').then(r=>{if(!r.ok)throw Error();return r.json();}).then(list=>{presetList=list;applyLanguage();}).catch(()=>{$('presets').textContent=t('libraryError');});
