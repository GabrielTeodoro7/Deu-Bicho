"""O oco da arvore: a casa dos guaxinins como no filme V3 do Gabriel. Serve a dois lugares do mapa: a Cozinha (onde a cinematica acontece) e a Toca (onde se anda).
python3 oco.py Oco.glb                    pecas, e OcoFiguras_<conteudo>.png na mesma pasta
python3 oco.py montagem                   grava Cozinha, Toca e a arvore da Rua em cenarios.json
python3 oco.py confere                    nenhuma camera da cinematica V4 dentro de peca nem com a vista tapada
python3 oco.py previa saida.jpg larg alt amostras tempo[,tempo...] | toca
Metros, frente em -Y (a camera fica em -Y); no mundo, x igual e y ao contrario."""
import json, re, sys, zlib
from pathlib import Path
import loja as L
from loja import *
from escultura import *
from toca import tr_, bl, fio, esc_, em_cena, rgb, NICHO
RAIZ = Path(__file__).parents[2]; FILME = Path('/mnt/user-data/uploads/Deu_Bicho_V3-1.mp4'); FOTO = Path(__file__).parent/'previa/familia_v3.jpg'
CASCA, CASCA2, TABUA, JUTA, FERR, CERA, VERM_ = (srgb(k) for k in ('2c1a11', '6e4427', '5c3b24', '8a7354', '5a3522', 'e8cf9a', '8c1b22')); fogo = np.float32([1, .52, .14]); luz_ = lambda r, g, b, k=1.: np.float32([r, g, b])*k
# ---------------------------------------------------------------- figuras: 1024 x 1024, foto em cima, mapa embaixo
UV = dict(foto=(0, 0, 720, 560), mapa=(0, 570, 620, 1000))
def figuras():
    T = Image.new('RGB', (1024, 1024), (150, 120, 80)); f = cv2.imread(str(FOTO))[..., ::-1].astype(np.float32)/255; h, w = f.shape[:2]; y, x = np.mgrid[:h, :w].astype(np.float32); n = noise(np.stack([x/60, y/60, 0*x], -1), 1.)
    k = np.hypot((x-w)/w*1.25, (y-h)/h*1.05)+.05*n; q = sm(.33, .24, k)[..., None]; b = sm(.25, .23, k)[..., None]; f = f*(1-q)+f*np.float32([.35, .22, .14])*q; f = f*(1-b)+np.float32([.035, .022, .016])*b      # canto queimado: no quadro do filme a mao estava ali
    T.paste(Image.fromarray(np.uint8(np.clip(f, 0, 1)*255)).resize((720, 560), Image.LANCZOS), (0, 0))
    w, h = 620, 430; y, x = np.mgrid[:h, :w].astype(np.float32); n = noise(np.stack([x/90, y/90, 0*x], -1), 1.)*.5+noise(np.stack([x/14, y/14, 0*x+3], -1), 1.)*.2; c = np.float32([214, 168, 108])*(1+.10*n)[..., None]*(1-.45*np.clip(np.maximum(abs(x/w-.5), abs(y/h-.5))*2-.82, 0, 1)*4)[..., None]; im = Image.fromarray(np.uint8(np.clip(c, 0, 255))); d = ImageDraw.Draw(im); t = (52, 30, 18); r = lambda *q, l=5: d.line(q, t, l, 'curve')
    r((60, 90), (60, 190), (150, 190), (150, 90), (60, 90)); r((78, 108), (132, 172)); r((132, 108), (78, 172)); r((150, 140), (230, 140), (230, 230), (300, 230), (300, 160), (380, 160)); r((60, 190), (60, 300), (180, 300), (180, 350), (330, 350), (330, 290), (420, 290)); d.ellipse((40, 340, 84, 384), outline=t, width=5)
    p = [(90, 360), (150, 330), (210, 280), (280, 270), (350, 220), (400, 200)]; [d.line((*a, a[0]+(b[0]-a[0])*.55, a[1]+(b[1]-a[1])*.55), t, 6) for a, b in zip(p, p[1:])]; d.polygon([(396, 214), (408, 170), (432, 208)], fill=t); d.ellipse((400, 70, 480, 150), outline=t, width=5); d.arc((418, 88, 462, 134), 20, 160, t, 4); [d.ellipse((a, 98, a+7, 106), fill=t) for a in (424, 450)]
    [d.line((440+52*np.cos(a), 110+52*np.sin(a), 440+66*np.cos(a), 110+66*np.sin(a)), t, 4) for a in np.arange(10)*.628]; [(d.polygon([(x, y), (x+16, y+34), (x-16, y+34)], outline=t), r((x, y+34), (x, y+46), l=4)) for x, y in ((520, 60), (552, 74), (584, 58), (536, 120))]; r((470, 260), (500, 232), (530, 250), (560, 224), (600, 262)); d.text((470, 330), 'VERSÃO 13', t, fonte('PatrickHand-Regular.ttf' if any(True for _ in Path('/usr/share/fonts').rglob('PatrickHand-Regular.ttf')) else 'Anton-Regular.ttf', 40)); r((466, 360), (606, 350), l=5); T.paste(im, UV['mapa'][:2]); return np.asarray(T)
def recorta_foto():                                  # quadro de 50 s do filme, desentortado
    import subprocess; FOTO.with_suffix('.png').unlink(missing_ok=True); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '50', '-i', str(FILME), '-frames:v', '1', str(FOTO.with_suffix('.png'))], check=True); im = cv2.imread(str(FOTO.with_suffix('.png'))); M = cv2.getPerspectiveTransform(np.float32([(152, 6), (1069, 0), (1152, 470), (268, 716)]), np.float32([(0, 0), (720, 0), (720, 560), (0, 560)])); cv2.imwrite(str(FOTO), cv2.warpPerspective(im, M, (720, 560)), [1, 88]); FOTO.with_suffix('.png').unlink()
