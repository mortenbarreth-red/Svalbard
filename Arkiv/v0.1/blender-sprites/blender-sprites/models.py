"""Low-poly modeller for Svalbard Kolonien. Alle bygges rundt rute-sentrum (0,0,0)."""
import math, random
import kit
from kit import box, ell, cyl, mesh, group, gable_roof, M

R = math.radians

# ======================================================================= TERRAIN
SLAB = 0.28   # tykkelse på ruteflisene (synlig langs kartkanten)

def slab(top_z, mat, inset=0.0):
    s = 1.0 - inset
    box((0, 0, top_z - SLAB/2), (s, s, SLAB), mat, bevel=0.025)

_PLACED = []   # punkter som allerede er brukt på flisen som bygges nå

def new_tile():
    _PLACED.clear()

def _scatter(rng, n, margin=0.38, sep=0.17):
    """Tilfeldige punkter som holder avstand til hverandre (overlappende volumer gir svarte flekker)."""
    out = []
    for _ in range(400):
        if len(out) >= n: break
        x, y = rng.uniform(-margin, margin), rng.uniform(-margin, margin)
        if all((x-px)**2 + (y-py)**2 > sep**2 for px, py in _PLACED):
            _PLACED.append((x, y)); out.append((x, y))
    return out

MOUNTAIN_H = [0.25, 0.55, 0.90, 1.30, 1.75]   # platåhøyder fra ytterst til innerst i fjellområdet

def plains(season, variant):
    rng = random.Random(100 + variant*17 + {'winter': 0, 'thaw': 1, 'summer': 2}[season]*5)
    new_tile()
    n = [1, 3, 0][variant]                                # variant 2 er nesten tom
    if season == 'winter':
        slab(0, 'snow')
        for x, y in _scatter(rng, n + 1):                 # små snøfonner
            ell((x, y, 0.0), (rng.uniform(0.18, 0.32), rng.uniform(0.14, 0.24), 0.07), 'snow_bright',
                rot=(0, 0, rng.uniform(0, 3)))
        if variant == 1:
            ell((0.22, -0.15, 0.02), (0.14, 0.11, 0.09), 'rock', rot=(0.3, 0.2, 0.5))
            ell((0.24, -0.14, 0.06), (0.10, 0.08, 0.03), 'snow_bright')
    elif season == 'thaw':                                # vår og høst
        slab(0, 'tundra')
        for x, y in _scatter(rng, n + 2):                 # snøflekker
            ell((x, y, 0.0), (rng.uniform(0.14, 0.30), rng.uniform(0.10, 0.22), 0.035), 'snow',
                rot=(0, 0, rng.uniform(0, 3)))
        for x, y in _scatter(rng, n):
            ell((x, y, 0.01), (0.07, 0.06, 0.04), 'rock', rot=(0.3, 0.1, rng.uniform(0, 3)))
    else:                                                 # sommer
        slab(0, 'tundra_green')
        for x, y in _scatter(rng, [4, 7, 2][variant]):    # mose og lyng
            cyl((x, y, 0.016), rng.uniform(0.03, 0.06), 0.03, rng.choice(['moss', 'lichen', 'moss']), v=5)
        for x, y in _scatter(rng, n):
            ell((x, y, 0.01), (0.08, 0.07, 0.05), 'rock', rot=(0.3, 0.1, rng.uniform(0, 3)))

