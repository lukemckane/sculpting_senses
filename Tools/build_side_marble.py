"""Editor-only builder (run via run_python / exec) for the SIDE VIEW marble look. Safe to re-run.

  /Game/Sculpt/Sculpture/M_SculptMarble     LIT opaque white marble (procedural veins in world space as base colour,
                                            scalar params Bright (base colour gain) and Ambient (emissive fill so the
                                            shadow side isn't pure black)). Lit only by the generator's SideKeyLight /
                                            SideRimLight (lighting channel 1, see Tools/build_side_lighting.py); before
                                            2026-12-06 it was unlit with a fake key/sky term from the normal.
  BP_SculptureGenerator.ISM_SideTrunk       Cylinder  - thick tree-trunk version of the path (side view only)
  BP_SculptureGenerator.ISM_SideKnot        Sphere    - joint at every trunk point so the bends stay closed
  BP_SculptureGenerator.ISM_SideBox         Cube      - copy of every ISM_Box piece
  BP_SculptureGenerator.ISM_SideOrb         Sphere    - copy of every ISM_Orb piece
All four are scene-capture-only and use M_SculptMarble. The generator BP fills them next to the floor ISMs
(AddBox / AddOrb / AddTrunk); SideCapture shows only these, FloorCaptureFilter removes them from the floor capture.
"""
import unreal

MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
EAL = unreal.EditorAssetLibrary
BEL = unreal.BlueprintEditorLibrary
PATH = '/Game/Sculpt/Sculpture'

MARBLE = {'VScale': 0.05}
PARAMS = {'Bright': 0.8, 'Ambient': 0.012, 'Roughness': 0.34}  # 3-point lighting values (was 1.0 / 0.06 / 0.42)

CODE = r'''
struct MarbleFn {
  float h(float3 p) { return frac(sin(dot(p, float3(127.1, 311.7, 74.7))) * 43758.5453); }
  float vn(float3 p) {
    float3 i = floor(p); float3 f = frac(p); f = f * f * (3.0 - 2.0 * f);
    return lerp(lerp(lerp(h(i), h(i + float3(1,0,0)), f.x), lerp(h(i + float3(0,1,0)), h(i + float3(1,1,0)), f.x), f.y),
                lerp(lerp(h(i + float3(0,0,1)), h(i + float3(1,0,1)), f.x), lerp(h(i + float3(0,1,1)), h(i + float3(1,1,1)), f.x), f.y), f.z);
  }
};
MarbleFn M;
float3 p = WP * VScale;
float n = 0.0; float a = 0.5; float3 q = p;
for (int i = 0; i < 5; i++) { n += a * M.vn(q); q = q * 2.03 + 17.1; a *= 0.5; }
float v = abs(sin((p.x * 0.7 + p.z * 1.3 + p.y * 0.4) * 2.2 + n * 9.0));
float vein = pow(saturate(1.0 - v), 12.0);
float fine = pow(saturate(1.0 - abs(sin((p.y * 1.1 - p.z * 0.6) * 6.0 + n * 14.0))), 30.0);
float3 base = lerp(float3(0.95, 0.94, 0.91), float3(0.85, 0.85, 0.84), M.vn(p * 3.0));
float3 col = base * (1.0 - 0.5 * vein - 0.22 * fine);
return col;
'''


def build_material():
    name = 'M_SculptMarble'
    full = f'{PATH}/{name}'
    if EAL.does_asset_exist(full):
        m = unreal.load_asset(full)
        MEL.delete_all_material_expressions(m)
    else:
        m = AT.create_asset(name, PATH, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
    m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_OPAQUE)
    m.set_editor_property('used_with_instanced_static_meshes', True)
    E = lambda c, x, y: MEL.create_material_expression(m, c, x, y)
    ins = [('WP', E(unreal.MaterialExpressionWorldPosition, -900, -200))]
    for i, (k, v) in enumerate(MARBLE.items()):
        c = E(unreal.MaterialExpressionConstant, -900, 0 + i * 80)
        c.set_editor_property('r', v)
        ins.append((k, c))
    cu = E(unreal.MaterialExpressionCustom, -500, 0)
    cu.set_editor_property('code', CODE)
    cu.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    lst = []
    for n, _ in ins:
        ci = unreal.CustomInput()
        ci.set_editor_property('input_name', n)
        lst.append(ci)
    cu.set_editor_property('inputs', lst)
    for n, src in ins:
        if not MEL.connect_material_expressions(src, '', cu, n):
            print('connect fail', n)
    P = {}
    for i, (k, v) in enumerate(PARAMS.items()):
        sp = E(unreal.MaterialExpressionScalarParameter, -500, 250 + i * 90)
        sp.set_editor_property('parameter_name', k)
        sp.set_editor_property('default_value', v)
        P[k] = sp
    bc = E(unreal.MaterialExpressionMultiply, -200, -50)
    MEL.connect_material_expressions(cu, '', bc, 'A'); MEL.connect_material_expressions(P['Bright'], '', bc, 'B')
    em = E(unreal.MaterialExpressionMultiply, -200, 100)
    MEL.connect_material_expressions(bc, '', em, 'A'); MEL.connect_material_expressions(P['Ambient'], '', em, 'B')
    MEL.connect_material_property(bc, '', unreal.MaterialProperty.MP_BASE_COLOR)
    MEL.connect_material_property(em, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    MEL.connect_material_property(P['Roughness'], '', unreal.MaterialProperty.MP_ROUGHNESS)
    MEL.recompile_material(m)
    EAL.save_asset(full)
    print('built', full)
    return m


def add_side_ismss(mat):
    bp = unreal.load_asset(f'{PATH}/BP_SculptureGenerator')
    sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    L = unreal.SubobjectDataBlueprintFunctionLibrary
    want = {'ISM_SideTrunk': 'Cylinder', 'ISM_SideKnot': 'Sphere', 'ISM_SideBox': 'Cube', 'ISM_SideOrb': 'Sphere'}
    for name, mesh in want.items():
        handles = sub.k2_gather_subobject_data_for_blueprint(bp)
        comp = None
        for h in handles:
            o = L.get_object(L.get_data(h))
            if o and o.get_name().startswith(name):
                comp = o
        if comp is None:
            p = unreal.AddNewSubobjectParams(parent_handle=handles[1], new_class=unreal.InstancedStaticMeshComponent,
                                             blueprint_context=bp)
            h, fail = sub.add_new_subobject(p)
            sub.rename_subobject(h, name)
            comp = L.get_object(L.get_data(h))
        comp.set_editor_property('static_mesh', unreal.load_asset(f'/Engine/BasicShapes/{mesh}.{mesh}'))
        comp.set_material(0, mat)
        comp.set_editor_property('visible_in_scene_capture_only', True)
        comp.set_editor_property('cast_shadow', False)
        comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        print('component', comp.get_name())
    BEL.compile_blueprint(bp)
    EAL.save_asset(bp.get_path_name())


mat = build_material()
if not globals().get('BUILD_MARBLE_ONLY'):   # set BUILD_MARBLE_ONLY = True in the exec scope to rebuild only the material
    add_side_ismss(mat)
