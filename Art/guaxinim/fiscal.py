"""O Fiscal: esfolado, curvado, mandibula solta. 2 m, frente em -Y.  python3 fiscal.py saida.png w h spp qualidade semente [rosto|corpo]"""
from guaxinim import *
import escultura as E, sys, time, cv2
H = A(.02, -.43, 1.66); RH = (rot('y', 15)@rot('z', -6)@rot('x', 6)).astype(np.float32)
def loc(p): return (p-H)@RH                        # espaco da cabeca
def mundo(v): return np.asarray(v, np.float32)@RH.T+H
BR_E = [(.23, -.03, 1.6), (.375, .07, 1.23), (.4, -.12, .87)]                       # braco pendurado (x>0)
BR_D = [(-.23, -.06, 1.6), (-.47, -.2, 1.36), (-.33, -.62, 1.33)]                    # braco que alcanca voce
def maoj(b, frente):
    w = A(*b[2]); d = un(w-A(*b[1])); s = np.sign(b[0][0]); out = []
    if frente: d = un(A(.05, -1, .02)); lat = A(1, 0, 0); cur = A(0, -.1, -1)
    else: d = un(A(.02, -.16, -1)); lat = un(A(.55, -1, 0)); cur = un(A(-.8, -.25, -.55))
    palma = w+d*.085
    for k in range(4):
        o = (k-1.5); a = palma+lat*o*.026; e = un(d+lat*o*(.3 if frente else .16)+cur*(-.32 if frente else -.05)); L = .105-.008*abs(o-.3); j1 = a+e*L; e2 = un(e+cur*(.62 if frente else .3)+lat*o*.05); j2 = j1+e2*L*.82; e3 = un(e2+cur*(.95 if frente else .5)); j3 = j2+e3*L*.62; out.append([a, j1, j2, j3, j3+un(e3+cur*.5)*.05])
    a = w+d*.03+lat*(-s if frente else -1)*(-.03 if frente else .03); e = un(d*.6+lat*(s if frente else -1)*.8+cur*.35); j1 = a+e*.075; j2 = j1+un(e+d*.5+cur*.3)*.06; out.append([a, j1, j2, j2+un(d+cur*.6)*.03, j2+un(d+cur*1.2)*.065]); return w, d, palma, lat, out
def braco(p, b, frente):
    q = [A(*x) for x in b]; f = p*A(1, 1, 1); d = path(p, [q[0], q[0]*.55+q[1]*.45, q[1]], [.062, .05, .03], .03); d = smin(d, sph(p, q[0]+A(0, -.01, -.005), .07), .035); d = smin(d, sph(p, q[1], .036), .02)
    ax = un(q[2]-q[1]); u = un(np.cross(ax, A(.3, 1, .2))); v = np.cross(ax, u); d = smin(d, path(p, [q[1], q[1]*.72+q[2]*.28, q[2]], [.03, .041, .021], .03), .025)
    for i in range(6):                             # tendoes torcidos do antebraco
        pts = [q[1]+(q[2]-q[1])*t+(u*np.cos(i*1.05+t*1.3)+v*np.sin(i*1.05+t*1.3))*(.02+.024*np.sin(np.pi*min(1, t*1.5))) for t in (.05, .3, .6, .97)]; d = smin(d, path(p, pts, [.008, .011, .0075, .006], .008), .007)
    ax2 = un(q[1]-q[0]); u = un(np.cross(ax2, A(.3, 1, .2))); v = np.cross(ax2, u)
    for i in range(5): pts = [q[0]+(q[1]-q[0])*t+(u*np.cos(i*1.26)+v*np.sin(i*1.26))*(.03+.022*np.sin(np.pi*t)) for t in (.12, .4, .68, .94)]; d = smin(d, path(p, pts, [.012, .018, .014, .007], .01), .009)
    w, dd, palma, lat, ds = maoj(b, frente); d = smin(d, cone(p, w, palma, .024, .027), .015)
    for j, g in enumerate(ds):
        r = 1. if j < 4 else 1.12
        if j < 4: d = smin(d, cone(p, w+lat*(j-1.5)*.008, g[0], .009, .012), .007); d = smin(d, sph(p, g[0]-A(0, 0, 0), .0155), .008)
        d = smin(d, path(p, g[:4], [.0125*r, .0105*r, .009*r, .0075*r], .004), .006)
        for z in (1, 2): d = smin(d, sph(p, g[z], .0148*r), .007)
    return d
