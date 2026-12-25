"""Rendrer alle sprites for Svalbard Kolonien til sprites/ + meta.json"""
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit, models

OUT = os.path.join(HERE, 'sprites')
os.makedirs(OUT, exist_ok=True)
meta = {'terrain': {}, 'buildings': {}, 'units': {}}

def job(cat, key, build, W, H, tz, catcher=False, glow=False):
    t = time.time()
    kit.reset(); build()
    if catcher: kit.shadow_catcher(z=0.0)
    p = f'{OUT}/{cat}_{key}.png'
    m = kit.render(p, W=W, H=H, target_z=tz)
    if glow:
        if kit.glow_pass(f'{OUT}/{cat}_{key}_glow.png', W=W, H=H, target_z=tz, meta=m):
            m['glow'] = True
    meta[cat][key] = {k: v for k, v in m.items() if not k.startswith('_')}
    print(f'{cat}/{key}: {time.time()-t:.1f}s', flush=True)

only = sys.argv[1:]  # valgfritt filter
def want(cat, key): return not only or any(o in f'{cat}_{key}' for o in only)

# ---- terreng
for season in ('winter', 'thaw', 'summer'):
    for v in (0, 1, 2):
        if want('terrain', f'plains_{season}_{v}'):
            job('terrain', f'plains_{season}_{v}', lambda: models.plains(season, v), 150, 170, 0.0)
for season in ('winter', 'summer'):
    for v in (0, 1, 2):
        if want('terrain', f'sea_{season}_{v}'):
            job('terrain', f'sea_{season}_{v}', lambda: models.sea(season, v), 150, 170, 0.0)
    if want('terrain', f'mountainbase_{season}'):
        job('terrain', f'mountainbase_{season}', lambda: models.mountain_base(season), 150, 170, 0.0)
    for lvl in (0, 1, 2, 3, 4):
        for v in (0, 1):
            if want('terrain', f'mountain_{season}_{lvl}{v}'):
                job('terrain', f'mountain_{season}_{lvl}{v}', lambda: models.mountain(season, lvl, v), 150, 340, 0.85)

for season in ('winter', 'thaw', 'summer'):
    for mask in range(16):
        if want('terrain', f'river_{season}_{mask}'):
            job('terrain', f'river_{season}_{mask}', lambda: models.river(season, mask), 150, 170, 0.0)

# ---- bygninger (vinter med snø + glød, sommer uten snø)
B = ['bolighus', 'fangsthytte', 'snomelter', 'vindmolle', 'solcelle', 'batteri', 'lager', 'vanntak',
     'fiskebat', 'havnehus']
# kullgruva: åpningen i fire retninger (0=+c, 2=-r, 4=-c, 6=+r), alltid med lys fra stollen
for face in (0, 2, 4, 6):
    for snow, suffix in ((True, '_w'), (False, '')):
        key = f'kullgruve_{face}{suffix}'
        if not want('buildings', key): continue
        kit.SNOW = snow; kit.PPT = 174
        job('buildings', key, lambda: models.kullgruve(face), 420, 450, 0.3, catcher=True, glow=True)
for name in B:
    for snow, suffix in ((True, '_w'), (False, '')):
        if not want('buildings', name + suffix): continue
        kit.SNOW = snow
        H = 570 if name == 'vindmolle' else 450
        kit.PPT = 174
        job('buildings', name + suffix, getattr(models, name), 420, H, 0.4, catcher=name != 'fiskebat', glow=snow)
kit.SNOW = True
kit.PPT = 174
for snow, suffix in ((True, '_w'), (False, '')):
    if want('buildings', 'brygge' + suffix):
        kit.SNOW = snow
        job('buildings', 'brygge' + suffix, models.brygge, 300, 260, 0.0, catcher=False, glow=snow)