def folha(p, k, c, w, h, R, onda=.004, rasgo=.010, seed=1):   # papel de borda rasgada, no plano xz virado para -Y
    n = 26; g = np.random.default_rng(seed); a, b = np.meshgrid(np.linspace(-.5, .5, n), np.linspace(.5, -.5, n)); u0, v0, u1, v1 = (v/1024 for v in UV[k]); ja, jb = (g.normal(size=(n, n))*rasgo for _ in 'ab'); e = (np.abs(a) > .49) | (np.abs(b) > .49); A_ = np.where(e, a-np.abs(ja)*np.sign(a), a); B_ = np.where(e, b-np.abs(jb)*np.sign(b), b); q = np.stack([A_*w, onda*(np.sin(a*7+b*3)+1.5*(2*b)**2+1.2*(2*a)**2), B_*h], -1).reshape(-1, 3)
    i = np.arange(n*n).reshape(n, n); f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); F = np.r_[f[:, [0, 1, 2]], f[:, [0, 2, 3]]]; V = np.float32(q@R.T+A(*c)); p.add(V, F, m='placa', uv=np.float32(np.stack([u0+(u1-u0)*(A_+.5), v0+(v1-v0)*(.5-B_)], -1).reshape(-1, 2))); return p.add(V-normals(V, F)*.0015, F[:, ::-1], srgb('8a6a42'))
# ---------------------------------------------------------------- casca viva
def buraco(f): cx, cz, a, b = f[:4]; return lambda x, z: (np.abs((x-cx)/a)**3+np.abs((z-cz)/b)**3)**(1/3)-1
def casca(X, Y0, Y1, janelas, porta=None, nicho=None, Z=3.3, seed=1):
    """parede de dentro do tronco: planta de cantos redondos, veio na vertical, afina no alto. janelas = (x, z, meia largura, meia altura) na parede do fundo; porta igual, na da frente"""
    p, g = Peca(), np.random.default_rng(seed); r = .42; q = []
    for (cx, cy, a0), n in zip(((X-r, Y0+r, -90), (X-r, Y1-r, 0), (-X+r, Y1-r, 90), (-X+r, Y0+r, 180)), range(4)): q += [(cx+r*np.cos(np.radians(a)), cy+r*np.sin(np.radians(a))) for a in np.linspace(a0, a0+90, 12)]
    q = np.float64(q+q[:1]); s = np.r_[0, np.cumsum(ln(np.diff(q, axis=0)))]; m = int(s[-1]/.034); t = np.linspace(0, s[-1], m+1); P = np.stack([np.interp(t, s, q[:, k]) for k in (0, 1)], 1); d = np.gradient(P, axis=0); d /= ln(d)[:, None]; N = np.stack([-d[:, 1], d[:, 0]], 1); zz = np.r_[np.arange(0, 2.0, .036), np.linspace(2.0, Z, 22)]
    S_, Z_ = np.meshgrid(t, zz); B = np.stack([np.cos(S_/s[-1]*2*np.pi)*s[-1]/6.283, np.sin(S_/s[-1]*2*np.pi)*s[-1]/6.283, Z_], -1).astype(np.float32)           # ruido sem emenda na volta
    veio = noise(B*A(1, 1, .16), 8.5)+.5*noise(B*A(1, 1, .3)+5, 19.); lombo = noise(B*A(1, 1, .25)+9, 1.7); dentro = .035*np.tanh(1.8*veio)+.045*np.clip(lombo, -1, 1.2)+.05*sm(.35, 0, Z_)*(1+lombo)+.75*np.clip((Z_-1.95)/(Z-1.95), 0, 1)**1.6
    V = np.stack([P[None, :, 0]+N[None, :, 0]*dentro, P[None, :, 1]+N[None, :, 1]*dentro, Z_], -1).astype(np.float32); c = mix(CASCA, CASCA2, np.clip(.42+.42*veio+.15*lombo, 0, 1).ravel())*(1-.65*sm(1.7, 3.0, Z_.ravel()))[:, None]; c = mix(c, srgb('2f3a1c'), .5*np.clip(noise(B.reshape(-1, 3), 3.1)*sm(.7, .1, Z_.ravel()), 0, 1)); i = np.arange(m)[None]+(np.arange(len(zz)-1)*(m+1))[:, None]; f = np.stack([i, i+1, i+m+2, i+m+1], -1).reshape(-1, 4); v = V.reshape(-1, 3); C = v[f].mean(1); fica = np.ones(len(f), bool)
    for l, fundo in ((janelas, True), ([porta] if porta else [], False)):
        for w in l: fica &= ~((buraco(w)(C[:, 0], C[:, 2]) < 0) & (C[:, 1] > Y1-.3 if fundo else C[:, 1] < Y0+.3))
    if nicho: fica &= ~((C[:, 0] > nicho[0]) & (C[:, 0] < nicho[1]) & (C[:, 2] > nicho[2]) & (C[:, 2] < nicho[3]) & (C[:, 1] > Y1-.3))
    f = f[fica]; F = np.r_[f[:, [0, 1, 2]], f[:, [0, 2, 3]]]; nn = normals(v, F[:, ::-1]); k = (nn[:, :2]*(v[:, :2]-A(0, (Y0+Y1)/2)[:2])).sum(1).mean(); p.add(v, F[:, ::-1] if k < 0 else F, c)
    for l, y, s_ in ((janelas, Y1-.05, 1), ([porta] if porta else [], Y0+.05, -1)):                     # beico da abertura: madeira que cicatrizou em volta
        for cx, cz, a, b in l:
            e = np.linspace(0, 2*np.pi, 60); co, se = np.cos(e), np.sin(e); w = (np.abs(co)**3+np.abs(se)**3)**(-1/3)
            for k, (dr, rr) in enumerate(((1.02, .075), (1.10, .055))): jj = noise(np.float32(np.stack([co*2+k*7+cx, se*2, 0*e], 1)), 2.2); V_, F_ = tube([(cx+a*co[i]*w[i]*dr, y-s_*.02*(k == 0)+.015*jj[i], cz+b*se[i]*w[i]*dr) for i in range(60)], [rr*(1+.35*jj[i]) for i in range(60)], 9); V_ = V_+.010*noise(V_*A(1, 1, 1), 24)[:, None]*normals(V_, F_); p.add(V_, F_, mix(CASCA*1.3, CASCA2*1.25, sm(-.8, 1, noise(V_, 14))))
    return p
