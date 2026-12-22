# Catálogo de piezas

`catalogo.jpg` las muestra todas, en este mismo orden. Cada llamada es ejecutable tal cual (`python3 catalogo.py salida.jpg` las dibuja). Trae todo `from piezas import *`.

| Pieza | Llamada | Qué controla |
|---|---|---|
| **cell** | `cell(st,0,0,170,t,STEM,seed=2)` |  |
| **dividing** | `dividing(st,0,0,150,t,.55,seed=4)` | mitosis completa. p: 0 interfase → .22 condensación → .42 metafase → .62 anafase → .85 citocinesis → 1 dos hijas separadas. |
| **asymdiv** | `asymdiv(st,t,0,0,140,.7)` |  |
| **apop** | `apop(st,0,0,170,t,.6,seed=4)` | p: 0 normal · .22 encogida, cromatina en medialunas · .45 burbujas, núcleo roto · 1 cuerpos apoptóticos |
| **necro** | `necro(st,0,0,120,t,.8,seed=4)` | p: 0 normal → .55 hinchada → .6 rotura → 1 contenido derramado |
| **cluster** | `cluster(st,0,0,62,30,t,STEM,yaw=t*.3)` | racimo 3D de células; R = radio de cada célula |
| **blast** | `blast(st,0,0,190,t,1.,yaw=t*.2)` | blastocisto en corte: pared de trofoblasto, blastocele y masa celular interna |
| **egg + sperm** | `egg(st,40,0,130,t); sperm(st,-190,20,1.6,t,0)` |  |
| **zygote** | `zygote(st,0,0,170,t,(1,2,3))` | 1→2→4→8 con divisiones reales en 3D. T_: tres tiempos de inicio |
| **gastr** | `gastr(st,t,k_end=1,k_mes=1,col=1)` | embrión ~16 días: epiblasto, hipoblasto, amnioblastos, saco vitelino; dos oleadas de invaginación |
| **gut** | `gut(st,t)` | speed: células por segundo que pasan por un punto. Todas suben de la cripta a la punta. |
| **skin** | `skin(st,t)` |  |
| **follicle** | `follicle(st,0,120,1.2,t,1.)` | folículo: vaina, bulbo y tallo que crece con g |
| **bone** | `bone(st,0,0,.62,t,ang=.2)` |  |
| **bloodstream** | `bloodstream(st,t)` |  |
| **rbc wbc platelet** | `rbc(st,-140,0,80,.5,.3,t); wbc(st,40,0,80,t); platelet(st,190,0,50,t)` | disco bicóncavo; tilt 0 = de frente, 1 = de canto. |
| **neuron** | `neuron(st,-90,0,1.15,t)` |  |
| **muscle** | `muscle(st,0,0,1.7,t,ang=-.3)` |  |
| **epith** | `epith(st,0,0,2.1,t)` |  |
| **pigment** | `pigment(st,0,0,2.,t)` |  |
| **minivillus** | `minivillus(st,0,20,1.6,t)` | vellosidad en miniatura; lab(u) intensidad de marca, u 0 base → 1 punta |
| **dish + colonies** | `dish(st,0,0,.55,t,part='back'); colonies(st,0,0,.55,t,.9); dish(st,0,0,.55,t,part='front')` | placa de Petri en perspectiva. part: back / front |
| **mouse** | `mouse(st,0,0,1.3,t)` |  |
| **vial** | `vial(st,0,0,1.,t)` |  |
| **fibro** | `fibro(st,0,0,2.6,.3,t)` |  |
| **heart** | `heart(st,0,0,2.6,t)` |  |
| **lungs** | `lungs(st,0,0,2.4,t)` |  |
| **liver** | `liver(st,0,0,2.2,t)` |  |
| **brainS** | `brainS(st,0,0,2.4,t)` |  |
| **brain (corte)** | `brain(st,0,0,.62,t,dmg=1,heal=.2)` | corte coronal con región isquémica a la derecha (Fig. 3) |
| **tooth** | `tooth(st,0,-30,.55,t)` | diente en corte (Figure 2). g: función nombre→opacidad para construir por capas |
| **ntube** | `ntube(st,0,0,130,t,crest=1.)` |  |
| **meristem** | `meristem(st,t)` |  |
| **leaf + plant** | `plant(st,0,190,.55,t)` |  |
| **sequoia** | `sequoia(st,0,250,.50,t)` |  |
| **htree** | `htree(st,t,full=True)` |  |
| **fig1 (árbol de linaje)** | `fig1(st,t)` | births: {nodo: t0} (None = todo visible). line: 0..1 avance de la línea rosa. death: p de apoptosis. dim: set de nodos en foco |
| **casp** | `casp(st,0,0,110,t,1)` | caspasa: heterotetrámero de dos mitades; al activarse brilla y se abre |
| **bigmito** | `bigmito(st,0,0,220,130,t)` |  |
| **balance** | `balance(st,t,full=True)` |  |
| **switch + catenin** | `switch(st,0,0,1.5,t,1.)` | interruptor: riel + perilla de beta-catenina. on 0..1 |
| **mol** | `mol(st,0,0,90,"#ff7ab8",t)` | proteína globular genérica |
| **bilayer** | `bilayer(st,[(-300+j*30,20*math.sin(j*.5)) for j in range(21)],t)` | bicapa lipídica a lo largo de una polilínea; gap: lista de (x,y,r) sin lípidos |
| **actin** | `actin(st,(-190,0),(190,0),t,s=2.2)` |  |
| **diamond** | `diamond(st,0,0,130,t)` | célula terminal en rombo (Fig. 22-2) |

