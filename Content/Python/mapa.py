"""Monta o HappyMart inteiro a partir da grade de DockFloor.h.  No editor: py mapa.py"""
import unreal, os, re, random, zipfile, json, sys, importlib
E = unreal.EditorAssetLibrary; T = unreal.AssetToolsHelpers.get_asset_tools(); ML = unreal.MaterialEditingLibrary; P = unreal.MaterialProperty
L = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); A = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); V = unreal.Vector
RAIZ = unreal.SystemLibrary.get_project_directory(); MAPA = '/Game/Mapas/HappyMart'; R = lambda y=0, p=0, r=0: unreal.Rotator(roll=r, pitch=p, yaw=y); g = random.Random(7)
def importar(nome, ext='glb', ossos=None):
    """reimporta quando o arquivo em Modelos/ e mais novo que os assets"""
    d = '/Game/Modelos/' + nome; f = os.path.join(RAIZ, 'Modelos', nome + '.' + ext); disco = os.path.join(RAIZ, 'Content', 'Modelos', nome)
    datas = [os.path.getmtime(os.path.join(p, x)) for p, _, l in os.walk(disco) for x in l if x.endswith('.uasset')]
    if not datas or max(datas) < os.path.getmtime(f):
        if datas and nome in ('Fiscal', 'Corrente'): L.new_level('/Game/Mapas/Vazio') if not E.does_asset_exist('/Game/Mapas/Vazio') else L.load_level('/Game/Mapas/Vazio'); unreal.log('REFAZ %s: apagado %s' % (nome, E.delete_directory(d)))   # esqueleto novo por cima do velho sai sem cabeca; em nivel vazio ninguem segura os assets, e o mapa e remontado inteiro
        t = unreal.AssetImportTask(); t.filename = f; t.destination_path = d; t.automated = True; t.replace_existing = True; t.save = True
        if ossos: k = unreal.InterchangeGenericAssetsPipeline(); k.common_skeletal_meshes_and_animations_properties.set_editor_property('skeleton', ossos); o = unreal.InterchangePipelineStackOverride(); o.add_pipeline(k); t.options = o   # outro corpo, mesmo esqueleto: os clipes servem
        T.import_asset_tasks([t])
    return [E.load_asset(a) for a in E.list_assets(d, True)]
def velho(nome):
    f = os.path.join(RAIZ, 'Modelos', nome + '.glb'); disco = os.path.join(RAIZ, 'Content', 'Modelos', nome); datas = [os.path.getmtime(os.path.join(p, x)) for p, _, l in os.walk(disco) for x in l if x.endswith('.uasset')]
    return bool(datas) and max(datas) < os.path.getmtime(f)
def material_pelo():
    p = '/Game/Materiais/M_HM_Pelo'
    if E.does_asset_exist(p): return E.load_asset(p)
    m = T.create_asset('M_HM_Pelo', '/Game/Materiais', unreal.Material, unreal.MaterialFactoryNew()); m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_HAIR); m.set_editor_property('used_with_hair_strands', True); a = ML.create_material_expression(m, unreal.MaterialExpressionHairAttributes, -600, 0)
    next((s for s in ('BaseColor', 'Base Color', 'Color') if ML.connect_material_property(a, s, P.MP_BASE_COLOR)), None)
    for v, prop, y in ((.55, P.MP_ROUGHNESS, 300), (.25, P.MP_SPECULAR, 400)): k = ML.create_material_expression(m, unreal.MaterialExpressionConstant, -600, y); k.set_editor_property('r', v); ML.connect_material_property(k, '', prop)
    ML.recompile_material(m); E.save_loaded_asset(m); return m
def cores(nome, corpo):
    """cada parte com o seu material"""
    l = corpo.get_editor_property('materials'); tec, bri, cou = material('M_HM_BichoTecido', None, .8), material('M_HM_BichoBrilho', None, .08), material('M_HM_BichoCouro', None, .42)
    novo = unreal.Array(unreal.SkeletalMaterial)       # a lista que o editor devolve e copia: sem gravar outra no lugar, os quatro saem brancos
    for m in l: s = str(m.get_editor_property('material_slot_name')).lower(); k = m.copy(); k.set_editor_property('material_interface', bri if any(q in s for q in ('olho', 'nariz', 'dente', 'boca')) else cou if any(q in s for q in ('couro', 'plastico', 'metal', 'lata')) else tec); novo.append(k)
    if [m.get_editor_property('material_interface') for m in l] != [m.get_editor_property('material_interface') for m in novo]: corpo.set_editor_property('materials', novo); E.save_loaded_asset(corpo, False)
    errados = [str(m.get_editor_property('material_slot_name')) for m in corpo.get_editor_property('materials') if m.get_editor_property('material_interface') not in (tec, bri, cou)]
    if errados: unreal.log_warning('CORES %s sem material: %s' % (nome, errados))
def veste(nome, corpo):
    """as cores, e os fios do .pelo presos na malha"""
    cores(nome, corpo)
    SK = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
    if SK.get_lod_count(corpo) < 3: unreal.log('LOD %s %s' % (nome, SK.regenerate_lod(corpo, 3, False, False))); E.save_loaded_asset(corpo)      # antes dos fios: a ligacao guarda um por nivel
    malha_ = os.path.join(RAIZ, 'Content', *corpo.get_path_name().split('.')[0].split('/')[2:]) + '.uasset'; d = '/Game/Modelos/' + nome; f = os.path.join(RAIZ, 'Modelos', nome + '.pelo'); ga = os.path.join(RAIZ, 'Content', 'Modelos', nome, 'G_%s.uasset' % nome)
    if not os.path.exists(f) or not hasattr(unreal, 'MartFur'): unreal.log_warning('PELO %s falta' % nome); return []
    if not os.path.exists(ga) or os.path.getmtime(ga) < max(os.path.getmtime(f), os.path.getmtime(malha_)):
        [E.delete_asset(d + '/' + x + nome) for x in ('GB_', 'G_') if E.does_asset_exist(d + '/' + x + nome)]; unreal.MartFur.grow(f, d, nome, corpo)
    r = [E.load_asset(d + '/' + x + nome) for x in ('G_', 'GB_')]; unreal.log('PELO %s no jogo: %s' % (nome, [bool(x) for x in r])); return [x for x in r if x]