def tabuas(p, x0, x1, z0, z1, y, g, deita=False):
    x = x0
    while x < x1-.03:
        w = min(g.uniform(.10, .17), x1-x); a, b = z0+g.uniform(-.05, .03), z1+g.uniform(-.06, .07); c = TABUA*g.uniform(.55, 1.25); n = 9; zz = np.linspace(a, b, n); bl(p, (x+w/2, y+g.uniform(-.008, .008), (a+b)/2), (w-.012, .024, b-a), c, rot('y', g.normal()*.7), .005); [p.cx(x+w*g.uniform(.15, .85), y-.0135, g.uniform(a, b-.2), .003, .003, g.uniform(.1, .3), c*.45) for _ in range(5)]; [tr_(p, [(.006, 0), (.005, .003), (0, .004)], (x+w/2+g.uniform(-.02, .02), y-.013, zz_), FERR, 7, R=rot('x', 90)) for zz_ in (a+.07, b-.09)]; x += w
    return p
def trapo(p, c, w, h, seed, cor_=JUTA, remendo=True, giro=0.):   # pano que ja foi saco: barra comida, buracos, um remendo costurado
    g = np.random.default_rng(seed); n, m = 30, 34; u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m)); q = np.stack([u*3, v*3, 0*u+seed], -1).astype(np.float32); f = noise(q, 1.6); barra = np.interp(u[0], np.linspace(0, 1, 9), g.uniform(.62, 1., 9)); dobra = .035*np.sin(u*17+seed)*(.35+.65*v)+.02*f
    P = np.stack([(u-.5)*w*(1-.12*v)+.02*f*v, dobra, -v*h*(1+.04*np.sin(u*9))+.05*np.sin(u*np.pi)*-1*(1-v)], -1); R = rot('z', giro); V = np.float32(P.reshape(-1, 3)@R.T+A(*c)); i = np.arange(n*m).reshape(m, n); k = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); uc, vc = u.ravel()[k].mean(1), v.ravel()[k].mean(1); fica = (vc < np.interp(uc, u[0], barra)+.05*np.sin(uc*70)) & (noise(np.float32(np.stack([uc*w*6, vc*h*6, 0*uc+seed], 1)), 1.3) < 1.15); k = k[fica]; F = np.r_[k[:, [0, 1, 2]], k[:, [0, 2, 3]]]
    cc = np.float32(cor_)*(.62+.30*np.clip(f, -1, 1).ravel()+.25*(np.sin(u.ravel()*170)*np.sin(v.ravel()*170) > 0))[:, None]
    if remendo: x, y = u.ravel(), v.ravel(); a = (np.abs(x-.62) < .17) & (np.abs(y-.34) < .14); cc[a] = VERM_*(.75+.2*np.clip(f.ravel()[a], -1, 1))[:, None]; b = ((np.abs(np.abs(x-.62)-.17) < .02) & (np.abs(y-.34) < .15) | (np.abs(np.abs(y-.34)-.14) < .02) & (np.abs(x-.62) < .18)) & (np.sin((x+y)*90) > 0); cc[b] = srgb('d8c49a')
    p.add(V, F, cc); return p.add(V, F[:, ::-1], cc*.8)
def pata_(p, c, r, k, esc=1.):                       # recorte de pata na lata: brasa por dentro. c = centro da base, r = raio
    for dx, dz, a, b in ((0, -.014, .019, .016), (-.027, .010, .0085, .0115), (-.010, .023, .0085, .012), (.010, .023, .0085, .012), (.027, .010, .0085, .0115)):
        t = np.linspace(0, 2*np.pi, 15)[:-1]; x = (dx+a*np.r_[0, np.cos(t)])*esc; z = (dz+b*np.r_[0, np.sin(t)])*esc; an = x/r; V = np.float32(np.stack([(r+.0016)*np.sin(an), -(r+.0016)*np.cos(an), z], 1)+A(*c)); i = np.arange(14); p.add(V, np.stack([0*i, i+1, (i+1) % 14+1], 1), k, 'luz', N=np.float32(np.stack([np.sin(an), -np.cos(an), 0*an], 1)))
def chama(p, c, k=1.): tr_(p, [(0, 0), (.0085*k, .012*k), (.0105*k, .026*k), (.006*k, .046*k), (.0018*k, .066*k), (0, .074*k)], c, [luz_(.5, .5, .9, .4), fogo*.9, luz_(1, .66, .26), luz_(1, .74, .34), luz_(1, .6, .2), fogo], 12, 'luz'); return p
def lata_vela(p, c, k=1., pata=True):
    r, h = .058*k, .135*k; f = lambda z: mix(FERR*1.3, srgb('8a6a4a'), .5+.5*np.sin(z*70)); R_ = [(0, 0), (r, 0), (r*1.03, .004), (r, .008), (r, h*.33), (r*.985, h*.36), (r, h*.39), (r, h-.006), (r*1.04, h-.002), (r*1.03, h), (r*.94, h-.002), (r*.93, h-.018*k), (0, h-.016*k)]; tr_(p, R_, c, [FERR*.6, FERR, FERR*1.7, FERR, FERR*1.4, FERR*.7, FERR*1.4, FERR*1.1, FERR*2, FERR*2, FERR*.8, CERA*.9, CERA], 30)
    [fio(p, [A(*c)+A(r*np.sin(a), -r*np.cos(a), h-.004), A(*c)+A(r*1.05*np.sin(a), -r*1.05*np.cos(a), h-.02*k*(1+q)), A(*c)+A(r*1.02*np.sin(a), -r*1.02*np.cos(a), h-.035*k*(1+q))], [.006*k, .007*k, .004*k], CERA*.8, 6) for a, q in ((-.9, .3), (-.55, 1.2), (1.1, .6), (2.4, 0))]
    if pata: pata_(p, A(*c)+A(0, 0, h*.47), r, luz_(1, .56, .16, .9), 1.25*k)
    return chama(p, A(*c)+A(0, 0, h-.016*k), k)
