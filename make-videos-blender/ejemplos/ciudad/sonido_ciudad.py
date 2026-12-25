from sonido import *; from coreo import *
S=Pista(DUR); S.rumor(); S.gente([p for p in gente() if p['U']>-10],camY); S.autos(autos(),camY); S.guarda('ambiente.wav')
