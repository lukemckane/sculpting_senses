"""Editor-only builder (run via run_python / exec): sculpture versions of the entity materials.

M_SculptConcrete  (ISM_Box)  = M_MonolithConcrete's Custom HLSL (+ NScale noise scaling), but TRANSLUCENT, Presence 1,
                               Opacity = PerInstanceCustomData[0], own darker values (CONCRETE dict below)
M_SculptBubble    (ISM_Orb)  SUPERSEDED: the floor bubble is MI_SculptBubble (child of MI_ChoirBubble, FloorStatic on),
                               so it inherits every manual Choir tweak (build_choir_bubble_controls.py)
M_SculptConcrete 'Color' param is set at runtime from Settings.EntityColors[Monolith] (generator FloorColorSetup).
The generator writes custom data 0 = "was the participant looking at the lead entity" (0.15–1) per piece.
The Custom code is copied from the live entity materials so the looks stay in sync (re-run after editing those).
"""
import unreal

MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
PATH = '/Game/Sculpt/Sculpture'


def custom_code(mat_path, desc=None):
    m = unreal.load_asset(mat_path)
    for i in range(64):
        e = unreal.find_object(None, f'{m.get_path_name()}:MaterialExpressionCustom_{i}')
        if e and (desc is None or str(e.get_editor_property('description')) == desc):
            return e.get_editor_property('code')
    raise RuntimeError('no custom node in ' + mat_path)


def scalar_default(mat_path, name):
    m = unreal.load_asset(mat_path)
    for i in range(64):
        e = unreal.find_object(None, f'{m.get_path_name()}:MaterialExpressionScalarParameter_{i}')
        if e and str(e.get_editor_property('parameter_name')) == name:
            return e.get_editor_property('default_value')
    raise RuntimeError(name)


