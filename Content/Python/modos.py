"""Enfeites dos quatro modos de dificuldade, escondidos ate o jogo escolher um.  No editor: py modos.py   (mapa.py chama montar_modos())
Etiquetas: Modo0 estagiario, Modo1 hora extra, Modo2 balanco, Modo3 black friday."""
# peca, x, y, z, giro (centimetros do mapa). Dutos em x +-1100 terminam em z 417; vigas em y -1000..1400 de 400 em 400, em z 458.
MODOS = [
    [('MoBemVindo', -1100, 800, 345, 90), ('MoBaloes', -1750, 1060, 0, 20), ('MoBaloes', -1290, 1085, 0, 140), ('MoBaloes', 700, 1085, 0, 70), ('MoBaloes', -1000, 1200, 0, 0), ('MoCone', -1755, 625, 0, 0), ('MoCone', -520, 712, 0, 30), ('MoCone', -395, -1065, 0, 0), ('MoAcidentes', -1793, 1058, 190, -90), ('MoAcidentes', 1600, -1196, 170, 0), ('MoCrachas', -746, 572, 79, 12)],
    [('MoRelogio', -1781, 1080, 120, -90), ('MoExtra', -1793, 1066, 205, -90), ('MoExtra', 1600, -1196, 200, 0), ('MoExtra', 900, -1196, 252, 0), ('MoCanecas', -872, 572, 79, 0), ('MoCanecas', 740, 592, 110, 60), ('MoCanecas', 50, -290, 103, 200), ('MoPilha', -1690, 1040, .6, 0), ('MoPilha', -800, 655, .6, 40), ('MoPilha', 60, -170, .6, 90), ('MoPilha', 1000, 1040, .6, 20)],
    [('MoPrancheta', -697, 300, 128, -90), ('MoPrancheta', -303, 300, 128, 90), ('MoPrancheta', 697, 300, 128, 90), ('MoPrancheta', -697, -500, 128, -90), ('MoPrancheta', 697, -500, 128, 90), ('MoFita', -600, 1000, .4, 0), ('MoFita', 0, 600, .4, 12), ('MoFita', 1000, 800, .4, -8), ('MoEtiquetas', 0, 498, 0, 0), ('MoEtiquetas', -1000, 498, 0, 0), ('MoEtiquetas', 1000, 498, 0, 0), ('MoEtiquetas', 0, 102, 0, 180), ('MoInventario', -1100, 800, 272, 90), ('MoInventario', 0, 600, 313, 0)],
    [('MoMetade', -1100, 800, 332, 90), ('MoMetade', 0, 600, 372, 0), ('MoMetade', 1100, -800, 332, 90), ('MoBandeirinhas', -400, 1070, 310, 0), ('MoBandeirinhas', 1000, 1070, 310, 0), ('MoMenos50', -600, 1000, 303, 20), ('MoMenos50', 600, 1000, 303, -25), ('MoMenos50', 0, -200, 303, 10), ('MoFila', -1000, 1086, 0, 180), ('MoFila', 640, 1086, 0, 172), ('MoSapatos', -1300, 1060, 0, 0), ('MoSapatos', 330, 1060, 0, 120), ('MoCaixas', 1290, 1050, 0, 0), ('MoCaixas', -600, -1020, 0, 50)],
]
def montar_modos():
    """refaz so a pasta Modos do nivel aberto"""
    import unreal, os
    E = unreal.EditorAssetLibrary; T = unreal.AssetToolsHelpers.get_asset_tools(); ML = unreal.MaterialEditingLibrary; P = unreal.MaterialProperty; V = unreal.Vector; A = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); RAIZ = unreal.SystemLibrary.get_project_directory()
    d = '/Game/Modelos/Modos'; f = os.path.join(RAIZ, 'Modelos', 'Modos.glb'); datas = [os.path.getmtime(os.path.join(p, x)) for p, _, l in os.walk(os.path.join(RAIZ, 'Content', 'Modelos', 'Modos')) for x in l if x.endswith('.uasset')]
    if not datas or max(datas) < os.path.getmtime(f): t = unreal.AssetImportTask(); t.filename = f; t.destination_path = d; t.automated = True; t.replace_existing = True; t.save = True; T.import_asset_tasks([t])
    cena = [E.load_asset(a) for a in E.list_assets(d, True)]; tex = next(a for a in cena if isinstance(a, unreal.Texture2D) and 'laca' in a.get_name()); p = '/Game/Materiais/M_MO_Papel'
    if E.does_asset_exist(p): papel = E.load_asset(p)
    else:                                          # um fio de brilho proprio: no escuro da para adivinhar que ha uma placa ali
        papel = T.create_asset('M_MO_Papel', '/Game/Materiais', unreal.Material, unreal.MaterialFactoryNew()); no = lambda c, y, x=-700: ML.create_material_expression(papel, c, x, y)
        b = no(unreal.MaterialExpressionTextureSample, 0); b.set_editor_property('texture', tex); ML.connect_material_property(b, 'RGB', P.MP_BASE_COLOR); r = no(unreal.MaterialExpressionConstant, 400); r.set_editor_property('r', .7); ML.connect_material_property(r, '', P.MP_ROUGHNESS)
        k = no(unreal.MaterialExpressionConstant, 600); k.set_editor_property('r', .02); x = no(unreal.MaterialExpressionMultiply, 200, -350); ML.connect_material_expressions(b, 'RGB', x, 'A'); ML.connect_material_expressions(k, '', x, 'B'); ML.connect_material_property(x, '', P.MP_EMISSIVE_COLOR)
        papel.set_editor_property('used_with_nanite', True); ML.recompile_material(papel); E.save_loaded_asset(papel)
    mats = {'placa': papel, 'luz': E.load_asset('/Game/Materiais/M_HM_Luz'), 'cor': E.load_asset('/Game/Materiais/M_HM_Cor')}; S = {}
    for a in cena:
        if not isinstance(a, unreal.StaticMesh): continue
        for i, sm in enumerate(a.get_editor_property('static_materials')): s = str(sm.get_editor_property('material_slot_name')).lower() + (sm.material_interface.get_name().lower() if sm.material_interface else ''); a.set_material(i, next((m for k, m in mats.items() if k in s), mats['cor']))
        E.save_loaded_asset(a); S[a.get_name().replace('SM_', '')] = a
    A.destroy_actors([a for a in A.get_all_level_actors() if str(a.get_folder_path()).split('/')[0] == 'Modos']); n = 0
    for k, l in enumerate(MODOS):
        for nome, x, y, z, g in l:
            a = A.spawn_actor_from_object(S[nome], V(x, y, z)); a.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=g), False); c = a.static_mesh_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); a.set_actor_label(nome); a.set_folder_path('Modos/Modo%d' % k); a.set_editor_property('tags', ['Modo%d' % k]); a.set_actor_hidden_in_game(True); n += 1
    unreal.log('MODOS OK %d' % n)
if __name__ == '__main__':
    import unreal
    montar_modos(); unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
