"""Source of the BP_Entity_Weaver v2 function graphs (Blueprint graph DSL, built into the BP by an editor session; NOT run
at runtime). Generate F (fn name -> DSL) with a normal Python 3.12, then in the editor: delete each function's non-entry
nodes and BlueprintTools.write_graph_dsl(graph, F[fn]). The event graph (WebTick on EventOnEntityTick, empty
EventMoveStep/EventLureStep, AssignOnAudioPlaybackPercent on Voice -> OnLoopPercent) was wired by hand; see DEV_PLAN.
Lines: intra-cluster (Lines ISM), inter-cluster (InterLines), anchors (AnchorLines); each group regrows after a jump
when its Regrow* toggle is on, else it stays and stretches with the points."""
JUMPVARS = {'NoteTimes', 'LoopSec', 'MaxGapSec', 'JumpMinCm', 'JumpMaxCm', 'JumpDurMin', 'JumpDurMax', 'ClusterOrbitDeg', 'PointOrbitDeg',
            'PitchJitterDeg', 'ClusterPitchMaxDeg', 'WanderRangeCm', 'AnchorGrowSec'}
LINEVARS = {'RegrowAnchors', 'RegrowInterLines', 'RegrowIntraLines', 'LineGrowSec', 'InterLinksPerPair'}
def V(n): return f'(Variables|{"Jump" if n in JUMPVARS else "Lines" if n in LINEVARS else "Default"}|Get{n})'
def L(n): return f'(Variables|Look|Get{n})'
def J(n): return f'(Variables|Jump|Get{n})'
def S(n, x): return f'(Variables|Default|Set{n} {x})'
def G(arr, i): return f'(Utilities|Array|Get(acopy) {V(arr)} {i})'
def LEN(arr): return f'(Utilities|Array|Length {V(arr)})'
def ADD(arr, x): return f'(Utilities|Array|Add {V(arr)} {x})'
def SET(arr, i, x): return f'(Utilities|Array|SetArrayElem {V(arr)} {i} {x})'
def CLR(arr): return f'(Utilities|Array|Clear {V(arr)})'
def LERP(a, b, s): return f'(Math|Float|Lerp {a} {b} {s})'
COS = '(Math|Trig|Cos(Degrees) {})'.format
SIN = '(Math|Trig|Sin(Degrees) {})'.format
LS = V('LookStream')
def RFS(a, b): return f'(Math|Random|RandomFloatInRangeFromStream {LS} {a} {b})'
def RF(a, b): return f'(Math|Random|RandomFloatInRange {a} {b})'
def SPH(r, p, y):  # spherical (deg) -> vector
    return f'(Math|Vector|MakeVector (* {r} (* {COS(p)} {COS(y)})) (* {r} (* {COS(p)} {SIN(y)})) (* {r} {SIN(p)}))'
def EASE(t):  # ease-out cubic
    return f'(- 1.0 (* (- 1.0 {t}) (* (- 1.0 {t}) (- 1.0 {t}))))'
def LINE_XF(a, b, thick):
    d = f'(- {b} {a})'
    return (f'(Math|Transform|MakeTransform (Math|Vector|MakeVector (* (+ (.x {a}) (.x {b})) 0.5) (* (+ (.y {a}) (.y {b})) 0.5) (* (+ (.z {a}) (.z {b})) 0.5)) '
            f'(Math|Rotator|MakeRotfromZ {d}) (Math|Vector|MakeVector (/ {thick} 100.0) (/ {thick} 100.0) (/ (Math|Vector|VectorLength {d}) 100.0)))')
def GROWPT(a, b, g):  # a + (b - a) * g
    return '(Math|Vector|MakeVector ' + ' '.join(f'(+ (.{c} {a}) (* (- (.{c} {b}) (.{c} {a})) {g}))' for c in 'xyz') + ')'
def GROWN_LINE(a, e, thick, ge):  # line a->e (e = grown end, bound); thickness snaps to 0 when fully hidden
    return LINE_XF(a, e, f'(* {thick} (Math|Float|Min(Float) 1.0 (* 20.0 {ge})))')

