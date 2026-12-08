"""Editor-only builder (run via run_python / exec): creates M_ChoirBubble and M_ChoirFirefly.

Both are unlit ADDITIVE materials whose motion lives in World Position Offset (cheap for ~190 ISM instances in VR):
  Env      life envelope per instance: grow from a point, hold, shrink to a point, gone, respawn (period varies per instance)
  Collapse -LocalPos * (1 - Env), transformed Local->World, so each sphere scales about its own pivot
  Drift    per-cycle respawn jitter + individual bobbing + "parting" away from MPC_Experience.ParticipantPos
Not used at runtime (runtime is the materials themselves).
"""
import unreal

MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
PATH = '/Game/Sculpt/Entities/Materials'
MPC = '/Game/Sculpt/Core/MPC_Experience'

ENV_CODE = r'''
float per = Period * (0.75 + 0.5 * frac(Rnd * 13.7));
float ph = frac(T / per + Rnd * 7.31);
return smoothstep(0.0, A, ph) * (1.0 - smoothstep(B, C, ph));
'''

COLLAPSE_CODE = r'''
return -LP * (1.0 - Env);
'''

DRIFT_CODE = r'''
float per = Period * (0.75 + 0.5 * frac(Rnd * 13.7));
float cyc = floor(T / per + Rnd * 7.31);
float3 h = frac(sin(float3(cyc * 12.989 + Rnd * 78.233, cyc * 39.346 + Rnd * 11.135, cyc * 73.156 + Rnd * 47.77)) * 43758.5453);
float3 off = (h - 0.5) * 2.0 * float3(Jitter, Jitter, Jitter * 0.6);
float f = BobF * (0.7 + 0.6 * frac(Rnd * 5.3));
float ph = Rnd * 62.83;
off += float3(sin(T * f + ph), cos(T * f * 0.83 + ph * 1.3), 1.3 * sin(T * f * 1.21 + ph * 0.7)) * BobA;
float3 c = Piv + off;
float2 d = c.xy - PP.xy;
float dist = length(d);
float2 dir = dist > 0.5 ? d / dist : normalize(h.xy - 0.5 + 0.001);
float k = 1.0 - smoothstep(AvoidR * 0.2, AvoidR, dist);
off += float3(dir * AvoidPush * k, AvoidPush * 0.3 * k);
return off;
'''

BUBBLE_CODE = r'''
float3 n = normalize(N);
float3 v = normalize(V);
float ndv = saturate(abs(dot(n, v)));
float fres = pow(1.0 - ndv, 2.2);
float3 p = LP / 50.0;
float sw = sin(p.x * 3.1 + T * 0.35 + Rnd * 20.0) + sin(p.y * 4.3 - T * 0.27 + p.z * 2.1) + sin(p.z * 5.7 + p.x * 1.7 + T * 0.41);
float film = ndv * 1.4 + sw * 0.3 * Swirl + Rnd * 3.0 + T * 0.04;
float3 pal = float3(0.85, 0.5, 0.22) + float3(0.15, 0.4, 0.22) * cos(6.28318 * (film + float3(0.0, 0.1, 0.35)));
pal = lerp(pal, Col, 0.2);
float3 L = normalize(float3(0.3, -0.4, 0.85));
float3 r = reflect(-v, n);
float hi = pow(saturate(dot(r, L)), 90.0) + 0.35 * pow(saturate(dot(r, normalize(float3(-0.5, 0.6, 0.2)))), 40.0);
float3 e = pal * (fres * RimI + BaseI * (0.5 + 0.5 * abs(sw) / 3.0)) + float3(1.0, 0.9, 0.7) * hi * HiI;
return e * saturate(Env * 3.0) * Pres;
'''

FIREFLY_CODE = r'''
float ndv = saturate(abs(dot(normalize(N), normalize(V))));
float flick = 0.85 + 0.15 * sin(T * 23.0 + Rnd * 40.0);
float3 c = lerp(Col, float3(1.0, 0.85, 0.4), 0.45);
return c * Intensity * (0.35 + 0.65 * pow(ndv, 1.5)) * Env * flick * Pres;
'''


