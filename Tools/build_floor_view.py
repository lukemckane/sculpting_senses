"""Editor-only builder (run via run_python / exec) for the FLOOR VIEW window. Safe to re-run.

  /Game/Sculpt/Projection/M_FloorProjectionUI   UI-domain material showing RT_FloorProjection
  /Game/Sculpt/Projection/EUW_FloorView         Editor Utility Widget: black Border > ScaleBox (keeps it square) > Image.
                                                Right-click > Run Editor Utility Widget, drag the tab to the projector
                                                display and maximise it. Stays open between runs; editor only.
No alignment yet: the image is the whole square RT fitted to the window (the C-key alignment still drives the VR
mirror window's layout only). Same widget-tree approach as Tools/build_side_view.py.
"""
import unreal

EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
BEL = unreal.BlueprintEditorLibrary
PATH = '/Game/Sculpt/Projection'
SIZE = 2048


def build_ui_material():
    name = 'M_FloorProjectionUI'
    full = f'{PATH}/{name}'
    if EAL.does_asset_exist(full):
        m = unreal.load_asset(full)
        MEL.delete_all_material_expressions(m)
    else:
        m = AT.create_asset(name, PATH, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property('material_domain', unreal.MaterialDomain.MD_UI)
    ts = MEL.create_material_expression(m, unreal.MaterialExpressionTextureSample, -400, 0)
    ts.set_editor_property('texture', unreal.load_asset(f'{PATH}/RT_FloorProjection'))
    MEL.connect_material_property(ts, 'RGB', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    MEL.recompile_material(m)
    EAL.save_asset(full)
    print('material', full)
    return m


def build_euw(mat):
    name = 'EUW_FloorView'
    full = f'{PATH}/{name}'
    if EAL.does_asset_exist(full):
        # The alignment logic lives in the widget's graphs (written with the graph DSL), so never rebuild over it.
        if not getattr(__import__('sys'), 'floor_view_rebuild', False):
            print('exists (set sys.floor_view_rebuild = True to recreate; the widget graphs would be lost)', full)
            return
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
    # Image is a direct canvas child (top-left anchored); the widget graph sets its slot position/size every tick
    # from CalibCenter/CalibSize (see DEV_PLAN "FLOOR VIEW ALIGNMENT").
    img = unreal.new_object(unreal.Image, outer=wt, name='FloorView')
    brush = unreal.SlateBrush()
    brush.set_editor_property('resource_object', mat)
    size = unreal.DeprecateSlateVector2D()
    size.import_text(f'(X={SIZE}.0,Y={SIZE}.0)')
    brush.set_editor_property('image_size', size)
    img.set_editor_property('brush', brush)
    img.set_editor_property('visibility', unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    islot = canvas.add_child(img)
    islot.set_editor_property('layout_data', unreal.AnchorData(
        offsets=unreal.Margin(0, 0, 600, 600), anchors=unreal.Anchors(minimum=unreal.Vector2D(0, 0), maximum=unreal.Vector2D(0, 0)),
        alignment=unreal.Vector2D(0, 0)))
    BEL.compile_blueprint(bp)
    EAL.save_asset(full)
    print('euw', full)


build_euw(build_ui_material())
