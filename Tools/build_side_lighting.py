"""Editor-only builder (exec via run_python) for the side screen's lighting + auto-fit + growth-rate setup in
BP_SculptureGenerator. Safe to re-run. DSL for the functions lives in Tools/side_view_fit_dsl.py (pass its JSON path
as SIDE_DSL_JSON in the exec scope).

  M_SculptMarble        rebuilt LIT (Tools/build_side_marble.py with BUILD_MARBLE_ONLY)
  MI_SculptGround       dark marble for the ground disc (Bright 0.28, Ambient 0.0)
  3-point rig (all orbit with the side camera; yaw is relative to the camera, elev above the frame centre):
  SideKeyLight          SpotLight, warm, casts shadows + contact shadows   } lighting channel 1 only, no volumetric
  SideFillLight         SpotLight, cool, no shadows, low, opposite side    } scattering, candela units (SideViewTick
  SideRimLight          SpotLight, cool white back light, high behind      } scales them by distance^2 -> lux)
  SideCapture exposure  MANUAL (SIDE_EXPOSURE_BIAS) so the key : fill : rim ratios read as set, not auto-levelled
  SideGround            Cylinder disc under the sculpture, scene-capture-only, channel 1, receives the key shadow
  every ISM_Side*       cast shadows on, lighting channel 1 only (so only the two lights above reach them and they
                        never pick up anything from the VR world's lights; the VR world stays on channel 0)
"""
import json
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as B

PATH = '/Game/Sculpt/Sculpture'
GEN = f'{PATH}/BP_SculptureGenerator'
GP = f'{GEN}.BP_SculptureGenerator:'
EAL = unreal.EditorAssetLibrary
SUB = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
L = unreal.SubobjectDataBlueprintFunctionLibrary
CH1 = unreal.LightingChannels(channel0=False, channel1=True, channel2=False)

FLOATS = {  # category SideView
    'RefDurationSec': 180.0, 'EffHeightCm': 0.0,
    'SideFitMargin': 1.12, 'SideMinFrameCm': 120.0, 'SideFrameEase': 1.2, 'SideElevDeg': 10.0,
    'SidePieceMarginCm': 50.0, 'SideAspect': 1920.0 / 1080.0, 'SideFOVDeg': 30.0,
    'SideKeyYawDeg': 50.0, 'SideKeyElevDeg': 38.0, 'SideKeyLux': 10.0,
    'SideFillYawDeg': -70.0, 'SideFillElevDeg': 12.0, 'SideFillLux': 1.6,
    'SideRimYawDeg': 190.0, 'SideRimElevDeg': 50.0, 'SideRimLux': 22.0,
    'SideTrackTop': 0.0, 'SideTrackR': 0.0, 'SideTargetH': 0.0, 'SideTargetR': 0.0, 'SideFrameH': 0.0,
    'SideFrameR': 0.0, 'SideLookZ': 0.0, 'SideDist': 0.0, 'SideConeDeg': 30.0}
BOOLS = {'bKeepGrowthRate': True, 'bSideAutoFit': True, 'bSideFollowGrowth': True, 'bSideGround': True}
SIDE_EXPOSURE_BIAS = -1.5  # manual exposure compensation (EV) on SideCapture
OBJS = {'SideKeyLightC': unreal.SpotLightComponent, 'SideRimLightC': unreal.SpotLightComponent,
        'SideFillLightC': unreal.SpotLightComponent,
        'SideGroundC': unreal.StaticMeshComponent}


