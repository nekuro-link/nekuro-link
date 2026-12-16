// Run with simple-icons@16.41.0 and @napi-rs/canvas@0.1.80.
// Only rasterize trusted numeric paths. No SVG markup, scripts or URLs are loaded.
const {createCanvas,Path2D} = require('@napi-rs/canvas');
const db=Object.values(require('simple-icons'));
const fs=require('fs');
const W=24,scale=4,N=W*scale;
const ctx=createCanvas(N,N).getContext('2d');
ctx.scale(scale,scale);
const data={};
for(const icon of db){
  ctx.clearRect(0,0,W,W);
  ctx.fill(new Path2D(icon.path));
  const {data:p}=ctx.getImageData(0,0,N,N);
  const rows=Buffer.alloc(72);
  for(let y=0;y<W;y++){
    for(let x=0;x<W;x++){
      let a=0;
      for(let i=0;i<scale;i++)for(let j=0;j<scale;j++)
        a+=p[((y*scale+i)*N+x*scale+j)*4+3];
      if(a>=255*scale*scale*.41)rows[3*y+(x>>3)]|=128>>(x%8);
    }
  }
  if(rows.some(Boolean))data[icon.slug]=[icon.title,icon.hex,rows.toString('base64')];
}
let sorted=Object.keys(data).sort();
fs.writeFileSync(__dirname+'/brands.json','{\n'+sorted.map(k=>JSON.stringify(k)+':'+JSON.stringify(data[k])).join(',\n')+'\n}\n');
console.log(sorted.length);
