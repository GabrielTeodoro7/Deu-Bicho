#!/usr/bin/env python3
"""Art/guaxinim/prova_*.json -> Source/DeuBicho/Public/Rules/Prova.h.   python3 Tools/prova_tabela.py [--confere]
O JSON guarda as chaves da atuacao; os 240 quadros saem daqui. Mexeu no JSON, rode de novo."""
import json, math, pathlib, sys
R = pathlib.Path(__file__).resolve().parent.parent
QUEM = ('Bandit', 'Chonky', 'Sneaky', 'Sparky'); FPS, N = 24, 240
CHAVES = 'palpE palpD sobrE_cm sobrD_cm sobrE_gira sobrD_gira orelhaE orelhaD cantoE_cm cantoD_cm cabeca_giro cabeca_inclina cabeca_tomba peito_giro peito_inclina quadril_giro raiz_cm ombros_cm respira arrepio oculos_desce_mm'.split()
COLUNAS = CHAVES+['boca', 'olhos_giro', 'olhos_sobe']+['rabo%d_%s' % (i, e) for i in (1, 2, 3, 4) for e in ('giro', 'sobe')]+['bico']
TETO = .30                                           # acima disso aparece dente demais
BICO = {'o': .8, 'u': 1., 'x': .5, 'm': .15, 'p': .15, 'b': .15}
FECHA = ('m', 'p', 'b', 'repouso')
def em(ch, t):                                       # entre duas chaves: u*u*(3-2u)
    if t <= ch[0][0]: return ch[0][1]
    for (a, x), (b, y) in zip(ch, ch[1:]):
        if t < b: u = (t-a)/(b-a); return x+(y-x)*u*u*(3-2*u)
    return ch[-1][1]
def reta(ch, t):
    if t <= ch[0][0] or t >= ch[-1][0]: return 0.
    for (a, x), (b, y) in zip(ch, ch[1:]):
        if t < b: return x+(y-x)*(t-a)/(b-a)
def angulo(p): return math.degrees(math.atan2(p[0], p[1]-.112)), math.degrees(math.atan2(p[2]-.945, math.hypot(p[0], p[1]-.112)))
preso = lambda x, k: max(-k, min(k, x))
def assa(j):
    c, fala, t0 = j['chaves'], j['fala'], j['fala']['comeca']; q = [dict() for _ in range(N)]; vis = fala['visemas']; mudos = []; boca, canto = [(t0, 0)], [(t0, 0)]
    for v in vis:
        a, b = t0+v['de'], t0+v['ate']; m = v['visema'] in FECHA; mudos += [round((a+b)/2*FPS)] if m else []      # m, p e b fecham no quadro mais perto, mesmo quando caem entre dois
        for t in ((a+.012, b-.012) if m else ((a+b)/2,)): boca.append((t, 0 if m else v['boca'])); canto.append((t, v.get('canto_cm', 0)))
    boca.append((t0+fala['segundos'], 0)); canto.append((t0+fala['segundos'], 0))
    cru = [next((BICO.get(v['visema'], 0) for v in vis if v['de'] <= i/FPS-t0 < v['ate']), 0) for i in range(N)]
    for i, l in enumerate(q):
        t = i/FPS
        for n in CHAVES: l[n] = em(c[n], t) if n in c else 0.
        fala_, k = t0 < t < t0+fala['segundos'], reta(canto, t); l['boca'] = 0. if i in mudos else reta(boca, t) if fala_ else em(c['boca'], t)
        l['bico'] = max((cru[max(0, i-1)]+2*cru[i]+cru[min(N-1, i+1)])/4, em(c['bico'], t))
        for s in ('cantoE_cm', 'cantoD_cm'): l[s] += k; l[s] *= 1-.7*min(1, l['boca']/TETO) if l[s] > 0 else 1        # sorriso aberto perde o canto, senao vira careta de dentes
        for p in j['piscadas']:                      # [t, lados, segura]: fecha em um quadro, abre em dois; o segundo olho um quadro depois
            for s in p[1]:
                d = i-round(p[0]*FPS)-(s == 'D' and len(p[1]) > 1); h = round(p[2]*FPS); w = {-1: .55, h+1: .6, h+2: .2}.get(d, 1. if 0 <= d <= h else 0.); l['palp'+s] += (1-l['palp'+s])*w
        o = max(k for k, x in enumerate(j['olhar']) if x[0] <= t+1e-6); a = angulo(j['alvos_m'][j['olhar'][o][1]])
        if o and t-j['olhar'][o][0] < 1.01/FPS: z = angulo(j['alvos_m'][j['olhar'][o-1][1]]); a = [(x+y)/2 for x, y in zip(a, z)]     # o olho salta em dois quadros, antes da cabeca
        l['olhos_giro'] = preso(a[0]-l['cabeca_giro']-l['peito_giro']-l['quadril_giro'], 29); l['olhos_sobe'] = preso(a[1]+l['cabeca_inclina']+l['peito_inclina'], 17)
        for k in range(4):                           # cada osso da cauda dois quadros depois do anterior
            for e, g in (('giro', 1+.2*k), ('sobe', 1-.1*k)): l['rabo%d_%s' % (k+1, e)] = em(c['cauda_'+e], t-2*k/FPS)*g
        assert 0 <= l['boca'] <= TETO, (j['personagem'], t, l['boca'])
    return q