ARRAYS = ['Pts', 'PtCluster', 'PYawA', 'PYawB', 'PPitchA', 'PPitchB', 'PRad', 'CYawA', 'CYawB', 'CPitchA', 'CPitchB', 'CRadA', 'CRadB', 'LinkA', 'LinkB', 'ILinkA', 'ILinkB']
F = {}

F['ComputePositions'] = f'''(fn ComputePositions (S)
  {CLR('CPos')}
  (for c (range {LEN('CYawA')})
    {ADD('CPos', SPH(LERP(G('CRadA', 'c'), G('CRadB', 'c'), 'S'), LERP(G('CPitchA', 'c'), G('CPitchB', 'c'), 'S'), LERP(G('CYawA', 'c'), G('CYawB', 'c'), 'S')))})
  {CLR('Pts')}
  (for i (range {LEN('PtCluster')})
    (bind o {SPH(G('PRad', 'i'), LERP(G('PPitchA', 'i'), G('PPitchB', 'i'), 'S'), LERP(G('PYawA', 'i'), G('PYawB', 'i'), 'S'))})
    {ADD('Pts', f"(+ {G('CPos', G('PtCluster', 'i'))} o)")}))'''

PS = f"(/ {L('PointSizeCm')} 100.0)"
F['DrawWeb'] = f'''(fn DrawWeb ()
  {S('IntraE', EASE(V('IntraGrow')))}
  {S('InterE', EASE(V('InterGrow')))}
  {CLR('PtXf')}
  (for i (range {LEN('Pts')})
    {ADD('PtXf', f'(Math|Transform|MakeTransform {G("Pts", "i")} "0, 0, 0" (Math|Vector|MakeVector {PS} {PS} {PS}))')})
  (Components|InstancedStaticMesh|BatchUpdateInstancesTransforms {V('Points')} :StartInstanceIndex 0 :NewInstancesTransforms {V('PtXf')} :bWorldSpace false :bMarkRenderStateDirty true)
  {CLR('LineXfs')}
  (for k (range {LEN('LinkA')})
    (bind a {G('Pts', G('LinkA', 'k'))})
    (bind b {G('Pts', G('LinkB', 'k'))})
    (bind e {GROWPT('a', 'b', V('IntraE'))})
    {ADD('LineXfs', GROWN_LINE('a', 'e', L('LineThickCm'), V('IntraE')))})
  (Components|InstancedStaticMesh|BatchUpdateInstancesTransforms {V('Lines')} :StartInstanceIndex 0 :NewInstancesTransforms {V('LineXfs')} :bWorldSpace false :bMarkRenderStateDirty true)
  {CLR('ILineXfs')}
  (for k (range {LEN('ILinkA')})
    (bind a {G('Pts', G('ILinkA', 'k'))})
    (bind b {G('Pts', G('ILinkB', 'k'))})
    (bind e {GROWPT('a', 'b', V('InterE'))})
    {ADD('ILineXfs', GROWN_LINE('a', 'e', L('LineThickCm'), V('InterE')))})
  (Components|InstancedStaticMesh|BatchUpdateInstancesTransforms {V('InterLines')} :StartInstanceIndex 0 :NewInstancesTransforms {V('ILineXfs')} :bWorldSpace false :bMarkRenderStateDirty true))'''

F['BuildAnchors'] = f'''(fn BuildAnchors ()
  {CLR('AnchorIdx')}
  {CLR('AnchorDir')}
  {CLR('AnchorLen')}
  (if (> {LEN('Pts')} 0)
    (for k (range {L('AnchorCount')})
      {ADD('AnchorIdx', f"(Math|Random|RandomIntegerInRange 0 (- {LEN('Pts')} 1))")}
      {ADD('AnchorDir', f"(Math|Vector|Normalize (+ (Math|Random|RandomUnitVector) (Math|Vector|Normalize {G('Pts', G('AnchorIdx', 'k'))})))")}
      {ADD('AnchorLen', RF(L('AnchorMinCm'), L('AnchorMaxCm')))}))
  {S('AnchorGrow', '0.0')}
  (Components|InstancedStaticMesh|ClearInstances {V('AnchorLines')}))'''