def build(name, emissive_code, emissive_extra, defaults):
    full = f'{PATH}/{name}'
    if unreal.EditorAssetLibrary.does_asset_exist(full):
        unreal.EditorAssetLibrary.delete_asset(full)
    m = AT.create_asset(name, PATH, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_ADDITIVE)
    m.set_editor_property('two_sided', False)
    m.set_editor_property('used_with_instanced_static_meshes', True)  # assigned to ISMs at runtime

    def E(cls, x, y):
        return MEL.create_material_expression(m, cls, x, y)

    params = {}

    def scal(n, x, y):
        if n not in params:
            e = E(unreal.MaterialExpressionScalarParameter, x, y)
            e.set_editor_property('parameter_name', n)
            e.set_editor_property('default_value', defaults[n])
            params[n] = e
        return params[n]

    def custom(code, desc, inputs, out_type, x, y):
        cu = E(unreal.MaterialExpressionCustom, x, y)
        cu.set_editor_property('code', code)
        cu.set_editor_property('description', desc)
        cu.set_editor_property('output_type', out_type)
        ins = []
        for n, _ in inputs:
            ci = unreal.CustomInput()
            ci.set_editor_property('input_name', n)
            ins.append(ci)
        cu.set_editor_property('inputs', ins)
        for n, src in inputs:
            if not MEL.connect_material_expressions(src, '', cu, n):
                print('connect fail', desc, n)
        return cu

    F1 = unreal.CustomMaterialOutputType.CMOT_FLOAT1
    F3 = unreal.CustomMaterialOutputType.CMOT_FLOAT3
    lp = E(unreal.MaterialExpressionLocalPosition, -1800, 0)
    t = E(unreal.MaterialExpressionTime, -1800, 120)
    rnd = E(unreal.MaterialExpressionPerInstanceRandom, -1800, 220)
    nrm = E(unreal.MaterialExpressionVertexNormalWS, -1800, 320)
    cam = E(unreal.MaterialExpressionCameraVectorWS, -1800, 420)
    col = E(unreal.MaterialExpressionVectorParameter, -1800, 520)
    col.set_editor_property('parameter_name', 'Color')
    col.set_editor_property('default_value', unreal.LinearColor(1.0, 0.6, 0.2, 1))
    pres = E(unreal.MaterialExpressionScalarParameter, -1800, 640)
    pres.set_editor_property('parameter_name', 'Presence')
    pres.set_editor_property('default_value', 1.0)
    pp = E(unreal.MaterialExpressionCollectionParameter, -1800, 760)
    pp.set_editor_property('collection', unreal.load_asset(MPC))
    pp.set_editor_property('parameter_name', 'ParticipantPos')
    wp = E(unreal.MaterialExpressionWorldPosition, -1800, 880)
    wp.set_editor_property('world_position_shader_offset', unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
    lp2w = E(unreal.MaterialExpressionTransform, -1600, 880)
    lp2w.set_editor_property('transform_source_type', unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL)
    lp2w.set_editor_property('transform_type', unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD)
    MEL.connect_material_expressions(lp, '', lp2w, '')
    piv = E(unreal.MaterialExpressionSubtract, -1450, 880)
    MEL.connect_material_expressions(wp, '', piv, 'A')
    MEL.connect_material_expressions(lp2w, '', piv, 'B')
    ppm = E(unreal.MaterialExpressionComponentMask, -1600, 760)
    for c in ('r', 'g', 'b'):
        ppm.set_editor_property(c, True)
    MEL.connect_material_expressions(pp, '', ppm, '')

    env = custom(ENV_CODE, 'Env', [('T', t), ('Rnd', rnd), ('Period', scal('Period', -1500, 1000)),
                                    ('A', scal('EnvA', -1500, 1080)), ('B', scal('EnvB', -1500, 1160)),
                                    ('C', scal('EnvC', -1500, 1240))], F1, -1100, 1000)
    col_c = custom(COLLAPSE_CODE, 'Collapse', [('LP', lp), ('Env', env)], F3, -800, 1000)
    col_w = E(unreal.MaterialExpressionTransform, -600, 1000)
    col_w.set_editor_property('transform_source_type', unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL)
    col_w.set_editor_property('transform_type', unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD)
    MEL.connect_material_expressions(col_c, '', col_w, '')
    drift = custom(DRIFT_CODE, 'Drift', [('Piv', piv), ('T', t), ('Rnd', rnd), ('PP', ppm),
                                         ('Period', params['Period']), ('Jitter', scal('JitterCm', -1500, 1320)),
                                         ('BobA', scal('BobAmpCm', -1500, 1400)), ('BobF', scal('BobFreq', -1500, 1480)),
                                         ('AvoidR', scal('AvoidRadiusCm', -1500, 1560)),
                                         ('AvoidPush', scal('AvoidPushCm', -1500, 1640))], F3, -800, 1200)
    add = E(unreal.MaterialExpressionAdd, -400, 1100)
    MEL.connect_material_expressions(col_w, '', add, 'A')
    MEL.connect_material_expressions(drift, '', add, 'B')
    MEL.connect_material_property(add, '', unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)

    base_inputs = [('LP', lp), ('N', nrm), ('V', cam), ('T', t), ('Rnd', rnd), ('Col', col), ('Pres', pres), ('Env', env)]
    extra = [(n, scal(n, -1500, 1720 + i * 80)) for i, n in enumerate(emissive_extra)]
    em = custom(emissive_code, 'Look', base_inputs + extra, F3, -500, 0)
    MEL.connect_material_property(em, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    MEL.recompile_material(m)
    unreal.EditorAssetLibrary.save_asset(full)
    print('built', full)
    return m


def main():
    build('M_ChoirBubble', BUBBLE_CODE, ['RimI', 'BaseI', 'HiI', 'Swirl'], {
        'Period': 13.0, 'EnvA': 0.12, 'EnvB': 0.78, 'EnvC': 0.92, 'JitterCm': 14.0, 'BobAmpCm': 9.0, 'BobFreq': 0.55,
        'AvoidRadiusCm': 95.0, 'AvoidPushCm': 75.0, 'RimI': 2.2, 'BaseI': 0.12, 'HiI': 3.0, 'Swirl': 1.0})
    build('M_ChoirFirefly', FIREFLY_CODE, ['Intensity'], {
        'Period': 4.5, 'EnvA': 0.07, 'EnvB': 0.2, 'EnvC': 0.33, 'JitterCm': 22.0, 'BobAmpCm': 7.0, 'BobFreq': 0.7,
        'AvoidRadiusCm': 95.0, 'AvoidPushCm': 85.0, 'Intensity': 5.0})
    # M_ChoirBubble was just rebuilt with baked constants: re-apply the manual controls (parameters, oil gradient,
    # MI_ChoirBubble). WARNING: a rebuild resets any value you tuned directly on M_ChoirBubble; tune on the MI.
    exec(open('D:/multisensory_vr/Final_Project/Sculpting_Senses/Tools/build_choir_bubble_controls.py',
              encoding='utf-8').read(), {'__name__': 'bcc'})


main()