def mountain(season, level, variant):
    """Svalbard-platåfjell: hevet blokk med lagdelte sider og snø/stein på toppen."""
    rng = random.Random(300 + level*31 + variant*7)
    new_tile()
    winter = season == 'winter'
    top = MOUNTAIN_H[level] + rng.uniform(-0.03, 0.03)
    box((0, 0, (top - SLAB)/2), (1.0, 1.0, top + SLAB), 'rock_dark', bevel=0.03)
    k, z = 0, 0.07                                         # lagdelte bånd / snøhyller på sidene
    while z < top - 0.07:
        hgt = rng.uniform(0.025, 0.045)
        band = 'snow' if winter and k % 2 == 0 else ['rock_brown', 'rock'][k % 2]
        box((0, 0, z), (1.008, 1.008, hgt), band, bevel=0)
        z += hgt + rng.uniform(0.07, 0.13); k += 1
    cap = 'snow' if winter else ['rock', 'rock_brown'][variant]
    box((0, 0, top + 0.015), (0.97, 0.97, 0.03), cap, bevel=0.02)
    if level >= 3:                                         # små tinder på de høyeste platåene
        for x, y in _scatter(rng, 1 + variant, 0.22):
            hgt = rng.uniform(0.16, 0.32)
            cyl((x, y, top + hgt/2), rng.uniform(0.14, 0.22), hgt, 'rock_dark', v=5, r2=0.03,
                rot=(0, 0, rng.uniform(0, 3)))
            if winter:
                cyl((x, y, top + hgt*0.75), 0.07, hgt*0.5, 'snow_bright', v=5, r2=0.01, rot=(0, 0, rng.uniform(0, 3)))
    for x, y in _scatter(rng, 2 + variant, 0.32):          # steinknauser på toppen
        sx = rng.uniform(0.10, 0.22)
        ell((x, y, top + 0.02), (sx, sx*0.8, sx*0.6), 'rock_dark' if not winter else 'rock',
            rot=(0.2, 0.3, rng.uniform(0, 3)))
        if winter:
            ell((x, y, top + 0.05), (sx*0.8, sx*0.65, sx*0.3), 'snow_bright')
    if not winter:
        for x, y in _scatter(rng, 3, 0.35):
            cyl((x, y, top + 0.035), rng.uniform(0.04, 0.07), 0.015, 'lichen', v=5)
    for x, y in [(0.46, rng.uniform(-0.3, 0.3)), (rng.uniform(-0.3, 0.3), -0.46)]:   # ur ved foten
        for dx, dy in ((-0.04, 0.0), (0.02, 0.06)):
            s = rng.uniform(0.04, 0.06)
            ell((x + dx, y + dy, 0.02), (s, s, s*0.8), 'rock',
                rot=(0.3, 0.2, rng.uniform(0, 3)))

def sea(season, variant):
    rng = random.Random(500 + variant*13 + (0 if season == 'winter' else 50))
    new_tile()
    box((0, 0, -0.10 - SLAB/2), (1.0, 1.0, SLAB), 'water_dark', bevel=0)
    box((0, 0, -0.085), (1.0, 1.0, 0.03), 'water', bevel=0)
    if season == 'winter':                                 # isflak, uten overlapp
        placed = []
        for _ in range(200):
            if len(placed) >= [2, 4, 3][variant]: break
            s = rng.uniform(0.08, 0.18); x, y = rng.uniform(-0.44+s, 0.44-s), rng.uniform(-0.44+s, 0.44-s)
            if all((x-px)**2 + (y-py)**2 > (s+ps+0.04)**2 for px, py, ps in placed):
                placed.append((x, y, s))
        for i, (x, y, s) in enumerate(placed):
            cyl((x, y, -0.062 + i*0.002), s, 0.045, 'ice', v=rng.choice([5, 6, 7]), rot=(0, 0, rng.uniform(0, 3)))
    elif variant == 1:                                     # en enkelt krusning
        x, y = rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2)
        box((x, y, -0.068), (0.16, 0.015, 0.004), 'snow_bright', bevel=0, rot=(0, 0, R(45)))

# ======================================================================= BUILDINGS
def bolighus():
    H = group('bolighus', rotz=0, scale=0.40)
    box((0, 0, 0.55), (2.0, 1.4, 1.1), 'red', parent=H)
    for k in range(5):
        box((0, -0.705, 0.15 + k*0.2), (2.02, 0.02, 0.03), 'wood_dark', bevel=0, parent=H)
        box((1.005, 0, 0.15 + k*0.2), (0.02, 1.42, 0.03), 'wood_dark', bevel=0, parent=H)
    gable_roof(H, 2.0, 1.4, 1.1, 0.55, 'red', 'roof')
    box((0.45, -0.71, 0.4), (0.38, 0.04, 0.8), 'wood_dark', parent=H)
    box((-0.45, -0.71, 0.65), (0.4, 0.04, 0.32), 'window', bevel=0, parent=H)
    box((1.01, 0.3, 0.65), (0.04, 0.4, 0.32), 'window', bevel=0, parent=H)
    box((1.01, -0.3, 0.65), (0.04, 0.4, 0.32), 'window', bevel=0, parent=H)
    box((-0.6, 0.35, 1.75), (0.22, 0.22, 0.6), 'rock', parent=H)
    for k in range(3):
        for l in range(3-k):
            cyl((-0.55 + l*0.18 + k*0.09, -0.85, 0.08 + k*0.15), 0.08, 0.5, 'wood', rot=(0, R(90), R(90)), parent=H)
    return H