SP = [(0, .07, .98), (0, .115, 1.2), (0, .1, 1.42), (0, .02, 1.6), (0, -.14, 1.66), (.012, -.34, 1.635)]
def tronco(p):
    q = mir(p); d = ell(p, (0, .0, 1.41), (.172, .128, .225), rot('x', 14)); d = smin(d, path(p, SP, [.075, .06, .06, .066, .05, .046], .05), .06); d = smin(d, ell(p, (0, .04, 1.0), (.135, .09, .085)), .05); d = smin(d, ell(p, (0, .03, 1.16), (.095, .075, .1)), .06)
    z = p[..., 2]+.55*np.abs(p[..., 0])+.5*p[..., 1]; m = sm(1.18, 1.25, p[..., 2])*sm(1.62, 1.54, p[..., 2]); d = d-m*(.0125*np.sin(z*128)-.004)*sm(.02, .07, q[..., 0])            # costelas
    d = smin(d, path(q, [(.02, -.115, 1.575), (.1, -.115, 1.6), (.215, -.05, 1.635)], [.014, .0125, .014], .01), .014)                                                                # claviculas
    d = smin(d, path(q, [(.055, -.36, 1.62), (.045, -.2, 1.605), (.012, -.12, 1.57)], [.011, .012, .009], .01), .01); d = smin(d, path(q, [(.03, -.36, 1.6), (.02, -.22, 1.585), (.008, -.125, 1.565)], [.008, .008, .007], .01), .008)
    d = smin(d, path(q, [(.055, -.04, 1.66), (.15, -.01, 1.65), (.23, -.03, 1.62)], [.04, .04, .05], .04), .04)
    for i in range(13): t = i/15; y = np.interp(t*1.72+.98-.98, [0, .22, .44, .62, .68], [.07, .115, .1, .02, -.14]); zz = .98+t*.69; d = smin(d, ell(p, (0, y+.066, zz+.01), (.012, .02, .012)), .012)   # vertebras
    for i in range(5): d = smin(d, path(q, [(.02+.028*i, -.118+.012*i, 1.5-.01*i), (.06+.026*i, -.112+.02*i, 1.54), (.17+.008*i, -.075, 1.585)], [.009, .0095, .007], .008), .009)      # peitoral em fibras
    return d
def perna(p):
    q = mir(p); d = path(q, [(.1, .04, .98), (.135, -.03, .76), (.15, -.075, .56)], [.082, .066, .044], .04); d = smin(d, sph(q, (.15, -.095, .55), .042), .02); d = smin(d, path(q, [(.15, -.07, .55), (.158, .03, .36), (.16, .07, .1)], [.042, .05, .027], .03), .03)
    for i in range(5): a = i*1.25; d = smin(d, path(q, [(.1+.05*np.cos(a), .02+.05*np.sin(a), .9), (.135+.052*np.cos(a), -.03+.052*np.sin(a), .73), (.15+.03*np.cos(a), -.08+.03*np.sin(a), .58)], [.018, .022, .01], .01), .01)
    d = smin(d, path(q, [(.16, .075, .05), (.165, -.04, .045), (.17, -.12, .025)], [.032, .027, .022], .02), .02)
    for k in range(4): d = smin(d, path(q, [(.15+.017*k, -.1, .03), (.145+.022*k, -.17, .034), (.143+.026*k, -.215, .012)], [.012, .011, .007], .005), .007)
    return d
def corpof(p):
    d = smin(tronco(p), perna(p), .03); d = smin(d, braco(p, BR_E, 0), .03); d = smin(d, braco(p, BR_D, 1), .03)
    fib = noise(p*A(1, 1, .16), 62); d = d-.0022*fib-.0016*noise(p, 34); v = noise(p, 17); return d-.003*np.exp(-(v/.07)**2)-.0015*np.exp(-(noise(p, 31)/.07)**2)
