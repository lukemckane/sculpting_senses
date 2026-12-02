"""Editor-only builder (run via run_python / exec) for the projector alignment tools. Safe to re-run.

  /Game/Sculpt/Projection/M_ProjectorCalib       unlit bright green line material for the alignment outline
  /Game/Sculpt/Projection/BP_ProjectorCalibSave  SaveGame: CalibCenter (Vector2D, normalised window coords) + CalibSize
                                                 (projection height as a fraction of the window height)
  BP_FloorProjector.ISM_Calib                    Cube ISM, scene-capture-only, hidden until calibration mode is on
The runtime logic itself is Blueprint (BP_FloorProjector: ApplyLayout, CalibWheel, CalibNudge, ToggleCalib, ...).
"""
import unreal

MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
EAL = unreal.EditorAssetLibrary
BEL = unreal.BlueprintEditorLibrary
PATH = '/Game/Sculpt/Projection'


def build_material():
    name = 'M_ProjectorCalib'
    full = f'{PATH}/{name}'
    if EAL.does_asset_exist(full):
        EAL.delete_asset(full)
    m = AT.create_asset(name, PATH, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property('used_with_instanced_static_meshes', True)  # assigned to an ISM only
    c = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    c.set_editor_property('constant', unreal.LinearColor(0.2, 1.0, 0.35, 1))
    k = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 150)
    k.set_editor_property('r', 4.0)
    mul = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -200, 50)
    MEL.connect_material_expressions(c, '', mul, 'A')
    MEL.connect_material_expressions(k, '', mul, 'B')
    MEL.connect_material_property(mul, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    MEL.recompile_material(m)
    EAL.save_asset(full)
    print('built', full)


def build_savegame():
    name = 'BP_ProjectorCalibSave'
    full = f'{PATH}/{name}'
    if EAL.does_asset_exist(full):
        print('exists', full)
        return
    f = unreal.BlueprintFactory()
    f.set_editor_property('parent_class', unreal.SaveGame)
    bp = AT.create_asset(name, PATH, unreal.Blueprint, f)
    BEL.add_member_variable(bp, 'CalibCenter', BEL.get_struct_type(unreal.Vector2D.static_struct()))
    BEL.add_member_variable(bp, 'CalibSize', BEL.get_basic_type_by_name('real'))
    BEL.compile_blueprint(bp)
    EAL.save_asset(full)
    print('built', full)


def add_calib_component():
    bp = unreal.load_asset(f'{PATH}/BP_FloorProjector')
    sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    L = unreal.SubobjectDataBlueprintFunctionLibrary
    handles = sub.k2_gather_subobject_data_for_blueprint(bp)
    for h in handles:
        o = L.get_object(L.get_data(h))
        if o and o.get_name().startswith('ISM_Calib'):
            comp = o
            break
    else:
        root = handles[1]  # [0] = actor, [1] = root scene component
        p = unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.InstancedStaticMeshComponent,
                                         blueprint_context=bp)
        h, fail = sub.add_new_subobject(p)
        sub.rename_subobject(h, 'ISM_Calib')
        comp = L.get_object(L.get_data(h))
    comp.set_editor_property('static_mesh', unreal.load_asset('/Engine/BasicShapes/Cube.Cube'))
    comp.set_material(0, unreal.load_asset(f'{PATH}/M_ProjectorCalib'))
    comp.set_editor_property('visible_in_scene_capture_only', True)
    comp.set_editor_property('visible', False)
    comp.set_editor_property('cast_shadow', False)
    comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    BEL.compile_blueprint(bp)
    EAL.save_asset(bp.get_path_name())
    print('component', comp.get_name())


build_material()
build_savegame()
add_calib_component()
