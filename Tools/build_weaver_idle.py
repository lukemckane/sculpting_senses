"""Editor-only builder (exec via run_python): Weaver idle drift. Safe to re-run (removes its own nodes, rebuilds).

M_WeaverGlow = copy of M_GlowSolid (unlit glow, same Color/Intensity/Presence params) + a World Position Offset that
drifts the web through a smooth, flowing 3D field (sum of sines) sampled relative to the actor.

Straight lines: the field is NOT sampled per vertex (the engine cylinder has height segments, so per-vertex sampling
bent the lines). Each instance samples it only at its two local end caps, A = local (0,0,-50) and B = (0,0,+50) in
world space, and every vertex takes lerp(F(A), F(B), w), w = the vertex's position projected onto A->B (0 at A, 1 at B; computed in
world space because LocalPosition's z did not give a per-ring-constant weight and widened the lines into bands). A line (LINE_XF: pivot at the midpoint,
z scale = length / 100) therefore stays a straight segment whose ends sit exactly where its two points move to; a
point sphere (1.6 cm) samples two spots < 1 cm apart, so it moves as a solid dot. GPU only, stacks on the note jumps.

Params (group Idle on M_WeaverGlow):
  IdleAmpCm    6.0   how far each vertex wanders
  IdleScaleCm  45    size of the flow pattern (smaller = neighbours move more independently)
  IdleSpeed    0.5   how fast the pattern flows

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
float t = T * Speed;
float s = 1.0 / max(Scale, 1.0);
float3 pa = RelA * s;
float3 pb = RelB * s;
float3 oa, ob;
oa.x = sin(pa.y * 1.3 + pa.z * 0.7 + t * 1.1) + 0.5 * sin(pa.x * 2.1 - pa.z * 1.7 + t * 1.9 + 1.3);
oa.y = sin(pa.z * 1.1 + pa.x * 0.9 + t * 0.9 + 2.0) + 0.5 * sin(pa.y * 1.9 + pa.x * 1.3 - t * 1.7);
oa.z = sin(pa.x * 1.2 - pa.y * 0.8 + t * 1.3 + 4.0) + 0.5 * sin(pa.z * 2.3 + pa.y * 1.1 + t * 2.1 + 0.7);
ob.x = sin(pb.y * 1.3 + pb.z * 0.7 + t * 1.1) + 0.5 * sin(pb.x * 2.1 - pb.z * 1.7 + t * 1.9 + 1.3);
ob.y = sin(pb.z * 1.1 + pb.x * 0.9 + t * 0.9 + 2.0) + 0.5 * sin(pb.y * 1.9 + pb.x * 1.3 - t * 1.7);
ob.z = sin(pb.x * 1.2 - pb.y * 0.8 + t * 1.3 + 4.0) + 0.5 * sin(pb.z * 2.3 + pb.y * 1.1 + t * 2.1 + 0.7);
float3 ab = RelB - RelA;
float w = saturate(dot(RelV - RelA, ab) / max(dot(ab, ab), 1e-4));
return lerp(oa, ob, w) * (Amp / 1.5);
'''
PARAMS = {'IdleAmpCm': 6.0, 'IdleScaleCm': 45.0, 'IdleSpeed': 0.5}


def material():
    if not EAL.does_asset_exist(DST):
        EAL.duplicate_asset(SRC, DST)
    m = unreal.load_asset(DST)
    from editor_toolset.toolsets.material import MaterialTools as MT
    old = [e for e in MT.get_expressions(m) if TAG in str(e.get_editor_property('desc'))]
    for e in old:
        MEL.delete_material_expression(m, e)
    print('removed old drift nodes:', len(old))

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

    ap = E(unreal.MaterialExpressionActorPositionWS, -1300, 760)

    def cap_rel(z, y):  # world position of local (0,0,z) minus actor position
        c = E(unreal.MaterialExpressionConstant3Vector, -1500, y)
        c.set_editor_property('constant', unreal.LinearColor(0.0, 0.0, z, 0.0))
        tp = E(unreal.MaterialExpressionTransformPosition, -1300, y)
        tp.set_editor_property('transform_source_type', unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_LOCAL)
        tp.set_editor_property('transform_type', unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD)
        MEL.connect_material_expressions(c, '', tp, '')
        r = E(unreal.MaterialExpressionSubtract, -1100, y)
        MEL.connect_material_expressions(tp, '', r, 'A')
        MEL.connect_material_expressions(ap, '', r, 'B')
        return r

    rel_a = cap_rel(-50.0, 600)
    rel_b = cap_rel(50.0, 680)
    wp = E(unreal.MaterialExpressionWorldPosition, -1300, 840)
    wp.set_editor_property('world_position_shader_offset', unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
    rel_v = E(unreal.MaterialExpressionSubtract, -1100, 840)
    MEL.connect_material_expressions(wp, '', rel_v, 'A')
    MEL.connect_material_expressions(ap, '', rel_v, 'B')
    t = E(unreal.MaterialExpressionTime, -900, 760)
    amp = scal('IdleAmpCm', PARAMS['IdleAmpCm'], 840)
    sc = scal('IdleScaleCm', PARAMS['IdleScaleCm'], 920)
    sp = scal('IdleSpeed', PARAMS['IdleSpeed'], 1000)

    cu = E(unreal.MaterialExpressionCustom, -600, 700)
    cu.set_editor_property('code', FIELD)
    cu.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    srcs = (('RelA', rel_a), ('RelB', rel_b), ('RelV', rel_v), ('T', t), ('Amp', amp), ('Scale', sc), ('Speed', sp))
    ins = []
    for n, _ in srcs:
        ci = unreal.CustomInput()
        ci.set_editor_property('input_name', n)
        ins.append(ci)
    cu.set_editor_property('inputs', ins)
    for n, src in srcs:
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
            if o.get_material(0) != m:
                o.set_material(0, m)
                n += 1
    if n:
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        EAL.save_asset(WEAVER)
    print('Weaver ISMs newly on M_WeaverGlow:', n)


if __name__ != 'bwi_noop':
    assign(material())