def materials():
    scope = {'BUILD_MARBLE_ONLY': True, '__name__': 'build_side_marble'}
    exec(open('D:/multisensory_vr/Final_Project/Sculpting_Senses/Tools/build_side_marble.py', encoding='utf-8').read(), scope)
    full = f'{PATH}/MI_SculptGround'
    if EAL.does_asset_exist(full):
        mi = unreal.load_asset(full)
    else:
        mi = unreal.AssetToolsHelpers.get_asset_tools().create_asset('MI_SculptGround', PATH, unreal.MaterialInstanceConstant,
                                                                      unreal.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property('parent', unreal.load_asset(f'{PATH}/M_SculptMarble'))
    unreal.MaterialEditingLibrary.set_material_instance_scalar_parameter_value(mi, 'Bright', 0.28)
    unreal.MaterialEditingLibrary.set_material_instance_scalar_parameter_value(mi, 'Ambient', 0.0)
    EAL.save_asset(full)
    return mi


def find_comp(bp, name):
    for h in SUB.k2_gather_subobject_data_for_blueprint(bp):
        o = L.get_object(L.get_data(h))
        if o and o.get_name() in (name, name + '_GEN_VARIABLE'):
            return o
    return None


def add_comp(bp, name, cls):
    c = find_comp(bp, name)
    if c is None:
        h, fail = SUB.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root_handle(bp), new_class=cls, blueprint_context=bp))
        SUB.rename_subobject(h, name)
        c = L.get_object(L.get_data(h))
    return c


def root_handle(bp):
    # NOT handles[1]: that is whatever component was added last, so new components would chain under it
    for h in SUB.k2_gather_subobject_data_for_blueprint(bp):
        o = L.get_object(L.get_data(h))
        if o and o.get_name().startswith('DefaultSceneRoot'):
            return h


def components(bp, ground_mi):
    for name, col, shadows in (('SideKeyLight', unreal.LinearColor(1.0, 0.86, 0.7, 1), True),
                               ('SideFillLight', unreal.LinearColor(0.55, 0.7, 1.0, 1), False),
                               ('SideRimLight', unreal.LinearColor(0.85, 0.92, 1.0, 1), False)):
        c = add_comp(bp, name, unreal.SpotLightComponent)
        c.set_editor_property('mobility', unreal.ComponentMobility.MOVABLE)
        c.set_editor_property('intensity_units', unreal.LightUnits.CANDELAS)
        c.set_editor_property('intensity', 100.0)
        c.set_light_color(col, True)
        c.set_editor_property('cast_shadows', shadows)
        c.set_editor_property('volumetric_scattering_intensity', 0.0)
        c.set_editor_property('lighting_channels', CH1)
        c.set_editor_property('attenuation_radius', 4000.0)
        c.set_editor_property('outer_cone_angle', 30.0)
        c.set_editor_property('inner_cone_angle', 18.0)
        c.set_editor_property('specular_scale', {'SideKeyLight': 0.8, 'SideFillLight': 0.2, 'SideRimLight': 1.0}[name])
        c.set_editor_property('contact_shadow_length', 0.05 if shadows else 0.0)
    g = add_comp(bp, 'SideGround', unreal.StaticMeshComponent)
    g.set_editor_property('static_mesh', unreal.load_asset('/Engine/BasicShapes/Cylinder.Cylinder'))
    g.set_material(0, ground_mi)
    g.set_editor_property('visible_in_scene_capture_only', True)
    g.set_editor_property('cast_shadow', False)
    g.set_editor_property('lighting_channels', CH1)
    g.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    g.set_editor_property('relative_location', unreal.Vector(0, 0, -0.6))
    g.set_editor_property('relative_scale3d', unreal.Vector(10, 10, 0.01))
    n = 0
    for h in SUB.k2_gather_subobject_data_for_blueprint(bp):
        o = L.get_object(L.get_data(h))
        if o and o.get_name().startswith('ISM_Side'):
            o.set_editor_property('cast_shadow', True)
            o.set_editor_property('lighting_channels', CH1)
            n += 1
    print('side ISMs lit on channel 1:', n)


def variables(bp):
    have = [str(v) for v in B.list_variables(bp)]
    for n in FLOATS:
        if n not in have: B.add_variable(bp, n, 'float')
    for n in BOOLS:
        if n not in have: B.add_variable(bp, n, 'bool')
    for n, cls in OBJS.items():
        if n not in have: B.add_object_variable(bp, n, cls.static_class())
    for n in list(FLOATS) + list(BOOLS) + list(OBJS):
        B.set_variable_category(bp, n, 'SideView')
    for n in ('SideDistanceCm', 'SideOrbitDegPerSec', 'SideAngleDeg'):
        B.set_variable_category(bp, n, 'SideView')
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    cdo = unreal.get_default_object(bp.generated_class())
    for n, v in list(FLOATS.items()) + list(BOOLS.items()):
        cdo.set_editor_property(n, v)


