import fs from 'fs';
const r=v=>Math.round(v*100)/100;
const land=JSON.parse(fs.readFileSync('land-rings.json','utf8'));
const rv=JSON.parse(fs.readFileSync('rivers.json','utf8')),lk=JSON.parse(fs.readFileSync('lakes.json','utf8'));
const rivers={};for(const f of rv.features){const n=f.properties.n;const g=f.geometry;if(!g)continue;const ls=g.type==='LineString'?[g.coordinates]:g.coordinates;for(const c of ls)if(c.length>1)(rivers[n]=rivers[n]||[]).push(c.map(([x,y])=>[r(x),r(y)]))}
const lakes=lk.features.filter(f=>f.geometry).map(f=>({n:f.properties.n,r:(f.geometry.type==='Polygon'?f.geometry.coordinates[0]:f.geometry.coordinates[0][0]).map(([x,y])=>[r(x),r(y)])}));
const out={attribution:'© OpenStreetMap contributors, ODbL 1.0 (https://www.openstreetmap.org/copyright)',bbox:[78,5,135,52],land,rivers,lakes};
fs.mkdirSync('docs/data',{recursive:true});fs.writeFileSync('docs/data/osm-china.json',JSON.stringify(out));
console.log('bytes',fs.statSync('docs/data/osm-china.json').size,'rivers',Object.keys(rivers),'lakes',lakes.map(l=>l.n));