kit.SNOW = True
# handelsskipet i 8 retninger (d*45 grader, samme retningskode som figurene)
for d in range(8):
    if want('buildings', f'handelsskip_{d}'):
        job('buildings', f'handelsskip_{d}', lambda: models.handelsskip(d*45), 520, 480, 0.3, catcher=False, glow=True)
kit.PPT = 116

# ---- figurer: 8 retninger x (gangsyklus 8 bilder + hvile 4 bilder)
# retning d gir facing = d*45 grader (0 = +c, 90 = -r, 180 = -c, 270 = +r i spillet)
kit.PPT = 160
UNITS = [  # (nøkkel, modellfunksjon, ekstra argumenter, animasjoner)
    ('kolonist',   'kolonist', {},                                         ('walk', 'idle')),
    ('isbjorn',    'isbjorn',  {},                                         ('walk', 'idle')),
    ('reinsdyr',   'reinsdyr', {},                                         ('walk', 'idle')),
    ('jeger',      'kolonist', {'prop': 'rifle'},                          ('walk', 'idle')),
    ('jegerbytte', 'kolonist', {'prop': 'carry'},                          ('walk',)),
    ('vakt',       'kolonist', {'prop': 'rifle', 'parka': 'parka_guard'},  ('walk', 'idle')),
    ('botte',      'kolonist', {'prop': 'buckets'},                        ('walk',)),
    ('bottefull',  'kolonist', {'prop': 'buckets_full'},                   ('walk', 'idle')),
    ('isblokk',    'kolonist', {'prop': 'ice'},                            ('walk',)),
    ('gruvearbeider', 'kolonist', {'prop': 'pickaxe'},                     ('walk', 'idle')),
    ('trillebor',  'kolonist', {'prop': 'barrow'},                         ('walk', 'idle')),
]
FRAMES = {'walk': 8, 'idle': 4}
for name, fname, extra, modes in UNITS:
    for mode in modes:
        n = FRAMES[mode]
        for d in range(8):
            key = f'{name}_{mode}_{d}'
            if not want('units', key): continue
            t0 = time.time()
            fn = getattr(models, fname)
            m = kit.render_strip(f'{OUT}/units_{key}.png', lambda t: fn(t, mode, d*45, **extra), n, 260, 260, 0.2)
            meta['units'][key] = m
            print(f'units/{key}: {time.time()-t0:.1f}s', flush=True)
if want('units', 'reinsdyr_dod'):
    meta['units']['reinsdyr_dod'] = {k: v for k, v in (lambda: (kit.reset(), models.reinsdyr(0, 'idle', 30, dead=True),
        kit.shadow_catcher(), kit.render(f'{OUT}/units_reinsdyr_dod.png', W=260, H=260, target_z=0.1))[-1])().items()
        if not k.startswith('_')}
    print('units/reinsdyr_dod', flush=True)
for d in range(8):
    if want('units', f'kolonist_dod_{d}'):
        kit.reset(); models.kolonist_dod(d*45); kit.shadow_catcher()
        m = kit.render(f'{OUT}/units_kolonist_dod_{d}.png', W=260, H=260, target_z=0.05)
        meta['units'][f'kolonist_dod_{d}'] = {k: v for k, v in m.items() if not k.startswith('_')}
        print(f'units/kolonist_dod_{d}', flush=True)
if want('units', 'isbjorn_dod'):
    kit.reset(); models.isbjorn_dod(30); kit.shadow_catcher()
    m = kit.render(f'{OUT}/units_isbjorn_dod.png', W=300, H=260, target_z=0.1)
    meta['units']['isbjorn_dod'] = {k: v for k, v in m.items() if not k.startswith('_')}
    print('units/isbjorn_dod', flush=True)
kit.PPT = 116

old = json.load(open(f'{OUT}/meta.json')) if only and os.path.exists(f'{OUT}/meta.json') else {}
for cat in meta:
    old.setdefault(cat, {}).update(meta[cat])
json.dump(old, open(f'{OUT}/meta.json', 'w'), indent=1)
print('FERDIG')