USOS = ('used_with_skeletal_mesh', 'used_with_nanite', 'used_with_instanced_static_meshes')
def material(nome, base, rugo, brilho=0, molhado=False):
    """base: textura, cor (r,g,b) ou None para cor de vertice"""
    p = '/Game/Materiais/' + nome
    if E.does_asset_exist(p):
        m = E.load_asset(p)
        if not all(m.get_editor_property(k) for k in USOS): [m.set_editor_property(k, True) for k in USOS]; ML.recompile_material(m)
        E.save_loaded_asset(m, False); return m
    m = T.create_asset(nome, '/Game/Materiais', unreal.Material, unreal.MaterialFactoryNew()); no = lambda c, y, x=-700: ML.create_material_expression(m, c, x, y)
    if isinstance(base, unreal.Texture): b = no(unreal.MaterialExpressionTextureSample, 0); b.set_editor_property('texture', base); s = 'RGB'
    elif base: b = no(unreal.MaterialExpressionConstant3Vector, 0); b.set_editor_property('constant', unreal.LinearColor(*base)); s = ''
    else: b = no(unreal.MaterialExpressionVertexColor, 0); s = ''
    ML.connect_material_property(b, s, P.MP_BASE_COLOR)
    if brilho:
        k = no(unreal.MaterialExpressionConstant, 300); k.set_editor_property('r', brilho); x = no(unreal.MaterialExpressionMultiply, 250, -400); ML.connect_material_expressions(b, s, x, 'A'); ML.connect_material_expressions(k, '', x, 'B'); ML.connect_material_property(x, '', P.MP_EMISSIVE_COLOR)
    if molhado:
        n = no(unreal.MaterialExpressionNoise, 500); n.set_editor_property('scale', .006); n.set_editor_property('levels', 4); n.set_editor_property('output_min', .04); n.set_editor_property('output_max', .5); ML.connect_material_property(n, '', P.MP_ROUGHNESS)
    else: r = no(unreal.MaterialExpressionConstant, 500); r.set_editor_property('r', rugo); ML.connect_material_property(r, '', P.MP_ROUGHNESS)
    [m.set_editor_property(k, True) for k in USOS]; ML.recompile_material(m); E.save_loaded_asset(m); return m
def grade():      # a primeira loja, que ficou de cenario dos filmes; a do jogo sai de Rules/Planta.h (mercado.py)
    return ['H.L.L...M...L.L..', 'L.....#.M.#......', '..###.#...#L###.L', 'H.###.#LL.#.###.H', '...LH...M...HL..L', 'L.L.MM..M..MML...', '..###..###.H###.L', '..###H.###..###..', '........H.....L..', '.E....##.##.....L', '....H..LM.L.H...H']
