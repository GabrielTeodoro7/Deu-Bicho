"""Confere a ficha de luz (Docs/LUZ.md) contra a planta (Rules/Planta.h), sem Unreal.
Uso, na raiz: python3 Tools/OffEngine/luz_ficha.py"""
import os, re, sys
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
ANDAR = {'Térreo': 0, 'Mezanino': 1, 'Subsolo': 2, 'Fora': 0}
CORES, LANTERNA = {'vermelho', 'azul', 'quente', 'setor'}, {'obrigatória', 'ajuda', 'dispensável'}
def ler():
    planta = open(os.path.join(RAIZ, 'Source/DeuBicho/Public/Rules/Planta.h'), encoding='utf-8').read()
    setores = {n: int(f) for n, f in re.findall(r'\{"([^"]+)",(\d),\d+,\d+,\d+,\d+,0x\w+\}', planta)}
    linhas = []
    for l in open(os.path.join(RAIZ, 'Docs/LUZ.md'), encoding='utf-8'):
        c = [x.strip() for x in l.strip().strip('|').split('|')]
        if len(c) == 7 and c[0] in ANDAR: linhas.append((c[0], c[1], float(c[2]), float(c[3]), c[4], c[5]))
    return setores, linhas
def conferir(setores, linhas):
    erros = []
    nomes = [l[1] for l in linhas]
    for n in setores:
        if nomes.count(n) != 1: erros.append('setor %s aparece %d vezes' % (n, nomes.count(n)))
    for a, n, e, v, cor, lan in linhas:
        if n not in setores: erros.append('setor fora da planta: ' + n); continue
        if ANDAR[a] != setores[n]: erros.append('%s no andar errado' % n)
        if not -1.5 <= e <= .5: erros.append('%s: exposição %.1f fora de -1.5..0.5' % (n, e))
        if not 0 <= v <= .6: erros.append('%s: névoa %.2f fora de 0..0.6' % (n, v))
        if cor not in CORES: erros.append('%s: cor %s' % (n, cor))
        if lan not in LANTERNA: erros.append('%s: lanterna %s' % (n, lan))
    media = lambda k: sum(l[2] for l in linhas if setores.get(l[1]) == k and l[1] != 'Estacionamento') / max(1, sum(1 for l in linhas if setores.get(l[1]) == k and l[1] != 'Estacionamento'))
    if not media(2) < media(0): erros.append('o subsolo tem de ser mais escuro que o térreo')
    if sum(l[5] == 'dispensável' for l in linhas) > 5: erros.append('lugares demais sem lanterna: o escuro deixa de ser a regra')
    if [l[3] for l in linhas if l[1] == 'Câmara fria'] != [.55]: erros.append('Câmara fria tem de ficar no 0.55 do mapa.py')
    for a, n, e, v, cor, lan in linhas:
        if lan == 'dispensável' and e < -.4: erros.append('%s: sem lanterna e escuro demais' % n)
        if lan == 'obrigatória' and e > -.5: erros.append('%s: pede lanterna mas está claro' % n)
    return erros, media(0), media(1), media(2)
if __name__ == '__main__':
    s, l = ler(); erros, t, m, b = conferir(s, l)
    print('%d setores na planta, %d na ficha. Média de exposição: térreo %.2f, mezanino %.2f, subsolo %.2f' % (len(s), len(l), t, m, b))
    # o próprio teste tem de pegar ficha errada
    ruins = [[x for x in l if x[1] != 'Cisterna'], l + [l[0]], [(a, n, -3. if n == 'Bombas' else e, v, c, k) for a, n, e, v, c, k in l], [(a, n, e, .3 if n == 'Câmara fria' else v, c, k) for a, n, e, v, c, k in l], [(a, n, e, v, 'verde' if n == 'Docas' else c, k) for a, n, e, v, c, k in l], [(a, n, 1. - e if a == 'Subsolo' else e, v, c, k) for a, n, e, v, c, k in l]]
    pegos = sum(bool(conferir(s, r)[0]) for r in ruins)
    print('mutações pegas: %d de %d' % (pegos, len(ruins)))
    for e in erros: print('ERRO', e)
    sys.exit(1 if erros or pegos != len(ruins) else 0)
