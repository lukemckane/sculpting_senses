"""Editor-only builder (exec via run_python): Weaver idle drift. Safe to re-run.

M_WeaverGlow = copy of M_GlowSolid (unlit glow, same Color/Intensity/Presence params) + a World Position Offset that
drifts every vertex through a smooth, slowly flowing 3D field (sum of sines) sampled at the vertex position relative to
the actor. Because the field is smooth and lines are straight cylinders whose end rings sit on the points, a point and
the line ends touching it get the same offset, so the web stays connected while every vertex wanders on its own path.
GPU only: no per-tick Blueprint work, runs at headset frame rate, and adds on top of the note jumps.

Params (on the material, tweak live in the material or make an MI):
  IdleAmpCm    4.0   how far each vertex wanders
  IdleScaleCm  45    size of the flow pattern (smaller = neighbours move more independently)
  IdleSpeed    0.35  how fast the pattern flows

The 4 Weaver ISMs (Points, Lines, InterLines, AnchorLines) get M_WeaverGlow; the BP's SetXParameterValueOnMaterials
calls make their dynamic instances from whatever material is assigned, so nothing in the graphs changes.
"""
import unreal

SRC = '/Game/Sculpt/Entities/Materials/M_GlowSolid'
DST = '/Game/Sculpt/Entities/Materials/M_WeaverGlow'
WEAVER = '/Game/Sculpt/Entities/BP_Entity_Weaver'
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
TAG = 'WeaverIdle'

FIELD = r'''
float3 p = Rel / max(Scale, 1.0);
float t = T * Speed;
float3 o;
o.x = sin(p.y * 1.3 + p.z * 0.7 + t * 1.1) + 0.5 * sin(p.x * 2.1 - p.z * 1.7 + t * 1.9 + 1.3);
o.y = sin(p.z * 1.1 + p.x * 0.9 + t * 0.9 + 2.0) + 0.5 * sin(p.y * 1.9 + p.x * 1.3 - t * 1.7);
o.z = sin(p.x * 1.2 - p.y * 0.8 + t * 1.3 + 4.0) + 0.5 * sin(p.z * 2.3 + p.y * 1.1 + t * 2.1 + 0.7);
return o * (Amp / 1.5);
'''
PARAMS = {'IdleAmpCm': 4.0, 'IdleScaleCm': 45.0, 'IdleSpeed': 0.35}


def material():
    if not EAL.does_asset_exist(DST):
        EAL.duplicate_asset(SRC, DST)
    m = unreal.load_asset(DST)
    if MEL.get_material_property_input_node(m, unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET):
        print('M_WeaverGlow already drifts; tweak its Idle params in the material')
        return m

    def E(cls, x, y):
        e = MEL.create_material_expression(m, cls, x, y)
        e.set_editor_property('desc', TAG)
        return e

    def scal(name, v, y):
        s = E(unreal.MaterialExpressionScalarParameter, -900, y)
        s.set_editor_property('parameter_name', name)
        s.set_editor_property('default_value', v)
        s.set_editor_property('group', 'Idle')
        return s

    wp = E(unreal.MaterialExpressionWorldPosition, -1100, 600)
    wp.set_editor_property('world_position_shader_offset', unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
    ap = E(unreal.MaterialExpressionActorPositionWS, -1100, 700)
    rel = E(unreal.MaterialExpressionSubtract, -900, 640)
    MEL.connect_material_expressions(wp, '', rel, 'A')
    MEL.connect_material_expressions(ap, '', rel, 'B')
    t = E(unreal.MaterialExpressionTime, -900, 760)
    amp = scal('IdleAmpCm', PARAMS['IdleAmpCm'], 840)
    sc = scal('IdleScaleCm', PARAMS['IdleScaleCm'], 920)
    sp = scal('IdleSpeed', PARAMS['IdleSpeed'], 1000)

    cu = E(unreal.MaterialExpressionCustom, -600, 700)
    cu.set_editor_property('code', FIELD)
    cu.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    ins = []
    for n in ('Rel', 'T', 'Amp', 'Scale', 'Speed'):
        ci = unreal.CustomInput()
        ci.set_editor_property('input_name', n)
        ins.append(ci)
    cu.set_editor_property('inputs', ins)
    for n, src in (('Rel', rel), ('T', t), ('Amp', amp), ('Scale', sc), ('Speed', sp)):
        if not MEL.connect_material_expressions(src, '', cu, n):
            print('connect fail', n)
    MEL.connect_material_property(cu, '', unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)
    MEL.recompile_material(m)
    EAL.save_asset(DST)
    print('built', DST)
    return m


def assign(m):
    SUB = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    L = unreal.SubobjectDataBlueprintFunctionLibrary
    bp = unreal.load_asset(WEAVER)
    n = 0
    for h in SUB.k2_gather_subobject_data_for_blueprint(bp):
        o = L.get_object(L.get_data(h))
        if o and o.get_name().split('_GEN_VARIABLE')[0] in ('Points', 'Lines', 'InterLines', 'AnchorLines'):
            o.set_material(0, m)
            n += 1
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    EAL.save_asset(WEAVER)
    print('Weaver ISMs on M_WeaverGlow:', n)


if __name__ != 'bwi_noop':
    assign(material())
