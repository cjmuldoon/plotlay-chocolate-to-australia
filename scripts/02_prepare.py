"""Where Australia's cocoa and chocolate come from, from FAOSTAT (CC BY 4.0), placed at Natural Earth label points
(public domain).
   python3 -I py/02_prepare.py data raw/ne_50m_admin_0_countries.geojson
Writes data/partners.csv (one row per country Australia reported cocoa or chocolate imports from in the year, more
than zero tonnes), data/partners_by_year.csv (the same tonnes for every year since 2014) and data/numbers_py.json.
Tonnes are product weight as reported, summed over cocoa beans (661), cocoa paste (662), cocoa butter (664), cocoa
powder and cake (665) and chocolate products (666); husks and shells (663) are left out.
grown_t: the country's own cocoa bean crop that year (FAOSTAT QCL, item 661). grown_state: grows (a crop figure for the
year), none (FAOSTAT has never recorded a cocoa crop there), no figure (a grower with no figure for the year)."""
import csv, json, sys

data, ne_path = sys.argv[1], sys.argv[2]
YEAR, FIRST = '2024', 2014
ITEMS = {'661': 'beans', '662': 'paste', '664': 'butter', '665': 'powder', '666': 'chocolate'}
NAMES = {'Viet Nam': 'Vietnam', 'United Republic of Tanzania': 'Tanzania', 'China, mainland': 'China', 'United States of America': 'United States',
         'Bolivia (Plurinational State of)': 'Bolivia', "Lao People's Democratic Republic": 'Laos', 'Netherlands (Kingdom of the)': 'Netherlands',
         'China, Taiwan Province of': 'Taiwan', 'Congo': 'Republic of the Congo', 'United Kingdom of Great Britain and Northern Ireland': 'United Kingdom',
         'Republic of Korea': 'South Korea', 'Türkiye': 'Turkey', 'Iran (Islamic Republic of)': 'Iran', 'Russian Federation': 'Russia',
         'Venezuela (Bolivarian Republic of)': 'Venezuela', 'China, Hong Kong SAR': 'Hong Kong', 'Czechia': 'Czech Republic', 'Republic of Moldova': 'Moldova'}
m49 = lambda s: s.strip("'").lstrip('0')

tm = [x for x in csv.DictReader(open(f'{data}/tm_cocoa.csv')) if x['Reporter Countries'] == 'Australia' and x['Item Code'] in ITEMS and x['Element'] == 'Import quantity']
qcl = [x for x in csv.DictReader(open(f'{data}/qcl_cocoa.csv')) if x['Item Code'] == '661' and x['Element'] == 'Production']
crop = {}
for x in qcl: crop.setdefault(m49(x['Area Code (M49)']), {})[x['Year']] = (float(x['Value']) if x['Value'] else None, x['Flag'])
ne = json.load(open(ne_path))
place = {}
for f in ne['features']:
    p = f['properties']
    for k in ('ISO_N3', 'UN_A3'):
        code = str(p.get(k) or '').lstrip('0')
        if code and code != '-99' and code not in place: place[code] = (p['LABEL_Y'], p['LABEL_X'], p['ADM0_A3'])
# (France and Norway carry -99 as ISO_N3 in Natural Earth: placed by name)
for f in ne['features']:
    p = f['properties']
    if p['ADM0_A3'] == 'FRA': place['250'] = (p['LABEL_Y'], p['LABEL_X'], 'FRA')
    if p['ADM0_A3'] == 'NOR': place['578'] = (p['LABEL_Y'], p['LABEL_X'], 'NOR')

def by_partner(year):
    d = {}
    for x in tm:
        if x['Year'] != year: continue
        code = m49(x['Partner Country Code (M49)'])
        r = d.setdefault(code, {'name': x['Partner Countries'], **{v: 0.0 for v in ITEMS.values()}, 'flags': set()})
        r[ITEMS[x['Item Code']]] += float(x['Value'] or 0); r['flags'].add(x['Flag'])
    return d

