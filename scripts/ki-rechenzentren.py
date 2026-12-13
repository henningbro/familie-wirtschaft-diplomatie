"""Bereitet die Epoch-AI-Daten zu KI-Rechenzentren für den Artikel auf.

Aufruf: python3 -I scripts/ki-rechenzentren.py <Ordner mit den CSV-Dateien von Epoch AI>
Erzeugt src/data/ki-rz-*.json. Quelle: https://epoch.ai/data/data-centers (CC BY 4.0).
Die Koordinaten sind von Hand auf Ort/Landkreis genau gesetzt (Epoch liefert nur Adressen).
"""
import csv, json, sys, re, collections, math
from pathlib import Path

ordner = Path(sys.argv[1])
ziel = Path(__file__).resolve().parent.parent / 'src' / 'data'
HEUTE = '2026-12-13'

# Name: (Ort, Bundesstaat/Region, Land, Breite, Länge)
O = {
 'Colossus 2': ('Memphis', 'Tennessee', 'USA', 35.05, -90.05),
 'Colossus 1': ('Memphis', 'Tennessee', 'USA', 35.08, -90.15),
 'OpenAI Stargate Abilene': ('Abilene', 'Texas', 'USA', 32.43, -99.78),
 'Crusoe Abilene Expansion': ('Abilene', 'Texas', 'USA', 32.43, -99.78),
 'OpenAI Stargate Shackelford': ('Shackelford County', 'Texas', 'USA', 32.72, -99.30),
 'Anthropic-Amazon New Carlisle': ('New Carlisle', 'Indiana', 'USA', 41.70, -86.50),
 'Meta Prometheus': ('New Albany', 'Ohio', 'USA', 40.08, -82.76),
 'Google New Albany': ('New Albany', 'Ohio', 'USA', 40.07, -82.80),
 'AWS New Albany': ('New Albany', 'Ohio', 'USA', 40.10, -82.82),
 'Microsoft Fairwater Atlanta': ('Fayetteville', 'Georgia', 'USA', 33.45, -84.45),
 'Google Pryor (North)': ('Pryor', 'Oklahoma', 'USA', 36.30, -95.32),
 'DayOne Nusajaya': ('Johor', None, 'Malaysia', 1.46, 103.62),
 'DayOne Kempas': ('Johor', None, 'Malaysia', 1.57, 103.70),
 'Bridge Data Centres MY06': ('Johor', None, 'Malaysia', 1.62, 103.57),
 'YTL Johor': ('Johor', None, 'Malaysia', 1.65, 103.60),
 'Microsoft Fairwater Wisconsin': ('Mount Pleasant', 'Wisconsin', 'USA', 42.70, -87.90),
 'OpenAI Stargate Wisconsin': ('Port Washington', 'Wisconsin', 'USA', 43.39, -87.87),
 'Google Fort Wayne': ('Fort Wayne', 'Indiana', 'USA', 41.05, -85.14),
 'Google Columbus': ('Columbus', 'Ohio', 'USA', 39.90, -83.05),
 'Google Lancaster': ('Lancaster', 'Ohio', 'USA', 39.72, -82.60),
 'Anthropic Lake Mariner': ('Barker', 'New York', 'USA', 43.33, -78.55),
 'Core42 Lake Mariner': ('Barker', 'New York', 'USA', 43.33, -78.55),
 'Google Mesa': ('Mesa', 'Arizona', 'USA', 33.38, -111.65),
 'Microsoft Goodyear': ('Goodyear', 'Arizona', 'USA', 33.43, -112.36),
 'Stream Phoenix': ('Goodyear', 'Arizona', 'USA', 33.36, -112.33),
 'Google Red Oak': ('Red Oak', 'Texas', 'USA', 32.52, -96.80),
 'xAI QTS Atlanta': ('Atlanta', 'Georgia', 'USA', 33.78, -84.41),
 'Google Council Bluffs (East)': ('Council Bluffs', 'Iowa', 'USA', 41.26, -95.85),
 'Microsoft Project Osmium': ('Cumming', 'Iowa', 'USA', 41.47, -93.76),
 'CoreWeave Denton TX': ('Denton', 'Texas', 'USA', 33.21, -97.13),
 'OpenAI Stargate UAE': ('Abu Dhabi', None, 'Vereinigte Arabische Emirate', 24.20, 53.00),
 'QTS Richmond 1': ('Sandston', 'Virginia', 'USA', 37.52, -77.30),
 'QTS Richmond 2': ('Sandston', 'Virginia', 'USA', 37.52, -77.30),
 'QTS Richmond 3': ('Sandston', 'Virginia', 'USA', 37.52, -77.30),
 'Meta Rosemount': ('Rosemount', 'Minnesota', 'USA', 44.74, -93.12),
 'Amazon Madison Mega Site': ('Canton', 'Mississippi', 'USA', 32.61, -90.04),
 'Amazon Ridgeland': ('Ridgeland', 'Mississippi', 'USA', 32.43, -90.13),
 'Google Bristow': ('Bristow', 'Virginia', 'USA', 38.72, -77.55),
 'Google Arcola': ('Sterling', 'Virginia', 'USA', 39.00, -77.50),
 'STACK Infrastructure NVA02': ('Manassas', 'Virginia', 'USA', 38.78, -77.50),
 'Meta Jeffersonville': ('Jeffersonville', 'Indiana', 'USA', 38.28, -85.74),
 'Google Kansas City East': ('Kansas City', 'Missouri', 'USA', 39.10, -94.35),
 'AWS Berwick': ('Berwick', 'Pennsylvania', 'USA', 41.05, -76.25),
 'Meta Temple': ('Temple', 'Texas', 'USA', 31.10, -97.35),
 'Google Omaha': ('Omaha', 'Nebraska', 'USA', 41.20, -96.14),
 'Google Papillion': ('Papillion', 'Nebraska', 'USA', 41.15, -96.04),
 'Meta Sarpy': ('Springfield', 'Nebraska', 'USA', 41.08, -96.13),
 'Google Lincoln': ('Lincoln', 'Nebraska', 'USA', 40.87, -96.62),
 'Google The Dalles': ('The Dalles', 'Oregon', 'USA', 45.60, -121.18),
 'Meta Montgomery': ('Montgomery', 'Alabama', 'USA', 32.35, -86.27),
 'Meta Kuna': ('Kuna', 'Idaho', 'USA', 43.49, -116.42),
 'Meta Cheyenne': ('Cheyenne', 'Wyoming', 'USA', 41.14, -104.82),
 'Meta Huntsville': ('Toney', 'Alabama', 'USA', 34.90, -86.72),
 'Coreweave Helios': ('Afton', 'Texas', 'USA', 33.77, -100.80),
 'Meta Eagle Mountain': ('Eagle Mountain', 'Utah', 'USA', 40.31, -112.01),
 'QTS Eagle Mountain': ('Eagle Mountain', 'Utah', 'USA', 40.33, -112.03),
 'Meta Aiken': ('Trenton', 'South Carolina', 'USA', 33.74, -81.84),
 'Google Midlothian': ('Midlothian', 'Texas', 'USA', 32.48, -96.99),
 'Google Storey County': ('Storey County', 'Nevada', 'USA', 39.55, -119.43),
 'Meta Los Lunas': ('Los Lunas', 'New Mexico', 'USA', 34.81, -106.73),
 'Meta-QTS Hillsboro 2': ('Hillsboro', 'Oregon', 'USA', 45.52, -122.95),
 'Google Waltham Cross': ('Cheshunt', None, 'Vereinigtes Königreich', 51.69, -0.03),
 'VNET Bayin Ulanqab': ('Ulanqab', None, 'China', 41.00, 113.10),
 'Envision Galaxy Ulanqab': ('Ulanqab', None, 'China', 41.02, 113.12),
 'Meta Gallatin': ('Gallatin', 'Tennessee', 'USA', 36.39, -86.45),
 'CoreWeave Ellendale ND': ('Ellendale', 'North Dakota', 'USA', 46.00, -98.53),
 'CoreWeave Chester VA': ('Chester', 'Virginia', 'USA', 37.35, -77.44),
 'Oracle Batam': ('Batam', None, 'Indonesien', 1.12, 104.05),
 'Huawei Horinger': ('Hohhot', None, 'China', 40.38, 111.82),
 'China Mobile Horinger': ('Hohhot', None, 'China', 40.40, 111.80),
 'China Unicom Hohhot': ('Hohhot', None, 'China', 40.84, 111.75),
 'CoreWeave Marble NC': ('Marble', 'North Carolina', 'USA', 35.15, -83.93),
 'Microsoft SAT40': ('San Antonio', 'Texas', 'USA', 29.42, -98.70),
 'Microsoft SAT14': ('San Antonio', 'Texas', 'USA', 29.45, -98.72),
 'Vantage TX1': ('San Antonio', 'Texas', 'USA', 29.43, -98.68),
 'Microsoft-Nebius New Jersey': ('Vineland', 'New Jersey', 'USA', 39.49, -75.00),
 'Huawei Wuhu': ('Wuhu', None, 'China', 31.35, 118.43),
 'CoreWeave Norway': ('Øvrebø', None, 'Norwegen', 58.20, 7.90),
 'Nebius Mantsala': ('Mäntsälä', None, 'Finnland', 60.64, 25.32),
 'Southgate Melbourne': ('Melbourne', None, 'Australien', -37.83, 144.96),
 'Mistral Bruyères-le-Châtel': ('Bruyères-le-Châtel', None, 'Frankreich', 48.58, 2.18),
 'CoreWeave Dalton 1 & 2': ('Dalton', 'Georgia', 'USA', 34.77, -84.97),
 'Alibaba Zhangbei': ('Zhangbei', None, 'China', 41.16, 114.70),
 'Start Campus Sines Data Campus': ('Sines', None, 'Portugal', 37.95, -8.87),
 'Nscale Keflavik': ('Reykjanesbær', None, 'Island', 63.99, -22.56),
 'Anthropic Abernathy': ('Abernathy', 'Texas', 'USA', 33.83, -101.85),
 'Anthropic Barber Lake': ('Colorado City', 'Texas', 'USA', 32.39, -100.86),
 'Anthropic River Bend': ('St. Francisville', 'Louisiana', 'USA', 30.76, -91.33),
 'CoreWeave Lancaster Greenfield site': ('Lancaster', 'Pennsylvania', 'USA', 40.04, -76.30),
 'CoreWeave Muskogee OK': ('Muskogee', 'Oklahoma', 'USA', 35.75, -95.37),
 'EcoDataCenter 2': ('Borlänge', None, 'Schweden', 60.48, 15.43),
 'Goodnight': ('Armstrong County', 'Texas', 'USA', 35.12, -101.36),
 'Google Cedar Rapids': ('Cedar Rapids', 'Iowa', 'USA', 41.97, -91.67),
 'QTS Cedar Rapids': ('Fairfax', 'Iowa', 'USA', 41.92, -91.78),
 'Meta Bowling Green': ('Bowling Green', 'Ohio', 'USA', 41.37, -83.65),
 'Meta Hyperion': ('Holly Ridge', 'Louisiana', 'USA', 32.39, -91.69),
 'Microsoft Narvik Norway': ('Narvik', None, 'Norwegen', 68.44, 17.43),
 'OpenAI Stargate Lordstown': ('Lordstown', 'Ohio', 'USA', 41.17, -80.86),
 'OpenAI Stargate Michigan': ('Saline Township', 'Michigan', 'USA', 42.17, -83.78),
 'OpenAI Stargate Milam': ('Milam County', 'Texas', 'USA', 30.78, -97.00),
 'OpenAI Stargate New Mexico': ('Doña Ana County', 'New Mexico', 'USA', 31.85, -106.65),
}

