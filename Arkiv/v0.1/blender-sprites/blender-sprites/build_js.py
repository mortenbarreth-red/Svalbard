"""Pakker rendrede sprites inn i sprites-terrain.js / sprites-buildings.js / sprites-units.js"""
import json, base64, os
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'sprites'); DST = os.path.join(HERE, '..')
os.makedirs(DST, exist_ok=True)
meta = json.load(open(f'{SRC}/meta.json'))
import io
from PIL import Image
def uri(p):
    """WebP med alfa (kvalitet 90) gir rundt en tredjedel av PNG-størrelsen."""
    buf = io.BytesIO()
    Image.open(p).convert('RGBA').save(buf, 'WEBP', quality=90, alpha_quality=95, method=6)
    return 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
names = {'terrain': 'terreng', 'buildings': 'bygninger', 'units': 'figurer'}
for cat, entries in meta.items():
    lines = [f'// Svalbard Kolonien – grafikkfil: {names[cat]} (rendret i Blender, low-poly)',
             '// ppt = sprite-piksler for én rutes bredde; ax/ay = pikselen for rute-sentrum på bakken.',
             '// fw/n = bildebredde og antall bilder for animasjoner (bildene ligger side om side).',
             'window.SPRITE_DATA = window.SPRITE_DATA || {};',
             f'window.SPRITE_DATA.{cat} = {{']
    for key in sorted(entries):
        m = entries[key]
        g = f',\n    glow: "{uri(f"{SRC}/{cat}_{key}_glow.png")}"' if m.get('glow') else ''
        anim = f', fw: {m["fw"]}, n: {m["n"]}' if 'fw' in m else ''
        lines.append(f'  {key}: {{ ppt: {m["ppt"]}, ax: {m["ax"]}, ay: {m["ay"]}{anim},\n    uri: "{uri(f"{SRC}/{cat}_{key}.png")}"{g} }},')
    lines.append('};\n')
    f = f'{DST}/sprites-{cat}.js'
    open(f, 'w').write('\n'.join(lines))
    print(f, len(entries), 'sprites', os.path.getsize(f)//1024, 'KB')
