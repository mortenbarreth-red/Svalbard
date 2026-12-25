"""Rendrer alle sprites for Svalbard Kolonien til /home/claude/sprites/ + meta.json"""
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
    if catcher: kit.shadow_catcher(z=models.MOUNTAIN_H[0] if key.startswith('kullgruve') else 0.0)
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
    for lvl in (0, 1, 2, 3, 4):
        for v in (0, 1):
            if want('terrain', f'mountain_{season}_{lvl}{v}'):
                job('terrain', f'mountain_{season}_{lvl}{v}', lambda: models.mountain(season, lvl, v), 150, 340, 0.85)

# ---- bygninger (vinter med snø + glød, sommer uten snø)
B = ['bolighus', 'fangsthytte', 'snomelter', 'vindmolle', 'solcelle', 'batteri', 'lager', 'vanntak',
     'kullgruve', 'fiskebat', 'havnehus']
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
for name in ('kolonist', 'isbjorn', 'reinsdyr'):
    for mode, n in (('walk', 8), ('idle', 4)):
        for d in range(8):
            key = f'{name}_{mode}_{d}'
            if not want('units', key): continue
            t0 = time.time()
            fn = getattr(models, name)
            m = kit.render_strip(f'{OUT}/units_{key}.png', lambda t: fn(t, mode, d*45), n, 260, 260, 0.2)
            meta['units'][key] = m
            print(f'units/{key}: {time.time()-t0:.1f}s', flush=True)
kit.PPT = 116

old = json.load(open(f'{OUT}/meta.json')) if only and os.path.exists(f'{OUT}/meta.json') else {}
for cat in meta:
    old.setdefault(cat, {}).update(meta[cat])
json.dump(old, open(f'{OUT}/meta.json', 'w'), indent=1)
print('FERDIG')