def fangsthytte():
    H = group('fangsthytte', scale=0.42)
    box((0, 0, 0.45), (1.5, 1.2, 0.9), 'wood_grey', parent=H)
    for k in range(4):
        box((0, -0.605, 0.12 + k*0.22), (1.52, 0.02, 0.04), 'wood_dark', bevel=0, parent=H)
        box((0.755, 0, 0.12 + k*0.22), (0.02, 1.22, 0.04), 'wood_dark', bevel=0, parent=H)
    gable_roof(H, 1.5, 1.2, 0.9, 0.45, 'wood_grey', 'roof')
    box((0.76, 0.25, 0.38), (0.04, 0.34, 0.7), 'wood_dark', parent=H)            # dør mot kamera-høyre
    box((0.30, -0.61, 0.55), (0.30, 0.04, 0.24), 'window', bevel=0, parent=H)
    box((-0.40, 0.30, 1.45), (0.16, 0.16, 0.45), 'metal_dark', parent=H)          # ovnsrør
    # tørkestativ med skinn
    for x in (-0.95, -0.95):
        pass
    cyl((-0.25, -0.95, 0.4), 0.03, 0.8, 'wood_dark', parent=H)
    cyl((0.55, -0.95, 0.4), 0.03, 0.8, 'wood_dark', parent=H)
    cyl((0.15, -0.95, 0.8), 0.025, 0.9, 'wood_dark', rot=(0, R(90), 0), parent=H)
    box((-0.02, -0.95, 0.55), (0.28, 0.03, 0.42), 'fur_w', bevel=0.01, parent=H)
    box((0.33, -0.95, 0.58), (0.24, 0.03, 0.36), 'deer', bevel=0.01, parent=H)
    # gevir over døra
    for sgn in (-1, 1):
        cyl((0.80, 0.25 + sgn*0.08, 0.92), 0.02, 0.28, 'antler', rot=(sgn*0.6, 0, 0), v=5, parent=H)
    return H

def snomelter():
    H = group('snomelter', scale=0.42)
    box((0, 0, 0.12), (1.3, 1.1, 0.24), 'rock', parent=H)                       # fundament
    cyl((0, 0.05, 0.75), 0.48, 1.0, 'metal', v=10, parent=H)                     # tank
    cyl((0, 0.05, 1.27), 0.50, 0.06, 'metal_dark', v=10, parent=H)
    cyl((0, 0.05, 1.32), 0.28, 0.12, 'metal', v=10, r2=0.18, parent=H)           # trakt
    cyl((0.5, 0.35, 1.15), 0.08, 1.4, 'metal_dark', v=6, parent=H)               # pipe
    cyl((0.5, 0.35, 1.88), 0.12, 0.08, 'metal_dark', v=6, parent=H)
    box((0.48, -0.30, 0.42), (0.20, 0.05, 0.22), 'window', bevel=0, rot=(0, 0, R(30)), parent=H)  # ildlys
    cyl((-0.35, -0.48, 0.45), 0.04, 0.12, 'metal_dark', rot=(R(90), 0, 0), parent=H)              # kran
    if kit.SNOW:
        ell((-0.58, -0.40, 0.25), (0.6, 0.5, 0.45), 'snow_bright', parent=H)      # snøhaug
        ell((-0.40, 0.55, 0.22), (0.5, 0.45, 0.38), 'snow_bright', parent=H)
    return H

def vindmolle():
    H = group('vindmolle', scale=0.42)
    box((0, 0, 0.1), (0.7, 0.7, 0.2), 'rock', parent=H)
    cyl((0, 0, 1.25), 0.11, 2.3, 'white', v=8, r2=0.06, parent=H)
    box((0.0, 0, 2.42), (0.42, 0.18, 0.18), 'white', parent=H)                   # nacelle (vender +x)
    hub = (0.24, 0, 2.42)
    cyl(hub, 0.08, 0.12, 'metal', v=8, rot=(0, R(90), 0), parent=H)
    for k in range(3):
        a = R(15 + k*120)
        L = 0.95
        box((0.30, math.cos(a)*L/2, 2.42 + math.sin(a)*L/2), (0.03, 0.12, L), 'white',
            rot=(-(a - R(90)), 0, 0), bevel=0.01, parent=H)
    return H