F['DrawAnchors'] = f'''(fn DrawAnchors ()
  (Components|InstancedStaticMesh|ClearInstances {V('AnchorLines')})
  (if (> {V('AnchorGrow')} 0.01)
    (for k (range {LEN('AnchorIdx')})
      (bind a {G('Pts', G('AnchorIdx', 'k'))})
      (bind len (* {G('AnchorLen', 'k')} {EASE(V('AnchorGrow'))}))
      (Components|InstancedStaticMesh|AddInstance {V('AnchorLines')} {LINE_XF('a', f"(+ a (Math|Vector|MakeVector (* (.x {G('AnchorDir', 'k')}) len) (* (.y {G('AnchorDir', 'k')}) len) (* (.z {G('AnchorDir', 'k')}) len)))", f"(* {L('LineThickCm')} 0.7)")} false)))
  (CallFunction|TagAnchors))'''

# Idle float ids (M_WeaverGlow reads PerInstanceCustomData 0 / 1 = the point index at the instance's -z / +z end and
# gives every index its own phase + speed, so each point floats on its own and its line ends follow it exactly).
# Instance order = array order: Points i, Lines k <-> LinkA/LinkB[k], InterLines k <-> ILinkA/ILinkB[k],
# AnchorLines k <-> AnchorIdx[k] (free end = 1000 + k). TagWeb is spliced into BuildLook right after its DrawWeb call.
def CD(ism, idx, slot, val):
    return f"(Components|InstancedStaticMesh|SetCustomDataValue {V(ism)} :InstanceIndex {idx} :CustomDataIndex {slot} :CustomDataValue {val} :bMarkRenderStateDirty true)"
TOF = '(Math|Conversions|ToFloat(Integer) {})'.format
F['TagWeb'] = f'''(fn TagWeb ()
  (Components|InstancedStaticMesh|SetNumCustomDataFloats {V('Points')} :InNumCustomDataFloats 2)
  (Components|InstancedStaticMesh|SetNumCustomDataFloats {V('Lines')} :InNumCustomDataFloats 2)
  (Components|InstancedStaticMesh|SetNumCustomDataFloats {V('InterLines')} :InNumCustomDataFloats 2)
  (Components|InstancedStaticMesh|SetNumCustomDataFloats {V('AnchorLines')} :InNumCustomDataFloats 2)
  (for i (range {LEN('Pts')})
    {CD('Points', 'i', 0, TOF('i'))}
    {CD('Points', 'i', 1, TOF('i'))})
  (for k (range {LEN('LinkA')})
    {CD('Lines', 'k', 0, TOF(G('LinkA', 'k')))}
    {CD('Lines', 'k', 1, TOF(G('LinkB', 'k')))})
  (for k (range {LEN('ILinkA')})
    {CD('InterLines', 'k', 0, TOF(G('ILinkA', 'k')))}
    {CD('InterLines', 'k', 1, TOF(G('ILinkB', 'k')))}))'''
F['TagAnchors'] = f'''(fn TagAnchors ()
  (for k (range (Components|InstancedStaticMesh|GetInstanceCount {V('AnchorLines')}))
    {CD('AnchorLines', 'k', 0, TOF(G('AnchorIdx', 'k')))}
    {CD('AnchorLines', 'k', 1, TOF('(+ k 1000)'))}))'''

