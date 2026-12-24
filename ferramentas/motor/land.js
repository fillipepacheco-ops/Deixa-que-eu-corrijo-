const t=require('topojson-client'),fs=require('fs');
const w=JSON.parse(fs.readFileSync('node_modules/world-atlas/land-50m.json'));
const rings=g=>g.type=='Polygon'?g.coordinates:g.type=='MultiPolygon'?g.coordinates.flat():[];
let o=[];for(const f of t.feature(w,w.objects.land).features)o.push(...rings(f.geometry).filter(r=>r.length>12));
fs.writeFileSync('land.json',JSON.stringify(o));
const c=JSON.parse(fs.readFileSync('node_modules/world-atlas/countries-50m.json'));
const b=t.feature(c,c.objects.countries).features.find(f=>f.id=='076');
const r=rings(b.geometry).sort((x,y)=>y.length-x.length)[0];fs.writeFileSync('brasil.json',JSON.stringify(r));console.log(o.length,r.length);