dc = {r['Name']: r for r in csv.DictReader(open(ordner / 'data_centers.csv'))}
tl = collections.defaultdict(list)
for r in csv.DictReader(open(ordner / 'data_center_timelines.csv')):
    tl[r['Data center']].append(r)
fehlt = [n for n in dc if n not in O]
assert not fehlt, fehlt

def num(x): return float(x) if x not in ('', None) else 0.0
def stand(n, datum, feld='H100 equivalents'):
    """Wert des letzten Zeitreihen-Eintrags bis einschließlich datum."""
    w = 0.0
    for r in sorted(tl[n], key=lambda r: r['Date']):
        if r['Date'] <= datum: w = num(r[feld])
    return w

def eigentuemer(n):
    o = re.sub(r'\s*#\w+', '', dc[n]['Owner']).strip()
    return o or 'Nicht angegeben'

standorte = []
for n, r in dc.items():
    ort, region, land, lat, lon = O[n]
    jetzt = num(r['Current H100 equivalents'])
    mw_jetzt = num(r['Current power (MW)'])
    ende = max(num(sorted(tl[n], key=lambda x: x['Date'])[-1]['H100 equivalents']), jetzt)
    ende_mw = max(num(sorted(tl[n], key=lambda x: x['Date'])[-1]['Power (MW)']), mw_jetzt)
    ende27 = min(max(stand(n, '2027-12-31'), jetzt), ende)
    standorte.append(dict(name=n, ort=ort, region=region, land=land, lat=lat, lon=lon,
        eigentuemer=eigentuemer(n), betrieb=round(jetzt), bis2027=round(ende27), ende=round(ende),
        mw_betrieb=round(mw_jetzt), mw_ende=round(ende_mw)))
