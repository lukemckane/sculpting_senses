"""Editor-only builder (exec via run_python) for the INTEREST FINALE in BP_ExperienceDirector. Safe to re-run.

INTEREST (per entity TYPE; arrays indexed by the E_EntityType byte, 1 Monolith .. 6 Murmuration, index 0 unused).
Every Phase-1 frame until the finale, InterestTick reads each live entity (not Fading/Dormant) and accumulates
    present += dt
    look    += dt x bLookedAt                                   (gaze)
    near    += dt x Proximity                                   (entity's own 0..1 closeness, 0 at EntityProximityRangeCm)
    inside  += dt x (participant within InterestInsideRadiusCm, 2D)
    aligned += dt x (Facet only: Alignment >= AlignTrigger)
    score   += dt x InterestNorm x (InterestLookW x look + InterestNearW x near + InterestInsideW x inside
                                    + InterestAlignW x aligned)
The weights live on each ENTITY Blueprint (category "Interest", defaults on BP_EntityBase, per-entity overrides in
ENTITY_WEIGHTS below), so each entity is scored on the interaction it was designed for. InterestNorm is the
calibration multiplier that Tools/interest_calibrate.py suggests from playtest logs.
Interest RATE = score / max(present, InterestMinPresentSec): how engaged the participant was while the entity was
there, so stage time alone does not decide the favourite. InterestSeen[type] = its sequencer flag was ON this run.

LOG: one "[Sculpt] INTEREST <Type> present= look= near= inside= aligned= norm= score= rate=" line per seen type when
the finale starts (or at Finish if there was no finale), so playtest logs (Saved/Logs) can be calibrated.

FINALE: FinaleActive is a Sequencer bool track (LS_Experience). When it turns ON, FinaleBegin sorts every seen type
by rate, lowest first, into FinaleOrder and prints the order. From then on FinaleTick replaces SyncAll: it keeps every
type in FinaleOrder present (respawning ones that already left) and fades the first of FinaleOrder out every
FinaleDepartGapSec until only the favourite is left; it carries on leading until the run ends. The sequencer's entity
keys are ignored once the finale has started.

Wiring: EventTick's SyncAll call is replaced by DirectorSync (InterestTick, finale edge, then FinaleTick or SyncAll);
StartExperience calls InterestReset right after its entry; Finish calls InterestFinishReport right after its entry.
Existing Director functions are NOT rewritten: their DSL readback is lossy (wrong class prefixes).
"""
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as B, ContainerType

DIR = '/Game/Sculpt/Director/BP_ExperienceDirector'
GP = f'{DIR}.BP_ExperienceDirector:'
EBASE = '/Game/Sculpt/Entities/BP_EntityBase'
ENTS = '"/Game/Sculpt/Entities/BP_EntityBase.BP_EntityBase_C"'
TYPES = {1: 'Monolith', 2: 'Choir', 3: 'Tendril', 4: 'Weaver', 5: 'Facet', 6: 'Murmuration'}

# Entity-side weights (category "Interest" on BP_EntityBase; children override the defaults)
ENTITY_DEFAULTS = {'InterestLookW': 1.0, 'InterestNearW': 0.5, 'InterestInsideW': 0.0, 'InterestInsideRadiusCm': 60.0,
                   'InterestAlignW': 0.0, 'InterestNorm': 1.0}
ENTITY_WEIGHTS = {  # starting guesses; calibrate InterestNorm from playtests (Tools/interest_calibrate.py)
    'BP_Entity_Choir': {'InterestLookW': 0.3, 'InterestNearW': 0.3, 'InterestInsideW': 1.0, 'InterestInsideRadiusCm': 100.0},
    'BP_Entity_Facet': {'InterestLookW': 1.0, 'InterestNearW': 0.2, 'InterestAlignW': 2.0},
    'BP_Entity_Monolith': {'InterestLookW': 0.4, 'InterestNearW': 1.0},
    'BP_Entity_Weaver': {'InterestLookW': 1.0, 'InterestNearW': 0.5},
}

FLOATS = {'FinaleDepartGapSec': 20.0, 'InterestMinPresentSec': 15.0, 'FinaleNextDepartSec': 0.0,
          'FinaleBestScore': 0.0, 'TmpAlign': 0.0}
INTS = {'FinaleBestIdx': 0, 'TmpIdx': 0}
BOOLS = {'FinaleRunning': False}
STRINGS = {'FinaleLog': ''}
SIGNALS = ['InterestPresentSec', 'InterestLookSec', 'InterestNearSec', 'InterestInsideSec', 'InterestAlignSec']
ARRAYS = {'InterestScore': 'float', 'InterestRate': 'float', 'InterestSeen': 'bool', 'FinaleOrder': 'int',
          'InterestNormUsed': 'float',
          **{s: 'float' for s in SIGNALS}}
