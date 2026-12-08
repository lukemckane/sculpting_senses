"""Editor-only builder (exec via run_python): manual controls for the Choir bubble look. Safe to re-run.

Upgrades M_ChoirBubble IN PLACE (the Choir keeps its reference) so its look is driven by parameters instead of
constants baked into the HLSL, and the thin-film "oil slick" colours come from an editable gradient:

  C_ChoirOilGradient  Curve Linear Color (double-click: gradient editor with colour stops). Seeded from the old
                      cosine palette by Mesh_Src/Curves/C_ChoirOilGradient.csv. Keep the first and last stop the
                      same colour: the film value wraps (frac), so a mismatch shows as a hard seam.
  CA_ChoirOil         Curve atlas holding the gradient (the material samples it via the OilGradient parameter).
  MI_ChoirBubble      Material Instance on the Choir's BigOrbs: tweak everything live here (no recompile).

Parameter groups (all on M_ChoirBubble / MI_ChoirBubble):
  Oil Gradient  OilGradient (curve), GradientRepeat (bands of the gradient across one film cycle), FilmView (how much
                the colour shifts with view angle), FilmRandom (per-bubble colour offset), FilmDrift (colour cycling
                speed), Swirl (swirl strength in the film), SwirlScale (swirl pattern size, higher = finer),
                SwirlSpeed, TintAmt (blend toward the entity Color set at runtime)
  Bubble Look   RimI (fresnel edge glow), FresnelPow (edge width: higher = thinner rim), BaseI (glow of the face),
                HiI (highlight strength), HiColor, HiSharp (main highlight size: higher = smaller), Hi2Amt / Hi2Sharp
                (second highlight)
  Motion        Period, EnvA/B/C (grow / hold / shrink timing), JitterCm, BobAmpCm, BobFreq, AvoidRadiusCm, AvoidPushCm
Runtime still sets Color and Presence (BP_Entity_Choir), so those two are not for hand-tuning.

Note: Tools/build_choir_materials.py rebuilds M_ChoirBubble from scratch; it runs this script afterwards.
"""
import unreal

PATH = '/Game/Sculpt/Entities/Materials'
MAT = f'{PATH}/M_ChoirBubble'
MI = f'{PATH}/MI_ChoirBubble'
ATLAS = f'{PATH}/CA_ChoirOil'
CURVE = f'{PATH}/C_ChoirOilGradient'
CHOIR = '/Game/Sculpt/Entities/BP_Entity_Choir'
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
TAG = 'BubbleCtl'

FILM_CODE = r'''
float3 n = normalize(N);
float3 v = normalize(V);
float ndv = saturate(abs(dot(n, v)));
float3 p = LP / 50.0 * SwirlScale;
float ts = T * SwirlSpeed;
float sw = sin(p.x * 3.1 + ts * 0.35 + Rnd * 20.0) + sin(p.y * 4.3 - ts * 0.27 + p.z * 2.1) + sin(p.z * 5.7 + p.x * 1.7 + ts * 0.41);
float film = ndv * FilmView + sw * 0.3 * Swirl + Rnd * FilmRandom + T * FilmDrift;
return frac(film * GradientRepeat);
'''

LOOK_CODE = r'''
float3 n = normalize(N);
float3 v = normalize(V);
float ndv = saturate(abs(dot(n, v)));
float fres = pow(1.0 - ndv, FresnelPow);
float3 p = LP / 50.0 * SwirlScale;
float ts = T * SwirlSpeed;
float sw = sin(p.x * 3.1 + ts * 0.35 + Rnd * 20.0) + sin(p.y * 4.3 - ts * 0.27 + p.z * 2.1) + sin(p.z * 5.7 + p.x * 1.7 + ts * 0.41);
float3 pal = lerp(Pal, Col, TintAmt);
float3 L = normalize(float3(0.3, -0.4, 0.85));
float3 r = reflect(-v, n);
float hi = pow(saturate(dot(r, L)), HiSharp) + Hi2Amt * pow(saturate(dot(r, normalize(float3(-0.5, 0.6, 0.2)))), Hi2Sharp);
float3 e = pal * (fres * RimI + BaseI * (0.5 + 0.5 * abs(sw) / 3.0)) + HiColor * hi * HiI;
return e * saturate(Env * 3.0) * Pres;
'''

