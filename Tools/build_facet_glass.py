"""Editor-only builder (run via run_python / exec): creates the Facet v3 GLASS materials.

  M_FacetGlass      shard faces: unlit TRANSLUCENT two-sided glass with refraction (IOR param), a faint ice-blue body,
                    a dispersive Fresnel rim (red/green/blue fall off at different angles = rainbow fringe), a fake
                    "window band" reflection, diagonal sheen streaks and sharp key glints that flash as shards tilt. Opacity rises at grazing angles.
  M_FacetGlassEdge  shard edges: the bright cut edge of thick glass (tint pushed toward green-white).

Both read MPC_Experience FacetColor / FacetPresence / FacetGlow (1 MPC write per tick, no MIDs). BP_Entity_Facet assigns
them to every shard component at begin play (element 0 = Face, 1 = Edge), so the shard meshes and M_MirrorFace/M_MirrorEdge
are left as they are. Re-running clears and rebuilds both materials in place.

  M_SculptFacetGlass / M_SculptFacetGlassEdge  the same glass for the FLOOR-PROJECTION facet pieces of the sculpture
                    (BP_SculptureGenerator ISM_Facet00..11). They must outlive the entity, so instead of the MPC they use a
                    Tint vector parameter, per-instance custom data 0 as presence (PlaceFacetShard writes 1) and a Glow
                    parameter; no refraction (the orthographic floor capture has nothing behind them to bend) and brighter
                    defaults so the glass reads on the black projection.
"""
import unreal

MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
PATH = '/Game/Sculpt/Entities/Materials'
MPC = '/Game/Sculpt/Core/MPC_Experience'

GLASS_COMMON = r'''
float3 v = normalize(V);
float3 n = normalize(N);
n = dot(n, v) < 0.0 ? -n : n;
float ndv = saturate(dot(n, v));
float3 fr = pow(1.0 - ndv, float3(2.4, 3.0, 3.8));
float3 r = reflect(-v, n);
float band = pow(saturate(1.0 - abs(r.z - 0.3) * 4.0), 5.0);
float streak = pow(saturate(0.5 + 0.5 * sin(dot(r, float3(5.0, 3.5, 6.5)))), 8.0);
float key = pow(saturate(dot(r, normalize(float3(0.45, -0.3, 0.85)))), 160.0)
          + 0.6 * pow(saturate(dot(r, normalize(float3(-0.6, 0.55, 0.35)))), 70.0);
'''

FACE_EMISSIVE = GLASS_COMMON + r'''
float3 tint = lerp(Col, float3(0.8, 0.95, 1.0), PaleMix);
float3 e = tint * BodyI + (tint * 0.5 + fr) * fr * RimI + band * BandI * tint + streak * StreakI * tint + key * GlintI;
return e * Pres * Glow;
'''

FACE_OPACITY = GLASS_COMMON + r'''
return saturate(BaseOp + fr.g * RimOp + band * 0.25 + streak * 0.2 + key) * saturate(Pres);
'''

EDGE_EMISSIVE = r'''
float3 tint = lerp(Col, float3(0.75, 1.0, 0.92), PaleMix);
return tint * EdgeI * Pres * Glow;
'''