def write_fn(name, text, params=()):
    g = B.add_function_graph(unreal.load_asset(GEN), name)
    have = []
    for pn, pt in params:
        if pn not in B.read_graph_dsl(g).split(')')[0]:
            B.add_function_param(g, pn, pt, True)
    for n in B.find_nodes(g):
        if 'FunctionEntry' not in n.get_class().get_name():
            B.delete_node(n)
    B.write_graph_dsl(g, text)
    print('wrote', name)


def infos(graph):
    return B.get_node_infos(B.find_nodes(unreal.load_object(None, GP + graph)))


def pin(info, name, out=True):
    return [p for p in (info.output_pins if out else info.input_pins) if str(p.name) == name][0]


def call_after(graph, after_type, fn):
    """Insert CallFunction|fn right after the node of type after_type (or the function entry when None)."""
    g = unreal.load_object(None, GP + graph)
    ii = infos(graph)
    if any(str(i.type_id) == '|' + fn for i in ii):
        return
    src = [i for i in ii if (after_type is None and 'FunctionEntry' in i.node.get_class().get_name()) or str(i.type_id) == after_type][0]
    then = pin(src, 'then')
    olds = list(then.connected_pins)
    n = B.create_node(g, 'CallFunction|' + fn, unreal.IntPoint(src.position.x + 150, src.position.y - 220))
    ni = B.get_node_infos([n.node if hasattr(n, 'node') else n])[0]
    for t in olds: B.break_pins(then.pin_id, t)
    B.connect_pins(then.pin_id, pin(ni, 'execute', False).pin_id)
    for t in olds: B.connect_pins(pin(ni, 'then').pin_id, t)
    print('hooked', fn, 'in', graph)


def use_eff_height(graph):
    """Replace every Settings.SculptureHeightCm read in graph with EffHeightCm."""
    g = unreal.load_object(None, GP + graph)
    for i in infos(graph):
        if str(i.type_id) not in ('|GetSculptureHeightCm', 'Class|BPExperienceSettings|GetSculptureHeightCm'):
            continue
        out = [p for p in i.output_pins if 'SculptureHeightCm' in str(p.name)][0]
        targets = list(out.connected_pins)
        n = B.create_node(g, 'Variables|SideView|GetEffHeightCm', unreal.IntPoint(i.position.x, i.position.y + 60))
        ni = B.get_node_infos([n.node if hasattr(n, 'node') else n])[0]
        for t in targets:
            B.break_pins(out.pin_id, t)
            B.connect_pins(ni.output_pins[0].pin_id, t)
        B.delete_node(i.node)
        print('EffHeightCm in', graph, len(targets), 'links')


def exposure(bp, bias=None):
    cap = find_comp(bp, 'SideCapture')
    pps = cap.get_editor_property('post_process_settings')
    pps.set_editor_property('override_auto_exposure_method', True)
    pps.set_editor_property('auto_exposure_method', unreal.AutoExposureMethod.AEM_MANUAL)
    pps.set_editor_property('override_auto_exposure_apply_physical_camera_exposure', True)
    pps.set_editor_property('auto_exposure_apply_physical_camera_exposure', False)
    pps.set_editor_property('override_auto_exposure_bias', True)
    pps.set_editor_property('auto_exposure_bias', SIDE_EXPOSURE_BIAS if bias is None else bias)
    cap.set_editor_property('post_process_settings', pps)
    print('SideCapture manual exposure', pps.get_editor_property('auto_exposure_bias'))


def marble_params(vals):
    m = unreal.load_asset(f'{PATH}/M_SculptMarble')
    from editor_toolset.toolsets.material import MaterialTools as MT
    for e in MT.get_expressions(m):
        if isinstance(e, unreal.MaterialExpressionScalarParameter) and str(e.get_editor_property('parameter_name')) in vals:
            e.set_editor_property('default_value', vals[str(e.get_editor_property('parameter_name'))])
    unreal.MaterialEditingLibrary.recompile_material(m)
    EAL.save_asset(f'{PATH}/M_SculptMarble')
    print('marble', vals)