# name: (default, group). Existing params keep their current value; only the group is set.
NEW_SCALARS = {
    'GradientRepeat': (1.0, 'Oil Gradient'), 'FilmView': (1.4, 'Oil Gradient'), 'FilmRandom': (3.0, 'Oil Gradient'),
    'FilmDrift': (0.04, 'Oil Gradient'), 'SwirlScale': (1.0, 'Oil Gradient'), 'SwirlSpeed': (1.0, 'Oil Gradient'),
    'TintAmt': (0.2, 'Oil Gradient'),
    'FresnelPow': (2.2, 'Bubble Look'), 'HiSharp': (90.0, 'Bubble Look'), 'Hi2Amt': (0.35, 'Bubble Look'),
    'Hi2Sharp': (40.0, 'Bubble Look')}
GROUPS = {'Swirl': 'Oil Gradient', 'RimI': 'Bubble Look', 'BaseI': 'Bubble Look', 'HiI': 'Bubble Look',
          'Period': 'Motion', 'EnvA': 'Motion', 'EnvB': 'Motion', 'EnvC': 'Motion', 'JitterCm': 'Motion',
          'BobAmpCm': 'Motion', 'BobFreq': 'Motion', 'AvoidRadiusCm': 'Motion', 'AvoidPushCm': 'Motion',
          'Color': 'Runtime (set by BP)', 'Presence': 'Runtime (set by BP)'}


def exprs(m):
    from editor_toolset.toolsets.material import MaterialTools as MT
    return list(MT.get_expressions(m))


