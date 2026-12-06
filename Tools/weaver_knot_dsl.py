"""DSL source for the Weaver's sculpture knots in BP_SculptureGenerator (run with local Python 3.12, writes JSON
that the editor loads and passes to write_graph_dsl). Each Weaver note (StartJump) calls AddWeaverKnot:
9 points in 3 groups of 3 around the newest trunk point; the participant's distance to the Weaver sets the
radius, their gaze on it sets how many of the 36 point pairs get a line (KnotPairA/B, priority order), and one
stitch runs from a knot point back down the trunk, reaching further for longer gaps to the next note."""
import json, sys


def D(n): return f'(Variables|Default|Get{n})'
def W(n): return f'(Variables|Weaver|Get{n})'
def SW(n, x): return f'(Variables|Weaver|Set{n} {x})'
def SETT(n): return f'(Class|BPExperienceSettings|Get{n} (Variables|Default|GetSettings))'
def RFS(a, b): return f'(Math|Random|RandomFloatInRangeFromStream (Variables|Default|GetStream) {a} {b})'
def ARR(n, i): return f'(Utilities|Array|Get(acopy) {W(n)} {i})'
def COS(a): return f'(Math|Trig|Cos(Degrees) {a})'
def SIN(a): return f'(Math|Trig|Sin(Degrees) {a})'
def CLAMP01(x): return f'(Math|Float|Clamp(Float) {x})'
def SUB(a, b): return '(Math|Vector|MakeVector ' + ' '.join(f'(- (.{c} {a}) (.{c} {b}))' for c in 'xyz') + ')'
def LINE_XF(a, b, thick):
    d = SUB(b, a)
    return (f'(Math|Transform|MakeTransform (Math|Vector|MakeVector (* (+ (.x {a}) (.x {b})) 0.5) (* (+ (.y {a}) (.y {b})) 0.5) (* (+ (.z {a}) (.z {b})) 0.5)) '
            f'(Math|Rotator|MakeRotFromZ {d}) (Math|Vector|MakeVector (/ {thick} 100.0) (/ {thick} 100.0) (/ (Math|Vector|VectorLength {d}) 100.0)))')
UNDER_MAX = f'(< {D("InstanceCount")} {SETT("MaxSculptureInstances")})'
INC = f'(Variables|Default|SetInstanceCount (+ {D("InstanceCount")} 1))'

ADD_LINE = f'''(fn AddWeaverLine (A B)
  (if {UNDER_MAX}
    (Components|InstancedStaticMesh|AddInstance (Variables|Weaver|GetKnotLineISM) {LINE_XF('A', 'B', W('KnotLineCm'))} true)
    (Components|InstancedStaticMesh|AddInstance (Variables|Weaver|GetKnotSideLineISM) {LINE_XF('A', 'B', f"(* {W('KnotLineCm')} {W('SideKnotLineMul')})")} true)
    {INC}))'''

def SPH_XF(p, cm):
    return f'(Math|Transform|MakeTransform {p} "0, 0, 0" (Math|Vector|MakeVector (/ {cm} 100.0) (/ {cm} 100.0) (/ {cm} 100.0)))'

ADD_PT = f'''(fn AddWeaverPoint (P)
  (if {UNDER_MAX}
    (Components|InstancedStaticMesh|AddInstance (Variables|Weaver|GetKnotPtISM) {SPH_XF('P', W('KnotPointCm'))} true)
    (Components|InstancedStaticMesh|AddInstance (Variables|Weaver|GetKnotSidePtISM) {SPH_XF('P', f"(* {W('KnotPointCm')} {W('SideKnotPtMul')})")} true)
    {INC}))'''

# group centre: KnotC + R*(cos(a)*Fwd + sin(a)*Right) of the frame whose Z is the trunk axis
ANG = f"(+ {W('KnotYaw')} (* 120.0 (Math|Conversions|ToFloat(Integer) g)))"
FWD = f"(Math|Vector|GetForwardVector {W('KnotRot')})"
RGT = f"(Math|Vector|GetRightVector {W('KnotRot')})"
GC = '(Math|Vector|MakeVector ' + ' '.join(
    f"(+ (.{c} {W('KnotC')}) (* {W('KnotR')} (+ (* {COS(ANG)} (.{c} {FWD})) (* {SIN(ANG)} (.{c} {RGT})))))" for c in 'xyz') + ')'
PT = '(Math|Vector|MakeVector ' + ' '.join(f"(+ (.{c} {W('TmpGC')}) (* (.{c} rv) sp))" for c in 'xyz') + ')'
TRUNK = '(Variables|Weaver|GetKnotTrunkISM)'
TC = f'(Components|InstancedStaticMesh|GetInstanceCount {TRUNK})'
DOT = '(+ (+ (* (.x fwd) (.x d)) (* (.y fwd) (.y d))) (* (.z fwd) (.z d)))'