LSPREAD = L('ClusterSpreadCm')
F['BuildLook'] = f'''(fn BuildLook ()
  (Components|InstancedStaticMesh|ClearInstances {V('Lines')})
  (Components|InstancedStaticMesh|ClearInstances {V('Points')})
  (Components|InstancedStaticMesh|ClearInstances {V('AnchorLines')})
  (Components|InstancedStaticMesh|ClearInstances {V('InterLines')})
  {' '.join(CLR(a) for a in ARRAYS)}
  {S('LookStream', '(Math|Random|MakeRandomStream (+ (Class|BPExperienceSettings|GetRandomSeed (Variables|Default|GetSettings)) 50))')}
  (for c (range {L('ClusterCount')})
    {S('TmpS', f"(+ (* (/ 360.0 (Math|Float|Max(Float) (Math|Conversions|ToFloat(Integer) {L('ClusterCount')}) 1.0)) (Math|Conversions|ToFloat(Integer) c)) {RFS(-25.0, 25.0)})")}
    {ADD('CYawA', V('TmpS'))} {ADD('CYawB', V('TmpS'))}
    {S('TmpS', RFS(f"(- 0.0 {J('ClusterPitchMaxDeg')})", J('ClusterPitchMaxDeg')))}
    {ADD('CPitchA', V('TmpS'))} {ADD('CPitchB', V('TmpS'))}
    {S('TmpS', RFS(f'(* 0.45 {LSPREAD})', LSPREAD))}
    {ADD('CRadA', V('TmpS'))} {ADD('CRadB', V('TmpS'))}
    (for k (range {L('PointsPerCluster')})
      {ADD('PtCluster', 'c')}
      {S('TmpS', RFS(0.0, 360.0))}
      {ADD('PYawA', V('TmpS'))} {ADD('PYawB', V('TmpS'))}
      {S('TmpS', RFS(-70.0, 70.0))}
      {ADD('PPitchA', V('TmpS'))} {ADD('PPitchB', V('TmpS'))}
      {ADD('PRad', RFS(f"(* 0.3 {L('ClusterRadiusCm')})", L('ClusterRadiusCm')))}))
  (CallFunction|ComputePositions :S 1.0)
  (for i (range {LEN('Pts')})
    (Components|InstancedStaticMesh|AddInstance {V('Points')} (Math|Transform|MakeTransform {G('Pts', 'i')}) false)
    (for j (range (+ i 1) {LEN('Pts')})
      (if (and (== {G('PtCluster', 'i')} {G('PtCluster', 'j')}) (< (Math|Vector|VectorLength (- {G('Pts', 'j')} {G('Pts', 'i')})) {L('MaxLinkCm')}))
        {ADD('LinkA', 'i')}
        {ADD('LinkB', 'j')}
        (Components|InstancedStaticMesh|AddInstance {V('Lines')} (Math|Transform|MakeTransform {G('Pts', 'i')}) false))))
  (for c1 (range {L('ClusterCount')})
    (for c2 (range (+ c1 1) {L('ClusterCount')})
      (for k (range {V('InterLinksPerPair')})
        {ADD('ILinkA', f"(+ (* c1 {L('PointsPerCluster')}) (Math|Random|RandomIntegerInRangeFromStream {LS} 0 (- {L('PointsPerCluster')} 1)))")}
        {ADD('ILinkB', f"(+ (* c2 {L('PointsPerCluster')}) (Math|Random|RandomIntegerInRangeFromStream {LS} 0 (- {L('PointsPerCluster')} 1)))")}
        (Components|InstancedStaticMesh|AddInstance {V('InterLines')} (Math|Transform|MakeTransform {G('Pts', 'c1')}) false))))
  {S('IntraGrow', '1.0')}
  {S('InterGrow', '1.0')}
  (CallFunction|DrawWeb)
  (CallFunction|BuildAnchors)
  {S('AnchorGrow', '1.0')}
  (CallFunction|DrawAnchors))'''

