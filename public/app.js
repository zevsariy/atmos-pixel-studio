import {WIDTH,HEIGHT,FRAME_BYTES,fitRect,sampleTimeline,encodeAnimation,parseProject} from './core.js';
import {AtmosDevice} from './hid.js';
const $=id=>document.getElementById(id),device=new AtmosDevice();
let frames=[],current=0,delay=100,playing=false,timer,source=null,busy=false;
function status(text,error=false){$('status').textContent=text;$('status').classList.toggle('error',error);}
function stop(){playing=false;clearTimeout(timer);$('play').textContent='Воспроизвести';}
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
  $('stats').textContent=`${frames.length} кадров · RGB888`;$('duration').textContent=`${(frames.length*delay/1000).toFixed(2)} сек`;
  $('frames').replaceChildren();
  frames.forEach((f,i)=>{const b=document.createElement('button');b.className='frame';b.setAttribute('aria-label',`Кадр ${i+1}`);const c=document.createElement('canvas');c.width=WIDTH;c.height=HEIGHT;paint(c,f);const label=document.createElement('span');label.textContent=String(i+1).padStart(2,'0');b.append(c,label);b.onclick=()=>{stop();current=i;draw();};$('frames').append(b);});
  $('send').disabled=!device.info||busy||!device.info.maxFrames||frames.length>device.info.maxFrames;draw();
}
function tick(){if(!playing)return;current=(current+1)%frames.length;draw();timer=setTimeout(tick,delay);}
function setBusy(value){busy=value;document.querySelectorAll('button,input,select').forEach(e=>e.disabled=value);if(!value){$('conversion').disabled=!source;refresh();}}
async function action(fn){if(busy)return;setBusy(true);try{await fn();}catch(e){status(e.message||String(e),true);}finally{setBusy(false);}}
async function convert(){
  if(!source)throw Error('Сначала выберите GIF или изображение.');
  if(!globalThis.ImageDecoder)throw Error('Для импорта нужен Chrome или Edge с поддержкой ImageDecoder.');
  stop();status('Преобразую изображение…');
  const decoder=new ImageDecoder({data:source.bytes.slice(0),type:source.type});
  try{
    await decoder.tracks.ready;const count=decoder.tracks.selectedTrack.frameCount;
    if(count>2000)throw Error('В исходнике больше 2000 кадров. Сократите GIF перед импортом.');
    const converted=[],durations=[],canvas=document.createElement('canvas');canvas.width=WIDTH;canvas.height=HEIGHT;
    const ctx=canvas.getContext('2d',{willReadFrequently:true});ctx.imageSmoothingEnabled=$('sampling').value==='smooth';ctx.imageSmoothingQuality='high';
    for(let i=0;i<count;i++){
      const {image}=await decoder.decode({frameIndex:i,completeFramesOnly:true});
      try{
        if(image.displayWidth*image.displayHeight>16000000)throw Error('Размер изображения больше 16 мегапикселей.');
        ctx.fillStyle='#000';ctx.fillRect(0,0,WIDTH,HEIGHT);ctx.drawImage(image,...fitRect(image.displayWidth,image.displayHeight,$('fit').value));
        const rgba=ctx.getImageData(0,0,WIDTH,HEIGHT).data,rgb=new Uint8Array(FRAME_BYTES),brightness=+$('brightness').value/100;
        for(let p=0,j=0;p<rgba.length;p+=4)for(let k=0;k<3;k++)rgb[j++]=Math.min(255,Math.round(rgba[p+k]*brightness));
        converted.push(rgb);durations.push(Math.max(10,(image.duration||100000)/1000));
      }finally{image.close();}
    }
    const indices=count===1?[0]:sampleTimeline(durations,delay,+$('start').value*1000,$('end').value?+$('end').value*1000:Infinity);
    frames=indices.map(i=>converted[i].slice());current=0;$('filename').textContent=source.name;refresh();
    status(`Готово: ${frames.length} кадров. Исходник ${count} кадров; длительность результата ${(frames.length*delay/1000).toFixed(2)} сек.${device.info&&frames.length>device.info.maxFrames?' Превышен лимит клавиатуры — сократите фрагмент.':''}`);
  }finally{decoder.close();}
}
$('file').onchange=e=>action(async()=>{const f=e.target.files[0];if(!f)return;if(f.size>30*1024*1024)throw Error('Выберите файл меньше 30 МБ.');source={bytes:await f.arrayBuffer(),type:f.type||'image/gif',name:f.name};$('start').value=0;$('end').value='';$('conversion').disabled=false;await convert();});
$('convert').onclick=()=>action(convert);
$('example').onclick=()=>action(async()=>{source={bytes:await(await fetch('example.gif')).arrayBuffer(),type:'image/gif',name:'Тест: красный 100 мс, зелёный 300 мс, синий 100 мс'};$('start').value=0;$('end').value='';await convert();});
$('brightness').oninput=()=>{$('brightnessValue').value=$('brightness').value+'%';};
$('delay').oninput=()=>{delay=+$('delay').value;$('delayValue').value=delay+' мс';$('duration').textContent=(frames.length*delay/1000).toFixed(2)+' сек';if(source)status('Интервал изменён. Нажмите «Применить к исходнику», чтобы заново учесть исходные паузы GIF.');};
$('play').onclick=()=>{if(playing){stop();return;}playing=true;$('play').textContent='Пауза';timer=setTimeout(tick,delay);};
$('scrub').oninput=()=>{stop();current=+$('scrub').value;draw();};
$('duplicate').onclick=()=>{if(frames.length>=1000){status('В редакторе максимум 1000 кадров.',true);return;}stop();frames.splice(current+1,0,frames[current].slice());current++;refresh();};
$('remove').onclick=()=>{stop();if(frames.length>1)frames.splice(current,1);else frames[0].fill(0);refresh();};
$('clear').onclick=()=>{stop();frames[current].fill(0);refresh();};
function brush(e){if(busy)return;stop();const rect=$('preview').getBoundingClientRect(),x=Math.floor((e.clientX-rect.left)/rect.width*WIDTH),y=Math.floor((e.clientY-rect.top)/rect.height*HEIGHT);if(x<0||x>=WIDTH||y<0||y>=HEIGHT)return;const color=$('color').value;frames[current].set([1,3,5].map(i=>parseInt(color.slice(i,i+2),16)),(y*WIDTH+x)*3);draw();paint($('frames').children[current].querySelector('canvas'),frames[current]);}
$('preview').onpointerdown=e=>{$('preview').setPointerCapture(e.pointerId);brush(e);};$('preview').onpointermove=e=>{if(e.buttons===1)brush(e);};
function download(name,data,type){const u=URL.createObjectURL(new Blob([data],{type})),a=document.createElement('a');a.href=u;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(u),1000);}
$('save').onclick=()=>download('atmos-pixels.json',JSON.stringify({format:'atmos-pixel-studio/1',width:WIDTH,height:HEIGHT,delay,frames:frames.map(f=>Array.from(f))}),'application/json');
$('binary').onclick=()=>download('atmos-animation.rgb',encodeAnimation(frames,delay),'application/octet-stream');
$('project').onchange=e=>action(async()=>{const f=e.target.files[0];if(!f)return;if(f.size>5*1024*1024)throw Error('Проект больше 5 МБ.');const p=parseProject(await f.text());stop();frames=p.frames;delay=p.delay;source=null;current=0;$('delay').value=delay;$('delayValue').value=delay+' мс';$('filename').textContent=f.name;status('Проект открыт.');});
$('connect').onclick=()=>action(async()=>{stop();const info=await device.connect();$('device').textContent=`ATMOS 87 · прошивка ${info.firmware.toFixed(2)} · лимит ${info.maxFrames} кадров`;$('connect').textContent='Переподключить';status('Модель подтверждена. Прочитаны сведения; анимация не изменялась.');});
$('send').onclick=()=>action(async()=>{stop();$('progress').hidden=false;$('progress').value=0;status('Загружаю анимацию. Не отключайте кабель.');try{await device.write(frames,delay,(n,total)=>{$('progress').value=n/total;});status('Все пакеты подтверждены клавиатурой. Проверьте анимацию на pixel grid.');}catch(e){throw Error(`Загрузка прервана; анимация могла записаться частично. ${e.message}`);}finally{$('progress').hidden=true;}});
navigator.hid?.addEventListener('disconnect',e=>{if(e.device===device.control||e.device===device.bulk){device.info=null;$('device').textContent='Клавиатура отключена.';$('send').disabled=true;status('Соединение с клавиатурой потеряно.',true);}});
// Small, deliberately paused demo: useful before selecting a file.
frames=Array.from({length:12},(_,t)=>{const f=new Uint8Array(FRAME_BYTES);for(let x=0;x<WIDTH;x++){const y=Math.round(2+2*Math.sin(x*.27-t*.5));f.set([95,165+Math.round(x/51*80),240],(y*WIDTH+x)*3);}return f;});
$('conversion').disabled=true;refresh();