ADD_KNOT = f'''(fn AddWeaverKnot (WeaverLoc DistCm GapMag)
  (if (and {D('Running')} {D('HasPrevTrunk')})
    (bind cam (Game|GetPlayerCameraManager 0))
    (bind camloc (Camera|GetCameraLocation cam))
    (bind fwd (Math|Vector|GetForwardVector (Camera|GetCameraRotation cam)))
    (bind d {SUB('WeaverLoc', 'camloc')})
    {SW('KnotR', f"(Math|Float|Lerp {W('KnotRadiusNearCm')} {W('KnotRadiusFarCm')} {CLAMP01(f'(/ (- DistCm {W("KnotDistNearCm")}) (Math|Float|Max(Float) (- {W("KnotDistFarCm")} {W("KnotDistNearCm")}) 1.0))')})")}
    {SW('KnotGaze', CLAMP01(f"(/ (- (/ {DOT} (Math|Float|Max(Float) (Math|Vector|VectorLength d) 1.0)) {W('KnotGazeMinDot')}) (Math|Float|Max(Float) (- 1.0 {W('KnotGazeMinDot')}) 0.01))"))}
    {SW('KnotLines', f"(Math|Integer|Clamp(Integer) (Math|Float|Round (Math|Float|Lerp (Math|Conversions|ToFloat(Integer) {W('KnotLinesMin')}) (Math|Conversions|ToFloat(Integer) {W('KnotLinesMax')}) {W('KnotGaze')})) 0 (Utilities|Array|Length {W('KnotPairA')}))")}
    {SW('KnotC', D('PrevTrunkPt'))}
    {SW('KnotAxis', '(Math|Vector|MakeVector 0.0 0.0 1.0)')}
    (if (> {TC} 0)
      {SW('KnotAxis', f'(Math|Vector|GetUpVector (.rotation (Components|InstancedStaticMesh|GetInstanceTransform {TRUNK} (- {TC} 1) true)))')})
    {SW('KnotRot', f"(Math|Rotator|MakeRotFromZ {W('KnotAxis')})")}
    {SW('KnotYaw', f"(+ {W('KnotYaw')} (* {W('KnotTurnDeg')} (+ 0.5 GapMag)))")}
    (Utilities|Array|Clear {W('KnotPts')})
    (for g (range 3)
      {SW('TmpGC', GC)}
      (for j (range 3)
        (bind rv (Math|Random|RandomUnitVectorfromStream (Variables|Default|GetStream)))
        (bind sp (* (* {W('KnotR')} {W('KnotGroupSpread')}) {RFS(0.4, 1.0)}))
        (Utilities|Array|Add {W('KnotPts')} {PT})))
    (for i (range (Utilities|Array|Length {W('KnotPts')}))
      (CallFunction|AddWeaverPoint :P {ARR('KnotPts', 'i')}))
    (for k (range {W('KnotLines')})
      (CallFunction|AddWeaverLine :A {ARR('KnotPts', ARR('KnotPairA', 'k'))} :B {ARR('KnotPts', ARR('KnotPairB', 'k'))}))
    {SW('KnotStitchLen', f"(Math|Float|Lerp {W('StitchMinCm')} {W('StitchMaxCm')} (Math|Float|Clamp(Float) GapMag))")}
    {SW('KnotFound', 'false')}
    {SW('TmpStitch', W('KnotC'))}
    (for k (range (Math|Integer|Min(Integer) {TC} {W('StitchSearchMax')}))
      (if (not {W('KnotFound')})
        {SW('TmpStitch', f'(.location (Components|InstancedStaticMesh|GetInstanceTransform {TRUNK} (- (- {TC} 1) k) true))')}
        (if (>= (Math|Vector|VectorLength {SUB(W('TmpStitch'), W('KnotC'))}) {W('KnotStitchLen')})
          {SW('KnotFound', 'true')})))
    (if (> (Math|Vector|VectorLength {SUB(W('TmpStitch'), W('KnotC'))}) 1.0)
      (CallFunction|AddWeaverLine :A {ARR('KnotPts', '(Math|Random|RandomIntegerFromStream (Variables|Default|GetStream) 9)')} :B {W('TmpStitch')}))))'''

# BlueprintTools DSL cannot write component getters on this BP, so (like FacetSetup) look the ISMs up by name once
CLEAR_KNOTS = '\n  '.join(f'(Components|InstancedStaticMesh|ClearInstances {W(v)})' for v in ('KnotPtISM', 'KnotLineISM', 'KnotSidePtISM', 'KnotSideLineISM'))
# WeaverReset (end of ResetSculpture) clears the knot points, lines (ISM_WeaverLine: on the floor, unlike ISM_Stem) and side copies
RESET = f'''(fn WeaverReset ()
  (Utilities|IsValid {W('KnotPtISM')}
    (:"Is Valid"
      {CLEAR_KNOTS})))'''
NAMES = [('ISM_WeaverLine', 'KnotLineISM'), ('ISM_WeaverPt', 'KnotPtISM'), ('ISM_SideWeaverPt', 'KnotSidePtISM'),
         ('ISM_SideWeaverLine', 'KnotSideLineISM'), ('ISM_Trunk', 'KnotTrunkISM')]
MATCH = '\n'.join(f'''    (if (Utilities|String|EqualExactly(String) (Utilities|GetObjectName c) "{n}")
      (bind ism{i} (Utilities|Casting|CastToInstancedStaticMeshComponent :Object c)
        (:then {SW(v, f'ism{i}')})
        (:CastFailed)))''' for i, (n, v) in enumerate(NAMES))
SETUP = f'''(fn WeaverSetup ()
  (for c (Actor|GetComponentsByClass "/Script/Engine.InstancedStaticMeshComponent")
{MATCH})
  (Rendering|SceneCapture|ShowOnlyComponent (Variables|Default|GetSideCapture) {W('KnotSidePtISM')})
  (Rendering|SceneCapture|ShowOnlyComponent (Variables|Default|GetSideCapture) {W('KnotSideLineISM')})
  {CLEAR_KNOTS})'''

out = {'AddWeaverLine': ADD_LINE, 'AddWeaverPoint': ADD_PT, 'AddWeaverKnot': ADD_KNOT, 'WeaverSetup': SETUP, 'WeaverReset': RESET}
json.dump(out, open(sys.argv[1], 'w'))
print({k: len(v) for k, v in out.items()})