JAW = [(.066, .012, -.02), (.0635, -.03, -.115), (.043, -.083, -.176), (.0, -.108, -.19)]
def cabeca(p0):
    p = loc(p0); q = mir(p); d = ell(p, (0, .022, .05), (.08, .108, .094)); d = smin(d, ell(q, (.052, .02, .02), (.026, .06, .04)), .03); d = smin(d, ell(p, (0, -.055, -.018), (.05, .05, .045)), .03)
    d = smin(d, path(q, [(.026, -.093, -.02), (.052, -.07, -.006), (.068, -.01, -.0)], [.01, .0125, .01], .01), .018)                 # macas do rosto
    d = smin(d, path(q, [(.006, -.099, .038), (.035, -.088, .056), (.064, -.05, .055)], [.009, .0095, .009], .01), .02)                    # arcada raivosa
    d = smax(d, -ell(q, (.0345, -.099, .02), (.026, .05, .0245), rot('y', -10)), .008); d = smax(d, -ell(q, (.075, -.03, .05), (.016, .035, .03)), .02)  # orbitas fundas, temporas
    d = smin(d, cone(p, (0, -.1, .035), (0, -.117, .002), .0065, .0055), .008); d = smax(d, -ell(q, (.0078, -.121, -.014), (.0058, .02, .0125), rot('y', 14)), .004)  # nariz comido
    d = smin(d, path(q, [(0, -.108, -.043), (.026, -.098, -.041), (.045, -.066, -.036), (.055, -.03, -.03)], [.0115, .012, .0115, .01], .008), .012)          # gengiva de cima
    d = smin(d, path(q, JAW, [.0165, .0145, .0125, .013], .015), .01); d = smin(d, ell(p, (0, .035, -.085), (.05, .045, .07)), .025)                          # mandibula e fundo
    d = smax(d, -ell(p, (0, -.05, -.112), (.041, .072, .058)), .012); d = smax(d, -cone(p, (0, -.02, -.1), (0, .05, -.12), .022, .013), .01)
    for i, (y0, z0, y1, z1, r) in enumerate([(-.052, -.03, -.047, -.137, .0042), (-.036, -.026, -.031, -.118, .0055), (-.066, -.036, -.066, -.158, .0026), (-.018, -.02, -.014, -.09, .008), (-.08, -.04, -.079, -.17, .0015)]):   # bochecha rasgada: tiras esticadas
        m = .5*(y0+y1)+.004; d = smin(d, path(q, [(.057-.12*max(0, -y0-.05), y0, z0), (.0545-.12*max(0, -y0-.05), m, .5*(z0+z1)), (.06-.13*max(0, -y1-.045), y1, z1)], [r*2.1, r*.7, r*2.1], .004), .011)
    d = smin(d, ell(q, (.082, .03, .01), (.006, .018, .03), rot('x', -15)), .008); d = smin(d, cone(p, (0, .03, -.06), (0, .1, -.1), .05, .046), .03)
    r_ = np.hypot(p[..., 0], p[..., 2]+.1); ang = np.arctan2(p[..., 2]+.1, p[..., 0]); rug = np.sin(ang*30+noise(p, 25)*1.6)*sm(.13, .07, r_)*sm(-.02, -.06, p[..., 1])
    rt = np.sin(p[..., 2]*430+noise(p, 30)*2.2+(np.abs(p[..., 0])*9)**2*8)*sm(.062, .075, p[..., 2])*sm(.0, -.05, p[..., 1])
    d = d-.0011*rug-.0005*rt-.0009*noise(p*A(1, 1, .4), 70)-.0006*noise(p, 45); v = noise(p+3, 21); return d-.0014*np.exp(-(v/.05)**2)*sm(-.06, .0, p[..., 2]+.05)
def pele(c, nome, V, F, N, esc=1.):
    k = cavidade(V, F, N, 4); k = k/(np.abs(k).std()*2+1e-9); n = noise(V, 9); base = mix(srgb('b5a598'), srgb('8f7f7d'), sm(-.4, 1.5, n)); base = mix(base, srgb('c4b8a4'), sm(.5, 1.6, noise(V, 14))); base = mix(base, srgb('6d6a7c'), .55*np.exp(-(noise(V+1, 24)/.09)**2))
    col = mix(base, srgb('4a1218'), sm(.25, 1.5, k)*.9); col = mix(col, srgb('d6c8b4'), sm(.3, 1.6, -k)*.5); col = mix(col, srgb('5c1013'), sm(1.0, 1.6, noise(V, 6))*.6); c.add(nome, V, F, col*esc, 'carne', N); return col