def n(x): s = '%.3f' % x; s = s.rstrip('0').rstrip('.'); s = '0' if s in ('-0', '') else s.replace('0.', '.', 1) if s.lstrip('-').startswith('0.') else s; return s+'f' if '.' in s else s
v = lambda p: '{%s}' % ','.join(map(n, p))
lista = lambda tipo, nome, itens, sep=',': 'inline constexpr %s %s[]={%s};' % (tipo, nome, sep.join('{%s}' % i for i in itens))
def tabelas(j):
    w = j['personagem']; q = assa(j)
    g = ['%s,"%s",%s,%s,%s,%s' % (n(x['em']), x['clipe'], n(x['desde']), n(x['ritmo']), n(x['entra']), '"%s",%d,%s' % (x['toca']['osso'], 'ED'.index(x['toca']['mao']), ','.join(map(n, x['toca']['cm']))) if 'toca' in x else 'nullptr,0,0,0,0') for x in j['gestos']]
    s = ['%s,"%s",%s' % (n(x['em']), x['som'], n(x['volume'])) for x in j['som']]
    p = ['"%s","%s",%s,%s' % (x['peca'], x['osso'], n(x['de']), n(x['ate'])) for x in j['aderecos']] or ['nullptr,nullptr,0,0']
    c = ['%s,%s,%s,%s,%s,%s,%s,%s,%s' % (n(x['de']), n(x['ate']), v(x['pos']), v(x['pos_fim']), v(x['mira']), v(x['mira_fim']), n(x['fov_h']), n(x['abertura_f']), n(x.get('parada_ate', x['de']))) for x in j['camera']]
    return ['', lista('FGesture', w+'Gestures', g), lista('FSound', w+'Sounds', s), lista('FProp', w+'Props', p), lista('FShot', w+'Shots', c, ',\n  '),
            'inline constexpr float %sTable[Frames][Columns]={' % w]+['  {%s},' % ','.join(n(round(l[k], 3 if k in ('palpE', 'palpD', 'boca', 'bico', 'respira', 'arrepio') else 2)) for k in COLUNAS) for l in q]+['};']
CABECA = '''#pragma once
// Written by Tools/prova_tabela.py out of Art/guaxinim/prova_*.json. Do not edit.
namespace deubicho { namespace Prova {
inline constexpr int Fps=%d,Frames=%d;
enum EColumn : int { %s, Columns };
struct FGesture { float at; const char* clip; float from,rate,blend; const char* bone; int hand; float x,y,z; }; // only the arms of that clip, from that second on; rate 0 holds the pose. With a bone, the fingertips of hand 0 (his left) or 1 rest that far from it
struct FSound { float at; const char* name; float volume; };
struct FProp { const char* mesh; const char* bone; float at,until; };
struct FShot { float at,until,from[3],to[3],look[3],look2[3],fov,stop,still; }; // the frame of the car park; still: does not move before that
template <class T> struct TRun { const T* first; int count; constexpr const T* begin() const { return first; } constexpr const T* end() const { return first+count; } };
template <class T,int N> constexpr TRun<T> List(const T (&all)[N]) { return {all,N}; }'''
FIM = '''
// Heroes in the order of the poster.
struct FScene {
  const char* who; float x,y,facing; const char* line;
  TRun<FGesture> gestures; TRun<FSound> sounds; TRun<FProp> props; TRun<FShot> shots; const float (*table)[Columns];
  // Between two frames, and never outside them.
  float At(float t,int column) const {
    const float f=t<=0 ? 0 : t*Fps>=Frames-1 ? float(Frames-1) : t*Fps; const int i=int(f),k=i+1<Frames ? i+1 : i;
    return table[i][column]+(table[k][column]-table[i][column])*(f-float(i));
  }
};
inline constexpr FScene Scenes[]={
%s};
}}
'''
if __name__ == '__main__':
    js = [json.loads((R/('Art/guaxinim/prova_%s.json' % w.lower())).read_text(encoding='utf-8')) for w in QUEM]; o = [CABECA % (FPS, N, ', '.join(COLUNAS))]
    for j in js: o += tabelas(j)
    texto = '\n'.join(o)+FIM % '\n'.join('  {"%s",%s,"%s",List(%sGestures),List(%sSounds),List(%sProps),List(%sShots),%sTable},' % (w, ','.join(n(x) for x in (*j['lugar']['posicao_cm'][:2], j['lugar']['face_graus'])), j['fala']['texto'], *[w]*5) for w, j in zip(QUEM, js))
    alvo = R/'Source/DeuBicho/Public/Rules/Prova.h'
    if '--confere' in sys.argv: sys.exit(0 if alvo.exists() and alvo.read_text(encoding='utf-8') == texto else 'Prova.h nao bate com os JSON: rode python3 Tools/prova_tabela.py')
    alvo.write_text(texto, encoding='utf-8'); print(alvo, len(texto))