def solcelle():
    H = group('solcelle', scale=0.42)
    for i in (-1, 1):
        cyl((i*0.6, 0.25, 0.25), 0.04, 0.5, 'metal_dark', parent=H)
        cyl((i*0.6, -0.35, 0.12), 0.04, 0.24, 'metal_dark', parent=H)
    tilt = R(32)
    box((0, -0.05, 0.36), (1.8, 1.05, 0.05), 'metal', rot=(tilt, 0, 0), parent=H)
    for gx in range(3):
        for gy in range(2):
            box((-0.6 + gx*0.6, -0.05 - 0.25 + gy*0.5, 0.36), (0.56, 0.46, 0.05), 'panel', bevel=0,
                rot=(tilt, 0, 0), parent=H).location.z += 0.03 + (gy*0.5 - 0.25)*math.sin(tilt)
    box((0.7, 0.55, 0.25), (0.3, 0.2, 0.4), 'metal_dark', parent=H)               # vekselretter
    return H

def batteri():
    H = group('batteri', scale=0.42)
    box((0, 0, 0.45), (1.7, 1.0, 0.9), 'battery_green', bevel=0.03, parent=H)
    for k in range(5):
        box((-0.68 + k*0.34, -0.505, 0.45), (0.04, 0.02, 0.82), 'metal_dark', bevel=0, parent=H)
    box((0, -0.51, 0.08), (1.7, 0.02, 0.1), 'hazard', bevel=0, parent=H)
    box((0.855, 0, 0.55), (0.02, 0.5, 0.5), 'metal_dark', bevel=0, parent=H)
    box((0.87, 0, 0.62), (0.02, 0.16, 0.26), 'hazard', bevel=0, parent=H)          # lynsymbol (forenklet)
    if kit.SNOW: box((0, 0, 0.93), (1.6, 0.9, 0.06), 'snow_bright', parent=H)
    cyl((0.5, 0.2, 1.05), 0.05, 0.2, 'metal', parent=H)
    cyl((-0.5, 0.2, 1.05), 0.05, 0.2, 'metal', parent=H)
    cyl((0.0, 0.2, 1.14), 0.025, 1.0, 'black', rot=(0, R(90), 0), parent=H)
    return H

def lager():
    H = group('lager', scale=0.38)
    box((0, 0, 0.6), (2.2, 1.6, 1.2), 'blue_house', parent=H)
    for k in range(6):
        box((-0.9 + k*0.36, -0.805, 0.6), (0.04, 0.02, 1.16), 'roof', bevel=0, parent=H)
    gable_roof(H, 2.2, 1.6, 1.2, 0.5, 'blue_house', 'roof')
    box((1.105, 0, 0.55), (0.03, 0.9, 1.0), 'wood_dark', parent=H)                 # dobbeltport
    box((1.125, 0, 0.55), (0.02, 0.04, 1.0), 'metal_dark', bevel=0, parent=H)
    for (x, y, z, s) in [(0.55, -1.05, 0.18, 0.36), (0.15, -1.05, 0.15, 0.30), (0.42, -1.05, 0.5, 0.28)]:
        box((x, y, z), (s, s, s), 'plank', parent=H)
    cyl((-0.5, -1.05, 0.25), 0.22, 0.5, 'wood', v=10, parent=H)                     # tønne
    return H

def vanntak():
    H = group('vanntak', scale=0.42)
    for (x, y) in [(-0.55, -0.45), (0.55, -0.45), (-0.55, 0.45), (0.55, 0.45)]:
        cyl((x, y, 0.7), 0.04, 1.4, 'wood_dark', parent=H)
    box((0, 0, 1.42), (1.5, 1.3, 0.06), 'metal', rot=(R(12), 0, 0), parent=H)      # samletak
    box((0, -0.68, 1.30), (1.5, 0.12, 0.08), 'metal_dark', parent=H)               # renne
    cyl((0.62, -0.70, 0.95), 0.04, 0.7, 'metal_dark', parent=H)                    # nedløp
    for (x, y) in [(0.5, -0.65), (-0.1, -0.15)]:
        cyl((x, y, 0.33), 0.30, 0.66, 'wood', v=10, parent=H)
        for z in (0.15, 0.5):
            cyl((x, y, z), 0.31, 0.04, 'metal_dark', v=10, parent=H)
        cyl((x, y, 0.65), 0.27, 0.02, 'water', v=10, parent=H)
    return H