def saia(p):
    y = p[..., 1]-.01; x = p[..., 0]; z = p[..., 2]; t = np.clip((1.09-z)/.55, 0, 1); th = np.arctan2(x, -y); r = np.hypot(x/(.165+.075*t), y/(.135+.085*t)); fold = .05*np.sin(th*9+noise(p, 4)*1.5)*t
    d = np.abs(r-1-fold)*.15-.0035; barra = .56+.045*noise(np.stack([x, 0*x, y], -1), 13)+.02*np.abs(np.sin(th*23)); d = smax(d, barra-z, .003); d = smax(d, z-1.1, .003); d = smax(d, (np.abs(th)-1.75)*.12, .004); return smax(d, .02-np.abs(noise(p, 6)+1.15-.0)*.08, .003)
def peito(p):
    s = tronco(p); x = np.abs(p[..., 0]); z = p[..., 2]; w = .15-.055*sm(1.12, 1.4, z); d = np.abs(s-.0125)-.0036; bib = smax(smax(x-w, z-1.43, .01), 1.06-z, .01); al = smax(np.abs(x-.078-.02*sm(1.43, 1.62, z))-.0165, 1.4-z, .003); reg = np.where(p[..., 1] < .06, np.minimum(bib, al), al)
    return smax(d, reg, .003)-.0011*noise(p, 26)
def cracha(c, o, R, L=.15):
    T = texto('FISCAL', 0); n, m = 260, 170; u, v = np.meshgrid(np.linspace(-.5, .5, n), np.linspace(-.5, .5, m), indexing='xy'); P = np.stack([u*L, 0*u-.003+.004*np.cos(u*5)-.004, v*L*.64], -1).reshape(-1, 3).astype(np.float32)
    tu = (u*1.28+.5); tv = (.5-(v+.04)*1.28*.64*T.shape[1]/T.shape[0]); ok = (tu > 0)&(tu < 1)&(tv > 0)&(tv < 1); t = np.where(ok, T[np.clip((tv*T.shape[0]).astype(int), 0, T.shape[0]-1), np.clip((tu*T.shape[1]).astype(int), 0, T.shape[1]-1)], 0).ravel()
    k = mix(srgb('c9b99a'), srgb('8a765a'), sm(-.5, 1.5, noise(P, 40))); k = mix(k, srgb('120d0b'), t*.95); i = np.arange((m-1)*n).reshape(m-1, n)[:, :-1].ravel(); F = np.concatenate([np.stack([i, i+1, i+n+1], 1), np.stack([i, i+n+1, i+n], 1)])
    c.add('Cracha', P@R.T+A(*o), F, k, 'papel', np.broadcast_to(A(0, -1, 0)@R.T, P.shape))