## Parámetros comunes
`x,y` centro · `r`/`s` tamaño · `t` segundo · `op` opacidad · `g` 0→1 construcción o crecimiento · `seed` variación · `mat` material · `p` avance del proceso · `blur` desenfoque de profundidad · `shade` oscurecer.

## Firmas completas
```
M(**k)
S_(st, txt, x, y, size, t, a, b=1000000000.0, col='#fff6ec', anchor='l', w=600, **k)
T(st, txt, x, y, size, t, a, b=1000000000.0, **k)
W(b, word, nth=0)
actin(st, a, b, t, op=1.0, s=1.0, g=1.0, col='#ff6f6f')
apop(st, x, y, r, t, p, mat=MATERIAL, seed=0, op=1, blur=0, spread=1.0, fade=None, front=True, ang=0)
arrow(st, a, b, g=1.0, col='#c9b8d8', w=5, ra=0, rb=0, inten=0.75, head=20, bow=0.0, dash=False, op=1.0, halo=0.05)
asymdiv(st, t, X, Y, r, p, seed=4, mat2=MATERIAL, ratio=0.8, n=26, ang=0)
back(t, a=0.0, b=1.0, s=1.6)
balance(st, t, X=0, Y=0, s=1.0, full=False, op=1.0)
beam(st, a, b, g, col='#ffb98a', i=0, t=0, w=5)
bgd(st, P={'c0': '#02040b', 'c1': '#0a1c34', 'c2': '#33203f'}, light=(-0.2, -0.3, 3.2), n=70, ox=0, oy=0)
bigmito(st, x, y, w, h, t, op=1.0, hole=0.0, shade=1.0)
bilayer(st, P, t, op=1.0, s=1.0, col='#9db8ff', tail='#c9b48a', shade=1.0, sp=17.0, gap=None)
blast(st, x, y, R, t, op=1.0, ring_=1.0, icm=1.0, yaw=0.0, hotI=0, hotT=0, fluid=1.0, ang0=-2.2, explode=0.0, icmoff=(0, 0))
blood(st, k, x, y, r, t, op=1.0)
bloodstream(st, t, op=1, n=120, speed=0.3, focus=0.42)
bone(st, x, y, s, t, ang=0, op=1, blur=0, cells=True)
boneS(st, x, y, s, t, op=1.0)
brain(st, x, y, s, t, op=1.0, dmg=1.0, heal=0.0, vess=1.0, shade=1.0)
brainS(st, x, y, s, t, op=1.0)
bs(b)
card(st, t, n, lines, a, b, x=150, y=430, size=170)
casp(st, x, y, r, t, on=0.0, col='#ffb06a', op=1.0, seed=0, cut=False)
catenin(st, x, y, r, t, op=1.0, on=1.0, seed=0, ang=0.0)
cell(st, x, y, r, t, mat=MATERIAL, seed=0, op=1, blur=0, nuc=0.44, organ=True, sq=1.0, ang=0, nmat=MATERIAL, nx=0, ny=0, front=True, shadow=True, wobk=0.045, **ov)
check(st, x, y, s, g=1.0, col='#7ff0b8', w=12)
cluster(st, x, y, R, n, t, mat=MATERIAL, yaw=0, pit=0.3, op=1, seed=0, scale=1.0, mats=None, organ=False, hot=0, spread=1.0)
coat(st, x, y, r, t, seed=0, op=1, n=54, sq=1.0)
colcell(st, x, y, nx, ny, w, h, t, mat, seed, op=1, blur=0, lod=2, brush=1.0, npos=-0.2, hot=0, nmat=MATERIAL, shade=1.0)
colonies(st, x, y, s, t, g, op=1.0, mat=MATERIAL)
cross(st, x, y, s, g=1.0, col='#ff7a6b', w=12, op=1.0)
curl(st, x, y, r, g=1.0, side=-1, col='#7fd8ff', w=6, a0=-2.5, sp=3.7, op=1.0, k=1.42)
diamond(st, x, y, r, t, op=1, g=1.0, seed=3, mat=MATERIAL)
dish(st, x, y, s, t, op=1.0, feed=1.0, front=True, part='all')
dividing(st, x, y, r, t, p, ang=0, mat=MATERIAL, mat2=None, seed=0, op=1, chrom=True, det=None, ratio=1.0)
dust(st, t, n=70, seed=0, col='#ffcf9a', a=0.5, par=0.6, spread=1.3)
egg(st, x, y, r, t, op=1.0)
eio(t, a=0.0, b=1.0, p=3)
eo(t, a=0.0, b=1.0, p=3)
epith(st, x, y, s, t, g=1.0, op=1, blur=0, shade=1.0)
fblur(m, s)
fibro(st, x, y, s, ang, t, op=1, seed=0, flat=1.0, mat=MATERIAL, nuc=True, shade=1.0)
fig1(st, t, X=0, Y=0, s=1.0, births=None, line=1.0, halos=0.0, death=1.0, op=1.0, dim=None, pulse=None)
fig2(st, t, T0=None, X=0, Y=0, s=1.0, op=1.0, loop=True)
flare(st, x, y, w, col, a, h=5.0)
fly(a, b, u, bow=0.15)
follicle(st, x, y, s, t, g, ang=0.18, op=1.0)
gastr(st, t, k_end=0, k_mes=0, col=0, op=1.0, X=0, Y=0, s=1.0, jit=0, shade=1.0)
glass(st, x0, y0, w, h, r=16, a=1.0, tint='#0a0716', dark=0.62, edge='#ffffff', bar=None)
gut(st, t, speed=1.0, vs=(-1, 0, 1), blur=0, op=1, par=1, lod=2, ox=0, oy=0, shade=1, flash=0, shed=True, sway=1.0, paneth=1, sd0=0, hvar=1.0, grow=1.0, labf=None, matf=None)
h1(i, s=0)
heart(st, x, y, s, t, op=1.0)
htree(st, t, full=False, op=1.0, cyt=0.0, X=0, Y=0, s=1.0, hl=None)
icon(st, k, x, y, s, t, o)
keys(t, K)
label(st, txt, wx, wy, dx, dy, t, tin, tout=1000000000.0, size=36, col='#fff6ec', acc='#ffd27d', world=True, w=600, sub=None, plate=0.0)
layer(st, x, y, r, t, m, op=1.0)
leaf(st, x, y, l, ang, t, op=1.0, seed=0, mat=MATERIAL, shade=1.0)
lerp(a, b, t)
liver(st, x, y, s, t, op=1.0)
lungs(st, x, y, s, t, op=1.0)
meristem(st, t, zt=None, X=0, Y=0, s=1.0, op=1.0)
minivillus(st, x, y, s, t, op=1.0, lab=None, n=30)
mitos(st, x, y, r, t, seed, n=6, op=1, blur=0, rin=0.62, rout=0.84, keep=None, mat=MATERIAL)
mol(st, x, y, r, col, t=0, op=1.0, seed=0, n=5)
mouse(st, x, y, s, t, mat=MATERIAL, op=1.0, flip=1, glow=0.0)
muscle(st, x, y, s, t, g=1.0, ang=0, op=1, blur=0, shade=1.0)
necro(st, x, y, r, t, p, mat=MATERIAL, seed=0, op=1.0, spill=1.0)
neuron(st, x, y, s, t, g=1.0, seed=0, op=1, blur=0, ang=0, axon=True, mat=MATERIAL, shade=1.0)
ntube(st, x, y, r, t, op=1.0, crest=0.0)
nucleus(st, x, y, r, t, seed=0, mat=MATERIAL, op=1, blur=0, sq=1.0, ang=0, nucl=True, **ov)
organelles(st, x, y, r, t, seed=0, op=1, blur=0)
pack(st, x, y, r, t, op=1.0, col=None)
phago(st, t, x, y, r, C, e, cl, t0, op=1.0, BD=None)
pigment(st, x, y, s, t, g=1.0, op=1, blur=0, shade=1.0)
plant(st, x, y, s, t, g=1.0)
platelet(st, x, y, r, t, seed=0, op=1, blur=0, shade=1)
play(SC, XF=0.6)
polycell(st, q, mat, t, seed=0, op=1, blur=0, nuc=0.4, rnd=26, shade=1, front=True, hot=0, nmat=MATERIAL)
pop(st, t, X, Y, t0, n, mat, sp=1.0)
ramp(t, a, b)
rays(st, x, y, r, t, n, ln, col, g=1.0, op=1.0, a0=0, items=None, s=0.5)
rbc(st, x, y, r, tilt, ang, t, op=1, blur=0, shade=1, emis=0.1, seed=0)
regs(st, x, y, r, t, n=22, pole=0.0, ang=0.0, seed=0, op=1.0, s=0.055, split=None)
ring(st, x, y, r, col, op=1.0, w=2.6, halo=0.08)
scrim(st, y0, y1, a, x0=None, x1=None)
sequoia(st, x, y, s, t, g=1.0)
skin(st, t, rate=0.55, blur=0, op=1, shade=1, X0=0, Y0=250, stem=1.0)
sperm(st, x, y, s, t, ang, op=1.0, seed=0)
spring(t, f=2.2, z=5.0)
ss(t, a=0.0, b=1.0)
switch(st, x, y, s, t, on, op=1.0)
tagline(st, t, kind, lines, a, b, x=960, y=880, size=110, anchor='m', at=None, gap=1.0, hl=None, fx=None)
tbar(st, a, b, g=1.0, col='#ff7a6b', w=6, ra=0, rb=0, op=1.0)
text(st, txt, x, y, size, t, tin=0.0, tout=1000000000.0, f='d', w=600, col='#fff6ec', anchor='m', track=None, step=None, dur=None, mode=None, op=1.0, shadow=0.55, hl=None, fx=None, out=None, acc=None, sweep=True)
tissue_sheet(st, t, X, Y, t0, op)
tooth(st, x, y, s, t, op=1.0, g=None, niche=0.0, tissue=True, cells=1.0, vess=1.0)
tree(st, t, X=-480, Y=-400, t0=50.6, op=1.0, scale=1.0)
tree8(st, t, full=False, s=1.0, X=0, Y=0, rep=True)
tw_(b, word, nth=0)
twidth(txt, size, f='d', w=600, track=None)
types(st, t, s=0.5, op=1.0)
vial(st, x, y, s, t, op=1.0)
voronoi(P, Wt, gap=6, box=420)
wbc(st, x, y, r, t, seed=0, op=1, blur=0, shade=1, lobes=3)
wedge(st, x, y0, y1, w0, w1, g, op=1.0)
wob(t, i=0, f=1.0)
xfade(st, A, B, k)
zona(st, x, y, r, t, op=1)
zygote(st, x, y, R, t, T_, op=1.0, seed=0, yaw0=0, zon=True)
```
