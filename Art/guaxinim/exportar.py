"""Exporta o guaxinim em GLB (malhas por peca, cor por vertice, UV por projecao, pelo em mechas de geometria).
python3 exportar.py saida.glb qualidade fracao_do_pelo [pose]      LOD: rode com qualidade 1.5 / 3 / 5."""
from guaxinim import *
import guaxinim as G, escultura as E, sys, json, struct
def mechas(H, seg, frac, rng):                      # fios (concatenados por segmento) -> fita afinada de 2*seg-1 triangulos
    n = len(H)//seg; i = np.sort(rng.choice(n, int(n*frac), replace=False)); S = [H[k*n+i] for k in range(seg)]; P = np.stack([s[:, :3] for s in S]+[S[-1][:, 3:6]]); C = np.stack([s[:, 8:11] for s in S]+[S[-1][:, 8:11]])
    d = un(P[-1]-P[0]); side = un(np.cross(d, rng.normal(size=d.shape))); W = .55*H[0, 6]/np.sqrt(frac)*1.6; m = len(i); V = []; K = []
    for k in range(seg): w = W*(1-(k/seg)**2*.8); V += [P[k]-side*w, P[k]+side*w]; K += [C[k], C[k]]
    V.append(P[-1]); K.append(C[-1]); F = []; a = np.arange(m)
    for k in range(seg-1): F += [np.stack([2*k*m+a, (2*k+1)*m+a, (2*k+3)*m+a], 1), np.stack([2*k*m+a, (2*k+3)*m+a, (2*k+2)*m+a], 1)]
    k = seg-1; F.append(np.stack([2*k*m+a, (2*k+1)*m+a, 2*seg*m+a], 1)); N = np.tile(un(np.cross(side, d)), (2*seg+1, 1)); return np.concatenate(V), np.concatenate(F), N, np.concatenate(K)
def glb(pecas, saida, png=None):
    pecas = [q if len(q) == 7 else (*q, None) for q in pecas]
    b = bytearray(); bv = []; ac = []; me = []; nd = []; mats = []; idx = {}
    def put(a, alvo, tipo, ct, **k):
        while len(b) % 4: b.append(0)
        r = a.tobytes(); bv.append(dict(buffer=0, byteOffset=len(b), byteLength=len(r), target=alvo)); b.extend(r); ac.append(dict(bufferView=len(bv)-1, componentType=ct, count=a.size if tipo == 'SCALAR' else len(a), type=tipo, **k)); return len(ac)-1
    for nome, V, F, N, C, m, uv in pecas:
        y = lambda v: np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1).astype('<f4'); P = y(V); Nn = y(un(N)); ax = np.abs(N).argmax(1); U = np.where((ax == 0)[:, None], V[:, 1:], np.where((ax == 1)[:, None], V[:, [0, 2]], V[:, :2])).astype('<f4') if uv is None else uv.astype('<f4'); mat = m; m = m+('_rotulo' if uv is not None else '')
        if m not in idx: ro, f0, me_, em, _ = MATS[mat]; idx[m] = len(mats); mats.append(dict(name='M_'+m, doubleSided=m == 'pelo', pbrMetallicRoughness=dict(baseColorFactor=[1, 1, 1, 1], **(dict(baseColorTexture=dict(index=0)) if uv is not None else {}), metallicFactor=me_, roughnessFactor=ro), **(dict(emissiveFactor=[1, .8, .5]) if em else {})))
        col = np.c_[np.clip(C, 0, 1), np.ones(len(C))]; at = dict(POSITION=put(P, 34962, 'VEC3', 5126, min=P.min(0).tolist(), max=P.max(0).tolist()), NORMAL=put(Nn, 34962, 'VEC3', 5126), TEXCOORD_0=put(U, 34962, 'VEC2', 5126), COLOR_0=put((col*65535).astype('<u2'), 34962, 'VEC4', 5123, normalized=True))
        me.append(dict(name='SM_'+nome, primitives=[dict(attributes=at, indices=put(F.astype('<u4').ravel(), 34963, 'SCALAR', 5125), material=idx[m])])); nd.append(dict(name='SM_'+nome, mesh=len(me)-1))
    n = len(nd); nd.append(dict(name=Path(saida).stem, children=list(range(n)))); 
    while len(b) % 4: b.append(0)
    ex = {}
    if png: bv.append(dict(buffer=0, byteOffset=len(b), byteLength=len(png))); b.extend(png); ex = dict(images=[dict(bufferView=len(bv)-1, mimeType='image/png')], samplers=[{}], textures=[dict(source=0, sampler=0)])
    while len(b) % 4: b.append(0)
    j = json.dumps(dict(**ex, asset=dict(version='2.0', generator='DEU BICHO! Gabriel Teodoro / GATEON Games'), scene=0, scenes=[dict(nodes=[n])], nodes=nd, meshes=me, materials=mats, accessors=ac, bufferViews=bv, buffers=[dict(byteLength=len(b))])).encode(); j += b' '*(-len(j) % 4)
    open(saida, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28+len(j)+len(b))+struct.pack('<II', len(j), 0x4E4F534A)+j+struct.pack('<II', len(b), 0x004E4942)+bytes(b))
if __name__ == '__main__':
    E.Q = float(sys.argv[2]); frac = float(sys.argv[3]); rng = np.random.default_rng(1)
    if 'pose' in sys.argv: G.POSE[:] = [(rot('z', -24)@rot('x', -92)).astype(np.float32), (rot('z', 4)@rot('x', -82)).astype(np.float32)]
    c = guaxinim(rng, .5); MATS['pelo'] = (.65, .04, 0, 0, 0); p = [(n+'_%02d' % i, V, F, N, C, m) for i, (n, V, F, N, C, m) in enumerate(c.p)]
    if frac > 0:
        for nome, H, seg, k in zip(('PeloCabeca', 'PeloCorpo', 'PeloMaos', 'PeloRabo'), c.h, (4, 4, 2, 5), (1, 1, .5, 1)): p.append((nome, *mechas(H, seg, frac*k, rng), 'pelo'))
        B = c.h[-1]; p.append(('Bigodes', *join([tube([b[:3], b[3:6]], b[6]*1.3, 4) for b in B]), None, None, 'pelo')); n, V, F, _, _, m = p[-1]; p[-1] = (n, V, F, normals(V, F), np.broadcast_to(srgb('d8d0c8'), V.shape), m)
    glb(p, sys.argv[1]); print(sys.argv[1], 'pecas', len(p), 'triangulos', sum(len(x[2]) for x in p))