def build(name, parts, defaults, refraction, sculpt=False):
    full = f'{PATH}/{name}'
    if unreal.EditorAssetLibrary.does_asset_exist(full):  # rebuild in place (BP_Entity_Facet references it)
        m = unreal.load_asset(full)
        MEL.delete_all_material_expressions(m)
        for e in MEL.get_material_expressions(m):  # delete_all leaves orphans behind
            MEL.delete_material_expression(m, e)
    else:
        m = AT.create_asset(name, PATH, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property('two_sided', True)
    if sculpt:  # drawn by ISMs: without the usage flag the instances render nothing
        m.set_editor_property('used_with_instanced_static_meshes', True)

    def E(cls, x, y):
        return MEL.create_material_expression(m, cls, x, y)

    def mpc(pname, x, y, mask=False):
        e = E(unreal.MaterialExpressionCollectionParameter, x, y)
        e.set_editor_property('collection', unreal.load_asset(MPC))
        e.set_editor_property('parameter_name', pname)
        if not mask:
            return e
        mk = E(unreal.MaterialExpressionComponentMask, x + 200, y)
        for c in ('r', 'g', 'b'):
            mk.set_editor_property(c, True)
        MEL.connect_material_expressions(e, '', mk, '')
        return mk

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
    if sculpt:
        tint = E(unreal.MaterialExpressionVectorParameter, -1800, 200)
        tint.set_editor_property('parameter_name', 'Tint')
        tint.set_editor_property('default_value', unreal.LinearColor(*defaults['Tint']))
        tmask = E(unreal.MaterialExpressionComponentMask, -1600, 200)
        for c in ('r', 'g', 'b'):
            tmask.set_editor_property(c, True)
        MEL.connect_material_expressions(tint, '', tmask, '')
        pres = E(unreal.MaterialExpressionPerInstanceCustomData, -1400, 300)
        pres.set_editor_property('data_index', 0)
        pres.set_editor_property('const_default_value', 1.0)
        col, glow = tmask, scal('Glow', -1400, 400)
    else:
        col, pres, glow = mpc('FacetColor', -1600, 200, True), mpc('FacetPresence', -1400, 300), mpc('FacetGlow', -1400, 400)
    base = [('N', E(unreal.MaterialExpressionVertexNormalWS, -1400, 0)),
            ('V', E(unreal.MaterialExpressionCameraVectorWS, -1400, 100)),
            ('Col', col), ('Pres', pres), ('Glow', glow)]
    y = 500
    for prop, (code, extra) in parts.items():
        ins = base + [(n, scal(n, -1400, y + i * 80)) for i, n in enumerate(extra)]
        y += 80 * len(extra) + 40
        out_t = F3 if prop == unreal.MaterialProperty.MP_EMISSIVE_COLOR else F1
        cu = custom(code, str(prop).split('.')[-1], ins, out_t, -700, 0 if out_t == F3 else 400)
        MEL.connect_material_property(cu, '', prop)
    if refraction:
        MEL.connect_material_property(scal('IOR', -700, 700), '', unreal.MaterialProperty.MP_REFRACTION)
    MEL.recompile_material(m)
    unreal.EditorAssetLibrary.save_asset(full)
    print('built', full)
    return m


def main():
    face_extra = ['BodyI', 'RimI', 'BandI', 'StreakI', 'GlintI', 'PaleMix']
    build('M_FacetGlass', {
        unreal.MaterialProperty.MP_EMISSIVE_COLOR: (FACE_EMISSIVE, face_extra),
        unreal.MaterialProperty.MP_OPACITY: (FACE_OPACITY, ['BaseOp', 'RimOp']),
    }, {'BodyI': 0.12, 'RimI': 2.4, 'BandI': 1.0, 'StreakI': 0.7, 'GlintI': 6.0, 'PaleMix': 0.45, 'BaseOp': 0.12, 'RimOp': 0.7,
        'IOR': 1.12}, True)
    build('M_FacetGlassEdge', {
        unreal.MaterialProperty.MP_EMISSIVE_COLOR: (EDGE_EMISSIVE, ['EdgeI', 'PaleMix']),
        unreal.MaterialProperty.MP_OPACITY: ('return 0.85 * saturate(Pres);', []),
    }, {'EdgeI': 2.0, 'PaleMix': 0.55}, False)
    # Floor copies: Tint is overwritten at runtime with Settings.EntityColors[Facet] (generator FloorColorSetup); a
    # lower PaleMix than the entity's so the chosen colour reads on the projected floor.
    tint = (0.55, 0.85, 1.0, 1.0)
    build('M_SculptFacetGlass', {
        unreal.MaterialProperty.MP_EMISSIVE_COLOR: (FACE_EMISSIVE, face_extra),
        unreal.MaterialProperty.MP_OPACITY: (FACE_OPACITY, ['BaseOp', 'RimOp']),
    }, {'BodyI': 0.35, 'RimI': 3.0, 'BandI': 1.2, 'StreakI': 0.9, 'GlintI': 6.0, 'PaleMix': 0.15, 'BaseOp': 0.3,
        'RimOp': 0.7, 'Glow': 1.0, 'Tint': tint}, False, sculpt=True)
    build('M_SculptFacetGlassEdge', {
        unreal.MaterialProperty.MP_EMISSIVE_COLOR: (EDGE_EMISSIVE, ['EdgeI', 'PaleMix']),
        unreal.MaterialProperty.MP_OPACITY: ('return 0.85 * saturate(Pres);', []),
    }, {'EdgeI': 2.0, 'PaleMix': 0.2, 'Glow': 1.0, 'Tint': tint}, False, sculpt=True)


main()