def upgrade():
    m = unreal.load_asset(MAT)
    ex = exprs(m)
    # drop a previous run's nodes and the original baked-constant Look node
    for e in ex:
        if TAG in str(e.get_editor_property('desc')) or (
                isinstance(e, unreal.MaterialExpressionCustom) and str(e.get_editor_property('description')) == 'Look'):
            MEL.delete_material_expression(m, e)
    ex = exprs(m)

    def first(cls, pname=None, desc=None):
        for e in ex:
            if not isinstance(e, cls):
                continue
            if pname and str(e.get_editor_property('parameter_name')) != pname:
                continue
            if desc and str(e.get_editor_property('description')) != desc:
                continue
            return e
        return None

    def E(cls, x, y):
        e = MEL.create_material_expression(m, cls, x, y)
        e.set_editor_property('desc', TAG)
        return e

    lp = first(unreal.MaterialExpressionLocalPosition)
    nrm = first(unreal.MaterialExpressionVertexNormalWS)
    cam = first(unreal.MaterialExpressionCameraVectorWS)
    t = first(unreal.MaterialExpressionTime)
    rnd = first(unreal.MaterialExpressionPerInstanceRandom)
    col = first(unreal.MaterialExpressionVectorParameter, 'Color')
    pres = first(unreal.MaterialExpressionScalarParameter, 'Presence')
    env = first(unreal.MaterialExpressionCustom, desc='Env')
    P = {n: first(unreal.MaterialExpressionScalarParameter, n) for n in ('RimI', 'BaseI', 'HiI', 'Swirl')}
    assert all([lp, nrm, cam, t, rnd, col, pres, env] + list(P.values())), 'missing base nodes'

    y = 1800
    for n, (v, grp) in NEW_SCALARS.items():
        s = E(unreal.MaterialExpressionScalarParameter, -1500, y)
        s.set_editor_property('parameter_name', n)
        s.set_editor_property('default_value', v)
        s.set_editor_property('group', grp)
        P[n] = s
        y += 80
    hic = E(unreal.MaterialExpressionVectorParameter, -1500, y)
    hic.set_editor_property('parameter_name', 'HiColor')
    hic.set_editor_property('default_value', unreal.LinearColor(1.0, 0.9, 0.7, 1.0))
    hic.set_editor_property('group', 'Bubble Look')
    hicm = E(unreal.MaterialExpressionComponentMask, -1300, y)
    for c in ('r', 'g', 'b'):
        hicm.set_editor_property(c, True)
    MEL.connect_material_expressions(hic, '', hicm, '')
    colm = E(unreal.MaterialExpressionComponentMask, -1300, 520)
    for c in ('r', 'g', 'b'):
        colm.set_editor_property(c, True)
    MEL.connect_material_expressions(col, '', colm, '')

    def custom(code, desc, inputs, out_type, x, yy):
        cu = E(unreal.MaterialExpressionCustom, x, yy)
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

    film = custom(FILM_CODE, 'Film', [('LP', lp), ('N', nrm), ('V', cam), ('T', t), ('Rnd', rnd), ('Swirl', P['Swirl']),
                                      ('FilmView', P['FilmView']), ('FilmRandom', P['FilmRandom']),
                                      ('FilmDrift', P['FilmDrift']), ('GradientRepeat', P['GradientRepeat']),
                                      ('SwirlScale', P['SwirlScale']), ('SwirlSpeed', P['SwirlSpeed'])],
                  unreal.CustomMaterialOutputType.CMOT_FLOAT1, -900, 1800)
    row = E(unreal.MaterialExpressionCurveAtlasRowParameter, -700, 1800)
    row.set_editor_property('parameter_name', 'OilGradient')
    row.set_editor_property('group', 'Oil Gradient')
    row.set_editor_property('atlas', unreal.load_asset(ATLAS))
    row.set_editor_property('curve', unreal.load_asset(CURVE))
    if not MEL.connect_material_expressions(film, '', row, 'CurveTime'):
        print('connect fail atlas CurveTime; inputs:', MEL.get_material_expression_input_names(row) if hasattr(MEL, 'get_material_expression_input_names') else '?')
    palm = E(unreal.MaterialExpressionComponentMask, -500, 1800)
    for c in ('r', 'g', 'b'):
        palm.set_editor_property(c, True)
    MEL.connect_material_expressions(row, '', palm, '')

    F3 = unreal.CustomMaterialOutputType.CMOT_FLOAT3
    look = custom(LOOK_CODE, 'Look', [('LP', lp), ('N', nrm), ('V', cam), ('T', t), ('Rnd', rnd), ('Col', colm),
                                      ('Pres', pres), ('Env', env), ('Pal', palm), ('RimI', P['RimI']),
                                      ('BaseI', P['BaseI']), ('HiI', P['HiI']), ('HiColor', hicm),
                                      ('FresnelPow', P['FresnelPow']), ('TintAmt', P['TintAmt']),
                                      ('HiSharp', P['HiSharp']), ('Hi2Amt', P['Hi2Amt']), ('Hi2Sharp', P['Hi2Sharp']),
                                      ('SwirlScale', P['SwirlScale']), ('SwirlSpeed', P['SwirlSpeed'])], F3, -300, 1200)
    MEL.connect_material_property(look, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)

    for e in exprs(m):
        if isinstance(e, (unreal.MaterialExpressionScalarParameter, unreal.MaterialExpressionVectorParameter)):
            n = str(e.get_editor_property('parameter_name'))
            if n in GROUPS:
                e.set_editor_property('group', GROUPS[n])
    MEL.recompile_material(m)
    EAL.save_asset(MAT)
    print('upgraded', MAT)
    return m


def instance(m):
    if EAL.does_asset_exist(MI):
        mi = unreal.load_asset(MI)
    else:
        mi = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            'MI_ChoirBubble', PATH, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property('parent', m)
    EAL.save_asset(MI)
    SUB = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    L = unreal.SubobjectDataBlueprintFunctionLibrary
    bp = unreal.load_asset(CHOIR)
    n = 0
    for h in SUB.k2_gather_subobject_data_for_blueprint(bp):
        o = L.get_object(L.get_data(h))
        if isinstance(o, unreal.StaticMeshComponent):
            for i, mat in enumerate(o.get_materials()):
                if mat and mat.get_path_name().split('.')[0] == MAT:
                    o.set_material(i, mi)
                    n += 1
    if n:
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        EAL.save_asset(CHOIR)
    print('Choir slots switched to MI_ChoirBubble:', n)


if __name__ != 'bcc_noop':
    instance(upgrade())