COLORS = {'SideKeyColor': (1.0, 0.9, 0.78), 'SideFillColor': (0.55, 0.7, 1.0), 'SideRimColor': (0.85, 0.92, 1.0)}


def runtime_defaults(bp, bias=None):
    """Class-default vars applied at BeginPlay by SideLightSetup (SetLightColor x3, SetPostProcessSettings).
    PostProcessSettings override flags are bitfields: set the plain value first, then each override flag, then
    verify (a careless order flipped neighbouring flags back to False in testing)."""
    have = [str(v) for v in B.list_variables(bp)]
    for n, st in (('SidePostProcess', unreal.PostProcessSettings),) + tuple((c, unreal.LinearColor) for c in COLORS):
        if n not in have:
            B.add_struct_variable(bp, n, st.static_struct())
        B.set_variable_category(bp, n, 'SideView')
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    cdo = unreal.get_default_object(bp.generated_class())
    for n, (r, g, b_) in COLORS.items():
        cdo.set_editor_property(n, unreal.LinearColor(r, g, b_, 1.0))
    p = unreal.PostProcessSettings()
    p.set_editor_property('auto_exposure_apply_physical_camera_exposure', False)
    p.set_editor_property('auto_exposure_method', unreal.AutoExposureMethod.AEM_MANUAL)
    p.set_editor_property('auto_exposure_bias', SIDE_EXPOSURE_BIAS if bias is None else bias)
    for f in ('override_auto_exposure_apply_physical_camera_exposure', 'override_auto_exposure_method',
              'override_auto_exposure_bias'):
        p.set_editor_property(f, True)
    cdo.set_editor_property('SidePostProcess', p)
    q = cdo.get_editor_property('SidePostProcess')
    on = [n for n in dir(q) if n.startswith('override_') and q.get_editor_property(n)]
    print('SidePostProcess overrides', on, q.get_editor_property('auto_exposure_method'),
          q.get_editor_property('auto_exposure_bias'), q.get_editor_property('auto_exposure_apply_physical_camera_exposure'))


def run_3point(dsl_json):
    """Incremental: add the fill light + exposure + new light values without rebuilding the marble."""
    F = json.load(open(dsl_json))
    bp = unreal.load_asset(GEN)
    components(bp, unreal.load_asset(f'{PATH}/MI_SculptGround'))
    variables(bp)
    exposure(bp)
    runtime_defaults(bp)
    for name in ('PlaceSideFillLight', 'SideLightSetup'):
        write_fn(name, F[name])
    write_fn('SideViewTick', F['SideViewTick'], [('Dt', 'float')])
    marble_params(MARBLE_3POINT)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    EAL.save_asset(GEN)
    print('status', bp.get_editor_property('status'))


MARBLE_3POINT = {'Bright': 0.8, 'Ambient': 0.012, 'Roughness': 0.34}


def run(dsl_json):
    F = json.load(open(dsl_json))
    mi = materials()
    bp = unreal.load_asset(GEN)
    components(bp, mi)
    variables(bp)
    exposure(bp)
    runtime_defaults(bp)
    for name in ('UpdateEffHeight', 'SideLightSetup', 'SideTrackReset', 'PlaceSideKeyLight', 'PlaceSideRimLight',
                 'PlaceSideFillLight', 'ScaleSideGround'):
        write_fn(name, F[name])
    write_fn('SideViewTick', F['SideViewTick'], [('Dt', 'float')])
    call_after('SetupSideView', None, 'UpdateEffHeight')
    call_after('EventGraph', '|WeaverSetup', 'SideLightSetup')
    use_eff_height('AddSample')
    use_eff_height('EventGraph')
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    print('status', bp.get_editor_property('status'))


if 'SIDE_DSL_JSON' in globals():
    run(SIDE_DSL_JSON)
if 'SIDE_3POINT_JSON' in globals():
    run_3point(SIDE_3POINT_JSON)
