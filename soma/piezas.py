"""piezas — biblioteca de piezas dibujadas para Soma. `from piezas import *` trae kit, bio2 y las piezas de la Clase 16.
Firma general: pieza(st, x, y, tamaño, t, …, op=1.). Catálogo con firmas: references/piezas.md. Una pieza nueva y buena se añade aquí."""
import os,sys
_D=os.path.dirname(os.path.abspath(__file__))
for _p in (_D,_D+'/ejemplos/clase16'):
    if _p not in sys.path: sys.path.append(_p)
from kit import *
from c16_hook import beam,tree,tissue_sheet
from c16_1 import sperm,egg
from c16_2 import pop,asymdiv,pack,fig2
from c16_3 import cluster,zona,blast,fibro,dish,colonies,mouse,vial,TRO,FUR,FIB
from c16_4 import follicle,HAIR,CADH
from c16_5 import blood,htree,leaf,plant,meristem,sequoia,LEAF,BARK
from c16_6 import zygote,gastr,heart,lungs,liver,brainS,boneS,icon,ECT,MES,END
from c16_7 import necro,phago,casp,bigmito,balance
from c16_8 import tooth,brain,wedge,layer,ntube,tree8,ENA,DEN,PUL,CTX,WHM