OLHO = .42
def fiscal(rng):
    c = Cena(); V, F = sculpt(corpof, (-.62, -.98, -.01), (.52, .24, 1.84), .0036); col = pele(c, 'Corpo', V, F, normals(V, F)); cV, cF = V, F
    V, F = sculpt(cabeca, H-A(.16, .2, .28), H+A(.16, .2, .2), .0014); pele(c, 'Cabeca', V, F, normals(V, F), 1.25); n, V, F, N, k, m = c.p[-1]; q = loc(V); boca = ell(q, (0, -.04, -.11), (.054, .085, .075)); k = mix(k, srgb('3a0508'), sm(.12, -.1, boca)*.95)
    gd = path(mir(q), [(0, -.108, -.047), (.026, -.098, -.046), (.045, -.066, -.042), (.055, -.03, -.036)], [0, 0, 0, 0], .001)+noise(q, 60)*.0022; k = mix(k, srgb('6e2226'), sm(.019, .011, gd)*.85); orb = ell(mir(q), (.0345, -.099, .02), (.029, .04, .024)); k = mix(k, srgb('1c0406'), sm(.3, -.15, orb)*.97); c.p[-1] = (n, V, F, N, k, m); hV, hF = V, F
    # dentes: agulhas tortas, duas fileiras em cada arcada
    dv = []; dc = []
    def arc(z, t, ex): x = .056*np.sin(t); return A(x*(1+ex), -.108*np.cos(t)**.8*1.0+.002, z+.012*(1-np.cos(t)))
    def base_(up, t, k=1.):
        if up: return arc(-.05, t, 0)*A(k, k, 1)
        g = np.interp(abs(t), [0, .5, 1, 1.35], [0, 1, 2, 3]); a, f_ = int(min(g, 2)), g-int(min(g, 2)); return (A(*JAW[3-a])*(1-f_)+A(*JAW[2-a])*f_)*A(np.sign(t)*k, k, 1)+A(0, -.001, .009)
    def dente_h(b, lat, s, w, h):                  # incisivo humano: aneis superelipticos
        nr = un(np.cross(lat, A(0, 0, 1))[None])[0]; th = np.linspace(0, 2*np.pi, 15)[:-1]; V = []; pf = [(-.3, .7, .9), (0, .8, 1), (.3, .97, 1), (.75, 1.03, .7), (.93, .96, .45), (1, .75, .2)]
        for q, a, d in pf: V.append(b+A(0, 0, s*h*q)+lat*(w*a*np.sign(np.cos(th))*np.abs(np.cos(th))**.55)[:, None]+nr*(.0036*d*np.sign(np.sin(th))*np.abs(np.sin(th))**.7)[:, None])
        V = np.concatenate(V+[(b+A(0, 0, s*h))[None]]); F = []; n = 14; q = np.arange(n); z = (q+1) % n
        for a in range(5): F += [np.stack([a*n+q, a*n+z, a*n+n+z], 1), np.stack([a*n+q, a*n+n+z, a*n+n+q], 1)]
        F.append(np.stack([5*n+q, 5*n+z, 0*q+6*n], 1)); return V.astype(np.float32), np.concatenate(F)
    qual = []
    for up in (1, 0):
        s = -1 if up else 1; n = 18
        for i in range(n):
            t = (i-(n-1)/2)/(n/2)*1.27; b = base_(up, t); lat = un((base_(up, t+.04)-base_(up, t-.04))[None])[0]; lat[2] = 0; lat = un(lat[None])[0]; lat = un((lat+A(0, 0, rng.normal()*.1))[None])[0]; w = ln(base_(up, t+.035)-base_(up, t-.035))*.5*rng.uniform(.93, 1.02); h = (.0205 if up else .017)*(1-.25*abs(t)/1.27)*rng.uniform(.9, 1.1)
            v, f = dente_h(b+rng.normal(size=3)*.0007, lat, s, w, h); g = np.clip((v[:, 2]-b[2])*s/h, 0, 1); v = mundo(v); dv.append((v, f)); dc.append(mix(srgb('5a3a22'), srgb('cdbb94')*rng.uniform(.78, 1.05), sm(-.05, .45, g))); qual.append(np.full(len(v), up))
        for fila in (.8, .62):
            n = 13
            for i in range(n):
                t = (i-(n-1)/2)/(n/2)*1.2+rng.normal()*.03; L = rng.uniform(.012, .026); b = base_(up, t, fila)+A(0, .004, 0); tip = b+A(rng.normal()*.004-b[0]*.15, .004+rng.normal()*.004, s*L); r0 = rng.uniform(.0018, .003); v, f = tube([mundo(b-A(0, 0, s*.006)), mundo(b), mundo((b+tip)/2), mundo(tip)], [r0*1.1, r0, r0*.65, .0002], 7); dv.append((v, f)); dc.append(np.broadcast_to(srgb('9a8258'), v.shape)); qual.append(np.full(len(v), up))
    c.add('Dentes', *join(dv), np.concatenate(dc), 'dente'); c.arcada = np.concatenate(qual)
    def dedos(p):
        p = loc(p); d = ell(p, (-.004, .012, -.145), (.034, .03, .012))
        for k in range(4): x = -.03+.0185*k+.002*(k == 3); l = (.0, .009, .006, -.006)[k]; d = smin(d, path(p, [(x*.9, .01, -.143), (x, -.055, -.126+.004*(k % 2)), (x*1.06, -.104-.002*k, -.139), (x*1.1, -.121, -.166-l)], [.0082, .0078, .0072, .0058], .004), .003); d = smin(d, sph(p, (x, -.055, -.1255+.004*(k % 2)), .0088), .004); d = smin(d, sph(p, (x*1.06, -.104-.002*k, -.139), .0081), .004)
        return d-.0005*noise(p, 90)
    V, F = sculpt(dedos, H-A(.13, .21, .3), H+A(.13, .12, -.02), .0012); q = loc(V); k = mix(srgb('a9a7a4'), srgb('7f7480'), sm(-.5, 1.4, noise(V, 45))); k = mix(k, srgb('4a1a20'), sm(-.13, -.02, q[:, 1])*.6); c.add('DedosGarganta', V, F, k, 'carne')
    un_ = []
    for k in range(4): x = -.03+.0185*k+.002*(k == 3); l = (.0, .009, .006, -.006)[k]; V, F = sculpt(lambda p: smax(ell(loc(p), (x*1.1, -.1262, -.163-l), (.0044, .0022, .0072)), 0*p[..., 0]-1, .001), mundo((x*1.1, -.1262, -.163-l))-.011, mundo((x*1.1, -.1262, -.163-l))+.011, .0008); un_.append((V, F))
    c.add('UnhasGarganta', *join(un_), srgb('4d3a2c'), 'molhado')
    for s in (-1, 1):
        o = mundo((s*.0345, -.074, .021)); R_ = .0212; V, F = sculpt(lambda p: sph(p, o, R_), o-.024, o+.024, .0009); d = un(V-o); oi = un(A(.04-s*.05, -1, -.16)); a = np.degrees(np.arccos(np.clip(d@oi, -1, 1)))
        k = mix(A(.95, .80, .58), A(.5, .16, .07), sm(28, 75, a)); k = mix(k, A(.34, .02, .01), np.exp(-(noise(V, 130)/.13)**2)*sm(22, 50, a)*.8); k = mix(k, A(.25, .13, .05), sm(12.5, 10.5, a)); k = mix(k, 0*V+.0003, sm(9.6, 8.4, a)); c.add('Globo', V, F, k*OLHO, 'luz')
    g = [];                                         # garras
    for b, fr in ((BR_E, 0), (BR_D, 1)):
        for j in maoj(b, fr)[4]: g.append(tube([j[2]*.3+j[3]*.7, j[3], (j[3]+j[4])/2+A(0, -.004, 0), j[4]], [.006, .0082, .0055, .0005], 10))
    v, f = join(g); c.add('Garras', v, f, mix(srgb('2a1712'), srgb('5b4530'), sm(-1, 1, noise(v, 40))), 'molhado')
    def pano(V, k0):
        n = noise(V, 7); k = mix(srgb('3f4c57'), srgb('5a6168'), sm(-1, 1, noise(V, 20))); k = mix(k, srgb('3a2a1e'), sm(.0, 1.2, n)*.8); st = noise(V*A(1, 1, .4)+2, 11)+.5*noise(V, 40)+k0; k = mix(k, srgb('3d0708'), sm(.75, 1.3, st)*.92); return k
    V, F, _ = c.add('AventalPeito', *sculpt(peito, (-.19, -.22, 1.03), (.19, .2, 1.73), .0028), 0, 'tecido'); c.p[-1] = c.p[-1][:4]+(pano(V, 0), 'tecido')
    V, F, _ = c.add('AventalSaia', *sculpt(saia, (-.28, -.27, .46), (.28, .25, 1.12), .0032), 0, 'tecido'); c.p[-1] = c.p[-1][:4]+(pano(V, .25*sm(.95, .6, V[:, 2])), 'tecido')
    cracha(c, (.02, min(ray3(peito, .02+d_, 1.33) for d_ in (-.07, 0, .07))-.022, 1.335), (rot('y', 8)@rot('x', -8)).astype(np.float32))
    for s in (-1, 1): v, f = box_mesh((s*.08, ray3(peito, s*.08, 1.41)-.002, 1.41), (.018, .004, .014)); c.add('Fivela', v, f, srgb('8a6a30'), 'metal')
    # cabelo ralo, molhado, em mechas; baba e fios de sangue
    b = []; ok = np.where((loc(hV)[:, 2] > .075)&(loc(hV)[:, 1] > -.05))[0]; me = hV[rng.choice(ok, 26)]
    for r0 in me:
        for _ in range(13):
            p = r0+rng.normal(size=3)*.006; L = rng.uniform(.14, .34); d = un((r0-mundo((0, .02, .04)))*A(.5, .5, .1)+A(0, .25, -.5)); n = 12
            for i in range(n):
                q = p+d*L/n; b.append(np.r_[p, q, .0006, .00055, srgb('120b0a')*rng.uniform(.8, 1.6)]); l_ = loc(q[None]); e = ell(l_, (0, .022, .05), (.0845, .1125, .0985))[0]; p = q+(max(0, -e)*un((q-H)[None])[0] if e < 0 else 0); d = un(d*.72+A(0, -.03, -.42)+rng.normal(size=3)*.03)
    for x, y, z, L in [(.02, -.1, -.198, .12), (-.03, -.09, -.19, .2), (.0, -.108, -.2, .27), (.041, -.08, -.182, .07), (-.012, -.106, -.2, .09)]:
        p = mundo((x, y, z)); n = 10
        for i in range(n): r = .0016*(1-.6*i/n)+(.0015 if i == n-1 else 0); b.append(np.r_[p-A(0, 0, L*i/n), p-A(0, 0, L*(i+1)/n), r*.55, r*.55, srgb('5a2a28')])
    for x, y0, z0, y1, z1 in [(.02, -.098, -.07, -.095, -.165), (-.031, -.09, -.068, -.085, -.16), (-.008, -.104, -.075, -.1, -.172)]:   # fio de saliva dentro da boca
        for i in range(8): t0, t1 = i/8, (i+1)/8; f_ = lambda t: mundo((x, y0+(y1-y0)*t, z0+(z1-z0)*t)); r = .0007+.0012*abs(t0-.5)**1.5; b.append(np.r_[f_(t0), f_(t1), r*.6, r*.6, srgb('7a5a50')])
    c.h.append(np.array(b, np.float32)); return c
