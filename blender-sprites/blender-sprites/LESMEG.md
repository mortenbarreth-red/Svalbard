# Blender-sprites for Svalbard Kolonien

All grafikk i spillet lages av disse skriptene, i low-poly-stilen fra Blender-scenen.

## Filer
- `models.py` – alle modellene: terreng (slette, platåfjell, sjø), bygninger, brygge, handelsskip, kolonist, reinsdyr og isbjørn
- `kit.py` – materialer, byggeklosser (box, ell, cyl, saltak), lys, kamera og rendering
- `render_all.py` – rendrer alle sprites til mappen `sprites/` og skriver `meta.json`
- `build_js.py` – pakker PNG-ene inn i `sprites-terrain.js`, `sprites-buildings.js` og `sprites-units.js` i mappen over

## Slik bruker du det
1. Installer Blender som Python-modul: `pip install bpy` (krever Python 3.13; alternativt kjør med Blender: `blender -b -P render_all.py`)
2. `python render_all.py` – rendrer alt (ca. 8 minutter)
3. `python render_all.py bolighus` – rendrer bare sprites med "bolighus" i navnet
4. `python build_js.py` – lager de tre JS-filene på nytt

## Konvensjoner
- 1 Blender-enhet = 1 rute. Rutens sentrum på bakken er (0, 0, 0).
- +x i Blender = +c i spillet, -y i Blender = +r i spillet.
- Kameraet er ortografisk med 30 graders helning og 45 graders rotasjon, som gir nøyaktig 2:1-diamanter.
- Oppløsning (piksler per rutebredde): terreng 116, bygg 174, figurer 160, så grafikken er skarp når man zoomer inn.
- Figurene har ledd (hofter, skuldre, nakke) og rendres i 8 retninger (`_0` til `_7`, 0 = +c, 2 = -r, 4 = -c, 6 = +r) som bildestriper: `_walk` (8 bilder gangsyklus) og `_idle` (4 bilder hvile: kolonisten puster, reinsdyret beiter, isbjørnen snuser). `fw` og `n` i metadataene er bildebredde og antall bilder.
- Hver sprite får `ppt`, `ax` og `ay` i metadataene: ankerpunktet regnes ut automatisk, så ingenting må måles for hånd.
- Bygg rendres i to versjoner: med snø (`_w`, vinter) og uten. Vinterversjonen får i tillegg et glødebilde av vinduene til polarnatten.

## Nytt bygg
Lag en funksjon i `models.py` med samme navn som nøkkelen i `BUILDINGS` i spillet, legg navnet i listen `B` i `render_all.py`, og kjør begge skriptene.
- `build_js.py` lagrer bildene som WebP (kvalitet 90) i JS-filene, som gir rundt en tredjedel av PNG-størrelsen.
- Havna består av `havnehus` (på land) og `brygge` (på sjøruta ved siden av). Handelsskipet rendres i 8 retninger (`handelsskip_0` til `_7`).
- Elva rendres som 16 varianter per årstid (`river_{winter,thaw,summer}_0` til `_15`). Tallet er en bitmaske for hvilke naboruter elva fortsetter til: 1 = +c, 2 = -c, 4 = -r, 8 = +r. Om vinteren er elva islagt.
- Fjell rendres kun fra bakken og opp (`mountain_*`), med en flat bakkeflis under (`mountainbase_*`). Slik tegnes all bakke først, og figurer forsvinner ikke bak naborutene.
- Kolonistene har eget utstyr etter oppgave: `jeger` (gevær), `jegerbytte` (kjøtt og pelsrull), `botte` / `bottefull` (tomme og fulle bøtter), `isblokk` (vinter) og `vakt` (gevær og vaktlue). `reinsdyr_dod` er et skutt reinsdyr.
- Kullgruva er en fjellknaus med stollåpning, rendret i fire retninger (`kullgruve_0`, `_2`, `_4`, `_6`) så åpningen alltid vender mot sletta. Lyset fra stollen ligger i glødebildet og vises når gruva er i drift.
- Gruvearbeiderne har egne figurer: `gruvearbeider` (med hakke) og `trillebor` (trillebår med kull).
- Døde figurer: `kolonist_dod_0` til `_7` (kolonist som har falt forover) og `isbjorn_dod` (felt isbjørn på siden). Blodet tegnes i spillet, ikke i spritene.
