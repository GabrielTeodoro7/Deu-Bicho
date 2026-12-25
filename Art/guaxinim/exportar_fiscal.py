"""GLB do Fiscal com esqueleto e todos os clipes, os do jogo e os do menu.  python3 exportar_fiscal.py saida.glb 1"""
from animar import *
import json, struct
def quat(R):
    from scipy.spatial.transform import Rotation
    return Rotation.from_matrix(R).as_quat()
def pele(saida, nome, c, W, B, clipes):
    """grava malha com pele; clipes = [(nome, fps, [(pose, raiz) por quadro], 'STEP' ou 'LINEAR')]"""
    nm = list(B); b = bytearray(); bv = []; ac = []
    X = np.array([(1, 0, 0), (0, 0, 1), (0, -1, 0)], np.float32); y = lambda v: (np.asarray(v, np.float32)@X.T).astype('<f4')
    def put(a, tipo, ct, alvo=None, **k):
        while len(b) % 4: b.append(0)
        bv.append(dict(buffer=0, byteOffset=len(b), byteLength=a.nbytes, **(dict(target=alvo) if alvo else {}))); b.extend(a.tobytes()); ac.append(dict(bufferView=len(bv)-1, componentType=ct, count=a.size if tipo == 'SCALAR' else len(a), type=tipo, **k)); return len(ac)-1
    nd = []; piv = {n: y(B[n][1]) for n in nm}
    for n in nm: pai = B[n][0]; nd.append(dict(name=n, translation=(piv[n]-(piv[pai] if pai else 0)).tolist(), **(dict(children=[nm.index(k) for k in nm if B[k][0] == n]) if any(B[k][0] == n for k in nm) else {})))
    ib = np.tile(np.eye(4, dtype='<f4'), (len(nm), 1, 1)); ib[:, 3, :3] = -np.stack([piv[n] for n in nm]); skin = dict(name='SKEL_'+nome, joints=list(range(len(nm))), skeleton=0, inverseBindMatrices=put(ib.reshape(-1, 16), 'MAT4', 5126)); mats = []; im = {}; prim = []
    for (_, V, F, Nn, C, m), w in zip(c.p, W):
        if m not in im: ro, f0, me, em, _ = MATS[m]; im[m] = len(mats); mats.append(dict(name='M_'+nome+'_'+m, pbrMetallicRoughness=dict(metallicFactor=me, roughnessFactor=ro), **(dict(emissiveFactor=[.35, .3, .22]) if em else {})))
        o = np.argsort(-w, 1)[:, :4]; p = np.take_along_axis(w, o, 1); p = (p/p.sum(1, keepdims=True)).astype('<f4'); P = y(V); C = np.c_[np.clip(C, 0, 1), np.ones(len(C))]
        prim.append(dict(attributes=dict(POSITION=put(P, 'VEC3', 5126, 34962, min=P.min(0).tolist(), max=P.max(0).tolist()), NORMAL=put(y(un(Nn)), 'VEC3', 5126, 34962), COLOR_0=put((C*65535).astype('<u2'), 'VEC4', 5123, 34962, normalized=True), JOINTS_0=put(o.astype('<u2'), 'VEC4', 5123, 34962), WEIGHTS_0=put(p, 'VEC4', 5126, 34962)), indices=put(F.astype('<u4').ravel(), 'SCALAR', 5125, 34963), material=im[m]))
    nd.append(dict(name='SK_'+nome, mesh=0, skin=0)); anims = []
    for clipe, fps, ps, modo in clipes:
        tt = (np.arange(len(ps))/fps).astype('<f4'); ti = put(tt, 'SCALAR', 5126, min=[0.], max=[float(tt[-1])]); sam = []; ch = []
        for i, n in enumerate(nm):
            R = np.stack([X@np.asarray(p.get(n, (np.eye(3), 0))[0], np.float64)@X.T for p, _ in ps]); Q_ = quat(R)
            for k in range(1, len(ps)): Q_[k] *= 1 if Q_[k]@Q_[k-1] >= 0 else -1
            d = np.stack([y(A(*p.get(n, (0, (0, 0, 0)))[1])) for p, _ in ps]); d = d+(np.stack([y(A(*z)) for _, z in ps]) if n == 'raiz' else 0)
            if np.abs(np.abs(Q_[:, 3])-1).max() < 1e-7 and np.abs(d).max() < 1e-7: continue   # osso que nao se mexe nao ganha trilha: a trilha levaria o tamanho deste corpo para os outros tres
            for arr, tipo, cam in ((Q_.astype('<f4'), 'VEC4', 'rotation'), ((d+np.float32(nd[i]['translation'])).astype('<f4'), 'VEC3', 'translation')):
                if modo == 'STEP' and np.ptp(arr, 0).max() < 1e-7: continue
                sam.append(dict(input=ti, output=put(arr, tipo, 5126), interpolation=modo)); ch.append(dict(sampler=len(sam)-1, target=dict(node=i, path=cam)))
        for n in {k for p, _ in ps for k in p.get('_esc', {})}:   # escala uniforme opcional por osso: pose['_esc'] = {osso: k}
            k = np.array([p.get('_esc', {}).get(n, 1.) for p, _ in ps]); sam.append(dict(input=ti, output=put(np.repeat(k[:, None], 3, 1).astype('<f4'), 'VEC3', 5126), interpolation=modo)); ch.append(dict(sampler=len(sam)-1, target=dict(node=nm.index(n), path='scale')))
        anims.append(dict(name=clipe, channels=ch, samplers=sam))
    while len(b) % 4: b.append(0)
    j = json.dumps(dict(asset=dict(version='2.0', generator='DEU BICHO! Gabriel Teodoro / GATEON Games'), scene=0, scenes=[dict(nodes=[0, len(nd)-1])], nodes=nd, meshes=[dict(name='SK_'+nome, primitives=prim)], skins=[skin], animations=anims, materials=mats, accessors=ac, bufferViews=bv, buffers=[dict(byteLength=len(b))])).encode(); j += b' '*(-len(j) % 4)
    open(saida, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28+len(j)+len(b))+struct.pack('<II', len(j), 0x4E4F534A)+j+struct.pack('<II', len(b), 0x004E4942)+bytes(b)); print(saida, 'ossos', len(nm), 'tris', sum(len(p[2]) for p in c.p), 'clipes', [a['name'] for a in anims])