json.dump(standorte, open(ziel / 'ki-rz-standorte.json', 'w'), ensure_ascii=False, indent=1)

def mio(x): return round(x / 1e6, 2)
def agg(schluessel):
    a = collections.defaultdict(lambda: [0, 0, 0, 0, 0])
    for s in standorte:
        k = schluessel(s)
        for i, f in enumerate(['betrieb', 'bis2027', 'ende', 'mw_betrieb', 'mw_ende']): a[k][i] += s[f]
    return a

def phasen(a, kuerzel=lambda k: k, minimum=0):
    out = []
    for k, (b, z, e, mb, me) in sorted(a.items(), key=lambda kv: -kv[1][2]):
        if e < minimum: continue
        out += [dict(name=kuerzel(k), phase='In Betrieb', wert=mio(b)),
                dict(name=kuerzel(k), phase='Zusätzlich bis Ende 2027', wert=mio(z - b)),
                dict(name=kuerzel(k), phase='Zusätzlich 2028 und später', wert=mio(e - z))]
    return out

land = agg(lambda s: s['land'])
kurz = {'Vereinigte Arabische Emirate': 'VAE', 'Vereinigtes Königreich': 'UK'}
json.dump(phasen(land, lambda k: kurz.get(k, k))[:3 * 8], open(ziel / 'ki-rz-laender.json', 'w'), ensure_ascii=False, indent=1)
usa = agg(lambda s: s['region'] if s['land'] == 'USA' else None)
usa.pop(None, None)
json.dump(phasen(usa)[:3 * 12], open(ziel / 'ki-rz-us-staaten.json', 'w'), ensure_ascii=False, indent=1)
top = sorted(standorte, key=lambda s: -s['ende'])[:15]
json.dump([dict(name=f"{s['name']} ({s['ort']})", wert=mio(s['ende'])) for s in top],
    open(ziel / 'ki-rz-groesste.json', 'w'), ensure_ascii=False, indent=1)

