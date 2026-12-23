"""Sons da camara fria (sintese, sem amostras de terceiros).  python3 som_frio.py pasta"""
import sys, zlib
import numpy as np
import som_loja as S
from som_loja import SR, U, som, poe, sala, modos, sopro, folego
S.SONS.clear()
@som('Dentes', 3)                                    # dentes de guaxinim batendo: osso pequeno, uns 13 por segundo, em arrancos
def _(i):
    x = np.zeros(int(1.5*SR)); em = .03
    while em < 1.15:
        f = U(.92, 1.1); poe(x, em, modos(f*np.array([1850, 2900, 4300, 6100]), [.009, .006, .004, .003], [1, .7, .5, .3], .15), .6*U(.6, 1)); em += U(.06, .09)
        if U(0, 1) < .09: em += U(.08, .2)
    poe(x, .05, folego(1.2, [((900, 1300), 5, 1), ((2100, 2600), 6, .6), (3900, 6, .4)], (.7, .4), 500, 8000), .16)
    return sala(x, .12, .3, 7000)
@som('Plastico', 3)                                  # atravessar a cortina: tiras grossas batendo uma na outra
def _(i):
    x = np.zeros(int(1.1*SR))
    for k in range(9): t = .02+.06*k*U(.7, 1.3); poe(x, t, modos(U(.85, 1.2)*np.array([140, 310, 520, 890]), [.05, .03, .02, .012], [1, .8, .5, .3], 1.6), .42*(1-k/12)); poe(x, t, sopro(.05, 1200, 6500, .002, .012), .20*(1-k/12))
    return sala(x, .2, .35, 4500)
if __name__ == '__main__':
    for nome, f, i, laco, cauda, pico in S.SONS: S.r = np.random.default_rng(zlib.crc32(nome.encode())); S.mede(nome, S.salva(sys.argv[1], nome, f(i), laco, cauda, pico), laco)
