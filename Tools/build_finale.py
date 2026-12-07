"""Editor-only builder (exec via run_python) for the INTEREST FINALE in BP_ExperienceDirector. Safe to re-run.

During the run (Phase 1) InterestTick scores every live entity type each frame:
    InterestScore[type] += dt x (InterestLookWeight x looked-at + InterestWalkWeight x participant within
                                 InterestWalkRadiusCm of the entity)
and marks InterestSeen[type] while its sequencer flag (MonolithActive ...) is ON (= it appeared in this run).
Arrays are indexed by the E_EntityType byte (1 Monolith .. 6 Murmuration; index 0 unused).

FinaleActive is a new Sequencer bool track (LS_Experience). When it turns ON, FinaleBegin sorts every seen type by
score, lowest first, into FinaleOrder and prints the order. From then on FinaleTick replaces SyncAll: it keeps
every type in FinaleOrder present (respawning ones that already left) and fades the first of FinaleOrder out every
FinaleDepartGapSec until only the favourite is left; it carries on leading until the run ends (ExperienceDurationSec).
The sequencer's entity keys are ignored once the finale has started.

Wiring: EventTick's SyncAll call is replaced by DirectorSync (InterestTick, finale edge, then FinaleTick or SyncAll);
StartExperience calls InterestReset right after its entry.
Existing Director functions are NOT rewritten: their DSL readback is lossy (wrong class prefixes).
"""
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as B, ContainerType

DIR = '/Game/Sculpt/Director/BP_ExperienceDirector'
GP = f'{DIR}.BP_ExperienceDirector:'
ENTS = '"/Game/Sculpt/Entities/BP_EntityBase.BP_EntityBase_C"'
TYPES = {1: 'Monolith', 2: 'Choir', 3: 'Tendril', 4: 'Weaver', 5: 'Facet', 6: 'Murmuration'}

FLOATS = {'FinaleDepartGapSec': 20.0, 'InterestLookWeight': 1.0, 'InterestWalkWeight': 1.0,
          'InterestWalkRadiusCm': 100.0, 'FinaleNextDepartSec': 0.0, 'FinaleBestScore': 0.0}
INTS = {'FinaleBestIdx': 0}
BOOLS = {'FinaleRunning': False}
STRINGS = {'FinaleLog': ''}
ARRAYS = {'InterestScore': 'float', 'InterestSeen': 'bool', 'FinaleOrder': 'int'}


def F(n): return f'(Variables|Finale|Get{n})'
def SF(n, x): return f'(Variables|Finale|Set{n} {x})'
def GET(arr, i): return f'(Utilities|Array|Get(acopy) {F(arr)} {i})'
def TYPESTR(i): return f'(Utilities|String|EnumtoString (Utilities|Enum|BytetoEnumE_EntityType {i}))'
def TYPESTR_INT(x): return f'(Utilities|String|EnumtoString (Utilities|Enum|BytetoEnumE_EntityType (Math|Conversions|ToByte(Integer) {x})))'
def STATE_IS_NOT(e, s): return f'(Utilities|String|NotEqualExactly(String) (Utilities|String|EnumtoString (Class|BPEntityBase|GetState {e})) "{s}")'


DSL = {}

DSL['InterestReset'] = f'''(fn InterestReset ()
  (Utilities|Array|Clear {F('InterestScore')})
  (Utilities|Array|Resize {F('InterestScore')} 7)
  (Utilities|Array|Clear {F('InterestSeen')})
  (Utilities|Array|Resize {F('InterestSeen')} 7)
  (Utilities|Array|Clear {F('FinaleOrder')})
  {SF('FinaleRunning', 'false')}
  {SF('FinaleLog', '""')}
  (Variables|Sequencer|SetFinaleActive false))'''

seen = '\n'.join(f'''  (if (Variables|Sequencer|Get{n}Active)
    (Utilities|Array|SetArrayElem {F('InterestSeen')} {i} true))''' for i, n in TYPES.items())
match = '\n'.join(f'''        (if (Utilities|String|EqualExactly(String) ts {TYPESTR(i)})
          (Utilities|Array|SetArrayElem {F('InterestScore')} {i} (+ {GET('InterestScore', i)} add)))''' for i in TYPES)
DSL['InterestTick'] = f'''(fn InterestTick ()
{seen}
  (bind dt (Utilities|Time|GetWorldDeltaSeconds))
  (bind ploc (CallFunction|GetParticipantLoc))
  (bind ents (Actor|GetAllActorsOfClass {ENTS}))
  (for e ents
    (if (and {STATE_IS_NOT('e', 'Fading')} {STATE_IS_NOT('e', 'Dormant')})
      (bind dist (Math|Vector|Distance2D(Vector) ploc (Transformation|GetActorLocation e)))
      (bind add (* dt (+ (* {F('InterestLookWeight')} (select (Class|BPEntityBase|GetLookedAt e) 1.0 0.0)) (* {F('InterestWalkWeight')} (select (< dist {F('InterestWalkRadiusCm')}) 1.0 0.0)))))
      (bind ts (Utilities|String|EnumtoString (Class|BPEntityBase|GetEntityType e)))
{match})))'''

cand = '\n'.join(f'''    (if (and {GET('InterestSeen', i)} (and (not (Utilities|Array|ContainsItem {F('FinaleOrder')} {i})) (< {GET('InterestScore', i)} {F('FinaleBestScore')})))
      {SF('FinaleBestIdx', i)}
      {SF('FinaleBestScore', GET('InterestScore', i))})''' for i in TYPES)
DSL['FinaleBegin'] = f'''(fn FinaleBegin ()
  {SF('FinaleRunning', 'true')}
  (Utilities|Array|Clear {F('FinaleOrder')})
  (for _ (range 6)
    {SF('FinaleBestIdx', '0')}
    {SF('FinaleBestScore', '1000000000.0')}
{cand}
    (if (> {F('FinaleBestIdx')} 0)
      (Utilities|Array|Add {F('FinaleOrder')} {F('FinaleBestIdx')})))
  {SF('FinaleLog', '"[Sculpt] FINALE order, first to leave -> favourite:"')}
  (for o {F('FinaleOrder')}
    {SF('FinaleLog', f'(Utilities|String|Append (Utilities|String|Append (Utilities|String|Append {F("FinaleLog")} " ") {TYPESTR_INT("o")}) (Utilities|String|Append "=" (Utilities|String|ToString(Float) {GET("InterestScore", "o")})))')})
  (Development|PrintString {F('FinaleLog')})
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


def variables(bp):
    have = [str(v) for v in B.list_variables(bp)]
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
    bp = unreal.load_asset(DIR)
    variables(bp)
    for name in ('InterestReset', 'InterestTick', 'FinaleBegin', 'FinaleTick', 'DirectorSync'):
        write_fn(name)
    call_after_entry('StartExperience', 'InterestReset')
    replace_call('EventGraph', 'SyncAll', 'DirectorSync')
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    print('status', bp.get_editor_property('status'))


if globals().get('RUN_FINALE'):
    run()
