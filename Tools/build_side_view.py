"""Editor-only builder (run via run_python / exec) for the live SIDE VIEW of the sculpture. Safe to re-run.

  /Game/Sculpt/Sculpture/RT_SculptureSide        1920x1080 render target the side camera writes to
  /Game/Sculpt/Sculpture/M_SculptureSideUI       UI-domain material showing that render target
  BP_SculptureGenerator.SideCapture              SceneCaptureComponent2D (show-only list, fog off); placed/aimed by the BP
                                                 (SetupSideView / SideViewTick)
  /Game/Sculpt/Sculpture/EUW_SculptureView       Editor Utility Widget: black Border > ScaleBox (keeps 16:9) > Image(RT).
                                                 Right-click > Run Editor Utility Widget, then drag the tab to the side
                                                 screen and maximise it. Editor/VR Preview only (not in packaged builds).
Widget trees can't be edited directly from Python (WidgetTree.RootWidget is protected), so the EUW is created with the
factory's default CanvasPanel root (template selector switched off for that one call) and children are added with
PanelWidget.add_child.
"""
import unreal

EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
BEL = unreal.BlueprintEditorLibrary
PATH = '/Game/Sculpt/Sculpture'
RT_PATH = f'{PATH}/RT_SculptureSide'
W, H = 1920, 1080


def build_rt():
    if EAL.does_asset_exist(RT_PATH):
        rt = unreal.load_asset(RT_PATH)
    else:
        rt = AT.create_asset('RT_SculptureSide', PATH, unreal.TextureRenderTarget2D, unreal.TextureRenderTargetFactoryNew())
    rt.set_editor_property('size_x', W)
    rt.set_editor_property('size_y', H)
    rt.set_editor_property('render_target_format', unreal.TextureRenderTargetFormat.RTF_RGBA8)
    rt.set_editor_property('clear_color', unreal.LinearColor(0, 0, 0, 1))
    EAL.save_asset(RT_PATH)
    print('rt', RT_PATH)
    return rt


def build_ui_material(rt):
    name = 'M_SculptureSideUI'
    full = f'{PATH}/{name}'
    if EAL.does_asset_exist(full):
        m = unreal.load_asset(full)
        MEL.delete_all_material_expressions(m)
    else:
        m = AT.create_asset(name, PATH, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property('material_domain', unreal.MaterialDomain.MD_UI)
    ts = MEL.create_material_expression(m, unreal.MaterialExpressionTextureSample, -400, 0)
    ts.set_editor_property('texture', rt)
    MEL.connect_material_property(ts, 'RGB', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    MEL.recompile_material(m)
    EAL.save_asset(full)
    print('material', full)
    return m


def add_side_capture(rt):
    bp = unreal.load_asset(f'{PATH}/BP_SculptureGenerator')
    sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    L = unreal.SubobjectDataBlueprintFunctionLibrary
    handles = sub.k2_gather_subobject_data_for_blueprint(bp)
    cap = None
    for h in handles:
        o = L.get_object(L.get_data(h))
        if o and o.get_name().startswith('SideCapture'):
            cap = o
    if cap is None:
        p = unreal.AddNewSubobjectParams(parent_handle=handles[1], new_class=unreal.SceneCaptureComponent2D,
                                         blueprint_context=bp)
        h, fail = sub.add_new_subobject(p)
        sub.rename_subobject(h, 'SideCapture')
        cap = L.get_object(L.get_data(h))
    cap.set_editor_property('texture_target', rt)
    cap.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
    cap.set_editor_property('primitive_render_mode', unreal.SceneCapturePrimitiveRenderMode.PRM_USE_SHOW_ONLY_LIST)
    cap.set_editor_property('capture_every_frame', True)
    cap.set_editor_property('fov_angle', 30.0)
    flags = []
    for n in ('Fog', 'VolumetricFog', 'AtmosphericFog'):
        f = unreal.EngineShowFlagsSetting()
        f.set_editor_property('show_flag_name', n)
        f.set_editor_property('enabled', False)
        flags.append(f)
    cap.set_editor_property('show_flag_settings', flags)
    BEL.compile_blueprint(bp)
    EAL.save_asset(bp.get_path_name())
    print('capture', cap.get_name())


def build_euw(mat):
    name = 'EUW_SculptureView'
    full = f'{PATH}/{name}'
    if EAL.does_asset_exist(full):
        EAL.delete_asset(full)
    settings = unreal.find_object(None, '/Script/Blutility.Default__EditorUtilityWidgetProjectSettings')
    old = settings.get_editor_property('bUseWidgetTemplateSelector')
    settings.set_editor_property('bUseWidgetTemplateSelector', False)  # -> factory adds a CanvasPanel root
    try:
        f = unreal.EditorUtilityWidgetBlueprintFactory()
        f.set_editor_property('parent_class', unreal.EditorUtilityWidget)
        bp = AT.create_asset(name, PATH, unreal.EditorUtilityWidgetBlueprint, f)
    finally:
        settings.set_editor_property('bUseWidgetTemplateSelector', old)
    wt = unreal.find_object(None, bp.get_path_name() + ':WidgetTree')
    canvas = unreal.find_object(None, wt.get_path_name() + '.CanvasPanel_0')
    if canvas is None:
        raise RuntimeError('no CanvasPanel root')
    border = unreal.new_object(unreal.Border, outer=wt, name='Background')
    border.set_editor_property('brush_color', unreal.LinearColor(0, 0, 0, 1))
    border.set_editor_property('padding', unreal.Margin(0, 0, 0, 0))
    border.set_editor_property('horizontal_alignment', unreal.HorizontalAlignment.H_ALIGN_FILL)
    border.set_editor_property('vertical_alignment', unreal.VerticalAlignment.V_ALIGN_FILL)
    slot = canvas.add_child(border)
    slot.set_editor_property('layout_data', unreal.AnchorData(
        offsets=unreal.Margin(0, 0, 0, 0), anchors=unreal.Anchors(minimum=unreal.Vector2D(0, 0), maximum=unreal.Vector2D(1, 1)),
        alignment=unreal.Vector2D(0, 0)))
    box = unreal.new_object(unreal.ScaleBox, outer=wt, name='Fit')
    box.set_editor_property('stretch', unreal.Stretch.SCALE_TO_FIT)
    border.add_child(box)
    img = unreal.new_object(unreal.Image, outer=wt, name='SideView')
    brush = unreal.SlateBrush()
    brush.set_editor_property('resource_object', mat)
    size = unreal.DeprecateSlateVector2D()
    size.import_text(f'(X={W}.0,Y={H}.0)')
    brush.set_editor_property('image_size', size)
    img.set_editor_property('brush', brush)
    box.add_child(img)
    BEL.compile_blueprint(bp)
    EAL.save_asset(full)
    print('euw', full)


rt = build_rt()
mat = build_ui_material(rt)
add_side_capture(rt)
build_euw(mat)
