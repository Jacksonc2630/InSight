// Seven-row block signs. Each value is a row of five pixels, high bit on the left.
export const alphabet = Object.freeze({
  E: [31, 16, 16, 30, 16, 16, 31], X: [17, 17, 10, 4, 10, 17, 17],
  I: [31, 4, 4, 4, 4, 4, 31], T: [31, 4, 4, 4, 4, 4, 4],
  S: [15, 16, 16, 14, 1, 1, 30], O: [14, 17, 17, 17, 17, 17, 14],
  P: [30, 17, 17, 30, 16, 16, 16], N: [17, 25, 25, 21, 19, 19, 17],
});

export function recognize({width: w, height: h, data}) {
  if (!Number.isInteger(w) || !Number.isInteger(h) || w < 1 || h < 1 ||
      w*h > 2_000_000 || data.length !== w*h*4) throw Error("Image size is unsupported.");
  const value = new Uint8Array(w*h);
  let light = 0, dark = 255;
  for (let i=0; i<value.length; i++) {
    const k=i*4, alpha=data[k+3]/255;
    const y=Math.round((0.299*data[k]+0.587*data[k+1]+0.114*data[k+2])*alpha+255*(1-alpha));
    value[i]=y; dark=Math.min(dark,y); light=Math.max(light,y);
  }
  if (light-dark < 50) return {text:"", message:"No readable contrast. Try dark letters on a light background."};
  const threshold=(light+dark)/2, runs=[];
  let x=0;
  const occupied = col => { for(let y=0;y<h;y++) if(value[y*w+col]<threshold) return true; return false; };
  while(x<w) {
    if(!occupied(x)) {x++; continue;}
    const left=x;
    while(x<w && occupied(x)) x++;
    runs.push([left,x]);
    if(runs.length>60) return {text:"",message:"Too many separate marks. Crop to one short line."};
  }
  let text="";
  for(const [left,right] of runs) {
    let top=h,bottom=0;
    for(let y=0;y<h;y++) for(let col=left;col<right;col++) if(value[y*w+col]<threshold) {
      top=Math.min(top,y); bottom=Math.max(bottom,y+1); break;
    }
    const gw=right-left, gh=bottom-top;
    if(gw<5 || gh<7 || gw/gh<0.54 || gw/gh>0.92) {text+="?";continue;}
    const cells=new Uint32Array(35), counts=new Uint32Array(35);
    for(let dy=0;dy<gh;dy++) for(let dx=0;dx<gw;dx++) {
      const idx=Math.floor(dy*7/gh)*5+Math.floor(dx*5/gw);
      cells[idx]+=Number(value[(top+dy)*w+left+dx]<threshold); counts[idx]++;
    }
    const ranked=Object.entries(alphabet).map(([letter,rows])=>{
      let error=0;
      for(let i=0;i<35;i++){
        const bit=(rows[Math.floor(i/5)]>>(4-i%5))&1;
        error+=Math.abs(bit-cells[i]/counts[i]);
      }
      return {letter,error};
    }).sort((a,b)=>a.error-b.error);
    text+=ranked[0].error<=2.25 && ranked[1].error-ranked[0].error>=1.5 ? ranked[0].letter : "?";
  }
  return {text, message:text.includes("?")?"Some shapes were unclear. A question mark marks each one.":"Reading complete."};
}
