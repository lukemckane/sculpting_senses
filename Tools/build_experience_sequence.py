"""Editor-only builder (run via run_python / exec) for the EXPERIENCE TIMELINE (see DEV_PLAN "SEQUENCER DIRECTOR").

  /Game/Sculpt/Director/LS_Experience   Level Sequence bound to the level's BP_ExperienceDirector. One bool track per
                                        entity (MonolithActive, ChoirActive, ...): key it ON to bring the entity in, OFF to
                                        fade it out. The Director plays this sequence when P is pressed and ends the run
                                        after DA_ExperienceSettings.ExperienceDurationSec.

Re-running is SAFE: if LS_Experience exists it only syncs the playback range (green/red markers) to
ExperienceDurationSec and adds any missing entity tracks; your keys are kept. To start over from the seed layout set
`sys.seq_rebuild = True` first (deletes the asset and every key in it).
"""
import sys
import unreal

EAL = unreal.EditorAssetLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
PATH = '/Game/Sculpt/Director'
NAME = 'LS_Experience'
FPS = 30
TRACKS = ['MonolithActive', 'ChoirActive', 'TendrilActive', 'WeaverActive', 'FacetActive', 'MurmurationActive',
          'FinaleActive']
# FinaleActive (Tools/build_finale.py): when it turns ON the Director brings back every entity that appeared and they
# leave one by one, least-interesting first. A newly added FinaleActive track gets one ON key FINALE_LEAD_SEC before
# the end (keys on existing tracks are never touched).
FINALE_LEAD_SEC = 120.0
# Seed layout = the old demo run (seconds ON, OFF). Edit the keys in Sequencer afterwards.
SEED = {'MonolithActive': [(5.0, 115.0)], 'ChoirActive': [(85.0, 175.0)]}
SEED = getattr(sys, 'seq_seed', SEED)  # test hook


def director():
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in sub.get_all_level_actors():
        if a.get_class().get_name() == 'BP_ExperienceDirector_C':
            return a
    raise RuntimeError('no BP_ExperienceDirector in the open level')


def main():
    full = f'{PATH}/{NAME}'
    dur = unreal.load_asset('/Game/Sculpt/Core/DA_ExperienceSettings').get_editor_property('ExperienceDurationSec')
    if EAL.does_asset_exist(full) and getattr(sys, 'seq_rebuild', False):
        EAL.delete_asset(full)
        sys.seq_rebuild = False
    fresh = not EAL.does_asset_exist(full)
    seq = AT.create_asset(NAME, PATH, unreal.LevelSequence, unreal.LevelSequenceFactoryNew()) if fresh else unreal.load_asset(full)
    seq.set_display_rate(unreal.FrameRate(FPS, 1))
    seq.set_playback_start_seconds(0.0)
    seq.set_playback_end_seconds(float(dur))
    seq.set_view_range_start(-2.0)
    seq.set_view_range_end(float(dur) + 5.0)
    seq.set_work_range_start(-2.0)
    seq.set_work_range_end(float(dur) + 5.0)

    d = director()
    binding = None
    for b in seq.get_bindings():
        if b.get_name() == d.get_actor_label() or b.get_display_name().to_string() == d.get_actor_label():
            binding = b
    if binding is None:
        binding = seq.add_possessable(d)
    have = {str(t.get_property_name()): t for t in binding.find_tracks_by_type(unreal.MovieSceneBoolTrack)}
    for name in TRACKS:
        if name in have:
            continue
        t = binding.add_track(unreal.MovieSceneBoolTrack)
        t.set_property_name_and_path(name, name)
        s = t.add_section()
        s.set_start_frame_bounded(False)
        s.set_end_frame_bounded(False)
        ch = s.get_all_channels()[0]
        ch.set_default(False)
        ch.add_key(unreal.FrameNumber(0), False, 0.0, unreal.MovieSceneTimeUnit.DISPLAY_RATE)
        for on, off in SEED.get(name, []) if fresh else []:
            ch.add_key(unreal.FrameNumber(int(on * FPS)), True, 0.0, unreal.MovieSceneTimeUnit.DISPLAY_RATE)
            ch.add_key(unreal.FrameNumber(int(off * FPS)), False, 0.0, unreal.MovieSceneTimeUnit.DISPLAY_RATE)
        if name == 'FinaleActive':
            on = max(float(dur) - FINALE_LEAD_SEC, 0.0)
            ch.add_key(unreal.FrameNumber(int(on * FPS)), True, 0.0, unreal.MovieSceneTimeUnit.DISPLAY_RATE)
        print('track', name)
    EAL.save_asset(full)
    # Point the Director's Sequence variable at this asset (a rebuild replaces the object).
    dbp = unreal.load_asset('/Game/Sculpt/Director/BP_ExperienceDirector')
    cdo = unreal.get_default_object(dbp.generated_class())
    if cdo.get_editor_property('Sequence') != seq:
        cdo.set_editor_property('Sequence', seq)
        EAL.save_asset(dbp.get_path_name())
    print(f'{full}: range 0..{dur}s, binding {binding.get_display_name()}, fresh={fresh}')


main()