def lampiao(p, c):                                   # pendurado; c = onde a alca prende
    c = A(*c); fio(p, [c, c+A(.07, 0, -.10), c+A(.075, 0, -.16)], .005, FERR, 6); fio(p, [c, c+A(-.07, 0, -.10), c+A(-.075, 0, -.16)], .005, FERR, 6); tr_(p, [(0, -.10), (.03, -.10), (.085, -.155), (.08, -.165), (.07, -.165)][::-1], c, FERR*.9, 16); tr_(p, [(.06, -.165), (.066, -.24), (.06, -.33)], c, luz_(1, .60, .22, .42), 16, 'luz'); [fio(p, [c+A(.072*np.cos(a), .072*np.sin(a), -.16), c+A(.072*np.cos(a), .072*np.sin(a), -.335)], .006, FERR*.8, 6) for a in np.arange(4)*np.pi/2+.4]; tr_(p, [(0, -.375), (.075, -.375), (.085, -.345), (.075, -.33), (0, -.33)][::-1], c, FERR, 16); return p
def lanterna(p, c, ang):                             # vermelha, deitada, mata-borrao de fita prateada
    q = Peca(); a = srgb('30343a'); V = srgb('9a1c1c'); tr_(q, [(0, 0), (.021, 0), (.024, .006), (.024, .02), (.021, .022), (.021, .125), (.024, .13), (.034, .165), (.036, .168), (.036, .196), (.032, .198), (.029, .185)], (0, 0, 0), [V*.6, V*.6, a, a, V, V, a, a, a*1.7, a*1.7, a*1.2, a*.5], 22); tr_(q, [(.0296, .187), (0, .187)], (0, 0, 0), luz_(1, .82, .50, .30), 22, 'luz'); tr_(q, [(.0214, .06), (.0222, .06), (.0222, .085), (.0214, .085)], (0, 0, 0), srgb('9a9c9c'), 18); R = rot('z', ang)@rot('x', 90)
    for m, l in q.b.items(): [p.add(V_@R.T+A(*c), F, C, m, u, N@R.T) for V_, F, N, C, u in l]
    return p
def prateleira(p, x0, x1, z, y, g, fundo=.20):        # tabua torta sobre dois tocos, latas vazias e potes. y = parede
    bl(p, ((x0+x1)/2, y-fundo/2, z), (x1-x0, fundo, .032), TABUA*1.15, rot('y', g.normal()*1.2), .008); [bl(p, (x, y-.05, z-.07), (.05, .10, .11), TABUA*.7, rot('x', 28), .008) for x in (x0+.08, x1-.08)]; x = x0+.07
    while x < x1-.05:
        k = g.random(); r = g.uniform(.034, .05); yy = y-fundo*.5+g.uniform(-.02, .02)
        if k < .30: p.prod(int(g.choice([1, 2, 4, 12])), x, yy, z+.017, g.uniform(-40, 40))
        elif k < .75: h = g.uniform(.09, .15); c = [FERR*1.4, srgb('6a6c68'), srgb('4a5560')][int(g.integers(3))]*g.uniform(.7, 1.1); tr_(p, [(0, 0), (r, 0), (r*1.04, .003), (r, .007), (r, h*.5), (r*.97, h*.52), (r, h*.54), (r, h-.006), (r*1.04, h), (r*.95, h), (r*.93, h*.3), (0, h*.3)], (x, yy, z+.016), [c*.6, c, c*1.6, c, c*1.1, c*.7, c*1.1, c, c*1.8, c*1.3, c*.3, c*.15], 18)
        else: h = g.uniform(.10, .14); tr_(p, [(0, 0), (r, 0), (r, h*.75), (r*.7, h*.85), (r*.72, h), (0, h)], (x, yy, z+.016), [srgb('30403a')]*3+[srgb('4a5a50'), FERR*1.6, FERR*1.6], 16)
        x += r*2+g.uniform(.02, .06)
    return p
# ---------------------------------------------------------------- la fora
AZ = np.float32([.016, .046, .125])
def mata(seed=3, van=False):
    """floresta azul de noite, so luz propria: quanto mais longe, mais clara de nevoa. A origem fica na janela; cresce para +Y. van: a do lado da porta, com uma clareira onde a van para"""
    p, g = Peca(), np.random.default_rng(seed); n, m = 90, 40; a, b = np.meshgrid(np.linspace(-1, 1, n), np.linspace(0, 1, m)); x, z = a*11, -1+b*8; y = 8.6-1.8*a*a; f = noise(np.stack([x*.5, 0*x, z*.35], -1).astype(np.float32), 1.); raio = np.clip(np.sin(x*1.5-z*.75+.6*f)+.25, 0, 1)**2*sm(6.5, 1., z); I = np.clip(.05+.50*sm(.2, 3.0, z)*sm(7., 3., z)+.75*raio*sm(-.3, 1.5, z)+.10*f, .02, 2)[..., None]*AZ; i = (np.arange(m-1)[:, None]*n+np.arange(n-1)).ravel(); p.add(np.float32(np.stack([x, y, z], -1).reshape(-1, 3)), np.r_[np.stack([i, i+1, i+n+1], 1), np.stack([i, i+n+1, i+n], 1)], np.clip(I, 0, 1).reshape(-1, 3), 'luz')
    for k in range(70):
        y = 1.1+6.6*(k/70)**.6; x = g.uniform(-1, 1)*(1.6+y*1.0); r = g.uniform(.05, .17)*(1.5 if y < 2.5 else 1.1); galhos = g.uniform(.25, .9, int(g.integers(2, 5))); d = g.normal()*.18; lado = g.choice([-1, 1], 9)
        if van and (np.hypot(x+1.75, y-2.35) < 2.3 or -1.9 < x < -.2 and y < 3): continue
        c = AZ*(.015+.34*(y/7.7)**2.4); q = [(x+d*t+.05*np.sin(t*4+k), y, -1.+7.*t) for t in np.linspace(0, 1, 7)]; V, F = tube(q, [r*(1-.45*t) for t in np.linspace(0, 1, 7)], 7); e = np.clip(-(V[:, 0]-x-d*(V[:, 2]+1)/7)/r, 0, 1)[:, None]; p.add(V, F, np.clip(c*(1+1.6*e), 0, 1), 'luz')            # a lua lambe um lado do tronco
        for t, s in zip(galhos, lado): z = -1+7*t; fio(p, [(x+d*t, y, z), (x+d*t+s*r*3, y-.02, z+r*1.2), (x+d*t+s*r*g.uniform(5, 9), y, z+r*g.uniform(1, 4))], [r*.35, r*.2, r*.05], c*1.1, 5, 'luz')
    if van: p.cx(0, 3.6, -.03, 16, 8.4, .02, srgb('17130f')); [p.cx(x, 2.4+y, -.018, w, .9, .004, srgb('0a0c10')) for x, y, w in ((-.4, -1.2, 1.2), (-2.4, .3, 2.2))]      # barro da clareira, com poca
    for k in range(34): x, y = g.uniform(-3.2, 3.2), g.uniform(.5, 2.4); c = AZ*(.012+.05*(y/2.4)); [fio(p, [(x, y, -.9), (x+np.cos(q)*.10, y, -.35+.2*g.random()), (x+np.cos(q)*.35, y, -.25+.35*g.random())], [.012, .016, .002], c, 4, 'luz') for q in np.linspace(.2, 2.9, 5)]
    return p