now = by_partner(YEAR)
rows, total = [], sum(sum(r[v] for v in ITEMS.values()) for r in now.values())
for code, r in now.items():
    t = sum(r[v] for v in ITEMS.values())
    if t <= 0: continue
    if code not in place: sys.exit(f'No Natural Earth place for {r["name"]} ({code})')
    lat, lng, a3 = place[code]
    c = crop.get(code, {})
    g, gflag = c.get(YEAR, (None, None))
    state = 'grows' if g else ('none' if not any(v[0] for v in c.values()) else 'no figure')
    cocoa = r['beans'] + r['paste'] + r['butter'] + r['powder']
    rows.append({'key': a3, 'name': NAMES.get(r['name'], r['name']), 'lat': round(lat, 3), 'lng': round(lng, 3), 'to_australia_t': round(t, 1),
                 'chocolate_t': round(r['chocolate'], 1), 'cocoa_t': round(cocoa, 1), 'beans_t': round(r['beans'], 1), 'paste_t': round(r['paste'], 1),
                 'butter_t': round(r['butter'], 1), 'powder_t': round(r['powder'], 1), 'mostly': 'Chocolate' if r['chocolate'] >= cocoa else 'Cocoa',
                 'share_pct': round(100 * t / total, 2), 'grown_t': round(g) if g else '', 'grown_state': state, 'crop_flag': gflag or ''})
rows.sort(key=lambda r: -r['to_australia_t'])
with open(f'{data}/partners.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
keys = {r['key'] for r in rows}
by, tot_by_year, choc_by_year = [], {}, {}
for y in range(FIRST, int(YEAR) + 1):
    d = by_partner(str(y))
    tot_by_year[str(y)] = round(sum(sum(r[v] for v in ITEMS.values()) for r in d.values()))
    choc_by_year[str(y)] = round(sum(r['chocolate'] for r in d.values()))
    for code, r in d.items():
        if code in place and place[code][2] in keys: by.append({'key': place[code][2], 'year': str(y), 'to_australia_t': round(sum(r[v] for v in ITEMS.values()), 1)})
by.sort(key=lambda r: (r['year'], r['key']))
with open(f'{data}/partners_by_year.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['key', 'year', 'to_australia_t']); w.writeheader(); w.writerows(by)
world = [x for x in qcl if x['Area'] == 'World' and x['Year'] == YEAR]
wc = float(world[0]['Value'])
choc = sum(r['chocolate_t'] for r in rows)
none_choc = sum(r['chocolate_t'] for r in rows if r['grown_state'] == 'none')
none_all = sum(r['to_australia_t'] for r in rows if r['grown_state'] == 'none')
civ = next(r for r in rows if r['key'] == 'CIV'); gha = next(r for r in rows if r['key'] == 'GHA')
growers = sorted([r for r in rows if r['grown_state'] == 'grows'], key=lambda r: -r['grown_t'])
N = {'year': YEAR, 'countries': len(rows), 'total_t': round(total), 'chocolate_t': round(choc), 'cocoa_t': round(total - choc),
     'chocolate_from_non_growers_pct': round(100 * none_choc / choc, 1), 'all_from_non_growers_pct': round(100 * none_all / total, 1),
     'world_crop_t': round(wc), 'civ': {'grown_t': civ['grown_t'], 'world_share_pct': round(100 * civ['grown_t'] / wc, 1), 'to_australia_t': civ['to_australia_t'], 'share_pct': civ['share_pct']},
     'gha': {'grown_t': gha['grown_t'], 'world_share_pct': round(100 * gha['grown_t'] / wc, 1), 'to_australia_t': gha['to_australia_t'], 'share_pct': gha['share_pct']},
     'top_growers_sending': [{k: r[k] for k in ('name', 'grown_t', 'to_australia_t', 'share_pct')} for r in growers[:8]],
     'top': [{k: r[k] for k in ('name', 'to_australia_t', 'chocolate_t', 'cocoa_t', 'share_pct', 'grown_t', 'grown_state')} for r in rows[:12]],
     'none': [r['name'] for r in rows if r['grown_state'] == 'none'], 'no_figure': [r['name'] for r in rows if r['grown_state'] == 'no figure'],
     'total_by_year': tot_by_year, 'chocolate_by_year': choc_by_year}
json.dump(N, open(f'{data}/numbers_py.json', 'w'), indent=1)
print(json.dumps({k: v for k, v in N.items() if k not in ('none',)}, indent=1))
