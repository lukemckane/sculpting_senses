"""Editor-only builder (run via run_python / exec) for the LOBBY assets. Safe to re-run (the BP is only created once;
its graphs are written with the graph DSL, see DEV_PLAN "LOBBY / PLAY LOOP").

  /Game/Sculpt/Lobby/T_Logo      Docs/logo/Logo_A_Monolith.png (placeholder logo, option A), transparent
  /Game/Sculpt/Lobby/M_Logo      unlit translucent, two-sided, no fog; Emissive = RGB, Opacity = A x param Opacity
  /Game/Sculpt/Lobby/BP_Lobby    Actor with Logo (Plane, M_Logo). Spawned by BP_ExperienceDirector at BeginPlay.
"""
import unreal, os

EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
BEL = unreal.BlueprintEditorLibrary
PATH = '/Game/Sculpt/Lobby'
PNG = os.path.join(unreal.Paths.project_dir(), 'Docs', 'logo', 'Logo_A_Monolith.png')


def import_logo():
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', PNG)
    t.set_editor_property('destination_path', PATH)
    t.set_editor_property('destination_name', 'T_Logo')
    t.set_editor_property('replace_existing', True)
    t.set_editor_property('automated', True)
    t.set_editor_property('save', False)
    AT.import_asset_tasks([t])
    tex = unreal.load_asset(f'{PATH}/T_Logo')
    tex.set_editor_property('srgb', True)
    tex.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_UI)
    tex.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_EDITOR_ICON)
    EAL.save_asset(f'{PATH}/T_Logo')
    print('texture', tex.get_path_name())
    return tex


def build_material(tex):
    full = f'{PATH}/M_Logo'
    if EAL.does_asset_exist(full):
        m = unreal.load_asset(full)
        MEL.delete_all_material_expressions(m)
    else:
        m = AT.create_asset('M_Logo', PATH, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property('two_sided', True)
    for k in ('apply_fogging', 'use_translucency_vertex_fog'):
        try:
            m.set_editor_property(k, False)
        except Exception as e:
            print('skip', k)
    ts = MEL.create_material_expression(m, unreal.MaterialExpressionTextureSample, -600, 0)
    ts.set_editor_property('texture', tex)
    p = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -600, 300)
    p.set_editor_property('parameter_name', 'Opacity')
    p.set_editor_property('default_value', 1.0)
    mul = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -300, 200)
    MEL.connect_material_expressions(ts, 'A', mul, 'A')
    MEL.connect_material_expressions(p, '', mul, 'B')
    MEL.connect_material_property(ts, 'RGB', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    MEL.connect_material_property(mul, '', unreal.MaterialProperty.MP_OPACITY)
    MEL.recompile_material(m)
    EAL.save_asset(full)
    print('material', full)
    return m


def build_bp(mat):
    full = f'{PATH}/BP_Lobby'
    if EAL.does_asset_exist(full):
        print('exists', full)
        return
    f = unreal.BlueprintFactory()
    f.set_editor_property('parent_class', unreal.Actor)
    bp = AT.create_asset('BP_Lobby', PATH, unreal.Blueprint, f)
    sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    L = unreal.SubobjectDataBlueprintFunctionLibrary
    handles = sub.k2_gather_subobject_data_for_blueprint(bp)
    p = unreal.AddNewSubobjectParams(parent_handle=handles[1] if len(handles) > 1 else handles[0],
                                     new_class=unreal.StaticMeshComponent, blueprint_context=bp)
    h, fail = sub.add_new_subobject(p)
    sub.rename_subobject(h, 'Logo')
    c = L.get_object(L.get_data(h))
    c.set_editor_property('static_mesh', unreal.load_asset('/Engine/BasicShapes/Plane.Plane'))
    c.set_material(0, mat)
    c.set_editor_property('cast_shadow', False)
    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    real = BEL.get_basic_type_by_name('real')
    for n in ('LogoDistanceCm', 'LogoHeightCm', 'LogoSizeCm', 'ReturnDelaySec', 'FadeSec', 'Opacity', 'EndTimer'):
        BEL.add_member_variable(bp, n, real)
    BEL.compile_blueprint(bp)
    cdo = unreal.get_default_object(bp.generated_class())
    for k, v in (('LogoDistanceCm', 450.0), ('LogoHeightCm', 165.0), ('LogoSizeCm', 220.0), ('ReturnDelaySec', 5.0),
                 ('FadeSec', 1.5), ('Opacity', 1.0)):
        cdo.set_editor_property(k, v)
    EAL.save_asset(full)
    print('bp', full)


tex = import_logo()
mat = build_material(tex)
build_bp(mat)