def chuva():                                         # contas de TiChuva1 (altura 3,6 m, desvio .22), para usar o mesmo material; so na frente da mata
    g = np.random.default_rng(8); n = 420; V, U, F, C = [], [], [], []
    for i in range(n): s = (i+.5)/n; b = A(g.uniform(-2.6, 2.4)+.22*s, g.uniform(.25, 2.4), 3.6*(1-s)-.6); h = g.uniform(.12, .30); d = A(-.22/3.6*h, 0, h); w = A(.0016, 0, 0); V += [b-w, b+w, b+d+w, b+d-w]; U += [(s, 0), (s, 0), (s, 1), (s, 1)]; F += [(4*i, 4*i+1, 4*i+2), (4*i, 4*i+2, 4*i+3)]; C += [[g.uniform(.4, 1)]*3]*4
    return Peca().add(np.float32(V), np.array(F), np.float32(C), 'rotulo', np.float32(U), np.tile(np.float32([0, -1, 0]), (len(V), 1)))
def arvore():                                        # a casa vista de fora: 9 m de tronco, porta acesa, lampiao no galho e um pano
    p, g = Peca(), np.random.default_rng(5); n, m = 110, 90; a, b = np.meshgrid(np.linspace(0, 2*np.pi, n), np.linspace(0, 1, m)); z = 9*b; q = np.stack([np.cos(a)*1.2, np.sin(a)*1.2, z*.16], -1).astype(np.float32); veio = noise(q, 6.)+.5*noise(q+4, 14.); raiz = np.clip(np.sin(a*5+.8*np.sin(a*2)), 0, 1)*np.exp(-z/.55)*.9; r = 1.0-.22*b+raiz+.05*np.tanh(1.6*veio)+.10*noise(q*A(1, 1, 2)+9, 1.2); V = np.stack([r*np.cos(a), r*np.sin(a), z], -1).reshape(-1, 3).astype(np.float32); i = (np.arange(m-1)[:, None]*n+np.arange(n-1)).ravel(); f = np.stack([i, i+1, i+n+1, i+n], 1); C = V[f].mean(1); f = f[~((buraco((0, .75, .40, .72))(C[:, 0], C[:, 2]) < 0) & (C[:, 1] < 0))]; p.add(V, np.r_[f[:, [0, 1, 2]], f[:, [0, 2, 3]]], mix(CASCA*1.1, CASCA2*.95, np.clip(.4+.4*veio, 0, 1).ravel()))
    e = np.linspace(0, 2*np.pi, 40); w = (np.abs(np.cos(e))**3+np.abs(np.sin(e))**3)**(-1/3); fio(p, [(.42*np.cos(k)*q_, -1.02+.12*abs(np.cos(k)), .75+.74*np.sin(k)*q_) for k, q_ in zip(e, w)], .085, CASCA2, 9); p.cx(0, -.35, .05, 1.1, .02, 1.5, luz_(1, .45, .12, .16), 'luz')
    for x, y, zz, q_ in ((-1, -.55, 3.1, 1), (1, -.2, 4.4, 1.2), (.3, .9, 5.6, 1), (-.8, .4, 6.6, .9)): d = A(x, y, .45)*q_; fio(p, [A(0, 0, zz), A(0, 0, zz)+d*1.2, A(0, 0, zz)+d*2.1+A(0, 0, .3), A(0, 0, zz)+d*3.0+A(0, 0, .2)], [.26, .17, .10, .02], CASCA2*.8, 9)
    lampiao(p, (-1.55, -.88, 3.05)); trapo(p, (.95, -1.0, 2.3), .7, .8, 9); return p
# ---------------------------------------------------------------- os dois comodos
COZ_JAN = [(-.13, 1.18, .50, .56), (1.17, 1.12, .33, .46)]; TOC_JAN = [(-1.10, 1.05, .33, .40), (-.08, 1.52, .42, .25)]
def coz_parede():
    p, g = casca(1.72, -2.35, 1.27, COZ_JAN, seed=1), np.random.default_rng(31); tabuas(p, .41, .82, .02, 1.92, 1.165, g); tabuas(p, -1.40, -.72, .02, .72, 1.165, g); bl(p, (.61, 1.13, 1.94), (.62, .05, .11), TABUA*.8, rot('y', 2), .01)
    [prateleira(p, -1.42, -.72, z, 1.16, g) for z in (.86, 1.30)]; lata_vela(p, (-.86, 1.05, .877), .72); bl(p, (.52, 1.09, .845), (.24, .13, .03), TABUA, rot('y', -2), .006); tr_(p, [(0, 0), (.026, 0), (.024, .05), (.022, .062), (0, .060)], (.40, 1.07, .866), CERA, 14); chama(p, (.40, 1.07, .924), .7)
    for x, z, w, h, s in ((.36, 1.80, .34, .62, 3), (1.45, 1.68, .42, .74, 6), (-.62, 1.84, .26, .48, 11)): trapo(p, (x, 1.12, z), w, h, s)
    trapo(p, (-1.60, .45, 1.75), .7, .9, 14, giro=90); lampiao(p, (.45, .15, 2.20)); fio(p, [(.45, .15, 2.20), (.44, .16, 2.7), (.45, .15, 3.2)], .006, FERR, 5); return p