RETIRED = ['InterestLookWeight', 'InterestWalkWeight', 'InterestWalkRadiusCm']   # moved onto the entities


def F(n): return f'(Variables|Finale|Get{n})'
def SF(n, x): return f'(Variables|Finale|Set{n} {x})'
def GET(arr, i): return f'(Utilities|Array|Get(acopy) {F(arr)} {i})'
def ADD(arr, i, x): return f'(Utilities|Array|SetArrayElem {F(arr)} {i} (+ {GET(arr, i)} {x}))'
def EV(n, e): return f'(Class|BPEntityBase|Get{n} {e})'
def TYPESTR(i): return f'(Utilities|String|EnumtoString (Utilities|Enum|BytetoEnumE_EntityType {i}))'
def TYPESTR_INT(x): return f'(Utilities|String|EnumtoString (Utilities|Enum|BytetoEnumE_EntityType (Math|Conversions|ToByte(Integer) {x})))'
def STATE_IS_NOT(e, s): return f'(Utilities|String|NotEqualExactly(String) (Utilities|String|EnumtoString (Class|BPEntityBase|GetState {e})) "{s}")'
def FS(x): return f'(Utilities|String|ToString(Float) {x})'
def CAT(*parts):
    out = parts[0]
    for p in parts[1:]:
        out = f'(Utilities|String|Append {out} {p})'
    return out


DSL = {}

resets = '\n'.join(f'''  (Utilities|Array|Clear {F(a)})
  (Utilities|Array|Resize {F(a)} 7)''' for a in ARRAYS if a != 'FinaleOrder')
DSL['InterestReset'] = f'''(fn InterestReset ()
{resets}
  (Utilities|Array|Clear {F('FinaleOrder')})
  {SF('FinaleRunning', 'false')}
  {SF('FinaleLog', '""')}
  (Variables|Sequencer|SetFinaleActive false))'''

# Facet-only "aligned" signal; the cast is multi-exec, so it ends its own small function
DSL['InterestAlignOf'] = f'''(fn InterestAlignOf (E)
  {SF('TmpAlign', '0.0')}
  (bind fa (Utilities|Casting|CastToBP_Entity_Facet :Object E)
    (:then
      {SF('TmpAlign', '(select (>= (Class|BPEntityFacet|GetAlignment fa) (Class|BPEntityFacet|GetAlignTrigger fa)) 1.0 0.0)')})
    (:CastFailed)))'''

seen = '\n'.join(f'''  (if (Variables|Sequencer|Get{n}Active)
    (Utilities|Array|SetArrayElem {F('InterestSeen')} {i} true))''' for i, n in TYPES.items())
idx = '\n'.join(f'''      (if (Utilities|String|EqualExactly(String) ts {TYPESTR(i)})
        {SF('TmpIdx', i)})''' for i in TYPES)
K = F('TmpIdx')
DSL['InterestTick'] = f'''(fn InterestTick ()
{seen}
  (bind dt (Utilities|Time|GetWorldDeltaSeconds))
  (bind ploc (CallFunction|GetParticipantLoc))
  (bind ents (Actor|GetAllActorsOfClass {ENTS}))
  (for e ents
    (if (and {STATE_IS_NOT('e', 'Fading')} {STATE_IS_NOT('e', 'Dormant')})
      {SF('TmpIdx', '0')}
      (bind ts (Utilities|String|EnumtoString {EV('EntityType', 'e')}))
{idx}
      (CallFunction|InterestAlignOf :E e)
      (bind look (select {EV('LookedAt', 'e')} 1.0 0.0))
      (bind near {EV('Proximity', 'e')})
      (bind inside (select (< (Math|Vector|Distance2D(Vector) ploc (Transformation|GetActorLocation e)) {EV('InterestInsideRadiusCm', 'e')}) 1.0 0.0))
      (bind align {F('TmpAlign')})
      (bind add (* (* dt {EV('InterestNorm', 'e')}) (+ (+ (* {EV('InterestLookW', 'e')} look) (* {EV('InterestNearW', 'e')} near)) (+ (* {EV('InterestInsideW', 'e')} inside) (* {EV('InterestAlignW', 'e')} align)))))
      (if (> {K} 0)
        {ADD('InterestScore', K, 'add')}
        {ADD('InterestPresentSec', K, 'dt')}
        {ADD('InterestLookSec', K, '(* dt look)')}
        {ADD('InterestNearSec', K, '(* dt near)')}
        {ADD('InterestInsideSec', K, '(* dt inside)')}
        {ADD('InterestAlignSec', K, '(* dt align)')}
        (Utilities|Array|SetArrayElem {F('InterestNormUsed')} {K} {EV('InterestNorm', 'e')})))))'''

