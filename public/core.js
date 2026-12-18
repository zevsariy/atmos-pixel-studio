export const WIDTH=51, HEIGHT=5, FRAME_BYTES=WIDTH*HEIGHT*3;
export function validateFrames(frames,delay,maxFrames=1000){
  if(!Array.isArray(frames)||!frames.length||frames.length>maxFrames)throw Error(`Число кадров должно быть от 1 до ${maxFrames}.`);
  if(!Number.isInteger(delay)||delay<20||delay>560||delay%10)throw Error('Интервал должен быть кратен 10 мс, от 20 до 560 мс.');
  for(const frame of frames)if(!(frame instanceof Uint8Array)||frame.length!==FRAME_BYTES)throw Error('Неверный размер кадра.');
}
export function encodeAnimation(frames,delay,maxFrames=1000){
  validateFrames(frames,delay,maxFrames);
  const data=new Uint8Array(4+frames.length*FRAME_BYTES),view=new DataView(data.buffer);
  view.setUint16(0,frames.length,true);view.setUint16(2,delay/10,true);
  frames.forEach((f,i)=>data.set(f,4+i*FRAME_BYTES));return data;
}
export function packets(data,packetSize){
  if(!Number.isInteger(packetSize)||packetSize<9||packetSize>65536)throw Error('Неизвестный размер HID-пакета.');
  const size=packetSize-8, count=Math.ceil(data.length/size),floor=Math.floor(data.length/size);
  return Array.from({length:count},(_,i)=>{
    const p=new Uint8Array(packetSize);
    // Stock AETHER count uses floor high-byte and (floor+1) low-byte, even at exact boundaries.
    p.set([0xaa,0x41,i>>8&255,i&255,floor>>8&255,(floor+1)&255,0,0]);
    p.set(data.subarray(i*size,(i+1)*size),8);return p;
  });
}
export function sampleTimeline(durations,step,start=0,end=Infinity){
  const total=durations.reduce((a,b)=>a+b,0);end=Math.min(end,total);
  if(!(step>=20)||!Number.isFinite(start)||start<0||!(end>start))throw Error('Проверьте начало и конец фрагмента.');
  if(Math.ceil((end-start)/step)>1000)throw Error('Больше 1000 кадров: сократите фрагмент или увеличьте интервал.');
  const result=[];let index=0,boundary=durations[0];
  for(let t=start;t<end;t+=step){while(index<durations.length-1&&t>=boundary)boundary+=durations[++index];result.push(index);}
  return result;
}
export function fitRect(sw,sh,mode){
  if(mode==='stretch')return [0,0,WIDTH,HEIGHT];
  const scale=(mode==='cover'?Math.max:Math.min)(WIDTH/sw,HEIGHT/sh);
  return [(WIDTH-sw*scale)/2,(HEIGHT-sh*scale)/2,sw*scale,sh*scale];
}
export function parseProject(text){
  const p=JSON.parse(text);
  if(p.format!=='atmos-pixel-studio/1'||p.width!==WIDTH||p.height!==HEIGHT||!Array.isArray(p.frames)||p.frames.length>1000)throw Error('Это не проект ATMOS Pixel Studio.');
  const frames=p.frames.map(f=>{
    if(!Array.isArray(f)||f.length!==FRAME_BYTES||f.some(v=>!Number.isInteger(v)||v<0||v>255))throw Error('Повреждены данные кадра.');
    return Uint8Array.from(f);
  });validateFrames(frames,p.delay);return {...p,frames};
}