def piso(X, Y0, Y1, seed):                           # tabuas velhas sobre terra, folha seca nas frestas
    p, g = Peca(), np.random.default_rng(seed); p.cx(0, (Y0+Y1)/2, -.10, 2*X+.3, Y1-Y0+.3, .055, srgb('1c120c')); y = Y0-.05
    while y < Y1+.05:
        h = g.uniform(.13, .20); x = -X-.05
        while x < X+.05: w = min(g.uniform(.7, 1.5), X+.05-x); bl(p, (x+w/2, y+h/2, -.016+g.normal()*.002), (w-.012, h-.012, .032), TABUA*g.uniform(.45, .95), rot('x', g.normal()*.5), .005); x += w
        y += h
    for _ in range(90): a, x, y = g.uniform(0, 360), g.uniform(-X+.15, X-.15), g.uniform(Y0+.1, Y1-.1); c = [srgb('7a4a1c'), srgb('5a3216'), srgb('6a5a24')][int(g.integers(3))]*g.uniform(.5, 1); R = rot('z', a)*g.uniform(.6, 1.1); V = np.float32([(0, -.035, .003), (.018, 0, .010), (0, .035, .004), (-.018, 0, .009)])@R.T+A(x, y, .001); V[:, 2] = np.maximum(V[:, 2], .002); p.add(np.float32(V), [(0, 1, 2), (0, 2, 3)], c)
    return p
def coz_mesa():                                      # tampo 1,10 x .70 a 46 cm, no lugar da antiga: o filme poe as patas, a ervilha e o plano por essas medidas
    p, g = Peca(), np.random.default_rng(4); y = -.35
    for h in (.15, .12, .16, .13, .14): bl(p, (g.uniform(-.01, .01), y+h/2, .441), (1.10+g.uniform(-.03, .01), h-.006, .038), TABUA*g.uniform(.8, 1.2), None, .006); [p.cx(g.uniform(-.5, .5), y+h*g.uniform(.2, .8), .4602, g.uniform(.1, .4), .0025, .0004, TABUA*.4) for _ in range(6)]; y += h
    [bl(p, (0, y, .40), (1.0, .05, .05), TABUA*.6, None, .008) for y in (-.27, .27)]; [fio(p, [(x*.86, y*.85, .41), (x*.92+.015, y*.95, .22), (x, y, 0)], [.036, .030, .040], CASCA2*.9, 8) for x in (-.47, .47) for y in (-.27, .27)]
    lata_vela(p, (-.37, -.23, .46), 1.0); lanterna(p, (.505, -.05, .497), -14); folha(p, 'mapa', (.245, -.225, .4635), .30, .21, rot('z', -9)@rot('x', -90), .0014, .014, 5)
    tr_(p, [(0, .001), (.070, .001), (.096, .005), (.104, .009), (.102, .011), (.072, .0055), (0, .0055)], (-.04, -.02, .460), [srgb('b0aa98')*.6]*3+[srgb('d8d2c0'), srgb('d8d2c0'), srgb('c8c2b0'), srgb('c8c2b0')], 36); [bl(p, (-.04+g.normal()*.045, -.02+g.normal()*.045, .4675), (g.uniform(.002, .005),)*3, srgb('8a5a2a'), None, .0008) for _ in range(16)]       # o prato da ervilha: fundo a 46,6 cm
    fio(p, [(.13, -.31, .466), (.27, -.345, .466)], .0042, srgb('c8901c'), 7); fio(p, [(.27, -.345, .466), (.282, -.348, .466)], [.004, .0008], srgb('e0c090'), 7); fio(p, [(.13, -.31, .466), (.118, -.307, .466)], .0044, srgb('c05a5a'), 7); trapo(p, (-.50, .06, .463), .34, .10, 21, VERM_*.8, False, 90); return p
def coz_foto(): p = Peca(); folha(p, 'foto', (0, -.012, 0), .39, .303, rot('y', -4), .006, .008, 2); [tr_(p, [(.010, 0), (.008, .006), (0, .008)], (x, -.024, z), FERR*1.4, 10, R=rot('x', 90)) for x, z in ((-.165, .14), (.175, .117))]; return trapo(p, (.235, .012, .28), .13, .50, 17)      # origem no meio da foto, colada na tabua
def toca_parede_(): 
    p, g = casca(1.74, -2.72, 1.27, TOC_JAN, (0, .86, .72, .98), NICHO, seed=2), np.random.default_rng(32); tabuas(p, -.78, .34, .02, 1.16, 1.20, g); tabuas(p, 1.14, 1.42, .02, 1.7, 1.17, g); prateleira(p, .50, 1.20, 1.36, 1.17, g); lata_vela(p, (1.06, 1.06, 1.377), .72)
    for x, z, w, h, s in ((-1.36, 1.62, .34, .62, 3), (.40, 1.92, .30, .60, 6), (-.62, 1.96, .24, .40, 11)): trapo(p, (x, 1.12, z), w, h, s)
    trapo(p, (-1.62, -.6, 1.80), .7, .9, 14, giro=90); trapo(p, (1.62, .2, 1.75), .6, .7, 15, giro=90); lampiao(p, (0, .15, 2.15)); fio(p, [(0, .15, 2.15), (.01, .16, 2.7), (0, .15, 3.2)], .006, FERR, 5); lampiao(p, (.98, -2.45, 1.72)); return p
def toca_coisas():                                   # em cima dos dois caixotes: a vela e o plano de um lado, a lanterna do outro. Origem no chao, no meio da sala
    p = Peca(); lata_vela(p, (-1.44, .10, .262), .9); folha(p, 'mapa', (-1.33, -.06, .2665), .26, .18, rot('z', 78)@rot('x', -90), .002, .014, 5); lanterna(p, (1.42, .20, .288), -20); return p