def kullgruve():
    H = group('kullgruve', loc=(0, 0, MOUNTAIN_H[0]), scale=0.42)
    ell((-0.1, 0.45, 0.35), (1.9, 1.3, 1.1), 'rock_dark', parent=H)               # fjellknaus bak
    box((0.0, -0.05, 0.5), (0.9, 0.5, 1.0), 'coal', bevel=0, parent=H)            # gruvegap
    for x in (-0.45, 0.45):
        box((x, -0.25, 0.5), (0.14, 0.14, 1.0), 'wood', parent=H)
    box((0, -0.25, 1.05), (1.15, 0.16, 0.14), 'wood', parent=H)
    box((0.48, -0.36, 0.85), (0.08, 0.06, 0.12), 'window', bevel=0, parent=H)      # lykt
    for x in (-0.15, 0.15):                                                         # skinner
        box((x, -0.75, 0.03), (0.04, 1.0, 0.04), 'metal_dark', bevel=0, parent=H)
    for k in range(4):
        box((0, -0.40 - k*0.24, 0.015), (0.5, 0.08, 0.03), 'wood_dark', bevel=0, parent=H)
    box((0, -0.85, 0.2), (0.45, 0.6, 0.3), 'metal_dark', parent=H)                 # vogn
    ell((0, -0.85, 0.36), (0.42, 0.55, 0.18), 'coal', parent=H)
    ell((-0.6, -0.6, 0.15), (0.5, 0.45, 0.3), 'coal', parent=H)                    # kullhaug
    return H

def fiskebat():
    H = group('fiskebat', loc=(0, 0, -0.08), scale=0.40)
    hull = [(-0.9, -0.38, 0.35), (-0.9, 0.38, 0.35), (1.1, 0, 0.42), (-0.85, -0.3, -0.05),
            (-0.85, 0.3, -0.05), (0.95, 0, 0.0), (0.6, -0.42, 0.38), (0.6, 0.42, 0.38),
            (0.55, -0.3, -0.05), (0.55, 0.3, -0.05)]
    faces = [(0, 6, 8, 3), (6, 2, 5, 8), (1, 4, 9, 7), (7, 9, 5, 2), (0, 3, 4, 1), (3, 8, 9, 4), (8, 5, 9),
             (0, 1, 7, 6), (6, 7, 2)]
    mesh('hull', hull, faces, 'hull_red', parent=H)
    box((0.0, 0, 0.38), (1.5, 0.72, 0.04), 'plank', bevel=0, parent=H)
    box((-0.4, 0, 0.62), (0.55, 0.55, 0.45), 'white', parent=H)                    # styrehus
    box((-0.4, 0, 0.87), (0.62, 0.62, 0.06), 'roof', parent=H)
    box((-0.12, 0, 0.66), (0.02, 0.4, 0.18), 'window', bevel=0, parent=H)
    cyl((0.35, 0, 0.9), 0.03, 1.1, 'wood_dark', parent=H)                          # mast
    cyl((0.62, 0, 0.75), 0.02, 0.6, 'wood_dark', rot=(0, R(-55), 0), parent=H)     # bom
    box((0.45, 0, 0.47), (0.3, 0.35, 0.14), 'rope', bevel=0.01, parent=H)          # garn
    return H

def havnehus():
    """Havnelager på land ved brygga: okergult trehus med kran og varer."""
    H = group('havnehus', scale=0.40)
    box((0, 0, 0.6), (1.9, 1.5, 1.2), 'yellow', parent=H)
    for k in range(6):
        box((0, -0.755, 0.12 + k*0.2), (1.92, 0.02, 0.03), 'wood', bevel=0, parent=H)
        box((0.955, 0, 0.12 + k*0.2), (0.02, 1.52, 0.03), 'wood', bevel=0, parent=H)
    gable_roof(H, 1.9, 1.5, 1.2, 0.55, 'yellow', 'roof')
    box((-0.25, -0.76, 0.5), (0.7, 0.04, 0.95), 'wood_dark', parent=H)          # stor port
    box((-0.25, -0.785, 0.5), (0.03, 0.02, 0.95), 'metal_dark', bevel=0, parent=H)
    box((0.55, -0.76, 0.75), (0.32, 0.04, 0.3), 'window', bevel=0, parent=H)
    box((0.96, -0.3, 0.75), (0.04, 0.32, 0.3), 'window', bevel=0, parent=H)
    box((0.96, 0.35, 0.75), (0.04, 0.32, 0.3), 'window', bevel=0, parent=H)
    box((-0.25, -0.78, 1.12), (0.9, 0.04, 0.18), 'white', bevel=0, parent=H)     # skilt
    # lastekran mot sjøen (-x)
    cyl((-1.05, -0.45, 0.8), 0.05, 1.6, 'wood_dark', parent=H)
    cyl((-1.35, -0.45, 1.45), 0.035, 0.75, 'wood_dark', rot=(0, R(-70), 0), parent=H)
    cyl((-1.68, -0.45, 1.15), 0.01, 0.55, 'rope', parent=H)
    box((-1.68, -0.45, 0.85), (0.14, 0.14, 0.1), 'plank', parent=H)
    for (x, y, z, sz, mt) in [(0.5, -1.05, 0.17, 0.34, 'plank'), (0.1, -1.05, 0.14, 0.28, 'plank'),
                              (0.32, -1.05, 0.46, 0.26, 'canvas')]:
        box((x, y, z), (sz, sz, sz), mt, parent=H)
    cyl((-0.6, -1.05, 0.22), 0.2, 0.44, 'wood', v=10, parent=H)
    return H