def montar():
    for z in (os.path.join(RAIZ, 'Modelos', n) for n in ('Sons.zip', 'Sons4.zip', 'Sons5.zip', 'Falas.zip')):   # muitos arquivos pequenos viajam juntos
        if os.path.exists(z): zipfile.ZipFile(z).extractall(os.path.dirname(z)); os.remove(z)
    QUATRO = ('Guaxinim', 'Chonky', 'Sneaky', 'Sparky')
    if any(velho(n) for n in QUATRO):      # corpo novo: esqueleto, clipes, fios e ligacao velhos saem juntos, senao o pelo fica para tras
        if E.does_asset_exist('/Game/Mapas/Prova'): L.load_level('/Game/Mapas/Prova')
        unreal.SystemLibrary.collect_garbage(); [E.delete_directory('/Game/Modelos/' + p + n) for n in QUATRO for p in ('', 'Pata')]
    loja, fis, gua, aco, man = importar('Loja'), importar('Fiscal'), importar('Guaxinim'), importar('Acougueiro'), importar('Manequim')
    pe_ = lambda l: next(m for m in l if isinstance(m, unreal.SkeletalMesh)); ossos = pe_(gua).skeleton; bichos = [gua] + [importar(n, ossos=ossos) for n in ('Chonky', 'Sneaky', 'Sparky')]
    for l in bichos: unreal.log('BICHO %s esqueleto %s' % (pe_(l).get_name(), 'certo' if pe_(l).skeleton == ossos else 'ERRADO ' + str(pe_(l).skeleton)))
    fios_ = [x for n, l in zip(QUATRO, bichos) for x in veste(n, pe_(l))]
    patas = [pe_(importar('Pata' + n, ossos=ossos)) for n in QUATRO]; [cores('Pata' + n, m) for n, m in zip(QUATRO, patas)]
    tex = {a.get_name(): a for a in loja if isinstance(a, unreal.Texture2D)}; unreal.log('TEXTURAS %s' % sorted(tex))
    ach = lambda s: next(t for n, t in tex.items() if s in n)
    if not E.does_asset_exist('/Game/Materiais/MPC_Loja'):
        q = T.create_asset('MPC_Loja', '/Game/Materiais', unreal.MaterialParameterCollection, unreal.MaterialParameterCollectionFactoryNew()); z = unreal.CollectionScalarParameter(); z.set_editor_property('parameter_name', 'Energia'); z.set_editor_property('default_value', 1.); q.set_editor_property('scalar_parameters', [z]); E.save_loaded_asset(q)
    mats = {'cor': material('M_HM_Cor', None, .55), 'rotulo': material('M_HM_Rotulo', ach('Rotulo'), .38), 'placa': material('M_HM_Placa', ach('Placa'), .5, .6), 'luz': material('M_HM_Luz', None, .5, 14)}
    pele = material('M_Pele', None, .5); mpiso = material('M_HM_PisoMolhado', None, .3, molhado=True); poca = material('M_HM_Sangue', (.03, .0015, .002), .06); par = material('M_HM_Parede', (.045, .05, .055), .75); teto = material('M_HM_Teto', (.012, .013, .016), .85); viga = material('M_HM_Viga', (.03, .032, .036), .5); noite = material('M_HM_Janela', (.05, .13, .3), .2, 1.2)
    pelo = E.load_asset('/Game/Materiais/M_Equipe') if E.does_asset_exist('/Game/Materiais/M_Equipe') else None
    if not pelo:   # so o vermelho do moletom troca de cor: cada parceiro veste a sua
        pelo = T.create_asset('M_Equipe', '/Game/Materiais', unreal.Material, unreal.MaterialFactoryNew()); no = lambda c, y, x=-700: ML.create_material_expression(pelo, c, x, y)
        vc = no(unreal.MaterialExpressionVertexColor, 0); tin = no(unreal.MaterialExpressionVectorParameter, 250); tin.set_editor_property('parameter_name', 'Tinta'); tin.set_editor_property('default_value', unreal.LinearColor(1, .08, .1, 1))
        cu = no(unreal.MaterialExpressionCustom, 100, -350); ent = []
        for q in ('C', 'T'): e = unreal.CustomInput(); e.set_editor_property('input_name', q); ent.append(e)
        cu.set_editor_property('inputs', ent); cu.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT3); cu.set_editor_property('code', 'float m = saturate((C.r*.38 - max(C.g, C.b))*45); return lerp(C, T*C.r*1.15, m);')
        ML.connect_material_expressions(vc, '', cu, 'C'); ML.connect_material_expressions(tin, '', cu, 'T'); ML.connect_material_property(cu, '', P.MP_BASE_COLOR)
        ru = no(unreal.MaterialExpressionConstant, 500); ru.set_editor_property('r', .55); ML.connect_material_property(ru, '', P.MP_ROUGHNESS); pelo.set_editor_property('used_with_skeletal_mesh', True); ML.recompile_material(pelo); E.save_loaded_asset(pelo)
    pend = importar('Pendurado'); promo = importar('Promotora')
    # as seis criaturas: cada slot com o seu material. O MartStage acha malha e clipes pelo nome da pasta. O Carrinho fechado tem de ser igual ao comum: ferro e plastico dele sao os da loja
    bri, cou, tec = material('M_HM_BichoBrilho', None, .08), material('M_HM_BichoCouro', None, .42), material('M_HM_BichoTecido', None, .8); novos = []
    for nome in ('Vigia', 'Caixa', 'Carrinho', 'Faxineiro', 'Repositor', 'Ninhada'):
        if not os.path.exists(os.path.join(RAIZ, 'Modelos', nome + '.glb')): unreal.log_warning('MONSTRO %s: falta o GLB' % nome); continue
        l = importar(nome); m = pe_(l); novos.append(l); por_slot = {'carne': pele, 'dente': bri, 'olho': bri, 'luz': mats['luz'], 'molhado': bri, 'tecido': tec, 'couro': cou, 'papel': tec, **({'molhado': mats['cor'], 'couro': mats['cor']} if nome == 'Carrinho' else {})}
        partes = unreal.Array(unreal.SkeletalMaterial)
        for q in m.get_editor_property('materials'):
            s = str(q.get_editor_property('material_slot_name')).lower() + (q.material_interface.get_name().lower() if q.material_interface else ''); k = q.copy(); k.set_editor_property('material_interface', next((x for n, x in por_slot.items() if n in s), pele)); partes.append(k)
        m.set_editor_property('materials', partes); E.save_loaded_asset(m, False); unreal.log('MONSTRO %s: %d partes, clipes %s' % (nome, len(partes), sorted(a.get_name() for a in l if isinstance(a, unreal.AnimSequence))))
    S = {}
    for a in loja + importar('Lanterna') + importar('Corrente'):
        if not isinstance(a, unreal.StaticMesh): continue
        n = a.get_name().replace('SM_', '')
        for i, sm in enumerate(a.get_editor_property('static_materials')):
            s = str(sm.get_editor_property('material_slot_name')).lower() + (sm.material_interface.get_name().lower() if sm.material_interface else ''); a.set_material(i, mpiso if n == 'Piso' else poca if n in ('Poca', 'Rastro') else next((m for k, m in mats.items() if k in s), mats['cor']))
        E.save_loaded_asset(a); S[n] = a
    # a mao da lanterna em primeira pessoa (mao.py): pelo em malha, borracha fosca e a poeira do facho
    pega = {q.get_name().replace('SM_', ''): q for n in ['MaoLanterna'] + ['Mao%d' % i for i in range(4)] for q in importar(n) if isinstance(q, unreal.StaticMesh)}
    for n, q in pega.items():
        for i, sm in enumerate(q.get_editor_property('static_materials')): q.set_material(i, mats['luz'] if n == 'MaoLente' else material('M_LAN_Borracha', None, .52) if n in ('MaoCorpo', 'MaoBotao') else material('M_LAN_Pelo', None, .85))
        E.save_loaded_asset(q)
    pega = [pega[n] for n in ['MaoCorpo', 'MaoBotao', 'MaoLente', 'MaoPoeira'] + ['MaoPunho%d' % i for i in range(4)] + ['MaoPolegar%d' % i for i in range(4)]]; unreal.log('MAO %d pecas' % len(pega))
    unreal.log('PECAS %d' % len(S))
    if E.does_asset_exist(MAPA): L.load_level(MAPA); A.destroy_actors(A.get_all_level_actors())
    else: L.new_level(MAPA)
    cubo = E.load_asset('/Engine/BasicShapes/Cube')
    def por(n, x, y, z=0, yaw=0, r=0, p=0, k=1., pasta='Loja'):
        a = A.spawn_actor_from_object(S[n], V(x, y, z)); a.set_actor_rotation(R(yaw, p, r), False); a.set_actor_scale3d(V(k, k, k)); a.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); a.set_actor_label(n); a.set_folder_path(pasta); return a   # quem barra e a grade (MartStage)
    def caixa(x, y, z, w, d, h, m, n):
        a = A.spawn_actor_from_object(cubo, V(x, y, z)); a.set_actor_scale3d(V(w/100, d/100, h/100)); a.static_mesh_component.set_material(0, m); a.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); a.set_actor_label(n); a.set_folder_path('Predio'); return a
    # predio: 36 x 28 m, x -1800..1800, y -1200..1600, pe direito 5 m
    por('Piso', 0, 200, pasta='Predio'); caixa(0, 200, 505, 3600, 2800, 10, teto, 'Teto')
    caixa(-1805, 200, 250, 10, 2800, 500, par, 'ParedeEsq'); caixa(1805, 200, 250, 10, 2800, 500, par, 'ParedeDir'); caixa(0, -1205, 250, 3600, 10, 500, par, 'Fundo'); caixa(0, 1605, 430, 3600, 10, 140, par, 'FrenteAlta'); caixa(0, 1605, 25, 3600, 10, 50, par, 'FrenteBaixa')
    for x in range(-1600, 1601, 400): caixa(x, 1604, 205, 380, 4, 310, noite, 'Vidro'); caixa(x-200, 1598, 205, 18, 20, 310, viga, 'Montante')
    for y in range(-1000, 1601, 400): caixa(0, y, 478, 3600, 18, 40, viga, 'Viga')
    for x in (-1100, 1100): caixa(x, 200, 440, 60, 2780, 45, viga, 'Duto')
    G = grade(); W = lambda i, j: (i*200-1600, j*200-1000); tem = lambda i, j: 0 <= i < 17 and 0 <= j < 11 and G[j][i] == '#'; jaula = {(0, 0)}
    for j in range(11):
        for i in range(17):
            c = G[j][i]; x, y = W(i, j)
            if c == '#':
                cima, baixo, lado = tem(i, j-1), tem(i, j+1), tem(i-1, j) or tem(i+1, j)
                if lado and (cima or baixo): por('Rack%d' % g.randrange(3), x, y, yaw=0 if cima else 180)
                else: por('RackDuplo%d' % g.randrange(2), x, y, yaw=0 if lado else 90)
            elif c == 'M': por('Grade', x, y)
            elif c == 'H' and (i, j) in jaula: por('Jaula', x, y)
            elif c == 'H': por('Esconderijo' if (i+j) % 2 else 'MesaPromo', x, y)   # um guaxinim agachado cabe embaixo
            elif (i, j) == (8, 3): por('Palete', x, y, k=.3)
    por('Gerador', 0, -285); por('Seguranca', -800, 545); por('Achados', 800, 570); por('Doca', -1793, 800, yaw=-90)
    d = por('DocaPorta', -1789, 800, yaw=-90); d.static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE); d.set_editor_property('tags', ['Doca'])
    for y in range(-600, 601, 200): por('Geladeira', -1755, y, yaw=-90)
    for x in (500, 700, 900, 1100, 1300): por('Geladeira', x, -1155)
    for y in range(200, 1001, 200): por('Geladeira', 1755, y, yaw=90)
    for x in (-1100, -900, -700, -500): por('Acougue', x, -1140)
    for y in (-700, -500, -300, -100): por('Padaria', 1740, y, yaw=90)
    por('PlacaAcougue', -900, -1194, 300); por('PlacaPadaria', 1794, -400, 270, yaw=90); por('Letreiro', 0, -1194, 235); por('PlacaSorria', -1794, 250, 290, yaw=-90)
    for k, x in enumerate((-1000, -600, 600, 1000, 1400)): por('Caixa', x, 1250); por('Aereo%d' % k, x, 1000 if k % 2 else 940, 300)
    for x, y in ((-1200, 1135), (0, 1135), (1200, 1135), (-600, -1125), (600, -1125)): por('Pilar', x, y, pasta='Predio')
    for x in range(-1600, 1601, 200): por('GradeLoja', x, 1112, pasta='Predio')
    for x, y, yaw, tomb in ((330, 1180, 200, 0), (200, 1420, 10, 0), (240, 1450, 14, 0)): por('Carrinho', x, y, 30 if tomb else 0, yaw, tomb)
    por('Cavalete', 60, 950, yaw=-20); por('Cavalete', -1250, 420, yaw=60); por('Rastro', 60, 420, yaw=180); por('Poca', 60, 420, k=1.5); por('Poca', -900, -1010, k=1.8); por('Rastro', -1600, -650, yaw=180); por('Poca', 1320, 30)
    for x, y, yaw in ((0, -180, 0), (-1780, 640, -60), (1780, 1100, 120)): por('Camera', x, y, 430, yaw).set_editor_property('tags', ['Vigia'])
    # camara fria: 5 x 8 m de chapa baixa, gelo no chao e cortina de tiras (as tiras sao do MartStage)
    gelo = material('M_HM_GeloEscuro', (.06, .10, .13), .07); chapa = material('M_HM_ChapaFria', (.09, .11, .125), .35)
    por_ = lambda *a: caixa(*a).set_folder_path('CamaraFria'); por_(1550, 300, .9, 500, 800, 1.8, gelo, 'Gelo'); por_(1550, 300, 270, 512, 812, 18, chapa, 'TetoFrio')
    for y in (-100, 700): por_(1550, y, 261, 512, 10, 34, chapa, 'Verga')
    for y in (0, 600): por_(1300, y, 261, 10, 200, 34, chapa, 'Verga')
    for y in (-100, 100, 500, 700): por_(1298, y, 130, 9, 9, 260, chapa, 'Batente')
    cone = E.load_asset('/Engine/BasicShapes/Cone')
    for k in range(34):
        c = g.uniform(8, 34); x, y = (g.uniform(1310, 1790), g.choice([-94, 694, g.uniform(-90, 690)])); a = A.spawn_actor_from_object(cone, V(x, y, 261-c/2)); a.set_actor_rotation(R(0, 0, 180), False); a.set_actor_scale3d(V(.03, .03, c/100)); a.static_mesh_component.set_material(0, gelo); a.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); a.set_actor_label('Pingente'); a.set_folder_path('CamaraFria')
    def escrito(x, y, z, yaw, t, tam, cor, pasta):
        a = A.spawn_actor_from_class(unreal.TextRenderActor, V(x, y, z)); a.set_actor_rotation(R(yaw), False); q = a.text_render; q.set_text(t); q.set_world_size(tam); q.set_horizontal_alignment(unreal.HorizTextAligment.EHTA_CENTER); q.set_vertical_alignment(unreal.VerticalTextAligment.EVRTA_TEXT_CENTER); q.set_text_render_color(unreal.Color(r=cor[0], g=cor[1], b=cor[2], a=255)); a.set_folder_path(pasta)
    for x, y, yaw, t in ((1550, -108, -90, 'CÂMARA FRIA  -18°C'), (1550, 708, 90, 'FECHE A CORTINA'), (1291, 0, 180, 'CÂMARA FRIA'), (1291, 600, 180, 'NÃO ENTRE SOZINHO')): escrito(x, y, 262, yaw, t, 26, (190, 225, 255), 'CamaraFria')
    # sala do Fiscal: atras do acougue, 5 x 5 m, duas entradas (as paredes que barram sao do MartStage, na mesma linha)
    azulejo = material('M_HM_SalaParede', (.075, .062, .038), .4); encardido = material('M_HM_SalaPiso', (.022, .018, .014), .18); sl = lambda *a: caixa(*a).set_folder_path('SalaFiscal'); ps = lambda n, x, y, z=0, **k: por(n, x, y, z, pasta='SalaFiscal', **k)
    sl(-1550, -950, .9, 500, 500, 1.8, encardido, 'PisoSala'); sl(-1550, -950, 337, 512, 512, 14, viga, 'TetoSala'); sl(-1550, -1198, 165, 500, 4, 330, azulejo, 'ParedeSala'); sl(-1798, -950, 165, 4, 500, 330, azulejo, 'ParedeSala')
    sl(-1300, -1050, 165, 12, 300, 330, azulejo, 'ParedeSala'); sl(-1400, -700, 165, 200, 12, 330, azulejo, 'ParedeSala'); sl(-1750, -700, 165, 100, 12, 330, azulejo, 'ParedeSala')
    sl(-1300, -800, 312, 14, 200, 38, viga, 'VergaSala'); sl(-1600, -700, 312, 200, 14, 38, viga, 'VergaSala')
    for x, y in ((-1300, -900), (-1300, -704), (-1500, -700), (-1700, -700)): sl(x, y, 165, 16, 16, 330, viga, 'BatenteSala')
    ps('MesaFiscal', -1400, -1155); ps('QuadroFiscal', -1405, -1194, 128); ps('Varal', -1322, -1010, yaw=90); ps('Apreendidos', -1776, -800, yaw=-90)
    figura = lambda n: next(a for a in importar(n, 'png') if isinstance(a, unreal.Texture2D)); fotos_ = [figura('Cracha%d' % i) for i in range(1, 6)]; chapa_ = E.load_asset('/Engine/BasicShapes/Plane')
    for i, (x, z) in enumerate(((-76, 20), (-38, 12), (0, 22), (38, 10), (76, 20))):   # FOTOS em loja.py
        a = A.spawn_actor_from_object(chapa_, V(-1405+x, -1188, 128+z+21)); a.set_actor_rotation(R(0, 0, 90), False); a.set_actor_scale3d(V(.26, .41, 1)); a.static_mesh_component.set_material(0, material('M_Foto%d' % (i+1), fotos_[i], .5)); a.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); a.set_actor_label('Foto%d' % (i+1)); a.set_folder_path('SalaFiscal')
    escrito(-1291, -800, 312, 0, 'SALA DO FISCAL', 24, (255, 70, 50), 'SalaFiscal'); escrito(-1600, -691, 312, 90, 'SÓ FUNCIONÁRIOS', 22, (255, 70, 50), 'SalaFiscal')
    escrito(-1794, -1000, 64, 0, 'IIII  IIII  IIII  II', 15, (120, 100, 70), 'SalaFiscal'); escrito(-1600, -1194, 52, 90, 'ELE CONTA A GENTE TODA NOITE', 9, (120, 100, 70), 'SalaFiscal'); ps('Poca', -1430, -830, k=1.3)
    try:
        nev = A.spawn_actor_from_class(unreal.LocalFogVolume, V(1550, 300, 40)); nev.set_actor_scale3d(V(.75, 1.1, .5)); nev.set_folder_path('CamaraFria'); nc = nev.get_component_by_class(unreal.LocalFogVolumeComponent)
        for k, v in (('radial_fog_extinction', .55), ('height_fog_extinction', .9), ('height_fog_falloff', 900.), ('fog_albedo', unreal.LinearColor(.62, .8, 1, 1))): nc.set_editor_property(k, v)
    except Exception as e: unreal.log_warning('NEVOA %s' % e)
    # luz
    def ponto(x, y, z, cor, i, r=900, som=True):
        a = A.spawn_actor_from_class(unreal.PointLight, V(x, y, z)); c = a.point_light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_light_color(unreal.LinearColor(*cor)); c.set_intensity(i); c.set_attenuation_radius(r); c.set_editor_property('source_radius', 12.); c.set_cast_shadows(som); a.set_folder_path('Luzes'); return a
    # com energia: fileiras de fluorescentes, claro de verdade. Tudo com a etiqueta Rede apaga junto; o que sobra (sem etiqueta) e um escuro que da para adivinhar, nao para enxergar
    rede = lambda a: (a.set_editor_property('tags', ['Rede']), a)[1]; frio_ = (.74, .96, .86); mortas = {(-600, -200), (1400, 300), (1000, 1300), (-1300, 1300)}
    for i, x in enumerate((-1300, -600, 0, 600, 1000, 1400)):
        for k, y in enumerate((-800, -200, 300, 700, 1300)):
            if (x, y) == (-1300, -800): continue   # a sala do Fiscal tem teto proprio
            if (x, y) in mortas: por('LampadaOff', x, y, 380, r=g.choice([0, 9, 16])); continue
            rede(por('LampadaOn', x, y, 380)); rede(ponto(x, y, 362, frio_, 1050, 1000, (i+k) % 2 == 0))
    for x in (-1300, -500, 500, 1300):
        for y in (-650, 0, 700): rede(ponto(x, y, 330, (.5, .66, .6), 300, 1100, (x, y) == (-1300, -650)))   # preenchimento
    for y in (-600, 0, 450): rede(ponto(-1660, y, 130, (.45, .85, 1), 560, 450, False)); ponto(-1660, y, 130, (.45, .85, 1), 150, 420, False)
    for y in (350, 850): rede(ponto(1660, y, 130, (.45, .85, 1), 560, 450, False)); ponto(1660, y, 130, (.45, .85, 1), 120, 420, False)
    for x in (650, 1150): rede(ponto(x, -1060, 130, (.45, .85, 1), 560, 450, False)); ponto(x, -1060, 130, (.45, .85, 1), 120, 420, False)
    rede(ponto(1640, -400, 150, (1, .55, .2), 1200, 600, False)); rede(ponto(0, -900, 330, (1, .62, .25), 1500))
    for y in (100, 500): rede(ponto(1520, y, 236, (.36, .70, 1), 330, 620))
    ponto(1640, 300, 200, (.3, .6, 1), 120, 520, False)
    # sobra no apagao: emergencia vermelha, os monitores e a rua pelo vidro
    for x, y, z, i in ((-900, -1000, 260, 420), (-1640, 820, 330, 420), (1500, -950, 300, 260)): ponto(x, y, z, (1, .07, .035), i, 800)
    for x, y in ((-1300, 300), (600, 300), (1400, -200)): ponto(x, y, 330, (.25, .4, .75), 24, 1100, False)   # luar: da para achar a parede
    ponto(-800, 610, 130, (.3, 1, .55), 380, 420, False); [a.set_folder_path('SalaFiscal') for a in (ponto(-1420, -900, 285, (1, .05, .03), 1500, 700), ponto(-1452, -1120, 104, (1, .6, .28), 90, 260, False))]
    ponto(0, -330, 200, (1, .62, .25), 420, 420)
    for x in (-1200, 0, 1200): ponto(x, 1520, 260, (.22, .42, 1), 900, 1200)
    # sujeira: o mercado fechou no meio de alguma coisa
    itens = [n for n in sorted(S) if n.startswith('Item')]
    for _ in range(70):
        i, j = g.randrange(17), g.randrange(11)
        if G[j][i] != '#' and (i, j) not in jaula: x, y = W(i, j); por(g.choice(itens), x+g.uniform(-85, 85), y+g.uniform(-85, 85), 3, g.uniform(0, 360), r=g.choice([90, 90, -90, 0]), k=g.uniform(.8, 1.1), pasta='Sujeira')
    # elenco: o MartStage (C++) mostra guaxinins, Fiscal, itens e som durante o jogo
    def translucido(nome, liga):
        p = '/Game/Materiais/' + nome
        if E.does_asset_exist(p): return E.load_asset(p)
        m = T.create_asset(nome, '/Game/Materiais', unreal.Material, unreal.MaterialFactoryNew()); liga(m, lambda c, x, y: ML.create_material_expression(m, c, x, y)); ML.recompile_material(m); E.save_loaded_asset(m); return m
    def bafo(m, no):   # bola de vapor: cheia no meio, some na borda
        m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
        c = no(unreal.MaterialExpressionConstant3Vector, -400, 0); c.set_editor_property('constant', unreal.LinearColor(9., 10., 11.)); ML.connect_material_property(c, '', P.MP_EMISSIVE_COLOR)
        s = no(unreal.MaterialExpressionScalarParameter, -700, 300); s.set_editor_property('parameter_name', 'Forca'); s.set_editor_property('default_value', .4)
        x = no(unreal.MaterialExpressionCustom, -400, 300); e = unreal.CustomInput(); e.set_editor_property('input_name', 'F'); x.set_editor_property('inputs', [e]); x.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT1); x.set_editor_property('code', 'float d = abs(dot(Parameters.WorldNormal, Parameters.CameraVector)); return saturate(d*d*sqrt(F)*1.1);')
        unreal.log('BAFO %s %s' % (ML.connect_material_expressions(s, '', x, 'F'), ML.connect_material_property(x, '', P.MP_OPACITY)))
    def plastico(m, no):   # leitoso, deixa passar vulto e luz
        m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property('two_sided', True); m.set_editor_property('translucency_lighting_mode', unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING); m.set_editor_property('used_with_instanced_static_meshes', True)
        c = no(unreal.MaterialExpressionConstant3Vector, -400, 0); c.set_editor_property('constant', unreal.LinearColor(.16, .22, .25)); ML.connect_material_property(c, '', P.MP_BASE_COLOR)
        for v, pr, y in ((.18, P.MP_ROUGHNESS, 200), (.62, P.MP_OPACITY, 300)): k = no(unreal.MaterialExpressionConstant, -400, y); k.set_editor_property('r', v); ML.connect_material_property(k, '', pr)
    def agua(m, no):   # agua preta de enchente: quase espelho, com ondinhas
        c = no(unreal.MaterialExpressionConstant3Vector, -400, -100); c.set_editor_property('constant', unreal.LinearColor(.006, .010, .010)); ML.connect_material_property(c, '', P.MP_BASE_COLOR); r = no(unreal.MaterialExpressionConstant, -400, 60); r.set_editor_property('r', .035); ML.connect_material_property(r, '', P.MP_ROUGHNESS)
        w = no(unreal.MaterialExpressionWorldPosition, -900, 250); t = no(unreal.MaterialExpressionTime, -900, 400); x = no(unreal.MaterialExpressionCustom, -500, 300); e = []
        for q in ('W', 'T'): k = unreal.CustomInput(); k.set_editor_property('input_name', q); e.append(k)
        x.set_editor_property('inputs', e); x.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT3); x.set_editor_property('code', 'float2 p = W.xy*.03; float a = cos(p.x*1.7+T*1.1)+.6*cos(p.y*2.9-T*1.7+p.x), b = cos(p.y*1.9-T*1.3)+.6*cos(p.x*3.1+T*1.5+p.y); return normalize(float3(a*.035, b*.035, 1));')
        ML.connect_material_expressions(w, '', x, 'W'); ML.connect_material_expressions(t, '', x, 'T'); ML.connect_material_property(x, '', P.MP_NORMAL)
    def olho_(m, no):   # olho de bicho devolvendo a luz
        m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT); c = no(unreal.MaterialExpressionConstant3Vector, -400, 0); c.set_editor_property('constant', unreal.LinearColor(26., 21., 11.)); ML.connect_material_property(c, '', P.MP_EMISSIVE_COLOR)
    cena = unreal.load_class(None, '/Script/DeuBicho.MartStage'); modo = unreal.load_class(None, '/Script/DeuBicho.MartGameMode')
    if not cena or not modo: raise RuntimeError('Modulo C++ DeuBicho nao carregado: abra DeuBicho.uproject e compile')
    som = {n: importar(n, 'wav')[0] for n in ('Ambiente', 'Perseguicao', 'Respiro', 'Grito', 'Passo', 'Pega', 'Baque', 'Lata', 'Chamada', 'Assobio', 'Arrasto')}
    for n in ('Ambiente', 'Perseguicao', 'Respiro', 'Assobio'): som[n].set_editor_property('looping', True); E.save_loaded_asset(som[n])
    lacos = ('RodaCarrinho', 'RespiraDentro', 'Zumbido', 'FiscalPerto', 'TemaToca', 'TemaDom', 'Tensao1', 'Tensao2', 'Tensao3', 'CamaEscuro', 'EstagiarioCantarola', 'CorrenteArrasta', 'AguaSobe', 'ChuvaTelhado', 'JingleOferta', 'TemaVan', 'TemaFuga', 'GeladeiraZumbido', 'VanMotor', 'VanRadio', 'ChuvaLeve', 'PneuMolhado', 'CidadeLonge')
    extra = sorted(f[:-4] for f in os.listdir(os.path.join(RAIZ, 'Modelos')) if f.endswith('.wav') and f[:-4] not in som); barulho = {n: importar(n, 'wav')[0] for n in extra}
    for n in lacos: barulho[n].set_editor_property('looping', True); E.save_loaded_asset(barulho[n])
    def clipes(l, pre, nomes): s = [a for a in l if isinstance(a, unreal.AnimSequence)]; return [(pre + n, min((a for a in s if a.get_name().endswith(n)), key=lambda a: len(a.get_name()))) for n in nomes]
    cl = clipes(gua, '', ('Parado', 'FurtivoParado', 'Andar', 'Correr', 'Furtivo', 'Ar', 'Caido', 'Rastejar', 'Cair', 'Levantar', 'Pegar', 'PegarPrateleira', 'Apanhar', 'Mancar', 'Cocar', 'Tremer', 'Ofegar', 'Segurar', 'Puxado')) + clipes(fis, 'F_', ('Andar', 'Correr', 'Procurar', 'Perceber', 'Bote', 'Quadrupede', 'Espiar', 'Tropecar', 'Arrastar', 'Debrucar', 'Agarrar', 'ProtegerOlhos', 'Incomodo', 'Rebocar', 'Grade', 'BaterGrade', 'Imovel')) + clipes(aco, 'A_', ('Andar', 'Trabalhar', 'Escutar', 'Tatear', 'Golpe')) + clipes(promo, 'P_', ('Parada', 'Andar', 'Oferecer', 'Gritar', 'Sorrir')) + clipes(pend, 'T_', ('Parado', 'Andar', 'Descer', 'Agarrar')) + clipes(importar('Dom'), 'D_', ('Sentado', 'Falar1', 'Falar2', 'Cheirar', 'Risada')) + clipes(man, 'M_', ('Pose0', 'Pose1', 'Pose2', 'Pose3', 'Pose4', 'Pose5', 'Assomar', 'Golpe', 'Andar'))
    FILME = ('AbrirPorta', 'Acenar', 'AjustarMochila', 'Alongar', 'Apontar', 'BaterLanterna', 'Beliscar', 'Comemorar', 'Congelar', 'CruzarBracos', 'Digitar', 'Dirigir', 'EmpurrarMala', 'Encantado', 'Espiar', 'FalarBravo', 'FalarCalmo', 'Joelhos', 'JoelhosGrito', 'LevantarMao', 'MaoCentro', 'Negar', 'OlharTras', 'PassoDramatico', 'Rir', 'RirSentado', 'Sacolejo', 'Sentado', 'VerLanterna')   # atuacao; quem ainda nao existe no GLB fica de fora e o filme avisa
    tem_ = {a.get_name() for a in gua if isinstance(a, unreal.AnimSequence)}; cl += clipes(gua, '', [n for n in FILME if any(t.endswith(n) for t in tem_)]); unreal.log('CLIPES DO FILME faltam %s' % [n for n in FILME if not any(t.endswith(n) for t in tem_)])
    MENU_ = ('Menu0', 'Menu1', 'Menu2', 'Menu3'); cl += clipes(gua, '', [n for n in MENU_ if any(t.endswith(n) for t in tem_)]); do_f = {a.get_name() for a in fis if isinstance(a, unreal.AnimSequence)}   # tela inicial: o Fiscal toca o ciclo inteiro num clipe so; as quatro partes entram se ele faltar
    f_menu = [n for n in ('Menu',) if any(t.endswith(n) for t in do_f)] or [n for n in ('MenuEspreita', 'MenuMao', 'MenuVira', 'MenuRecua') if any(t.endswith(n) for t in do_f)]; cl += clipes(fis, 'F_', f_menu); unreal.log('CLIPES DO MENU %s' % [n for n, _ in cl if 'Menu' in n])
    vest = {q.get_name(): q for q in importar('Titulo')}
    # pecas dos filmes: a van, a cozinha e a rua. Cada GLB tem o seu atlas
    def vidro_(m, no):
        m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property('two_sided', True); m.set_editor_property('translucency_lighting_mode', unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
        c = no(unreal.MaterialExpressionConstant3Vector, -400, 0); c.set_editor_property('constant', unreal.LinearColor(.02, .03, .035)); ML.connect_material_property(c, '', P.MP_BASE_COLOR)
        for v, pr, y in ((.06, P.MP_ROUGHNESS, 200), (.16, P.MP_OPACITY, 300)): k = no(unreal.MaterialExpressionConstant, -400, y); k.set_editor_property('r', v); ML.connect_material_property(k, '', pr)
    def ceu_(tex):   # sem luz, senao fica preto: o mesmo truque do TiCeu
        def liga(m, no):
            m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT); m.set_editor_property('two_sided', True); b = no(unreal.MaterialExpressionTextureSample, -700, 0); b.set_editor_property('texture', tex); k = no(unreal.MaterialExpressionConstant, -700, 300); k.set_editor_property('r', 9.)
            x = no(unreal.MaterialExpressionMultiply, -350, 100); ML.connect_material_expressions(b, 'RGB', x, 'A'); ML.connect_material_expressions(k, '', x, 'B'); ML.connect_material_property(x, '', P.MP_EMISSIVE_COLOR)
        return liga
    asfalto_ = E.load_asset('/Game/Materiais/M_TI_Asfalto') if E.does_asset_exist('/Game/Materiais/M_TI_Asfalto') else mpiso
    FS = {}
    for glb in ('Van', 'Cozinha', 'Rua', 'Patio'):
        if not os.path.exists(os.path.join(RAIZ, 'Modelos', glb + '.glb')): unreal.log_warning('FALTA %s.glb' % glb); continue
        l = importar(glb); tg = {q.get_name(): q for q in l if isinstance(q, unreal.Texture2D)}; acha = lambda s: next((t for n, t in tg.items() if s in n), None); mf = {'cor': mats['cor'], 'luz': mats['luz']}
        for k, s in (('rotulo', 'otulo'), ('placa', 'laca')): mf[k] = material('M_FL_%s_%s' % (glb, k), acha(s), .55) if acha(s) else mats['cor']
        for m in l:
            if not isinstance(m, unreal.StaticMesh): continue
            n = m.get_name().replace('SM_', '')
            for i, sm in enumerate(m.get_editor_property('static_materials')): s = str(sm.get_editor_property('material_slot_name')).lower() + (sm.material_interface.get_name().lower() if sm.material_interface else ''); m.set_material(i, translucido('M_FL_Vidro', vidro_) if 'Vidro' in n else translucido('M_FL_Ceu', ceu_(acha('laca'))) if n == 'PatioCeu' else asfalto_ if n == 'PatioChao' else next((x for k, x in mf.items() if k in s), mats['cor']))
            E.save_loaded_asset(m); FS[n] = m
    # o oco da arvore (oco.py): as figuras vem num PNG com o conteudo no nome, porque a Unreal guarda a textura velha quando o nome nao muda
    pngs = [f[:-4] for f in os.listdir(os.path.join(RAIZ, 'Modelos')) if f.startswith('OcoFiguras_') and f.endswith('.png')]
    if not pngs or not os.path.exists(os.path.join(RAIZ, 'Modelos', 'Oco.glb')): raise RuntimeError('FALTA Oco.glb ou OcoFiguras_*.png em Modelos')
    png = max(pngs, key=lambda f: os.path.getmtime(os.path.join(RAIZ, 'Modelos', f + '.png'))); mo_ = dict(mats, placa=material('M_' + png, next(q for q in importar(png, 'png') if isinstance(q, unreal.Texture2D)), .8))
    for m in importar('Oco'):
        if not isinstance(m, unreal.StaticMesh): continue
        n = m.get_name().replace('SM_', '')
        for i, sm in enumerate(m.get_editor_property('static_materials')): s = str(sm.get_editor_property('material_slot_name')).lower() + (sm.material_interface.get_name().lower() if sm.material_interface else ''); m.set_material(i, next((x for k, x in mo_.items() if k in s), mats['cor']))
        if n == 'OcoChuva':   # translucido nao desenha com Nanite; o risco que cai e o mesmo da tela inicial, que titulo.py cria
            z = m.get_editor_property('nanite_settings'); z.set_editor_property('enabled', False); m.set_editor_property('nanite_settings', z)
            if E.does_asset_exist('/Game/Materiais/M_TI_Chuva1'): m.set_material(0, E.load_asset('/Game/Materiais/M_TI_Chuva1'))
            else: m.set_material(0, translucido('M_FL_Vidro', vidro_)); unreal.log_warning('OCO chuva sem M_TI_Chuva1: rode mapa.py outra vez')
        E.save_loaded_asset(m); FS[n] = m
    unreal.log('FILME pecas %s' % sorted(FS))
    a = A.spawn_actor_from_class(cena, V(0, 0, 0)); a.set_actor_label('MartStage'); a.set_editor_property('pieces', list(FS.values())); a.set_editor_property('piece_names', list(FS))
    for k, v in dict(breeds=[pe_(l) for l in bichos], paws=patas, furs=fios_, hair=material_pelo(), noises=list(barulho.values()), noise_names=extra, raccoon=next(m for m in gua if isinstance(m, unreal.SkeletalMesh)), clips=[a for _, a in cl], clip_names=[n for n, _ in cl], cage_door=S['JaulaPorta'], cart=S['Carrinho'], torch=S['Lanterna'], lantern=S['LanternaMao'], grips=pega, shine=translucido('M_HM_OlhoBicho', olho_), water=translucido('M_HM_Agua', agua), locker=S['Armario'], locker_door=S['ArmarioPorta'], carton=S['CaixaPapelao'], breath=som['Respiro'], thud=som['Baque'], clang=som['Lata'], chime=som['Chamada'], badges=fotos_, logo=figura('MenuLogo'), studio=figura('MenuGateon'), chain_link=S.get('Elo'), shackle=S.get('Algema'), coil=S.get('RoloCorrente'), paper=figura('MenuCupom'), icons=[figura('MenuIcone%d' % i) for i in range(6)], wardrobe=[vest[n] for n in ('SM_TiBone', 'SM_TiOculos', 'SM_TiFones')], cards=[figura('MenuModo%d' % i) for i in range(4)], food=[S[n] for n in sorted(S) if n.startswith('Item')], kit=S['Kit'], fuse=S['Fusivel'], door=S['Portas'], butcher=next(m for m in aco if isinstance(m, unreal.SkeletalMesh)), whistle=som['Assobio'], scrape=som['Arrasto'], fiscal=next(m for m in fis if isinstance(m, unreal.SkeletalMesh)), skin=pele, coat=pelo, promoter=pe_(promo), dangler=pe_(pend), slat=cubo, stain=S['Poca'], sign=S['Cavalete'], plastic=translucido('M_HM_PlasticoEscuro', plastico), cloud=E.load_asset('/Engine/BasicShapes/Sphere'), mist=translucido('M_HM_Vapor3', bafo), mannequin=next(m for m in man if isinstance(m, unreal.SkeletalMesh)), ambience=som['Ambiente'], chase=som['Perseguicao'], scream=som['Grito'], step=som['Passo'], pick=som['Pega']).items(): a.set_editor_property(k, v)
    try: a.set_editor_property('menu_icons', [figura('MenuIc%02d' % i) for i in range(1, 10)])   # Continuar ... Sair, na ordem de 05_Icones
    except Exception as e: unreal.log_warning('MENU icones: %s' % e)
    unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_world_settings().set_editor_property('default_game_mode', modo)
    f = A.spawn_actor_from_class(unreal.ExponentialHeightFog, V(0, 0, 0)); f.component.set_fog_density(.03); f.component.set_volumetric_fog(True)
    pp = A.spawn_actor_from_class(unreal.PostProcessVolume, V(0, 0, 0)); pp.set_editor_property('unbound', True); s = pp.get_editor_property('settings')
    for k, v in (('auto_exposure_method', unreal.AutoExposureMethod.AEM_MANUAL), ('auto_exposure_bias', 6.1), ('motion_blur_amount', 0.), ('vignette_intensity', .7), ('film_grain_intensity', .3), ('bloom_intensity', .55), ('color_saturation', unreal.Vector4(.8, .84, .82, 1)), ('color_contrast', unreal.Vector4(1.1, 1.1, 1.1, 1)), ('color_gain', unreal.Vector4(.96, 1.02, .98, 1))): s.set_editor_property('override_' + k, True); s.set_editor_property(k, v)
    pp.set_editor_property('settings', s); a = A.spawn_actor_from_class(unreal.PlayerStart, V(-1400, 800, 70)); a.set_actor_rotation(R(0), False)
    # cenarios da historia: longe do mercado, montados pela lista que toca.py mediu
    toca, dom = importar('Toca'), importar('Dom'); tt = {a.get_name(): a for a in toca if isinstance(a, unreal.Texture2D)}; at = lambda s: next((t for n, t in tt.items() if s in n), None)
    mt = {'cor': mats['cor'], 'luz': mats['luz'], 'rotulo': material('M_TC_Rotulo', at('otulo'), .6) if at('otulo') else mats['cor'], 'placa': material('M_TC_Placa', at('laca'), .6) if at('laca') else mats['cor']}
    TS = {}
    for m in toca:
        if not isinstance(m, unreal.StaticMesh): continue
        for i, sm in enumerate(m.get_editor_property('static_materials')):
            s = str(sm.get_editor_property('material_slot_name')).lower() + (sm.material_interface.get_name().lower() if sm.material_interface else ''); m.set_material(i, next((x for k, x in mt.items() if k in s), mt['cor']))
        E.save_loaded_asset(m); TS[m.get_name()] = m
    TS.update({'SM_'+n: m for n, m in FS.items()}); solto = {'SM_'+n for n in ('Geladeira', 'GeladeiraPorta', 'Ervilha', 'Moeda', 'Calculadora', 'Plano', 'PlanoVerso', 'Lista', 'Frigideira', 'Mochila')}   # quem poe estas em cena e o filme
    quem = {'Protagonista1': 0, 'Parceiro': 1, 'Avo': 2, 'Filhote1': 3, 'Filhote2': 4, 'Filhote3': 5, 'Dom': 6, 'Protagonista2': 7}; pe = lambda l: next(m for m in l if isinstance(m, unreal.SkeletalMesh)); vista = []
    for nome, c in json.load(open(os.path.join(RAIZ, 'Content', 'Python', 'cenarios.json'), encoding='utf-8')).items():
        o = V(*{'Toca': (0, 6000, 0), 'Dom': (3000, 6000, 0), 'Cozinha': (6000, 6000, 0), 'Rua': (12000, 6000, 0), 'Patio': (0, -12000, 0)}[nome]); em = lambda p: V(o.x+p[0], o.y+p[1], o.z+p[2]); pas = lambda a, r: (a.set_folder_path('Historia/' + nome), a.set_actor_label(r), a)[2]
        for p in c['pecas']:
            if p['peca'] in solto: continue
            a = pas(A.spawn_actor_from_object(TS[p['peca']], em(p['pos'])), p['peca']); a.set_actor_rotation(R(p['yaw']), False); a.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
            if p.get('etiqueta'): a.static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE); a.set_editor_property('tags', [p['etiqueta']])   # RuaAnda, PortaAut0...
            if str(p.get('etiqueta')).startswith('PortaAut') and 'SM_PortaAutVidro' in TS:   # a lamina de vidro anda com a folha
                q = pas(A.spawn_actor_from_object(TS['SM_PortaAutVidro'], em(p['pos'])), 'VidroDaPorta'); q.set_actor_rotation(R(p['yaw']), False); q.static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE); q.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); q.attach_to_actor(a, '', unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
            if p['peca'] in ('SM_PatioCeu', 'SM_RuaFundo', 'SM_OcoMata', 'SM_OcoMataVan', 'SM_OcoChuva'): a.static_mesh_component.set_cast_shadow(False)
        for p in c['personagens']:
            q = quem[p['quem']]; q = 1 if nome == 'Dom' and q == 7 else q; a = pas(A.spawn_actor_from_object(pe(dom if q == 6 else bichos[1] if p['quem'] == 'Filhote1' else gua), em(p['pos'])), p['quem']); a.set_actor_rotation(R(p['yaw']), False); a.set_actor_scale3d(V(p['escala'], p['escala'], p['escala'])); a.set_editor_property('tags', ['Elenco'] + (['DomGuaxin'] if q == 6 else []) + [str(q)])
        for p in c['luzes']: a = pas(ponto(*em(p['pos']).to_tuple(), p['cor'], p['forca_relativa']*(400 if nome in ('Rua', 'Patio') else 40), 2400 if nome in ('Rua', 'Patio') else 700, p['nome'] in ('PreenchimentoCamera', 'ChaveDom', 'Vela')), p['nome']); a.point_light_component.set_editor_property('source_radius', p['raio'])
        k = c['camera']; a = pas(A.spawn_actor_from_class(unreal.CameraActor, em(k['pos'])), 'Cam_' + nome); a.set_actor_rotation(R(k['yaw'], k['pitch']), False); a.camera_component.set_field_of_view(k['fov_horizontal_16x9']); a.set_editor_property('tags', [nome]); vista.append((nome, a))
    chao_ = caixa(3000, 6060, -6, 520, 420, 10, viga, 'ChaoDoDom'); chao_.set_folder_path('Historia/Dom')
    cams = vista; sys.path.insert(0, os.path.join(RAIZ, 'Content', 'Python')); import titulo; importlib.reload(titulo); import modos; importlib.reload(modos); modos.montar_modos(); cams.append(('Titulo', titulo.montar_titulo())); import mercado; importlib.reload(mercado); cams += mercado.montar_mercado(importar, material)
    for n, p, r in (('Entrada', (-150, 1540, 175), R(-74, -2)), ('Acougue', (-560, -560, 150), R(-118, 2)), ('Sala', (-1322, -722, 175), R(-128, -8)), ('SalaFora', (-760, -780, 150), R(-174, 1)), ('Corredor', (-1470, 1050, 120), R(-83, 2)), ('CamaraFria', (1120, 640, 95), R(-28, 2)), ('Dentro', (1350, 640, 85), R(-62, 2)), ('Planta', (0, 2050, 1500), R(-90, -47))): a = A.spawn_actor_from_class(unreal.CameraActor, V(*p)); a.set_actor_rotation(r, False); a.set_actor_label('Cam_' + n); a.camera_component.set_field_of_view(78); a.set_folder_path('Cameras'); cams.append((n, a))
    # versoes leves dos personagens para longe da camera (so refaz quando o modelo muda)
    SK = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
    for l in (*bichos, fis, aco, man, promo, dom, pend, *novos):
        m = pe(l)
        if SK.get_lod_count(m) < 3: unreal.log('LOD %s %s' % (m.get_name(), SK.regenerate_lod(m, 3, False, False))); E.save_loaded_asset(m)
    unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(V(30, 1290, 150), R(-91, -3)); A.set_selected_level_actors([]); L.editor_set_game_view(True); L.save_current_level(); unreal.log('MAPA OK atores=%d' % len(A.get_all_level_actors())); fotos(cams)
def fotos(cams):
    """uma foto por camera; espera a iluminacao assentar entre elas"""
    st = {'t': 0., 'k': 0}
    def tick(dt):
        st['t'] += dt
        if st['t'] < (12 if st['k'] == 0 else 7): return
        st['t'] = 0.
        if st['k'] == len(cams): [a.set_is_temporarily_hidden_in_editor(False) for a in A.get_all_level_actors()]; unreal.unregister_slate_post_tick_callback(h); unreal.log('FOTOS OK'); return
        n, c = cams[st['k']]; st['k'] += 1; [a.set_is_temporarily_hidden_in_editor(n == 'Planta') for a in A.get_all_level_actors() if a.get_actor_label() in ('Teto', 'Viga', 'Duto', 'FrenteAlta', 'TetoSala')]
        unreal.AutomationLibrary.take_high_res_screenshot(1600, 900, 'mapa_%s.png' % n, c)
    h = unreal.register_slate_post_tick_callback(tick)
montar()
