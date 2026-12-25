#!/usr/bin/env python3
"""Modelos/*.glb -> Source/DeuBicho/Public/Rules/Bodies.h: o corpo de cada um, medido da malha.   python3 Tools/corpo_tabela.py <pasta Modelos>
Trocou o modelo, rode de novo."""
import json, pathlib, struct, sys
import numpy as np
R = pathlib.Path(__file__).resolve().parent.parent
QUEM = ('Guaxinim', 'Chonky', 'Sneaky', 'Sparky'); L, A = 10, 16
def abre(p):
    b = p.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+n]); bin_ = b[28+n:]
    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = {5126: 'f4', 5123: 'u2', 5125: 'u4', 5121: 'u1'}[a['componentType']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]
        return np.frombuffer(bin_, '<'+t, a['count']*k, v.get('byteOffset', 0)+a.get('byteOffset', 0)).reshape(-1, k)
    return j, acc
def malha(p):
    j, acc = abre(p); s = j['skins'][0]; nomes = [j['nodes'][x]['name'] for x in s['joints']]
    M = np.linalg.inv(acc(s['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)); osso = {n: m[[0, 2, 1], 3]*100 for n, m in zip(nomes, M)}
    P, D = [], []
    for m in j['meshes']:
        for q in m['primitives']:
            a = q['attributes']
            if 'JOINTS_0' not in a: continue
            P.append(acc(a['POSITION'])[:, [0, 2, 1]]*100); w = acc(a['WEIGHTS_0']); D.append(acc(a['JOINTS_0'])[np.arange(len(w)), w.argmax(1)])
    P, D = np.vstack(P), np.hstack(D); ok = np.abs(P).max(1) < 160
    return osso, P[ok], np.array(nomes)[D[ok]]
def aneis(linha, volta, r):                          # raio por linha e angulo; casa vazia herda das vizinhas
    T = np.full((L, A), np.nan)
    for i in range(L):
        for k in range(A):
            d = np.abs((volta/(2*np.pi)*A-k+A/2) % A-A/2); s = r[(np.abs(linha-i) < .75) & (d < .75)]
            if len(s) > 2: T[i, k] = np.percentile(s, 92)
    while np.isnan(T).any():
        q = np.stack([np.roll(T, 1, 1), np.roll(T, -1, 1), np.vstack([T[1:], T[-1:]]), np.vstack([T[:1], T[:-1]])]); m = np.isnan(T); c = (~np.isnan(q)).sum(0); T = np.where(m & (c > 0), np.nansum(q, 0)/np.maximum(c, 1), T)
    return T
def raio(P, a, b): t = np.clip((P-a)@(b-a)/((b-a)@(b-a)), 0, 1)[:, None]; return float(np.percentile(np.linalg.norm(P-(a+t*(b-a)), axis=1), 65))
def corpo(p):
    o, P, D = malha(p); t = P[np.isin(D, ['quadril', 'coluna', 'peito', 'mochila', 'cordaoE', 'cordaoE2', 'cordaoD', 'cordaoD2'])]; meio = o['quadril'][2]; topo = o['bracoE'][2]+2; t = t[(t[:, 2] > meio-10) & (t[:, 2] < topo) & (np.abs(t[:, 1]) < 45) & (np.abs(t[:, 0]) < o['bracoE'][0]+5)]     # a cava da manga nao e barriga
    lo, hi = float(t[:, 2].min()), topo; c = np.array([0, (np.percentile(t[:, 1], 5)+np.percentile(t[:, 1], 95))/2]); d = t[:, :2]-c
    tr = aneis((t[:, 2]-lo)/(hi-lo)*(L-1), np.arctan2(d[:, 1], d[:, 0]), np.hypot(*d.T))
    h = P[np.isin(D, ['cabeca', 'queixo', 'cantoE', 'cantoD', 'olhoE', 'olhoD', 'palpE', 'palpD', 'sobrE', 'sobrD', 'oculos', 'bone'])]; m = (np.percentile(h, 4, 0)+np.percentile(h, 96, 0))/2; m[0] = 0; q = h-m; r = np.linalg.norm(q, axis=1)
    cr = aneis((np.arcsin(np.clip(q[:, 2]/r, -1, 1))/np.pi+.5)*(L-1), np.arctan2(q[:, 1], q[:, 0]), r)
    s = lambda n: P[D == n]; mao = s('maoE'); u = (o['maoE']-o['antebracoE']); u = u/np.linalg.norm(u); ponta = mao[(mao@u) > np.percentile(mao@u, 92)].mean(0); fino = (mao-o['maoE'])@np.linalg.svd(mao-mao.mean(0), full_matrices=False)[2][2]
    return dict(c=c, lo=lo, hi=hi, tr=tr, m=m, cr=cr, raios=[raio(s('coxaE'), o['coxaE'], o['canelaE']), raio(s('canelaE'), o['canelaE'], o['peE']), min(4.2, raio(s('bracoE'), o['bracoE'], o['antebracoE'])), min(3., raio(s('antebracoE'), o['antebracoE'], o['maoE'])), min(2.4, float(np.percentile(fino, 95)-np.percentile(fino, 5))/2)], ponta=ponta)
n = lambda x: '%.1ff' % x
linha = lambda v: '{'+','.join(map(n, v))+'}'
if __name__ == '__main__':
    pasta = pathlib.Path(sys.argv[1]); sai = ['#pragma once', '#include "Rules/Limbs.h"', '// Written by Tools/corpo_tabela.py out of the models. Do not edit.', 'namespace deubicho { namespace Limbs {', 'inline constexpr const char* Names[]={%s};' % ','.join('"%s"' % q for q in QUEM), 'inline constexpr FBody Bodies[]={']
    for q in QUEM:
        c = corpo(pasta/(q+'.glb')); print(q, 'tronco', c['tr'].min().round(1), c['tr'].max().round(1), 'cabeca', c['cr'].min().round(1), c['cr'].max().round(1), 'raios', np.round(c['raios'], 1), 'ponta', c['ponta'].round(1))
        sai += ['  {%s,%s,%s,%s,' % (n(c['c'][0]), n(c['c'][1]), n(c['lo']), n(c['hi'])), '   {'+',\n    '.join(map(linha, c['tr']))+'},', '   '+linha(c['m'])+',', '   {'+',\n    '.join(map(linha, c['cr']))+'},', '   '+','.join(map(n, c['raios']))+','+linha(c['ponta'])+'},']
    (R/'Source/DeuBicho/Public/Rules/Bodies.h').write_text('\n'.join(sai+['};', '} }', '']))
