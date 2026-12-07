"""DSL source for the side screen's auto-fit camera, lights and the duration-independent growth rate in
BP_SculptureGenerator (run with local Python 3.12; writes JSON the editor passes to write_graph_dsl).

Growth rate: the trunk height is t / ExperienceDurationSec x EffHeightCm, and EffHeightCm = SculptureHeightCm x
ExperienceDurationSec / RefDurationSec while bKeepGrowthRate, so a longer run grows taller at the same cm per second
and the XY : height ratio of the walk stays what it was at RefDurationSec. XY is untouched (the floor painting still
lines up with the walk).

Side camera (SideViewTick): tracks the sculpture's top and XY reach (newest trunk point + SidePieceMarginCm), eases a
framed height/radius toward them (bSideFollowGrowth: frame what has grown so far, never less than SideMinFrameCm;
off: frame the full EffHeightCm), and sets the orbit distance so that box fits the capture's FOV and SideAspect.
Lights (classic 3-point): SideKeyLight (warm, shadows, front-side and high), SideFillLight (cool, soft, low on the
opposite side, ~1/6 of the key so the shadow side stays readable but dark) and SideRimLight (back light, high behind,
outlines the edges against the black) are spot lights that orbit with the camera,
lighting channel 1 only (only the Side* meshes are on channel 1, so the VR world is never lit by them); their
candela is scaled by distance^2 so the lux on the sculpture stays SideKeyLux / SideRimLux. SideGround is a dark
marble disc under the sculpture that catches the key light's shadow.
"""
import json, sys


def D(n): return f'(Variables|Default|Get{n})'
def V(n): return f'(Variables|SideView|Get{n})'
def SV(n, x): return f'(Variables|SideView|Set{n} {x})'
def SETT(n): return f'(Class|BPExperienceSettings|Get{n} (Variables|Default|GetSettings))'
def COS(a): return f'(Math|Trig|Cos(Degrees) {a})'
def SIN(a): return f'(Math|Trig|Sin(Degrees) {a})'
def TAN(a): return f'(Math|Trig|Tan(Degrees) {a})'
def MAX(a, b): return f'(Math|Float|Max(Float) {a} {b})'
def MIN(a, b): return f'(Math|Float|Min(Float) {a} {b})'
ACT = '(Transformation|GetActorLocation)'

F = {}

F['UpdateEffHeight'] = f'''(fn UpdateEffHeight ()
  {SV('EffHeightCm', f"(select {V('KeepGrowthRate')} (* {SETT('SculptureHeightCm')} (/ {SETT('ExperienceDurationSec')} {MAX(V('RefDurationSec'), 1.0)})) {SETT('SculptureHeightCm')})")}
  (Rendering|Material|SetScalarParameterValue "/Game/Sculpt/Core/MPC_Experience.MPC_Experience" "SculptureHeightCm" {V('EffHeightCm')}))'''

# orbit point at yaw a, elevation e (deg), distance d around the look point
def ORBIT(a, e, d):
    return ('(Math|Vector|MakeVector '
            f'(+ (.x {ACT}) (* (* {d} {COS(e)}) {COS(a)})) '
            f'(+ (.y {ACT}) (* (* {d} {COS(e)}) {SIN(a)})) '
            f"(+ {V('SideLookZ')} (* {d} {SIN(e)})))")
LOOK = f"(Math|Vector|MakeVector (.x {ACT}) (.y {ACT}) {V('SideLookZ')})"