WATER_Z = -0.07   # vannflaten på sjørutene

def brygge():
    """Brygge ute på vannet. Landsiden er +x (mot havnehuset), sjøsiden -x."""
    H = group('brygge', scale=1.0)
    deck_z = 0.06
    box((0.05, 0, deck_z), (0.95, 0.46, 0.05), 'plank', bevel=0.01, parent=H)
    for k in range(9):
        box((-0.38 + k*0.105, 0, deck_z + 0.027), (0.008, 0.46, 0.004), 'wood_dark', bevel=0, parent=H)
    for x in (-0.38, 0.05, 0.45):
        for y in (-0.21, 0.21):
            cyl((x, y, (WATER_Z + deck_z)/2), 0.028, deck_z - WATER_Z, 'wood_dark', parent=H)   # stopper i vannflaten
    for y in (-0.19, 0.19):                                                          # pullerter
        cyl((-0.38, y, deck_z + 0.06), 0.025, 0.08, 'wood_dark', parent=H)
        cyl((-0.38, y, deck_z + 0.10), 0.032, 0.015, 'rope', v=8, parent=H)
    cyl((-0.10, 0.19, deck_z + 0.25), 0.014, 0.45, 'wood_dark', parent=H)           # lykt
    box((-0.10, 0.19, deck_z + 0.49), (0.05, 0.05, 0.06), 'window', bevel=0, parent=H)
    box((0.25, -0.12, deck_z + 0.07), (0.12, 0.12, 0.12), 'plank', parent=H)
    cyl((-0.40, -0.24, (WATER_Z + deck_z)/2), 0.018, deck_z - WATER_Z, 'wood', parent=H)  # stige
    if kit.SNOW:
        box((0.15, 0.05, deck_z + 0.03), (0.5, 0.3, 0.012), 'snow_bright', bevel=0, parent=H)
    return H

def handelsskip(facing=0.0):
    H = group('handelsskip', loc=(0, 0, -0.08), rotz=R(facing), scale=0.48)
    hull = [(-1.2, -0.5, 0.5), (-1.2, 0.5, 0.5), (1.5, 0, 0.62), (-1.15, -0.4, -0.05),
            (-1.15, 0.4, -0.05), (1.3, 0, 0.0), (0.9, -0.55, 0.52), (0.9, 0.55, 0.52),
            (0.85, -0.4, -0.05), (0.85, 0.4, -0.05)]
    faces = [(0, 6, 8, 3), (6, 2, 5, 8), (1, 4, 9, 7), (7, 9, 5, 2), (0, 3, 4, 1), (3, 8, 9, 4), (8, 5, 9),
             (0, 1, 7, 6), (6, 7, 2)]
    mesh('hull', hull, faces, 'hull_blue', parent=H)
    box((0.1, 0, 0.53), (2.1, 0.98, 0.05), 'plank', bevel=0, parent=H)
    for sgn in (-1, 1):
        box((0.1, sgn*0.505, 0.2), (2.2, 0.02, 0.05), 'white', bevel=0, parent=H)
    box((-0.75, 0, 0.82), (0.6, 0.8, 0.55), 'white', parent=H)
    box((-0.75, 0, 1.12), (0.7, 0.9, 0.06), 'roof', parent=H)
    box((-0.44, 0, 0.88), (0.02, 0.6, 0.16), 'window', bevel=0, parent=H)
    for sgn in (-1, 1):
        box((-0.75, sgn*0.41, 0.88), (0.4, 0.02, 0.14), 'window', bevel=0, parent=H)
    cyl((-0.75, 0.2, 1.35), 0.07, 0.4, 'red', v=8, parent=H)                       # skorstein
    cyl((0.45, 0, 1.4), 0.04, 1.8, 'wood_dark', parent=H)                          # mast
    cyl((0.45, 0, 1.6), 0.02, 0.9, 'wood_dark', rot=(R(90), 0, 0), parent=H)
    box((0.45, 0.25, 2.25), (0.02, 0.3, 0.16), 'red', bevel=0, parent=H)           # vimpel
    for (x, y, s, mt) in [(0.2, -0.2, 0.3, 'plank'), (0.65, 0.2, 0.28, 'plank'), (0.95, -0.1, 0.25, 'canvas')]:
        box((x, y, 0.55 + s/2), (s, s, s), mt, parent=H)
    return H

