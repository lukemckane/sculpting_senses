# DEV_PLAN.md: Multisensory Sculpture Experience (UE 5.8, Blueprint-only)

> **For the Claude Code agent working in this project.** Read this whole file at the start of
> every session, then go straight to **§9 Session Handoff** and **§8 Progress**.
> Your job is to work through the steps in order, verify each one, and always leave the
> project in a state where the next session can pick up cleanly.

---

## 0. The project in one paragraph

A participant wearing a Quest headset (Quest Link **cable, tethered** to this PC; Air Link only later if wanted; run with **VR Preview in the editor**)
walks a dark, foggy, seemingly endless space. Abstract geometric **entities** with personalities
(Monolith, Choir, Tendril, Weaver, Facet, Murmuration) appear, lure and lead them around, using
dim light, spatialized sound and controller haptics. (A SubPack bass backpack is fed from the
headphone signal, so it is **not** a separate audio output.) As the participant moves, a
**sculpture grows in real time**: their floor position sets its X/Y, time sets its height
(rising at a constant rate, so it looks like a growing tree), and the entity they are following
or looking at, plus pauses, decide what kind of pieces get added. **The participant never sees
the sculpture.** A top-down view of it is projected onto the physical floor so onlookers watch a
"painting" being made.

**Visual language:** near-black void, low-contrast fog, self-lit geometry, cubist fragmentation,
brutalist mass, Golan Levin-style generative line work. Palette: Monolith cold white, Choir warm
amber, Tendril teal, Weaver violet-white, Facet ice blue, Murmuration warm white.

**Entity design descriptions (from the human; AUTHORITATIVE for look, behaviour, sound and haptics):**
- **The Monolith** (rigid): stacked brutalist blocks with a slit of light inside, and small cubes orbiting on a grid. Sound: a
  low drone. Haptics: short, square pulses on the beat.
- **The Choir** (bubbly): a cloud of orbs, the large ones lit only at their edges. Sound: a soft vocal pad. Haptics: scattered
  light taps in the controllers.
- **The Tendril** (organic): twisting strands with glowing nodes. Sound: a sweeping filtered texture. Haptics: slow, rolling
  vibrations.
- **The Weaver**: a web of points that strings threads out into the dark (moodboard `01_plexus_web`). Shy: backs away if
  approached directly, comes closer if the participant stands still. Sound: the sparse, plucked part of the score.