# Rates + one log line per seen type (raw signals, the InterestNorm the entity used, score, rate)
rates = '\n'.join(f'''  (Utilities|Array|SetArrayElem {F('InterestRate')} {i} (/ {GET('InterestScore', i)} (Math|Float|Max(Float) {GET('InterestPresentSec', i)} {F('InterestMinPresentSec')})))''' for i in TYPES)
lines = '\n'.join(f'''  (if {GET('InterestSeen', i)}
    (Development|PrintString {CAT(f'"[Sculpt] INTEREST {n} present="', FS(GET('InterestPresentSec', i)), '" look="', FS(GET('InterestLookSec', i)), '" near="', FS(GET('InterestNearSec', i)), '" inside="', FS(GET('InterestInsideSec', i)), '" aligned="', FS(GET('InterestAlignSec', i)), '" norm="', FS(GET('InterestNormUsed', i)), '" score="', FS(GET('InterestScore', i)), '" rate="', FS(GET('InterestRate', i)))} :Duration 10.0))''' for i, n in TYPES.items())
DSL['InterestReport'] = f'''(fn InterestReport ()
{rates}
{lines})'''

DSL['InterestFinishReport'] = f'''(fn InterestFinishReport ()
  (if (not {F('FinaleRunning')})
    (CallFunction|InterestReport)))'''

cand = '\n'.join(f'''    (if (and {GET('InterestSeen', i)} (and (not (Utilities|Array|ContainsItem {F('FinaleOrder')} {i})) (< {GET('InterestRate', i)} {F('FinaleBestScore')})))
      {SF('FinaleBestIdx', i)}
      {SF('FinaleBestScore', GET('InterestRate', i))})''' for i in TYPES)
DSL['FinaleBegin'] = f'''(fn FinaleBegin ()
  {SF('FinaleRunning', 'true')}
  (CallFunction|InterestReport)
  (Utilities|Array|Clear {F('FinaleOrder')})
  (for _ (range 6)
    {SF('FinaleBestIdx', '0')}
    {SF('FinaleBestScore', '1000000000.0')}
{cand}
    (if (> {F('FinaleBestIdx')} 0)
      (Utilities|Array|Add {F('FinaleOrder')} {F('FinaleBestIdx')})))
  {SF('FinaleLog', '"[Sculpt] FINALE order by interest rate, first to leave -> favourite:"')}
  (for o {F('FinaleOrder')}
    {SF('FinaleLog', CAT(F('FinaleLog'), '" "', TYPESTR_INT('o'), '"="', FS(GET('InterestRate', 'o'))))})
  (Development|PrintString {F('FinaleLog')} :Duration 10.0)
  {SF('FinaleNextDepartSec', f"(+ (Variables|Debug|GetExpTime) {F('FinaleDepartGapSec')})")})'''

sync = '\n'.join(f'''  (Variables|Default|SetTmpType (Utilities|Enum|BytetoEnumE_EntityType {i}))
  (CallFunction|SyncEntity :bWant (Utilities|Array|ContainsItem {F('FinaleOrder')} {i}))''' for i in TYPES)
DSL['FinaleTick'] = f'''(fn FinaleTick ()
  (if (and (> (Utilities|Array|Length {F('FinaleOrder')}) 1) (>= (Variables|Debug|GetExpTime) {F('FinaleNextDepartSec')}))
    (Development|PrintString (Utilities|String|Append "[Sculpt] Finale departs: " {TYPESTR_INT(GET('FinaleOrder', 0))}))
    (Utilities|Array|RemoveIndex {F('FinaleOrder')} 0)
    {SF('FinaleNextDepartSec', f"(+ (Variables|Debug|GetExpTime) {F('FinaleDepartGapSec')})")})
{sync})'''

DSL['DirectorSync'] = f'''(fn DirectorSync ()
  (if (not {F('FinaleRunning')})
    (CallFunction|InterestTick))
  (if (and (Variables|Sequencer|GetFinaleActive) (not {F('FinaleRunning')}))
    (CallFunction|FinaleBegin))
  (if {F('FinaleRunning')}
    (CallFunction|FinaleTick)
    (else
      (CallFunction|SyncAll))))'''

ORDER = ['InterestReset', 'InterestAlignOf', 'InterestTick', 'InterestReport', 'InterestFinishReport', 'FinaleBegin',
         'FinaleTick', 'DirectorSync']
PARAMS = {'InterestAlignOf': [('E', EBASE)]}