# ======================================================================= UNITS
# Figurene bygges med ledd (tomme objekter) slik at ben, armer og hode kan roteres per bilde.
# t går fra 0 til 1 gjennom én syklus. mode = 'walk' (gange) eller 'idle' (hvile).
# facing = retning i grader i verden: 0 = +x (+c i spillet), 90 = +y (-r i spillet).
TAU = 2 * math.pi

def joint(parent, loc, rot=(0, 0, 0)):
    e = group('ledd'); e.parent = parent; e.location = loc; e.rotation_euler = rot
    return e

def kolonist(t=0.0, mode='walk', facing=0.0):
    ph = TAU * t
    a = 0.62 * math.sin(ph) if mode == 'walk' else 0.0          # benvinkel
    bob = 0.36 * (math.cos(a) - 1) if mode == 'walk' else 0.008 * math.sin(ph)
    C = group('kolonist', loc=(0, 0, bob * 0.40), rotz=R(facing + 90), scale=0.40)   # modellen ser mot -y
    for sgn in (-1, 1):                                          # ben (fremover = -y)
        hip = joint(C, (sgn*0.09, 0, 0.36), (sgn*a, 0, 0))
        cyl((0, 0, -0.18), 0.07, 0.36, 'pants', parent=hip)
        box((0, -0.03, -0.32), (0.13, 0.2, 0.08), 'black', parent=hip)
    cyl((0, 0, 0.62), 0.26, 0.6, 'parka', v=8, r2=0.2, parent=C)
    cyl((0, 0, 0.33), 0.27, 0.06, 'fur_trim', v=8, parent=C)
    for sgn in (-1, 1):                                          # armer svinger motsatt av benet på samme side
        swing = -sgn*a*0.8 if mode == 'walk' else 0.06*math.sin(ph + sgn)
        sh = joint(C, (sgn*0.27, 0, 0.84), (swing, sgn*0.25, 0))
        cyl((0, 0, -0.22), 0.07, 0.45, 'parka', parent=sh)
        ell((0, 0, -0.46), (0.12, 0.12, 0.12), 'black', parent=sh)
        if sgn == 1:                                             # vandrestav i høyre hånd
            cyl((0, -0.05, -0.42), 0.025, 0.85, 'wood_dark', rot=(0.25, -0.25, 0), parent=sh)
    turn = 0.35 * math.sin(ph) if mode == 'idle' else 0.0
    head = joint(C, (0, 0, 0.9), (0, 0, turn))
    ell((0, 0, 0.15), (0.42, 0.42, 0.44), 'parka', parent=head)
    cyl((0, -0.13, 0.14), 0.17, 0.06, 'fur_trim', rot=(R(90), 0, 0), v=10, parent=head)
    ell((0, -0.15, 0.13), (0.24, 0.1, 0.26), 'skin', parent=head)
    ell((-0.05, -0.2, 0.16), (0.04, 0.02, 0.04), 'black', parent=head)
    ell((0.05, -0.2, 0.16), (0.04, 0.02, 0.04), 'black', parent=head)
    return C

def _quad_legs(root, legs, length, radius, mat, a_amp, ph, mode, hoof=None):
    """Firbente ben i diagonalgang. legs = [(x, y), ...] med forbena først (fremover = +x)."""
    for i, (x, y) in enumerate(legs):
        front = i < 2
        diag = (front and y > 0) or (not front and y < 0)        # venstre for + høyre bak i takt
        p = ph + (0 if diag else math.pi)
        a = a_amp * math.sin(p) if mode == 'walk' else 0.0
        lift = 0.04 * max(0.0, math.cos(p)) if mode == 'walk' else 0.0
        hip = joint(root, (x, y, length + lift), (0, a, 0))
        cyl((0, 0, -length/2), radius, length, mat, v=6, r2=radius*1.1, parent=hip)
        if hoof: hoof(hip)

