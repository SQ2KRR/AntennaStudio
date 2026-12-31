"""Kontrola plików dostarczonych do druku. Uruchom z katalogiem rozpakowanej paczki jako argumentem."""
import sys
from pathlib import Path
from collections import Counter
import numpy as np


def sprawdz(plik):
    trojkaty = np.fromfile(plik,dtype='3f4,(3,3)f4,u2',offset=84)['f1']
    assert len(trojkaty)>0 and np.isfinite(trojkaty).all()
    _,indeksy = np.unique(trojkaty.reshape(-1,3),axis=0,return_inverse=True)
    boki = Counter((a,b) for i,j,k in indeksy.reshape(-1,3) for a,b in ((i,j),(j,k),(k,i)))
    assert all(a!=b and n==1 and boki[b,a]==1 for (a,b),n in boki.items()), plik
    if plik.stem in ('docisk','nakretka','trzpien','walec'):
        xyz=trojkaty.reshape(-1,3)
        r=np.linalg.norm(xyz[:,:2],axis=1)
        zaznaczone=(r<11)&(r>9)&(xyz[:,2]>1)&(xyz[:,2]<7)
        promienie=r[zaznaczone]
        assert len(np.unique(xyz[zaznaczone,2]))>100
        assert np.ptp(promienie)>0.7 and 9<=min(promienie)<9.4 and 9.8<max(promienie)<10.2
        print(plik.name, min(promienie),max(promienie))
    print(plik,'OK')


if __name__=='__main__':
    pliki=list(Path(sys.argv[1]).rglob('*.stl'))
    assert len(pliki)==24
    for plik in pliki:
        sprawdz(plik)
