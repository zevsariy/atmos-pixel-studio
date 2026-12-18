import {encodeAnimation,packets} from './core.js';
const CONTROL=[65384,65408,65376,65280,65281,65307],BULK=65383;
function descriptor(device,pages){
  const walk=cs=>cs.flatMap(c=>[c,...walk(c.children||[])]);
  const c=walk(device.collections).find(c=>pages.includes(c.usagePage)&&c.outputReports?.length);
  const r=c?.outputReports[0];
  if(!r)throw Error('Не найден HID-канал.');
  const size=r.items.reduce((s,i)=>s+i.reportSize*i.reportCount,0)/8;
  if(!Number.isInteger(size)||size<9)throw Error('Неизвестный HID-дескриптор.');
  return {id:r.reportId,size};
}
export function exchange(device,report,packet,timeout=2000){
  return new Promise((resolve,reject)=>{
    let timer;
    const done=(error,data)=>{clearTimeout(timer);device.removeEventListener('inputreport',onInput);error?reject(error):resolve(data);};
    const onInput=e=>{
      const b=new Uint8Array(e.data.buffer,e.data.byteOffset,e.data.byteLength);
      if(b.length>=8&&b[0]===0x55&&b[1]===packet[1])done(null,b.slice());
    };
    device.addEventListener('inputreport',onInput);
    timer=setTimeout(()=>done(Error('Клавиатура не ответила. Закройте AETHER и переподключите USB.')),timeout);
    Promise.resolve().then(()=>device.sendReport(report.id,packet)).catch(e=>done(e));
  });
}
export class AtmosDevice{
  async connect(){
    if(!navigator.hid)throw Error('Откройте редактор в Chrome или Edge на компьютере.');
    await this.close();
    const selected=await navigator.hid.requestDevice({filters:[{vendorId:0x0c45,productId:0x8009}]});
    if(!selected.length)throw Error('Подключение отменено.');
    // Select interfaces only from this chooser result; never take another paired keyboard.
    const has=(d,p)=>{try{return !!descriptor(d,p);}catch{return false;}};
    this.control=selected.find(d=>has(d,CONTROL));this.bulk=selected.find(d=>has(d,[BULK]));
    try{
      if(!this.control)throw Error('Не найден управляющий интерфейс. Подключите клавиатуру кабелем.');
      this.cr=descriptor(this.control,CONTROL);await this.control.open();
      const info=new Uint8Array(48),chunk=this.cr.size-8;
      for(let offset=0;offset<48;offset+=chunk){
        const n=Math.min(chunk,48-offset),p=new Uint8Array(this.cr.size);
        p.set([0xaa,0x10,n,offset&255,offset>>8,0,+(offset+n===48),0]);
        const reply=await exchange(this.control,this.cr,p);
        if(reply.length<8+n||(reply[3]|reply[4]<<8)!==offset)throw Error('Некорректный ответ сведений об устройстве.');
        info.set(reply.subarray(8,8+n),offset);
      }
      const u16=i=>info[i]|info[i+1]<<8;
      if(u16(12)!==12||u16(14)!==30)throw Error('Устройство не подтверждено как ATMOS 87.');
      this.info={model:'ATMOS 87',maxFrames:u16(26),firmware:((info[8]&15)+(info[8]>>4)*10+info[9]*100)/100,raw:Array.from(info)};
      return this.info;
    }catch(e){await this.close();throw e;}
  }
  async write(frames,delay,onProgress){
    if(this.busy)throw Error('Запись уже идёт.');
    if(!this.info||!this.control?.opened)throw Error('Сначала подключите клавиатуру.');
    if(!this.info.maxFrames)throw Error('Клавиатура не сообщила доступный лимит кадров.');
    if(!this.bulk)throw Error('Не найден канал экрана. Повторите подключение по USB.');
    const data=encodeAnimation(frames,delay,this.info.maxFrames),report=descriptor(this.bulk,[BULK]);
    this.busy=true;
    try{
      if(!this.bulk.opened)await this.bulk.open();
      const list=packets(data,report.size);
      for(let i=0;i<list.length;i++){await exchange(this.bulk,report,list[i]);onProgress?.(i+1,list.length);}
    }finally{this.busy=false;}
  }
  async close(){
    for(const d of new Set([this.control,this.bulk]))if(d?.opened)await d.close().catch(()=>{});
    this.control=null;this.bulk=null;this.info=null;
  }
}