def isbjorn(t=0.0, mode='walk', facing=0.0):
    ph = TAU * t
    L, amp = 0.48, 0.48
    bob = L * (math.cos(amp * math.sin(ph)) - 1) * 0.5 if mode == 'walk' else 0.01 * math.sin(ph)
    B = group('isbjorn', loc=(0, 0, bob * 0.30), rotz=R(facing), scale=0.30)
    roll = 0.04 * math.sin(ph) if mode == 'walk' else 0.0       # kroppen vugger litt
    body = joint(B, (0, 0, 0), (roll, 0, 0))
    ell((0, 0, 0.62), (1.5, 0.75, 0.72), 'fur_w', sub=2, parent=body)
    ell((-0.45, 0, 0.66), (0.7, 0.72, 0.72), 'fur_w', sub=2, parent=body)
    paw = lambda hip: ell((0.04, 0, -L + 0.03), (0.3, 0.22, 0.08), 'fur_w', sub=2, parent=hip)
    _quad_legs(B, [(0.45, -0.22), (0.45, 0.22), (-0.5, -0.22), (-0.5, 0.22)], L, 0.14, 'fur_w', amp, ph, mode, paw)
    if mode == 'walk':
        hrot = (0, 0.06 * math.sin(2*ph), 0)                     # hodet nikker i takt
    else:
        hrot = (0, 0.15, 0.35 * math.sin(ph))                    # snuser og ser seg rundt
    head = joint(B, (0.6, 0, 0.75), hrot)
    ell((0.15, 0, 0.0), (0.5, 0.42, 0.4), 'fur_w', sub=2, parent=head)
    ell((0.45, 0, 0.03), (0.42, 0.36, 0.34), 'fur_w', sub=2, parent=head)
    ell((0.68, 0, -0.01), (0.22, 0.2, 0.17), 'fur_w', sub=2, parent=head)
    ell((0.79, 0, 0.01), (0.06, 0.08, 0.06), 'black', parent=head)
    for sgn in (-1, 1):
        ell((0.48, sgn*0.15, 0.2), (0.1, 0.08, 0.1), 'fur_w', sub=2, parent=head)
        ell((0.6, sgn*0.11, 0.09), (0.04, 0.03, 0.04), 'black', parent=head)
    return B

def reinsdyr(t=0.0, mode='walk', facing=0.0):
    ph = TAU * t
    L, amp = 0.36, 0.58
    bob = L * (math.cos(amp * math.sin(ph)) - 1) * 0.5 if mode == 'walk' else 0.0
    Rd = group('reinsdyr', loc=(0, 0, bob * 0.40), rotz=R(facing), scale=0.40)
    ell((0, 0, 0.55), (0.95, 0.5, 0.5), 'deer', parent=Rd)
    ell((0, 0, 0.45), (0.8, 0.46, 0.3), 'deer_l', parent=Rd)
    ell((-0.48, 0, 0.62), (0.12, 0.12, 0.12), 'deer_l', parent=Rd)
    hoof = lambda hip: ell((0, 0, -L + 0.02), (0.07, 0.07, 0.05), 'black', parent=hip)
    _quad_legs(Rd, [(0.28, -0.13), (0.28, 0.13), (-0.3, -0.13), (-0.3, 0.13)], L, 0.045, 'deer', amp, ph, mode, hoof)
    if mode == 'walk':
        nrot = (0, 0.08 * math.sin(2*ph), 0)
    else:                                                        # beiter: hodet nede, tygger
        nrot = (0, 1.05 + 0.10 * math.sin(2*ph), 0.1 * math.sin(ph))
    neck = joint(Rd, (0.40, 0, 0.70), nrot)
    ell((0.08, 0, 0.05), (0.3, 0.3, 0.42), 'deer_l', rot=(0, -0.5, 0), parent=neck)
    ell((0.25, 0, 0.22), (0.32, 0.2, 0.2), 'deer', rot=(0, 0.3, 0), parent=neck)
    ell((0.41, 0, 0.17), (0.06, 0.08, 0.06), 'black', parent=neck)
    for sgn in (-1, 1):
        cyl((0.2, sgn*0.08, 0.42), 0.022, 0.34, 'antler', rot=(sgn*0.5, -0.5, 0), v=5, parent=neck)
        cyl((0.1, sgn*0.17, 0.58), 0.018, 0.22, 'antler', rot=(sgn*0.3, 0.6, 0), v=5, parent=neck)
        cyl((0.32, sgn*0.12, 0.54), 0.016, 0.16, 'antler', rot=(sgn*0.2, -1.0, 0), v=5, parent=neck)
        ell((0.2, sgn*0.11, 0.30), (0.06, 0.1, 0.04), 'deer', parent=neck)
    return Rd
