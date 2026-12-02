// The cocoa showcase's in-app example (templates/chocolate-to-australia), built with Plotlay's own engine: a point for
// every country Australia reported cocoa or chocolate imports from in 2024 (FAOSTAT detailed trade matrix, CC BY 4.0),
// at its Natural Earth label point (public domain), with the tonnes shipped (beans, paste, butter, powder and chocolate
// products) and that country's own cocoa crop (FAOSTAT crops and livestock products, CC BY 4.0). Coloured by the crop
// on log classes in cocoa browns, countries that grow none left out in pale grey. Two map pictures, wide and square: the
// circles pushed apart (map.symbols.spread) over Natural Earth land on Equal Earth, the words in a side column
// (map.legendLook 'column'), callouts on three circles. A stacked bar chart of the twelve largest: chocolate against
// cocoa. The tonnes of every year since 2014 linked as a long table for the time slider.
//   node scripts/03_project.mjs <plotlay repo> <this folder>
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
const [PL, B] = process.argv.slice(2);
const imp = (f) => import(pathToFileURL(path.join(PL, f)).href);
const A = await imp('src/core/agent.js'), D = await imp('src/core/datalayers.js'), J = await imp('src/core/datajoin.js'), S = await imp('src/core/datastyle.js'), CS = await imp('src/core/charts.js'), F = await imp('src/core/agentframe.js');
const csv = (f) => { const [h, ...rs] = fs.readFileSync(path.join(B, f), 'utf8').trim().split(/\r?\n/).map((l) => l.split(',')); return rs.map((r) => Object.fromEntries(h.map((k, i) => [k, r[i]]))); };
const N = JSON.parse(fs.readFileSync(path.join(B, 'data/numbers_py.json'), 'utf8'));
const SOURCE = 'Cocoa: FAO, FAOSTAT detailed trade matrix and crops and livestock products (2025), CC BY 4.0. Places: Natural Earth (public domain)';
const rows = csv('data/partners.csv'), byYear = csv('data/partners_by_year.csv');
const Y = N.year, fmt = (v) => Math.round(v).toLocaleString('en-AU');
const p = A.newProject({ name: `Where Australia's chocolate comes from: ${N.countries} countries in ${Y}`, lat: 10, lng: 20, basemap: 'paper' });
const dl = D.createDataLayer(p, { name: 'Cocoa and chocolate shipped to Australia', prefix: 'K' });
const f = F.frameOf({ ...p, settings: { ...(p.settings || {}), origin: { lat: 10, lng: 20 } } });
p.settings = { ...(p.settings || {}), origin: { lat: 10, lng: 20 } };
const NUMS = ['to_australia_t', 'chocolate_t', 'cocoa_t', 'beans_t', 'paste_t', 'butter_t', 'powder_t', 'share_pct', 'grown_t'];
const num = (v) => (v === '' || v == null ? null : +v);
const made = D.addDataShapes(p, { layer: dl.id, order: 'as-is', shapes: rows.map((r) => ({ key: r.key, point: f.toM([+r.lat, +r.lng]), props: { name: r.name, ...Object.fromEntries(NUMS.map((k) => [k, num(r[k])])), mostly: r.mostly, grown_state: r.grown_state } })) });
// (the places exactly as Natural Earth gives them, not through the local metres frame)
const at = Object.fromEntries(rows.map((r) => [r.key, [+r.lat, +r.lng]]));
for (const a of D.shapesOf(p, dl)) a.coords = at[a.data.key];
for (const fl of dl.fields) if (NUMS.includes(fl.name)) fl.type = 'number';
dl.attribution = SOURCE;
const yt = J.tableFromObjects(byYear.map((r) => ({ key: r.key, year: `${r.year}-12-31`, to_australia_t: +r.to_australia_t })), { name: 'Tonnes shipped to Australia each year' });
const bY = 'b_cocoayears';
const ly = J.linkDataset(p, { layer: dl.id, table: yt, blob: bY, name: 'Tonnes each year', key: 'key', form: 'long', date: 'year', values: ['to_australia_t'], period: 'year', source: SOURCE });
const tables = { [ly.dataset.id]: yt };
// the crop on log classes: under 10,000 t, to 100,000, to 1 million, over; cocoa browns, milk to dark
S.setDataStyle(p, { layer: dl.id, by: 'field:grown_t', method: 'manual', breaks: [10000, 100000, 1000000], scale: 'log', palette: 'custom', custom: { type: 'seq', colours: ['#e8c69a', '#bf8650', '#875024', '#3f1f0c'] }, labels: 'name', leaveOut: { field: 'grown_state', equals: 'none', label: 'Grows no cocoa' } }, tables);
dl.style.title = `Colour: cocoa the country grew in ${Y} (tonnes)`;
S.setColumnLabels(p, { layer: dl.id, labels: [{ column: 'to_australia_t', label: `Tonnes to Australia, ${Y}` }, { column: 'chocolate_t', label: 'Chocolate (t)' }, { column: 'cocoa_t', label: 'Cocoa beans, paste, butter and powder (t)' }, { column: 'grown_t', label: `Cocoa grown, ${Y} (t)` }, { column: 'share_pct', label: 'Share of Australia’s imports (%)' }, { column: 'grown_state', label: 'Grows cocoa' }, { column: 'to_australia_t', dataset: ly.dataset.id, label: 'Tonnes shipped to Australia' }] });
const CALLOUTS = [
    { key: 'CIV', text: `Côte d’Ivoire grows ${Math.round(N.civ.world_share_pct)}%\nof the world’s cocoa.\nAustralia took ${fmt(N.civ.to_australia_t)} t`, dx: -40, dy: 120 },
    { key: 'MYS', text: `Malaysia grows almost none\nbut grinds it: ${fmt(rows.find((r) => r.key === 'MYS').to_australia_t)} t`, dx: -60, dy: 150 },
    { key: 'DEU', text: `Germany: ${fmt(rows.find((r) => r.key === 'DEU').to_australia_t)} t,\nnearly all chocolate`, dx: 160, dy: -60 },
];
const MAP = { symbols: { column: 'field:to_australia_t', spread: true, max: 34 }, projection: { kind: 'equal-earth', lon: 20, lat: 12, zoom: 1.3 }, graticule: 20, legendLook: 'column', labels: true, names: 14, sizeTitle: `Size: tonnes to Australia, ${Y}`, callouts: CALLOUTS };
const title = `Australia’s chocolate comes from countries that grow no cocoa`;
const sub = `${fmt(N.total_t)} tonnes of cocoa and chocolate shipped to Australia in ${Y}, a circle for each of ${N.countries} countries. ${Math.round(N.chocolate_from_non_growers_pct)}% of the chocolate came from countries with no cocoa crop.`;
CS.addChart(p, { type: 'map', source: `layer:${dl.id}`, title, subtitle: sub, credit: SOURCE, legendTitle: `Colour: cocoa grown at home, ${Y} (t)`, size: '16:9', theme: 'film', map: MAP });
CS.addChart(p, { type: 'map', source: `layer:${dl.id}`, title, subtitle: sub, credit: SOURCE, legendTitle: `Colour: cocoa grown at home, ${Y} (t)`, size: '1:1', theme: 'film', map: { ...MAP, symbols: { ...MAP.symbols, max: 19 }, names: 9, callouts: [{ key: 'CIV', text: `${Math.round(N.civ.world_share_pct)}% of the world’s cocoa,\n${fmt(N.civ.to_australia_t)} t to Australia`, dx: -10, dy: 95 }] } });
CS.addChart(p, { type: 'bar', source: `layer:${dl.id}`, x: 'name', y: ['chocolate_t', 'cocoa_t'], stack: 'stacked', top: 12, sortBy: 'to_australia_t', sort: 'desc', format: { decimals: 0 }, title: 'Chocolate comes from Europe and New Zealand, cocoa from Southeast Asia', subtitle: `Tonnes shipped to Australia in ${Y}, the 12 largest: finished chocolate against cocoa beans, paste, butter and powder`, credit: 'Source: FAO, FAOSTAT detailed trade matrix (2025), CC BY 4.0. Made in Plotlay.', size: '16:9', theme: 'film', look: { colours: ['#4a2511', '#d3a26c'] }, yLabel: 'tonnes' });
p.view = { center: [12, 20], zoom: 2 };
delete p.cloud;
const out = path.join(PL, 'templates', 'chocolate-to-australia'); fs.mkdirSync(out, { recursive: true });
fs.writeFileSync(path.join(out, 'tonnes-each-year-table.txt'), J.packTable(yt));
fs.writeFileSync(path.join(out, 'project.json'), JSON.stringify({ format: 'map-overlay-project', version: 1, project: p, blobs: { [bY]: 'tonnes-each-year-table.txt' } }));
fs.writeFileSync(path.join(B, 'numbers.json'), JSON.stringify({ ...N, matched_years: ly.dataset.report?.matched, unmatched_years: ly.dataset.report?.unmatched, shapes: made.added }, null, 1));
console.log('shapes', made.added, 'years matched', ly.dataset.report?.matched, ly.dataset.report?.unmatched, 'size', fs.statSync(path.join(out, 'project.json')).size, 'charts', p.charts.map((c) => c.type + ' ' + JSON.stringify(c.look || '')));
