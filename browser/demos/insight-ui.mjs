import {alphabet, recognize} from "./insight-reader.mjs";

const get=id=>document.getElementById(id);
const canvas=get("sign"), ctx=canvas.getContext("2d",{willReadFrequently:true});
const speak=get("speak"), stop=get("stop"), result=get("reading"), status=get("status");
let version=0, current="", ready=false;
const speech=window.speechSynthesis;
function clearReading(){
  if(speech) speech.cancel();
  result.textContent=""; current=""; speak.disabled=true; stop.disabled=true;
}
function example(){
  version++; clearReading();
  const word=get("example").value, scale=12, padding=18;
  canvas.width=padding*2+(word.length*6-1)*scale; canvas.height=padding*2+7*scale;
  ctx.fillStyle="#fff"; ctx.fillRect(0,0,canvas.width,canvas.height);ctx.fillStyle="#161a25";
  [...word].forEach((letter,i)=>alphabet[letter].forEach((row,y)=>{
    for(let x=0;x<5;x++) if(row & (16>>x)) ctx.fillRect(padding+(i*6+x)*scale,padding+y*scale,scale,scale);
  }));
  get("file").value=""; ready=true; get("recognize").disabled=false;
  canvas.setAttribute("aria-label","Example block sign"); status.textContent="Example loaded. Choose Read image.";
}
get("example").addEventListener("change",example);
get("load").addEventListener("click",example);
get("file").addEventListener("change",async event=>{
  const file=event.target.files[0]; if(!file) return;
  const id=++version; clearReading(); ready=false; get("recognize").disabled=true;
  ctx.clearRect(0,0,canvas.width,canvas.height); canvas.setAttribute("aria-label","Sign preview");
  status.textContent="Opening image…"; let bitmap;
  try{
    if(!["image/png","image/jpeg"].includes(file.type)||file.size>4_000_000) throw Error("Choose a PNG or JPEG smaller than 4 MB.");
    bitmap=await createImageBitmap(file);
    if(id!==version) return;
    if(bitmap.width*bitmap.height>2_000_000 || Math.max(bitmap.width,bitmap.height)>4096) throw Error("Crop the image to two megapixels or less and at most 4096 pixels per side.");
    canvas.width=bitmap.width;canvas.height=bitmap.height;
    ctx.fillStyle="#fff";ctx.fillRect(0,0,canvas.width,canvas.height);ctx.drawImage(bitmap,0,0);
    ready=true;get("recognize").disabled=false;status.textContent="Image loaded. Choose Read image.";
  }catch(error){if(id===version) status.textContent=error.message||"This image could not be opened.";}
  finally{bitmap?.close();}
});
get("recognize").addEventListener("click",()=>{
  if(!ready)return;
  clearReading(); const answer=recognize(ctx.getImageData(0,0,canvas.width,canvas.height));
  current=answer.text;result.textContent=current||"No text found";status.textContent=answer.message;
  speak.disabled=!current||current.includes("?")||!speech;
  if(!speech)status.textContent+=" Speech is unavailable in this browser.";
});
speak.addEventListener("click",()=>{
  speech.cancel();const utterance=new SpeechSynthesisUtterance(current);
  utterance.lang="en-US";utterance.onend=utterance.onerror=()=>{stop.disabled=true;};stop.disabled=false;
  speech.speak(utterance);
});
stop.addEventListener("click",()=>{speech.cancel();stop.disabled=true;});
window.addEventListener("pagehide",()=>speech?.cancel());
example();
