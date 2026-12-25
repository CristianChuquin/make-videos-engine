"""EJEMPLO de textos del modo NARRADO sobre terrazas.py: cuadro de explicación, flecha, medida y etiqueta.
FR=0.5,5.5 python3 ../../arq/rotula.py guion_narrado.py hoja.jpg   (con los cuadros de terrazas.py en la carpeta ver/)
En un video real los segundos salen de V(frase,'palabra'), no se escriben a mano"""
FUENTES={'A':'ver'}; PISTA=[(0,8,'A')]; ACENTO='#f3d9a0'
def textos(st,t,d):
    p=d['p']
    if t<1:
        cuadro(st,t,-2,.9,'THE TERRACES',[(-1.5,'Each level steps back'),(-1.2,'Stone arches carry the soil'),(-.9,'Water flows down by gravity')],x=1240,y=90,w=600)
        cota(st,t,p['b0'],p['b1'],-2,.9,'7 m',sep=30); flecha(st,t,p['palma'],(330,150),-2,.9,'DATE PALMS')
    elif t>5: flecha(st,t,p['salto'],(400,120),4,5.9,'WATERFALL','5 m drop'); eti(st,t,'Semicircular arch',(1490,420),160,-150,4,5.9,'13 voussoirs')
