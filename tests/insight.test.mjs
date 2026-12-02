import test from "node:test";
import assert from "node:assert/strict";
import {alphabet,recognize} from "../browser/demos/insight-reader.mjs";

const heldOut=[
  "#####  #...#  #####  #####",
  "#....  #...#  ..#..  ..#..",
  "#....  .#.#.  ..#..  ..#..",
  "####.  ..#..  ..#..  ..#..",
  "#....  .#.#.  ..#..  ..#..",
  "#....  #...#  ..#..  ..#..",
  "####.  #...#  #####  ..#..", // One missing pixel in the lower E stroke.
];
function image(lines,scale=1,offset=0,light=255,dark=0){
  const width=lines[0].length*scale+offset+2,height=lines.length*scale+offset+2;
  const data=new Uint8ClampedArray(width*height*4).fill(255);
  for(let y=0;y<height;y++)for(let x=0;x<width;x++){
    const char=lines[Math.floor((y-offset)/scale)]?.[Math.floor((x-offset)/scale)];
    data.fill(char==="#"?dark:light,(y*width+x)*4,(y*width+x)*4+3);
  }
  return {width,height,data};
}
test("independently drawn imperfect EXIT holds at several offsets and scales",()=>{
  for(const s of [1,2,5])for(const off of [0,2,7])assert.equal(recognize(image(heldOut,s,off)).text,"EXIT");
});
test("all supported letters",()=>{
  for(const [letter,rows] of Object.entries(alphabet)){
    const lines=rows.map(r=>r.toString(2).padStart(5,"0").replaceAll("1","#"));
    assert.equal(recognize(image(lines)).text,letter);
  }
});
test("blank or low-contrast input is rejected",()=>{
  assert.equal(recognize(image(["....."])).text,"");
  assert.equal(recognize(image(heldOut,1,1,170,160)).text,"");
});
test("unknown, thin, and touching shapes remain unknown",()=>{
  assert.equal(recognize(image(Array(7).fill("#####"))).text,"?");
  assert.equal(recognize(image(Array(7).fill("#"))).text,"?");
  assert.equal(recognize(image(heldOut.map(l=>l.replaceAll("  ","")))).text,"?");
});
test("invalid buffers and unsupported dimensions are rejected",()=>{
  assert.throws(()=>recognize({width:4,height:3,data:[]}));
  assert.throws(()=>recognize({width:4000,height:4000,data:[]}));
});