MAG = V('JumpMag')
CSIGN = COS('(* 180.0 (Math|Conversions|ToFloat(Integer) ' + G('PtCluster', 'i') + '))')
PYAWB = '(+ ' + G('PYawA', 'i') + ' (* (* (* ' + J('PointOrbitDeg') + ' ' + MAG + ') ' + RF(0.5, 1.5) + ') ' + CSIGN + '))'
F['StartJump'] = f'''(fn StartJump (Gap)
  (if (> {LEN('PtCluster')} 0)
    {S('JumpMag', f"(Math|Float|Clamp(Float) (/ Gap (Math|Float|Max(Float) {J('MaxGapSec')} 0.1)) 0.1 1.0)")}
    {S('TmpS', f"(select {V('Jumping')} {EASE(V('JumpT'))} 1.0)")}
    (for c (range {LEN('CYawA')})
      {SET('CYawA', 'c', LERP(G('CYawA', 'c'), G('CYawB', 'c'), V('TmpS')))}
      {SET('CPitchA', 'c', LERP(G('CPitchA', 'c'), G('CPitchB', 'c'), V('TmpS')))}
      {SET('CRadA', 'c', LERP(G('CRadA', 'c'), G('CRadB', 'c'), V('TmpS')))}
      {SET('CYawB', 'c', f"(+ {G('CYawA', 'c')} (* (* {J('ClusterOrbitDeg')} {MAG}) {RF(0.6, 1.4)}))")}
      {SET('CPitchB', 'c', f"(Math|Float|Clamp(Float) (+ {G('CPitchA', 'c')} (* {RF(-1.0, 1.0)} (* {J('PitchJitterDeg')} {MAG}))) (- 0.0 {J('ClusterPitchMaxDeg')}) {J('ClusterPitchMaxDeg')})")}
      {SET('CRadB', 'c', f"(Math|Float|Clamp(Float) (+ {G('CRadA', 'c')} (* {RF(-1.0, 1.0)} (* (* 0.35 {LSPREAD}) {MAG}))) (* 0.45 {LSPREAD}) {LSPREAD})")})
    (for i (range {LEN('PtCluster')})
      {SET('PYawA', 'i', LERP(G('PYawA', 'i'), G('PYawB', 'i'), V('TmpS')))}
      {SET('PPitchA', 'i', LERP(G('PPitchA', 'i'), G('PPitchB', 'i'), V('TmpS')))}
      {SET('PYawB', 'i', PYAWB)}
      {SET('PPitchB', 'i', f"(Math|Float|Clamp(Float) (+ {G('PPitchA', 'i')} (* {RF(-1.0, 1.0)} (* {J('PitchJitterDeg')} {MAG}))) -75.0 75.0)")})
    {S('JumpFrom', '(Transformation|GetActorLocation)')}
    {S('TmpS', RF(0.0, 360.0))}
    (bind ctr (Transformation|GetActorLocation {V('PlaySpace')}))
    {S('JumpTo', f"(Math|Vector|MakeVector (+ {COS(V('TmpS'))} (/ (- (.x ctr) (.x {V('JumpFrom')})) (Math|Float|Max(Float) {J('WanderRangeCm')} 1.0))) (+ {SIN(V('TmpS'))} (/ (- (.y ctr) (.y {V('JumpFrom')})) (Math|Float|Max(Float) {J('WanderRangeCm')} 1.0))) 0.0)")}
    {S('JumpTo', f"(Math|Vector|Normalize {V('JumpTo')})")}
    {S('TmpS', LERP(J('JumpMinCm'), J('JumpMaxCm'), MAG))}
    (bind cl (Class|BPPlaySpace|ClamptoInset {V('PlaySpace')} (Math|Vector|MakeVector (+ (.x {V('JumpFrom')}) (* (.x {V('JumpTo')}) {V('TmpS')})) (+ (.y {V('JumpFrom')}) (* (.y {V('JumpTo')}) {V('TmpS')})) (+ (+ (.z ctr) (Variables|Personality|GetHoverHeightCm)) (* {RF(-15.0, 15.0)} {MAG})))))
    {S('JumpTo', 'cl')}
    {S('JumpDur', f"(Math|Float|Min(Float) {LERP(J('JumpDurMin'), J('JumpDurMax'), MAG)} (Math|Float|Max(Float) (* 0.8 Gap) 0.08))")}
    {S('JumpT', '0.0')}
    {S('Jumping', 'true')}
    (if {V('RegrowAnchors')}
      {S('AnchorGrow', '0.0')}
      (Components|InstancedStaticMesh|ClearInstances {V('AnchorLines')}))
    (if {V('RegrowIntraLines')}
      {S('IntraGrow', '0.0')})
    (if {V('RegrowInterLines')}
      {S('InterGrow', '0.0')})))'''

LT, PLT = V('LoopT'), V('PrevLoopT')
NT = 'nt'
LASTK = '(== k (- ' + LEN('NoteTimes') + ' 1))'
NGAP = '(+ (- ' + G('NoteTimes', '(select ' + LASTK + ' 0 (+ k 1))') + ' nt) (select ' + LASTK + ' ' + J('LoopSec') + ' 0.0))'
F['NoteTick'] = f'''(fn NoteTick ()
  (if {V('LoopValid')}
    {S('NoteHit', 'false')}
    (for k (range {LEN('NoteTimes')})
      (bind nt {G('NoteTimes', 'k')})
      (if (select (>= {LT} {PLT}) (and (> nt {PLT}) (<= nt {LT})) (or (> nt {PLT}) (<= nt {LT})))
        {S('NoteHit', 'true')}
        {S('NoteGap', NGAP)}))
    (if {V('NoteHit')}
      (CallFunction|StartJump :Gap {V("NoteGap")})))
  {S('PrevLoopT', LT)})'''