def pecas():
    global _p
    try: return _p
    except NameError: _p = dict(OcoCozParede=coz_parede(), OcoCozChao=piso(1.75, -2.4, 1.3, 3), OcoMesa=coz_mesa(), OcoFoto=coz_foto(), OcoTocaParede=toca_parede_(), OcoTocaChao=piso(1.78, -2.8, 1.3, 7), OcoCoisas=toca_coisas(), OcoMata=mata(), OcoMataVan=mata(5, True), OcoChuva=chuva(), OcoArvore=arvore()); return _p
def van_parada(pc, X, Y, Z, g):                      # fechada, com as quatro rodas
    import van as VA; c, s = np.cos(np.radians(g)), np.sin(np.radians(g)); f = lambda n, q, v=0: pc(n, round(X+100*(q[0]*c+q[1]*s), 1), round(Y+100*(q[0]*s-q[1]*c), 1), round(Z+100*q[2], 1), g+v); O = (0, 0, 0)
    return [f('VanCasco', O), f('VanVidros', O), f('VanPortaE', VA.DOBR[0]), f('VanPortaD', VA.DOBR[1]), f('VanMala', VA.MALA_O)]+[f('VanRoda', (k*VA.RODA_X, y, VA.RODA_R), 0 if k > 0 else 180) for k in (1, -1) for y in VA.RODA_Y]
# ---------------------------------------------------------------- montagem, em cm do mundo relativos ao lugar
def montagem():
    arq = RAIZ/'Content/Python/cenarios.json'; t = arq.read_text(encoding='utf-8'); m = json.loads(t); pc = lambda n, x, y, z=0, g=0, e=None: dict(peca='SM_'+n, pos=[float(x), float(y), float(z)], yaw=g, **(dict(etiqueta=e) if e else {})); lz = lambda n, x, y, z, r, c, f: dict(nome=n, pos=[float(x), float(y), float(z)], raio=float(r), cor=list(c), forca_relativa=f); vela, lua = (1, .50, .16), (.24, .46, 1)
    m['Cozinha']['pecas'] = [p for p in m['Cozinha']['pecas'] if p['peca'] in ('SM_Banquinho', 'SM_Geladeira', 'SM_GeladeiraPorta', 'SM_Ervilha', 'SM_Moeda', 'SM_Calculadora')]+[pc('OcoCozChao', 0, 0), pc('OcoCozParede', 0, 0), pc('OcoMesa', 45, -15), pc('OcoFoto', 60, -114.5, 104), pc('OcoMata', 30, -135), pc('OcoChuva', 30, -135)]
    m['Cozinha']['luzes'] = [lz('Vela', 8, 8, 72, 3, vela, 1.5), lz('Lampada', 45, 10, 178, 6, (1, .60, .26), 1.5), lz('VelaPrateleira', -86, -98, 108, 3, vela, .35), lz('VelaFoto', 38, -88, 95, 3, (1, .74, .48), .14), lz('Janela', -13, -150, 135, 15, lua, 2.6), lz('Janela2', 117, -150, 130, 15, lua, 2.2), lz('PreenchimentoCamera', -40, 165, 150, 30, (1, .66, .40), .9)]
    sai = {'SM_TocaChao', 'SM_TocaParede', 'SM_TocaVaral'}; m['Toca']['pecas'] = [p for p in m['Toca']['pecas'] if p['peca'] not in sai and not p['peca'].startswith(('SM_Oco', 'SM_Van'))]+[pc('OcoTocaChao', 0, 0), pc('OcoTocaParede', 0, 0), pc('OcoCoisas', 0, 0), pc('OcoMata', 0, -135), pc('OcoChuva', 0, -135), pc('OcoMataVan', 0, 285, -5, 180), pc('OcoChuva', 10, 550, 0)]+van_parada(pc, 175, 520, -4, 62)
    m['Toca']['luzes'] = [lz('Vela', -4.5, 3, 44, 3, vela, .8), lz('Lampiao', 0, -15, 172, 6, (1, .60, .26), 1.1), lz('VelaPlano', -144, -10, 46, 3, vela, .5), lz('VelaPrateleira', 106, -96, 158, 3, vela, .4), lz('Brasa', 95, -53, 14, 6, (1, .25, .06), .5), lz('Janela', -110, -150, 125, 15, lua, 2.2), lz('Janela2', -8, -150, 160, 15, lua, 1.4), lz('LampiaoPorta', 98, 262, 148, 5, (1, .60, .26), 1.0), lz('LuaVan', 60, 420, 260, 20, lua, 3.0), lz('PreenchimentoCamera', -90, 200, 155, 30, (1, .66, .40), .7)]
    m['Rua']['pecas'] = [p for p in m['Rua']['pecas'] if p['peca'] != 'SM_OcoArvore']+[pc('OcoArvore', 800, 1050, 10, 60, 'RuaAnda')]      # o filme gira a rua a 9 m/s desde o zero: com y = 1050 a arvore passa atras da van no corte de 102,56 s
    arq.write_text(json.dumps(m, ensure_ascii=False, separators=(',', ':'))+t[len(t.rstrip()):], encoding='utf-8'); print('cenarios.json: Cozinha %d pecas, Toca %d, Rua %d' % tuple(len(m[k]['pecas']) for k in ('Cozinha', 'Toca', 'Rua')))
def cortes():
    t = (RAIZ/'Source/DeuBicho/Public/Rules/V4.h').read_text(); n = r'(-?[\d.]+)f?'; v3 = r'\{%s,%s,%s\}' % (n, n, n); return [tuple(map(float, q)) for q in re.findall(r'\{%s,%s,EPlace::Kitchen,%s,%s,%s,%s,%s,%s' % (n, n, v3, v3, v3, v3, n, n), t)]
def pontos_coz():
    m = json.loads((RAIZ/'Content/Python/cenarios.json').read_text(encoding='utf-8'))['Cozinha']; d = pecas(); o = {}
    for p in m['pecas']:
        n = p['peca'][3:]
        if n in d and n not in ('OcoMata', 'OcoChuva'): o[n] = np.concatenate([V[F].mean(1)@rot('z', -p['yaw']).T for l in d[n].b.values() for V, F, *_ in l])*A(100, -100, 100)+A(*p['pos'])
    return o