def LIGHT(var, yaw, elev, distmul, lux):
    d = f"(* {V('SideDist')} {distmul})"
    pos = ORBIT(f"(+ {V('SideAngleDeg')} {yaw})", elev, d)
    return f'''(Utilities|IsValid {V(var)}
      (:"Is Valid"
        (Transformation|SetWorldLocationAndRotation {V(var)} {pos} (Math|Rotator|FindLookAtRotation {pos} {LOOK}))
        (Rendering|Components|Light|SetIntensity {V(var)} (* {lux} (* (/ {d} 100.0) (/ {d} 100.0))))
        (Rendering|Lighting|SetOuterConeAngle {V(var)} {V('SideConeDeg')})
        (Rendering|Lighting|SetInnerConeAngle {V(var)} (* {V('SideConeDeg')} 0.6))
        (Rendering|Lighting|SetAttenuationRadius {V(var)} (* {d} 3.0))))'''

TRUNK_N = '(Components|InstancedStaticMesh|GetInstanceCount (Variables|Weaver|GetKnotTrunkISM))'
HV = f"(/ {V('SideFOVDeg')} 2.0)"                                    # half horizontal fov
VV = f"(Math|Trig|Atan(Degrees) (/ {TAN(HV)} {MAX(V('SideAspect'), 0.1)}))"  # half vertical fov

F['SideViewTick'] = f'''(fn SideViewTick (Dt)
  (Variables|SideView|SetSideAngleDeg (+ {V('SideAngleDeg')} (* {V('SideOrbitDegPerSec')} Dt)))
  (CallFunction|SideTrackReset)
  (if {D('HasPrevTrunk')}
    {SV('SideTrackTop', MAX(V('SideTrackTop'), f"(- (.z {D('PrevTrunkPt')}) (.z {ACT}))"))}
    {SV('SideTrackR', MAX(V('SideTrackR'), f"(Math|Vector|VectorLengthXY (Math|Vector|MakeVector (- (.x {D('PrevTrunkPt')}) (.x {ACT})) (- (.y {D('PrevTrunkPt')}) (.y {ACT})) 0.0))"))})
  {SV('SideTargetH', f"(select {V('SideFollowGrowth')} (Math|Float|Clamp(Float) (+ {V('SideTrackTop')} {V('SidePieceMarginCm')}) {V('SideMinFrameCm')} (+ {V('EffHeightCm')} {V('SidePieceMarginCm')})) (+ {V('EffHeightCm')} {V('SidePieceMarginCm')}))")}
  {SV('SideTargetR', MAX(f"(+ {V('SideTrackR')} {V('SidePieceMarginCm')})", f"(* {V('SideMinFrameCm')} 0.25)"))}
  {SV('SideFrameH', f"(select (<= {V('SideFrameH')} 0.0) {V('SideTargetH')} (Math|Interpolation|FInterpTo {V('SideFrameH')} {V('SideTargetH')} Dt {V('SideFrameEase')}))")}
  {SV('SideFrameR', f"(select (<= {V('SideFrameR')} 0.0) {V('SideTargetR')} (Math|Interpolation|FInterpTo {V('SideFrameR')} {V('SideTargetR')} Dt {V('SideFrameEase')}))")}
  {SV('SideLookZ', f"(+ (.z {ACT}) (* {V('SideFrameH')} 0.5))")}
  {SV('SideDist', f"(select {V('SideAutoFit')} (* {MAX(f'(+ (/ (* {V('SideFrameH')} 0.5) {TAN(VV)}) {V('SideFrameR')})', f'(/ {V('SideFrameR')} {SIN(HV)})')} {V('SideFitMargin')}) {V('SideDistanceCm')})")}
  {SV('SideConeDeg', f"(Math|Float|Clamp(Float) (* (Math|Trig|Atan2(Degrees) (Math|Vector|VectorLength (Math|Vector|MakeVector {V('SideFrameR')} 0.0 (* {V('SideFrameH')} 0.5))) (* {V('SideDist')} 0.9)) 1.35) 8.0 80.0)")}
  (Transformation|SetWorldLocationAndRotation (Variables|Default|GetSideCapture) {ORBIT(V('SideAngleDeg'), V('SideElevDeg'), V('SideDist'))} (Math|Rotator|FindLookAtRotation {ORBIT(V('SideAngleDeg'), V('SideElevDeg'), V('SideDist'))} {LOOK}))
  (CallFunction|PlaceSideKeyLight)
  (CallFunction|PlaceSideRimLight)
  (CallFunction|PlaceSideFillLight)
  (CallFunction|ScaleSideGround)
  (CallFunction|SyncSideCopies))'''