F['WebTick'] = f'''(fn WebTick (Dt)
  (CallFunction|NoteTick)
  (if {V('Jumping')}
    {S('JumpT', f"(Math|Float|Min(Float) (+ {V('JumpT')} (/ Dt (Math|Float|Max(Float) {V('JumpDur')} 0.05))) 1.0)")}
    (CallFunction|ComputePositions :S {EASE(V('JumpT'))})
    (CallFunction|DrawWeb)
    (CallFunction|DrawAnchors)
    (Transformation|SetActorLocation :NewLocation (Math|Vector|Lerp(Vector) {V('JumpFrom')} {V('JumpTo')} {EASE(V('JumpT'))}))
    (if (>= {V('JumpT')} 1.0)
      {S('Jumping', 'false')}
      (if {V('RegrowAnchors')}
        (CallFunction|BuildAnchors)))
    (else
      (if (or (< {V('AnchorGrow')} 1.0) (or (< {V('IntraGrow')} 1.0) (< {V('InterGrow')} 1.0)))
        {S('AnchorGrow', f"(Math|Float|Min(Float) (+ {V('AnchorGrow')} (/ Dt (Math|Float|Max(Float) {J('AnchorGrowSec')} 0.05))) 1.0)")}
        {S('IntraGrow', f"(Math|Float|Min(Float) (+ {V('IntraGrow')} (/ Dt (Math|Float|Max(Float) {V('LineGrowSec')} 0.05))) 1.0)")}
        {S('InterGrow', f"(Math|Float|Min(Float) (+ {V('InterGrow')} (/ Dt (Math|Float|Max(Float) {V('LineGrowSec')} 0.05))) 1.0)")}
        (CallFunction|DrawWeb)
        (CallFunction|DrawAnchors)))))'''

F['OnLoopPercent'] = f'''(fn OnLoopPercent (Pct)
  {S('LoopT', f"(* (- Pct (Math|Conversions|ToFloat(Integer) (Math|Float|Floor Pct))) {J('LoopSec')})")}
  {S('LoopValid', 'true')})'''

# Sculpture feed: each note, while the Weaver leads or is looked at, the generator adds a 9-point knot around the trunk
# (Tools/weaver_knot_dsl.py). StartJump's first node calls this (hooked in the editor with create_node, ahead of the
# body above, so a regenerated StartJump must keep that call).
F['FeedSculpture'] = f'''(fn FeedSculpture (Gap)
  (if (or (Utilities|String|EqualExactly(String) (Utilities|String|EnumtoString (Variables|Entity|GetState)) "Leading") (and (Variables|Entity|GetLookedAt) (> (Variables|Entity|GetPresence) 0.3)))
    (bind gen (Actor|GetActorOfClass "/Game/Sculpt/Sculpture/BP_SculptureGenerator.BP_SculptureGenerator_C"))
    (Utilities|IsValid gen
      (:"Is Valid" (Class|BPSculptureGenerator|AddWeaverKnot gen :WeaverLoc (Transformation|GetActorLocation) :DistCm (Math|Vector|Distance2D(Vector) (CallFunction|GetParticipantLoc) (Transformation|GetActorLocation)) :GapMag (Math|Float|Clamp(Float) (/ Gap (Math|Float|Max(Float) {J('MaxGapSec')} 0.1)) 0.1 1.0))))))'''

PARAMS = {'ComputePositions': [('S', 'float')], 'StartJump': [('Gap', 'float')], 'WebTick': [('Dt', 'float')], 'OnLoopPercent': [('Pct', 'float')], 'FeedSculpture': [('Gap', 'float')]}
ORDER = ['ComputePositions', 'DrawWeb', 'BuildAnchors', 'TagWeb', 'TagAnchors', 'DrawAnchors', 'StartJump', 'NoteTick', 'WebTick', 'OnLoopPercent', 'BuildLook', 'FeedSculpture']


if __name__ == '__main__':
    import json, sys
    json.dump(F, open(sys.argv[1], 'w'))
    print({k: len(v) for k, v in F.items()})
