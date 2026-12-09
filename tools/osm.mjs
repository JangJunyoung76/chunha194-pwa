// OSM 데이터(ODbL)에서 게임 지도용 해안선·강·호수를 뽑아 간추린다
import fs from 'fs';
import osmtogeojson from 'osmtogeojson';
const r6=v=>Math.round(v*100)/100;
const land=JSON.parse(fs.readFileSync('land.json','utf8'));
const rings=[];for(const f of land.features){const g=f.geometry;if(!g)continue;const polys=g.type==='Polygon'?[g.coordinates]:g.coordinates;for(const p of polys){const ring=p[0];if(ring.length>=4)rings.push(ring.map(([x,y])=>[r6(x),r6(y)]))}}
const pick=(file)=>{if(!fs.existsSync(file))return [];const j=JSON.parse(fs.readFileSync(file,'utf8'));if(!Array.isArray(j.elements))return [];return osmtogeojson(j).features};
const rivers={};for(const f of pick('rivers.osm.json')){const n=f.properties['name:en']||f.properties.name||'';const g=f.geometry;if(!g)continue;
  const lines=g.type==='LineString'?[g.coordinates]:g.type==='MultiLineString'?g.coordinates:[];(rivers[n]=rivers[n]||[]).push(...lines)}
const lakes=[];for(const f of pick('lakes.osm.json')){const g=f.geometry;if(!g)continue;const polys=g.type==='Polygon'?[g.coordinates]:g.type==='MultiPolygon'?g.coordinates:[];
  for(const p of polys)lakes.push({n:f.properties['name:en']||f.properties.name||'',r:p[0]})}
fs.writeFileSync('rivers-raw.json',JSON.stringify({type:'FeatureCollection',features:Object.entries(rivers).flatMap(([n,ls])=>ls.map(c=>({type:'Feature',properties:{n},geometry:{type:'LineString',coordinates:c}})))}));
fs.writeFileSync('lakes-raw.json',JSON.stringify({type:'FeatureCollection',features:lakes.map(l=>({type:'Feature',properties:{n:l.n},geometry:{type:'Polygon',coordinates:[l.r]}}))}));
fs.writeFileSync('land-rings.json',JSON.stringify(rings));
console.log('rings',rings.length,'rivers',Object.keys(rivers).length,'lakes',lakes.length);
