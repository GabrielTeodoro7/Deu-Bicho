"""Mapa de testes /Game/Mapas/Prova: um guaxinim no estudio, com pelo de fio (Groom), contra a prancha oficial. Nao toca no HappyMart.
No editor: py prova.py            (Sneaky)   |   py prova.py Bandit"""
import unreal, os, sys
E = unreal.EditorAssetLibrary; T = unreal.AssetToolsHelpers.get_asset_tools(); ML = unreal.MaterialEditingLibrary; P = unreal.MaterialProperty; V = unreal.Vector
L = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); A = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); RAIZ = unreal.SystemLibrary.get_project_directory(); MAPA = '/Game/Mapas/Prova'
quem = sys.argv[1] if len(sys.argv) > 1 else 'Sneaky'; pasta = '/Game/Prova/' + quem
def malha():
    f = os.path.join(RAIZ, 'Modelos', quem + '.glb'); t = unreal.AssetImportTask(); t.filename = f; t.destination_path = pasta; t.automated = True; t.replace_existing = True; t.save = True; T.import_asset_tasks([t])
    l = [E.load_asset(a) for a in E.list_assets(pasta, True)]; return next(a for a in l if isinstance(a, unreal.SkeletalMesh)), [a for a in l if isinstance(a, unreal.AnimSequence)]
def material(nome, liga):
    p = '/Game/Prova/' + nome
    if E.does_asset_exist(p): return E.load_asset(p)
    m = T.create_asset(nome, '/Game/Prova', unreal.Material, unreal.MaterialFactoryNew()); liga(m, lambda c, y, x=-600: ML.create_material_expression(m, c, x, y)); ML.recompile_material(m); E.save_loaded_asset(m); return m
def num(m, no, v, prop, y): k = no(unreal.MaterialExpressionConstant, y); k.set_editor_property('r', v); ML.connect_material_property(k, '', prop)
def pele_(m, no, aspero=.8):
    m.set_editor_property('used_with_skeletal_mesh', True); ML.connect_material_property(no(unreal.MaterialExpressionVertexColor, 0), '', P.MP_BASE_COLOR); num(m, no, aspero, P.MP_ROUGHNESS, 300)
def pelo_(m, no):
    m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_HAIR); m.set_editor_property('used_with_hair_strands', True)
    a = no(unreal.MaterialExpressionHairAttributes, 0); saidas = [str(s) for s in ML.get_material_expression_output_names(a)] if hasattr(ML, 'get_material_expression_output_names') else []; unreal.log('PROVA saidas do pelo %s' % saidas)
    s = next((s for s in ('BaseColor', 'Base Color', 'Color') if ML.connect_material_property(a, s, P.MP_BASE_COLOR)), None); unreal.log('PROVA cor do fio por %s' % s)
    num(m, no, .55, P.MP_ROUGHNESS, 300); num(m, no, .25, P.MP_SPECULAR, 400)
def fundo_(m, no):          # cinza que ainda recebe sombra, com luz propria para nao sumir no escuro longe das lampadas
    c = no(unreal.MaterialExpressionConstant3Vector, 0); c.set_editor_property('constant', unreal.LinearColor(.10, .11, .14)); ML.connect_material_property(c, '', P.MP_BASE_COLOR); num(m, no, 1, P.MP_ROUGHNESS, 300)
    b = no(unreal.MaterialExpressionConstant3Vector, 500); b.set_editor_property('constant', unreal.LinearColor(7.5, 8.4, 10.8)); ML.connect_material_property(b, '', P.MP_EMISSIVE_COLOR)