def new_material(name, blend):
    full = f'{PATH}/{name}'
    if unreal.EditorAssetLibrary.does_asset_exist(full):
        # rebuild in place: deleting would break the generator ISMs' material references
        m = unreal.load_asset(full)
        MEL.delete_all_material_expressions(m)
    else:
        m = AT.create_asset(name, PATH, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property('blend_mode', blend)
    # Only ever applied at runtime (generator ISMs), so the editor never auto-sets this usage flag; without it
    # the ISMs fall back to the default material in PIE / VR.
    m.set_editor_property('used_with_instanced_static_meshes', True)
    return m, full


def add_custom(m, code, inputs, x, y):
    cu = MEL.create_material_expression(m, unreal.MaterialExpressionCustom, x, y)
    cu.set_editor_property('code', code)
    cu.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    ins = []
    for n, _ in inputs:
        ci = unreal.CustomInput()
        ci.set_editor_property('input_name', n)
        ins.append(ci)
    cu.set_editor_property('inputs', ins)
    for n, src in inputs:
        if not MEL.connect_material_expressions(src, '', cu, n):
            print('connect fail', n)
    return cu


def common(m):
    E = lambda c, x, y: MEL.create_material_expression(m, c, x, y)
    cd = E(unreal.MaterialExpressionPerInstanceCustomData, -1400, 900)
    cd.set_editor_property('data_index', 0)
    cd.set_editor_property('const_default_value', 1.0)
    return E, cd


def const(E, v, x, y):
    c = E(unreal.MaterialExpressionConstant, x, y)
    c.set_editor_property('r', v)
    return c


def const3(E, rgb, x, y):
    c = E(unreal.MaterialExpressionConstant3Vector, x, y)
    c.set_editor_property('constant', unreal.LinearColor(*rgb, 1))
    return c


def color_param(E, rgb, x, y):
    """'Color' vector param (RGB): BP_SculptureGenerator.FloorColorSetup sets it from Settings.EntityColors."""
    p = E(unreal.MaterialExpressionVectorParameter, x - 200, y)
    p.set_editor_property('parameter_name', 'Color')
    p.set_editor_property('default_value', unreal.LinearColor(*rgb, 1))
    k = E(unreal.MaterialExpressionComponentMask, x, y)
    for c in ('r', 'g', 'b'):
        k.set_editor_property(c, True)
    MEL.connect_material_expressions(p, '', k, '')
    return k


# Sculpture pieces are 5-20 cm cubes seen top-down by the capture (no dark-scene exposure), so the Monolith's values
# (Tone 2.4, 14 cm edge fade) turn them into flat white squares. Own values here; M_MonolithConcrete is never touched.
# NScale shrinks the noise features (mottling/grain/pores/streaks) to suit the small pieces.
CONCRETE = {'Tone': 0.42, 'LightMin': 0.75, 'FadeCm': 0.9, 'Sharp': 2.5, 'GlowI': 0.9, 'CoreI': 1.2, 'NScale': 3.0}


def build_concrete():
    src = '/Game/Sculpt/Entities/Materials/M_MonolithConcrete'
    code = custom_code(src)
    old = 'float3 p = LP * S + Rnd * 731.0;'
    if old not in code:
        raise RuntimeError('ConcreteEdge code changed: update the NScale injection')
    code = code.replace(old, 'float3 p = LP * S * NScale + Rnd * 731.0;')
    m, full = new_material('M_SculptConcrete', unreal.BlendMode.BLEND_TRANSLUCENT)
    E, cd = common(m)
    lp = E(unreal.MaterialExpressionLocalPosition, -1400, -400)
    axes = []
    for i, v in enumerate([(1, 0, 0), (0, 1, 0), (0, 0, 1)]):
        c = const3(E, v, -1600, -200 + i * 150)
        t = E(unreal.MaterialExpressionTransform, -1400, -200 + i * 150)
        t.set_editor_property('transform_source_type', unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL)
        t.set_editor_property('transform_type', unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD)
        MEL.connect_material_expressions(c, '', t, '')
        ln = E(unreal.MaterialExpressionLength, -1200, -200 + i * 150)
        MEL.connect_material_expressions(t, '', ln, '')
        axes.append(ln)
    a1 = E(unreal.MaterialExpressionAppendVector, -1050, -150)
    MEL.connect_material_expressions(axes[0], '', a1, 'A')
    MEL.connect_material_expressions(axes[1], '', a1, 'B')
    a2 = E(unreal.MaterialExpressionAppendVector, -900, -100)
    MEL.connect_material_expressions(a1, '', a2, 'A')
    MEL.connect_material_expressions(axes[2], '', a2, 'B')
    v = CONCRETE
    inputs = [('LP', lp), ('S', a2), ('Nrm', E(unreal.MaterialExpressionVertexNormalWS, -1200, 300)),
              ('Rnd', E(unreal.MaterialExpressionPerInstanceRandom, -1200, 400)),
              ('Col', color_param(E, (0.85, 0.92, 1.0), -1200, 500)), ('Pres', const(E, 1.0, -1200, 600)),
              ('FadeCm', const(E, v['FadeCm'], -1200, 680)), ('Sharp', const(E, v['Sharp'], -1200, 760)),
              ('GlowI', const(E, v['GlowI'], -1200, 840)), ('CoreI', const(E, v['CoreI'], -1200, 920)),
              ('Tone', const(E, v['Tone'], -1200, 1000)), ('LightMin', const(E, v['LightMin'], -1200, 1080)),
              ('NScale', const(E, v['NScale'], -1200, 1160))]
    cu = add_custom(m, code, inputs, -500, 0)
    MEL.connect_material_property(cu, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    MEL.connect_material_property(cd, '', unreal.MaterialProperty.MP_OPACITY)
    MEL.recompile_material(m)
    unreal.EditorAssetLibrary.save_asset(full)
    print('built', full)


def build_bubble():
    """SUPERSEDED (floor copy now MI_SculptBubble, a child of MI_ChoirBubble with FloorStatic on; see
    Tools/build_choir_bubble_controls.py). Kept for reference; the ISM_Orb no longer uses M_SculptBubble."""
    raise RuntimeError('M_SculptBubble is superseded by MI_SculptBubble (build_choir_bubble_controls.py)')
    src = '/Game/Sculpt/Entities/Materials/M_ChoirBubble'
    code = custom_code(src, 'Look')
    m, full = new_material('M_SculptBubble', unreal.BlendMode.BLEND_ADDITIVE)
    E, cd = common(m)
    inputs = [('LP', E(unreal.MaterialExpressionLocalPosition, -1400, -400)),
              ('N', E(unreal.MaterialExpressionVertexNormalWS, -1400, -300)),
              ('V', E(unreal.MaterialExpressionCameraVectorWS, -1400, -200)),
              ('T', E(unreal.MaterialExpressionTime, -1400, -100)),
              ('Rnd', E(unreal.MaterialExpressionPerInstanceRandom, -1400, 0)),
              ('Col', const3(E, (1.0, 0.6, 0.2), -1400, 100)), ('Pres', cd), ('Env', const(E, 1.0, -1400, 200))]
    for i, n in enumerate(['RimI', 'BaseI', 'HiI', 'Swirl']):
        inputs.append((n, const(E, scalar_default(src, n), -1400, 300 + i * 80)))
    cu = add_custom(m, code, inputs, -500, 0)
    MEL.connect_material_property(cu, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    MEL.recompile_material(m)
    unreal.EditorAssetLibrary.save_asset(full)
    print('built', full)


import sys
_only = getattr(sys, 'sculpt_build_only', None)  # set sys.sculpt_build_only = 'concrete' to rebuild just one
if _only in (None, 'concrete'):
    build_concrete()
if _only == 'bubble':
    build_bubble()