def ray3(f, x, z): y = np.linspace(-.3, .0, 600, dtype=np.float32); d = f(np.stack([0*y+x, y, 0*y+z], -1).astype(np.float32)); return float(y[np.argmax(d < 0)])
if __name__ == '__main__':
    from produtos import Lote, gondola
    out, w, h, spp = sys.argv[1], *map(int, sys.argv[2:5]); E.Q = float(sys.argv[5]); seed = int(sys.argv[6]); t = time.time(); rng = np.random.default_rng(2); c = fiscal(rng); print('fiscal %.0fs' % (time.time()-t), flush=True)
    c.add('Piso', np.array([(-6, -5, 0), (6, -5, 0), (6, 14, 0), (-6, 14, 0)], np.float32), np.array([(0, 1, 2), (0, 2, 3)]), srgb('34363b'), 'piso'); lo = Lote(); gondola(c, lo, -1.25, -1, rng, -1.6, 6.5); gondola(c, lo, 1.25, 1, rng, -1.6, 6.5); lo.fechar(c); c.add('Fundo', *box_mesh((0, 7.5, 1.6), (5, .05, 1.7)), srgb('2a2c33'), 'papel'); c.add('Teto', *box_mesh((0, 3, 3.1), (5, 8, .03)), srgb('101114'), 'papel')
    # x y z raio r g b : lanterna de baixo, contraluz vermelho, fio de luz fria
    v = sys.argv[7]; L = [(.28, -1.75, .75, .07, 3.8, 2.9, 2.0), (.75, .95, 2.2, .1, 15, .9, .6), (-.95, .7, 2.1, .1, 11, .7, .5), (-.7, -.7, 2.6, .15, .5, .9, 1.7), (0, 5.5, 1.6, .4, 16, 1.4, .9)]; ex = 1.45
    if v == 'corpo': L[0] = (.4, -2.5, .5, .08, 7.5, 5.8, 4.2); L.append((0, 3, 2.7, .3, 6, .5, .35))
    if v == 'mao': L[0] = (.1, -1.9, .9, .06, 1.7, 1.3, .9); L[3] = (-1., -1., 2., .15, .5, .8, 1.5)
    if v == 'escuro': L = [(.05, -1.35, .95, .05, .55, .42, .3), (.75, .9, 2.0, .1, 5.5, .3, .2)]
    if v == 'perfil': L[0] = (1.6, -1.6, 1.0, .1, 2.6, 2.0, 1.4)
    cam = dict(rosto=[(.1, -1.42, 1.42), (0, -.43, 1.6), 24], corpo=[(.28, -3.0, .62), (-.05, -.1, 1.0), 42], mao=[(-.12, -1.75, 1.2), (-.2, -.5, 1.42), 33], escuro=[(.0, -1.75, 1.35), (.0, -.43, 1.6), 25], perfil=[(1.0, -1.35, 1.4), (.0, -.3, 1.52), 27]).get(v); alvo = dict(mao=(-.27, -.85, 1.3)).get(v, (0, -.5, 1.64)); foco = float(ln(A(*cam[0])-A(*alvo)))
    img = render(c, w, h, spp, cam[0], cam[1], cam[2], L, sky=(.001, .0012, .002, .035, .006, .006), ap=.006, foco=foco, fog=.07, depth=4, seed=seed); np.save(out+'.npy', img.astype(np.float16)); cv2.imwrite(out, tone(img, ex)[..., ::-1]); print('ok %.0fs' % (time.time()-t))