def ceu_(m, no): m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT); m.set_editor_property('two_sided', True); c = no(unreal.MaterialExpressionConstant3Vector, 0); c.set_editor_property('constant', unreal.LinearColor(11.5, 12.8, 16.5)); ML.connect_material_property(c, '', P.MP_EMISSIVE_COLOR)
def montar():
    if E.does_asset_exist(MAPA): L.load_level(MAPA); [A.destroy_actor(a) for a in A.get_all_level_actors()]
    else: L.new_level(MAPA)
    unreal.SystemLibrary.collect_garbage(); E.delete_directory(pasta)      # uma ligacao velha entre pelo e corpo deixaria os fios para tras
    corpo, clipes = malha(); pele, pelo, fundo = material('M_Prova_Tecido', pele_), material('M_Prova_Pelo', pelo_), material('M_Prova_Chao', fundo_); ceu = material('M_Prova_Ceu', ceu_)
    b = A.spawn_actor_from_class(unreal.SkeletalMeshActor, V(0, 0, 0)); b.set_actor_label('Prova'); c = b.skeletal_mesh_component; c.set_skinned_asset_and_update(corpo); brilho = material('M_Prova_Brilho', lambda m, no: pele_(m, no, .08)); couro = material('M_Prova_Couro', lambda m, no: pele_(m, no, .42)); nomes = [str(n).lower() for n in c.get_material_slot_names()]; unreal.log('PROVA partes: %s' % nomes)
    for i, n in enumerate(nomes): c.set_material(i, brilho if any(k in n for k in ('olho', 'nariz', 'dente')) else couro if any(k in n for k in ('couro', 'plastico', 'metal', 'lata')) else pele)
    f = os.path.join(RAIZ, 'Modelos', quem + '.pelo'); g = unreal.MartFur.grow(f, pasta, quem, corpo) if os.path.exists(f) else None
    w = unreal.MartFur.wear(c, pasta, quem, pelo) if g else None; unreal.log('PROVA pelo: %s, vestido: %s, clipes: %d' % (bool(g), bool(w), len(clipes)))
    chao = E.load_asset('/Engine/BasicShapes/Plane')      # chao que recebe sombra e quatro paredes lisas, cor de fundo da prancha
    for pos, rot, mt in ((V(0, 0, 0), (0, 0, 0), fundo), (V(0, -900, 0), (90, 0, 0), ceu), (V(0, 900, 0), (-90, 0, 0), ceu), (V(-900, 0, 0), (0, -90, 0), ceu), (V(900, 0, 0), (0, 90, 0), ceu)):
        p = A.spawn_actor_from_object(chao, pos, unreal.Rotator(*rot)); p.set_actor_scale3d(V(40, 40, 1)); p.static_mesh_component.set_material(0, mt)
    def luz(x, y, z, forca, cor, tam):
        l = A.spawn_actor_from_class(unreal.RectLight, V(x, y, z), unreal.MathLibrary.find_look_at_rotation(V(x, y, z), V(0, 0, 45))); k = l.rect_light_component; k.set_mobility(unreal.ComponentMobility.MOVABLE); k.set_intensity_units(unreal.LightUnits.LUMENS); k.set_intensity(forca); k.set_light_color(unreal.LinearColor(*cor)); k.set_source_width(tam); k.set_source_height(tam); k.set_attenuation_radius(1200)
    luz(-160, 260, 220, 2600, (1, .95, .88), 120); luz(230, 190, 120, 900, (.8, .88, 1), 160); luz(140, -230, 210, 2600, (1, .86, .7), 90); luz(-200, -200, 160, 1500, (.75, .85, 1), 90)
    s = A.spawn_actor_from_class(unreal.SkyLight, V(0, 0, 300)); s.light_component.set_mobility(unreal.ComponentMobility.MOVABLE); s.light_component.set_intensity(1)
    v = A.spawn_actor_from_class(unreal.PostProcessVolume, V(0, 0, 0)); v.unbound = True; z = v.settings
    for n, x in (('auto_exposure_method', unreal.AutoExposureMethod.AEM_MANUAL), ('auto_exposure_bias', -4.6), ('auto_exposure_apply_physical_camera_exposure', False), ('vignette_intensity', 0)): z.set_editor_property('override_' + n, True); z.set_editor_property(n, x)
    v.settings = z
    cams = []
    def cam(n, pos, alvo, fov):
        k = A.spawn_actor_from_class(unreal.CameraActor, V(*pos), unreal.MathLibrary.find_look_at_rotation(V(*pos), V(*alvo))); k.set_actor_label(n); k.camera_component.set_field_of_view(fov); cams.append((n, k))
    o = c.bounds if hasattr(c, 'bounds') else None; h = corpo.get_bounds().box_extent.z * 2; unreal.log('PROVA altura %.1f cm' % h); m = h / 2
    cam('Frente', (0, 640, m), (0, 0, m), 20); cam('Lado', (640, 0, m), (0, 0, m), 20); cam('Costas', (0, -470, m), (0, 0, m), 27); cam('Close', (-70, 240, h * .84), (0, 0, h * .82), 20); cam('Pelo', (-30, 90, h * .74), (-6, 8, h * .72), 20)
    unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_world_settings().set_editor_property('default_game_mode', unreal.load_class(None, '/Script/DeuBicho.MartGameMode'))   # para o comando Prova
    L.save_current_level(); st = {'t': 0., 'k': 0}
    def tick(dt):
        st['t'] += dt
        if st['t'] < (15 if st['k'] == 0 else 6): return
        st['t'] = 0.
        if st['k'] == len(cams): unreal.unregister_slate_post_tick_callback(q); unreal.log('PROVA OK'); return
        n, k = cams[st['k']]; st['k'] += 1; unreal.AutomationLibrary.take_high_res_screenshot(1600, 900, 'prova_%s_%s.png' % (quem, n), k)
    q = unreal.register_slate_post_tick_callback(tick)
montar()
