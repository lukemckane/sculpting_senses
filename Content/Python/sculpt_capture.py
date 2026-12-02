# Dev helper (run via run_python during PIE): renders the scene through the BP_DevCapture actor placed in
# L_Experience (a SceneCapture2D that only captures on demand) and exports a PNG to Saved/Agent/.
# The sculpture is VisibleInSceneCaptureOnly, so scene captures are the only way to see it.
# Python cannot spawn actors / add components in the PIE world, hence the pre-placed capture actor.
import unreal

CAP = '/Game/Sculpt/Dev/BP_DevCapture.BP_DevCapture_C'


def capture(name, loc, rot, ortho_width=0.0, size=768):
    gw = unreal.EditorLevelLibrary.get_game_world()
    host = unreal.GameplayStatics.get_actor_of_class(gw, unreal.load_class(None, CAP))
    rt = unreal.RenderingLibrary.create_render_target2d(gw, size, size, unreal.TextureRenderTargetFormat.RTF_RGBA8)
    host.set_actor_location_and_rotation(loc, rot, False, False)
    c = host.get_component_by_class(unreal.SceneCaptureComponent2D)
    c.set_editor_property('texture_target', rt)
    if ortho_width > 0:
        c.set_editor_property('projection_type', unreal.CameraProjectionMode.ORTHOGRAPHIC)
        c.set_editor_property('ortho_width', ortho_width)
    else:
        c.set_editor_property('projection_type', unreal.CameraProjectionMode.PERSPECTIVE)
    c.capture_scene()
    d = unreal.Paths.project_saved_dir() + 'Agent/'
    unreal.RenderingLibrary.export_render_target(gw, rt, d, name)
    print('exported', d + name)