- **The Facet**: cubist shards that only line up into one shape from a single spot. It rewards finding that viewpoint (the
  cubism influence; see E3's alignment moment).
- **The Murmuration**: thousands of tiny shards flocking. Fast, so the participant can't keep up; it changes the pace of the
  walk. Sound: a granular hiss. Haptics: a scattered buzz in the controllers.

**Visual reference (binding for entity looks): `Docs/reference/entities_reference.webp`.** Open it before any
entity look step. All entities are thin self-lit lines or particles on black, with soft floor reflection, no solid surfaces:
- **Monolith** (rigid · cubic · brutalist): ~6 HOLLOW WIREFRAME cubes (thin white glowing edges, see-through faces), loosely
  stacked with clear sideways offsets and a small cube perched off the top; a bright vertical light bar through the core;
  ~8 small SOLID glowing cubes floating around it.
- **Choir** (bubbly · orbs · playful): a cloud of small solid warm orbs plus a few large orbs with a dark core and amber Fresnel
  rim, fine dust specks.
- **Tendril** (organic · flowing · curious): a bundle of thin teal-white ribbons twisting vertically like a helix/jellyfish,
  tapered, with small glowing nodes.
- **Weaver** (web · connective · shy): clusters of points joined by thin straight lines into small webs, plus long straight anchor
  threads shooting off into the dark.
- **Facet** (cubist shards · shifting viewpoints): many flat translucent pale-blue quads/triangles with bright edges, tumbling.
- **Murmuration** (thousands of shards · flocking): a dense swirling cloud of tiny white particles.
- Tide (breathing rings) and Echo (participant afterimage) are on the sheet but NOT in this project's cast unless the human says so.

**Moodboard (`Docs/reference/moodboard/`, from the human) refines the above:**
- Monolith → `06_brutalist_slab_tower`, `08_glowing_block_city`, `09_blocks_with_threads`: mix thick INTERLOCKING SLABS with cubes
  (not only cubes); glowing edges plus a FAINT translucent face fill (M_EdgeGlow `FaceFill` ≈ 0.05–0.1) instead of fully hollow faces;
  soft floor reflection (VR-cheap: a dim mirrored copy under the floor, or a glossy floor material); thin threads radiating from the mass.
- Weaver → `01_plexus_web`: dense point clusters joined by thin straight lines, long threads into the dark.
- Tendril / Murmuration / Choir → `02_tangled_strands_particles`: white tangled strands with ball tips inside a particle dust cloud
  (shared language: strands = Tendril, dust = Murmuration, ball tips echo Choir orbs).
- Facet → `07_cubist_shards`: long sharp translucent shards radiating from a centre, layered and overlapping.
- Sculpture / floor projection → `03_clay_blocks_organic` (rigid blocks erupting into organic growth, which matches Monolith boxes +
  organic pieces), `04_plexus_tree` (MOST DIRECT: trunk from the walk + a canopy of triangulated lines linking nearby points; add
  "plexus" line pieces that connect recent sculpture points), `05_wireframe_blobs` + `10_blueprint_linework` (projection should read as
  LINEWORK / technical drawing: thin lines, circles, construction marks, not filled shapes). Look-dev for these is E8; plexus lines
  can come earlier if cheap.

---

## 1. Hard rules (read every session)

1. **Blueprint + Niagara + MetaSounds + Materials only. No C++.** The human does not want to
   compile. Editor Python and MCP tools are fine for *building* assets, but nothing the
   experience needs at runtime may depend on Python.
2. **Everything procedural, nothing hard-coded.** Every distance, size, rate, count, color and
   duration lives in `DA_ExperienceSettings` (§3). Blueprints read from it. If you catch
   yourself typing a literal distance into a Blueprint graph, stop and add a setting instead.
   Changing `SpaceWidthCm`/`SpaceDepthCm` must correctly resize the floor, bounds, entity paths,
   sculpture mapping and projection, with nothing else touched.
3. **Units are centimeters (Unreal default).** The default space is 15 ft × 15 ft = **457.2 × 457.2 cm**.
4. **Small steps.** Each MCP tool call runs on the game thread and Claude Code times out around
   120 s, so split big operations (e.g. creating 20 assets = several calls). Never batch huge
   graph edits into one call.
5. **Verify, don't assume.** Every step has an *Acceptance* check. Run it. Look at the result
   (scene capture images, screenshots, logs, asset listings). If you can't verify something
   yourself, it's a `[HUMAN]` check (rule 6).
6. **`[HUMAN]` checkpoints:** stop, write exactly what the human should do and what to look
   for, and wait. Never mark a `[HUMAN]` item done yourself.
7. **Always-ready-to-stop** (see §2). After every step: save all, commit, update §8 and §9.
8. **Safety.** Entities must never lead the participant outside the play space minus
   `SafetyMarginCm`. Any code that picks a target position must clamp it to the inset bounds.
9. **Don't silently change the design.** If something in this plan is impossible or clearly
   worse than an alternative, write the issue in §9 "Questions for human", pick the safest
   option that keeps moving, and say so in your report.
10. **UE 5.8 is new.** If a node, setting or Python API named here doesn't exist, search the
    engine (MCP object/asset tools, editor Python `dir()`), find the equivalent, and record what
    you found in §7 Capability Notes so later sessions don't repeat the search.

---

## 2. Token / usage budget protocol (IMPORTANT)

The human's plan has usage limits. When they run out, you stop mid-task with no warning.
**You cannot directly see how much usage is left**, so this protocol keeps you safe anyway.

### 2.1 Start of session
1. Read §9 Session Handoff. If it says a step was **IN PROGRESS** when the last session ended,
   that step may be half-done: inspect the actual assets, run `git status`, and either finish
   it carefully or roll back the uncommitted changes (`git checkout -- <paths>` / delete partial
   assets) before continuing.
2. Ask the human, in one line: *"How much usage do you have left? (run `/usage` and tell me the %)"*.
   If they don't answer or don't know, assume **LOW**.
3. Set a session budget from their answer and **write it at the top of §9**:

   | Remaining | Budget for this session |
   |---|---|
   | > 60 % | up to 4 M-sized steps, or 2 L |
   | 30–60 % | up to 2 M-sized steps, no L steps |
   | 10–30 % | 1 S/M step, then wrap up |
   | < 10 % or unknown → LOW | only finish/verify the current step, then wrap up |

   Step sizes are marked in §6: **S** ≈ small, **M** ≈ medium, **L** ≈ large.

### 2.2 During the session
- **Before** starting a step, write to §9: `IN PROGRESS: <step id>, <one-line plan>`, then commit.
  (This way a hard cutoff mid-step leaves a breadcrumb.)
- **After** finishing a step: save all dirty packages, `git add -A && git commit`, tick the box
  in §8, clear the IN PROGRESS line, and add a one-line log entry in §9.
- Keep tool output small: list assets with filters, don't dump whole graphs or huge logs into
  the conversation.
- If the conversation gets long (you notice context compaction or a "context low" warning),
  treat it as a **wrap-up trigger**.

### 2.3 Wrap-up triggers: stop starting new work when ANY of these happen
- You've used your session budget from §2.1.
- The human says "wrap up", "stop" or "I'm going to bed".
- Any message or warning about approaching usage/rate limits or a low context window.
- Two tool calls in a row time out or the MCP connection drops.

### 2.4 Wrap-up procedure (do it in this order, it's short on purpose)
1. Get the current step to a clean state: finish it if it's under ~2 tool calls away,
   otherwise revert its partial changes.
2. Save all, commit with message `WIP handoff: <summary>` (or a normal message if clean).
3. Rewrite §9 Session Handoff using the template there: what got done, exact next step,
   gotchas, anything the human must do.
4. Give the human a 3–5 line report and stop.

> Rule of thumb: **the cost of a too-early wrap-up is one wasted step; the cost of being cut
> off mid-step is a broken project.** When in doubt, wrap up.

---

## 3. Architecture (Blueprint-only)

### 3.1 Folder layout (`/Game/Sculpt/…`)
```
Core/        BP_ExperienceSettings, DA_ExperienceSettings, MPC_Experience, enums, structs
Maps/        L_Experience
Player/      BP_SculptPawn (from VR template pawn), BP_TraceRecorder (component)
Space/       BP_PlaySpace
Sculpture/   BP_SculptureGenerator, DT_PieceRules, M_SculptureHeight
Projection/  BP_FloorProjector, RT_FloorProjection, EUW_ProjectorWindow (fallback)
Entities/    BP_EntityBase, BP_Entity_<Name>, Materials/, Niagara/
Audio/       MS_<Entity>, ATT_Entity, SC_Master (submix/mix if needed)
Haptics/     HFX_<Entity>
Director/    BP_ExperienceDirector
Dev/         BP_FakeParticipant, BP_DebugOverlay, SG_RecordedWalk (SaveGame)
```

### 3.2 Core types
- **Enum `E_EntityType`**: None, Monolith, Choir, Tendril, Weaver, Facet, Murmuration
- **Enum `E_EntityState`**: Dormant, Emerging, Luring, Leading, HandingOff, Fading
- **Struct `S_TraceSample`**: TimeSec (float), FloorPos (Vector2D, cm, relative to play-space
  center), HeadHeightCm, Velocity (Vector), bDwelling (bool), DwellSec (float),
  LeadEntity (E_EntityType), GazeEntity (E_EntityType)
- **Struct `S_PieceRule`** (row of `DT_PieceRules`): Entity, PieceKind (Box/Orb/Stem/Branch/Thread/Shard/Dust),
  SpawnEveryNSamples, CountPerSpawn, ScaleMin, ScaleMax, OffsetRadiusCm, DwellMultiplier,
  bConnectToTrunk

### 3.3 `DA_ExperienceSettings` (instance of `BP_ExperienceSettings`, a PrimaryDataAsset)
Single source of truth. Initial values:

| Setting | Default | Notes |
|---|---|---|
| SpaceWidthCm / SpaceDepthCm | 457.2 / 457.2 | 15 × 15 ft |
| SafetyMarginCm | 45 | entities never target closer than this to the edge |
| ExperienceDurationSec | 420 | 7 min; demo can override to 180 |
| SampleRateHz | 10 | trace sampling |
| SculptureHeightCm | 300 | final height when duration ends |
| SculptureXYScale | 1.0 | sculpture X/Y = floor position × this |
| DwellSpeedCmPerSec / DwellMinSec | 12 / 1.2 | below this speed for this long = pause |
| GazeConeDeg | 15 | entity counts as "looked at" inside this cone |
| EntityHoverMinCm / MaxCm | 110 / 210 | entity height band |
| bTestingMode | false | TESTING: right Touch controller A = recenter (like R), B = play (like P), lobby only. Keep OFF for visitors |
| LeadDurationSec / HandOffOverlapSec / EntitySequence / StartDarknessSec | - | UNUSED since the SEQUENCER DIRECTOR (2026-12-04): entity timing lives in Director/LS_Experience |
| MaxSculptureInstances | 6000 | hard cap across all piece types |
| bUseVolumetricFog | false | volumetric fog needs lights; with emissive-only scenes it only darkens (see §7) |
| FogDensity | 28 | dark fog: entities fade into black over ~1.5-4.5 m (v3, human: "black void, not realistic fog") |
| FogColor | (0.008, 0.009, 0.012) | near-black (human-picked 16181D sRGB) so fog = darkness, not haze |
| FogHeightFalloff | 0.3 | nearly uniform with height |
| FogDomeRadiusCm | 1500 | black unlit dome (M_FogDome) so the sky has a surface for fog |
| ProjectionRTSize | 2048 | |
| ProjectionOffsetCm / ProjectionYawDeg / ProjectionScale | (0,0) / 0 / 1.0 | projector calibration |
| bUseFakeParticipant | false | dev: drive the system without a headset |
| RandomSeed | 1 | all procedural randomness uses streams seeded from this |
| EntityColors (map E_EntityType→LinearColor) | see §0 palette | |

Also push frequently used values into **`MPC_Experience`** (Material Parameter Collection):
`SculptureBaseZ`, `SculptureHeightCm`, `GlobalPresence`, `TimeNormalized`.

### 3.4 Runtime data flow
```
VR camera (or BP_FakeParticipant)
   └─► BP_TraceRecorder (on pawn, samples at SampleRateHz) ──OnSample(S_TraceSample)──┐
BP_ExperienceDirector ─ sets LeadEntity, spawns/fades entities ───────────────────────┤
BP_EntityBase (each) ─ reports gaze, drives audio/haptics, reads participant pos      │
                                                                                      ▼
                                                        BP_SculptureGenerator (real time)
                                                        HISM pieces, all flagged
                                                        "Visible In Scene Capture Only"
                                                                      │
                                       BP_FloorProjector (ortho SceneCapture2D, top-down,
                                       ShowOnly = sculpture) ─► RT_FloorProjection
                                                                      │
                                    Spectator Screen (mode: Texture) on the PC mirror window
                                    → that window is fullscreened on the projector display
```
**Key trick:** the sculpture lives *in the same space as the participant* (centered on the play
space, growing upward) but every sculpture component has **Visible In Scene Capture Only = true**,
so the VR camera never renders it and the floor capture does. Height is encoded as color
(`M_SculptureHeight`: dim blue at the base → white at the crown) because the projection is top-down.

### 3.5 Real time vs dev input
The live experience only uses the headset. For development, `BP_TraceRecorder` takes a
**tracked source**: the VR camera when in VR, or `BP_FakeParticipant` (an invisible actor that
random-walks inside the bounds, pauses sometimes, and drifts toward the current lead entity) when
`bUseFakeParticipant` is true. Recorded real walks can be saved to `SG_RecordedWalk` (SaveGame)
and replayed through the same pipeline. **Same code path either way.**

---

## 4. How to verify things as an agent
- **Images:** use the Scene Capture toolset (or `HighResShot` via the Console toolset) to save PNGs
  of (a) the editor viewport, (b) `RT_FloorProjection`. Open and look at the image.
- **Logs:** Blueprints should `Print String` / log key events with a `[Sculpt]` prefix during
  dev; read the output log via MCP.
- **PIE:** if the MCP can start/stop Play-In-Editor (non-VR), use it with
  `bUseFakeParticipant = true`. If it can't, that's a `[HUMAN]` "press Play, wait N seconds,
  press Stop".
- **Perf:** Perf toolset / `stat unit`, `stat gpu`. Real VR perf is always `[HUMAN]`.
- Record anything you learn about tool behavior in §7.

---

## 5. Demo scope for tomorrow 6 pm (the cut line)

**Must have:** VR room from parameters, fog, real-time sculpture, floor projection, Monolith
entity leading the participant, its sound.
**Should have:** Choir entity + handoff, haptics.
**Cut order if late:** haptics → Choir → fog polish. Never cut: sculpture + projection + one entity.
After §6 step D8 passes, **stop feature work** and only fix bugs until the demo.

---

## 6. Steps

Format: **ID: title** [size] → tasks → *Acceptance*.

### Phase A: Setup

**A1: Capability check** [S]
- List which MCP toolsets are available (actors, Blueprints, materials, Niagara, MetaSounds,
  Scene Capture, Console, Perf, Input, editor Python?). Test one trivial call each.
- Check whether you can: start/stop PIE, save all, run console commands, capture an image.
- Write results to §7.
- *Acceptance:* §7 filled in; you know how to save, capture images and run PIE (or know it's HUMAN).

**A2: Git + LFS** [S]
- If not already a repo: `git init`, `git lfs install`, track `*.uasset *.umap *.wav *.png *.exr`
  with LFS, add a UE `.gitignore` (Binaries/, Intermediate/, Saved/, DerivedDataCache/, .vs/).
- First commit including DEV_PLAN.md and CLAUDE.md.
- *Acceptance:* `git log` shows the commit; `git lfs ls-files` lists assets.

**A3: Project settings sanity for PC VR via Air Link** [S]
- Confirm OpenXR plugin enabled, Forward Shading ON, Instanced Stereo ON, MSAA (or TSR if MSAA
  looks bad with emissives; note choice), Mobile HDR irrelevant (PC).
- Disable "Realtime" in editor viewports during VR preview (note for human).
- Do **not** enable Lumen/Nanite-heavy features; this is emissive + fog.
- *Acceptance:* settings listed in §7.

**A4: Core types + settings asset** [M]
- Create enums, structs, `BP_ExperienceSettings`, `DA_ExperienceSettings` (values from §3.3),
  `MPC_Experience`.
- *Acceptance:* assets exist; reading a value from DA in a test Blueprint prints correctly.

### Phase B: Space and player

**B1: Level + PlaySpace** [M]
- `L_Experience`: empty level, no sky, no directional light. Unbound PostProcessVolume:
  manual exposure (fixed), bloom on (moderate), film grain on (light; helps hide Air Link
  banding), vignette light, auto-exposure OFF.
- `BP_PlaySpace` (placed at origin): reads settings; construction script builds a floor plane
  scaled to Width × Depth (very dark, slightly glossy material), and in dev builds draws a debug
  boundary rectangle (hidden in game via a setting `bShowDebugBounds`).
  Functions: `GetBounds()`, `GetInsetBounds()`, `ClampToInset(Vector)`, `FloorToSculpture(Vector2D)`.
  Floor beyond the space: a large very dark plane so the void feels endless (no visible edge).
- ExponentialHeightFog: density/color from settings, volumetric fog toggle from settings.
- *Acceptance:* change SpaceWidthCm to 600 → floor/bounds update; change back.

**B2: VR pawn** [M]
- Duplicate the VR template pawn → `BP_SculptPawn`. Remove teleport, snap turn, grab/menu
  logic: **physical walking only**. Controllers: keep tracking; render a tiny faint ring or nothing.
- Player start at play-space center. Tracking origin = Floor.
- Add `BP_TraceRecorder` component (stub for now).
- *Acceptance:* PIE (non-VR) spawns the pawn at center without errors.

**B3: `[HUMAN]` First headset test** [S for agent]
- Write precise instructions for the human: Link cable connected, VR Preview, walk the 15×15 area.
- Ask them to report: (1) framerate feel / `stat unit` if possible, (2) visible **banding** in
  the fog, (3) **tracking stability in the dark room**, (4) whether the floor is at the right height.
- Record answers in §9. If banding is bad → raise grain, add dither, lower fog contrast. If perf
  bad → `bUseVolumetricFog=false` and fake fog with gradient/depth-fade cards (log decision).

### Phase C: Trace + sculpture (the core)

**C1: Trace recorder** [M]
- `BP_TraceRecorder`: timer at 1/SampleRateHz. Source = VR camera world location, or
  `BP_FakeParticipant` if `bUseFakeParticipant`. Compute FloorPos relative to play-space center,
  velocity, dwell (speed < DwellSpeedCmPerSec for ≥ DwellMinSec), GazeEntity (closest entity within
  GazeConeDeg of camera forward), LeadEntity (from Director, default None).
- Event dispatcher `OnSample(S_TraceSample)`. Keep a ring buffer of the last N samples.
- Optional: Start/Stop recording into `SG_RecordedWalk`; replay mode feeds saved samples through `OnSample`.
- *Acceptance:* with fake participant in PIE, log shows ~10 samples/sec with sensible values.

**C2: Fake participant** [S]
- `BP_FakeParticipant`: random walk with turning noise inside inset bounds, random pauses
  (1–4 s), soft attraction toward the current lead entity. Seeded by RandomSeed.
- *Acceptance:* debug-draw its path for 30 s in PIE; it stays inside bounds and pauses visibly.

**C3: Sculpture generator, trunk + pieces** [L]
- `BP_SculptureGenerator` at play-space center. Binds to `OnSample`.
- Height Z = elapsed / ExperienceDurationSec × SculptureHeightCm (constant rise).
  Point = (FloorPos × SculptureXYScale, Z).
- **Trunk:** HISM of a cylinder; each new sample adds a segment from the previous point to the
  current one (position at midpoint, rotation along the segment, length scaled). Thicker near the
  base (scale by 1 − 0.6 × t).
- **Pieces:** read `DT_PieceRules` for the current LeadEntity (fallback GazeEntity, else trunk only).
  One HISM per PieceKind (Box = cube, Orb = sphere, Stem/Branch/Thread = thin cylinder,
  Shard = flat plane/triangle mesh, Dust = tiny sphere). Dwell multiplies scale and count.
  Use a RandomStream seeded from RandomSeed.
  Initial rules: Monolith → Box (grid-aligned yaw 0/90, every 2 samples); Choir → Orb on a Stem
  radiating outward/upward (2 per sample). Others added in Phase E.
- **Every** HISM: `Visible In Scene Capture Only = true`, no collision, no shadows.
- Enforce MaxSculptureInstances; `ResetSculpture()` clears all.
- Material: `M_SculptureHeight` (unlit/emissive; color ramp by (WorldZ − SculptureBaseZ)/SculptureHeightCm:
  dim blue → periwinkle → warm white). Per-entity tint optional via per-instance custom data.
- *Acceptance:* PIE with fake participant for 60 s (duration temporarily 60), then capture a
  top-down image and a 3/4 image (temporarily set a debug flag that turns Visible-In-Scene-Capture-Only
  off) → a rising, branching form is visible; the VR/viewport camera does **not** see it normally.

### Phase D: Projection, first entities, demo

**D1: Floor projector** [M]
- `BP_FloorProjector`: SceneCaptureComponent2D, orthographic, positioned above center looking
  straight down, OrthoWidth = max(Width, Depth) × ProjectionScale, yaw = ProjectionYawDeg, offset
  from settings. PrimitiveRenderMode = Show Only List (add the generator's HISMs; re-add if
  recreated). Capture every frame (or 30 Hz). Background black. Target `RT_FloorProjection`
  (ProjectionRTSize, RGBA8 or RGBA16f).
- On BeginPlay (pawn or director): **Set Spectator Screen Mode → Texture**, **Set Spectator
  Screen Texture → RT_FloorProjection**. (Find exact UE 5.8 node names; record in §7.)
- Fallback if spectator screen doesn't work in VR Preview: `EUW_ProjectorWindow`, an Editor
  Utility Widget showing the render target full-bleed, which the human drags to the projector
  display and maximizes.
- *Acceptance:* PIE with fake participant: the PIE window (or EUW) shows the top-down sculpture painting.
- **`[HUMAN]`**: with the projector, check orientation (participant walks toward a wall → the
  painting extends toward the same wall), scale and alignment; adjust the three calibration settings.

**D2: Entity base** [L]
- `BP_EntityBase` (Actor): vars EntityType, State, Presence (0–1), personality params
  (MoveSpeedCmPerSec, Acceleration, Jitter, PreferredDistanceCm, WaitPatienceSec, HoverHeightCm).
- **Movement:** picks waypoints inside inset bounds (RandomStream). While **Leading**: moves to
  the next waypoint, but **waits** if the participant is farther than PreferredDistanceCm × 1.5
  (it guides, never runs off). While **Luring**: drifts slowly and pulses brighter when not looked at.
  Avoid ending up at a wall: if the participant is near an edge, choose waypoints toward the center.
- **Presence:** Emerging fades 0→1 over ~3 s, Fading 1→0, via a dynamic material instance
  scalar + Niagara user parameter + audio volume.
- Gaze: `IsLookedAt()` using GazeConeDeg; reports to the recorder.
- Dispatchers: OnStateChanged.
- *Acceptance:* a grey placeholder child (cube) leads the fake participant around for 60 s in
  PIE, never outside inset bounds (log max distance from center).

**D3: Monolith** [L]
- `BP_Entity_Monolith` (child of base). Construction script stacks 5–7 boxes (RandomStream sizes,
  slight offsets, yaw 0/90) → two looks per box: dark concrete body + **edge glow** material
  (`M_EdgeGlow`: emissive where face UV is near 0 or 1; color from EntityColors; × Presence).
  Inner light slit (thin emissive plane, brighter). Optional small point light for fog glow.
- `NS_MonolithSatellites`: Niagara mesh-particle cubes orbiting, positions snapped to a grid
  (rigid feel), user param Presence.
- Personality: slow, heavy, straight-line moves, long waits, turns in 90° increments.
- *Acceptance:* capture image looks like a stacked brutalist block with glowing edges in fog.

**D4: Choir** [M]   *(cut-able)*
- `BP_Entity_Choir`. `NS_Choir`: (1) small emissive orbs, curl-noise drift, random sizes;
  (2) a few large orbs with **Fresnel rim** material (dark core, amber rim); (3) dust sprites.
- Personality: bobbing, playful, orbits the participant at a short distance, quick small moves.
- *Acceptance:* capture image shows a floating orb cloud; it bobs in PIE.

**D5: Director (minimal)** [M]  (SUPERSEDED 2026-12-04 by the SEQUENCER DIRECTOR: timing is keyed in Director/LS_Experience; see §9)
- `BP_ExperienceDirector`: on Start: reset sculpture, wait ~5 s in darkness, then for each
  entity in EntitySequence: spawn at an inset-bound point ~2 m from the participant → Emerging →
  Luring until looked at (or 10 s) → Leading for LeadDurationSec → HandingOff (next entity
  emerges, current one fades) → … At ExperienceDurationSec: all fade, sculpture stops growing,
  log "[Sculpt] Experience complete".
- Sets LeadEntity on the recorder. Exposes `Start`/`Reset` (bind to a key or controller button
  for the operator: e.g. keyboard **R** = reset & restart).
- *Acceptance:* full fake-participant run (duration 120 s for testing): both entities appear in
  turn; the sculpture shows Monolith boxes then Choir orbs going up the trunk.

**D6: Sound** [M]
- `ATT_Entity` attenuation: spatialized, falloff ~ 50 cm inner → 800 cm outer (from settings),
  focus/air absorption subtle. Spatialization: whatever the engine offers for headphones (HRTF/
  binaural if available without extra installs; otherwise panning), recorded in §7.
- `MS_Monolith`: low sustained drone (fundamental ~ 45–55 Hz with a filtered saw/square layer an
  octave+fifth up), slow amplitude pulses; inputs Presence, Proximity (0–1), bLeading.
  Strong low end on purpose: this is what the SubPack feels.
- `MS_Choir`: soft detuned sine/triangle pad cluster + random bell-like plinks; lighter bass.
- Attach an Audio component to each entity; drive inputs every tick or on a timer.
- *Acceptance:* in PIE (non-VR), approaching each entity changes volume/pan; log parameter values.
  **`[HUMAN]`** listen in the headset with the SubPack: is the Monolith felt in the chest?

**D7: Haptics** [S]   *(cut-able first)*
- `HFX_Monolith`: short square pulses (~0.08 s on, 0.6 s period). `HFX_Choir`: scattered light taps.
- Play on both controllers while the entity is Luring and on Emerging; intensity × proximity.
  Fire a soft pulse when the participant **dwells**.
- *Acceptance:* `[HUMAN]` feels distinct patterns for each entity.

**D8: Demo run-through** [M]
- Set demo values: ExperienceDurationSec 180–240, LeadDurationSec 45.
- Fake-participant full run: no errors in log; capture the final projection PNG to `Saved/Demo/`.
- Write a **Demo Checklist** into §9: launch order (Link cable → editor → open L_Experience →
  spectator/projector window → VR Preview → press R to start), what to say, how to reset between
  people, fallbacks (no projector → show the RT on a laptop screen; fog perf issue → toggle).
- **`[HUMAN]`**: one full in-headset run.
- *Acceptance:* human confirms the demo works. **Feature freeze until the demo.**

### Phase E: After the demo (finals week)

**E1: Recorded walks + tuning tools** [M]: record real walks during tests; replay them to tune
piece rules without the headset. Add an in-editor "regenerate from recording" button (Editor
Utility Widget) for fast look development.

**E2: Tendril** [L]: Niagara ribbons following curl/sine paths, tapered width, glowing nodes.
Personality: curious, curving paths, gets close then darts away. Pieces: branching curved
stems (chains of short cylinder instances, or Spline Mesh components if instance chains look bad).
MetaSound: sweeping filtered texture. Haptics: slow rolling waves.

**E3: Facet** [M/L]: Niagara mesh particles (flat triangle/quad meshes), translucent Fresnel +
emissive edges, slow tumble. **Alignment moment:** compute the angle between the participant's
view and a target view direction; blend shard rotations from scattered → "solved" (lined up)
using that angle. Pieces: flat shards. Sound: glassy tones that resolve into a chord when aligned.

**E4: Murmuration** [L]: GPU Niagara, thousands of tiny shards. Start with a moving attractor +
curl noise (cheap and convincing); upgrade to Neighbor Grid 3D boids only if time allows. Fast;
it sets the pace. Pieces: dust clouds. Sound: granular hiss/flutter. Haptics: buzzing scatter.

**E5: Weaver** [L]: points in a few clusters, connected to nearest neighbours by thin lines
(Niagara ribbons between pairs, or thin cylinder instances recomputed in Blueprint for ~100
points), long anchor threads into the dark. Shy: backs away if approached directly, comes closer
when the participant is still. Pieces: threads linking the current point to earlier trunk points.
Sound: sparse plucks. Do a 1-hour spike first; if Niagara neighbour lines fight you, use instances.

**E6: Full director arc**: sequence of all six entities, overlaps, a quiet ending; operator
controls (start, reset, skip entity, end) on keyboard keys.

**E7: AI stems swap-in**: import the human's generated stems (seamless loops, same key/tempo),
replace or layer the MetaSound synths (keep Presence/Proximity inputs). Re-check SubPack feel.

**E8: Look development**: fog color/density, bloom, grain vs Air Link banding, cubist/brutalist
pass, sculpture color ramp and line weights on the projection.

**E9: Show mode**: one-button reset, save each participant's final projection PNG (and
optionally a mesh export via an editor utility) named with a timestamp; crash recovery notes.

**E10: Quest 3 test + perf pass**: `[HUMAN]` test on the Quest 3 with the same Link resolution as
the Quest 2, or adjust. Optimise: instance caps, Niagara counts, translucency.

**E11: Rehearsal + docs**: two full rehearsals in the show room `[HUMAN]`; update the demo
checklist into a show-run checklist.

---

## 7. Capability Notes (agent fills in)
- MCP toolsets available (tool-search mode: only `list_toolsets` / `describe_toolset` / `call_tool`):
  EditorAppToolset (PIE, viewport capture, camera, selection, SearchCVars [read-only]), LogsToolset,
  Actor, Asset, Blueprint, CurveTable, DataAsset, DataTable, Material, MaterialInstance, Object
  (get/set/list properties incl. CDOs, search_subclasses), Primitive, Scene, SkeletalMesh,
  StaticMesh, StringTable, Texture, Fab, AgentSkill, **ProgrammaticToolset** (sandboxed Python that
  batches tool calls: `execute_tool(name, json_str)`; only json/math/re/copy/time/datetime; it
  can't call describe_toolset). **No Niagara, MetaSound, console-command or editor-Python toolsets.**
  `describe_toolset BlueprintTools` is ~72 KB, so don't re-run it. Key Blueprint tools: create, add_variable /
  add_struct_variable / add_object_variable, add_function_graph, add_function_param,
  add_event_dispatcher, write_graph_dsl / read_graph_dsl / get_graph_dsl_docs (S-expression DSL:
  `(event X ...)`, `(fn F (a b) ...)`, `(bind v (Cat|Node :Pin v))`, `(Variables|Default|GetFoo)`,
  quote class/asset/enum strings), find_node_types, get_node_type_pins, compile_blueprint.
- Can start/stop PIE via MCP? : YES. `EditorAppToolset.StartPIE {options:{bSimulate,playMode:"PlayMode_InViewPort",warmupSeconds}}` / `StopPIE` / `IsPIERunning`. VR mode is downgraded to viewport, so VR Preview is always [HUMAN].
- How to save all dirty packages: `AssetTools.save_assets {asset_paths: []}` (empty list = save all dirty).
- How to capture an image (viewport / render target): `EditorAppToolset.CaptureViewport` (optional captureTransform, annotations) returns PNG inline. All params are REQUIRED: pass captureTransform plus annotations with gridSpacing 0 / maxLabelDistance 0 to disable them, and bShowUI false. The result is ~1 MB of base64, so Claude Code spills it to a tool-results file. Decode it with python (`json.load → returnValue.image.data → b64decode`), shrink it with PIL to ~640px in the scratchpad, then Read it. Verified A1. `CaptureAssetImage` for asset thumbnails (try it on RT_FloorProjection in D1).
- Read logs: `LogsToolset.GetLogEntries {category:"", pattern:"\\[Sculpt\\]", maxEntries:N}`.
- Editor Python available? : The PythonScriptPlugin is loaded, but no MCP tool exposes it. `BlueprintTools.create` works for Actor and
  EditorUtilityObject parents. It FAILS for BlueprintFunctionLibrary and for
  ModelContextProtocolEditorToolLibrary(-Blueprint), and pops a modal "Cannot create a blueprint
  based on class" dialog in the editor. **Never retry those via MCP.** A custom MCP tool library
  (for console/Python) would have to be made by hand in the Content Browser.
  **Done:** the human made `/Game/Sculpt/Dev/Editor/BPT_AgentTools` (Content Browser → Add → *MCP Editor
  Tool Library*). I added `RunConsole(Command)→Result` (Execute Console Command) and
  `RunPython(Code)→Output,bSuccess` (ExecutePythonCommand(Advanced), mode ExecuteFile, scope
  Public, joins the LogOutput lines). Public BP functions auto-register as MCP tools **only on
  editor start** (`bAutoRegisterTools`), so restart the editor after adding or renaming functions.
  Its function graphs can be rewritten via `write_graph_dsl` on `.../BPT_AgentTools.BPT_AgentTools:<FuncName>`.
  Node-type gotchas: `EditorScripting|LevelUtility|GetEditorWorld` needs a subsystem target (don't use it);
  `ExecuteConsoleCommand` with no world context works.
- Console commands: no MCP tool. Fallback: set engine/project settings via ObjectTools on CDOs
  (e.g. `/Script/Engine.Default__RendererSettings`), or a dev actor that calls Execute Console
  Command on BeginPlay during PIE.
- Niagara / MetaSounds: classes exist (NiagaraSystem, MetaSoundSource, MetaSoundSourceBuilder) but
  there are no editing tools. They need a hand-made custom tool, the human building them, or a runtime alternative.
- Blueprint authoring recipes (verified in A4):
  - `BlueprintTools.add_variable` only supports bool/int/float/byte/name/string/text/Vector/Rotator/Transform/
    Vector2D/LinearColor. For enum / struct / map variables use run_python: `unreal.BlueprintEditorLibrary`
    (`add_member_variable`, `change_member_variable_type`, `get_array_type`, `set_blueprint_variable_instance_editable`,
    `set_blueprint_variable_category`) with an `unreal.EdGraphPinType().import_text('(PinCategory="byte",
    PinSubCategoryObject="/Game/.../E_X.E_X",PinValueType=(TerminalCategory="struct",TerminalSubCategoryObject=
    "/Script/CoreUObject.LinearColor"),ContainerType=Map)')`. (`get_map_type` turned the enum key into a string.)
  - Defaults: `ObjectTools.set_properties` on `<BP>.Default__<Name>_C` (or a DA instance) accepts JSON; user enums
    take their display names ("Monolith"), maps as {"Monolith": {r,g,b,a}}.
  - DSL node ids: `(event EventBeginPlay ...)` (not ReceiveBeginPlay); string concat = `Utilities|String|Append`;
    `Utilities|String|ToString(Float)`; member getter on another BP = `Class|BPExperienceSettings|GetSpaceWidthCm :self obj`
    (class name loses its underscore); BP member var getter = `Variables|Default|GetX`.
  - Enum switch pins use internal names (NewEnumerator0..N), not display names.
  - Data assets: run_python `unreal.DataAssetFactory()` with `data_asset_class`; MPC: `MaterialParameterCollectionFactoryNew`
    + `scalar_parameters` list of `CollectionScalarParameter`.
  - Test actors: spawn via `EditorActorSubsystem.spawn_actor_from_class`, PIE, read log, destroy. Never `save_assets([])`
    while the XR template level is dirty; save specific paths instead.
  - `unreal.KismetNodeHelperLibrary` isn't in Python; check enum labels by round-tripping set/get_properties.
  - (B1) `write_graph_dsl` can NOT write UserConstructionScript ("AddEvent|UserConstructionScript does not exist").
    Put the logic in a function (e.g. BuildSpace) and wire the construction-script entry → `CallFunction|<Fn>` with
    create_node + get_node_infos + connect_pins.
  - (B1) **After adding a new setting var, also set it on DA_ExperienceSettings** (the existing DA keeps 0, not the
    CDO default). Copy it over with run_python: `da.set_editor_property(n, cdo.get_editor_property(n))`.
  - (B1) Bool getters drop the b: `Class|BPExperienceSettings|GetShowDebugBounds`, `GetUseVolumetricFog`.
    Vector2D: `Math|Vector2D|MakeVector2D` / `BreakVector2D`; `Math|Float|Clamp(Float)` (Value/Min/Max);
    `Math|Float|Max(Float)`; `Transformation|GetActorLocation`; `Utilities|IsValid` with (:"Is Valid") / (:"Is Not Valid").
  - (B1) Python has no rerun_construction_scripts on actors. Destroy + respawn to re-run them. Test BP functions in the
    editor with `actor.call_method('FnName', (args,))`.
  - (B1) ExponentialHeightFogComponent props in 5.8: `fog_inscattering_luminance` (setter node still
    SetFogInscatteringColor), `enable_volumetric_fog`.
  - (HAPTICS) UE 5.8 OpenXR SetHapticFeedbackValues (OpenXRInput.cpp) vibrates for ONE FRAME (duration = CurrentDeltaTime) and
    passes Frequency as raw Hz (0 = XR_FREQUENCY_UNSPECIFIED = controller default). So SetHapticsByValue must be re-sent EVERY TICK
    while a pulse is on, with Frequency 0.0. Sending only on on/off transitions gives an imperceptible ~11 ms blip.
  - (AUDIO) The EDITOR mutes ALL audio (FApp::SetVolumeMultiplier(0), EditorEngine.cpp) whenever its window lacks Windows focus,
    including VR Preview, unless LevelEditorMiscSettings.bAllowBackgroundAudio. The headset/Link app can take focus, giving total
    silence while AudioComponents report playing. Fixed in Config/DefaultEditorPerProjectUserSettings.ini (bAllowBackgroundAudio=True)
    + DefaultEngine.ini [Audio] UnfocusedVolumeMultiplier=1.0 (packaged builds). Python property name: 'bAllowBackgroundAudio'.
  - (AUDIO, ROOT CAUSE) The DSL id `Audio|Components|Audio|SetVolumeMultiplier` is AMBIGUOUS and created a K2Node_VariableSet
    (raw property write) instead of UAudioComponent::SetVolumeMultiplier. A property write does NOT reach the playing sound, so
    every entity voice stayed at the volume it had when Play started (0 at auto-activate → total silence since D6). Same for the
    Facet's PitchMultiplier. Fix: create_node with declaring_class=/Script/Engine.AudioComponent (shows as CallFunction, pins
    self/NewVolumeMultiplier) and rewire. ALWAYS check audio setters with find_nodes: a "VariableSet" node = wrong.
    Diagnostic: Scratch audiosessions.ps1 (Core Audio per-app peak meter) → UnrealEditor session peak 0.0000 = Unreal is silent.
    Also: Voice no longer auto-activates; StartVoiceIfNeeded (start of UpdateVoice) plays it once when volume > 0.01. All entity
    SoundWaves VirtualizationMode = PlayWhenSilent. Meta Quest Link app: the "Quest 2 Headphones" volume slider was at ZERO too.
  - (PROJECTION) BP_FloorProjector capture show flags: Fog / VolumetricFog / AtmosphericFog OFF. Otherwise the 10 m ortho capture
    looks down through the dense fog (density 28) and the painting renders black.
  - (FOG) Height fog only shows on SURFACES: the empty black sky receives none, so BP_PlaySpace has a FogDome (Sphere, M_FogDome:
    unlit black two-sided, no collision, scale = radius/50) to catch it. Volumetric fog REPLACES the height-fog inscattering
    within its range and only scatters light from LIGHTS, so in this emissive-only scene it just darkens: keep it off. Additive
    entity materials are barely fogged, so entities glow through the haze. The floor projection capture stays clean (show-only).
  - (B1) New empty level without a save prompt: `EditorLoadingAndSavingUtils.new_blank_map(False)` then `save_map`.
  - (C1) Calling your own BP function from DSL: `(CallFunction|Fn :Param value)`. Use keyword args, because the first positional
    arg is `self`. Dispatcher call: `(Default|CallOnSample :Sample s)`. Bool member var setter drops the b:
    `Variables|Default|SetHasPrev`. Vars in a custom category: `Variables|Trace|GetLeadEntity`. Array member var
    passed to `Utilities|Array|Add :TargetArray` IS modified by reference (verified). Some ids have odd case:
    `Class|BPPlaySpace|WorldtoFloor`, `Actor|GetAllActorswithTag`, `Utilities|Time|GetGameTimeinSeconds`,
    `Utilities|String|ToString(Vector2d)`. A multi-exec node (IsValid with branches) ends the flow, so put the rest in a function.
  - (C1) Reading PIE state from Python: `unreal.EditorLevelLibrary.get_game_world()`, `GameplayStatics.get_player_pawn`,
    then component `get_editor_property('VarName')`.
  - (C1) The editor drops to ~3 fps in PIE when it isn't focused, so timers fire in bursts with the same timestamp. Harmless
    for tests. For timing-sensitive checks, untick Editor Preferences → General → Performance → "Use Less CPU when in Background".
  - (C2) **Pure nodes re-evaluate once per consumer.** A pure random (RandomFloatinRangefromStream) or GetActorLocation
    used in 2 places gives 2 different values, and `bind` does NOT cache pure nodes. Cache them: set a member var first
    (`Variables|Default|SetTmpX ...`), then read it with GetTmpX. Impure nodes (BP functions not marked pure, like
    ClampToInset) ARE cached. RandomStream member var passed to the *FromStream nodes advances correctly.
  - (C2) DSL `(if c ...)` without else DOES continue to the statements after it (verified).
  - (C2) CaptureViewport during PIE still renders the EDITOR world. PIE debug lines aren't visible. Verify paths by reading
    the recorder's Samples array (struct.export_text(), regex FloorPos_...=(X=..,Y=..)).
  - (C2) StartPIE warmupSeconds ≥ ~30 makes the tool time out (PIE still starts). Use ≤ 20.
  - `Utilities|Struct|MakeLinearColor` (not Math|Color).
  - (C3) **`(if (Utilities|IsValid x) ...)` silently picks the exec IsValid MACRO and DROPS everything after it.** Always
    use the continuation form `(Utilities|IsValid x (:"Is Valid" ...) (:"Is Not Valid"))` as the LAST statement of a function.
  - (C3) `switch name` can't name cases (pins are Case_0..). Use `(if (Utilities|String|EqualExactly(String) s "Box") ...)`
    chains. `elif` failed to parse in that spot, so use consecutive `if`s. Int ops: `Math|Integer|%(Integer)`,
    `Math|Integer|Max(Integer)`; `Math|Float|Round`.
  - (C3) Multi-exec with output: `(bind row (Utilities|GetDataTableRow :DataTable dt :RowName n) (:then ...) (:RowNotFound))`.
    Continuations are siblings inside `bind`, NOT inside the node call.
  - (C3) `Utilities|String|EnumtoString` returns the user enum's DISPLAY name ("Monolith", "None"), so it can be the
    DataTable row name via `Utilities|String|StringToName`.
  - (C3) MPC write: `Rendering|Material|SetScalarParameterValue :Collection "<path>" :ParameterName "X" :ParameterValue v`.
    HISM: `Components|InstancedStaticMesh|AddInstance :self comp :InstanceTransform t :bWorldSpace true`; component getters drop
    underscores (`Variables|Default|GetHISMTrunk`); `Rendering|SetVisibleinSceneCaptureOnly`.
  - (C3) Python: a user-enum instance's members come from its type (`E=type(comp.get_editor_property('LeadEntity'))`,
    `E.MONOLITH`). PIE instance edits need the var to be instance-editable. Data tables:
    `DataTableFactory(struct=...)` + `DataTableFunctionLibrary.fill_data_table_from_json_string` (display field names work).
  - (C3) **Use InstancedStaticMeshComponent (ISM), not HISM, for runtime-grown pieces.** HISM instances added every
    sample were never drawn (async tree rebuild), so the components are ISM_Trunk/Box/Orb/Stem. (Plan said HISM; changed.)
  - (C3) `write_graph_dsl` does NOT delete orphaned nodes left from a failed earlier write. After a compile error, list
    nodes with an unconnected `self` (find_nodes + get_node_infos) and `delete_node` them. If a Blueprint won't compile because
    of graph refs to new components, stub the functions first, compile, then write the real bodies.
  - (C3) Python `unreal.Rotator(a, b, c)` is (ROLL, PITCH, YAW)! Use keywords: `unreal.Rotator(roll=0, pitch=-90, yaw=0)`.
  - (C3) Exported scene-capture PNGs have alpha. Convert with PIL `.convert('RGB')` before viewing, or they look white.
  - (C3) Waiting during PIE: Bash `run_in_background` with `end=$((SECONDS+N)); until [ $SECONDS -ge $end ]; do sleep 1; done`.
    Don't block the game thread with time.sleep in run_python.
  - (C3) Sculpture images: `Content/Python/sculpt_capture.py` → `import sculpt_capture; sculpt_capture.capture(name, loc, rot,
    ortho_width)` during PIE. It moves the pre-placed Dev/BP_DevCapture actor (Python can't spawn into PIE or add components)
    and exports a PNG to Saved/Agent/. The live projection can be exported directly: `RenderingLibrary.export_render_target(gw,
    load_asset('/Game/Sculpt/Projection/RT_FloorProjection'), dir, name)`.
  - (2026-12-02) **DATA ASSET RELOAD BUG, fixed.** DA_ExperienceSettings only serialises values that differ from its class defaults.
    Because the defaults had been set directly on the CDO (not as Blueprint variable defaults), the editor's compile-on-load gave
    an empty CDO, and the reloaded DA came back with ~every value 0 (space 0 cm, empty sequence/classes/colours). Fix: the
    BP_ExperienceSettings CDO is now deliberately ALL ZERO/EMPTY and every real value lives explicitly in DA_ExperienceSettings
    (verified: the .uasset now contains EntitySequence/EntityColors/EntityClasses names). RULES from now on: (a) NEVER set values on the
    BP_ExperienceSettings CDO again: changing the CDO propagates into DA properties that still match it (that's how a first fix
    attempt zeroed the DA); (b) when adding a setting, set its value on the DA only (`set_properties` on the DA); (c) never "copy CDO →
    DA". Other BPs (entities, generator) keep their CDO defaults; they load fine because they're CDOs, not instances.
  - Image capture helper: scratchpad `decode.py <toolresult.txt> <out.png> [maxpx]` (recreate if the scratchpad was wiped:
    json → returnValue.image.data → b64 → PIL thumbnail).
- Spectator screen node names in 5.8: `Input|HeadMountedDisplay|SpectatorScreen|SetSpectatorScreenMode :Mode "Texture"`
  and `...|SetSpectatorScreenTexture :InTexture rt`. In non-VR PIE they log "SpectatorScreenController was not found"
  (harmless). Scene capture show-only: `Rendering|SceneCapture|ClearShowOnlyComponents` / `ShowOnlyComponent :self c
  :InComponent comp`. SceneCapture2D's component getter is `Variables|DecalActor|GetCaptureComponent2D` (odd category).
  `Rendering|ResizeRenderTarget2D`, `Class|SceneCaptureComponent2D|SetOrthoWidth`, `Actor|GetComponentsByClass`.
- Spatialization method used: engine default (panning, SPATIALIZATION_DEFAULT) via ATT_Entity (sphere 50 cm, falloff 750, natural model). No HRTF plugin installed; revisit in E7/E8 if binaural is wanted.
- Project rendering settings chosen (A3, Config/DefaultEngine.ini): OpenXR (+EyeTracker, HandTracking)
  plugins enabled; r.ForwardShading=True; vr.InstancedStereo=True; r.AntiAliasingMethod=3 (MSAA; switch
  to 4/TSR only if emissive edges shimmer badly in the headset); r.MobileHDR irrelevant (PC). Turned OFF:
  r.DynamicGlobalIlluminationMethod=0 (was Lumen), r.ReflectionMethod=0 (was Lumen),
  r.Shadow.Virtual.Enable=0, r.RayTracing=False. Left as is: Substrate=True, auto-exposure default off,
  mesh distance fields on. Takes effect after an editor restart (shader recompile).
  Human note: turn off "Realtime" in the level viewports (viewport ☰ menu → Realtime, or Ctrl+R) while running VR Preview.
- Blueprint MCP tool libraries (BPT_AgentTools) never get registered, with tool search on or off, and
  loading the asset doesn't help either. **Working approach:** the built-in toolsets are Python `unreal.ToolsetDefinition`
  subclasses registered from a plugin `init_unreal.py`
  (Engine/Plugins/Experimental/Toolsets/EditorToolset/Content/Python). I did the same in
  `Content/Python/init_unreal.py` → toolset **SculptAgentTools** with `run_python(code)` (exec, returns
  stdout + traceback) and `run_console(command)`. Loads on editor start, so restart after editing it.
  BPT_AgentTools is now unused. Tool search is currently OFF, so every tool is native
  (`mcp__unreal-mcp__<toolset>_<tool>`), loaded via ToolSearch.
- Other gotchas:
  - Materials that are only ever assigned at RUNTIME to an (H)ISM (e.g. sculpture pieces) must have
    `used_with_instanced_static_meshes=True` set and saved. The editor only auto-adds the usage flag when you assign the
    material in the editor; without it the instances render as nothing in PIE/VR. The builder scripts set it.
  - D: drive doesn't record file ownership → git needed `git config --global --add safe.directory D:/multisensory_vr/Final_Project/Sculpting_Senses`.
  - Unreal MCP server: `.mcp.json` → `unreal-mcp` at http://127.0.0.1:8000/mcp (copied from D:/multisensory_vr/UE_MCP_setup). Editor must be open with the plugin loaded; Claude Code must be restarted to pick up tools.
  - The UE 5.8 MCP server does NOT auto-start (`bAutoStartServer=false` default, in Editor Preferences → Plugins → Model Context Protocol → Server). Manual start: console `ModelContextProtocol.StartServer [port]`. Default port 8000, path /mcp.
  - Remote: https://github.com/lukemckane/sculpting_senses (main).

---

## 8. Progress
- [x] A1  - [x] A2  - [x] A3  - [x] A4
- [x] B1  - [x] B2  - [ ] B3 [HUMAN]
- [x] C1  - [x] C2  - [x] C3
- [x] D1  - [ ] D1-[HUMAN] projector  - [x] D2  - [x] D3  - [x] D4  - [x] D5  - [x] D6 (Monolith; [HUMAN] SubPack check pending)  - [x] D7 ([HUMAN] feel check pending)  - [~] D8 (agent run passed; [HUMAN] in-headset run pending)
- ---- demo cut line ----
- [ ] E1  - [x] E2  - [x] E3  - [x] E4 (lean)  - [x] E5 (lean)  - [ ] E6  - [ ] E7  - [ ] E8  - [ ] E9  - [ ] E10  - [ ] E11

---

## 9. Session Handoff (rewrite at every wrap-up)

**Session budget:** 2026-12-04 session at 27% used when the sequencer work started.
**Session budget:** 2026-12-05 session started at 0% usage.
**IN PROGRESS:** none. FLOOR ENTITY COLOURS done (floor Monolith/Choir/Weaver/Facet pieces take DA EntityColors at BeginPlay; floor bubbles inherit MI_ChoirBubble + the oil gradient; Weaver knots glow; Facet floor glass less pale; PIE-verified). [HUMAN] projector look. CHOIR BUBBLE MANUAL CONTROLS done (MI_ChoirBubble on the Choir's bubbles with grouped parameters; oil colours = editable gradient C_ChoirOilGradient). [HUMAN] tune them. SIDE 3-POINT LIGHTING done (warm key + cool fill + cool-white back light on the side view, manual exposure, less ambient; colours/exposure applied at BeginPlay from SideView class defaults; PIE-verified). [HUMAN] look at the side screen and tune the SideView light/exposure vars. WEAVER IDLE DRIFT v3 done (each point floats on its own via per-instance point ids; lines stay straight between their moving points; PIE: jumps intact). [HUMAN] headset look, tune IdleAmpCm/IdleSpeed on M_WeaverGlow. PER-ENTITY INTEREST done (each entity scored on its own interaction: weights in the "Interest" category on each entity Blueprint; favourite = highest engagement RATE per second present; "[Sculpt] INTEREST" log lines + Tools/interest_calibrate.py suggests InterestNorm per entity from playtest logs; PIE-verified). [HUMAN] playtest 5+ people, run `python Tools/interest_calibrate.py`, set InterestNorm on each entity. INTEREST FINALE done (Director scores each entity type; the FinaleActive key in LS_Experience (seeded at end - 120 s) brings back every entity that appeared, and they leave one per FinaleDepartGapSec 20, least-interesting first, leaving the favourite leading to the end; PIE-verified). [HUMAN] place the FinaleActive key where you want it (needs (entities - 1) x FinaleDepartGapSec before the end); tune the "Finale" vars on BP_ExperienceDirector. NEXT idea (human): per-entity ending sequences, triggered by another sequencer key after the favourite has led alone. GROWTH RATE + SIDE AUTO-FIT + SIDE LIGHTING done (EffHeightCm keeps the 180 s cm-per-second growth on longer runs, so the XY : height ratio holds and longer runs are taller; the side camera eases back to keep the growing piece in frame; warm key + cool rim spot lights on lighting channel 1, lit marble, dark ground disc that catches the shadow; PIE-verified at 180 s and 600 s). [HUMAN] look at the real side screen; tune the "SideView" vars on BP_SculptureGenerator (light yaw/elev/lux, SideFitMargin, bSideFollowGrowth); keep SideFOVDeg equal to the SideCapture FOV. WEAVER SCULPT KNOTS done (each note while the Weaver leads or is looked at: 9 points in 3 groups of 3 around the trunk, distance -> radius, gaze -> 2..18 lines, plus one stitch down the trunk whose reach follows the gap to the next note; old per-sample threads retired; PIE-verified; knot lines now also on the floor via ISM_WeaverLine). [HUMAN] look in the headset/projector and tune the "Weaver" vars on BP_SculptureGenerator. WEAVER v2b done (fewer intra-cluster lines, 9 inter-cluster lines, 11 anchors, per-group Regrow toggles; PIE-verified). Human tunes the toggles in the headset. FACET SOUND done: on align one of 4 A4 breaks (random) plays with its matching SubPac lowpass layer; the C1 chime fades in/out over the hop and also fades in when the participant is close (shake radius); shard shake halved. All PIE-verified. [HUMAN] headset + SubPac check of breaks, near chime level and shake. PROJECTOR ASPECT done ([ ] in align mode sets the mirror window aspect; VR-verified square, saved 1.7123 for the laptop window). FACET SHARD OFFSET done (trunk shards use the look-direction offset like other entities; rings unchanged). FACET FLOOR GLASS done (floor shards = glass, floor rings flat, all facet shards smaller). FACET FINGER RING done (the align ring now wraps the trunk perpendicular to its direction). FACET SCULPT PIECES done (mirror-shard meshes on the trunk, gaze → rate, proximity → size, align → shard ring; PIE-verified). Before that FACET V3 (glass look + shatter/hop/re-align + proximity shake). Both need a headset/projector look. Next: the human picks the next entity to develop.
**Before that:** SEQUENCER DIRECTOR done (PIE-verified; needs a VR run): edit Director/LS_Experience to lay out the show. Before that: Lobby + R/P/End play loop built; R/P/End fixed (lobby EnableInput was mis-wired), needs a VR check. Before that: EUW_FloorView window with its own drag/zoom/nudge alignment (see FLOOR VIEW WINDOW + UPDATE). Before that: multi-entity pieces during the overlap + marble/trunk side view done (needs a VR run). Projector alignment box fixed to the real window aspect (needs a VR re-check). Before that: live SIDE VIEW of the sculpture done (EUW_SculptureView window for a second screen); before that the Monolith/Choir overlap (HandOffOverlapSec 30). Both need a full-run check by the human. Before that: projection look v2, projector alignment (human-confirmed). Earlier: Monolith v2, handoff spacing, projection mapping v1 (headset-checked: "looked good").
D8 feature freeze; the demo EntitySequence stays [Monolith, Choir] so tomorrow's test is unaffected). Plan: M_StrandGlow (WPO twist), BP_Entity_Tendril
(helix strand ISM segments + node orbs), curious approach/dart via oscillating PreferredDistance, SW_TendrilSweep, rolling haptics,
generator "Branch" piece + DT row.
**Last session summary (2026-12-02):** A1, A3, A4, B1, B2, C1–C3, D1–D7 done; D8 agent run passed. All pushed. **Feature freeze applies once the human confirms D8 in the headset.** The MCP has no Python/console/
Niagara/MetaSound tools, so the SculptAgentTools Python toolset (Content/Python/init_unreal.py → run_python, run_console)
gives full editor Python. MCP tool search is OFF (all tools native, loaded via ToolSearch). The human made the enums/structs
by hand. Headset tests use a TETHERED Link cable. Working pipeline (fake participant): recorder → generator → sculpture
(visible only to scene captures) → BP_FloorProjector → RT_FloorProjection. See Docs/progress/*.png.
**Next step:** (1) HUMAN headset test (DEMO CHECKLIST; demo sequence still [Monolith, Choir], 180 s / lead 70). (2) All six
entities exist (Monolith, Choir, Tendril, Facet, Weaver, Murmuration) and are in EntityClasses. E6 full director arc: the human picks
the order and timings, then set EntitySequence (and ExperienceDurationSec/LeadDurationSec), consider overlaps and a quiet ending, and
add operator keys (skip entity, end). Then tuning from headset feedback (E8 look-dev: projection linework/plexus, fog, densities).
**Gotchas / things that didn't work:**
- VR Preview: EVERY Blueprint size reading is the HMD render size, NOT the mirror window: GetViewportSize 3648x1872,
  GetViewportWidgetGeometry / GetPlayerScreenWidgetGeometry local 2104x1080 + absolute 3648x1872 (all 1.95; the window
  was 1706x996 = 1.71). Nothing in BP reports the mirror window, so the spectator layout uses BP_FloorProjector.MirrorAspect
  (window W/H, set with [ ] in align mode, saved in ProjectorCalibration). Mouse maths may keep the widget-geometry units.
-
**DEMO CHECKLIST (D8)**
*Setup (once, before people arrive)*
1. Quest + Link CABLE to the PC; Quest: Quick Settings → Quest Link → Launch. Boundary = the taped 15×15 ft area. Stand at its
   CENTRE facing "forward" (+X) and recentre (hold the Meta button). Room: dim but not pitch black (the cameras need some light).
2. Windows: extend the desktop to the projector. Open the Unreal project (L_Experience opens automatically).
3. Content Browser → Sculpt/Core/DA_ExperienceSettings: bUseFakeParticipant = OFF, bAutoStart = OFF (lobby waits for P),
   ExperienceDurationSec = run length (the run ends here), bShowDebugBounds = OFF for visitors (ON while setting up). Save.
3b. TIMELINE: Content Browser → Sculpt/Director/LS_Experience (double-click opens Sequencer). Rows under "Director":
   MonolithActive … MurmurationActive. A key ON = that entity spawns ~2 m from the participant, emerges, lures (until looked
   at or LureTimeoutSec) and then leads; a key OFF = it fades out. Turn it ON again later = a fresh one comes back. Several
   can be ON together. Add keys: select a row, move the playhead, press Enter (or the + key button), tick/untick the value.
   After changing ExperienceDurationSec, re-run Tools/build_experience_sequence.py (run_python exec) to move the end marker;
   it keeps your keys. Scrubbing in the editor shows nothing (entities only exist during Play).
4. Level viewport: Ctrl+R (Realtime off). Play dropdown (⋮) → VR Preview. The PC mirror (spectator) window should show the
   top-down sculpture "painting" on black. Drag that window to the projector and maximise it.
4b. Side screen (live sculpture side view): Content Browser > Sculpt/Sculpture/EUW_SculptureView > right-click > Run Editor
   Utility Widget. A floating "EUW Sculpture View" window opens; drag it to the side screen and maximise it (it keeps 16:9
   with black bars). It updates live while VR Preview runs and can stay open between runs (editor only, not in packaged builds).
5. First-time calibration: click the mirror window and press **C** (ALIGN mode: mouse cursor + a green outline of the
   playspace edges, a centre cross and an arm pointing to +X). Drag with the left mouse button to move the image, mouse
   wheel to scale it (around the cursor; hold Left Shift for fine steps), arrow keys to nudge 5 px (1 px with Shift),
   **[** / **]** = narrower / wider (1% steps, 0.2% with Shift; use it until the green box is square on the floor; needed
   in VR Preview, where the engine can't see the mirror window's shape; redo it if you resize the window),
   Backspace = reset to fit-to-height. Line the green border up with the tape on the floor, then press **C** again (saved to
   Saved/SaveGames/ProjectorCalibration.sav, loaded automatically next time). The image always keeps its square aspect and
   can't go past the window edge. Then walk toward one wall; the painting should grow toward the same wall. If it grows the
   wrong way, stop Play and change ProjectionYawDeg (90° steps) in the DA.
*Each participant* (operator keys ONLY reach the game while the "Sculpting_Senses Preview" window (the VR mirror) has keyboard focus: click it once
after launching and after touching any other window (EUW tabs, editor). Clicking it captures the mouse; Shift+F1 frees it.
Check the log/screen for "[Sculpt] RECENTER" / "PLAY" if unsure. Solo testing: tick DA bTestingMode and use the RIGHT
controller: A = recenter, B = play; untick it before visitors.)
6. Play starts in the LOBBY: the play space with the logo large and centred 4.5 m ahead at eye height (BP_Lobby).
   Fit headphones/SubPack, headset and both controllers. Guide them to the taped centre, facing forward.
7. Press **R** = RECENTER (ResetOrientationAndPosition): the logo should now be straight ahead and level. If it isn't,
   re-face them and press R again. Say: "Walk slowly. Follow whatever draws you. Pause whenever you like."
8. Press **P** = PLAY. The logo fades out (1.5 s) and LS_Experience plays from 0; entities come and go on its keys; the run
   ends at ExperienceDurationSec. P is ignored while a run is going. **End** = stop the run early (same as the natural end).
9. At the end everything fades and the logo returns after ReturnDelaySec (5 s), which is the lobby again. Take the headset off.
   The floor painting and side view keep the finished sculpture until the next P (which clears it).
10. Next person: back to 6. No need to stop Play between participants.
*Fallbacks*
- No projector: show the mirror window on the laptop screen.
- Mirror shows the eye view instead of the painting: open Sculpt/Projection/RT_FloorProjection (double-click; it updates live
  during Play) on the second screen. (EUW_ProjectorWindow fallback not built yet.)
- Stutter / fog banding: DA bUseVolumetricFog = OFF; raise PPV_Global film grain.
- An entity gets stuck or wanders oddly: press R. Tracking lost in the dark: raise the room light a little.
- Choir missing for some reason: the Director logs a WARNING and the Monolith-only piece still completes.

**Questions for human:**
- The MCP has no Niagara / MetaSound / console / editor-Python tools (§7). The plan is to have the human make one custom
  "MCP Editor Tool Library" Blueprint by hand (Content Browser right-click), which I then fill with
  RunConsole / RunPython functions. Done, but tools only register if tool search is off (see §7).
**`[HUMAN]` actions waiting:**
- **D6/D7 sound + haptics check** (same headset session): with the SubPack on, is the Monolith drone felt in the chest, and does it
  get louder as you approach / when it starts leading? In the controllers: short square pulses while it emerges/lures (stronger
  when closer), and a soft tap a moment after you stop walking.
- **D1 projector check** (with B3, in VR Preview): set the Settings asset's bUseFakeParticipant = false. The desktop/mirror
  window should show the top-down sculpture painting (black + blue/white lines) instead of the eye view. Walk toward one wall →
  the painting should extend toward that same wall on the projected floor. If it's rotated or mirrored, report it; we adjust
  ProjectionYawDeg / offset / scale in DA_ExperienceSettings. If the mirror still shows the eye view, report that too (fallback:
  EUW_ProjectorWindow).
- **B3 first headset test** (about 10 min, whenever convenient):
  1. Quest on, Link CABLE connected (Quest menu → Quick Settings → Quest Link → Launch, cable mode). Clear the 15×15 ft area.
     Stand in its CENTER facing the direction you want as "forward" (+X), then recenter (hold the Oculus/Meta button).
  2. Editor: L_Experience should open on startup (it's now the startup map). Press Ctrl+R in the level viewport to turn
     Realtime OFF. Play dropdown (⋮ next to ▶) → **VR Preview**.
  3. Walk slowly to each corner. You should see a thin red rectangle on the floor (the play-space boundary) in a dark fog.
  4. Optional: press ` (backtick) in the editor/mirror window and type `stat unit` → note the Frame/GPU ms.
  5. Report: (1) smoothness / ms, (2) visible color banding in the fog, (3) tracking stability in the dark,
     (4) is the red rectangle on the real floor (not floating or sunk), (5) does it line up with your taped area?
- none other. (Done by human 2026-12-02: enums/structs below. Future enums/structs must also be made by hand, so batch them.)
  Spec that was used, in /Game/Sculpt/Core:
  - `E_EntityType`: None, Monolith, Choir, Tendril, Weaver, Facet, Murmuration
  - `E_EntityState`: Dormant, Emerging, Luring, Leading, HandingOff, Fading
  - `S_TraceSample`: TimeSec (Float), FloorPos (Vector 2D), HeadHeightCm (Float), Velocity (Vector),
    bDwelling (Boolean), DwellSec (Float), LeadEntity (E_EntityType), GazeEntity (E_EntityType)
  - `S_PieceRule`: Entity (E_EntityType), PieceKind (Name), SpawnEveryNSamples (Integer), CountPerSpawn
    (Integer), ScaleMin (Float), ScaleMax (Float), OffsetRadiusCm (Float), DwellMultiplier (Float),
    bConnectToTrunk (Boolean). PieceKind is a Name (Box/Orb/Stem/Branch/Thread/Shard/Dust) so we skip a third enum.
**Log** (one line per completed step, newest last):
- 2026-12-01 A2: git repo (main) + LFS for uasset/umap/media, UE .gitignore, .mcp.json for unreal-mcp. A1 blocked on MCP connection.
- 2026-12-01 A1: toolsets mapped (§7). PIE, save, logs and viewport capture verified. Gap: no Niagara/MetaSound/console/Python tools.
- 2026-12-02 BPT_AgentTools (RunConsole/RunPython) built, but not exposed while tool search is on.
- 2026-12-02 A3: forward + instanced stereo + MSAA kept; Lumen GI/reflections, VSM, ray tracing turned off (restart needed).
- 2026-12-02 SculptAgentTools Python toolset (run_python/run_console) working.
- 2026-12-02 HEADSET TEST #2 (human, laptop, Link cable, room NOT dark, no SubPack, no projector). Log: full run clean (emerge 4.7 s,
  lead 7.7 s, Choir 78/81 s, complete 180 s), PlaySpace rebuilt OK. Human feedback:
  1. Floor + boundary good, BUT the Quest Guardian border kept appearing → later: enlarge the Guardian / use a stationary or passthrough-
     off setup; possibly shrink SafetyMarginCm logic or SpaceWidth to fit inside the Guardian. (TODO)
  2. Fog invisible → make much thicker for ambiance (DONE now: see FOG entry).
  3. Tracking smooth (room was lit); some frame hiccups, likely the laptop. Re-check perf on the show PC.
  4. Spectator/mirror showed the painting on the laptop, BUT stretched to the window's aspect in real time (the exported RT is square
     and correct). TODO: keep the square aspect (spectator mode/letterbox, or a square projector window / EUW fallback).
  5. SubPack not connected: untested.
  6. Controller haptics NOT felt, although the log shows the "[Sculpt] dwell pulse" calls. Suspect SetHapticsByValue isn't honoured
     through OpenXR in VR Preview; try PlayHapticEffect with a HapticFeedbackEffect_Curve/Buffer asset (TODO, BUG).
  7. Entity behaviour feels robotic/unsophisticated. Expected; behaviour/movement design to be discussed and refined later.
  FOG (done 2026-12-02, agent): tried 12 variants in PIE (Saved/Agent/fog_*.png). Final values: density 6, colour (0.16,0.18,0.24),
     height falloff 2.5, volumetric OFF (also cheaper on the laptop), new BP_PlaySpace FogDome 15 m + BuildAtmosphere() called on
     BeginPlay. New DA-only settings FogHeightFalloff, FogDomeRadiusCm (CDO stays 0). Docs/progress/Fog_v2.png. Projection unaffected.
  FOG v3 (human, after seeing v2): too bright/realistic; wants a BLACK void with entities fading into darkness. Colour set to the
     human's pick (0.008,0.009,0.012), density 28, falloff 0.3 (tested 20/40/60/90 with Monoliths at 1.5/3/4.7 m: 40+ dims even 1.5 m).
     Entities clamp inside the room inset, so the fade range that matters is ~1-4.5 m. Docs/progress/Fog_v3_dark.png.
  HAPTICS FIX (2026-12-02, after audio rerun; human felt them only faintly/rarely): root cause in engine source (see §7 HAPTICS).
     BP_EntityBase.UpdateHaptics now sends every tick while on (freq 0, amp = HapticAmplitude × Presence × (0.4 + 0.6 × Proximity)),
     sends 0 once on the off edge. TraceRecorder: CheckDwellHaptic sets DwellHapticUntil; new TickDwellHaptic (from EventTick) resends
     until then; StopDwellHaptic timer still sends 0. DA: DwellHapticAmp 0.5, DwellHapticSec 0.2, DwellHapticFreq 0. Per-entity
     HapticFrequency vars are now unused (character comes from rhythm + amplitude). Entity pulses still only while Emerging/Luring.
     AUDIO: UE plays to "Headphones (Oculus Virtual Audio Device)"; live probe: Monolith Voice playing, vol ~1.1 at 1.15 m. The drone
     is ~80% 50 Hz sub (SubPack design), so it is near-inaudible on headphones/Quest without a SubPack.
     Human heard NOTHING at all (headphones in the Quest) → root cause: editor mutes audio when unfocused (§7 AUDIO). Fixed.
  AUDIO FIXED (2026-12-02, agent-verified via Windows per-app peak meter: Monolith 0.06→0.25 as it emerges, no manual restart).
     Root cause: UpdateVoice used a raw property set for VolumeMultiplier (see §7 AUDIO ROOT CAUSE). Also Quest 2 Headphones
     volume in the Meta Quest Link app was at 0 (human to raise). Facet pitch nodes fixed the same way. Projection was black
     because of the new dense fog: projector capture now has fog show flags off.
  MONOLITH REWORK v1 (2026-12-02, human request, PIE-verified): Blocks now use new Entities/Materials/M_MonolithConcrete
     (UNLIT, MASKED by Presence, one Custom HLSL node "ConcreteEdge"): procedural cast concrete (value-noise mottling, grain,
     pores, vertical streaks, fake top light) + edge glow measured in real cm (instance-local pos × per-axis instance scale from
     Transform(Local→World) lengths; 2nd-smallest face distance = distance to nearest edge) with a smooth pow falloff.
     Params: ConcreteTone 2.4 (exposure is low, 0.2 was black), LightMin 0.3, EdgeFadeCm 14, EdgeSharp 3, GlowIntensity 4,
     CoreIntensity 10; Color/Presence still pushed per tick. M_EdgeGlow untouched (Facet still uses it).
     Movement: Monolith overrides MoveStep + LureStep (as EVENTS: base functions without returns are "event-shaped") → GridStep(Dt).
     Grid 60 cm around the PlaySpace centre (SnapTmp: clamp to inset then round). Waits until the participant is within
     GridApproachCm 120 (after GridMinWaitSec 2.5), then PlanGridMove: 3 candidates around the participant at GridOrbitDistCm 150
     (+90°, −90°, opposite; random side; snapped; scored by distance from participant, must differ from current cell), L-shaped
     path via the corner FARTHEST from the participant (goes around you), one axis at a time, accel GridAccel 35 to
     MoveSpeedCmPerSec 55, decel into each corner, GridCornerPauseSec 0.6. First tick snaps to the grid.
     Satellites: SpinDegPerSec 0 (RotatingMovement idle). SatStep(Dt) from EventOnEntityTick (SatInit fills Sat* arrays from the
     ISM): each cube chases an orbit point (SatOrbitDegPerSec 28 × per-cube ±0.6–1.4, z wave SatZAmpCm 30) by single 15 cm grid
     steps along the axis with the largest gap, SatStepSpeed 120 cm/s, random pause 0–SatPauseMax 0.3 s; UpdateInstanceTransform.
     Captures: Docs/progress/Monolith_concrete_near.png, Monolith_concrete_player.png. Director run: Leading Monolith moved
     (−180,120) → (0,180) around the participant on approach. [HUMAN] headset feel-check before the Choir.
     Note: the editor log file stopped updating mid-session (12:00 local); state was verified via Python instead.
  CHOIR REWORK v1 (2026-12-02, human request, PIE-verified): all orb motion now lives in MATERIAL WPO (cheap for ~190 ISM
     instances in VR; no per-instance BP). Tools/build_choir_materials.py builds two unlit ADDITIVE materials sharing 3 Custom
     nodes: Env (per-instance life envelope from PerInstanceRandom + Time: grow from a point, hold, shrink, gone, respawn),
     Collapse (−LocalPos × (1−Env) → Transform Local→World, so each sphere scales about its own pivot) and Drift (per-life respawn
     jitter, individual bobbing, and PARTING: pushes away in XY (+ a little up) from MPC_Experience.ParticipantPos inside
     AvoidRadiusCm; the pivot is WorldPosition(excl. offsets) − LocalPos→World).
     M_ChoirBubble (BigOrbs, now 14 × 10–30 cm): thin-film "oil slick" (Fresnel rim + view-angle/swirl-driven warm cosine
     palette amber→gold→magenta-red, slight tint to EntityColor) + 2 fake specular glints; Period 13 s, EnvA/B/C .12/.78/.92,
     Jitter 14, Bob 9 cm @0.55, AvoidRadius 95 / Push 75, RimI 2.2, BaseI .12, HiI 3, Swirl 1.
     M_ChoirFirefly (SmallOrbs + Dust): soft glow ball with flicker; Period 4.5 s, on ~30% (EnvA/B/C .07/.2/.33), each blink at
     a new spot (Jitter 22), Intensity 5 (BP still sets SmallOrbs 4 / Dust 2), same parting.
     MPC_Experience: new vector ParticipantPos (default far away); the Choir's PushParticipant() writes GetParticipantLoc every
     tick (first thing in EventOnEntityTick). ISM bounds_scale 4 (WPO moves verts outside the mesh bounds), no shadows.
     Movement: Choir overrides MoveStep + LureStep (events) → FlowStep(Dt): never waits; desired point = Lissajous-style wind
     path around the PlaySpace centre (FlowRangeCm 140, incommensurate 11.2/8.3 °/s + small 33.5/25.6 °/s wobble, z ±FlowZAmpCm 18
     around HoverHeight, random FlowPhase), followed with VInterpTo (FlowFollow 0.6) and capped at MoveSpeedCmPerSec 55 (so it
     glides from its spawn point onto the path). Cloud bob + slow spin kept. Captures: Docs/progress/Choir_bubbles_near.png,
     Choir_top_free.png vs Choir_top_parted.png (participant at the cloud centre → ring, empty middle). Additive = per-vertex
     fog, so it is dim beyond ~2.5 m (by design of the dark fog). [HUMAN] headset feel-check.
  MONOLITH v2 + HANDOFF SPACING + PROJECTION MAPPING v1 (2026-12-02, human request after the SubPac headset test, PIE-verified):
     Monolith: GridApproachCm 120 → 190 (it moves before you reach it), MoveSpeedCmPerSec 55 → 65, new GridFarDistCm 280.
     PlanGridMove now scores 5 FAR candidates via TryCandidate (PlanA = current loc, PlanP = participant, PlanFwd = camera
     forward XY): behind the participant (P − fwd·r), mirrored through the PlaySpace centre (2C − loc), far side of the
     participant (P − dir·r), behind-left and behind-right (±45° off behind, 0.7r). Score = travel distance + 0.6·min(dist to P,
     200) + 80 if behind the participant's view − 500 if within 120 cm of them + random 0–40. Then the same L path around you.
     (GridOrbitDistCm 150 is now unused.)
     Director: new ChooseSpawnAngle, called in SpawnNext right after the random TmpAngle: if a Current entity exists, tries 12
     angles (30° apart) around the participant at EntitySpawnDistanceCm, clamped to the inset, and keeps the one with the
     largest (distance from the previous entity + distance from the participant). Test: the Choir spawned ~170+ cm from the
     fading Monolith (score 367).
     Projection: pieces now use the ENTITY materials. Tools/build_sculpt_materials.py builds Sculpture/M_SculptConcrete
     (ISM_Box: the Monolith ConcreteEdge Custom code, TRANSLUCENT, opacity = PerInstanceCustomData[0]) and M_SculptBubble
     (ISM_Orb: the Choir bubble "Look" code, ADDITIVE, no WPO/life cycle, brightness × custom data 0). Both ISMs have
     NumCustomDataFloats 1. Trunk + stems keep M_SculptureHeight (blue→white gradient).
     Mapping (BP_SculptureGenerator): new ComputeGaze() at the start of AddPieces reads the player camera: TmpLookYaw = camera
     forward yaw; for the lead entity (matching EntityType): TmpDistMul = lerp(ScaleNear 1.6, ScaleFar 0.5, (XY dist −
     DistNearCm 60)/(DistFarCm 300 − 60)) (closer = bigger), TmpOpacity = lerp(GazeOpacityMin 0.15, 1, (dot − 0.5)/0.45)
     (dot = camera forward · direction to the entity; full opacity at dot ≥ 0.95, i.e. within ~18°). AddBox/AddOrb: yaw =
     TmpLookYaw ± LookSpreadDeg 22 (pieces branch the way you look, instead of random), offset rand(0.35, 1)·OffsetR, scale ×
     TmpDistMul, SetCustomDataValue(idx, 0, TmpOpacity). Trail still = participant floor position.
     Gotcha (see §7): materials that are only assigned at runtime to ISMs need bUsedWithInstancedStaticMeshes, or they render
     as nothing (fixed on M_SculptConcrete/M_SculptBubble/M_ChoirFirefly/M_MonolithConcrete). Captures (60 s fake-participant
     run, camera fixed at yaw 0 so all branches point +X and most bubbles sit at the 0.15 gaze floor):
     Docs/progress/Projection_entity_mats.png + _zoom.png. [HUMAN] headset check: the PIE camera never looks at
     the entities, so the real gaze/opacity effect is untested.
  PROJECTOR ALIGNMENT (2026-12-02, human request; PIE-verified logic, VR mirror untested): the mirror window stretched the
     square RT. Spectator mode is now TexturePlusEye (BeginPlay pin) and BP_FloorProjector.ApplyLayout (every tick, from
     CalibTick) calls SetSpectatorScreenModeTexturePlusEyeLayout with a square texture rect: CalibSize = rect height as a
     fraction of the window height (clamped CalibMinSize 0.05 … min(1, W/H)), CalibCenter normalised and clamped so the rect
     stays inside 0–1 (the engine rejects rects outside 0–1, see HeadMountedDisplayTypes.h IsValid). The eye rect is required
     to be valid, so it is a quarter-size rect hidden under the texture (bDrawEyeFirst, bClearBlack).
     Input (EnableInput in SetupCalib, inserted after SetSpectatorScreenTexture in BeginPlay): C → ToggleCalib (cursor,
     GameAndUI/GameOnly, builds + shows ISM_Calib in the capture, saves on exit), LMB → DragBegin/DragEnd (CalibTick moves the
     centre by mouse delta / viewport size), wheel → CalibWheel(±1) (×1.03, Shift 1.005, about the cursor), arrows →
     CalibNudge (5 px, Shift 1 px), Backspace → CalibReset, LeftShift → bFine. All but C are ignored unless ALIGN mode is on.
     Persistence: BP_ProjectorCalibSave (SaveGame) slot "ProjectorCalibration"; LoadCalib in SetupCalib.
     ISM_Calib (Cube, M_ProjectorCalib bright green unlit, scene-capture-only): playspace border 4 cm inset, centre cross and a
     +X arm with an end marker. Assets/component built by Tools/build_projector_calib.py; the BP logic was written with the
     graph DSL. Bool vars lose their "b" in DSL node ids (Variables|Default|GetCalibrating).
     PIE-tested via Python: nudge 5 px = 5/1219, edge clamps exact, max size 1.0, reset, save → restart → load. Not testable
     here: real mouse drag/wheel and the VR mirror itself. [HUMAN] VR Preview check on the projector.
  PROJECTION LOOK v2 (2026-12-02, human request after the projector test, PIE-verified): path (ISM_Trunk) and the bubble
     branches (ISM_Stem) are hidden (template Visible = false; instances are still added, only not drawn). M_SculptConcrete
     now has its OWN values (build_sculpt_materials.py CONCRETE dict): Tone 0.42, LightMin 0.75, FadeCm 0.9, Sharp 2.5,
     GlowI 0.9, CoreI 1.2, plus NScale 3 injected into the copied ConcreteEdge code (noise features 3× smaller for the small
     pieces). Cause of the white squares: the Monolith's 14 cm edge fade is wider than the 5–20 cm pieces, so the glow covered
     the whole cube, plus Tone 2.4 clipped in the capture. M_MonolithConcrete untouched. The builder now rebuilds materials
     IN PLACE (delete_all_material_expressions) because deleting would break the generator's references; set
     sys.sculpt_build_only = 'concrete' / 'bubble' to rebuild one. Capture: Docs/progress/Projection_concrete_v2.png (+ _zoom).
  ENTITY OVERLAP (2026-12-02, human request: longer Monolith + a section where both are present, PIE-verified): new setting
     HandOffOverlapSec (BP_ExperienceSettings var, CDO 0, DA 30). Director: EventTick's phase-3 timeout now calls
     HandOffOverlap(): if another entity follows and overlap > 0 it stores Previous = Current, PrevFadeAt = ExpTime + overlap,
     clears the recorder lead, SeqIndex++ and SpawnNext() (the new entity still spawns away from the previous one, see
     ChooseSpawnAngle); otherwise the old HandOff(). OverlapTick() (first thing every tick) sets Previous to Fading + broadcasts
     once ExpTime >= PrevFadeAt. The previous entity stays in LEADING during the overlap (keeps moving/voice; Leading sends no
     haptics, so the newcomer's lure pulses are not overwritten); the newcomer is Emerging/Luring/Leading as usual and is the
     recorder's lead once it leads. Finish still fades everything. Demo 180 s timeline: Monolith emerges ~5 s, leads to ~85 s,
     Choir emerges ~85 s, Monolith fades at ~115 s (was ~85 s), Choir leads ~95-165 s, hold, complete 180 s.
     PIE (lead 25 / overlap 15 / 100 s): handoff 40.2 s with Monolith LEADING + Choir EMERGING, Monolith DORMANT and Choir
     LEADING by 62 s. [HUMAN] headset feel-check.
  SIDE VIEW (2026-12-02, human request: second screen showing the sculpture being built from the side, PIE-verified):
     BP_SculptureGenerator has a 2nd SceneCaptureComponent2D "SideCapture" (FinalColorLDR, show-only list, fog off, FOV 30)
     writing to Sculpture/RT_SculptureSide (1920x1080). SetupSideView (start of BeginPlay) adds Trunk/Box/Orb/Stem to its
     show-only list; SideViewTick(Dt) (EventTick) orbits it around the generator: angle SideAngleDeg (start -90) +=
     SideOrbitDegPerSec 3 (0 = static), distance SideDistanceCm 1150, camera at SideCamHeightFrac 0.62 x SculptureHeightCm,
     looking at SideLookHeightFrac 0.5 x height. ISM_Trunk/ISM_Stem are VISIBLE again (side view shows path + branches, like
     the concept render); the FLOOR capture drops them instead: BP_FloorProjector.FloorCaptureFilter runs on the BeginPlay
     show-only ForEach "Completed" and RemoveShowOnlyComponent(Trunk, Stem).
     Display: Sculpture/EUW_SculptureView (Editor Utility Widget: CanvasPanel > black Border > ScaleBox ScaleToFit > Image
     with M_SculptureSideUI, a UI material sampling the RT; brush 1920x1080). Built by Tools/build_side_view.py. Gotcha:
     WidgetTree.RootWidget is protected from Python; the EUW factory only adds a root (CanvasPanel) when
     EditorUtilityWidgetProjectSettings.bUseWidgetTemplateSelector is false, so the builder flips it for that one call
     (find_object '/Script/Blutility.Default__EditorUtilityWidgetProjectSettings') and adds children with PanelWidget.add_child.
     UPDATE (same day, human): side view now matches the floor (cubes + bubbles only). New generator bool bSideShowPath
     (CDO false): SetupSideView adds ISM_Trunk/ISM_Stem to the side capture only when it is true (flip it to bring the path
     and branches back). Same materials as the projection (concrete, bubbles); a white "clay" look like the concept render
     would need its own material set (not done). Cost: one more scene capture every frame. Captures:
     Docs/progress/SideView_live.png, SideView_window.png.
  LOBBY / PLAY LOOP (2026-12-04, human: launch once, recenter + play per participant, return to a lobby at the end).
     Logo option A (monolith + bubbles, placeholder): Tools/make_logo.py → Docs/logo/Logo_A_Monolith.png (1024², transparent)
     → Tools/build_lobby.py: Lobby/T_Logo, M_Logo (unlit translucent two-sided, fog off via use_translucency_vertex_fog=False,
     Opacity param × alpha), BP_Lobby (Actor + Logo Plane). BP_Lobby: BeginPlay EnableInput + PlaceLogo (rel. loc
     LogoDistanceCm 450, 0, LogoHeightCm 165; rot MakeRotator(roll 90, pitch 0, yaw 90) because Plane UV U=+X, V=+Y;
     scale LogoSizeCm 220 / 100); LobbyTick fades the logo (FadeSec 1.5) in when Director.Phase == 0, or Phase == 5 for
     ≥ ReturnDelaySec 5 (EndTimer), out otherwise (SetScalarParameterValueOnMaterials + visibility). Keys: R → OnRecenter
     (HMD ResetOrientationAndPosition), P → OnPlay (Director.StartExperience only in Phase 0/5), End → OnAbort
     (Director.Finish in Phase 1-4). Director: new SpawnLobby (SpawnActorFromClass at its location) after the BeginPlay
     print; its old R = restart key event was deleted; DA bAutoStart = false (Phase 0 = lobby). The map is untouched (lobby
     is spawned). PIE-tested: lobby (opacity 1) → P → logo out, phase 1 → P mid-run ignored → End → phase 5 → logo back
     after ~6.5 s, Monolith dormant → R ok → P restarts (phase 1, exp 0). Logo checked in a capture from (0,0,165): upright,
     centred, unaffected by fog. NOTE: one debugging PIE session logged "Accessed None … PlaySpace" from the generator's
     AddSample after P; a fresh session did not (likely my capture/tick tampering). Watch for it. [HUMAN] VR check: logo
     straight ahead after R, size/height/distance OK.
     FIX (same day, human VR test: "R didn't work, the sculpture started without P"): the log showed no RECENTER (keyboard
     focus was on another window) and no START. The generator sets Running = true in its own BeginPlay (auto-start used to
     hide that), so it traced the walk in the lobby. LobbyTick now sets Generator.Running = false while Director.Phase == 0;
     StartExperience turns it on. PIE: lobby Running false / 0 trunk → P → Running true.
     FIX 2 (human: keys still dead in the "Sculpting_Senses Preview" window): the real cause was BP_Lobby's EnableInput
     node: the DSL call `(Input|EnableInput (GetPlayerController 0))` wired the controller into the node's Target (self) pin
     and left PlayerController empty, so input was enabled on the PlayerController, not the lobby (PIE: the lobby had no
     InputComponent). Re-wired to the PlayerController pin; PIE now shows an EnhancedInputComponent on BP_Lobby_C_0.
     GOTCHA: for EnableInput/DisableInput in the DSL pass the controller with a keyword or check the pins after writing.
  WEAVER v2b: LINE GROUPS + REGROW TOGGLES (2026-12-06, human: "slightly reduce the number of lines within each cluster, add
     a few more going between the cluster, and a few more anchors ... the same disappear and reappear behavior to the lines
     ... variables so that i can toggle between the lines staying or disappear/reappear for anchors, lines connecting
     clusters, and lines within clusters"). Three line groups, each its own ISM under Web:
     - Lines = within a cluster only: pairs of the SAME cluster closer than MaxLinkCm, now 36 (was 42, any cluster):
       354 -> 282 in PIE (offline estimate 328 -> 260).
     - InterLines (new ISM, same mesh/material, colour/intensity/presence set in the event graph) = InterLinksPerPair 3
       random point pairs for every cluster pair (3 clusters -> 9), from LookStream, stored in ILinkA/ILinkB.
     - AnchorLines: AnchorCount 6 -> 11.
     Toggles (category "Lines", instance editable, live in PIE): RegrowIntraLines, RegrowInterLines, RegrowAnchors (all
     true by default), LineGrowSec 0.3 (anchors keep AnchorGrowSec 0.25). On: the group vanishes at take-off and grows back
     from one end after landing (IntraGrow/InterGrow/AnchorGrow, ease-out; thickness snaps to 0 when fully hidden; anchors
     are re-picked). Off: the group stays and stretches/moves with the points during the jump (anchors keep their points,
     directions and lengths). DrawWeb works out the eased grow once (IntraE/InterE) and binds each grown end point:
     the first version copied the ease into every line (DSL 19.8k chars, editor stalled 5 min compiling).
     PIE: Lines 282, Inter 9, Anchors 11; with all on, every group 0 at landing then 1; after switching RegrowIntraLines and
     RegrowAnchors off mid-run they stayed 1 (11 anchors) through jumps while InterGrow still went 0 -> 1 and the inter
     lines changed length 0.74 -> 1.08 -> 0.96. Capture Docs/progress/E5_weaver_v2b_rest.png.
     PERF NOTE: DrawWeb ~3 ms per call (Python-timed, upper bound) and runs every frame during a jump or regrow (~0.3-0.8 s
     after each note). If the headset drops frames, move the line transforms off the BP VM (Niagara ribbons/beams or fewer
     lines) before anything else.
  INTEREST FINALE (2026-12-07, human: track which entity the participant is drawn to (looks at most / walks through);
     to end, count down from all entities one at a time in reverse order of interest until it is just them and their
     favourite. Answers: weigh look and walk evenly; a variable for the time between departures, the last one carries on
     to the end; all entities the sequencer activated this run; the favourite just keeps leading for now).
     Builder Tools/build_finale.py (RUN_FINALE = True in the exec scope); all in BP_ExperienceDirector, category "Finale".
     - SCORING: InterestTick (every Phase-1 frame until the finale): for each live entity (not Fading/Dormant)
       InterestScore[type] += dt x (InterestLookWeight 1 x bLookedAt + InterestWalkWeight 1 x (participant within
       InterestWalkRadiusCm 100 of the entity, 2D)). InterestSeen[type] = its sequencer flag was ON at some point.
       Arrays are indexed by the E_EntityType byte (1 Monolith .. 6 Murmuration). InterestReset (first node of
       StartExperience) clears them.
     - FINALE: new Director bool FinaleActive (category Sequencer, exposed to cinematics) + LS_Experience track (added by
       Tools/build_experience_sequence.py, which seeds one ON key FINALE_LEAD_SEC 120 before the end on a NEW track only).
       EventTick's SyncAll call is now DirectorSync: InterestTick, then on the FinaleActive rising edge FinaleBegin
       (selection sort of seen types by score, lowest first -> FinaleOrder; prints "[Sculpt] FINALE order, first to leave ->
       favourite: Monolith=.. ..."), then FinaleTick while FinaleRunning else SyncAll. FinaleTick drives SyncEntity per
       type with bWant = type still in FinaleOrder (so the ones that already left respawn at the finale start), and every
       FinaleDepartGapSec 20 removes FinaleOrder[0] (fades it) until one is left; Finish at ExperienceDurationSec as before.
       Sequencer entity keys after the FinaleActive key are ignored.
     - GOTCHAS: Director functions' DSL readback is lossy (Capture|GetState, Class|GeometryCacheComponent|SetRunning), so
       they are not rewritten; new functions are spliced in with create_node/connect_pins. Entity fields from the Director:
       Class|BPEntityBase|GetState / GetLookedAt / GetEntityType. Array vars: B.add_variable(.., container_type=
       ContainerType.ARRAY) (ContainerType from editor_toolset.toolsets.blueprint). Float to string:
       Utilities|String|ToString(Float). (CallFunction|SyncEntity x) bound x to self here -> use :bWant x.
     PIE (360 s, slomo 8, fake walker, user's LS_Experience keys): seen Monolith/Choir/Weaver/Facet; at 240 s all four were
     brought back, order Monolith 0 < Facet 6.6 < Choir 10.7 < Weaver 21.3; Monolith left ~260 s, Facet ~280 s, Choir
     ~300 s; Weaver led alone to 360 s. (No headset: gaze came from the fixed PIE camera, so the scores say little.)
     v2 PER-ENTITY INTEREST (2026-12-07, human: "weigh the variables differently for the different entities because the
     way people interact with them is so different"; built all 3 of: rate scoring, per-entity weights, playtest log +
     calibration). The SCORING bullet above is superseded:
     - Weights moved to the ENTITIES (category "Interest" on BP_EntityBase, class-default overrides per entity, set by
       ENTITY_WEIGHTS in Tools/build_finale.py): InterestLookW, InterestNearW, InterestInsideW, InterestInsideRadiusCm,
       InterestAlignW, InterestNorm. Signals per frame while live: look = bLookedAt; near = the entity's own Proximity
       (1 - dist3D / EntityProximityRangeCm 400, the value that drives voice + haptics); inside = participant within
       InterestInsideRadiusCm (2D); aligned = Facet only, Alignment >= AlignTrigger 0.8 (cast in InterestAlignOf).
       Starting guesses: Choir look .3 near .3 inside 1 (radius 100); Facet look 1 near .2 aligned 2; Monolith look .4
       near 1; Weaver look 1 near .5; base (Tendril, Murmuration) look 1 near .5. Director's InterestLookWeight /
       InterestWalkWeight / InterestWalkRadiusCm removed.
     - RATE: the Director keeps per-type seconds (InterestPresentSec/LookSec/NearSec/InsideSec/AlignSec), the weighted
       InterestScore and InterestNormUsed; FinaleBegin sorts by InterestRate = score / max(present,
       InterestMinPresentSec 15), so stage time no longer wins by itself.
     - LOG: InterestReport prints "[Sculpt] INTEREST <Type> present= look= near= inside= aligned= norm= score= rate="
       per seen type at the finale start (InterestFinishReport, spliced after Finish's entry, prints it at the end
       when no finale ran). Tools/interest_calibrate.py reads those lines from Saved/Logs/*.log and suggests
       InterestNorm per entity = median raw rate of all entities / this entity's median raw rate (raw = score / norm /
       present), plus each entity's signal mix. Options --since <date> (after weight changes), --min-present.
     - GOTCHAS: child-BP class-default overrides must be set AFTER compiling BP_EntityBase (a parent compile rebuilds the
       child CDOs); they survive later parent recompiles once saved. Object function param:
       B.add_object_function_param(graph, name, class, True) before write_graph_dsl.
     PIE (460 s run, finale key moved by the human to ~360 s, slomo 8): all signals accumulate (Facet aligned 21 s,
     Choir inside 29 s), finale by rate Weaver .23 < Facet .42 < Choir .42 < Monolith .44, departures in that order,
     Monolith led to the end; 5 INTEREST lines in the log; interest_calibrate.py parsed them (1 run: hint only).
  GROWTH RATE + SIDE AUTO-FIT + SIDE LIGHTING (2026-12-06, human: "I like the ratio in the sculpture of the xy movement
     to the height growth. i am going to extend the length of the experience and want to keep the ratio ... build in the
     functionality so the sculpture keep the same ratio and fits within the bounds of the screen. then add some dramatic
     lighting"). All in BP_SculptureGenerator; builders Tools/build_side_lighting.py + Tools/side_view_fit_dsl.py
     (+ Tools/build_side_marble.py now builds a LIT marble). Variables in category "SideView".
     - GROWTH RATE: UpdateEffHeight (first node of SetupSideView, so first in BeginPlay) sets EffHeightCm =
       SculptureHeightCm x ExperienceDurationSec / RefDurationSec (bKeepGrowthRate, RefDurationSec 180 = the 180 s /
       300 cm run the human liked -> 1.667 cm/s) and the MPC SculptureHeightCm (floor height colours). AddSample's
       z and the BeginPlay MPC set read EffHeightCm instead of Settings.SculptureHeightCm (nodes swapped with
       create_node + connect_pins; AddSample's readback is lossy). XY is untouched, so the floor painting still matches
       the walk; a longer run is simply taller. To change the "liked" ratio: edit SculptureHeightCm (at the reference
       duration) or RefDurationSec. bKeepGrowthRate off = old behaviour (fixed height, squashed on long runs).
     - SIDE AUTO-FIT (SideViewTick, rewritten): tracks the top (SideTrackTop) and XY reach (SideTrackR) of the newest trunk
       point (reset when ISM_Trunk is empty, SideTrackReset), eases SideFrameH / SideFrameR toward top + SidePieceMarginCm
       50 (never under SideMinFrameCm 120; bSideFollowGrowth off = frame the full EffHeightCm from the start), and sets
       SideDist = max((H/2)/tan(vfov/2) + R, R/sin(hfov/2)) x SideFitMargin 1.12 from SideFOVDeg 30 (must match the
       capture's FOV) and SideAspect 16:9. Camera orbits as before (SideAngleDeg, SideOrbitDegPerSec 3) at SideElevDeg 10
       above the frame centre, looking at it. bSideAutoFit off = old fixed SideDistanceCm.
     - LIGHTING: M_SculptMarble is now DefaultLit (marble = base colour; params Bright 1, Ambient 0.06 emissive fill,
       Roughness 0.42); MI_SculptMarble2S follows. Two spot lights orbit with the camera: SideKeyLight (warm, shadows,
       SideKeyYawDeg 55 / SideKeyElevDeg 42 / SideKeyLux 9) and SideRimLight (cool, no shadows, 165 / 28 / 6); candela =
       lux x (distance/100)^2 so brightness doesn't change as the camera pulls back; cone (SideConeDeg) sized to the
       framed box; attenuation 3x distance; volumetric scattering 0. SideGround: dark marble disc (MI_SculptGround,
       Bright 0.28, Ambient 0), radius 6 x SideFrameR (scale 12 x R / 100; 3x showed its edge), catches the key shadow and fades out at the cone edge
       (bSideGround). Isolation: the lights, the ground and every ISM_Side* are on LIGHTING CHANNEL 1 ONLY (VR world
       stays on channel 0), Side ISMs now cast shadows (they are scene-capture-only, so nothing in the headset). Forward
       shading = one directional light max, hence spots.
     - GOTCHAS: AddNewSubobjectParams(parent_handle=handles[1]) attaches to whatever was added last (the ground ended up
       under the rim light and flew around): use the DefaultSceneRoot handle (root_handle in the builder). The IsValid
       macro must be the LAST statement of a body (DSL: "Unreachable code after branch"), so guarded blocks are small
       functions (PlaceSideKeyLight, PlaceSideRimLight, ScaleSideGround, SideTrackReset). Bool vars drop the "b" in
       DSL getters (Variables|SideView|GetSideAutoFit). No SceneCapture FOV setter in the DSL.
       A run_python that read_graph_dsl'd every BP in /Game/Sculpt stalled the editor ~5 min and left ~15 BPs flagged
       dirty in memory (nothing changed on disk) - don't scan everything in one call.
       MEL.delete_all_material_expressions left 5 orphaned nodes of an older M_SculptMarble build, incl. a second
       "Ambient" param (0.035) that won the default lookup; deleted by name. Check get_expressions after a rebuild.
     PIE (600 s run, slomo 8, fake walker): EffHeightCm 1000; trunk z 1.67 cm per game second (same as 180 s / 300 cm);
     camera eases back 900 -> ~4200 cm as the piece grows (frameH 1046 at the end), the piece stays in frame with headroom
     the whole run; warm key from the front-side + cool rim, the key's shadow of the knots lies across the ground disc,
     falloff to black around it. Docs/progress/E5_side_lit_150.png, E5_side_lit_595.png (600 s run), E5_side_lit_180run.png.
  SIDE 3-POINT LIGHTING (2026-12-07, user testing: "making the lighting for the sculpture less flat, maybe a classic 3
     point lighting setup"). Why it was flat: the side capture used histogram AUTO exposure (it re-levels every frame,
     so the lit/shadow ratio was normalised away), an emissive Ambient fill 0.06 lifted every shadow, and there was no
     fill light so the only control was the ambient. Now (builder Tools/build_side_lighting.py run_3point, DSL
     Tools/side_view_fit_dsl.py; all vars in category SideView on BP_SculptureGenerator):
     - KEY SideKeyLight: warm (SideKeyColor 1/.9/.78), yaw 50 elev 38, SideKeyLux 10, shadows + contact shadows 0.05.
     - FILL SideFillLight (NEW, PlaceSideFillLight in SideViewTick): cool (SideFillColor .55/.7/1), low on the opposite
       side (yaw -70 elev 12), SideFillLux 1.6 (key:fill ~6:1), no shadows, specular 0.2.
     - BACK SideRimLight: cool white (SideRimColor .85/.92/1), high behind (yaw 190 elev 50), SideRimLux 22 (back light
       brighter than the key so the top edges catch a rim), specular 1.
     - EXPOSURE: SidePostProcess (PostProcessSettings var) = MANUAL, no physical camera, bias -1.5 EV.
     - Marble: Bright 1 -> 0.8 (lit side no longer clips), Ambient 0.06 -> 0.012, Roughness 0.42 -> 0.34 (sheen).
     - SideLightSetup applies SetLightColor x3 + SetPostProcessSettings(SideCapture, SidePostProcess) at BeginPlay,
       because the generator is PLACED in L_Experience and its components kept their old per-instance values (Python
       template edits don't propagate to placed instances, and the map is never saved by the agent). Tune the colours
       and exposure on the class defaults (SideView), not on the level instance.
     PIE (460 s run, fake walker): Docs/progress/E5_side_3point_200.png, E5_side_3point_300.png: lit tops, darker
     undersides, shaded bubble clusters, edge highlights from the back light, ground falls off to black.
     GOTCHAS: PostProcessSettings override flags are bitfields; setting auto_exposure_apply_physical_camera_exposure
       after the override flags turned neighbouring overrides back off. Set values first, flags last, then verify.
       The DSL can't show MakePostProcessSettings pins (K2Node_MakeStruct ShowPinForProperties edits don't reconstruct),
       hence the struct variable. Setting post_process_settings on a LIVE PIE capture from Python garbled its render
       target (stale RT memory, magenta blocks + VR-world bits); same garbage can show between PIE runs. Restart PIE
       and only change it through the Blueprint.
     [HUMAN] look at the real side screen; tune SideKey/Fill/RimLux, the colours and SidePostProcess exposure bias.
  CHOIR BUBBLE MANUAL CONTROLS (2026-12-07, human: "make it so i can have manual control over the choir bubble material
     and the color gradient for the 'oil spill' material"). Tools/build_choir_bubble_controls.py upgrades M_ChoirBubble
     IN PLACE (also run at the end of Tools/build_choir_materials.py, which rebuilds it from scratch):
     - Oil gradient: the old cosine palette is now C_ChoirOilGradient (Curve Linear Color, seeded from
       Mesh_Src/Curves/C_ChoirOilGradient.csv = the old palette, 17 keys) in atlas CA_ChoirOil (256), sampled by a
       CurveAtlasRowParameter "OilGradient" at frac(film * GradientRepeat). Edit the gradient by double-clicking the
       curve (colour stops); keep the first and last stop equal or the wrap shows a seam.
     - New "Film" custom node computes the film value; the "Look" node was rebuilt with every former constant as a
       parameter. Groups: Oil Gradient (OilGradient, GradientRepeat 1, FilmView 1.4, FilmRandom 3, FilmDrift 0.04,
       Swirl 1, SwirlScale 1, SwirlSpeed 1, TintAmt 0.2), Bubble Look (RimI 2.2, FresnelPow 2.2, BaseI 0.12, HiI 3,
       HiColor 1/.9/.7, HiSharp 90, Hi2Amt 0.35, Hi2Sharp 40), Motion (Period, EnvA/B/C, Jitter, Bob, Avoid), Runtime
       (Color, Presence: set by BP_Entity_Choir, don't hand-tune). Defaults reproduce the old look exactly.
     - MI_ChoirBubble (child, no overrides) is on BP_Entity_Choir's BigOrbs: tweak there, live, no recompile.
     Editor check: test spheres with the MI render the same iridescent rim + highlights; GradientRepeat 4 / RimI 5 on
     the MI gave tight oil bands (then cleared). [HUMAN] play with MI_ChoirBubble + the gradient, in the headset.
  FLOOR ENTITY COLOURS (2026-12-07, human: "update the floor projection to match new materials. i used the entity color
     settings to adjust weaver and facet, that should be represented in the floor view"). New generator function
     FloorColorSetup (BeginPlay, after WeaverSetup) reads Settings.EntityColors and sets the FLOOR pieces at runtime
     (runtime because the generator is level-placed; template edits don't reach the instance):
     - ISM_Box (Monolith) -> M_SculptConcrete "Color" (was a baked constant; now a param, build_sculpt_materials.py).
     - ISM_Orb (Choir) -> MI_SculptBubble + "Color". MI_SculptBubble = child of MI_ChoirBubble with the new static switch
       FloorStatic on (M_ChoirBubble: presence from ISM custom data 0, Env 1, WPO 0), so the floor bubbles inherit every
       MI_ChoirBubble tweak and the OilGradient automatically. Built by build_choir_bubble_controls.py (floor_wpo +
       floor_instance). M_SculptBubble is superseded (no longer used; its builder now raises).
     - ISM_WeaverPt / ISM_WeaverLine (Weaver knots) -> M_GlowSolid (was the blue-white M_SculptureHeight) + "Color";
       "Intensity" from new generator vars FloorWeaverPtGlow 12 / FloorWeaverLineGlow 4 (category Floor).
     - ISM_Facet* -> "Tint". The glass shaders now take a PaleMix param (how far the tint is pushed to pale cyan):
       entity M_FacetGlass 0.45 / Edge 0.55 (unchanged look), floor M_SculptFacetGlass 0.15 / Edge 0.2 so the chosen blue
       reads on the projection (build_facet_glass.py).
     Side-view marble copies untouched. GOTCHAS: enum map keys in DSL are the internal names (E_EntityType Monolith
     "NewEnumerator2", Choir 3, Tendril 4, Weaver 5, Facet 6, Murmuration 7; display names don't resolve);
     Rendering|SetMaterial is the VolumetricCloud one, use Rendering|Material|SetMaterial; component getters still
     can't be written, so the function loops GetComponentsByClass + CastToInstancedStaticMeshComponent + name match.
     PIE (slomo 8, fake walker): MIDs carry the DA colours (Weaver 1/.014/0, Facet .04/.185/.6, Choir 1/.41/0); floor
     shows red knots + lines, blue shards, orange oil bubbles: Docs/progress/E5_floor_entity_colors.png.
     [HUMAN] look at the projector; colours follow DA EntityColors on every run.
  WEAVER IDLE DRIFT (2026-12-07, user testing: "add a bit more life to weaver by giving the vertices some idle
     movement"). M_WeaverGlow (copy of M_GlowSolid, built by Tools/build_weaver_idle.py) adds a World Position Offset:
     a smooth flowing 3D sum-of-sines field sampled at (vertex world pos - actor pos), params IdleAmpCm 4, IdleScaleCm
     45, IdleSpeed 0.35 (group Idle). The 4 Weaver ISMs (Points, Lines, InterLines, AnchorLines) use it; the existing
     SetXParameterValueOnMaterials calls make their dynamic instances from it, so no graph changed. Because the field is
     smooth, a point and the line ends touching it move together, so the web stays connected; long anchor threads
     sway (the cylinder has height segments). GPU only, so it costs nothing per tick and stacks on top of the note jumps.
     Check: Docs/progress/E5_weaver_idle_drift.png (two captures a few seconds apart, red vs cyan: every point moved,
     lines still attached).
     v2 (human, after a VR look: "in VR it is much better ... add a bit more movement ... i do not like how the lines
     bend, keep them straight connecting the two moving vertices"): IdleAmpCm 4 -> 6, IdleSpeed 0.35 -> 0.5. STRAIGHT
     LINES: the field is sampled only at each instance's two end caps (local (0,0,+-50) -> world via TransformPosition),
     and each vertex takes lerp(F(A), F(B), w) with w = its world position projected onto A->B. Lines (LINE_XF: pivot
     at the midpoint, z scale = length/100) stay straight with their ends exactly on the moving points; point spheres
     move as solid dots. GOTCHA: using LocalPosition.z (instance origin) for w widened every line into a flat band
     (the weight varied around each end ring); the world-space projection fixed it. Docs/progress/
     E5_weaver_idle_straight.png.
     v3 (human: "change the vertices to float on their own rather than with their neighbors"): no shared field any more.
     Every instance carries point indices in PerInstanceCustomData 0/1 (NumCustomDataFloats 2): Points i -> (i, i),
     Lines k -> (LinkA[k], LinkB[k]), InterLines k -> (ILinkA[k], ILinkB[k]), AnchorLines k -> (AnchorIdx[k], 1000+k).
     The material gives each index its own phase (golden-ratio hash) and speed (x0.75..1.25), so neighbours float
     independently, and a line still lerps its two ends' floats along A->B, so it stays straight on its points. The ids
     follow the point, not its position, so the float stays smooth through the jumps. Blueprint: new TagWeb (spliced
     into BuildLook right after its DrawWeb call; instance order = link-array order) and TagAnchors (called at the end
     of DrawAnchors, which re-adds the anchors every draw); DSL in Tools/weaver_v2_dsl.py, built by
     Tools/build_weaver_idle.py (WEAVER_DSL_JSON). IdleScaleCm removed. PIE (300 s, fake walker): 17 jumps logged, no
     Blueprint errors. Docs/progress/E5_weaver_idle_own.png.
     [HUMAN] headset look: drift size/speed (IdleAmpCm 6 / IdleSpeed 0.5 on M_WeaverGlow).
  WEAVER KNOT LINES ON THE FLOOR (2026-12-06, human: "Add the lines to the floor too"). Knot lines + stitches moved off
     ISM_Stem to a new ISM_WeaverLine (Cylinder, M_SculptureHeight, scene-capture-only). Its name has no Side/Trunk/Stem, so
     BP_FloorProjector's FloorCaptureFilter keeps it in the floor capture (old ISM_Stem threads/stems stay off the floor).
     WeaverSetup fills KnotLineISM (KnotStemISM removed); WeaverReset now clears it too (ResetSculpture's ISM_Stem clear no
     longer covers knot lines). Floor thickness = KnotLineCm 0.6 (~2.7 px on the 2048 RT at ortho width 457).
     PIE: 19 floor lines per looked-at knot (18 + stitch); Docs/progress/E5_weaver_knots_floor.png now shows points + lines.
  WEAVER SCULPT KNOTS (2026-12-06, human picked brainstorm ideas 1 + 2: "have the distance of the player to the weaver
     determine the radius of the points around the trunk and the gaze determine how many lines connect the points.
     instead of 3 points, have 9 but in groups of 3"). The per-sample Thread rule is retired (DT_PieceRules Weaver row
     PieceKind Thread -> Knot, which SpawnRulePieces ignores; AddThread kept, unused). Instead every Weaver note feeds it:
     - Weaver: new FeedSculpture(Gap), the first node of StartJump (hooked with create_node, see the note in
       Tools/weaver_v2_dsl.py). If the Weaver is Leading, or bLookedAt with Presence > 0.3 (same test as AddOtherEntities),
       it calls the generator's AddWeaverKnot(WeaverLoc, DistCm = Distance2D(GetParticipantLoc, Weaver),
       GapMag = clamp(Gap / MaxGapSec, 0.1, 1)).
     - Generator (Tools/weaver_knot_dsl.py, category "Weaver"): centre = PrevTrunkPt, axis = newest trunk segment.
       3 group centres 120 deg apart in the plane across the trunk, at radius KnotR = lerp(KnotRadiusNearCm 40,
       KnotRadiusFarCm 12) over KnotDistNearCm 80 .. KnotDistFarCm 350 (near = wide; swap the two to invert). The ring turns
       KnotTurnDeg 70 x (0.5 + GapMag) per note. 3 points per group, random direction at KnotR x KnotGroupSpread 0.35 x
       0.4..1. Gaze: KnotGaze = clamp((dot(camera fwd, dir to Weaver) - KnotGazeMinDot 0.5) / 0.5); lines =
       round(lerp(KnotLinesMin 2, KnotLinesMax 18, gaze)) taken in order from KnotPairA/B (36 pairs: 9 within groups
       interleaved, then 9 between matching points of neighbour groups, then the 18 other cross pairs; max 36). Plus one
       stitch from a random knot point back down the trunk: walks back from the newest ISM_Trunk instance (up to
       StitchSearchMax 300) to the first one at least lerp(StitchMinCm 20, StitchMaxCm 160, GapMag) away.
     - Meshes: points on new ISM_WeaverPt (Sphere, M_SculptureHeight, KnotPointCm 2.5), lines on ISM_Stem (KnotLineCm 0.6);
       side-view marble copies ISM_SideWeaverPt (x SideKnotPtMul 2) and ISM_SideWeaverLine (x SideKnotLineMul 4), added
       directly, not via SyncSideCopies. Each point/line counts one InstanceCount (MaxSculptureInstances still caps).
       The floor projector's FloorCaptureFilter drops Trunk/Stem/Side components, so the floor shows the knot POINTS only
       (as with the old threads, which were never on the floor); lines show in the 3D/side views.
     - GOTCHAS: this DSL can't write component getters on the generator ("|GetISM_Stem does not exist", nor
       Variables|Default|...), so WeaverSetup (after FacetSetup in BeginPlay) finds the ISMs by name with a cast into
       Knot*ISM variables and adds the side ones to the side capture; WeaverReset (end of ResetSculpture) clears them.
       (if (Utilities|IsValid x) ...) becomes the IsValid MACRO and drops the body: use (Utilities|IsValid x (:"Is Valid" ...)).
       A function's parameters must already exist before write_graph_dsl (add_function_param first).
     PIE (fake participant, Weaver leading): 9 points per note; camera aimed at the Weaver -> gaze 0.99-1.0, 18 lines + stitch
     (stems +19 per note); turned away -> gaze 0, 2 lines + stitch; KnotR 12-40 cm following the walker's distance.
     Captures Docs/progress/E5_weaver_knots_side.png (dense knots while looked at, sparse pairs when not, long stitches)
     and E5_weaver_knots_floor.png (point clusters). In PIE the VR camera only turns with the pawn, not the control rotation.
  WEAVER v2: NOTE-SYNCED ORBIT JUMPS (2026-12-06, human: "every time a note is struck, the vertices should rearrange, with
     the lines connecting them staying but moving ... the 3 main clusters should orbit around the center, and the vertices
     within each cluster should orbit around its center ... swift but just jumpy ... lose the long lines going outward, when
     the vertices hit their next spot, regenerate them ... add a couple more anchor lines ... the notes in the loop have
     different times between them and that should influence how big of a jump ... like the choir, not directly influenced
     by the player"). Source: Tools/weaver_v2_dsl.py (graph DSL). BP_Entity_Weaver:
     - Layout is now parametric: cluster centres in spherical coords (CYaw/CPitch/CRad A->B arrays), points relative to their
       cluster (PYaw/PPitch A->B, PRad), PtCluster. BuildLook builds them (LookStream), computes Pts (ComputePositions S),
       links every pair < MaxLinkCm ONCE into LinkA/LinkB (topology fixed, so lines stretch with the points) and adds the
       Points/Lines instances; DrawWeb moves them with two BatchUpdateInstancesTransforms calls (PtXf, LineXfs).
     - Anchors moved to a new ISM AnchorLines (same mesh/material/collision as Lines; colour/intensity/presence set too).
       BuildAnchors picks AnchorCount 8 (was 6) random points + outward directions (normalize(rand + point dir)) + length
       180-380; DrawAnchors grows them with an ease-out over AnchorGrowSec 0.25.
     - Note sync: AssignOnAudioPlaybackPercent on the inherited Voice (in EventOnEntityBeginPlay) -> OnLoopPercent: LoopT =
       frac(pct) x LoopSec 16. NoteTick: a note fires when NoteTimes[k] lies between PrevLoopT and LoopT (wrap aware);
       NoteTimes = the 8 plucks of SW_WeaverPlucks (reproduced from Tools/gen_weaver.py seed 9: 0.09 6.996 9.65 11.285
       11.457 11.852 14.692 15.733, checked against the wav). Gap = time to the NEXT note (6.9/2.65/1.64/0.17/0.40/2.84/
       1.04/0.36 s).
     - StartJump(Gap): JumpMag = clamp(Gap / MaxGapSec 3, 0.1, 1). A = where it is now (mid-jump safe), B = clusters orbit
       +ClusterOrbitDeg 120 x mag x rand 0.6..1.4 (same direction), pitch +-PitchJitterDeg 25 x mag (clamped +-35), radius
       +-35% spread x mag; points orbit their cluster by PointOrbitDeg 140 x mag x rand 0.5..1.5, alternating direction per
       cluster, pitch jitter. The actor jumps lerp(JumpMinCm 10, JumpMaxCm 160, mag) in a random direction pulled back to the
       play-space centre (offset / WanderRangeCm 250), ClampToInset, hover height +-15 cm. JumpDur = lerp(0.12, 0.55, mag),
       never more than 0.8 x gap. Anchors are cleared at take-off.
     - WebTick (EventOnEntityTick): NoteTick; while jumping JumpT += Dt/JumpDur, s = ease-out cubic, ComputePositions(s),
       DrawWeb, actor = lerp(JumpFrom, JumpTo, s); on landing BuildAnchors (regrow). EventMoveStep/EventLureStep overridden
       EMPTY (like the Choir's own movement): base MoveStep/LureStep and the shy PreferredDistance logic no longer move it.
       The constant Web spin is gone (SpinDegPerSec, ShyNearCm/ShyFarCm and AddLine are now unused).
     PIE (editor in background, ~3 fps): 54 points, 354 lines, 8 anchors; recorded loop: jumps at loopT 0.66 (mag 1.0,
     ~155 cm), 7.66 (0.88, ~140 cm), 9.98 (0.54, ~90 cm), 12.33 (0.95); anchors 0 at landing then regrown to 8. At 3 fps the
     11.29/11.46/11.85 notes fell in one tick, so one jump (last note wins); at headset frame rates they fire separately.
     Capture: Docs/progress/E5_weaver_v2_rest.png. [HUMAN] headset look: jump size/speed, how tangled the lines get.
     GOTCHAs: add_component_bound_event fails for an INHERITED component (Voice lives in BP_EntityBase); create
     "EventDispatchers|AssignOnAudioPlaybackPercent" with declaring class AudioComponent instead (it makes the bind node + a
     matching custom event). DSL: Math|Vector|vector+vector is not creatable, use (+ a b) / (- a b); call user functions
     and SetActorLocation with keywords (:Gap, :S, :NewLocation) or the first value goes to self; |Parent:BeginPlay can't
     be written (leave the event out and the parent runs). The editor's Python is older than 3.12: build DSL strings with
     nested f-string quotes outside the editor (json) and load them.
  FACET BREAKS x4 + NEAR CHIME + SOFTER SHAKE (2026-12-06, human: "isolate the first 4 breaks from A4 i like the higher
     pitched sound they have ... duplicates on them all that can be layered for the subpac. on each break, randomly pick one
     of the 4 ... have [the C sound] fade in when the player gets too close to the facet as well and make the intensity of
     the shards shaking lower"). Replaces the single SW_FacetBreak (deleted).
     Cuts from Freesound 204777 (CC0) at 3.86-4.75 / 4.76-6.09 / 6.10-7.13 / 7.14-8.81 s (each starts at a -80 dB gap), 3 ms
     fade-in, 0.12 s fade-out, peak -1 dB -> Audio_Src/SW_FacetBreak1..4.wav. SubPac layers SW_FacetBreakSub1..4 = the same
     cut, 4-pole lowpass 200 Hz + 4 dB low shelf at 80 Hz, peak-normalised to -1 dB (the breaks are bright: below 200 Hz
     they sit ~20 dB under the full signal, hence the normalising). Previews: Docs/sound_previews/Facet_breaks_1-4.mp3 and
     Facet_break_subpac_layers_1-4.mp3.
     BP_Entity_Facet: arrays BreakSounds / BreakSubSounds (Audio, CDO = 1..4), BreakSubVolume 1.0. New function PlayBreak
     (called from StartHop where the single PlaySoundAtLocation was): BreakIdx = RandomIntegerInRange(0, n-1) stored in a
     variable so the break and its sub layer always match, then both PlaySoundAtLocation at HopFrom with ATT_Entity.
     Near chime: AudioComponent NearVoice (SW_FacetFlight, auto-activate off, ATT_Entity). NearAudioTick(Dt) (after
     FlightAudioTick): NearLevel = FInterpTo(NearLevel, Hopping ? 0 : ShakeAmt, Dt, NearFadeSpeed 1.5); above 0.01 it
     Plays once (random start 0..60 s) and SetVolumeMultiplier(NearLevel x NearVolume 0.5); below, Stop. ShakeAmt is the
     existing proximity value (ShakeRadiusCm 110). Shake halved: ShakeCm 4 -> 2, ShakeDeg 14 -> 7 (spin unchanged).
     PIE: hop -> SW_FacetBreak1 + SW_FacetBreakSub1 + flight chime; 60 PlayBreak calls hit all four (21/13/16/10); pawn
     30 cm from the Facet -> ShakeAmt 1, NearVoice PLAYING at 0.5; pawn moved away -> NearLevel 0, STOPPED.
     GOTCHA: in the DSL, (Class|AudioComponent|SetVolumeMultiplier ...) became a VariableSet of the VolumeMultiplier
     PROPERTY (does not change a playing sound); Class|AudioComponent|Play doesn't exist. Use Audio|Components|Audio|Play/Stop
     and create SetVolumeMultiplier with create_node(..., unreal.AudioComponent.static_class()). Array variables:
     add_object_variable(bp, name, cls, None, editor_toolset.toolsets.blueprint.ContainerType.ARRAY).
     [HUMAN] SubPac + headset: are the break layers felt, is the near chime too loud/quiet (NearVolume), is the shake right?
  FACET BREAK SOUND (2026-12-06, human: "play the normal version for now, i wanted the lowpass options so that the player
     can feel it through the subpac. if the normal stem isnt strong enough on the subpac we can layer the lower frequency
     ones"). Source: Freesound 204777 "Breaking Glass" by ngruber, CC0. One break cut from 15.72-17.62 s (clean silence on
     both sides, the most energy under 150 Hz of the later breaks) -> Audio_Src/SW_FacetBreak.wav (mono 48 kHz, 1.9 s,
     5 ms fade-in, 0.2 s fade-out, x0.75 so the mp3's overs peak at -0.9 dB) -> /Game/Sculpt/Audio/SW_FacetBreak (one-shot).
     BP_Entity_Facet.StartHop: PlaySoundAtLocation(SW_FacetBreak, HopFrom = where it shattered, BreakVolume 1.0, ATT_Entity)
     right after the flight FadeIn. PIE (au.Debug.ListWaves just after StartHop): SW_FacetBreak vol 1.00 + SW_FacetFlight
     fading in, next to the SW_FacetGlass bed. [HUMAN] SubPac check: is the break felt? If not, layer the lowpass stem
     (Docs/sound_previews/A4_lowpass_800Hz.mp3 is the whole clip; cut the same 15.72-17.62 s range).
  FACET FLIGHT SOUND (2026-12-06, human picked C1 from Docs/facet_sound_options.html: "use C1, fading it in and out during
     the jump"; no shake loop (B row skipped); the aligned break (A4) is still being chosen, lowpass previews in
     Docs/sound_previews/). Source: Freesound 772279 "Atonal Crystal Chime Texture" by newlocknew, CC0 (public domain).
     Audio_Src/SW_FacetFlight.wav = mono 48 kHz, loudnorm -20 LUFS, 71 s -> /Game/Sculpt/Audio/SW_FacetFlight (looping).
     BP_Entity_Facet: AudioComponent FlightVoice (auto-activate off, ATT_Entity; it rides the actor so it flies with the
     shards). StartHop -> FadeIn(FlightFadeInSec 0.5, FlightVolume 0.8, StartTime random 0..60 s so each hop sounds
     different). FlightAudioTick (after FacetTick) -> FadeOut(FlightFadeOutSec 1.0) once HopT >= 1 - FadeOut/HopSec, so the
     fade ends as the shards land. PIE: StartHop -> FADING_IN; HopT 0.83 -> FADING_OUT; landed -> STOPPED.
     GOTCHA: the DSL resolves Audio|Components|Audio|FadeIn/FadeOut to the wrong class ("Could not connect pin ... to
     self"); create them with create_node(..., unreal.AudioComponent.static_class()). find_nodes' connected_pins are
     PinIDs already (no .pin_id).
  PROJECTOR ASPECT (2026-12-06, human: "the floor projection is still not a square or is being stretched"; VR mirror
     screenshot: green box 742x844 px = 0.88). The 12-02 fix only worked in flat PIE: a probe in VR Preview showed every
     BP size reading (viewport size, viewport/player widget geometry local + absolute) = HMD 1.95, window 1.71 (Win32).
     BP_FloorProjector: new MirrorAspect (0 = auto from the widget geometry, right in flat PIE) used by ApplyLayout for the
     square texture rect and the size clamp; CalibAspect(Dir) on [ (narrower) / ] (wider) in align mode, 1% steps, 0.2%
     with Shift, starts from the auto value; SaveCalib/LoadCalib store it (BP_ProjectorCalibSave.MirrorAspect; old saves
     load 0 = auto). ApplyLayout/SaveCalib/LoadCalib rewritten from DSL (setters on the save object: Class|BPProjectorCalibSave|
     SetX value target). Align-mode help text lists the keys. Flat PIE: ignored outside align mode, 1.01 per step, saved and
     reloaded; the user's ProjectorCalibration.sav was backed up and restored. VR Preview (Quest 2, mirror 1706x996): align
     mode + 13 presses of ] -> MirrorAspect 1.7123; PrintWindow capture of the mirror: green box 1079 x 1079 px (square),
     size/centre kept; saved to ProjectorCalibration.sav. Redo [ ] if the mirror window is resized (e.g. on the projector).
  FACET SHARD OFFSET (2026-12-05, human: "spawn the shards with the same offset logic as the other entities, but not the
     rings"). AddShard now places trunk shards like AddBox: yaw = TmpLookYaw ± LookSpreadDeg, horizontal distance
     random 0.35..1 x the rule's OffsetRadiusCm (Facet row 40), at the sample's height. The DSL binds the rule with
     (bind (r_ent r_kind r_every r_count r_smin r_smax r_off r_dwell r_conn) (BreakSPieceRule rule)), which picks up
     OffsetRadiusCm correctly. Rings stay centred on PrevTrunkPt. FacetTrunkGapCm is now unused. PIE: 12 shards r 15.7..37.7 cm, dz 0,
     yaw within ±22° of the look yaw, side copy == floor copy; ring centroid offset 0.00 (floor and side).
     GOTCHA: a "prune pure nodes by str(node) reachability" pass deleted live nodes (the str of a connected pin's node
     doesn't match find_nodes' str), and the compile still PASSED because unlinked float pins fall back to defaults.
     Fix: delete every non-entry node in the function, then write_graph_dsl from source.
  FACET FLOOR GLASS (2026-12-05, human: "floor-projection shards use the new glass material, the rings face upward like
     before but only on the floor; scale down the facet shards on floor and sculpture"). build_facet_glass.py now also
     builds M_SculptFacetGlass/-Edge: the entity glass with Tint (vector param), per-instance custom data 0 as presence and
     a Glow param instead of the MPC (the pieces outlive the entity), no refraction, brighter body/rim, and
     used_with_instanced_static_meshes ON (GOTCHA: without that flag ISM instances of a new material draw NOTHING in PIE).
     build_facet_sculpt.py puts them on ISM_Facet00..11 (side copies stay marble). PlaceFacetShard(Pos, Rot, Size,
     FloorPos, FloorRot): the floor ISM gets FloorPos/FloorRot, the side ISM Pos/Rot. AddShard passes the same transform to
     both (TmpFacetPos/TmpFacetRot so the random values are drawn once). AddFacetRing: side = finger ring (below), floor =
     flat circle at the ring centre's height, shards tilted RingFloorTiltDeg (55). Sizes: FacetSizeMin/Max 18/45 -> 10/25 cm,
     RingShardSizeCm 22 -> 12. PIE: floor ring dz 0 / normal.z 0.57, side ring 0.00 along the trunk axis; floor capture
     shows icy glass shards (Docs/progress/E3_facet_glass_floor.png, E3_facet_finger_ring_side.png).
     GOTCHA: building/saving the new material in ONE run_python call froze the editor (Not Responding, idle CPU, no
     dialog; had to kill it). Creating, recompiling and saving in separate calls worked.
  FACET FINGER RING (2026-12-05, human: "the ring goes around the trunk like a ring on a finger, its circle's normal =
     the trunk direction"). AddFacetRing now reads the last ISM_Trunk instance's up axis (FacetTrunkISM, stored by
     FacetSetup) into TmpRingAxis, builds the ring frame with MakeRotFromZ(axis) (TmpRingRot) and places RingCount shards
     at PrevTrunkPt + fwd*cos(a)*r + right*sin(a)*r. Shard rotation = Combine(spin ±15, (RingTiltDeg, 0, a+90)) in the ring
     frame; RingTiltDeg default 90 = shards lie flat along the band. PIE check on a sloped segment (axis 0.8,0.6,0.1):
     all 10 shards at exactly r from the centre, 0.00 offset along the axis, shard normals ⟂ the axis.
  FACET SCULPT PIECES (2026-12-05, human: "use the new shard geo in the sculpture; spawn shards ON the trunk, scale by
     proximity, gaze drives how often; when the shards align, a ring of shards around the trunk with radius from how close
     the player was"). Tools/build_facet_sculpt.py adds to BP_SculptureGenerator 12 ISM pairs ISM_Facet00..11 (projection,
     MI_SculptConcrete2S, 1 custom-data float) + ISM_SideFacet00..11 (side view, MI_SculptMarble2S), one SM_MirrorShard each
     (meshes 0,1,2,6,7,10,11,13,16,19,26,33). The shard meshes have ZERO thickness, hence the two-sided MIs (base property
     override) and shards are always tilted so they read from above (projection) and from the side. CDO FacetExtentMap =
     each main component's mesh size (the DSL can't break an FBox). Generator (category Facet): FacetSetup (end of
     BeginPlay; gathers FacetISMs/SideFacetISMs/FacetExtents by component name, adds the side ones to SideCapture's
     show-only list; the floor projector already shows every generator ISM without Side/Trunk/Stem in its name);
     FacetReset (end of ResetSculpture); PlaceFacetShard(Pos, Rot, Size) (random shard mesh, scaled to Size, same transform
     into the side copy, counts toward MaxSculptureInstances). AddShard ("Shard" kind = Facet only) REWRITTEN: gaze factor
     g from ComputeGaze's TmpOpacity → FacetAccum += lerp(FacetRateAway 0.04, FacetRateLook 0.25, g) × dwell mul (capped
     1.5); each whole unit places ONE shard on the trunk at Pt: radial offset FacetTrunkGapCm 2 + 0.3·size, size =
     FacetSize 18–45 cm × TmpDistMul (ScaleNear 1.6 near → ScaleFar 0.5 far = proximity), a fin tilted
     FacetTilt 25–65° about its radial axis, random in-plane spin. DT_PieceRules Facet row now every 1 sample × 1 (the
     accumulator decides). ALIGN EVENT: BP_Entity_Facet.StartHop → generator AddFacetRing(DistCm = participant↔Facet
     distance): RingCount 10 shards around the current trunk point (TmpPt), radius lerp(RingRadiusMinCm 15, RingRadiusMaxCm
     60) over RingDistNearCm 100..RingDistFarCm 350 (closer = tighter ring), tilted RingTiltDeg 55 like a crown, size
     RingShardSizeCm 22 ±20%. PIE (slomo 4, ~7 samples/s): looking ≈ 0.4–0.6 shards/sample vs ≈ 0.1 looking away; align at
     183 cm → ring r 29.9, at 309 cm → r 52.6; side copies match 1:1. Captures: Docs/progress/E3_facet_sculpt_floor.png
     (rings around trunk clusters), E3_facet_sculpt_side.png. GOTCHAS: (a) re-running write_graph_dsl on an existing
     function can leave the OLD node chain behind, hanging off a shared pure getter (not an orphan, but unreachable by
     exec). Cleanup used: delete impure nodes not exec-reachable from the entry, then nodes outside the entry's connected
     subgraph (did this for every Facet/generator function touched this session; both BPs compile clean with
     warnings-as-errors). (b) The editor .log file lags many minutes behind, so new PrintStrings may not show in
     GetLogEntries yet. Check state directly. (c) A paused Level Sequence still writes its bool tracks: tests call
     Director KillSeq, then set FacetActive.
  FACET V3 (2026-12-05, human: "look more like glass; when it moves the pieces split apart and re-form beside/behind the
     player, misaligned; lining them up by looking is the trigger to move on, otherwise it stays still; shake/spin when close").
     LOOK: Tools/build_facet_glass.py → Entities/Materials/M_FacetGlass (unlit translucent two-sided, refraction IOR 1.12,
     ice body BodyI, dispersive Fresnel rim RimI with per-channel exponents, "window band" + sheen streaks + key glints off the
     reflection vector, opacity rises at grazing angles) and M_FacetGlassEdge (EdgeI 2, green-white cut edge). Both read MPC
     FacetColor/FacetPresence/FacetGlow. Assigned per shard component in FacetInit (elements 0 Face / 1 Edge), so the mesh assets
     and M_MirrorFace/M_MirrorEdge are untouched. Builder rebuilds IN PLACE (delete_all_material_expressions leaves orphans, so
     it also deletes each remaining expression).
     BEHAVIOUR (all in BP_Entity_Facet; BP_EntityBase untouched): EventOnEntityTick → FacetTick only; OnEntityBeginPlay's loop
     Completed → FacetInit. FacetTick pins the actor to FacetHome every tick (overrides the base Lure/MoveStep, so it only
     moves when it hops). Alignment is measured along FacetYaw (not the room centre any more); FacetDist is the anamorphic D.
     Aligned (>= AlignTrigger 0.8) + bLookedAt + state Luring/Leading for AlignHoldSec 0.8 → StartHop: HopSec 3.2 smoothstep
     move of home/yaw/dist while Explode = sin(πt) pushes every shard outward (×(1+ExplodeMul 3)), lifts it ±ExplodeUpCm 60,
     spins it 540°×Explode and tumbles fully; at t=1 it is re-formed. PickSpot: new home = participant + HopDistCm 230 (±15%)
     at 90–165° from the old direction, both sides tried, the one farther from the participant after ClampToInset wins; the
     new sweet spot = participant + SweetOffsetCm 130 swung 55–90° SIDEWAYS (both sides, farther wins), so the participant
     always has to walk ~1.3 m; FacetYaw points home → sweet spot, FacetDist = max(dist, MinSweetDistCm 160). Proximity:
     ShakeAmt eases to 1 inside ShakeRadiusCm 110 (full at 40%): position jitter ShakeCm 4 + rotation jitter ShakeDeg 14 and
     in-plane spin SpinDegPerSec 240 (±1 per shard), unwinding to 0 when the participant leaves. TumbleDeg now 40. Glow flashes
     +1.5 during the shatter. Voice pitch via ApplyPitch (CallFunction node created with declaring_class AudioComponent, NOT
     the ambiguous DSL setter). Director: the six <Entity>Active flags are now instance editable (needed to drive them from
     Python tests; the sequence still writes them during a run).
     PIE-verified (desktop, camera teleported): aligned view from the sweet spot = round cracked mirror; aligned + looked →
     "[Sculpt] Facet aligned: shatter + hop" → re-formed 2–2.5 m away beside/behind with alignment 0 and the sweet spot 130 cm
     sideways; second/third hops OK; inside → shake 1, spin builds, unwinds when away; no runtime errors. Off-axis capture:
     glass faces with sheen + glassy edges. NEEDS a headset look (glass brightness, hop speed, how findable the sweet spot is).
     Test harness: scratchpad ftest.py (spawn via Director SyncAll with FacetActive, modes sweet/inside/away/status) +
     AutomationLibrary.take_high_res_screenshot (PIE view → Saved/Screenshots/WindowsEditor). CaptureViewport/CaptureEditorImage
     only see the editor world, and Python can't finish a deferred spawn in the game world.
  TESTING MODE (2026-12-04, human: drive R/P from the controller when testing alone). BP_ExperienceSettings.bTestingMode
     (Settings category, instance editable, DA = false). BP_Lobby.PadTick (called after LobbyTick in EventTick): if
     Director.Settings.bTestingMode → WasInputKeyJustPressed(PC0, OculusTouch_Right_A_Click) → OnRecenter, ..._B_Click → OnPlay.
     FIX (human: buttons did nothing in VR): the project has Enhanced Input DefaultMappingContexts (XRFramework IMC_Default,
     IMC_Hands, IMC_Weapon_L/R, IMC_Menu), so OpenXR (OpenXRInput.cpp BuildActions, per VR session) builds actions ONLY from
     those IMCs and injects them as ACTIONS: raw XR key polling/key events never fire. Now: Sculpt/Input/IA_SculptRecenter +
     IA_SculptPlay (bool), mapped in /Game/XRFramework/Input/IMC_Default (right A Click / right B Click; only the unused
     BP_XRPawn references that IMC; B also still maps to the template's IA_Menu_Toggle_Right, harmless). BP_Lobby: Enhanced
     action events (Started) → PadRecenter / PadPlay (check bTestingMode → OnRecenter / OnPlay); PadTick removed.
     GOTCHAS: DefaultMappingContexts is not reachable from Python (edit Config/DefaultInput.ini + restart instead); new IAs
     don't show in find_node_types but create_node "Input|EnhancedActionEvents|IA_<name>" works; one event node per action.
     PIE: injected IA_SculptRecenter → "[Sculpt] RECENTER", IA_SculptPlay → START. Real buttons = [HUMAN] VR check.
  SEQUENCER DIRECTOR (2026-12-04, human: control the whole run from a Sequencer timeline; ExperienceDurationSec stays the
     length). Director/LS_Experience (Tools/build_experience_sequence.py; re-run safe: syncs the playback range to the DA and
     adds missing tracks, keeps keys; sys.seq_rebuild = True to reseed) possesses the level's Director and has one bool track
     per entity on new Director vars MonolithActive … MurmurationActive (category Sequencer, Expose to Cinematics via
     BlueprintEditorLibrary.set_blueprint_variable_expose_to_cinematics). Seed = the old demo: Monolith 5-115 s, Choir 85-175 s.
     Director rewrite: StartExperience (reset as before, flags false, Phase 1, KillSeq, CreateLevelSequencePlayer(Sequence) →
     SeqActor/SeqPlayer, SetPlayRange(Seconds) 0..ExperienceDurationSec, Play). EventTick Phase 1: ExpTime += dt, SyncAll,
     LeadTick, Finish at ExperienceDurationSec; always CleanupDormant. SyncAll: per type (TmpType = ByteToEnum E_EntityType 1-6;
     the NewEnumeratorN literal names do NOT match the values, don't use them) SyncEntity(bWant = flag): finds the live
     (not Fading/Dormant) entity of that type → spawn via SpawnEntity (old SpawnNext placement: ChooseSpawnAngle away from
     Current, EntityClasses map) / Fading when the flag drops / Luring → Leading when looked at or GameTimeSinceCreation ≥
     LureTimeoutSec + EntityFadeInSec. LeadTick: recorder LeadEntity = the NEWEST Leading entity (also Current), else None.
     CleanupDormant destroys entities that have faded to Dormant (> 3 s old). Finish: all Fading, generator off, KillSeq, Phase 5.
     Removed: SpawnNext, BeginLead, HandOff, HandOffOverlap, OverlapTick (the Phase 2-4 machine). Phases now 0 lobby / 1 run /
     5 done (Lobby logic unchanged). PIE (slomo 2, test keys M 2-20 + 40-60, C 15-50, T 25-35): Cue ON/OFF and Leading lines in
     order, Monolith came back as a new actor, dormant ones cleaned up, run ended at 180 s → lobby. Seed restored after.
  FLOOR VIEW WINDOW (2026-12-02, human: wants the floor projection in a dockable window that stays open between runs, like
     the side view). Projection/EUW_FloorView (black Border > ScaleBox ScaleToFit > Image with M_FloorProjectionUI, a UI
     material sampling RT_FloorProjection, brush 2048²). Built by Tools/build_floor_view.py. Open: right-click > Run Editor
     Utility Widget, drag the tab to the projector display, maximise. NOT DONE: alignment inside the widget. The C-key
     alignment (CalibCenter/CalibSize, save slot ProjectorCalibration) still only lays out the VR mirror window; the widget
     shows the whole square RT fitted to the window.
     UPDATE (same day): FLOOR VIEW ALIGNMENT built into the widget. Tree: CanvasPanel_0 > Background (black Border, fill) +
     FloorView Image (direct canvas child, HitTestInvisible). Graphs (graph DSL): EventTick → ApplyLayout (lazy LoadCalib;
     square image, CalibSize = fraction of window height clamped 0.05..min(1, W/H), centre clamped inside; sets the canvas slot
     position/size from GetCachedGeometry's local size). Overrides: OnMouseButtonDown (drag start + SetKeyboardFocus),
     OnMouseMove (drag), OnMouseButtonUp (save), OnMouseWheel (×1.03, Shift 1.005, about the cursor), OnKeyDown (arrows
     Nudge 5 / Shift 1 unit, Backspace reset). Own save slot "FloorViewCalibration" (same BP_ProjectorCalibSave class) so it
     never fights the VR mirror's "ProjectorCalibration". Controls are always live in this window (no C toggle); press C in
     the game to show the green outline in the image. is_focusable set on the CDO. Tools/build_floor_view.py now refuses to
     recreate the widget unless sys.floor_view_rebuild = True (graphs would be lost). Gotchas: add_function_graph with an
     override name (OnMouseWheel…) creates the override with its real signature; in this widget create_node
     "CallFunction|ApplyLayout" / readback resolve to BP_FloorProjector's ApplyLayout name (readback shows
     Class|BPFloorProjector|ApplyLayout) but the BP compiles clean and the layout runs; setters on another object take the
     value first, target second. Editor-tested: layout + nudge + save; mouse drag/wheel need a human.
     Caveats: editor window chrome (tab strip) stays visible; the RT keeps the last frame between runs; editor only.
  MULTI-ENTITY PIECES + MARBLE SIDE VIEW (2026-12-02, human: "clear cut off from monolith to choir even though I was looking
     back and forth"). Pieces used one entity per sample (recorder LeadEntity, else GazeEntity), so the overlap only ever
     built the Choir. New generator fn AddOtherEntities(bDwell), wired after AddPieces in AddSample (create_node +
     connect_pins, AddSample's DSL readback is lossy): for every BP_EntityBase with bLookedAt and Presence > 0.3 whose type
     differs from the sample's entity (TmpMainName string), TmpEntity = that type → AddPieces (same rules, gaze opacity, dwell).
     PIE: Choir leading, camera turned to the Monolith → boxes 173 → 177.
     SIDE VIEW now has its own copies: ISM_SideTrunk (Cylinder), ISM_SideKnot (Sphere joints), ISM_SideBox, ISM_SideOrb, all
     scene-capture-only with M_SculptMarble (unlit opaque procedural marble: world-space value-noise veins + fake key/sky light
     from the normal; VScale 0.05, Bright 1.2). Built by Tools/build_side_marble.py. SyncSideCopies (end of SideViewTick)
     mirrors new ISM_Box/ISM_Orb instances 1:1 and ISM_Trunk segments with X/Y scale × SideTrunkMul (CDO 4 → 12 cm with
     TrunkThicknessCm 3) plus a knot sphere at each joint; clears the copies when the source counts drop (ResetSculpture).
     Stems (bubble branches) are not copied. SetupSideView shows only the Side ISMs (bSideShowPath, now CDO true, gates trunk +
     knots). Floor: FloorCaptureFilter now removes every generator ISM whose name contains Side/Trunk/Stem (GetComponentsByClass
     + GetObjectName; the projector's node DB didn't list the new component getters). Copies don't count toward
     MaxSculptureInstances. Capture: Docs/progress/SideView_marble.png. [HUMAN] VR run.
  PROJECTOR ALIGNMENT FIX (2026-12-02, human: "the box is not a square"): in VR Preview Viewport|GetViewportSize returns the
     HMD render size (3648x1872, aspect 1.95), not the mirror window (2000x1168, 1.71), so the square texture rect came out
     ~0.88 wide:tall. ApplyLayout / CalibTick / CalibWheel / CalibNudge now use
     UserInterface|Geometry|GetLocalSize(Viewport|GetViewportWidgetGeometry) (the PIE/mirror window in DPI-scaled Slate units)
     and DragBegin / CalibTick / CalibWheel use Viewport|GetMousePositiononViewport (same units; no ok flag, the wheel treats a
     cursor outside 0..size as 'zoom about the centre'). Nudge steps are now 5 / 1 Slate units. The outline itself was already
     right (playspace 457.2 x 457.2 cm, RT ortho width = max(W,D) x ProjectionScale). PIE-tested: max size clamps at 1.0, a
     300-unit nudge moves the centre 300/1958 (1219 px / 0.62 DPI scale). Python can't read FGeometry (get_local_size gives 0
     from Python), test through the BP. The existing saved calibration keeps its height and centre; [HUMAN] re-check in VR.
  9. FUTURE (human): change the VISUALS of the floor projection (look/style of the painting). Discuss before E8.
     (Partly started: pieces now use the entity materials, see above.)
  8. FUTURE DISCUSSION: how participant behaviour maps onto the construction of the sculpture (currently: floor pos → XY, time →
     height, lead/gaze entity → piece kind, dwell → bigger/more). Revisit with the human before E8.
- 2026-12-02 HEADSET TEST #1 (human, VR Preview via Link, 15:43): full piece ran, per the log: START → Monolith emerging 4.7 s → leading
  9.5 s → HandOff/Choir 79.5 s → leading 86 s → complete 180 s; spectator mode accepted (SetSpectatorScreenMode(6)); 10 dwell taps;
  no BP errors; 10-bit swapchain unsupported → 8 bpc (relevant to fog banding). BUT the PlaySpace floor/edges had ZERO scale and fog
  density 0 in that run: the level's construction script had run while the DA was broken, and PIE copies the editor world without
  re-running construction. FIX: BP_PlaySpace EventBeginPlay now calls BuildSpace() (rebuilds from the DA every Play); verified floor
  4.572, void 200, fog 0.04 in PIE. Headset feedback from the human: see Questions/answers below.
- 2026-12-02 FIX: DA_ExperienceSettings had reloaded with almost all values 0 after the editor restart (see §7 note). Restored all 56
  values explicitly into the DA (demo values 180 s / lead 70, fake off, autostart on, sequence [Monolith, Choir]), zeroed the class
  CDO so nothing depends on it. Sanity PIE: bounds ±228.6, Monolith leads, no errors.
- 2026-12-03 E4 Murmuration (lean, GPU): Entities/BP_Entity_Murmuration (EntityType Murmuration, Body cleared). ISM "Flock": 1100
  tiny flattened cubes (1.8 cm) in a 14 cm ball (BuildLook), bounds_scale 40 (WPO moves them ~1.3 m). M_FlockShard (unlit masked,
  two-sided, Intensity 9): WPO = Lissajous attractor (sin t, sin(1.37t+1.3), 0.45 sin(0.83t+0.7)) × FlockAmpCm 130 with
  t = Time × FlockSpeed 0.6 − PerInstanceRandom × FlockLag 0.8, + per-instance jitter 4 cm. Each shard trails the path by its
  own lag, so the flock folds as a ribbon (lag 2.2 looked like a uniform box). Zero per-tick BP cost. Fast and never waits: speed 160,
  PreferredDistance 400 (MoveStep never waits inside the room), Lure 1.0, hover 190; buzz haptics (0.23 s / 0.06 s, freq 1.0, amp
  0.3). Voice Tools/gen_murmur.py → SW_MurmurHiss (900 high-frequency grains, 2 density swells/loop, airy bed). Pieces: DT row
  Murmuration = tiny Orbs (0.8–1.8 cm, ×4 per sample, no stems), i.e. dust clouds, no generator change. EntityClasses[Murmuration] set.
  Capture: Docs/progress/E4_murmuration.png. Demo sequence untouched; generator not modified (no sanity re-run needed).
- 2026-12-03 E5 Weaver (lean): Entities/BP_Entity_Weaver (EntityType Weaver, Body cleared). "Web" SceneComponent (spins
  SpinDegPerSec 4) with ISMs Lines (cylinders, M_GlowSolid Intensity 4) + Points (1.6 cm spheres). BuildLook: ClusterCount 3 clusters
  (centres within ClusterSpreadCm 75), 18 points each within ClusterRadiusCm 38; a line between EVERY pair closer than MaxLinkCm 42
  (plexus); AnchorCount 6 long anchor threads (180–380 cm) from random points into the dark. Shy: EventOnEntityTick reads the
  recorder's LastSample.bDwelling → PreferredDistanceCm = ShyNearCm 90 when the participant stands still, ShyFarCm 260 when moving.
  Speed 40, Lure 0.5, hover 165; haptics single soft ticks (2.3 s / 0.02 s, freq 0.7, amp 0.3). Voice Tools/gen_weaver.py →
  SW_WeaverPlucks (8 sparse plucked notes, D minor pentatonic, wrap-around). Generator: NEW AddThread (segment on ISM_Stem from the
  current point to a random earlier trunk instance if its distance is within ScaleMin–ScaleMax×Mul) + "Thread" case; DT row Weaver
  (Thread, every 3, 20–160 cm, dwell ×2). GetInstanceTransform outputs bind as (xf ok). EntityClasses[Weaver]. Test:
  Docs/progress/E5_weaver_and_threads.png (web + anchors; threads on the projection), shy 90↔260 verified, demo sanity OK.
- 2026-12-03 E3 Facet REWORK (human: "should look like shards of glass from a broken mirror, not flat long rectangles"):
  Tools/gen_mirror_shards.py shatters a round mirror (R 60 cm: impact point, 11 radial cracks, 2 jagged ring cracks on a SHARED
  jittered lattice so pieces tile exactly, some quads split into slivers) → 37 OBJs (each centred, flat, material groups Face/Edge;
  NO `g` lines or Interchange splits each OBJ into separate Face/Edge meshes) + manifest.json (home centroids) in Mesh_Src/MirrorShards
  → imported to /Game/Sculpt/Entities/Meshes/MirrorShards/SM_MirrorShard_00..36 (Interchange flips OBJ Y, so homes use −y). Materials
  M_MirrorFace (additive two-sided glass: FacetColor × (FaceBase 0.05 + Fresnel³ × GlintStrength 1.4)) and M_MirrorEdge (bright outline,
  EdgeIntensity 6), both × MPC FacetPresence × FacetGlow (new MPC_Experience params, so 1 write/tick, not 74 MIDs). Assign mesh
  materials with `StaticMesh.set_material(i, m)` (editing static_materials structs edits copies!). BP_Entity_Facet: ShardMeshes /
  ShardHomes arrays on the CDO; OnEntityBeginPlay spawns one StaticMeshComponent per shard (Game|AddComponentbyClass + cast) with random
  depth/phase; PlaceMirror(Align, Time, Yaw) each tick: local (depth, home.y·k, −home.x·k) rotated by yaw toward the room centre,
  rotation = Combine(Combine(pitch −90, tumble), yaw), scale k. Old bar shards/PlaceShards removed. Result:
  Docs/progress/E3_facet_mirror_aligned_vs_side.png (aligned = cracked round mirror; side = scattered fragments).
- 2026-12-03 E3 Facet: Entities/BP_Entity_Facet (EntityType Facet, Body cleared). 40 shards (ISM "Shards", flattened cubes with
  M_EdgeGlow additive, FaceFill 0.08, Facet colour) forming a solved BURST in the local YZ plane (angle i·360/N ±10°, radius
  BurstInner 6 + len/2, length 25–85, width 3–11, thick 0.6). ANAMORPHIC: each shard is pushed along local +X by a fixed random
  depth (±ScatterDepthCm 90) and scaled/positioned by k = (D − depth)/D (D = SweetSpotDistCm 260), so from the sweet spot (actor + X·D)
  it reads as one shape and from anywhere else it's a cubist scatter. Alignment = clamp((dot(dir to participant, +X) − cos
  AlignConeDeg 18)/(1 − cos)) (instance-editable, category Entity). PlaceShards(Align, Time) (UpdateInstanceTransform per shard per
  tick) adds tumble = TumbleDeg 70 × (1 − Align) × sin(TumbleHz 0.18 …), Intensity = 8 × (1 + AlignedIntensityBoost 2 × Align),
  voice pitch = 1 − DetuneAmount 0.04 × (1 − Align), i.e. glassy tones that resolve in tune when aligned. Voice Tools/gen_facet.py →
  SW_FacetGlass (struck-glass partials 1/2.32/4.25/6.63 on E5/B5/F#6). Personality: slow (25), Lure 0.2, PreferredDistance 200,
  hover 160; sparse ticks haptics (0.9 s / 0.03 s, freq 0.9, amp 0.25). Generator: NEW AddShard (flat thin box on ISM_Box,
  random rotation, length smin–smax, width 18%) + "Shard" case; DT row Facet (Shard, every 2, ×2, 20–60, radius 40, dwell ×1.6).
  EntityClasses[Facet]. Tests: Docs/progress/E3_facet_aligned_vs_side.png (aligned = 4-point burst, side = scatter); off-axis
  alignment 0 → shards tumble, pitch 0.96; demo sanity OK. FIX: the shard plane now turns every tick to face the PLAY-SPACE CENTRE
  (Shards relative yaw = atan2 toward centre), and alignment is measured along that axis. The sweet spot is always toward the middle of
  the room (SweetSpotDistCm now 200), so it is reachable wherever the Facet drifts. Verified with a Facet at the side wall:
  Docs/progress/E3_facet_aligned_from_centre.png (align 0.99 from the centre).
- 2026-12-03 E2 Tendril (human asked to keep building entities before the headset test; feature freeze overridden; demo sequence
  untouched): Entities/BP_Entity_Tendril (EntityType Tendril, Body cleared). ISM Strands (14 helix strands × 18 cylinder segments,
  radius 6–24 cm flaring ×1.6 downward, 1.2–2.4 turns, 150 cm tall from +60, thickness 2.2 cm tapering) + Nodes (2.6 cm orbs every
  5th segment, staggered per strand). M_StrandGlow: unlit additive, Intensity 9, WPO coil sway = (sin, cos, 0)(Time·TwistSpeed 1.2 +
  (WorldZ − ACTOR Z)·TwistFreq 0.04) × TwistAmountCm 6. Use ActorPositionWS, because ObjectPositionWS is PER-INSTANCE on ISMs and
  breaks strands apart. RotateAboutAxis variant failed to compile. Curious behaviour: EventOnEntityTick swings PreferredDistanceCm
  between CuriousFarCm 230 and CuriousNearCm 60 over CuriousPeriodSec 9 (approach, then dart away). Speed 85, LureSpeedFactor 0.8,
  hover 140. Haptics: rolling (period 1.6, on 0.8, freq 0.15, amp 0.4). Voice: Tools/gen_tendril.py → SW_TendrilSweep (220 random-
  phase partials on the 1/16 Hz grid, Gaussian log-band sweeping 320↔2600 Hz twice per loop). Generator: NEW AddBranch (BranchSegments 4
  curling stem segments, yaw jitter ±OffsetRadius°, pitch +10° per step, 2.5 cm node at the tip) + "Branch" case in
  SpawnRulePieces; DT_PieceRules row Tendril (Branch, every 2, len 20–45, bend 35, dwell ×1.5). EntityClasses[Tendril] set. Tests: PIE
  capture Docs/progress/E2_tendril_game.png (matches the reference), branches top-down E2_tendril_branches_top.png (45 trunk / 412 stem /
  103 orb in ~15 s), demo sanity run OK (Monolith leading, no errors). GOTCHA: a freshly edited material shows GREY (default) while
  shaders compile. Wait ~30 s before judging a capture; grey that stays grey means a compile error.
- 2026-12-03 D8 (agent part): demo values saved: ExperienceDurationSec 180, LeadDurationSec 70 (instead of 45 so two leads fill the
  3 min; full piece stays 420/60), bAutoStart on, fake off. Full fake run, no runtime errors: START 0 → Monolith emerging 4.5 s →
  leading 15 s → HandOff + Choir emerging 85 s → leading 95 s → HandOff 165 s → "Experience complete" 180 s, generator stopped.
  4030 instances (trunk 414, boxes 416, orbs 1600, stems 1600; cap 6000). Final projection: Saved/Demo/demo_final_projection.png
  (+ Docs/progress/D8_demo_final_projection.png, D8_demo_sculpture_34.png). DEMO CHECKLIST written in §9. Remaining: [HUMAN] run.
- 2026-12-03 D4: Entities/BP_Entity_Choir (child of EntityBase, EntityType Choir, Body mesh cleared). "Cloud" SceneComponent root
  with ISMs SmallOrbs (55, 3–8 cm, M_GlowSolid Intensity 4), BigOrbs (6, 18–34 cm, NEW M_FresnelRim: unlit ADDITIVE, Colour ×
  Fresnel^RimExponent 3 × Intensity 6 × Presence, i.e. dark core and amber rim), Dust (120 × 1.2 cm, Intensity 2), placed by BuildLook
  (construction) as random unit vectors × radius (Cloud 65 / Dust 110, vertical squash 0.75), LookStream seed +20.
  EventOnEntityTick: presence to all three, bob Z = BobAmpCm 9 × sin(BobHz 0.35), slow yaw SpinDegPerSec 8. Personality: speed 70,
  PreferredDistance 110, LureSpeedFactor 0.6, hover 150; haptic taps: period 0.37, on 0.04, freq 0.8, amp 0.35. Voice: Tools/
  gen_choir.py → SW_ChoirPad (16 s loop: detuned A3/C4/E4/B4 chord on a 1/16 Hz grid, "ah" formant shaping, slow breath, 9 bell
  plinks with wrap-around placement). EntityClasses[Choir] set, so the Director now runs Monolith → Choir. PIE capture
  Docs/progress/D4_choir_game.png; bob/spin/voice verified. NOTE: the Director's StartExperience destroys all entities, so for
  isolated entity tests set bAutoStart=false first.
- 2026-12-03 D7: haptics, procedural instead of HFX curve assets. BP_EntityBase.UpdateHaptics(Dt) (in Tick): a clock mod
  HapticPeriodSec; "on" while clock < HapticOnSec AND State is Emerging/Luring; sends SetHapticsByValue (Game|Feedback|
  SetHapticsbyValue, both hands) ONLY on on/off transitions (so entities don't fight), amplitude = HapticAmplitude × Proximity ×
  Presence. Base defaults = Monolith "short square pulses on the beat": period 0.6, on 0.08, freq 0.25, amp 0.6 (category Haptics,
  per-entity overridable). Recorder.CheckDwellHaptic (start of TakeSample): rising edge of bDwelling → pulse DwellHapticAmp 0.25 @
  DwellHapticFreq 0.5 for DwellHapticSec 0.15 (timer → StopDwellHaptic). PIE: one "[Sculpt] dwell pulse" when standing; the entity
  clock cycles while Luring. [HUMAN] D7 check: feel the Monolith pulses while it lures/emerges (stronger when closer) and a soft
  tap when you stop walking.
- 2026-12-03 D6: Monolith sound. Tools/gen_drone.py (numpy, offline) → Audio_Src/SW_MonolithDrone.wav (16 s seamless loop: 50/50.25 Hz
  sub beating + band-limited 150 Hz saw (octave+fifth, 7 harmonics, 1/k^1.6 roll-off), 0.25 Hz pulses, −3 dBFS) → imported as
  /Game/Sculpt/Audio/SW_MonolithDrone (looping) + ATT_Entity. Instead of a MetaSound: a pre-rendered loop driven by an AudioComponent
  is reliable now and keeps the Presence/Proximity/Leading inputs. MetaSound or the AI stems (E7) can replace it later.
  BP_EntityBase got a "Voice" AudioComponent (ATT_Entity, auto-activate, volume 0) + UpdateVoice(Dt) in Tick: Proximity = 1 −
  dist/EntityProximityRangeCm (400); volume = Presence × (VoiceIdleLevel 0.7 → 1 by proximity) × (VoiceLeadingBoost 1.2 if Leading);
  logs once per second when bLogSamples. Children set Voice.sound (Monolith → SW_MonolithDrone, via SubobjectDataSubsystem on the
  child's Voice_GEN_VARIABLE). PIE log: vol 0.81 @ 257 cm → 0.87 @ 170 cm → 1.13 when Leading @ 80 cm. Node id gotcha: use
  `Class|AudioComponent|SetVolumeMultiplier :VolumeMultiplier` (the `Audio|Components|Audio|` one targets SynthComponent).
  [HUMAN] D6 check (in the headset + SubPack): is the Monolith felt in the chest, and does it get louder as you approach?
- 2026-12-03 D5: Director/BP_ExperienceDirector (placed in L_Experience). Phases: 0 idle → (bAutoStart, first Tick) StartExperience
  (destroy entities, ResetSculpture, generator Running, recorder StartTime=now + LeadEntity None, Phase 1) → after StartDarknessSec
  SpawnNext (class from Settings.EntityClasses[type], at an inset-clamped point EntitySpawnDistanceCm from the participant, State
  Emerging) → Phase 2 until Luring AND (looked at OR LureTimeoutSec) → BeginLead (Leading, recorder.LeadEntity, fake LeadTarget)
  → after LeadDurationSec HandOff (Fading, next entity, or Phase 4 hold) → at ExperienceDurationSec Finish (all Fading, generator
  stops, "[Sculpt] Experience complete", Phase 5). Keyboard R → StartExperience (EnableInput on BeginPlay). A missing class logs a
  WARNING and holds (Choir currently). New settings: EntityClasses (map E_EntityType → BP_EntityBase class; Monolith set),
  StartDarknessSec 5, LureTimeoutSec 10, EntitySpawnDistanceCm 200, bAutoStart. Test (fake, duration 60, lead 20): START 0 s →
  Emerging 4.6 s → Leading 14.6 s → HandOff 34.6 s → WARNING Choir → complete 60 s; restart cleared 579 instances. Final projection:
  Docs/progress/D5_director_run_projection.png. NOTE E_EntityType internal names are NewEnumerator1 (None) … 7 (Murmuration);
  E_EntityState are NewEnumerator0 (Dormant) … 5 (Fading). Key node: `Input|KeyboardEvents|R` (create_node + connect "Pressed").
- 2026-12-03 D3b: Monolith finished to match the reference + moodboard. BP_EntityBase got overridable hooks OnEntityBeginPlay /
  OnEntityTick(Dt) (called at the end of base BeginPlay/Tick; children implement them as events named
  `EventOnEntityBeginPlay` / `EventOnEntityTick` in their EventGraph, not as function graphs). M_EdgeGlow is now ADDITIVE (edges
  bright + FaceFill 0.03 faint faces). New M_GlowSolid (unlit, masked by Presence, Intensity 12). Monolith BuildLook: 6–9 blocks,
  45% interlocking slabs (12–22 cm thick, 55–95 cm) else cubes, 15% vertical overlap; LightBar (5 cm wide, 60% of stack height,
  centred); 8 Satellites (7–12 cm solid cubes, radius 60–110 cm, positions snapped to a 15 cm grid) under SatelliteRoot, spun by a
  RotatingMovementComponent (SpinDegPerSec 6, UpdatedComponent = SatelliteRoot). Colour from Settings.EntityColors[EntityType] and
  Presence pushed every tick via Set*ParameterValueOnMaterials (no manual DMIs, because the MID setter ids clash with the MPC ones).
  PIE capture: Docs/progress/D3b_monolith_game.png (emerged → Luring, presence 1). Satellites aren't an NS_ Niagara system (rule:
  cheaper, deterministic). Optional floor reflection deferred to E8.
- 2026-12-02 D3a: Entities/Materials/M_EdgeGlow (lit dark BodyColor, emissive = Color × saturate(1 − min-edge-UV/EdgeWidth)
  × Presence × Intensity 6) + Entities/BP_Entity_Monolith (child of BP_EntityBase; EntityType Monolith; MoveSpeed 30, Hover 120,
  PreferredDistance 170, WaitPatience 15, LureSpeedFactor 0.25). ISM "Blocks" (cube, M_EdgeGlow) built in BuildLook() (wired
  from the construction script): 5–7 blocks stacked from the floor (W/D 40–85, H 25–55 cm, jitter ±8, yaw 0/90, LookStream seed
  +10). Look params are instance-editable (category Look). Editor capture: Docs/progress/D3a_monolith.png.
  REVISED after the human's reference sheet: M_EdgeGlow is now UNLIT, MASKED, TWO-SIDED (opacity = edge mask, i.e. hollow
  wireframe; EdgeWidth 0.025, Intensity 8, FaceFill 0); blocks are cubic (W/D 35–65, H 35–62) with ±20 jitter; the inherited grey
  Body has its mesh cleared in the Monolith only (via SubobjectDataSubsystem → the child's Body_GEN_VARIABLE). Capture:
  Docs/progress/D3a_monolith_v2.png.
  Gotcha: vars added with add_member_variable start at 0. Set CDO defaults right after adding (done for all others before).
- 2026-12-02 D2b: BP_EntityBase finished. UpdatePresence (Emerging ramps Presence 0→1 over EntityFadeInSec → auto State=Luring
  + BroadcastState; Fading 1→0 over EntityFadeOutSec → Dormant; Body hidden at 0), LureStep (drift at MoveSpeed×LureSpeedFactor
  0.35 to PreferredDistance from the participant, clamped), IsLookedAt (camera forward · dir ≥ cos GazeConeDeg), UpdateGaze →
  recorder.GazeEntity = EntityType while looked at, back to None (via NoneEntity var) when not, EnsureRecorder (lazy pawn
  lookup). Tick dispatch by State. Settings EntityFadeInSec/OutSec 3. PIE: presence 0.46 @1.4 s → Luring @≈3 s, gap 150 cm,
  gaze set/cleared, Fading → Dormant + hidden. Setting a user enum from DSL: use the internal name literal
  ("NewEnumerator2" = Luring, 0 = Dormant; E_EntityState pins are NewEnumerator0..5 in display order). Jitter not used yet.
- 2026-12-02 D2a: Entities/BP_EntityBase (Actor + grey cube Body). Vars: EntityType, State, Presence (category Entity,
  instance-editable); personality MoveSpeedCmPerSec 45, Jitter, PreferredDistanceCm 150, WaitPatienceSec, HoverHeightCm 160,
  ArriveRadiusCm 20 (per-entity BP defaults, children override). GetParticipantLoc (tagged fake, else camera), PickWaypoint
  (random in GetInsetBounds via RandomStream seed+2, blended 50% toward center when the participant is >60% out, then
  ClampToInset, hover Z), MoveStep (Leading: waits if participant > PreferredDistance×1.5, else steps toward target, clamped),
  OnStateChanged dispatcher + BroadcastState(). FakeParticipant.LeadTarget now instance-editable.
  **D2b left:** Luring drift + pulse, Emerging/Fading presence ramps (dynamic material + Niagara/audio later), Jitter,
  IsLookedAt(GazeConeDeg) → recorder GazeEntity, a setter that changes State + broadcasts.
- 2026-12-02 D1: Projection/BP_FloorProjector (SceneCapture2D BP, placed in L_Experience) + RT_FloorProjection (RGBA8,
  resized to ProjectionRTSize at BeginPlay). BeginPlay: above PlaySpace center + ProjectionOffsetCm at
  ProjectionCaptureHeightCm (new, 1000), pitch -90, yaw ProjectionYawDeg, ortho width max(W,D)×ProjectionScale, show-only =
  generator's ISMs, capture every frame, Spectator Screen → Texture(RT). PIE: exported RT shows only the sculpture on black,
  full play-space width (Docs/progress/D1_floor_projection_RT.png). The spectator screen itself is only testable in VR Preview.
- 2026-12-02 C3: Sculpture/BP_SculptureGenerator (placed at origin in L_Experience). ISM_Trunk/Box/Orb/Stem (ISM, not HISM),
  all VisibleInSceneCaptureOnly (setting bSculptureVisibleInViewport flips it), no collision/shadows, M_SculptureHeight
  (unlit; MPC SculptureBaseZ/HeightCm ramp dark blue → periwinkle → warm white; params BaseColor/MidColor/CrownColor/
  EmissiveStrength). AddSample: Z = clamp(t/Duration)×SculptureHeightCm, XY = FloorToSculpture; trunk segment when ≥
  TrunkMinSegmentCm, thickness × (1−0.6t); pieces from DT_PieceRules row = EnumToString(Lead, else Gaze): Monolith → Box
  (grid yaw 0/90, every 2 samples), Choir → 2 Orbs on Stems per sample; dwell × DwellMultiplier; MaxSculptureInstances cap;
  ResetSculpture(). The recorder calls Generator.AddSample directly (and still fires OnSample). New settings: TrunkThicknessCm 3,
  TrunkMinSegmentCm 4, StemThicknessCm 0.6, bSculptureVisibleInViewport. bLogSamples now defaults to false.
  PIE test (duration 60, fake participant, lead Monolith then Choir): Docs/progress/C3_sculpture_top.png + _34.png.
- 2026-12-02 C2: Dev/BP_FakeParticipant (tag FakeParticipant). The recorder SPAWNS it at PlaySpace center when
  bUseFakeParticipant and none exists, so nothing needs placing. Tick: pause chance/sec → pause 1–4 s; else Walk → optional
  PullToLead (LeadTarget actor var, for D2/D5) → Step: heading noise × sqrt(dt), ClampToInset, turn toward center ±45°
  at the edge, debug trail (FakeDebugTrailSec). Settings Fake*. PIE 21 s: wandering path, max 176 cm from center
  (inset 183.6), 44 dwelling samples. Flag off: no fake, camera sampled.
- 2026-12-02 C1: BP_TraceRecorder. BeginPlay finds BP_PlaySpace, source = first actor tagged "FakeParticipant" if
  bUseFakeParticipant, else the player camera manager. Looping timer 1/SampleRateHz → TakeSample → ProcessSample(Loc):
  floor pos (PlaySpace.WorldToFloor), head height, velocity, dwell, makes S_TraceSample, ring buffer (TraceRingBufferSize
  600), OnSample dispatcher, log if bLogSamples. LeadEntity/GazeEntity are vars (category Trace) for the Director and entities
  to set. PIE: ~10 samples/s, dwell true after 1.2 s, buffer capped (tested with size 5).
- 2026-12-02 B2: BP_SculptPawn built FRESH (Pawn: VROrigin, Camera lock-to-HMD, MC_Left/MC_Right, TraceRecorder stub)
  instead of duplicating BP_XRPawn. The template pawn is wired into hand anims, grab, menu and teleport, so this is safer.
  It's walking-only by construction, with no controller visuals. BeginPlay: SetTrackingOrigin Floor; without HMD, camera z =
  DesktopEyeHeightCm (new setting, 165). GM_Sculpt (pawn) set as L_Experience's GameMode override; PlayerStart_Center
  at origin; L_Experience = EditorStartupMap + GameDefaultMap. PIE: pawn at (0,0,0), camera z 165, no BP errors.
- 2026-12-02 B1: L_Experience (PPV_Global: manual exposure, bloom 0.8, grain 0.15, vignette 0.3; PlaySpace at origin).
  BP_PlaySpace: Floor/VoidFloor (M_Floor), 4 edges (M_DebugBounds, bShowDebugBounds), Fog component (FogDensity/FogColor/
  bUseVolumetricFog), built in BuildSpace(); GetBounds/GetInsetBounds/ClampToInset/WorldToFloor/FloorToSculpture tested.
  New settings: FogColor, VoidFloorSizeCm 20000, DebugLineWidthCm 2. Width 600 test passed (capture), reverted.
  Note: post-process look values live on PPV_Global, not in the DA (tuned in the level).
- 2026-12-02 A4: E_EntityType, E_EntityState, S_TraceSample, S_PieceRule (human), BP_ExperienceSettings (25 vars) + DA + MPC_Experience. PIE test printed SpaceWidthCm=457.2, FogDensity=0.04 from the DA (test BP deleted).

**Template for the wrap-up rewrite:**
```
Session budget: <% reported> → <budget>
IN PROGRESS: <step or none>  (if not none: what's done, what's left, what's uncommitted)
Last session summary: <2–4 lines>
Next step: <id + first concrete action>
Gotchas: <anything that cost time; exact node/API names discovered>
Questions for human: <...>
[HUMAN] actions waiting: <...>
```
