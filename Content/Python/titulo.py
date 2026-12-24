"""Cena do titulo no estacionamento, longe do mercado.  No editor: py titulo.py   (mapa.py chama montar_titulo())"""
# metros do modelo: x direita, y para longe da camera, z para cima; giro 0 olha para a camera. Art/guaxinim/titulo.py le CENA e MENU para a previa.
# o estacionamento onde se anda (patio): as caixas que barram estao em Lobby.h, entao esta planta nao muda junto com a tela inicial
CENA = {
    'lua': (23.0, 21.6),
    # peca, x, y, z, giro, escala
    'pecas': [('TiCeu', 0, 60, 0, 0, 1), ('TiChao', 0, 0, 0, 0, 1), ('TiFaixas', 0, 0, 0, 0, 1), ('TiFachada', 8.3, 21.5, 0, -60.5, 1), ('TiLetreiro', 8.3, 21.5, 0, -60.5, 1), ('TiPoste', 3.7, 17, 0, 10, 1),
              ('TiMuro', -2.25, 3.75, 0, 8, 1), ('TiCartaz', -1.46, 3.55, 1.66, 8, 1), ('TiCarrinho', .22, 3.5, 0, 78, 1.35), ('TiEngradado', 1.55, 6.8, 0, -12, 1), ('TiCarrinho', 6.9, 11.2, 0, 60, 1.25),
              ('TiCaixote', -.74, 1.32, -.06, 12, 1.1), ('TiPilha', -.72, 1.26, .425, 0, 1.25), ('TiCaixote', 1.10, 1.75, -.16, -14, 1), ('TiChaoLatas', 2.1, 5.0, 0, 30, 1.3)],
    # nome, posicao, raio, cor, forca (unidade do tracador; na Unreal vezes 40)
    'luzes': [('Lua', (6, 14, 11), .5, (.35, .55, 1.), 190), ('ContraFrio', (-.2, 4.6, 2.6), .25, (.34, .52, 1.), 9), ('Neon', (6.2, 19.6, 4.6), .5, (1., .05, .04), 60), ('Loja1', (7.6, 18.4, 2.2), .4, (1., .55, .22), 45), ('Loja2', (4.6, 23.5, 2.2), .4, (1., .55, .22), 45), ('Poste', (4.0, 15.9, 5.0), .15, (1., .60, .26), 26)],
}
CENA_ORIGEM = (0, -12000, 0)
# a tela inicial (01_Menu/00_Menu_alvo): estudio proprio, longe de tudo, montado para uma camera so
MENU = {
    'camera': {'pos': (0, 0, .40), 'sobe': 4.6, 'fov': 60., 'foco': 2.2},
    'lua': (3.0, 22.0),
    'pecas': [('TiCeuMenu', 0, 60, 0, 0, 1), ('TiChao', 0, 0, 0, 0, 1), ('TiLoja', 12.5, 27, 0, -50, 1), ('TiLetreiroMenu', 13.08, 26.31, -.02, -50, .92), ('TiBalizas', 12.5, 27, 0, -50, 1), ('TiPoste', -1.55, 16, 0, 62, 1), ('TiPoste', -.9, 27, 0, 62, 1), ('TiPoste', -.2, 41, 0, 62, 1),
              ('TiChapa', -2.62, 3.25, 0, 4, 1), ('TiCarro', -.14, 3.12, 0, 82, 1.30), ('TiCaixa', .23, 2.42, 0, -26, .95), ('TiLata', .30, 1.98, 0, 14, .85), ('TiErvilha', .03, 1.98, .019, 0, 1), ('TiCorrente', 1.05, 2.50, 0, 0, 1),
              ('TiChuva0', 0, 0, 0, 0, 1), ('TiChuva1', 0, 0, 0, 0, 1), ('TiChuva2', 0, 0, 0, 0, 1), ('TiRespingo', 0, 0, .002, 0, 1)],
    'etiqueta': {'TiErvilha': 'TituloErvilha', 'TiLata': 'TituloLata', 'TiCarro': 'TituloCarrinho', 'TiCaixa': 'TituloCaixa', 'TiCorrente': 'TituloCorrente', 'TiChuva0': 'TituloChuva', 'TiChuva1': 'TituloChuva', 'TiChuva2': 'TituloChuva', 'TiRespingo': 'TituloChuva', 'TiLetreiroMenu': 'TituloLuz'},
    # camada: altura (m), segundos para cair, desvio lateral da queda (m), sorteio lateral a cada volta (m), brilho
    'chuva': [(1.7, .30, .10, .30, .22), (3.6, .56, .22, .70, .28), (11., 1.45, .70, 2.2, .30)],
    # Bandit, Chonky, Sneaky, Sparky: x, y, z, giro, altura do bicho nesta pose (m, sem o pelo), cor do moletom. A escala e o chao saem do GLB (titulo_medidas.json)
    'bichos': [(-.20, 2.42, 0, 14, .95, (1., .08, .06)), (-.63, 2.36, 0, 18, .72, (.95, .55, .06)), (.17, 2.84, 0, 10, .86, (.12, .42, .16)), (.62, 2.40, 0, -26, .52, (.42, .16, .70))],
    # x, y, z, giro, escala, clipe
    'fiscal': (.82, 3.40, 0, 4, 1.105, 'Menu'),
    'luzes': [('Lua', (.6, 8.5, 6.5), .5, (.35, .55, 1.), 95), ('ContraFrio', (-1.0, 4.3, 2.3), .25, (.34, .52, 1.), 17), ('ContraVerm', (2.7, 5.7, 3.1), .3, (1., .05, .035), 34), ('Neon', (8.6, 21.8, 4.2), .6, (1., .05, .04), 46), ('Loja', (9.0, 24.4, 1.9), .4, (1., .55, .22), 55), ('Poste', (-1.0, 15.7, 5.0), .15, (1., .56, .22), 26),
              ('Poca', (.04, 1.72, .16), .10, (1., .62, .28), .62), ('Frente', (-.7, .5, 1.35), .35, (1., .86, .74), 5.)],
    'rosto': 1.9,                                       # luz que o rosto do Fiscal recebe no meio da volta; lugar e alcance em titulo_medidas.json
    'mao': (.05, 'LuzMao', (1., .66, .32), .15),       # luz da boca da lanterna: raio, nome, cor, forca
    'lanterna': ((-.18, 2.03, .10), (.25, -.40, -.88)),
    'veste': [[('TiOlhos0', 'cabeca'), ('TiLanterna', 'maoD'), ('TiDedo', 'maoE')], [('TiOlhos1', 'cabeca'), ('TiBone', 'cabeca'), ('TiBiscoito', 'maoD')], [('TiOlhos2', 'cabeca'), ('TiOculos', 'cabeca')], [('TiOlhos3', 'cabeca'), ('TiFones', 'cabeca')]],
}
MENU_ORIGEM = (0, 30000, 0)
def montar_titulo(_=None):
    """refaz so a pasta Titulo do nivel aberto e devolve a camera"""
    import unreal, os, json
    E = unreal.EditorAssetLibrary; T = unreal.AssetToolsHelpers.get_asset_tools(); ML = unreal.MaterialEditingLibrary; P = unreal.MaterialProperty; V = unreal.Vector; A = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); X = unreal.MathLibrary
    RAIZ = unreal.SystemLibrary.get_project_directory(); onde = [CENA_ORIGEM]; ME = json.load(open(os.path.join(RAIZ, 'Content', 'Python', 'titulo_medidas.json'))); lugar = lambda x, y, z: V(onde[0][0]+x*100, onde[0][1]-y*100, onde[0][2]+z*100); giro = lambda g, p=0: unreal.Rotator(roll=0, pitch=p, yaw=-g)
    def imagem(nome):                                  # um PNG de Modelos/
        d = '/Game/Modelos/' + nome; f = os.path.join(RAIZ, 'Modelos', nome + '.png'); q = os.path.join(RAIZ, 'Content', 'Modelos', nome, nome + '.uasset')
        if not os.path.exists(q) or os.path.getmtime(q) < os.path.getmtime(f): t = unreal.AssetImportTask(); t.filename = f; t.destination_path = d; t.automated = True; t.replace_existing = True; t.save = True; T.import_asset_tasks([t])
        return next(a for a in (E.load_asset(a) for a in E.list_assets(d, True)) if isinstance(a, unreal.Texture2D))
    palco = {}
    def guarda_fiscal():                               # o MartStage deste nivel aponta para o Fiscal: solta antes de apagar, religa em religa_fiscal
        for a in A.get_all_level_actors():
            if a.get_class().get_name() == 'MartStage':
                palco['ator'], palco['nomes'] = a, [str(n) for n in a.get_editor_property('clip_names')]; clipes = list(a.get_editor_property('clips'))
                def solta(): a.set_editor_property('fiscal', None); a.set_editor_property('clips', [None if n.startswith('F_') else c for n, c in zip(palco['nomes'], clipes)])
                return solta
        return lambda: None
    def religa_fiscal(l):
        if 'ator' not in palco: return
        a = palco['ator']; an = [q for q in l if isinstance(q, unreal.AnimSequence)]; acha = lambda n: min((q for q in an if q.get_name().endswith(n)), key=lambda q: len(q.get_name()), default=None)
        nc = [(n, acha(n[2:]) if n.startswith('F_') else c) for n, c in zip(palco['nomes'], a.get_editor_property('clips'))]; nc += [('F_Menu', acha('Menu'))]*('F_Menu' not in palco['nomes']); perdidos = [n for n, c in nc if not c]; nc = [(n, c) for n, c in nc if c and not (n.startswith('F_Menu') and n != 'F_Menu')]
        a.set_editor_property('fiscal', next(m for m in l if isinstance(m, unreal.SkeletalMesh))); a.set_editor_property('clips', [c for _, c in nc]); a.set_editor_property('clip_names', [n for n, _ in nc]); unreal.log('TITULO Fiscal religado no MartStage; sem clipe: %s' % perdidos)
    def importar(nome):                                 # os bichos chegam por mapa.py, que prende os quatro no mesmo esqueleto
        d = '/Game/Modelos/' + nome; f = os.path.join(RAIZ, 'Modelos', nome + '.glb'); datas = [os.path.getmtime(os.path.join(p, x)) for p, _, l in os.walk(os.path.join(RAIZ, 'Content', 'Modelos', nome)) for x in l if x.endswith('.uasset')]
        velho = not datas or max(datas) < os.path.getmtime(f)
        if velho and datas and nome == 'Fiscal': largar = guarda_fiscal(); E.delete_directory(d); largar()   # esqueleto novo por cima do velho deixa o modelo sem cabeca
        if velho: t = unreal.AssetImportTask(); t.filename = f; t.destination_path = d; t.automated = True; t.replace_existing = True; t.save = True; T.import_asset_tasks([t])
        return [E.load_asset(a) for a in E.list_assets(d, True)]
    aviso = unreal.log_warning; tem = lambda f: os.path.exists(os.path.join(RAIZ, 'Modelos', f))
    def material(nome, liga):
        p = '/Game/Materiais/' + nome
        if E.does_asset_exist(p): return E.load_asset(p)
        m = T.create_asset(nome, '/Game/Materiais', unreal.Material, unreal.MaterialFactoryNew())
        try: liga(m, lambda c, y, x=-700: ML.create_material_expression(m, c, x, y))
        except Exception as e: aviso('TITULO material %s: %s' % (nome, e))
        if m.get_editor_property('blend_mode') == unreal.BlendMode.BLEND_OPAQUE: m.set_editor_property('used_with_nanite', True)
        ML.recompile_material(m); E.save_loaded_asset(m); return m
    def conta(m, no, codigo, tipo, prop, y, **ent):    # no Custom: cada entrada e (expressao, saida)
        x = no(unreal.MaterialExpressionCustom, y, -350); l = []
        for q in ent: e = unreal.CustomInput(); e.set_editor_property('input_name', q); l.append(e)
        x.set_editor_property('inputs', l); x.set_editor_property('output_type', getattr(unreal.CustomMaterialOutputType, tipo)); x.set_editor_property('code', codigo)
        for q, (e, saida) in ent.items():
            if not ML.connect_material_expressions(e, saida, x, q): aviso('TITULO %s: entrada %s nao ligou' % (m.get_name(), q))
        if not ML.connect_material_property(x, '', prop): aviso('TITULO %s: saida %s nao ligou' % (m.get_name(), prop))
    def num(m, no, v, prop, y): k = no(unreal.MaterialExpressionConstant, y); k.set_editor_property('r', v); ML.connect_material_property(k, '', prop)
    def de_textura(tex, rugo, brilho=0):
        def liga(m, no):
            b = no(unreal.MaterialExpressionTextureSample, 0); b.set_editor_property('texture', tex)
            if not brilho: ML.connect_material_property(b, 'RGB', P.MP_BASE_COLOR); num(m, no, rugo, P.MP_ROUGHNESS, 400); return
            m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT); k = no(unreal.MaterialExpressionConstant, 300); k.set_editor_property('r', brilho); x = no(unreal.MaterialExpressionMultiply, 100, -350); ML.connect_material_expressions(b, 'RGB', x, 'A'); ML.connect_material_expressions(k, '', x, 'B'); ML.connect_material_property(x, '', P.MP_EMISSIVE_COLOR)
        return liga
    def neon(cor_): return lambda m, no: neon_(m, no, cor_)
    def neon_(m, no, cor_):                        # vermelho que continua vermelho: a lampada comum estoura em laranja
        m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT); b = no(unreal.MaterialExpressionConstant3Vector, 0); b.set_editor_property('constant', unreal.LinearColor(*cor_)); ML.connect_material_property(b, '', P.MP_EMISSIVE_COLOR)
    def olho(m, no): b = no(unreal.MaterialExpressionVertexColor, 0); ML.connect_material_property(b, '', P.MP_BASE_COLOR); num(m, no, .07, P.MP_ROUGHNESS, 400)
    def asfalto(m, no):                            # poca lisa em mancha grande, brita aspera no resto
        c = no(unreal.MaterialExpressionConstant3Vector, 0); c.set_editor_property('constant', unreal.LinearColor(.013, .014, .017)); ML.connect_material_property(c, '', P.MP_BASE_COLOR)
        n = no(unreal.MaterialExpressionNoise, 400)
        for k, v in (('scale', .009), ('levels', 5), ('output_min', -.25), ('output_max', .75)): n.set_editor_property(k, v)
        s = no(unreal.MaterialExpressionClamp, 400, -400); s.set_editor_property('min_default', .05); s.set_editor_property('max_default', .62); ML.connect_material_expressions(n, '', s, ''); ML.connect_material_property(s, '', P.MP_ROUGHNESS)
    def asfalto_chuva(m, no):                      # poca espelhada, aneis de gota nascendo em toda celula e tremor que estica o reflexo na vertical
        c = no(unreal.MaterialExpressionConstant3Vector, 0); c.set_editor_property('constant', unreal.LinearColor(.006, .0065, .008)); ML.connect_material_property(c, '', P.MP_BASE_COLOR); m.set_editor_property('tangent_space_normal', False)
        n = no(unreal.MaterialExpressionNoise, 400, -1000)
        for k, v in (('scale', .009), ('levels', 5), ('output_min', -.30), ('output_max', .52)): n.set_editor_property(k, v)
        s = no(unreal.MaterialExpressionClamp, 400, -400); s.set_editor_property('min_default', .045); s.set_editor_property('max_default', .36); ML.connect_material_expressions(n, '', s, ''); ML.connect_material_property(s, '', P.MP_ROUGHNESS)
        conta(m, no, """float2 g = 0; float molhado = 1 - smoothstep(.10, .34, N);
for (int i = 0; i < 3; i++) {
  float2 p = W.xy / (17. + i*13.) + i*float2(3.7, 9.1); float2 c = floor(p); float h = frac(sin(dot(c, float2(127.1, 311.7)) + i*17.)*43758.5453);
  float t = T*(1.05 - i*.17) + h; float v = fmod(floor(t), 61.); float2 o = .5 + .34*(frac(sin(float2(h*91.7 + v*7.3, h*47.3 + v*3.1))*437.58) - .5);
  float a = frac(t); float2 d = frac(p) - o; float l = length(d) + 1e-4; float r = a*.33;
  g += d/l * sin((l - r)*85.) * exp(-abs(l - r)*24.) * (1 - a)*(1 - a) * smoothstep(.5, .36, l);
}
float2 q = W.xy*.045; float2 b = float2(cos(q.x*1.9 + T*1.3 + q.y), 2.2*cos(q.y*3.1 - T*1.7 + q.x*.7));
return normalize(float3(g*.34*(.25 + .75*molhado) + b*.010, 1));""", 'CMOT_FLOAT3', P.MP_NORMAL, 700, W=(no(unreal.MaterialExpressionWorldPosition, 700, -900), ''), T=(no(unreal.MaterialExpressionTime, 850, -900), ''), N=(n, ''))
    def aditivo(m): m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_ADDITIVE); m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT); m.set_editor_property('two_sided', True)
    def chuva(camada):                             # uv.x = semente do risco, uv.y = ao longo dele. Cada volta cai em outro lugar
        H, seg, dx, sorte, brilho = MENU['chuva'][camada]
        def liga(m, no):
            aditivo(m); uv, t, cor = no(unreal.MaterialExpressionTextureCoordinate, 300, -900), no(unreal.MaterialExpressionTime, 450, -900), no(unreal.MaterialExpressionVertexColor, 0, -900)
            conta(m, no, 'float s = U.x, c = T/%.3f + s, q = frac(c), k = fmod(floor(c), 97.); float r = frac(sin(k*12.9898 + s*78.233)*43758.5453) - frac(sin(s*78.233)*43758.5453); return float3(%.2f*(q - s) + %.2f*r, 0, %.2f*(s - q));' % (seg, dx*100, sorte*100, H*100), 'CMOT_FLOAT3', P.MP_WORLD_POSITION_OFFSET, 300, U=(uv, ''), T=(t, ''))
            conta(m, no, 'return C.rgb*float3(.55, .74, 1.)*%.2f*U.y*(1 - U.y*U.y)*2.6;' % (brilho*12), 'CMOT_FLOAT3', P.MP_EMISSIVE_COLOR, 0, U=(uv, ''), C=(cor, ''))
        return liga
    def respingo(m, no):                           # quatro gotas em arco e um risco de agua na base; a semente esta na cor do vertice
        aditivo(m); conta(m, no, """float a = frac(T*1.7 + C.r*7.31); float2 q = float2(U.x*2 - 1, (1 - U.y)*1.5); float o = 0;
for (int i = 0; i < 4; i++) { float x = (-.85 + i*.57)*a; float y = (a*3. - a*a*3.2)*(.55 + .4*frac(C.r*37. + i*.37)); o += smoothstep(.10, .02, length(q - float2(x, y))); }
o += smoothstep(.05, .0, abs(q.y - .03))*smoothstep(a, a*.6, abs(q.x))*.35;
return float3(.62, .80, 1.)*o*(1 - a)*3.2;""", 'CMOT_FLOAT3', P.MP_EMISSIVE_COLOR, 0, U=(no(unreal.MaterialExpressionTextureCoordinate, 200, -900), ''), T=(no(unreal.MaterialExpressionTime, 350, -900), ''), C=(no(unreal.MaterialExpressionVertexColor, 0, -900), ''))
    def pele_fiscal(m, no):                        # couro molhado: rugosidade .25 a .40, ruga e poro por ruido na pose parada, para nao escorrer quando ele anda
        m.set_editor_property('used_with_skeletal_mesh', True); m.set_editor_property('tangent_space_normal', False); vc = no(unreal.MaterialExpressionVertexColor, 0, -900); w = no(unreal.MaterialExpressionWorldPosition, 900, -1300); p = w
        try:
            a, b = no(unreal.MaterialExpressionPreSkinnedPosition, 500, -1500), no(unreal.MaterialExpressionVertexInterpolator, 500, -1300)
            if any(ML.connect_material_expressions(a, '', b, q) for q in ('', 'VS', 'Input')): p = b
            else: aviso('TITULO pele do Fiscal: interpolador nao ligou, o ruido fica preso no mundo')
        except Exception as e: aviso('TITULO pele do Fiscal: %s' % e)
        def ruido(escala, niveis, y):
            n = no(unreal.MaterialExpressionNoise, y, -900); [n.set_editor_property(k, v) for k, v in (('scale', escala), ('levels', niveis), ('output_min', 0.), ('output_max', 1.))]
            if not any(ML.connect_material_expressions(p, '', n, q) for q in ('Position', '', 'World Position')): aviso('TITULO pele do Fiscal: ruido sem posicao')
            return n
        ruga, poro = ruido(.28, 3, 500), ruido(2.4, 2, 800)
        conta(m, no, 'float3 c = pow(max(C.rgb, .0001), .80); return lerp(c, dot(c, float3(.3, .5, .2))*float3(.92, 1., 1.02), .35)*lerp(.95, 1.35, G);', 'CMOT_FLOAT3', P.MP_BASE_COLOR, 0, C=(vc, ''), G=(ruga, '')); conta(m, no, 'return lerp(.25, .40, saturate(G*.6 + O*.4));', 'CMOT_FLOAT1', P.MP_ROUGHNESS, 300, G=(ruga, ''), O=(poro, ''))
        conta(m, no, """float h = G*.05 + O*.012; float3 x = ddx(W), y = ddy(W), a = cross(y, N), b = cross(N, x); float d = dot(x, a);
float3 g = sign(d)*(ddx(h)*a + ddy(h)*b); return normalize(max(abs(d), 1e-6)*N - g);""", 'CMOT_FLOAT3', P.MP_NORMAL, 700, G=(ruga, ''), O=(poro, ''), W=(w, ''), N=(no(unreal.MaterialExpressionVertexNormalWS, 1050, -900), ''))
    def olho_fiscal(m, no): m.set_editor_property('used_with_skeletal_mesh', True); m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT); conta(m, no, 'return C.rgb/max(.05, max(C.r, max(C.g, C.b)))*float3(5., 8.5, 12.);', 'CMOT_FLOAT3', P.MP_EMISSIVE_COLOR, 0, C=(no(unreal.MaterialExpressionVertexColor, 0, -900), ''))
    def cor_lisa(rugo): return lambda m, no: (ML.connect_material_property(no(unreal.MaterialExpressionVertexColor, 0), '', P.MP_BASE_COLOR), num(m, no, rugo, P.MP_ROUGHNESS, 400))
    def fio(m, no):                                # o mesmo material de pelo da Prova
        m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_HAIR); m.set_editor_property('used_with_hair_strands', True); a = no(unreal.MaterialExpressionHairAttributes, 0)
        if not any(ML.connect_material_property(a, q, P.MP_BASE_COLOR) for q in ('BaseColor', 'Base Color', 'Color')): aviso('TITULO pelo: cor do fio nao ligou')
        num(m, no, .42, P.MP_ROUGHNESS, 300); num(m, no, .3, P.MP_SPECULAR, 400)
    cena = importar('Titulo'); tx = {a.get_path_name() + a.get_name(): a for a in cena if isinstance(a, unreal.Texture2D)}; idade = lambda a: os.path.getmtime(q) if os.path.exists(q := os.path.join(RAIZ, 'Content', a.get_path_name().split('.')[0].replace('/Game/', '', 1) + '.uasset')) else 0; ach = lambda s: max((t for n, t in tx.items() if s in n), key=idade); atlas = ach('laca')
    mats = {'cor': E.load_asset('/Game/Materiais/M_HM_Cor'), 'luz': E.load_asset('/Game/Materiais/M_HM_Luz'), 'rotulo': material('M_TI_Rotulo', de_textura(ach('otulo'), .35)), 'placa': material('M_TI_Cartaz', de_textura(atlas, .8))}
    so = {'TiCeu': material('M_TI_Ceu', de_textura(atlas, 1, 9.)), 'TiChao': material('M_TI_Asfalto', asfalto)}; so['TiLetreiro'] = material('M_TI_Neon', neon((5.5, .09, .05))); so.update({'TiOlhos%d' % k: material('M_TI_Olho', olho) for k in range(4)}); S = {}
    molhado, gota = material('M_TI_Molhado', cor_lisa(.22)), material('M_TI_Gota', cor_lisa(.04)); so.update({n: molhado for n in ('TiChapa', 'TiCarro', 'TiCorrente', 'TiErvilha', 'TiBalizas')}); so.update({n: gota for n in ('Ti%sGotas' % q for q in ('Carro', 'Caixa', 'Lata', 'Chapa', 'Corrente', 'Bone', 'Fones'))})
    so.update(TiCeuMenu=material('M_TI_CeuMenu2', de_textura(imagem('MenuCeu'), 1, 7.)), TiLetreiroMenu=material('M_TI_NeonMenu', neon((13., .42, .24))), TiRespingo=material('M_TI_Respingo', respingo)); so.update({'TiChuva%d' % k: material('M_TI_Chuva%d' % k, chuva(k)) for k in range(3)}); poca = material('M_TI_AsfaltoChuva', asfalto_chuva); FINO = ('TiChuva', 'TiRespingo')
    for a in cena:
        if not isinstance(a, unreal.StaticMesh): continue
        n = a.get_name().replace('SM_', '')
        for i, sm in enumerate(a.get_editor_property('static_materials')): s = str(sm.get_editor_property('material_slot_name')).lower() + (sm.material_interface.get_name().lower() if sm.material_interface else ''); a.set_material(i, so.get(n) or next((m for k, m in mats.items() if k in s), mats['cor']))
        if n.startswith(FINO):
            try: z = a.get_editor_property('nanite_settings'); z.set_editor_property('enabled', False); a.set_editor_property('nanite_settings', z)
            except Exception as e: aviso('TITULO nanite %s: %s' % (n, e))
        E.save_loaded_asset(a); S[n] = a
    A.destroy_actors([a for a in A.get_all_level_actors() if str(a.get_folder_path()).split('/')[0] == 'Titulo'])
    def guarda(a, nome, *tags): a.set_folder_path('Titulo'); a.set_actor_label(nome); a.set_editor_property('tags', list(tags)); return a
    def malha(n, *tags):
        a = guarda(A.spawn_actor_from_object(S[n], lugar(0, 0, 0)), n, *tags); c = a.static_mesh_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        if n.startswith(('TiCeu', *FINO)): c.set_cast_shadow(False)
        if n.startswith(FINO): c.set_editor_property('bounds_scale', 2.)
        return a
    def monta(pecas, etiqueta):
        for n, x, y, z, g, k in pecas:
            a = malha(n, *([etiqueta[n]] if n in etiqueta else [])); a.set_actor_location_and_rotation(lugar(x, y, z), giro(g), False, False); a.set_actor_scale3d(V(k, k, k))
            if onde[0] == MENU_ORIGEM and n == 'TiChao': a.static_mesh_component.set_material(0, poca)
            if n+'Gotas' in S: q = malha(n+'Gotas'); q.set_actor_transform(a.get_actor_transform(), False, False); W = unreal.AttachmentRule.KEEP_WORLD; q.attach_to_actor(a, '', W, W, W, False)   # a agua anda com a peca
    monta(CENA['pecas'], {'TiLetreiro': 'TituloLuz'}); onde[0] = MENU_ORIGEM; monta(MENU['pecas'], MENU['etiqueta'])
    def bicho(l, clipe, x, y, z, g, k, pele, *tags):
        a = guarda(A.spawn_actor_from_object(next(m for m in l if isinstance(m, unreal.SkeletalMesh)), lugar(x, y, z)), clipe, *tags); a.set_actor_rotation(giro(g), False); a.set_actor_scale3d(V(k, k, k)); c = a.skeletal_mesh_component; [c.set_material(i, pele) for i in range(c.get_num_materials())]; c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); return a, c
    def toca(c, l, *clipes):                           # o primeiro que existir no GLB
        s = next((min(k, key=lambda q: len(q.get_name())) for k in ([q for q in l if isinstance(q, unreal.AnimSequence) and q.get_name().endswith(n)] for n in clipes) if k), None)
        if not s or not s.get_name().endswith(clipes[0]): aviso('TITULO falta o clipe %s: usando %s' % (clipes[0], s and s.get_name()))
        if s: c.override_animation_data(s, True, True, 0., 1.)
    def veste_pelo(c, nome):                           # fio de verdade (Groom) para quem ja tem Modelos/<Nome>.pelo
        if not tem(nome+'.pelo'): return
        if not hasattr(unreal, 'MartFur'): aviso('TITULO pelo de %s: compile o modulo C++ (MartFur)' % nome); return
        d = '/Game/Modelos/'+nome; f = os.path.join(RAIZ, 'Modelos', nome+'.pelo'); g = os.path.join(RAIZ, 'Content', 'Modelos', nome, 'G_%s.uasset' % nome); corpo = c.get_skinned_asset()
        if not os.path.exists(g) or os.path.getmtime(g) < max(os.path.getmtime(f), os.path.getmtime(os.path.join(RAIZ, 'Modelos', nome+'.glb'))):
            [E.delete_asset(d+'/'+x+nome) for x in ('GB_', 'G_') if E.does_asset_exist(d+'/'+x+nome)]      # ligacao velha deixa os fios para tras
            if not unreal.MartFur.grow(f, d, nome, corpo): aviso('TITULO pelo de %s nao nasceu' % nome); return
        unreal.log('TITULO pelo de %s vestido: %s' % (nome, bool(unreal.MartFur.wear(c, d, nome, material('M_TI_Pelo', fio)))))
    NOMES = ('Guaxinim', 'Chonky', 'Sneaky', 'Sparky'); K = unreal.AttachmentRule.KEEP_RELATIVE; gua, fis = importar('Guaxinim'), importar('Fiscal'); equipe = E.load_asset('/Game/Materiais/M_Equipe'); solto = lambda c, osso: c.get_socket_transform(osso, unreal.RelativeTransformSpace.RTS_COMPONENT); mao = None
    for q, (x, y, z, g, _, cor) in enumerate(MENU['bichos']):
        k = ME['escala'][q]; z += ME['sobe'][q]
        n = 'MI_TI_Moletom%d' % q; p = '/Game/Materiais/' + n; mi = E.load_asset(p) if E.does_asset_exist(p) else T.create_asset(n, '/Game/Materiais', unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); ML.set_material_instance_parent(mi, equipe); ML.set_material_instance_vector_parameter_value(mi, 'Tinta', unreal.LinearColor(*cor, 1)); E.save_loaded_asset(mi)
        a, c = bicho(gua if q == 0 else importar(NOMES[q]), 'Titulo%d' % q, x, y, z, g, k, mi, 'TituloBicho', 'Heroi%d' % q); novo = c.does_socket_exist('olhoE')
        if novo:                                           # M_Equipe pinta todo vermelho: na malha nova so o pano, senao a iris e a orelha mudam de cor
            for i, nome in enumerate(c.get_material_slot_names()): h = str(nome).lower(); c.set_material(i, mi if 'tecido' in h else so['TiOlhos0'] if 'olho' in h else E.load_asset('/Game/Materiais/M_Pele'))
        for n, osso in MENU['veste'][q]:                   # ainda na pose parada: a peca foi desenhada no espaco do modelo
            if novo and n.startswith(('TiOlhos', 'TiOculos', 'TiBone', 'TiFones')): continue   # a malha nova ja traz globo, oculos, bone e fones
            for n in (n, n+'Gotas'):
                if n in S: r = X.make_relative_transform(unreal.Transform(), solto(c, osso)); m = malha(n); m.attach_to_component(c, osso, K, K, K, False); m.set_actor_relative_transform(r, False, False)
        if q == 0: (bx, by, bz), d = ME['boca']; mao = (c, X.make_relative_transform(unreal.Transform(location=V(bx*100, -by*100, bz*100), rotation=X.make_rot_from_x(V(d[0], -d[1], d[2]))), solto(c, 'maoD')))
        veste_pelo(c, NOMES[q]); toca(c, gua, 'Menu%d' % q, 'Titulo%d' % q)
    x, y, z, g, k, clipe = MENU['fiscal']; M_ = lambda n: E.load_asset('/Game/Materiais/'+n); a, c = bicho(fis, 'Fiscal', x, y, z, g, k, M_('M_Pele'), 'TituloFiscal'); religa_fiscal(fis); toca(c, fis, clipe, 'MenuEspreita', 'Espiar')
    veste_f = {'carne': material('M_TI_FiscalPele2', pele_fiscal), 'luz': material('M_TI_FiscalOlho', olho_fiscal), 'olho': so['TiOlhos0'], 'dente': molhado, 'molhado': molhado}
    for i, nome in enumerate(c.get_material_slot_names()): c.set_material(i, next((m for n, m in veste_f.items() if str(nome).lower().endswith(n)), M_('M_Pele')))
    canal = lambda c, *q: c.set_lighting_channels(*q); canal(c, False, False, True)   # so as luzes do canal 3 tocam nele: a da turma nao pode entregar o rosto antes da hora
    def luz(classe, nome, p, raio, cor, i, *tags, forca=40):
        a = guarda(A.spawn_actor_from_class(classe, lugar(*p)), 'Luz' + nome, *tags); c = a.light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_light_color(unreal.LinearColor(*cor)); c.set_intensity(i*forca); c.set_editor_property('attenuation_radius', min(4500., 1600*max(i, .3)**.5)); c.set_editor_property('source_radius', raio*100); c.set_cast_shadows(nome in ('Lua', 'LuzMao', 'Frente', 'Lanterna')); c.set_editor_property('contact_shadow_length', .03 if nome in ('Frente', 'LuzMao') else 0.); return a, c   # as que prendem os pes no chao
    F = 28.                                            # 40 do tracador menos meio ponto: a camera fica no bias 6.1 do mapa
    onde[0] = CENA_ORIGEM; [luz(unreal.PointLight, 'Patio'+n, p, r, cor, i, *(['TituloLuz'] if n == 'Neon' else [])) for n, p, r, cor, i in CENA['luzes']]; onde[0] = MENU_ORIGEM
    for nome, p, raio, cor, i in MENU['luzes']: _, c = luz(unreal.PointLight, nome, p, raio, cor, i, *(['TituloLuz'] if nome in ('Neon', 'ContraVerm') else []), forca=F); canal(c, True, False, nome in ('Lua', 'ContraFrio', 'ContraVerm', 'Neon'))
    p, alcance, i = ME['rosto']; _, c = luz(unreal.PointLight, 'RostoFiscal', p, .06, (1., .80, .60), i*MENU['rosto'], forca=F); c.set_editor_property('attenuation_radius', alcance*100); canal(c, False, False, True)
    _, c = luz(unreal.PointLight, 'FrioFiscal', (-.35, 1.0, 1.75), .3, (.60, .76, 1.), 1.5, forca=F); canal(c, False, False, True)      # preenchimento frio e parado: a silhueta palida nunca some
    _, c = luz(unreal.PointLight, 'RecorteFiscal', (2.15, 4.3, 2.3), .15, (1., .07, .05), 9, forca=F); canal(c, False, False, True)      # contorno vermelho so dele
    p, d = MENU['lanterna']; feixe, c = luz(unreal.SpotLight, 'Lanterna', p, .03, (1., .74, .40), 4.5, 'TituloLanterna', forca=F); r, nome, cor, i = MENU['mao']; brilho, _ = luz(unreal.PointLight, nome, p, r, cor, i, 'TituloLuzMao', forca=F)
    for k, v in (('outer_cone_angle', 34.), ('inner_cone_angle', 10.), ('volumetric_scattering_intensity', 3.)): c.set_editor_property(k, v)
    feixe.set_actor_rotation(X.make_rot_from_x(V(d[0], -d[1], d[2])), False)   # o jogo gira o facho a partir desta direcao, entao ele nao vai preso na mao; o brilho vai
    brilho.attach_to_component(mao[0], 'maoD', K, K, K, False); brilho.set_actor_relative_transform(mao[1], False, False)
    try:
        a = guarda(A.spawn_actor_from_class(unreal.LocalFogVolume, lugar(4, 15, .1)), 'Nevoa'); a.set_actor_scale3d(V(2.6, 2.4, .32)); c = a.get_component_by_class(unreal.LocalFogVolumeComponent)
        for k, v in (('radial_fog_extinction', .04), ('height_fog_extinction', .14), ('height_fog_falloff', 900.), ('fog_albedo', unreal.LinearColor(.6, .7, .9, 1))): c.set_editor_property(k, v)
    except Exception as e: unreal.log_warning('NEVOA %s' % e)
    k = MENU['camera']; cam = guarda(A.spawn_actor_from_class(unreal.CameraActor, lugar(*k['pos'])), 'Cam_Titulo', 'Titulo'); cam.set_actor_rotation(giro(90, k['sobe']), False); c = cam.camera_component; c.set_field_of_view(k['fov']); c.set_constraint_aspect_ratio(False); c.set_editor_property('aspect_ratio', 16/9)
    try: c.set_editor_property('override_aspect_ratio_axis_constraint', True); c.set_editor_property('aspect_ratio_axis_constraint', unreal.AspectRatioAxisConstraint.ASPECT_RATIO_MAINTAIN_YFOV)   # tela larga mostra mais dos lados em vez de cortar a cabeca dele
    except Exception as e: aviso('TITULO 21:9: %s' % e)
    s = c.get_editor_property('post_process_settings')
    for n, v in (('depth_of_field_focal_distance', k['foco']*100), ('depth_of_field_fstop', 4.), ('depth_of_field_sensor_width', 36.), ('auto_exposure_bias', 6.1), ('vignette_intensity', .55), ('bloom_intensity', .8), ('color_saturation', unreal.Vector4(1.12, 1.12, 1.12, 1))): s.set_editor_property('override_' + n, True); s.set_editor_property(n, v)
    c.set_editor_property('post_process_settings', s); unreal.log('TITULO OK'); return cam
if __name__ == '__main__':
    import unreal
    cam = montar_titulo(); unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); _t = [0.]
    def _foto(dt):
        _t[0] += dt
        if _t[0] > 10: unreal.unregister_slate_post_tick_callback(_h); unreal.AutomationLibrary.take_high_res_screenshot(1600, 900, 'mapa_Titulo.png', cam); unreal.log('FOTO TITULO')
    _h = unreal.register_slate_post_tick_callback(_foto)
