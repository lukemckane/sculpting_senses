"""Editor-only builder (run via run_python / exec): FACET pieces in the sculpture use the real mirror-shard meshes.

  BP_SculptureGenerator gets 12 ISM components ISM_Facet00..11 (floor projection: the glass M_SculptFacetGlass/-Edge from
  build_facet_glass.py, 1 custom-data float = presence) and
  12 side-view copies ISM_SideFacet00..11 (marble). Each pair uses one SM_MirrorShard_XX (FACET_MESHES below). The floor projector
  shows every generator ISM whose name has no "Side"/"Trunk"/"Stem", so the main ones appear in the projection automatically; the
  side ones are added to the side capture in SetupSideView. FacetExtentMap (CDO) = each main component's mesh size. The shard meshes are flat (zero thickness), so both use TWO-SIDED
  material instances MI_SculptConcrete2S / MI_SculptMarble2S. Re-running is safe (existing components are reused).
"""
import unreal

GEN = '/Game/Sculpt/Sculpture/BP_SculptureGenerator'
SHARDS = '/Game/Sculpt/Entities/Meshes/MirrorShards/SM_MirrorShard_{:02d}'
FACET_MESHES = [0, 1, 2, 6, 7, 10, 11, 13, 16, 19, 26, 33]
MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()


def two_sided_mi(parent_path, name):
    full = f'/Game/Sculpt/Sculpture/{name}'
    if unreal.EditorAssetLibrary.does_asset_exist(full):
        mi = unreal.load_asset(full)
    else:
        mi = AT.create_asset(name, '/Game/Sculpt/Sculpture', unreal.MaterialInstanceConstant,
                             unreal.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property('parent', unreal.load_asset(parent_path))
    ov = mi.get_editor_property('base_property_overrides')
    ov.set_editor_property('override_two_sided', True)
    ov.set_editor_property('two_sided', True)
    mi.set_editor_property('base_property_overrides', ov)
    MEL.update_material_instance(mi)
    unreal.EditorAssetLibrary.save_asset(full)
    return mi


def main():
    marble = two_sided_mi('/Game/Sculpt/Sculpture/M_SculptMarble', 'MI_SculptMarble2S')
    glass = [unreal.load_asset('/Game/Sculpt/Entities/Materials/M_SculptFacetGlass'),
             unreal.load_asset('/Game/Sculpt/Entities/Materials/M_SculptFacetGlassEdge')]
    bp = unreal.load_asset(GEN)
    sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    lib = unreal.SubobjectDataBlueprintFunctionLibrary
    handles = sub.k2_gather_subobject_data_for_blueprint(bp)
    by_name = {}
    for h in handles:
        d = lib.get_data(h)
        by_name[str(lib.get_variable_name(d))] = h
    root = handles[0]
    for i, mesh_i in enumerate(FACET_MESHES):
        mesh = unreal.load_asset(SHARDS.format(mesh_i))
        for prefix, mats, cd in (('ISM_Facet', glass, 1), ('ISM_SideFacet', [marble, marble], 0)):
            name = f'{prefix}{i:02d}'
            h = by_name.get(name)
            if h is None:
                p = unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.InstancedStaticMeshComponent,
                                                 blueprint_context=bp)
                h, fail = sub.add_new_subobject(p)
                sub.rename_subobject(h, unreal.Text(name))
            c = lib.get_object(lib.get_data(h))
            c.set_editor_property('static_mesh', mesh)
            c.set_editor_property('override_materials', mats)
            c.set_editor_property('num_custom_data_floats', cd)
            c.set_editor_property('visible_in_scene_capture_only', True)
            c.set_editor_property('cast_shadow', False)
            c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    # Largest XY size of each shard mesh (cm), keyed by component name: PlaceFacetShard scales instances to a target size.
    ext = {}
    for i, mesh_i in enumerate(FACET_MESHES):
        b = unreal.load_asset(SHARDS.format(mesh_i)).get_bounding_box()
        ext[f'ISM_Facet{i:02d}'] = max(b.max.x - b.min.x, b.max.y - b.min.y)
    cdo = unreal.get_default_object(bp.generated_class())
    try:
        cdo.set_editor_property('FacetExtentMap', ext)
    except Exception as e:
        print('FacetExtentMap not set (add the variable first):', e)
    unreal.EditorAssetLibrary.save_asset(GEN)
    print('facet sculpt components:', len(FACET_MESHES), 'pairs')


main()