def confere():
    P = pontos_coz(); c = cortes(); assert len(c) > 35, len(c); pior = (1e9,)
    for q in c:
        for k in np.linspace(0, 1, 7):
            e = A(*q[2:5])*(1-k)+A(*q[5:8])*k; a = A(*q[8:11])*(1-k)+A(*q[11:14])*k; d = a-e; r = float(ln(d)); d = d/r
            for n, V in P.items():
                w = V-e; f = w@d; lado = ln(w-f[:, None]*d); perto = float(ln(w).min()); pior = min(pior, (perto, n, q[0])); assert perto > 9, ('camera dentro de', n, 'aos %.1f s' % q[0], perto)
                if n != 'OcoFoto': tapa = (lado < 4) & (f > 0) & (f < r-26); assert not tapa.any(), ('vista tapada por', n, 'aos %.1f s' % q[0], V[tapa][0].round(0))
    V = P['OcoMesa']; print('%d cortes da V4 no oco: camera nunca a menos de %.0f cm de uma peca (%s, %.1f s), vista livre' % (len(c), *pior)); assert abs(np.percentile(V[(abs(V[:, 0]-45) < 40)&(V[:, 2] < 46.3)][:, 2], 99.5)-46) < .5
def previa(saida, larg, alt, spp, modo):
    import titulo as T, atuacao as AT, fiscal_clipes as FC; M_ = '/mnt/user-data/outputs/DeuBicho/Modelos/'; m = json.loads((RAIZ/'Content/Python/cenarios.json').read_text(encoding='utf-8')); lugar = 'Toca' if modo == 'toca' else 'Cozinha'; import toca as TO, cozinha as CO, van as VA; d = dict(pecas()); velhas = TO.pecas() if lugar == 'Toca' else dict(Banquinho=CO.banquinho())
    if lugar == 'Toca': velhas.update(VanCasco=VA.casco(), VanVidros=VA.vidros(), VanPortaE=VA.porta(0), VanPortaD=VA.porta(1), VanMala=VA.mala(), VanRoda=VA.roda())
   
    fg = figuras(); at = np.concatenate([cv2.resize(atlas(), (2048, 2048), interpolation=cv2.INTER_AREA), cv2.resize(fg, (2048, 2048))], 1); Cena.tex = np.ascontiguousarray(at); c = Cena(); im = []
    for p in m[lugar]['pecas']:
        n = p['peca'][3:]; q = d.get(n) or velhas.get(n)
        if q is None: continue
        for k, l in q.b.items():
            for V, F, N, C, u in l: R = rot('z', -p['yaw']); ch = 'Chuva' in n; c.add(n, V@R.T+A(p['pos'][0]/100, -p['pos'][1]/100, p['pos'][2]/100), F, np.asarray(C)*(np.float32([.03, .05, .09]) if ch else 4.5 if k == 'luz' else 1), 'luz' if k == 'luz' or ch else 'papel' if u is not None else 'pele', N@R.T, None if u is None or ch or (n not in d and k == 'placa') else u*np.float32([.5, 1])+np.float32([.5*(k == 'placa'), 0]))
    if lugar == 'Cozinha':
        import guaxinim_vivo as GV
        _, mt = T.boneco(M_+'Guaxinim.glb', 'Parado', 0)
        for a, (x, y, g) in zip(('Guaxinim', 'Chonky', 'Sneaky', 'Sparky'), ((18, -78, 84), (-36, -40, 30), (80, -76, 100), (132, -34, 146))):
            FC.B = {n: None for n in mt}; o = FC.corpo_glb(M_+a+'.glb'); W_ = np.stack([mt[n] for n in FC.B]).astype(np.float32); R = rot('z', 90-g)*np.float32(dict(Sparky=.75).get(a, .85))
            for V, N, C, F, W, mm in o: V, N = AT.posar(V, N, W, W_); c.add('b', V@R.T+A(x/100, -y/100, 0), F, C, mm if mm in MATS and mm != 'pelo' else 'pele', N@rot('z', 90-g).T)
    lz = [(l['pos'][0]/100, -l['pos'][1]/100, l['pos'][2]/100, l['raio']/100, *(np.float32(l['cor'])*l['forca_relativa'])) for l in m[lugar]['luzes']]; c.h = []; w = lambda v: A(v[0]/100, -v[1]/100, v[2]/100)
    if lugar == 'Toca': cams = [(w((30, 200, 70)), w((-10, -60, 62)), 80), (w((-60, 90, 70)), w((60, 330, 84)), 80)]
    else: cs = cortes(); cams = [(lambda q: (w(q[5:8]), w(q[11:14]), q[15]))(min(cs, key=lambda q: abs(q[0]-float(t)))) for t in modo.split(',')]
    for e, a, f in cams: im.append(tone(render(c, larg, alt, spp, e, a, 2*np.degrees(np.arctan(np.tan(np.radians(f)/2)*alt/larg)), lz, sky=(.001, .003, .008, .002, .003, .006), fog=.02, depth=3), 1.6))
    im += [im[0]*0]*(len(im) % 2); cv2.imwrite(saida, np.vstack([np.hstack(im[k:k+2]) for k in range(0, len(im), 2)])[..., ::-1])
if __name__ == '__main__':
    a = sys.argv
    if a[1] == 'foto': recorta_foto()
    elif a[1] == 'montagem': montagem()
    elif a[1] == 'confere': confere()
    elif a[1] == 'previa': previa(a[2], *map(int, a[3:6]), a[6])
    else:                                            # mesma regra de Art/mercado: sem textura no GLB, figura num PNG com o conteudo no nome, para a Unreal nao ficar com a velha
        L.placas = lambda: np.zeros((8, 8, 3), np.uint8); d = pecas(); at_ = L.atlas; L.atlas = L.placas; glb(d, a[1]); L.atlas = at_; f = figuras(); cv2.imwrite(str(Path(a[1]).resolve().parent/('OcoFiguras_%08x.png' % zlib.crc32(f.tobytes()))), f[..., ::-1]); print([(n, sum(len(x[1]) for l in p.b.values() for x in l)) for n, p in d.items()])