# Vergleich der IT-Leistung mit allen Rechenzentren in Deutschland (Bitkom/Borderstep, 2025: 2.980 MW)
json.dump([dict(name='Alle Rechenzentren in Deutschland (2025)', wert=2980),
           dict(name='KI-Standorte der Datenbank, in Betrieb', wert=sum(s['mw_betrieb'] for s in standorte)),
           dict(name='KI-Standorte der Datenbank, nach Endausbau', wert=sum(s['mw_ende'] for s in standorte))],
    open(ziel / 'ki-rz-leistung-vergleich.json', 'w'), ensure_ascii=False, indent=1)

# Zeitreihe: Summe zum Jahresende
zeit = []
for j in range(2022, 2031):
    summe = sum(stand(n, f'{j}-12-31') for n in dc)
    zeit.append(dict(jahr=j, wert=mio(summe), art='Beobachtet' if f'{j}-12-31' < HEUTE else 'Prognose'))
json.dump(zeit, open(ziel / 'ki-rz-zeitreihe.json', 'w'), ensure_ascii=False, indent=1)

# Kennzahlen
g = lambda f: sum(s[f] for s in standorte)
print('Standorte', len(standorte), 'in Betrieb', sum(1 for s in standorte if s['betrieb'] > 0), 'noch ohne Betrieb', sum(1 for s in standorte if s['betrieb'] == 0))
print('H100e Betrieb', g('betrieb'), 'bis2027', g('bis2027'), 'Ende', g('ende'))
print('MW Betrieb', g('mw_betrieb'), 'MW Ende', g('mw_ende'))
print('Land', {k: [mio(v[0]), mio(v[1]), mio(v[2])] for k, v in land.items()})
print('USA Anteil Ende', sum(s['ende'] for s in standorte if s['land'] == 'USA') / g('ende'))
print(zeit)
print('Top5 Ende', [(s['name'], s['ende']) for s in top[:5]])
print('Top5 Ende Anteil', sum(s['ende'] for s in top[:5]) / g('ende'), 'Top10', sum(s['ende'] for s in top[:10]) / g('ende'))
