// Geofabrik OSM 추출본에서 이름으로 주요 강·호수를 고르고, 육지 다각형을 링으로 정리한다 (© OpenStreetMap contributors, ODbL)
import fs from 'fs';
const r2=v=>Math.round(v*100)/100;
const land=JSON.parse(fs.readFileSync('land.json','utf8'));
const rings=[];for(const f of land.features){const g=f.geometry;if(!g)continue;const polys=g.type==='Polygon'?[g.coordinates]:g.coordinates;for(const p of polys){const ring=p[0];if(ring&&ring.length>=4)rings.push(ring.map(([x,y])=>[r2(x),r2(y)]))}}
fs.writeFileSync('land-rings.json',JSON.stringify(rings));
const RIV={'Yellow River':['黄河'],'Yangtze':['长江','金沙江','通天河','川江'],'Han River (China)':['汉江','汉水'],'Huai River':['淮河'],'Wei River':['渭河'],'Fen River':['汾河'],'Luo River':['洛河'],'Min River':['岷江'],'Jialing River':['嘉陵江'],'Gan River':['赣江'],'Xiang River':['湘江'],'Qiantang River':['钱塘江','富春江','新安江'],'Liao River':['辽河'],'Yalu River':['鸭绿江','압록강','압록강 (鴨綠江)'],'Taedong River':['대동강'],'Han River (Korea)':['한강'],'Nakdong River':['낙동강'],'Red River':['Sông Hồng','红河','元江'],'Xi River':['西江','珠江'],'Wu River':['乌江'],'Yuan River':['沅江'],'Hai River':['海河']};
const LAKE={'Dongting Lake':['洞庭湖'],'Poyang Lake':['鄱阳湖'],'Taihu':['太湖'],'Qinghai Lake':['青海湖'],'Chaohu':['巢湖'],'Dianchi':['滇池'],'Hongze Lake':['洪泽湖']};
const match=(props,tbl)=>{const n=props.name||'',zh=props['name:zh']||'',ko=props['name:ko']||'',vi=props['name:vi']||'';for(const [k,arr] of Object.entries(tbl))if(arr.some(a=>n===a||zh===a||ko===a||vi===a||n.startsWith(a+' ')||n.startsWith(a+'(')))return k;return null};
const rv=[],lk=[];
for(const f of fs.readdirSync('.').filter(x=>x.endsWith('-w.geojsonseq'))){
  const lines=fs.readFileSync(f,'utf8').split('\n');
  for(const ln of lines){const t=ln.replace(/^\x1e/,'').trim();if(!t)continue;let ft;try{ft=JSON.parse(t)}catch(e){continue}const p=ft.properties||{},g=ft.geometry;if(!g)continue;
    if(p.waterway==='river'&&g.type==='LineString'){const k=match(p,RIV);if(k)rv.push({type:'Feature',properties:{n:k},geometry:g})}
    else if(p.natural==='water'&&(g.type==='Polygon'||g.type==='MultiPolygon')){const k=match(p,LAKE);if(k)lk.push({type:'Feature',properties:{n:k},geometry:g})}}}
fs.writeFileSync('rivers-raw.json',JSON.stringify({type:'FeatureCollection',features:rv}));
fs.writeFileSync('lakes-raw.json',JSON.stringify({type:'FeatureCollection',features:lk}));
console.log('rings',rings.length,'river ways',rv.length,'lakes',lk.length,[...new Set(rv.map(x=>x.properties.n))].join('|'));