let presetList=[],presetCategory='Все';
async function loadPreset(item){
  await action(async()=>{
    const response=await fetch(`presets/${item.project}`);
    if(!response.ok)throw Error('Не удалось открыть пресет.');
    const p=parseProject(await response.text());
    stop();frames=p.frames;delay=p.delay;source=null;current=0;
    $('delay').value=delay;$('delayValue').value=delay+' мс';$('filename').textContent=item.name;
    $('start').value=0;$('end').value='';
    status(`Выбран «${item.name}»: ${frames.length} кадров, ${(frames.length*delay/1000).toFixed(2)} сек.${device.info&&frames.length>device.info.maxFrames?' Пресет превышает лимит подключённой клавиатуры.':''}`);
  });
}
function renderPresets(){
  $('presets').replaceChildren();
  for(const item of presetList.filter(p=>presetCategory==='Все'||p.category===presetCategory)){
    const card=document.createElement('article');card.className='preset-card';
    const image=document.createElement('img');image.src=`presets/${item.poster}`;image.alt=item.name;image.width=510;image.height=50;image.loading='lazy';
    const title=document.createElement('h3');title.textContent=item.name;
    const desc=document.createElement('p');desc.textContent=item.description;
    const meta=document.createElement('small');meta.textContent=`${item.frames} кадров · ${(item.frames*item.delay/1000).toFixed(2)} сек`;
    const controls=document.createElement('div');controls.className='preset-actions';
    const choose=document.createElement('button');choose.textContent='Выбрать';choose.setAttribute('aria-label',`Выбрать: ${item.name}`);choose.disabled=busy;choose.onclick=()=>loadPreset(item);
    const gif=document.createElement('a');gif.href=`presets/${item.gif}`;gif.download=item.gif;gif.textContent='GIF';gif.setAttribute('aria-label',`Скачать GIF: ${item.name}`);
    const project=document.createElement('a');project.href=`presets/${item.project}`;project.download=item.project;project.textContent='Проект';project.setAttribute('aria-label',`Скачать проект: ${item.name}`);
    const animate=()=>{if(!matchMedia('(prefers-reduced-motion: reduce)').matches)image.src=`presets/${item.gif}`;};
    const pause=()=>{image.src=`presets/${item.poster}`;};
    card.onpointerenter=animate;card.onpointerleave=pause;choose.onfocus=animate;choose.onblur=pause;
    controls.append(choose,gif,project);card.append(image,title,desc,meta,controls);$('presets').append(card);
  }
}
document.querySelectorAll('[data-category]').forEach(button=>button.onclick=()=>{
  presetCategory=button.dataset.category;
  document.querySelectorAll('[data-category]').forEach(b=>b.setAttribute('aria-pressed',String(b===button)));renderPresets();
});
fetch('presets/index.json').then(r=>{if(!r.ok)throw Error();return r.json();}).then(list=>{presetList=list;renderPresets();}).catch(()=>{$('presets').textContent='Библиотека недоступна. Обновите страницу после запуска локального сервера.';});
