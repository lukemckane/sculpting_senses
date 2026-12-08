"""Editor-only builder (exec via run_python): Weaver idle drift. Safe to re-run (removes its own nodes, rebuilds).

M_WeaverGlow = copy of M_GlowSolid (unlit glow, same Color/Intensity/Presence params) + a World Position Offset that
floats every point ON ITS OWN: each instance carries point indices in PerInstanceCustomData 0/1 (set by the Weaver's
TagWeb / TagAnchors functions, DSL in Tools/weaver_v2_dsl.py), and each index gets its own phase and speed (v3; v1/v2
used one smooth field, so neighbours moved together).

Straight lines: the float is NOT evaluated per vertex position (the engine cylinder has height segments, so per-vertex sampling
bent the lines). A line uses the floats of its two points, F(idA) at its -z cap A = local (0,0,-50) and F(idB) at
+z cap B, and every vertex takes lerp(F(idA), F(idB), w), w = the vertex's position projected onto A->B (0 at A, 1 at B; computed in
world space because LocalPosition's z did not give a per-ring-constant weight and widened the lines into bands). A line (LINE_XF: pivot at the midpoint,
z scale = length / 100) therefore stays a straight segment whose ends sit exactly where its two points move to; a
point sphere (1.6 cm) samples two spots < 1 cm apart, so it moves as a solid dot. GPU only, stacks on the note jumps.

Params (group Idle on M_WeaverGlow):
  IdleAmpCm    6.0   how far each vertex wanders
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
// each point index gets its own phase + speed, so every point floats on its own (no shared field)
float t = T * Speed;
float3 oa = 0, ob = 0;
for (int e = 0; e < 2; e++)
{
    float id = e == 0 ? IdA : IdB;
    float3 ph = frac(id * float3(0.6180339, 0.4142135, 0.7320508) + 0.123) * 6.2831853;
    float f = 0.75 + 0.5 * frac(id * 0.3819660 + 0.5);
    float3 o;
    o.x = sin(t * f * 1.1 + ph.x) + 0.5 * sin(t * f * 1.9 + ph.y * 1.7);
    o.y = sin(t * f * 0.9 + ph.y) + 0.5 * sin(t * f * 1.7 + ph.z * 1.3);
    o.z = sin(t * f * 1.3 + ph.z) + 0.5 * sin(t * f * 2.1 + ph.x * 1.1);
    if (e == 0) oa = o; else ob = o;
}
float3 ab = RelB - RelA;
float w = saturate(dot(RelV - RelA, ab) / max(dot(ab, ab), 1e-4));
return lerp(oa, ob, w) * (Amp / 1.5);
'''
PARAMS = {'IdleAmpCm': 6.0, 'IdleSpeed': 0.5}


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
    sp = scal('IdleSpeed', PARAMS['IdleSpeed'], 1000)

    cu = E(unreal.MaterialExpressionCustom, -600, 700)
    cu.set_editor_property('code', FIELD)
    cu.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    ida = E(unreal.MaterialExpressionPerInstanceCustomData, -900, 1080)
    ida.set_editor_property('data_index', 0)
    idb = E(unreal.MaterialExpressionPerInstanceCustomData, -900, 1160)
    idb.set_editor_property('data_index', 1)
    srcs = (('RelA', rel_a), ('RelB', rel_b), ('RelV', rel_v), ('IdA', ida), ('IdB', idb), ('T', t), ('Amp', amp),
            ('Speed', sp))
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


def weaver_graphs(dsl_json):
    import json
    from editor_toolset.toolsets.blueprint import BlueprintTools as B
    F = json.load(open(dsl_json))
    bp = unreal.load_asset(WEAVER)
    gp = WEAVER + '.BP_Entity_Weaver:'
    for fn in ('TagWeb', 'TagAnchors', 'DrawAnchors'):
        g = B.add_function_graph(bp, fn)
        for n in B.find_nodes(g):
            if 'FunctionEntry' not in n.get_class().get_name():
                B.delete_node(n)
        B.write_graph_dsl(g, F[fn])
        print('wrote', fn)
    # splice (CallFunction|TagWeb) right after BuildLook's DrawWeb call (BuildLook itself is not rewritten)
    g = unreal.load_object(None, gp + 'BuildLook')
    ii = B.get_node_infos(B.find_nodes(g))
    if not any(str(i.type_id) == '|TagWeb' for i in ii):
        src = [i for i in ii if str(i.type_id) == '|DrawWeb'][0]
        then = [p for p in src.output_pins if str(p.name) == 'then'][0]
        olds = list(then.connected_pins)
        n = B.create_node(g, 'CallFunction|TagWeb', unreal.IntPoint(src.position.x + 150, src.position.y + 200))
        ni = B.get_node_infos([n.node if hasattr(n, 'node') else n])[0]
        for t in olds: B.break_pins(then.pin_id, t)
        B.connect_pins(then.pin_id, [p for p in ni.input_pins if str(p.name) == 'execute'][0].pin_id)
        for t in olds: B.connect_pins([p for p in ni.output_pins if str(p.name) == 'then'][0].pin_id, t)
        print('hooked TagWeb after DrawWeb in BuildLook')
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    print('status', bp.get_editor_property('status'))
    EAL.save_asset(WEAVER)


if __name__ != 'bwi_noop':
    assign(material())
    if 'WEAVER_DSL_JSON' in globals():
        weaver_graphs(WEAVER_DSL_JSON)