if __name__ == '__main__':
    from golpe import bote, debrucar, agarrar
    import fiscal_clipes as FC
    E.Q = float(sys.argv[2]); c = fiscal(np.random.default_rng(2)); B = ossos(); laco = lambda f, n, *a: [f(k % n, n, *a) for k in range(n+1)]
    L = [('Susto', FPS, [pose(f) for f in range(N)], 'STEP'), ('Andar', 24, laco(passo, 26, False), 'LINEAR'), ('Correr', 24, laco(passo, 13, True), 'LINEAR'), ('Procurar', 24, laco(procurar, 60), 'LINEAR'), ('Perceber', 30, [perceber(f) for f in range(31)], 'LINEAR'), ('Bote', 30, bote(), 'LINEAR'), ('Debrucar', 24, [(debrucar(k % 96), (0, 0, 0)) for k in range(97)], 'LINEAR'), ('Agarrar', 30, agarrar(), 'LINEAR'), ('Quadrupede', 24, laco(quadrupede, 12), 'LINEAR'), ('Espiar', 24, laco(espiar, 96), 'LINEAR'), ('Arrastar', 24, [arrastar()]*2, 'LINEAR'), ('Tropecar', 30, [tropecar(f) for f in range(61)], 'LINEAR')]+[(n, q, f(), 'LINEAR') for n, q, f in FC.CLIPES]
    pele(sys.argv[1], 'Fiscal', c, pesos(c, B), B, [(n, q, FC.pronto(n, q, p), m) for n, q, p, m in L])