def entity_vars():
    """Interest weights on BP_EntityBase (category Interest) + per-entity class-default overrides."""
    base = unreal.load_asset(EBASE)
    have = [str(v) for v in B.list_variables(base)]
    for n in ENTITY_DEFAULTS:
        if n not in have:
            B.add_variable(base, n, 'float')
        B.set_variable_category(base, n, 'Interest')
    unreal.BlueprintEditorLibrary.compile_blueprint(base)
    cdo = unreal.get_default_object(base.generated_class())
    for n, v in ENTITY_DEFAULTS.items():
        cdo.set_editor_property(n, v)
    for child, over in ENTITY_WEIGHTS.items():
        bp = unreal.load_asset(f'/Game/Sculpt/Entities/{child}')
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        c = unreal.get_default_object(bp.generated_class())
        for n, v in {**ENTITY_DEFAULTS, **over}.items():
            c.set_editor_property(n, v)
        print('weights', child, {n: c.get_editor_property(n) for n in ENTITY_DEFAULTS})


def variables(bp):
    have = [str(v) for v in B.list_variables(bp)]
    for n in RETIRED:
        if n in have:
            B.remove_variable(bp, n)
    for n in FLOATS:
        if n not in have: B.add_variable(bp, n, 'float')
    for n in INTS:
        if n not in have: B.add_variable(bp, n, 'int')
    for n in BOOLS:
        if n not in have: B.add_variable(bp, n, 'bool')
    for n in STRINGS:
        if n not in have: B.add_variable(bp, n, 'string')
    for n, t in ARRAYS.items():
        if n not in have: B.add_variable(bp, n, t, container_type=ContainerType.ARRAY)
    if 'FinaleActive' not in have:
        B.add_variable(bp, 'FinaleActive', 'bool')
    for n in list(FLOATS) + list(INTS) + list(BOOLS) + list(STRINGS) + list(ARRAYS):
        B.set_variable_category(bp, n, 'Finale')
    B.set_variable_category(bp, 'FinaleActive', 'Sequencer')
    unreal.BlueprintEditorLibrary.set_blueprint_variable_expose_to_cinematics(bp, 'FinaleActive', True)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    cdo = unreal.get_default_object(bp.generated_class())
    for n, v in list(FLOATS.items()) + list(INTS.items()) + list(BOOLS.items()) + list(STRINGS.items()):
        cdo.set_editor_property(n, v)


def write_fn(name):
    g = B.add_function_graph(unreal.load_asset(DIR), name)
    for pn, cls in PARAMS.get(name, []):
        if pn not in str(B.read_graph_dsl(g)).split(')')[0]:
            B.add_object_function_param(g, pn, unreal.load_asset(cls).generated_class(), True)
    for n in B.find_nodes(g):
        if 'FunctionEntry' not in n.get_class().get_name():
            B.delete_node(n)
    B.write_graph_dsl(g, DSL[name])
    print('wrote', name)


def infos(graph):
    return B.get_node_infos(B.find_nodes(unreal.load_object(None, GP + graph)))


def pin(info, name, out=True):
    return [p for p in (info.output_pins if out else info.input_pins) if str(p.name) == name][0]


def new_node(graph, type_id, pos):
    n = B.create_node(unreal.load_object(None, GP + graph), type_id, pos)
    return B.get_node_infos([n.node if hasattr(n, 'node') else n])[0]


def call_after_entry(graph, fn):
    ii = infos(graph)
    if any(str(i.type_id) == '|' + fn for i in ii):
        return
    src = [i for i in ii if 'FunctionEntry' in i.node.get_class().get_name()][0]
    then = pin(src, 'then')
    olds = list(then.connected_pins)
    ni = new_node(graph, 'CallFunction|' + fn, unreal.IntPoint(src.position.x + 150, src.position.y - 220))
    for t in olds: B.break_pins(then.pin_id, t)
    B.connect_pins(then.pin_id, pin(ni, 'execute', False).pin_id)
    for t in olds: B.connect_pins(pin(ni, 'then').pin_id, t)
    print('hooked', fn, 'in', graph)


def replace_call(graph, old_fn, new_fn):
    ii = infos(graph)
    if any(str(i.type_id) == '|' + new_fn for i in ii):
        return
    old = [i for i in ii if str(i.type_id) == '|' + old_fn][0]
    ins = list(pin(old, 'execute', False).connected_pins)
    outs = list(pin(old, 'then').connected_pins)
    ni = new_node(graph, 'CallFunction|' + new_fn, unreal.IntPoint(old.position.x, old.position.y + 120))
    B.delete_node(old.node)
    for s in ins: B.connect_pins(s, pin(ni, 'execute', False).pin_id)
    for t in outs: B.connect_pins(pin(ni, 'then').pin_id, t)
    print('replaced', old_fn, '->', new_fn, 'in', graph, len(ins), len(outs))


def run():
    entity_vars()
    bp = unreal.load_asset(DIR)
    variables(bp)
    for name in ORDER:
        write_fn(name)
    call_after_entry('StartExperience', 'InterestReset')
    call_after_entry('Finish', 'InterestFinishReport')
    replace_call('EventGraph', 'SyncAll', 'DirectorSync')
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    print('status', bp.get_editor_property('status'))


if globals().get('RUN_FINALE'):
    run()