# IsValid is a multi-exec macro: nothing may follow it in a body, so each guarded block is its own small function
F['SideTrackReset'] = f'''(fn SideTrackReset ()
  (Utilities|IsValid (Variables|Weaver|GetKnotTrunkISM)
    (:"Is Valid"
      (if (== {TRUNK_N} 0)
        {SV('SideTrackTop', '0.0')}
        {SV('SideTrackR', '0.0')}))))'''
F['PlaceSideKeyLight'] = f'''(fn PlaceSideKeyLight ()
  {LIGHT('SideKeyLightC', V('SideKeyYawDeg'), V('SideKeyElevDeg'), 0.9, V('SideKeyLux'))})'''
F['PlaceSideRimLight'] = f'''(fn PlaceSideRimLight ()
  {LIGHT('SideRimLightC', V('SideRimYawDeg'), V('SideRimElevDeg'), 0.9, V('SideRimLux'))})'''
F['PlaceSideFillLight'] = f'''(fn PlaceSideFillLight ()
  {LIGHT('SideFillLightC', V('SideFillYawDeg'), V('SideFillElevDeg'), 0.9, V('SideFillLux'))})'''
F['ScaleSideGround'] = f'''(fn ScaleSideGround ()
  (Utilities|IsValid {V('SideGroundC')}
    (:"Is Valid"
      (Transformation|SetWorldScale3D {V('SideGroundC')} (Math|Vector|MakeVector (/ (* {V('SideFrameR')} 12.0) 100.0) (/ (* {V('SideFrameR')} 12.0) 100.0) 0.01)))))'''

NAMES = [('SideKeyLight', 'SideKeyLightC', 'SpotLightComponent'), ('SideRimLight', 'SideRimLightC', 'SpotLightComponent'),
         ('SideFillLight', 'SideFillLightC', 'SpotLightComponent'),
         ('SideGround', 'SideGroundC', 'StaticMeshComponent')]
MATCH = '\n'.join(f'''    (if (Utilities|String|EqualExactly(String) (Utilities|GetObjectName c) "{n}")
      (bind sc{i} (Utilities|Casting|CastTo{cls} :Object c)
        (:then {SV(v, f'sc{i}')})
        (:CastFailed)))''' for i, (n, v, cls) in enumerate(NAMES))
# Colours + exposure are applied at BeginPlay from class-default variables, so the generator placed in L_Experience
# (whose components keep their old per-instance values) follows the class defaults without re-saving the map.
COLOR_SET = '\n'.join(f"  (Rendering|Components|Light|SetLightColor {V(v)} :NewLightColor {V(c)} :bSRGB true)"
                      for v, c in (('SideKeyLightC', 'SideKeyColor'), ('SideFillLightC', 'SideFillColor'),
                                   ('SideRimLightC', 'SideRimColor')))
F['SideLightSetup'] = f'''(fn SideLightSetup ()
  (for c (Actor|GetComponentsByClass "/Script/Engine.SceneComponent")
{MATCH})
{COLOR_SET}
  (Class|SceneCaptureComponent2D|SetPostProcessSettings :self {D('SideCapture')} :PostProcessSettings {V('SidePostProcess')})
  (Utilities|IsValid {V('SideGroundC')}
    (:"Is Valid"
      (Rendering|SceneCapture|ShowOnlyComponent (Variables|Default|GetSideCapture) {V('SideGroundC')})
      (Rendering|SetVisibility {V('SideGroundC')} {V('SideGround')}))))'''

json.dump(F, open(sys.argv[1], 'w'))
print({k: len(v) for k, v in F.items()})
