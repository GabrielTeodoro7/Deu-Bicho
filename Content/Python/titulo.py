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
    'pecas': [('TiCeuMenu', 0, 60, 0, 0, 1), ('TiChao', 0, 0, 0, 0, 1), ('TiLoja', 12.5, 27, 0, -50, 1), ('TiLetreiroMenu', 12.5, 27, 0, -50, 1), ('TiBalizas', 12.5, 27, 0, -50, 1), ('TiPoste', -1.55, 16, 0, 62, 1), ('TiPoste', -.9, 27, 0, 62, 1), ('TiPoste', -.2, 41, 0, 62, 1),
              ('TiChapa', -2.52, 3.25, 0, 4, 1), ('TiCarro', -.14, 3.12, 0, 82, 1.30), ('TiCaixa', .23, 2.42, 0, -26, .95), ('TiLata', .30, 1.98, 0, 14, .85), ('TiErvilha', .03, 1.98, .019, 0, 1), ('TiCorrente', 1.05, 2.50, 0, 0, 1),
              ('TiChuva0', 0, 0, 0, 0, 1), ('TiChuva1', 0, 0, 0, 0, 1), ('TiChuva2', 0, 0, 0, 0, 1), ('TiRespingo', 0, 0, .002, 0, 1)],
    'etiqueta': {'TiErvilha': 'TituloErvilha', 'TiLata': 'TituloLata', 'TiCarro': 'TituloCarrinho', 'TiCaixa': 'TituloCaixa', 'TiCorrente': 'TituloCorrente', 'TiChuva0': 'TituloChuva', 'TiChuva1': 'TituloChuva', 'TiChuva2': 'TituloChuva', 'TiRespingo': 'TituloChuva', 'TiLetreiroMenu': 'TituloLuz'},
    # camada: altura (m), segundos para cair, desvio lateral da queda (m), sorteio lateral a cada volta (m), brilho
    'chuva': [(1.7, .30, .10, .30, .22), (3.6, .56, .22, .70, .28), (11., 1.45, .70, 2.2, .30)],
    # Bandit, Chonky, Sneaky, Sparky: x, y, z, giro, escala, cor do moletom
    'bichos': [(-.20, 2.42, 0, 14, 1.04, (1., .08, .06)), (-.62, 2.40, 0, 18, .90, (.95, .55, .06)), (.17, 2.86, 0, 10, .98, (.12, .42, .16)), (.56, 2.24, 0, -24, .88, (.42, .16, .70))],
    # x, y, z, giro, escala, clipe, quadro da foto
    'fiscal': (.66, 3.66, 0, 26, 1.30, 'MenuEspreita', 0),
    'luzes': [('Lua', (.6, 8.5, 6.5), .5, (.35, .55, 1.), 95), ('ContraFrio', (-1.0, 4.3, 2.3), .25, (.34, .52, 1.), 9), ('ContraVerm', (2.9, 5.9, 2.9), .3, (1., .05, .035), 14), ('Neon', (9.2, 23.5, 5.6), .6, (1., .05, .04), 90), ('Loja', (9.0, 24.4, 1.9), .4, (1., .55, .22), 55), ('Poste', (-1.0, 15.7, 5.0), .15, (1., .56, .22), 26),
              ('Poca', (.04, 1.72, .16), .10, (1., .62, .28), .42), ('Frente', (-.7, .5, 1.35), .35, (1., .86, .74), 3.2)],
    'mao': (.05, 'LuzMao', (1., .66, .32), .42),       # luz da boca da lanterna: raio, nome, cor, forca
    'lanterna': ((-.13, 2.09, .20), (.25, -.40, -.88)),
    'veste': [[('TiOlhos0', 'cabeca'), ('TiLanterna', 'maoD')], [('TiOlhos1', 'cabeca'), ('TiBone', 'cabeca'), ('TiBiscoito', 'maoD')], [('TiOlhos2', 'cabeca'), ('TiOculos', 'cabeca')], [('TiOlhos3', 'cabeca'), ('TiFones', 'cabeca')]],
}
MENU_ORIGEM = (0, 30000, 0)
def montar_titulo(_=None):
    """refaz so a pasta Titulo do nivel aberto e devolve a camera"""
    import unreal, os
    E = unreal.EditorAssetLibrary; T = unreal.AssetToolsHelpers.get_asset_tools(); ML = unreal.MaterialEditingLibrary; P = unreal.MaterialProperty; V = unreal.Vector; A = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); X = unreal.MathLibrary
    RAIZ = unreal.SystemLibrary.get_project_directory(); lugar = lambda x, y, z: V(CENA_ORIGEM[0]+x*100, CENA_ORIGEM[1]-y*100, CENA_ORIGEM[2]+z*100); giro = lambda g, p=0: unreal.Rotator(roll=0, pitch=p, yaw=-g)
    def importar(nome):                                 # os bichos chegam por mapa.py, que prende os quatro no mesmo esqueleto
        d = '/Game/Modelos/' + nome; f = os.path.join(RAIZ, 'Modelos', nome + '.glb'); datas = [os.path.getmtime(os.path.join(p, x)) for p, _, l in os.walk(os.path.join(RAIZ, 'Content', 'Modelos', nome)) for x in l if x.endswith('.uasset')]
        if not datas or max(datas) < os.path.getmtime(f): t = unreal.AssetImportTask(); t.filename = f; t.destination_path = d; t.automated = True; t.replace_existing = True; t.save = True; T.import_asset_tasks([t])
        return [E.load_asset(a) for a in E.list_assets(d, True)]
    def material(nome, liga):
        p = '/Game/Materiais/' + nome
        if E.does_asset_exist(p): return E.load_asset(p)
        m = T.create_asset(nome, '/Game/Materiais', unreal.Material, unreal.MaterialFactoryNew()); liga(m, lambda c, y, x=-700: ML.create_material_expression(m, c, x, y)); m.set_editor_property('used_with_nanite', True); ML.recompile_material(m); E.save_loaded_asset(m); return m
    def num(m, no, v, prop, y): k = no(unreal.MaterialExpressionConstant, y); k.set_editor_property('r', v); ML.connect_material_property(k, '', prop)
    def de_textura(tex, rugo, brilho=0):
        def liga(m, no):
            b = no(unreal.MaterialExpressionTextureSample, 0); b.set_editor_property('texture', tex)
            if not brilho: ML.connect_material_property(b, 'RGB', P.MP_BASE_COLOR); num(m, no, rugo, P.MP_ROUGHNESS, 400); return
            m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT); k = no(unreal.MaterialExpressionConstant, 300); k.set_editor_property('r', brilho); x = no(unreal.MaterialExpressionMultiply, 100, -350); ML.connect_material_expressions(b, 'RGB', x, 'A'); ML.connect_material_expressions(k, '', x, 'B'); ML.connect_material_property(x, '', P.MP_EMISSIVE_COLOR)
        return liga
    def neon(m, no):                               # vermelho que continua vermelho: a lampada comum estoura em laranja
        m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT); b = no(unreal.MaterialExpressionConstant3Vector, 0); b.set_editor_property('constant', unreal.LinearColor(5.5, .09, .05)); ML.connect_material_property(b, '', P.MP_EMISSIVE_COLOR)
    def olho(m, no): b = no(unreal.MaterialExpressionVertexColor, 0); ML.connect_material_property(b, '', P.MP_BASE_COLOR); num(m, no, .07, P.MP_ROUGHNESS, 400)
    def asfalto(m, no):                            # poca lisa em mancha grande, brita aspera no resto
        c = no(unreal.MaterialExpressionConstant3Vector, 0); c.set_editor_property('constant', unreal.LinearColor(.013, .014, .017)); ML.connect_material_property(c, '', P.MP_BASE_COLOR)
        n = no(unreal.MaterialExpressionNoise, 400)
        for k, v in (('scale', .009), ('levels', 5), ('output_min', -.25), ('output_max', .75)): n.set_editor_property(k, v)
        s = no(unreal.MaterialExpressionClamp, 400, -400); s.set_editor_property('min_default', .05); s.set_editor_property('max_default', .62); ML.connect_material_expressions(n, '', s, ''); ML.connect_material_property(s, '', P.MP_ROUGHNESS)
    cena = importar('Titulo'); tx = {a.get_name(): a for a in cena if isinstance(a, unreal.Texture2D)}; ach = lambda s: next(t for n, t in tx.items() if s in n); atlas = ach('laca')
    mats = {'cor': E.load_asset('/Game/Materiais/M_HM_Cor'), 'luz': E.load_asset('/Game/Materiais/M_HM_Luz'), 'rotulo': material('M_TI_Rotulo', de_textura(ach('otulo'), .35)), 'placa': material('M_TI_Cartaz', de_textura(atlas, .8))}
    so = {'TiCeu': material('M_TI_Ceu', de_textura(atlas, 1, 9.)), 'TiChao': material('M_TI_Asfalto', asfalto)}; so['TiLetreiro'] = material('M_TI_Neon', neon); so.update({'TiOlhos%d' % k: material('M_TI_Olho', olho) for k in range(4)}); S = {}
    for a in cena:
        if not isinstance(a, unreal.StaticMesh): continue
        n = a.get_name().replace('SM_', '')
        for i, sm in enumerate(a.get_editor_property('static_materials')): s = str(sm.get_editor_property('material_slot_name')).lower() + (sm.material_interface.get_name().lower() if sm.material_interface else ''); a.set_material(i, so.get(n) or next((m for k, m in mats.items() if k in s), mats['cor']))
        E.save_loaded_asset(a); S[n] = a
    A.destroy_actors([a for a in A.get_all_level_actors() if str(a.get_folder_path()).split('/')[0] == 'Titulo'])
    def guarda(a, nome, *tags): a.set_folder_path('Titulo'); a.set_actor_label(nome); a.set_editor_property('tags', list(tags)); return a
    def malha(n, *tags):
        a = guarda(A.spawn_actor_from_object(S[n], lugar(0, 0, 0)), n, *tags); c = a.static_mesh_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        if n == 'TiCeu': c.set_cast_shadow(False)
        return a
    for n, x, y, z, g, k in CENA['pecas']: a = malha(n, *(['TituloLuz'] if n == 'TiLetreiro' else [])); a.set_actor_location_and_rotation(lugar(x, y, z), giro(g), False, False); a.set_actor_scale3d(V(k, k, k))
    def bicho(l, clipe, x, y, z, g, k, pele, *tags):
        a = guarda(A.spawn_actor_from_object(next(m for m in l if isinstance(m, unreal.SkeletalMesh)), lugar(x, y, z)), clipe, *tags); a.set_actor_rotation(giro(g), False); a.set_actor_scale3d(V(k, k, k)); c = a.skeletal_mesh_component; [c.set_material(i, pele) for i in range(c.get_num_materials())]; c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); return a, c
    def toca(c, l, clipe): s = min((q for q in l if isinstance(q, unreal.AnimSequence) and q.get_name().endswith(clipe)), key=lambda q: len(q.get_name())); c.override_animation_data(s, True, True, 0., 1.)
    gua, fis = importar('Guaxinim'), importar('Fiscal'); equipe = E.load_asset('/Game/Materiais/M_Equipe')
    for q, (x, y, z, g, k, cor) in enumerate(CENA['bichos']):
        n = 'MI_TI_Moletom%d' % q; p = '/Game/Materiais/' + n; mi = E.load_asset(p) if E.does_asset_exist(p) else T.create_asset(n, '/Game/Materiais', unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); ML.set_material_instance_parent(mi, equipe); ML.set_material_instance_vector_parameter_value(mi, 'Tinta', unreal.LinearColor(*cor, 1)); E.save_loaded_asset(mi)
        a, c = bicho([gua, importar('Chonky'), importar('Sneaky'), importar('Sparky')][q], 'Titulo%d' % q, x, y, z, g, k, mi, 'TituloBicho', 'Heroi%d' % q)
        for n, osso in CENA['veste'][q]:                   # ainda na pose parada: a peca foi desenhada no espaco do modelo
            r = X.make_relative_transform(unreal.Transform(), c.get_socket_transform(osso, unreal.RelativeTransformSpace.RTS_COMPONENT)); m = malha(n); K = unreal.AttachmentRule.KEEP_RELATIVE; m.attach_to_component(c, osso, K, K, K, False); m.set_actor_relative_transform(r, False, False)
        toca(c, gua, 'Titulo%d' % q)
    x, y, z, g, k, clipe, _q = CENA['fiscal']; a, c = bicho(fis, 'Fiscal', x, y, z, g, k, E.load_asset('/Game/Materiais/M_Pele'), 'TituloFiscal'); toca(c, fis, clipe)
    def luz(classe, nome, p, raio, cor, i, *tags):
        a = guarda(A.spawn_actor_from_class(classe, lugar(*p)), 'Luz' + nome, *tags); c = a.light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_light_color(unreal.LinearColor(*cor)); c.set_intensity(i*40); c.set_editor_property('attenuation_radius', min(4500., 1600*max(i, .3)**.5)); c.set_editor_property('source_radius', raio*100); c.set_cast_shadows(nome not in ('Cartaz', 'RostoEsq', 'RostoDir', 'Loja2')); return a, c
    for nome, p, raio, cor, i in CENA['luzes']: luz(unreal.PointLight, nome, p, raio, cor, i, *(['TituloLuz'] if nome == 'Neon' else []))
    p, d = CENA['lanterna']; a, c = luz(unreal.SpotLight, 'Lanterna', p, .03, (1., .80, .50), 7, 'TituloLanterna'); a.set_actor_rotation(X.make_rot_from_x(V(d[0], -d[1], d[2])), False)
    for k, v in (('outer_cone_angle', 30.), ('inner_cone_angle', 9.), ('volumetric_scattering_intensity', 2.5)): c.set_editor_property(k, v)
    try:
        a = guarda(A.spawn_actor_from_class(unreal.LocalFogVolume, lugar(3, 11, .1)), 'Nevoa'); a.set_actor_scale3d(V(2.4, 2.2, .5)); c = a.get_component_by_class(unreal.LocalFogVolumeComponent)
        for k, v in (('radial_fog_extinction', .04), ('height_fog_extinction', .14), ('height_fog_falloff', 900.), ('fog_albedo', unreal.LinearColor(.6, .7, .9, 1))): c.set_editor_property(k, v)
    except Exception as e: unreal.log_warning('NEVOA %s' % e)
    k = CENA['camera']; cam = guarda(A.spawn_actor_from_class(unreal.CameraActor, lugar(*k['pos'])), 'Cam_Titulo', 'Titulo'); cam.set_actor_rotation(giro(90, k['sobe']), False); c = cam.camera_component; c.set_field_of_view(k['fov']); c.set_constraint_aspect_ratio(False); s = c.get_editor_property('post_process_settings')
    for n, v in (('depth_of_field_focal_distance', k['foco']*100), ('depth_of_field_fstop', 2.8), ('depth_of_field_sensor_width', 36.), ('auto_exposure_bias', 5.6), ('vignette_intensity', .75), ('color_saturation', unreal.Vector4(1.05, 1.05, 1.05, 1))): s.set_editor_property('override_' + n, True); s.set_editor_property(n, v)
    c.set_editor_property('post_process_settings', s); unreal.log('TITULO OK'); return cam
if __name__ == '__main__':
    import unreal
    cam = montar_titulo(); unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); _t = [0.]
    def _foto(dt):
        _t[0] += dt
        if _t[0] > 10: unreal.unregister_slate_post_tick_callback(_h); unreal.AutomationLibrary.take_high_res_screenshot(1600, 900, 'mapa_Titulo.png', cam); unreal.log('FOTO TITULO')
    _h = unreal.register_slate_post_tick_callback(_foto)
