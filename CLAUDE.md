# Endeavor — project memory

Read this first in every session. It is the short, current state of the project; docs/ has the long form.

## What this is
A Roblox experience ("Endeavor", universe 10773835758) with two places:
- **Endeavor** (start place 120490278050491, built from `default.project.json`): permadeath, always-on PvP open world
  in a ruined cyberpunk megacity. Melee combat inspired by Cursed Gear (flickering cursed energy / Black Flash,
  cybernetics, raids, devour) and Deepwoken (posture, parry, feint, stat-gated skills). Destruction & salvage,
  hideouts with wear/repair/upgrade economy, raids on compounds.
- **Front** (place 81481823786216, built from `war.project.json`): the war world. Cold War era, TTK/Tarkov-style
  simulated firearms, factions Union vs Pact, a moving hill, global ever-tipping ticket scales, recruits ordered from a
  conduit's locker, permadeath recruits whose gear drops damaged, entrenching, staged structures, artillery.
Conduits "tap in" from Neural Net terminals in Endeavor and are teleported to the Front; the profile (ProfileStore,
DataStore `ConduitCharacter_v2`) is shared by both places.

This codebase is yours: what it's for and how it's built are your call, and you'll keep building on it.

The owner, Andy (Roblox: Kinslauer), is a player, not a programmer. Andy gives short directions, often mid-round, and
comes back later to test; nobody watches each step. Claude makes everything: code, models, animations, sounds,
uploads, publishing. The kickoff prompt for a new session is `docs/prompts/fable-5.2-kickoff.md`.

## Layout
- `src/shared` → ReplicatedStorage.Shared (Config = every tunable; Weapons, Armor, Cybernetics, Skills, Items, Props,
  Firearms, Hideout, Remotes, Assets = every uploaded model id). `src/common` → ServerScriptService.Server.Common in both
  places (Net, PlayerData, ProfileStore, Recruit, ModelAssets = asset loader/cache/spawner). `src/server` = Endeavor systems, `src/war/server` = Front systems, `src/client` and
  `src/war/client` = the two clients (one LocalScript each).
- Every client->server remote goes through `Net.On` (rate limit + arg types). Clients only send intent.
- Entry points (`Main.server.lua`) wrap everything in pcall and print `STARTUP FAILED: ...` on error.
- Docs: `README.md` (features + controls), `docs/LORE.md` (the canon: check every addition against it), `docs/DESIGN.md`, `docs/systems/destruction-and-salvage.md`,
  `docs/maps/*.png` (generated top-down maps), `vendor/combat-system` (reference code the combat was ported from).

## How to work
- Tools live outside the repo in this cloud env: Luau CLI at `/home/user/scratch-luau/{luau,luau-compile,luau-analyze}`,
  Rojo at `/home/user/scratch-rojo/rojo`. If missing: Luau from github.com/luau-lang/luau releases (luau-ubuntu.zip),
  Rojo 7.5.1 linux zip from github.com/rojo-rbx/rojo releases.
- **Check code**: `tools/check.sh` (parse, selene lint, luau-lsp type check of both places against `tools/lint/luau-baseline.txt`,
  StyLua report; publish.sh runs it first and stops on a failure). A new type error fails; old untyped-code findings are in
  the baseline (refresh with `tools/check.sh --update-baseline` only after reading what is new). `tools/lint/setup.sh`
  fetches selene 0.30.0, StyLua 2.6.0, luau-lsp 1.70.1 into /home/user/scratch-lint. selene cannot fetch its Roblox API
  itself here (its TLS does not trust the proxy), so `tools/lint/roblox.yml` is committed. StyLua (`stylua.toml`) is not
  applied to the whole tree, because other sessions push to the branch; format the files you write or rewrite.
- **Smoke tests (no Roblox needed)**: `python3 tools/smoke/gen.py [tools/smoke/{scenario,war,stress,client}.lua] > /tmp/x.lua && luau /tmp/x.lua`.
  `scenario` = Endeavor end to end (510 checks), `war` = Front (151), `warclient` = the Front client plays the first link's stages, the screen, the controls, the gun in the view, its code-made animation and the fingers (67), `stress` = budgets under load (5), `client` = the
  Endeavor client boots + movement, dodge, animation, guard, air and handling checks (60). They run the real scripts against a small mock of Roblox (`tools/smoke/mock_prelude.lua`);
  the mock is lenient about property names, so a real-Roblox error can still slip through.
- **Real-server check**: Open Cloud Luau execution runs a script on a real server of the published place:
  `python3 tools/realserver/run_luau.py <placeId> script.lua` (POST `.../luau-execution-session-tasks`, poll, print
  `/logs`). Scripts do NOT run on their own there (workspace is empty), so the start check is
  `python3 tools/realserver/startcheck.py > /tmp/start.lua` (Main's startup as a task) then run_luau on it: expect
  `startup ok true` and `warnings 0`. Use run_luau to reproduce errors too.
- **Publish**: `ROBLOX_API_KEY=... ROJO=/home/user/scratch-rojo/rojo tools/publish.sh [endeavor|front|all]`.
  The key is an Open Cloud key the user created (Place Management: Write + Luau Execution: Write on Endeavor).
  It is saved as a network secret on the personal cloud environment "Roblox-Endeavor" (2026-11-10): the proxy
  injects it as `x-api-key` on every request to apis.roblox.com. Scripts only need a placeholder:
  `ROBLOX_API_KEY=proxy-injected` (publish.sh, tools/models/upload.py, tools/anims/anims.py --upload, run_luau.py).
  Run sessions on that environment; on any other environment the key is absent. Keep the key out of every file,
  log and commit, because the repository is on GitHub and the key can publish over the live game.
  Roblox sometimes answers 409 "server busy" on the start place; the script retries, and a later retry works.
- Maps: `tools/smoke/dumpworld.lua` / `dumpfront.lua` + `tools/smoke/map.py` draw the generated worlds.
- Fetch and rebase BEFORE publishing, not only before pushing: a publish from a stale tree puts the live place back
  to before the other sessions' rounds (happened 2026-11-12, Front v29/v32 and Endeavor v96; fixed by v33/v98).
- Commit style: one commit per round, push to `claude/roblox-permadeath-openworld-cj3jfk` (the only branch; no PRs),
  because Andy reads and publishes from that one branch. Other sessions push to it too: fetch and rebase before you push.
- The user tests in Studio (File → Open from Roblox, so DataStores work) or the Roblox app; Studio's Play button
  cannot teleport between places. They cannot see logs easily: ask for F9 → Server/Client tab screenshots.

## Approvals
- Needs Andy's yes to that specific action: changing the save store name (`ConduitCharacter_v2`) or wiping saved profiles (it
  deletes every player's character and hideout), deleting uploaded assets or old place versions, spending Robux,
  changing experience settings in the Creator Dashboard (name, age rating, access), setting Config.Dev.Enabled false
  for a release. Andy should name what is approved ("Yes, publish Endeavor"), not only "go".
- Publishing Endeavor or Front needs no yes (Andy, 2026-11-10: "Publish when checks pass"): publish a finished round
  once the smoke tests pass and a real-server start check shows no `STARTUP FAILED`, because Andy tests the published
  place and Roblox keeps old versions to roll back to. If a check fails, fix it or leave the round unpublished and say
  why. Report the new version number after a publish.
- Needs no approval: running the smoke tests, luau-compile/analyze, Rojo builds, real-server checks through Open Cloud
  Luau execution, uploading new models, sounds, animations and icons, committing and pushing to the project branch,
  and retrying a call that is safe to repeat (409 "server busy", timeouts, an upload that did not return an id).
- Hard limits (leave them, and say so if they block the work): `vendor/combat-system` and the uncopylocked archive are
  reference only, so take ideas, not code; build original content in the genres the game draws on, never a copy of a
  named game's characters, art or levels.

# Finishing work
Please avoid stopping while you still owe work the user asked for. Be persistent and do not stop unless needed.

While status notes are welcome, as is clarifying with the user on open decisions, carry on with work that does not depend on the user's answer without unnecessary stops.

If you notice yourself inviting the user to redirect you or offering to wait, instead proceed on the next part of the task. You may meet ordinary obstacles like errors, timeouts, locked files, empty results or failing tools. Diagnose them first, and when they are not real blockers, work through them with the access you have (wait and retry, fix the request, use another tool or source) rather than stopping unnecessarily.

If someone clearly decided something is a hard blocker, such as a file marked not to be touched, access that was intentionally withheld, or a safety guardrail, leave it alone, say plainly what you found, and look for another safe way to finish the task. Stopping before the task is complete is very rarely merited, as in when the task can't move forward without user input, or where the blocker is deliberate and should not be worked past. This does not override the need for confirmation on risky or destructive actions.

# Communicating clearly
Write for an intelligent but low-context reader. The person reading has not seen your tool calls, your reasoning or the files you opened, and may be switching in from other work. Messages should generally be self-contained: the reader should understand what you mean without having to dig for other context. Put the key points in the first few sentences. Practice progressive disclosure in your sentence order, and do not use undefined references and ideas in line 1 that won't make sense until the reader reaches line 12.

Use plain words, and write in clear, understandable full sentences. Do not use a term or abbreviation that you made up during the work. Say what the thing is in a way any reader would understand. Write mostly in the style of ASD-STE100 Simplified Technical English: short sentences, one idea per sentence, active voice, and consistently using the same word for the same thing. Use a paragraph of flowing prose where ideas connect, and keep bullets for lists of separate items. Leave out unnecessary details unless the reader asks and practice concision, but do ensure that your messages have the key context. Aim to make your user-facing text as human-readable and clear as possible.

For Andy: describe what to try in the game (the key, the place, what should happen), not function names. End a
round with the version number and the docs/TESTING.md lines to tick. When a bug needs logs, ask for an F9 Server or
Client tab screenshot, because Andy cannot read logs another way.

## The canon (owner, 2026-11-12: "every new addition consults the canon and anything outside is rejected or changed to fit")
- `docs/LORE.md` is the story as it stands. Read it before adding any place, character, item, line of text or system
  with a story reason. An addition that contradicts a Canon or Hinted line is changed to fit or dropped; the canon is
  not quietly bent to fit it. New facts go into LORE.md in the same commit. Anything that answers one of its Open
  questions needs Andy's word first.

## Decisions the user made (do not relitigate)
- **Show, don't tell** (owner, 2026-10-31): no banner explains a system or the lore. Machine text is terse and
  diegetic ("> INIT 1/1 . . . STACK READ . . . RESIDENT", "> RAIDS: ONLINE", "> STACK RESIDENT . . . REBOOTING"); the
  cycle shows itself (flicker, colour drain, white-out) with no countdown text; contacts and fragments hint, never state.
- No classes: weapon = moveset; skills unlock from effective stats + worn armor/cyber tags.
- Flickering cursed energy = Black Flash timing mechanic (tap E before impact; 3 chained = Black Flash + Zone).
- Catching thrown chunks is timing-based (grab press within 0.25s of impact).
- Gore level Restricted (label set in Creator Dashboard, not code); dismemberment, pools, persistent corpses.
- Hideout outlives permadeath; raids can strip it. Compound only stands while the owner is online.
- Front: separate place; realistic weapon handling with every part simulated; moving hill awards tickets; no rounds;
  recruit permadeath drops everything damaged; conscript bodies are not loot; income only while deployed.
- Entrenching: foxholes and low sandbags only, on open ground.
- Controls are the Cursed Gear layout: E flicker, F block/parry, Q dodge, X interact, M devour/app, R/Y/V skills,
  Z feint, G grab/throw, H drop, Shift sprint, C crouch (hold: prone; sprinting: dive), Space up a stance, B whistle, Tab inventory,
  L loadout, J attributes, O hideout, N recruit app, P helmetcam, K the core implant's active (held: the arm's). With a gun out (owner, 2026-11-11): RMB aim, V sights, R reload, T rack (single-shot guns),
  Q the wall (prone: roll); X close quarters (tap: takedown, throw or search a body; hold: neck grab or carry a body). Front: LMB fire, RMB aim, R the magazine's next step (out, then in; hold: the one coming out is kept), T the action (rack, release, unjam), B selector, 1/2 switch,
  G frag, H dressing, Q/E lean (prone: roll), C crouch (hold: prone; sprinting: dive), Space up a stance / mantle,
  Z binoculars, Y check weapon (held: 1-4 change the part in a slot), K artillery, F dig, V sandbags, M app, U unlink.

- Movement (owner, 2026-11-03: "the platformer template has the movement i'd like"): `src/client/Movement.lua` is a
  port of Roblox's Platformer template (the user uploaded Platform.rbxl; read with the scratch `tools/rbxl.py` binary
  place reader): RenderStep at Last reads humanoid move/jump, eases the move direction per Config.Movement
  accelerations, owns jumping (coyote time, double jump, long jump within LongJumpWindow of a roll, wall stun + recover),
  Q = `Movement.Dodge(dir)`: roll on the ground (tweened planar LinearVelocity) / air dash (vector LinearVelocity, once
  per airtime), predicted from the replicated Stamina attribute, then Remotes.Dodge (server keeps stamina + i-frames);
  "DodgeMove" back from the server only adds Enemy Step's hop (`Movement.ServerDodge`). Lean on every player's Root
  joint Transform. Roblox-owned template animations in Config.Movement.Anims. Server: workspace.Gravity =
  Config.Movement.Gravity (160) in Main, JumpHeight = Config.Movement.JumpHeight (8) * JumpMult in Stats. Client test
  `tools/smoke/client.lua` builds the client folder like Rojo does and runs 13 movement checks.
- Joints: Roblox now builds every R15 avatar with AnimationConstraints (the "Avatar Joint Upgrade"; verified live
  2026-11-04), not Motor6Ds, so pose code that only looked for Motor6D did nothing on players. `src/shared/Joints.lua`
  (`Joints.Pose(char, name, offset, seconds, style)`, `Find`, `IsJoint`) offsets Motor6D.C0 or the AnimationConstraint's
  Attachment0.CFrame; both clients' pose() and the Movement lean use it.
- The Conduit body (owner, 2026-11-04: "the player character model doesn't change from default"): `tools/models/
  conduit.py` -> Assets.Rigs.Conduit; `src/server/Body.lua` Init builds it with Rigs.Build into StarterPlayer.
  StarterCharacter at startup (Main, before anyone loads); `Body.Apply` (Lifecycle.Spawn after LoadCharacter) paints
  this life's colours from profile.Look {Jacket, Trim} (Config.Body palettes; rolled when missing, wiped with the
  life) on parts whose `Mat` attribute (set by Rigs.Build from the name suffix) is ConduitJacket/Trim/Visor.
  `src/character/Animate.client.lua` -> StarterCharacterScripts.Animate (Roblox's R15 idle/walk/run/jump/fall/climb/swim
  ids) so the default Animate is not inserted.
- UI theme (owner, 2026-11-04: "UI is awful"): the client's `UI` table (Michroma titles, TitilliumWeb text, RobotoMono,
  GothamBold buttons; Panel/Line/Text/Dim/Accent colours), `corner()`/`stroke()`, `panel()` = rounded glass with an
  accent stroke, padding and a LayoutOrder list; `addRow()` wraps text, makes all-caps button-less rows section headers
  with a divider, buttons 66x24 uppercase; a gui.DescendantAdded pass rounds/re-fonts anything built elsewhere.
- Enemy spacing (owner, 2026-11-04, from KrugKrew's "best swordfighting ai" in the uncopylocked archive the user
  linked; ideas only, no code copied): `Combat.Threat(char)` -> phase Windup/Active/Recovery/Idle (Swing stores
  activeUntil, swingReach, swingId; feint clears activeUntil), reach, blocking, stunned, swingId. In NPCs.Spawn's loop,
  `spacing()` runs before the attack/turn-taking branch per Config.City.AI.Spacing.Types[type]: Backoff on your windup
  (rolled once per swingId with Chance, after React seconds), Press on Recovery/stun, Wary under a health share,
  WaitOutBlock, RushGive, Strafe on its own cooldown; short moves are direct `hum:MoveTo` (`stepTo`, wall raycast flips
  `side`), facing via an AlignOrientation "SpacingTurn" with AutoRotate off. Brute/Warden only Press. The archive clone
  (sparse, read-only) is at /home/user/kh0din/biggest_uncopylocked_roblox_games_library; scratch `tools/rbxl.py` reads
  its .rbxl files.
- Traced melee (owner, 2026-11-04: "like mordhau"): `src/shared/Swings.lua` = swing shapes (SlashR/SlashL/Overhead/
  Diagonal/Uppercut/Thrust/Jab as yaw/pitch keys in root space), `Families` per weapon family + Heavy, `Blade(rootCF,
  id, u, reach, scale)` -> hand/tip, `SegmentDistance`. Combat.Swing with `mods.shape` runs `traceBlade` (Heartbeat,
  while Active): blade-vs-blade sweep -> `clash` (both cancelled, ClashRecover, pushed apart, fx "Clash",
  `Combat.Clashed`); blade swept prev->now vs body capsules (`nearbyBodies` = any humanoid in GetPartBoundsInRadius +
  NPC tag + players) -> strike with ContactPoint/ContactDir (knockback from the contact; "Hit" fx carries them);
  props via raycasts + `C.BladeProbe` spheres at mid/tip -> Destruction onBladeHit; a wall glances (GlanceRecover).
  NPC strikes (non-Radius/Dash) also go through Combat.Swing with a quiet telegraph. The client drives the arm along
  the same arc (`swingPose` via Joints.Set) and freezes it on hit. Tests: "blade:" checks in scenario.lua.
- Places, not beacons (owner, 2026-11-04: "you shouldnt be able to see all these markers through the world"): World
  "Marker" no longer draws anything; the client banners a marked place's name on entering Config.Places.EnterRadius,
  and every "District"-kind announcement (districts, regions, sites, markers) shows once per place per
  Config.Places.BannerCooldown (300 s). Nameplates are AlwaysOnTop false, MaxDistance 70.
- Conduit body v2 (owner, 2026-11-04: "not satisfied with the character models"): conduit.py builds sculpted shapes
  (tbox/tcyl/ball: bevelled tapered boxes, elliptical cylinders, domes); asset 128592453586650. Extras named after a
  limb ("LowerTorsoCoat", "LeftLowerLegKnee") ride on that limb (Rigs.Build `named`, side-swapped when mirrored).
  `tools/models/preview.py obj png [azimuth] [elevation]` (face at azimuth -pi/2).
- Keyframed animations (owner, 2026-11-04: "wynaut" to "I can't upload animations"): `tools/anims/anims.py` writes
  KeyframeSequence .rbxmx from pose dicts (joint-space degrees; conventions in its header), draws stick-figure sheets
  (front/side FK on the Conduit's proportions) to check poses, and uploads with `--upload` (assetType Animation,
  approved within seconds) -> `Assets.Anims`. `src/shared/Anims.lua` loads/caches/plays them (Has/Track/Play/Stop/
  StopPrefix; a client animates its own character and non-player rigs, never other players'). Swing_<shape> (body only,
  right arm keyed to identity; timeline windup 0-0.4, strike 0.4-0.6, recovery 0.6-1.0, the client AdjustSpeeds each
  phase to the server's Windup/Active/End and to 0 during hitstop), Hit_Front/Left/Right/High, Stagger, Recoil, Block,
  Parry, Idle/Walk/Run (character/Animate), Step_Left/Right/Back. The Luau execution API does not run the simulation
  (RunService:IsRunning false), so animation motion can't be verified live; only load + Length.
- Armoured dodge (owner, 2026-11-04): Q in light gear (char attribute GearWeight = Gear WeightScore 0, not Overweight)
  is the Platformer roll/air dash any way; otherwise forward (dir . look > Config.Movement.ForwardDot) rolls, sides/back
  are `Step` (Config.Movement.Step: speed/length lose SlowPerWeight per weight point, Quad-out bleed, Step_* anims),
  no air dash; Combat.Dodge cuts i-frames by IFrameLossPerWeight for the same case.
- Frame data (owner, 2026-11-04: "defined startup recovery and active frames for every attack"): Weapons attacks are
  `frames(damage, posture, startup, active, recovery, range, extra)` at Weapons.FPS 60 (stores Startup/ActiveFrames/
  Recovery, derives Windup/Active/End); `Weapons.FrameLine` in tooltips; NPCs.Types carry Active/Recovery frames
  (Telegraph = startup). Weapon `Mass` Medium/Heavy -> group launch. Guns have no swing arc (Swings.Families.Sidearm
  = false; Combat.Swing drops shape when Ranged).
- Juggles (owner, 2026-11-04): Combat `hang` adds a VectorForce "JuggleHang" past HangBelow (HangGravity of gravity)
  until `land`; `groupLaunch` launches NPCs within Config.Momentum.GroupLaunch[Mass] of the contact; Enemy Step
  aims the spring at StepFront in front of the juggled body at its height, extends its juggle by StepExtend, and sends
  DodgeMove(velocity, hover, enemy) -> Movement.ServerDodge hangs the player (StepHover, Config.Movement.StepHoverHold)
  facing it.
- Reactions + guard (owner, 2026-11-04): Hit fx carries the stun (7th arg); the client stretches Hit_* to it, Hit_Heavy
  at IMP.Hit.HeavyAmount. Block/Parry/Block_Hit animations are body-only (arms keyed to rest); the client's guard
  driver (`guardSet`/`guardJolt`, in the traced-swing block) holds the weapon across the front with the off hand
  bracing it, turns toward the nearest incoming blade (`threatFor` from `swinging`), sweeps out on Parry, shoves back
  on Block. The pose comes from `Swings.GuardPose`, the same shape the server blocks with (below).
- Geometric blocking (owner, 2026-11-10: "start work on the mordhau style blocking"): a traced blade is blocked only
  where it meets the guard before the body. `src/shared/Swings.lua`: `ThreatPoint(rootCF, id, 0, reach, scale,
  target)` = where the swing's arc first comes within ThreatReach of the target (the guard holds there all swing, it
  does not chase the blade), `GuardPose(threat, scale)` = hand + blade dir (turn clamped to GuardTurn 75, brace on
  GuardRing 1.6 at the threat's height), `GuardSegment` (armed: weapon from below the grip to GuardLength(range);
  fists: a short forearm bar). Combat: `Combat.Guard(char, down)` (SetBlock uses it; any rig can), `guards` followed
  every Heartbeat toward the nearest shaped swing (`swingers`, Config.Combat.GuardFollow/GuardSight), `bladeContact`
  samples the real arc (ARC_STEPS in time x ALONG the blade) so guard vs body is decided by which the blade reaches
  first; the guard only counts if the swinger is within GuardCover (100 deg) of the facing. A guarded strike carries
  `Guarded`; applyDamage blocks traced blows only when Guarded, untraced ones (shots, throws, area strikes) still by
  facing. A blocked or parried blade stops (cancelSwing, BlockRecoil). Tests: "guard:" checks in scenario.lua.
- Front open world (owner, 2026-11-10: "endlessly war torn, the bodies of clones solidifying into hills along the
  battlefields. Be creative with any gaps"): `src/shared/FrontMap.lua` = `Generate(seed)` (Config.War.World.Seed, 0 =
  random per server) rolls a Config.War.Hill Cols x Rows (7 x 5) grid of 200-stud sectors between the two rears;
  `Sample(x, z)` -> height, tag (Barrow/Trench/Crater/Canal/Pad/Road/Glade/Edge/Ground), water. Each sector is held
  around its crest (a barrow mound; the hill marker stands on it, `Battlefield.Crest`); types Line (outer columns: a
  continuous zigzag trench down the map, wire, field gun), Barrows (the middle column: the Spine ridge with saddles),
  rolled Village/Trenches/Craters/Deadwood/Works, exactly one Glade (the last green). East-west canal with 3 fords,
  the old highway base to base, outer barrows (cliffs of the dead, EdgeHeight) + invisible Boundary parts, smokestacks
  on the skyline. `src/war/server/WarTerrain.lua` writes it with WriteVoxels (0.7 s live for 260 chunks); terrain
  colours via SetMaterialColor (Limestone = calcite). Battlefield builds L.Scatter with `BUILD[kind]` (assets
  `Assets.FrontWorld` from `tools/models/front_world.py`, part fallbacks), `GroundAt(x, z)` replaces the old flat
  Y=2. Deploying: `Battlefield.BaseCFrame(faction)` = the faction's dugout one sector behind the hill on its side
  (`Battlefield.Hot`, set by Hill), else `HomeCFrame` (the base). The fallen calcify: Soldiers.OnDied ->
  `Battlefield.Fallen(pos)` -> after CalcifySeconds a Calcified figure (attr Fallen), every GrowEvery in a sector the
  crest grows (terrain FillBall Limestone, World "CrestGrew" -> client dust + groan), oldest past CalcifiedCap sink
  into the ground. Client `src/war/client/Ambience.lua`: ash around the camera, horizon gun flashes. Map tool:
  `tools/smoke/dumpfront.lua` + `tools/smoke/frontmap.py` -> docs/maps/front_world_map.png.
- The megacity (owner, 2026-11-10: "the whole planet almost is industrialized and polluted except for sparse pockets of
  lush green"): `src/shared/Megacity.lua` (layout, Roads, Sludge circles/rects + `InSludge`, Pockets + `PocketAt`,
  `AirAt`), `src/server/Megacity.lua` (Build from City.Init: ground slabs, roads, edge wall, Skyline folder, one builder
  per Style Stacks/Slag/Pylon/Hab/Scrap/Foundry/Sumps, pocket builders Garden/Rootwork/Fernwell, gap ruins; a Heartbeat
  loop sets character attrs `Toxic`/`Pocket`, burns Config.Megacity.SludgeDamage, heals PocketRegen after PocketCalm),
  `src/client/Air.lua` (blends Atmosphere + CityGrade to Config.Megacity.Air[AirAt], motes round the camera, ambient
  loop volumes, ToxicGrade). The outer districts are appended to City.Districts with `Outer = true` (City's own
  buildDistrict and Hideouts' site list skip them; Population uses `d.Types` and `d.Anchors`); City.DistrictAt checks
  pockets first. Frontier.InCity = Megacity.InCity, frontier terrain starts at Z 700, valley chunks are mostly
  Deadwood/Rustfield, terrain colours ash (LeafyGrass is the only real green: the Reach, glades, meadows). Kit:
  `tools/models/industry.py` -> `Assets.Industry` (materials with `NoCollide` in Assets.Materials stop colliding).
- Front first link (owner, 2026-11-10: "wakeup in a stasis tank, the pov frantic ... Then you remember ... fall down a
  chute into a barracks ... a simulation where a city sandbox is created in wireframe ... crackdown style first person
  only"): `src/war/server/Intro.lua` runs it per player (Soldiers.Spawn hands off when `Intro.Needed`: profile
  War.IntroDone unset, or once per server while Config.Dev.Enabled and Config.War.Intro.ReplayInDev; F2 =
  Remotes.TutorialSkip skips a stage in dev). A cell per slot at Config.War.Intro.Origin (Y 1500) + SlotStep: chamber
  with three tanks (two hold clone silhouettes), cables (Beams + welded latches), hatch over a chute into a barracks.
  Stages go to the client as Remotes.Tutorial("Front", stage, data): Wake, Drain, Unlatch, Chute, Barracks, Equip,
  Equipped, Link, Sim, Drill, DrillDone, Desync, SimDone, Done, Landed. The kit = Recruit.Deploy (the order) +
  `Intro.Curate` filling empty slots from Config.War.Intro.Issue (kit.Issued: never dropped as loot); `Soldiers.Arm(..,
  {Pending, Intro})` then `Soldiers.Give(piece)` per bench prompt (pieces Primary/Sidearm/Armor/Helmet/Supplies);
  `Soldiers.Place(player, {Fresh})` drops at Battlefield.BaseCFrame with fresh weapons. s.Intro: not IsDeployed, fatal
  damage -> `Intro.Desync`, artillery -> the sim's own guns, no entrenching, reload refills spare mags. Abort (leave or
  die) refunds the locker. `src/war/server/Simulation.lua`: wireframe city of Block-stud ForceField cubes with
  SelectionBox edges (blockInfo; Guns.OnSurface chips them, Soldiers.ExplodeHook takes blasts inside a sim), a column
  falls when its footing breaks, a building collapses at CollapseShare of its ground layer; drills RANGE, BREACH,
  ASCENT, CONTACT (SimHostile figures: MoveTo + raycast shots through Soldiers.Damage), FIRE MISSION (tower).
  `src/war/client/IntroFx.lua` draws it (scripted panic camera, memory cuts to real battlefield parts, local Lighting
  per stage, shards, machine lines). "Crackdown style" read as free movement in a fully breakable city, kept grounded
  (Config.WarMovement: Shift sprint, Space mantle up to 6.6 studs, in Main.client) so the Front's realistic handling
  holds. Sounds: tools/sounds/synth_intro.py. Real-server check: tools/realserver/frontcheck.py (startup + Intro.Probe).
- Front handling (owner, 2026-11-11: "the UI and FPV are very cluttered ... you should be able to crouch and go
  prone. the game should control like Metal gear 4 ... and incorporate the modern gunplay and mechanics of MGSV";
  "metal gear also has first person controls", so the Front stays first person). Tuning: Config.WarMovement (Stance
  {Stand, Crouch, Prone}, dive, roll, Lean/Peek, SightSeconds, reload multipliers, Binoculars). Server
  (`Soldiers.SetStance(player, stance, force)`, remotes Stance/Lean/Mark): s.Stance + char attribute `Stance`,
  HipHeight (Prone 0), leg/root/neck/waist joints posed with Joints.Pose so hitboxes match (STANCE_POSE),
  `Soldiers.Eye(player, ray)` = the firing eye (prone offset, lean or peek with a side wall clamp), spread via
  `w.Steady`, recoil scaled, rising needs headroom; `Guns.Reload(w, keep, quick, careful)` (quick drops a partial
  magazine, w.Dropped); Mark checks facing, range, sight and faction, then Soldier "Marked"(model, seconds) to the
  side. Client: `src/war/client/Hud.lua` is the whole screen (Weapon/Check/Health/Stance/Aim/Flash/Hill/Scales/
  Banner/Feed/Binoculars/Dwell/Mark; `Hud.Elements` for tests); Main reads the Stance attribute (never predicts),
  paces WalkSpeed per stance, CameraOffset for prone and lean, `shove` for the dive and the prone roll, pop-up aim
  from a crouch behind low cover (`lowCoverAhead`), `holdKey` for tap-or-hold keys (C, R), binocular dwell -> Mark.
  Arms are posed per client (prone reach); legs and body by the server. Unseen live: the prone and crouch poses, the
  prone body against rough ground, the dive.
- Metal Gear handling in Endeavor (owner, 2026-11-11: "the UI and FPV are very cluttered ... you should be able to
  crouch and go prone. the game should control like Metal gear 4 ... and incorporate the modern gunplay and mechanics
  of MGSV ... it looked like i grabbed the side of the enemy's body instead of their neck"; plan approved with "yes";
  ideas only). Third person over the shoulder is the default view; the ride ends there (`setHelmetcam(false)`); P and
  V-while-aiming are first person, where only forearms, hands and the held weapon are shown. `aimActive()` (Main)
  turns the body to the camera yaw in both views, except during a takedown/cutscene (that turn is what put the
  attacker at the guard's side) and while `Handling.HoldsFacing()` (back to a wall).
  `src/client/Handling.lua` (`Began`/`Ended` keys, `Changed` -> Main's applyAim/FOV/distance, `Drop`, `AimPreset`,
  `Stance`, `Aiming`, `Sights`, `InCover`): stances (never predicted: the `Stance` attribute), dive and prone roll
  (`shove`), RMB aim, V sights, R reload, the wall (client only: rays for the wall and its open end, root placed each
  Heartbeat), and one looping arm animation for what the hands do (`wantArms`: Carry, Hold, Cover_Idle, Aim_Pistol,
  Pistol_Ready). Server, in `src/server/Stealth.lua`: `SetStance` (attrs `Stance` + `Crouched`), `SetAim` (attr
  `Aiming`), hold-up in `think` (`gunOn`: a gun within Config.Stealth.HoldUp.Range/Cone on a guard under awareness
  1 -> state "HeldUp" for Keep seconds after), `Throw` (down for Cqc.Throw.Down, `standUp`), `Grab`/`Release`
  (state "Held", attr `NeckHold`; `followHands` moves him each Heartbeat; "Choke" = forced rear takedown), `Carry`/
  `DropBody` (attr `Carrying`), remotes Stance, Aim, Cqc(action, guard?). `Rules.Cqc` (shared/Stealth) = what a tap
  and a hold of X offer; client/Stealth draws the prompt and sends them (`Key`/`KeyUp`). Stats owns speed and
  JumpHeight (0 while low or hands full). Magazines: Weapons `MagSize`/`ReloadSeconds` (Whisper 7), Combat
  `magOf`/`SyncMag`/`Reload`/`ResetMags`, attrs `Mag`/`MagSize`/`Reloading`; the pack count stays the truth.
  Takedowns: the attacker stands Takedown.RearDistance (1.5) square behind; every victim animation ends in
  `fallen(F, side)` (tools/anims) = where `layDown` turns the root flat (Takedown.Fall / Cqc.Throw.Fall, Side), and
  the client swaps to "Downed" with no fade. The attribute `Holding` belongs to thrown chunks (Destruction): the
  neck hold is `NeckHold`. Screen: vitals in a CanvasGroup that fades after Config.Hud.VitalsHold, empty skill slots
  hidden, light gem + round count bottom right, no quest line or controls card in the station. Tutorial.Start tops
  the kit up to Config.Tutorial.Kit on every ride. Prone lowers only the animation and the camera (the humanoid is
  not resized: no crawling under things yet). Tests: "stance:", "gun:", "hold-up:", "cqc:", "hold:", "carry:" in
  scenario.lua, "handling:" in client.lua.
- Station fixes (owner, 2026-11-12: "the guard got stuck on the way up", "The whisper pistol ... fired no
  projectile, instead it operated like a melee weapon", "The enemies should all ALWAYS be lootable, even in the
  tutorial, to help players get used to the loop", "All UI elements ... are either low resolution or too small to
  read"). Guards walk planned routes: Stealth `walk` follows PathfindingService waypoints (`planRoute`, off the brain
  loop; straight line until the plan arrives; Config.Stealth.Path), `Stealth.Breaker` sends the guard with the
  shortest route (`routeLength`), turnstile lanes are 3.4+ wide (a guard needs 3). Shots: Combat.Swing sends no
  "Swing" fx for a Ranged spec; the client draws "Bolt" (tracer, muzzle flash, impact dust, arm kick, camera kick);
  the client's `cameraDirection()` aims from the shoulder at what the reticle is on; a round in the head multiplies
  damage (Weapons `Headshot`, else Config.Combat.Headshot; HeadshotPlayers on players; Whisper 8 = one round on a
  Sentry). Loot: every body is lootable. `Loot.Attach(part, bundle, opts)` = a container on an existing part (no
  prop, no prompt, opts.Keep: emptied sets attribute `Looted`, the part stays), `Loot.Open(player, part)`;
  `Stealth.Search` (Cqc "Search") rolls Items.LootTables.Sentry into a downed guard's root; client: tap X on a body =
  SEARCH, hold = CARRY. A dead NPC's spoils are what was left in its pockets (300 s). UI scale: `Kit.Init` puts a
  UIScale on the HUD = viewport height / Kit.DesignHeight (680), 1 to 2.6 (`Kit.Scale()`, `Kit.Attach(screenGui)`,
  `Kit.Board(billboard)` grows a built BillboardGui once). Anything that turns real pixels into offsets inside the
  HUD divides by Kit.Scale() (panel chrome `follow`, `cellAt`, drag ghost, tooltip, hearing ring). Station signs
  are 72 pixels per stud.
- Calibres and plate (owner, 2026-11-12: "The weapons should operate on a realistic ammunition system ... different
  weapons could be compatible with the same caliber ... the whisper should shoot .22 ... can only kill if it hits
  flesh. Impacting the guard helmets would result in a ping that alerts the guard ... The guards should carry 9mm
  or 5.56"). `Weapons.Calibers[name] = { Item, Name, Pen, Head, Limb, Through }` (.22 Pen 0, 9mm 1, 5.56 2); a gun
  names `Caliber` and its `Ammo` is derived (the cartridge item: Round22, Round9, Round556; Items defs carry
  `Caliber`), so any new gun only needs `Caliber = "9mm"`; `Weapons.Chambered(itemId)` for tooltips. Plate is
  character attributes set by NPCs.Spawn from `NPCs.Types[t].Armor` (HelmetCover = share of the head from the top,
  Helmet, Vest = upper torso, Bracers = lower arms, Shins = lower legs; Sentry 1/2/1/1, Brute, Warden).
  `Combat.HitZone(model, position)` -> zone, rating (nearest limb box). In the Ranged branch of `pulse`: rating >
  Pen = stopped (fx "Ping"(model, position, zone), `Combat.Deflected`, no damage); flesh takes Head / Limb
  multipliers, defeated plate leaves `Through`. Stealth: Deflected and any wound he survives (HealthChanged) put
  the guard on Alert at once. Loot: Items.LootTables entries may be `{ Pick = { { Weight, Items = {...} }, ... } }`
  (exactly one bundle); Sentry = 9mm (30% with a DutyPistol) or 5.56. DutyPistol = Assets.GunKit.Striker17, 9mm, 15
  rounds, Noise 75. No gun takes 5.56 in Endeavor yet. PlayerData.Load renames saved "Subsonic" to Round22.
  Players have no plate zones yet (only the head multiplier). Tests: "calibre:", "plate:", "loot:" in scenario.lua.
- Long guns (owner, 2026-11-12: "a carbine firing 5.56 based off the exploded ar-15 model is next, then the ak-47
  firing 7.62x39. And the garand fires .308 or 7.62x51"). Weapons `Carbine` (5.56, 30, Auto), `AK47` (7.62x39, 30,
  Auto), `M1Garand` (7.62x51, 8, semi); calibres 7.62x39 (Pen 2) and 7.62x51 (Pen 3), items Round762x39 /
  Round762x51. Family "Rifle"; `Weapons.IsGun(def)` (Sidearm or Rifle) is the test for aim, reload and the gun camera,
  never `Family == "Sidearm"`. `def.Model = { Gun, Attachments, Scale, Grip }` + `Weapons.Held(id)` -> what
  `HeldWeapons.Attach(char, gunId, attachments, opts)` takes: the models are the Front thread's components
  (shared/GunParts; the Carbine = gun `M4A1`, the flat-top receiver with its Standard 16 inch barrel, since
  Front v36 gave the M16A1 its own carry-handle receiver), shrunk to Scale 0.5 in the hand (the parts are 0.19 studs to the inch, about twice body
  scale; pistols are still that big) on GRIPS.Shoulder. That grip matrix and the arm angles of Rifle_Ready /
  Aim_Rifle / Reload_Rifle (tools/anims) were solved together by forward kinematics (shoulders 0.86 out): change them
  together. Real-server check on the real body: aiming, the bore is exactly ahead and level, the butt 0.34 from the
  shoulder joint, the left hand 0.06 from the handguard. `def.Auto`: client `Handling.Trigger(fire)` repeats Attack
  while LMB is held. "Bolt" picks ShotRifle and a longer muzzle offset from Noise >= 100. Pack icons:
  Assets.Icons.Carbine/AK47/M1Garand (whole old models). Loot: Sentry 5.56 bundle 35% Carbine, Raider 7.62x39 (AK47
  5%), Rival 7.62x51 (Garand 8%); the armory's Supplies gives 60 of every cartridge. Not done: sentries do not hold
  or fire rifles, no rifle pose behind a wall (Cover_Idle is the pistol's), no slung second weapon, the tracer starts
  at a guess of the muzzle. Tests: "rifle:" in scenario.lua.
- Fire actions (owner, 2026-11-12: "single shot would be one round fired per action, like the whisper, you need to
  rack it every round ... semi automatic ... That would be the garand or m16a1, and the automatic happens when
  multiple rounds leave the barrel while the trigger is held. That is the ak"). Weapons `Action` = "Single" (Whisper,
  `RackSeconds`), "Auto" (AK47), default "Semi" (Carbine, M1Garand, DutyPistol); `Weapons.ActionOf(def)`. This
  replaced `def.Auto`: `Handling.Trigger` repeats only for Action "Auto". Combat: `unracked[player][weapon name]`
  set by a Single gun's shot, cleared by `Combat.Rack` (Remote "Rack", key T in Handling; busy RackSeconds, fx
  "Rack" -> Intro_Rack animation + sound) or by a finished reload; an unracked pull is a "DryFire"; character
  attribute `Chambered` (false = red round counter). The Carbine as semi-automatic is Claude's reading (Andy named
  the M16A1 semi and only the AK automatic). Tests: "action:" in scenario.lua.
- The arrival (owner, 2026-11-10: "UI and Intro sequence overhauled ... riding a train ... revealing the weapons under
  a cloak ... racking the slide ... pans behind ... zooms into the fpv ... a tutorial stealth level ... subway ...
  based off splinter cell chaos theory and batman arkham involving environmental takedowns and light level hiding";
  ideas only, everything in it is original). Per player, independent of the server phase: `profile.Intro = { Done,
  Kit, Intel }` (kept through wipe) decides it; `src/server/Tutorial.lua` (`Active`, `SpawnCFrame`, `Start`, `Finish`,
  `Replay`, `Release`, event `Finished`) builds one `Subway.Build(origin)` level per player at Config.Tutorial.Origin
  + slot * Spacing, seats the character (attr `Cutscene`, anchored), fires Remotes.Intro "Play"(car, seat, carCF) and
  waits for "Done" (or IntroTimeout); Lifecycle spawns into it first, deaths there are free and return to the last
  of 5 checkpoints; `WorldPhase.Busy = Tutorial.Active` keeps station players out of the prologue count and Emerge.
  `src/client/Intro.lua` is the cutscene (timeline `Intro.Timeline`, local props from ReplicatedStorage.IntroKit
  built by `src/server/IntroKit.lua`, anims Intro_*, hold Space to skip, ends in helmetcam). No tutorial text exists
  any more (the old step panel, Skip button and dummy drill are gone); only signs, the car display and the fragment.
- Stealth (same directive): `src/shared/Stealth.lua` (`TakedownKind`, `LightAt`, `SightRange`), `src/server/Stealth.lua`
  (levels = a Model with "StealthLight"-tagged lamps on circuits; `ExposureAt`, `Noise`, `SpawnGuard` = NPCs type
  Sentry with an Idle hook and states Patrol/Suspicious/Search/Alert/Down in attr StealthState, `Takedown`, `Breaker`,
  `SetCrouch`, `Whistle`, `Reset`; player attrs `Stealth`, char attrs `Exposure`, `Crouched`, `Takedown`; Remotes
  Takedown/Crouch/Whistle/Stealth; `Combat.Shot` breaks lamps and makes noise by weapon `Noise`), `src/client/
  Stealth.lua` (light meter, awareness diamonds and wedges, the X prompt, takedown camera and anims). Takedown spots
  are parts tagged `TakedownSpot` with attr Takedown = Panel/Rail/Ledge. Tuning: Config.Stealth. The Whisper
  (Weapons, Caliber .22, Noise 7) is the starting kit; Attack/Heavy remotes carry the camera direction for shots.
  Any place can use the system: tag lamps, call Stealth.Enter(player, levelModel), spawn guards with opts.Level.
- UI kit (same directive, replaces the 2026-11-04 theme block): `src/client/UI.lua` (`Kit.Theme`, `plate` = flat dark
  plate with a hairline edge and cyan corner ticks, `ticks`, `gauge`, `tween`, `spaced`, `keyHint`, `label`, `make`).
  Main: `bar()` (flat fill, bright edge, pale trail on loss), `panel(size, position, title, plain)` = a ScrollingFrame
  whose "Chrome" plate with a title strip follows it (AbsolutePosition/Size/Visible signals) and dims + blurs the world
  unless `plain`; hotbar slots are plates with key caps; banner fades over a rule; death screen FLATLINE; controls
  card is a plate. Main is near Luau's 200-local limit at top level: put new UI in `do` blocks or tables.
- The story joined up (owner, 2026-11-10: "fill in the gaps between the story elements and gameplay"; Claude chose
  the links): Line 9 carries stack hardware (new bodies, recruit tanks) up into the city. Every hideout site is a
  consignment bay with a freight lift in its back corner (`Hideouts` buildLift: cab, "LINE 9 . BAY nn", shaft with a
  red lamp, STACK HARDWARE crates while unclaimed; Config.Hideouts.Lift*). The station console also puts a
  "Manifest" item in the pack (`Tutorial.Consign`, once per life via data.Consigned, only with no site); claiming a
  site while carrying it costs nothing and builds a free Computer that takes no module slot (h.Consigned).
  Spawn order (`Lifecycle.PlaceFor`, also `WorldPhase.Place` for Emerge): back from the Front -> the terminal tapped
  from (`NeuralNet.ReturnCFrame`, join data From = "Front", line from `NeuralNet.Returned` using war.Tap) ->
  uploaded stack -> its hideout computer (`Hideouts.RebootCFrame`) -> bunks -> a freight lift (own bay, else a free
  one) -> street spawns. Front: `Soldiers.Unlink` (hold X "Unlink" on your own base locker, refused under fire
  Config.War.UnlinkCalm; or U between recruits, Remote "Unlink") hands the recruit's gear back to the locker and
  teleports to Config.War.HomePlaceId. Stasis tanks carry "LINE 9 . STACK HARDWARE . nn/40" plates. Green pockets
  stand outside the hour: Cycle spares loose lootables inside them, the client skips the colour drain and most of the
  white-out there; fragment "Pressed" (Where = "Pocket"); one new hinting line per contact.
- The way down (owner, 2026-11-12: "players should be able to go down there, either prompted by incentive or story";
  chose "Build it: story and incentive"): `src/server/Barrens.lua` (Init from Main, isolated in a pcall; Reset from
  Cycle.Run). The shaft head on the Sumps plaza (Config.Barrens.Head, prompt "Descend") -> one shared stealth level at
  Config.Barrens.Origin (6000, -300, 0; keep above FallenPartsDestroyHeight -500): shaft foot ("Climb"), pipe gallery
  with a "Hall" Breaker, the hall (Rows x PerRow stations: Rigs.Statue "Raider" in pale SmoothPlastic, crank, screen
  readout, line into the trunk; circuits Row1..3), office (console HANDS/OUTPUT, stores from Items.LootTables.Barrens,
  the gallery crate Overseer). Overseers = Stealth.SpawnGuard with opts.Loot "Overseer" (g.loot). Barrens.Unhook:
  slump, row circuit off, Stealth.Noise, UnhookDamage, Knowledge.Uploaded = false ("> STACK . . . NO CARRIER"),
  World "Flicker". Player attr `Below`; Leave on climb/death/new character/leave. Client World "Shaft" = fade to
  black. Air "Under" (Megacity.AirAt below Y -150). Clues Where "Sumps"/"Barrens" (fragments ShiftCard, Hands; spots
  may carry their own floor Y), one line per contact. F2 "Shaft". Tests: "barrens:" in scenario.lua.
- Lore (owner, 2026-10-31; docs/DESIGN.md "The stack"): conduits upload their consciousness stack through the hideout
  computer (first log-in = initialization, `Knowledge.Uploaded`); every death is a reboot of the stack; on the Front the
  stack links to the recruit's; the rich uploaded and escaped the world. Mechanically: Knowledge survives permadeath only
  once Uploaded (PlayerData.wipe); the death screen says STACK REBOOT or that nothing survives; the computer prompt is
  "Upload stack / log in".

- The realistic pass (owner, 2026-11-11: "redo all the models and textures, use blender to make everything more
  cohesive and realistic. starting with the intro cutscene ... keep iterating ... then extend"): one shared material
  library. `tools/textures/gen.py` makes tileable PBR sets (colour, normal, roughness, metalness, 1024, seeded numpy
  noise) per material; `tools/textures/swatches.py` turns each into a 4x4 plane .glb (upload.py sends .glb as
  model/gltf-binary) and Roblox's import makes a SurfaceAppearance from it. Scripts cannot set SurfaceAppearance maps
  (Plugin capability) but can clone one, so `src/common/SurfaceLibrary.lua` (Init first in Endeavor's Main) loads the
  swatches into ReplicatedStorage.Surfaces and `Assets.Dress` clones `Assets.Surfaces[name]` onto every MeshPart named
  "<Part>_<Name>". Models get world-scale box UVs (`lib.uv_box`, TILE in lib.py = Assets.Surfaces[].Tile), so a
  texture is the same size everywhere. New library names never reuse an old Assets.Materials name (old models have no
  UVs). `tools/models/train.py` builds the arrival on it (car 12.6 wide x 56 x 10.9 high inside after "train car is too
  small", moulded seats with cushion top 1.5, door leaf, Whisper, poncho draped by Blender cloth sim seated and
  standing); `tools/models/render_intro.py` renders Cycles stills for Andy to judge.
  Round 2 (Andy: "strip the model into its components ... There should be a cloth physics simulation on the cloak"):
  (pistol_kit.py, round 2, was replaced in round 3 by the parts library below). The cloak is one skinned MeshPart (train.py build_cloak: the standing drape plus
  the hood, bones "R<row>C<col>" on poncho rings ROWS, columns every COL_STEP segments, "Hood"; parentless bones,
  bilinear weights). A skinned upload's pivot is turned by the FBX node, so IntroKit `piece(.., origin)` resets
  PivotOffset/WorldPivot to the origin. `src/client/Cloth.lua` (`Cloth.Attach(model, char, {Extra, Manual})`): row 0
  pinned to the mesh, verlet particles with column links, slack row/diagonal links, tethers, a weak pull back to the
  drape, pushed out of the character's parts, opts.Extra models and nearby anchored plain block Parts (never meshes:
  a car shell's bounds hold the rider); writes Bone.Transform; ~0.2 ms a frame (real-server test). Intro.lua attaches
  it after the holster and back are welded; the CloakStand swap is gone.
  Round 3, the gun parts library (Andy: "make every part listed here, and we will combine them in different ways to
  make a striker fired, hammer operated, and revolver handguns ... an Ar15 ... for a rifle parallel", with a 1911A1,
  a striker pistol and AR-15 lower/upper parts charts): `tools/models/gunparts.py` (`Part`: side/plan/front prisms,
  box/span/cyl/tube/spring/rod/ball, `cut=True` cutters applied by Exact boolean with self-intersection on; inches,
  K = 0.19 studs per inch; `explode` offset or None for the tray row; `hidden` parts are left out of the game model;
  `to_game` merges by "<group>_<material>"; `stills` renders the assembled view and the numbered exploded chart).
  Platforms: `gun_hammer.py` (all 49 1911A1 chart parts), `gun_striker.py` (all 33 striker chart parts + 33b),
  `gun_revolver.py` (32 parts, the usual list for a swing-out double-action), `gun_rifle.py` (L1-L35 lower, U1-U8
  upper, B1-B10 barrel/nut/handguard/gas block/muzzle/carrier/bolt/magazine/sights). Shared accessories:
  `suppressor`, `weapon_light`. Variants -> `Assets.GunKit` (13 guns); Assets.Weapons.Whisper = GunKit.Whisper.
  Run `blender -b --python tools/models/gunparts.py -- <platform|all> [variant] --stills --export`; a full run takes
  ~7 min a variant (the Exact booleans), so run platforms in parallel processes.
  Model upgrade (owner, 2026-12-10: "go back through each system and upgrade in this way, lets start with the original
  weapon models i sent you"): `to_game` runs `soften` on every merged mesh (smooth shading split at SHARP 38 degrees +
  a face-area WEIGHTED_NORMAL modifier, applied on export; GUN_FLAT=1 turns it off). New shape tools: `rounded(w, h,
  r)` sections and `Part.loft(rings)` (rings of equal point count, capped). gun_rifle: lofted curved magazine in a
  flared well (a cut must stay narrower than the wall it cuts, or it removes the wall), lofted stock wider than its
  1.2 tube bore, dust cover rib/hinge, brass deflector, charging handle latch; gun_hammer front serrations, wider
  trigger guard; `weapon_light` lofted. Anchors did not move. Ids: `out/gun_uploads.txt` is not kept between
  sessions: rebuild it from the ids in GunParts.lua, append the new uploads (later lines win), run gunparts_lua.py.
  Review stills of the game meshes: a scratch Cycles script (build_parts -> to_game -> plain materials).
  Round 4, one-piece bodies (Andy, 2026-11-12: "use moon animator and blender to create better character models?
  the ones right now look too blocky and disjointed"; Moon Animator is a Studio plugin and cannot run here, so
  animations stay code-keyframed). `tools/models/figure.py` (library) + `figures.py` (Conduit, Raider, Brute, Shocker,
  Warden, Sentry; BUILDS = the old rigs' measurements, re-proportioned by Skeleton to human joints at the same
  height: shoulders 0.65x as wide, head 0.168 H, hips at 0.48 H). Soft garments = lofted solids fused by voxel remesh,
  wrinkled, decimated; shells for hood/skirt/collar/cape; hard kit follows one bone. Weights are geometric (Weigher:
  chains torso/arm/leg/head/skirt/cape, each vertex takes the chain of its nearest source solid, then smoothed), max 4.
  One MeshPart per "<Piece>_<Material>"; one tint per piece (asserted). `--export` writes Skin_<Name>.fbx (meshes +
  15 parentless bones named after the limbs, at the limb boxes' centres) and Rig_<Name>.fbx (15 plain limbs
  "<Limb>_Proxy"); `--stills` renders front/back/action. The upload of a skinned multi-mesh FBX arrives as a Model
  with "RootPart" holding the Bones, MeshParts jointed to it by Motor6D, an AnimationController and InitialPoses.
  Game: `Assets.Rigs` = the proxy rigs, `Assets.Skins[kind] = { Id, Tints, Mats }`; `Rigs.Build(id, name, kind)` ->
  attachSkin (moves the skin so its LowerTorso bone sits on the limb, ties each bone to the nearest limb: attributes
  Limb + Rest, welds RootPart to LowerTorso, Model "Skin" tagged "Skin" inside the character, limbs Transparency 1 +
  attribute Proxy, model attribute Skinned). `src/shared/Skin.lua` (client, started from Main): each render step
  `bone.Transform = bone.CFrame^-1 * holder^-1 * limb.CFrame * Rest`, so anything that moves limbs moves the skin
  (Animator, Joints.Pose, physics); every 3rd frame past 140 studs, never past 420. `Assets.Tint(part, color)` sets
  SurfaceAppearance.Color (neutral textures Techcloth/Twill/Gauze/PlateSteel carry `Base`). Gore: a whole corpse keeps
  a cloned skin, a scattered one shows its proxy limbs. WornGear squeezes pieces to Proxy limbs (AUTHORED sizes).
  First person shows skin pieces named *LowerArm*/*Hand*. Not adapted yet: cybernetic limb art sits over the skinned
  arm (the flesh cannot be hidden per limb), the intro cloak was draped on the
  old wider body (the Front got its bodies in round 5).
  Round 5, the Front's soldiers (Andy, 2026-11-12: "These look great ... can you give the front models the same
  treatment?"). figures.py `union` (short olive jacket, canvas webbing, scarf, dust goggles, blue armband) and `pact`
  (long tan greatcoat, tall boots, gas mask, red armband) on one build (`BUILDS["Soldier"]`); recruits are clones, so
  no faces. `Rigs.lua` moved to `src/common` (both places): `Rigs.Skin(char, kind)` re-dresses a built rig,
  `Rigs.Holo(model, color)` = ForceField figure, `Rigs.Statue(kind, cf, parent, opts)` = an anchored skin (gear
  showing was `Rigs.Wear` in round 5; round 6 replaced it with layers and groups, below). attachSkin marks pieces wholly on the head with attribute `HeadPiece`. `src/war/server/Bodies.lua`:
  Init (first in the Front's Main: SurfaceLibrary, StarterCharacter = `Assets.Rigs.Soldier` with attribute
  `StockAnimations`, so `src/character/Animate` (now also in war.project.json) plays Roblox's idle/walk/run and no
  stance animations there), `Dress(char, faction)` after every LoadCharacter (Soldiers.Spawn, Intro run), `Wear`
  (pushWeapon; WornGear only on an avatar fallback), `Fallen(faction, cf, parent)` = `Assets.FrontBodies.Fallen` inside
  the RecruitRemains part. Simulation `figure` = the soldier rig as light (block fallback), the Intro's tank clones =
  Rigs.Statue, `Assets.FrontWorld.Calcified` = the soldier crawling / kneeling (figure.py `Figure.static`, statics=
  on the @figure). Front client: Skin.Start, first person shows every skin piece but HeadPiece ones.
  Round 6, strippable soldiers (Andy, 2026-11-12: "They need to be able to be stripped of all gear, so the base
  clothing layer should look more bare ... their basic battle attire acquired after leaving the tank and entering the
  barracks. They also need rigging for cybernetics and large armor sets"). A body is now layers on one skeleton: the
  base skin Model "Skin" plus Models "Layer_<kind>", each with attribute `Kind`, each a separate skinned upload whose
  bones follow the same proxy limbs (Skin.lua updates all). `Assets.Skins`: `Recruit` (the bare clone body cut into
  Head/Torso/ArmL/R/HandL/R/LegL/R/FootL/R on the new Flesh surface, the tank wrap, and the battle attire: singlet,
  trousers, boots, armband; `Factions` = per-side tints), `UnionKit` / `PactKit` (coat, face wear, webbing, gloves,
  helmet, vest, plates), `CyberLimbs` (groups CyArmL/R, CyLegL/R), `HeavyArmor` (group Heavy). `Groups = { name =
  {pieces} }`: those pieces show only while the group is on; `Covers = { piece = {pieces} }`: a showing piece hides
  those in any layer (coat hides torso and arms, a cyber arm hides the flesh arm, sleeve and glove). Rigs:
  `Skin(model, kind, tints)`, `Layer`, `Unlayer`, `Dress(model, on)`, `DressParts`, `Statue(kind, cf, parent,
  {Groups, Color, Tints, Transparency, Name})`; MeshPart attribute `BaseT` = its shown transparency. Bodies (Front):
  `Dress` (Recruit + the side's kit layer), `Look(s)` = groups from the soldier state (Under while `s.Bare`: the
  intro until the barracks; Attire after; Kit only while a Primary weapon is carried, so a conscript with the free
  pistol fights in the attire; Helmet, Vest, Plates when owned), `Wear`, `Augment(char, "CyberLimbs"|"HeavyArmor",
  groups)` (kept across Wear through character attributes `Group_<name>`), `Fallen(.., on)` + `Strip(fallen)`: a
  looted body stays, stripped to its attire (RecruitRemains attribute `Stripped`). An importer drops bones with no
  weights, so every layer carries an "Anchor" piece that attachSkin destroys. figure.py: `body`, `cut_regions`,
  `split_legs`, `under`, `singlet`, `anchor`, `cyber_arm/leg`, `heavy_armor`, a figure's `layers={kind: pieces}` and
  `looks`; figures.py `Union` (exports Recruit + UnionKit), `Pact` (PactKit), `Augment` (CyberLimbs, HeavyArmor).
  Body upgrade (owner, 2026-12-10: "go back through each system and upgrade ... then character models"): the mesh is
  slimmer than the limb boxes. Skeleton `amesh` 0.8 / `lmesh` 0.93 (over arm_mesh / leg_mesh) scale `arm()` and
  `leg()` radii, and the torso uses `mhw` (chest grows to meet the thinner arm); the proxy boxes, bones and `hw` keep
  the old numbers, so every animation, grip and hit zone stays put (real server: bones moved 0.0000, same pieces).
  Pieces that read the arm or leg size directly use `ar * amesh` / `lr * lmesh`. Also: human palm and fingers in
  hand_solids, slimmer boots and soles, pleated skirt (9 rings x 61), finer remesh (voxel 0.026) and more triangles.
  Cybernetic limbs (owner, 2026-11-12: "Cybernetics come shipped from conduits"): `Firearms.Cyber` (CyberArmL/R,
  CyberLegL/R: Group, Price, Spread, Limb), `Firearms.CyberEffect(fitted)`; the recruit app sells them (Kind
  "Cyber"), `Recruit.Order` takes `Cyber = { id = true }`, `Recruit.Deploy` -> `kit.Cyber`; Soldiers.Arm copies it
  to `s.Cyber` (part of the body from the tank on, not a barracks piece), Bodies.Wear lays the CyberLimbs layer,
  spread and Limb-zone damage use the effect, death loot / unlink / intro refund return the limbs. Both clients'
  apps have Fit / Remove. The heavy set is still given by no item (Bodies.Augment is the hook; Andy's call). Claude's choices, unconfirmed: the Kit-with-a-primary rule, the looks of both layers.
  The arrival thread owns poses, camera, controls and HUD; this pass owns models, textures and the car block in Subway.
- Guns from components (owner, 2026-11-12: "The weapons should be made from the components we animated before, and
  there can be swapped in barrels of differing sizes, attachments, muzzle devices etc. All the cold war era weapons
  ... should be remade in game, like the glock, ak47, m1 garand"). A Front rifle is assembled in game, not uploaded
  whole. Platforms `tools/models/gun_ak.py` (AK, AKShort, AKLong, AK47), `gun_garand.py` (Garand and M14, three
  barrels each), `gun_rifle.py` (AR20/AR16/AR10), `gun_acc.py` (Suppressor, Compensator, ScopePSO, ScopeColt,
  Foregrip); each has `COMPONENTS` (parts group -> Receiver/Barrel/Muzzle) and `anchors(o)` (Muzzle, Optic, Under,
  MuzzleEnd). `gunparts.py --components [--only=]` writes one FBX per component (muzzle devices and accessories at
  their own origin, plus a speck "Ref_Gunmetal" at the origin) and `out/Gun_<Variant>.json`; `gunparts_lua.py`
  writes `src/shared/GunParts.lua` (`Guns[id] = { Grip, Receiver, Muzzle, Optic, Barrels = { Standard/Short/Long =
  { Asset, Muzzle, Under, End } } }`, `Accessories`, `Pieces(gunId, attachments)`, `Key`, `MuzzleEnd`). Verified on a
  real server: a component's pivot is the FBX origin, unrotated; a Blender point (x, y, z) lands at Roblox (-x, z, y) (a turn, never a mirror: test upload 2026-12-10).
  `HeldWeapons.Assemble(weaponId, attachments)` clones the pieces to their anchors; `HeldWeapons.Attach(char, id,
  attachments)` uses it when GunParts has the gun (attribute `Build` = the key; one-piece `Assets.Weapons` model if a
  component fails). Firearms: slot "Barrel" with `BarrelShort` / `BarrelLong` (Velocity, Spread, Recoil, Loudness
  multipliers; `Guns.AttMult`), new Defs AK47 (7.62x39), M1Garand (8 rounds, semi, 7.62x51: Andy 2026-11-12 "the garand fires .308 or 7.62x51"), Glock17, Revolver (6, semi; the pistols use
  whole GunKit models: Front attachments only fit the primary). The app's attachment button reads "Remove" when
  mounted. Still one-piece old models: SKS, Mosin, Makarov. Not done: the tracer still starts at the eye
  (`GunParts.MuzzleEnd` is there for it); Endeavor still uses whole guns (add a `Weapons.Calibers` row when
  component guns go there). Tests: "guns:" in war.lua.
- Gun families and field changes (owner, 2026-11-12: "every family of weapons has its own quirks but can be
  relatively interchangeable. Front soldiers can do it on the fly with smaller attachments or quick change barrels.
  But they can do everything at the barracks"; "the weapons are real, if they arent copyrighted we can use them,
  then build our own attachments"; his list of wanted guns is tarkovforge.com/weapons, a list of real guns only:
  that host is not on this environment's network allow list, and its models are another game's, never copied).
  Firearms: Defs carry `Family` (AK: AKM, AK47; AR: M16A1; Garand: M14, M1Garand); `Firearms.Families[f].Field` =
  slots a soldier may change away from the barracks (AK Optic/Muzzle; AR all four; Garand Muzzle; Other
  Optic/Muzzle/Grip), `CanField(def, slot)`, `FieldSeconds`, `BarracksSeconds`, `MaxSpares` 4. Order:
  `loadout.Spares` (ids; ones that do not fit or are not in the locker are left out) -> `kit.Spares` -> `s.Spares`
  ({Id, Condition}; in the State kit table). `Soldiers.FieldMod(player, slot, id|nil)` (Remote "FieldMod"): primary
  in hand, not busy, the part is a carried spare; barracks = within Config.War.BarracksReach of an own locker or
  in the first link; swaps with the pouch, w.Busy, pushWeapon rebuilds the model; refusals go back as Weapon
  "Refused"(Barracks/Busy/Missing) -> Hud.Flash. Spares drop damaged with the body and return on unlink / intro
  abort. Client: `Hud.Fit` rows above the check panel (Hud.FitSlots = keys 1-4), Main `fieldMod`; app buttons
  Carry / Leave. Display names are model designations ("G17", "3x scope"), no maker brands. Tests: "family:",
  "spares:", "field:", "barracks:" in war.lua, "parts:" in warclient.lua.
  Actions (owner, 2026-11-12: "single shot would be one round fired per action, like the whisper, you need to rack
  it every round ... semi automatic ... the garand or m16a1, and the automatic happens when multiple rounds leave
  the barrel while the trigger is held. That is the ak"): `Firearms.ActionOf(def)` -> Single (BoltAction; selector
  word "Single": Mosin), Semi, Auto ("Auto" in Modes); `ActionNames`; Catalog entries carry `Action` and the app
  prints it. The M16A1 is semi only. M4A1 and M14 keep an automatic setting (Claude's call, not Andy's words). The
  Endeavor side (the Whisper racked per shot) belongs to the train intro thread. Tests: "action:" in war.lua.
  One more per family (owner, 2026-11-12: "I added the domain, start with one additional weapon from every
  family"): a family member is a new receiver on the family's existing barrels. AK74 (gun_ak variant AK74: mag="74",
  brake="74"; 5.45x39), M4A1 (the flat-top AR16 receiver; 30 rounds), M1A (gun_garand variant M1A: synthetic=True;
  semi only); the M16A1 moved to its own receiver ARA1 (a1=True: carry handle, fixed stock; Optic anchor on the
  handle, so gunparts_lua.py now reads Optic from the receiver's variant). `Config.War.GunScale` 0.55: parts are
  0.19 studs an inch, over twice body scale, so Soldiers.pushWeapon passes `{ Scale }` to HeldWeapons.Attach for
  component guns (the Endeavor thread's finding; Endeavor uses 0.5). The site is reachable with plain curl (WebFetch
  cannot resolve it); its list has 172 guns: AK and AR variants, SCAR, G36, AUG, MDR, SA58, SKS, SVT, RPD, PKM, M60,
  pistols (M9A3, M1911, M45, Five-seveN, Glock 17/18C/19X, USP, PL-15, Desert Eagle), revolvers, bolt actions.
- The gun in the view (owner, 2026-11-12: "Can you read the page about ttk testing? It has insane gunplay and
  visuals ... This is exactly what i want for our front world and the visual aesthetic can persist for both worlds.
  The realistic gun handling, recoil, and visuals are the primary goals for weapons in the game"; the game is the
  Roblox shooter TTK Testing by Sable Digital: helmet camera, floaty aim, high lethality; ideas only, its pages say
  nothing on technique and most hosts about it are blocked here). Step 1, `src/war/client/ViewGun.lua` (tuning
  Config.WarMovement.ViewGun): the owner's HeldWeapon is hidden (LocalTransparencyModifier 1) and a local anchored
  copy under the camera is flown each render step. The gun's authored frame is `primary.CFrame * Grip.C1:Inverse()`
  (HeldWeapons' C1 is the primary part in that frame; the weld point is near the top of the receiver, not the
  pistol grip), barrel +Z; the whole pistols are authored barrel +Y (PISTOL_TURN); whole models are shrunk to
  GunScale in the copy; in the view the frame is turned half round. Everything is measured from the copy's parts
  (bounds lo/hi in the gun's frame): the line of sight (the top of the gun, or the middle of parts with attribute
  Component "Optic") runs through the eye when aimed, the firing hand sits `Rifle.Grip` / `Pistol.Grip` ahead of
  it (a rifle's grip is `Pull` ahead of the butt), `Hip` is the
  move from there. Springs (`Spring`/`StepSpring`): `Lag` (the gun trails a turn, clamped), `Recoil` (rotation and
  position kick from Weapon "Recoil"), `Camera` (a punch applied as per-frame changes that sum to zero; the old
  permanent climb in Main stays). `ViewGun.Direction()` goes to the server with Fire (the server already takes a
  direction and only checks it against the body's facing), `ScreenPoint()` moves the HUD dot (`Hud.AimAt`),
  `Muzzle()` starts the own tracer, `Flash()` is a neon ball with a shadow-casting PointLight. Arms: two IKControls
  on the own Humanoid (right hand Transform to a hand frame built on the grip: wrist back and down, palm to the
  gun; left hand Position to the barrel's Under point, at most Reach ahead; poles on the root), targets are Attachments on the copy. Scope housings fade at the eye (`OpticFade`). Measured on the
  real soldier: shoulders (+-0.9, 1.56, 0) from the root, arm 2.26 long, and the camera's eye (root + 1.5) is at
  shoulder height while the head is at 2.29: the view may look out from the chest (not changed; ask Andy).
  Step 2, animation made by code (owner, 2026-11-12, of a demo on X that could not be opened here: "this is
  incredible and was made with fable, meaning no hand drawn animations. We need this. Can you apply the same
  principles fable used here for our weapons? Start with a pistol and carbine"). `src/war/client/GunMotion.lua` is
  pure (no instances): key poses on a timeline joined by easing curves (`Curves`: seg, smooth, outBack, outCubic,
  bump), told the gun's shape, answering each step `{ Parts = { group = move }, Left, LeftWeight, Pos, Rot, Brass }`
  in the gun's own frame. `GunMotion.New(shape, T)`, `:Shot()`, `:Click()`, `:Start("Reload" { Eject, Insert, Rack }
  | "Rack" | "Draw" | "Selector")`, `:Step(dt, { BoltOpen, Checking })`. ViewGun.build buckets the copy's parts by
  the name before "_" (`MOVING`: Slide, Carrier, Charging, Magazine, Trigger; the gun models already have these as
  separate MeshParts) and measures the shape from them (action length, magazine, ejection port, the handle the off
  hand takes, TopFed for the Garand's clip); each step it sets those parts from the motion, moves the left hand's
  IK target, and throws brass (plain Parts flown by hand: gravity, one bounce by raycast). The reload starts on the
  snapshot's Reloading edge with the server's own stage times (Firearms Defs Reload), paced by the snapshot's Busy
  (wear, quick and careful reloads); an empty gun adds the rack, which the server times after Reloading ends.
  `ViewGun.Play("Rack"|"Selector"|"Click")` from Main (T, B, a dry trigger); Y held = the check pose. Tuning:
  Config.WarMovement.GunMotion (Rifle / Pistol: Travel, CycleSeconds, Well, Pouch, poses). Guns with no such parts
  (revolver, SKS, Mosin, Makarov) only get the whole-gun moves. Other players still see the old body poses. Tests:
  "gun motion:" in warclient.lua. Rule: no hand-drawn or recorded weapon animation; new weapon moves go in GunMotion.
  Step 3, handling a step at a time (owner, 2026-11-12, with the demo's link, claude.ai/artifact/HRJ9MeUA7fQJkfBT2GnmH6,
  and three pages on the game Receiver: "Reciever also has distinct weapon handling broken down to their very core
  mechanics, can we implement that with less keys?"; the Receiver pages are blocked here, so this is from general
  knowledge of it, ideas only). Server: `Guns.MagOut(w, keep, quick, careful, done)` (w.Mag = nil; no spare: the
  magazine stays in the hand, `w.InHand`; clears a jam), `Guns.MagIn(w, done)` (fullest spare, or InHand topped up
  with loose rounds one by one), `Guns.Reload` = whichever is next; nothing racks but `Guns.Rack`; Snapshot `Step`
  ("Out" / "In") and `StepKeep`. Keys: R = next magazine step, T = the action, no new keys. GunMotion sequences
  MagOut (Keep: stripped by hand to the pouch; else it falls: `DropMag`, ViewGun flies a copy), MagIn (stops
  `Seat.Short`, backs off `WindUp`, driven home, `Rebound`, `Tug`), Rack, Release (a pistol's locked slide over a
  loaded magazine: ViewGun.Play turns Rack with `Locked` into it). What the demo's code does, applied: every contact
  is a named mark on the timeline that fires a jolt into the gun's springs (`GunMotion.Jolt`: Strip, Seat, Tug, Back,
  Home -> `motion.Kick`), `Hide` (no magazine in the well; the gun stays tipped by `Bare`), the off hand's target is
  smoothed, `Land` (a jump or landing dips the gun), `FirstShot`. Hud: NO MAGAZINE [R], MAGAZINE EMPTY [R], BOLT
  OPEN [T]. Tests: "handling:", "reload:",
  "mags:" in war.lua, "gun motion:" in warclient.lua.
  Step 4, fingers (owner, 2026-11-12: "i think we need fingers"). The body's hands are mittens on one bone, so in
  the first-person view they are hidden and a hand of 17 separate pieces is drawn on each wrist: `tools/models/
  hands.py` (palm with the cuff that fills the sleeve, thumb mound, three joints a digit; Flesh, HideLeather,
  PlateSteel) -> `Assets.FrontBodies.Hands` (one upload, 51 MeshParts; a piece arrives unrotated, centred on its
  box), `tools/models/hands_lua.py` -> `src/shared/HandParts.lua` (knuckle places, lengths, radii, centres).
  Bodies.Init clones the pieces into ReplicatedStorage.ViewHands and registers collision group "ViewGun".
  `src/war/client/Fingers.lua`: the hand's frame is wrist at the origin, fingers -Y, thumb side -Z, palm -X on a
  right hand (side 1); `Chain` (joint frames from angles), `Close` (each joint turns in Step degrees until a ray
  along the inside of its bone hits the gun copy: one rule for every gun, magazine and handle), `Reach` (the
  trigger finger's two-joint reach to the Trigger piece's face; it lies along the frame, `Register`, until aiming
  or TriggerHold after a shot), `Grasp`, `WristAt(side, point, normal, toWrist)` (lays the palm on a point),
  `Step` (finds the body's shown hand piece Hand/Glove/CyArm..Hand for material and tint, hides the body's own,
  solves every SolveEvery, eases at Rate). ViewGun: the copy's parts are in group "ViewGun" with CanQuery; the
  right palm sits `Fingers.Right.<Rifle|Pistol>.FromTrigger` from the trigger; both arm IKControls are Transform
  type now (the hand's turn matters); the left hand's frame comes from `Fingers.Left.<Support|Cup|Mag|MagPistol|
  Clip|Handle>` by GunMotion's new `Grip` answer, and slides back along a long gun to stay within ArmReach.
  Tuning: Config.WarMovement.Fingers. Real server, probe poses on the M4A1, G17, AKM: trigger finger 0.015-0.019
  from the trigger, wrists within the arm's 1.70 except the AKM's magazine reach (1.72). Other players still see
  mitten hands; Endeavor has none of this. Tests: "fingers:" in warclient.lua.
  Not done (next steps, in order): the camera and lighting pass, layered gun sound; the revolver's cylinder and
  hammer, a bolt for the Mosin; the same in Endeavor (told the train intro thread);
  Tests: "view gun:" in warclient.lua.

- Wounds (owner, 2026-11-12: ticked every row of the reference pick page; the build plan is
  docs/Reference-Picks-Plan.md, 7 rounds, this is round 1; ideas from Tarkov's health system, nothing copied).
  `src/shared/Wounds.lua` = pure rules: parts Head/Chest/Stomach/ArmL/ArmR/LegL/LegR, each `Config.Wounds.Parts`
  share x `PartScale` (2) of max health (the Humanoid stays the pool that ends a life; a head or chest at zero
  kills too; non-bullet hits take only `HeadBlow` 0.4 on the head), `Hit` -> {Killed, Bled Light/Heavy, Broke,
  Out, Lost}, `BleedTick` (never empties a vital part on its own), `Heal` (spread over hurt parts not at zero, x
  PartScale), `Effects` (Speed, NoSprint, NoJump, Shake, Melee), `Treatments` (Bandage, Tourniquet, Hemostat,
  Splint, Painkillers, SurgeryKit), `Mend`, `Attributes`. `src/common/WoundService.lua` keeps each character's
  state in both places and sets the attributes W_<part>, Bleed_<part>, Broken_<part>, Lost_<part>, Pain,
  Concussed, WoundSpeed, WoundNoSprint, WoundNoJump, WoundShake, Hunger; `Hit`, `Bruise` (plate-stopped round),
  `Concuss`, `Treat`, `Dress` (Front H), `Feed`, `Mend`, `Replace` (cyber limb ends a loss), `HomeHeal`, `Push`; a
  full Humanoid pool restores every part but a dead limb; hard landings break legs. Endeavor: `src/server/Medicine.lua`
  (Init from Main in a pcall) wires it: Combat.applyDamage -> Hit for player victims (WoundKind from weapon family:
  Blade/Spear Cut, guns Bullet, Explosive Blast), melee x Effects.Melee, shot drift from WoundShake, plate-stopped
  rounds on players -> Bruise, Destruction.Concuss, Stats (WalkSpeed x WoundSpeed, no sprint, no jump),
  Inventory.Use (`def.Treat` / `def.Food`; a pure treatment with nothing to treat is kept), Hideouts medbay ->
  HomeHeal, Frontier's doctor cot in the Reach (`Medicine.Doctor`, Config.Wounds.Doctor), Autonet.Fitted -> Replace,
  scars (profile.Scars, Cut >= ScarMin, parts welded on the limb, wiped with the body), hunger (Ration Food 45;
  stamina regen x StaminaRegenLow under Low; starving at 0). Front: Soldiers.Spawn attaches, `Soldiers.Damage(...,
  at)` bruises under plate and wounds (zone -> part when no point), Explode concusses within Concussion.Radius,
  the dressing (H) = `WoundService.Dress` first, spread x (1 + WoundShake x SpreadPerShake); the client paces
  WalkSpeed by WoundSpeed/WoundNoSprint. `src/shared/WoundFx.lua` (both clients) = the body outline lower left
  (shows only while something is wrong), pain blur, concussion grey and sway, hunger line. Not done: a lost limb has
  no look yet, wounds do not survive a rejoin, Endeavor players still have no plate zones of their own. Tests:
  "wound:" in scenario.lua and war.lua, "woundfx:" in client.lua.

- The kit and two weapons (round 2 of docs/Reference-Picks-Plan.md; Andy: "The weapons they equip should animate onto
  the character's rig, with specific points for each weapon. The kit should revolve around having body armor or plate
  carrier, or tactical vest and a belt for attaching a sidearm, or meds or other gear"; "just a combo count in the
  corner"). Armor slots `Rig` and `Belt` (Armor.Pieces PlateCarrier, TacticalVest, DutyBelt, DropLegRig: Holster
  Hip/Thigh/Chest, Mags, Meds, Plate; `Armor.Kit(worn)`). `src/server/Kit.lua`: profile `data.Second` = the carried
  weapon; `Kit.MountFor` (Config.Kit.Long families -> Back, else the kit's holster or nil), `Kit.OnEquip` (from
  Gear.EquipWeapon: the old hand weapon goes to Second if it has a mount), `Kit.Apply` (from Stats.Apply: draws
  "KitWorn" parts, sets char attrs Vest (plate rating: Combat.HitZone), KitMags, KitMeds, Second; stows the second
  weapon as "StowedWeapon" through HeldWeapons.Attach opts {Name, Part, C0} and `seat` turns the grip-to-middle line
  onto the mount's direction, verified on the real body), `Kit.Swap` (Remote "Swap", key 1; Combat.CanSwap /
  Combat.Swapped keep the chain), `Kit.QuickMed` (Remote "QuickMed", key 2). Combat.Attack(player, aim, intent):
  the chain continues across a swap; Config.Kit.Delay (a held beat -> heavier step, label "Delay"), Roll (attack
  within Roll.Window of a dodge -> thrust), intent "Forward" (lunge, CombatEvent "Lunge" to the client) / "Back"
  (rising cut that launches, `mods.launches`); `pop(.., shot)` lets rounds keep a juggled body up on their own count
  (Config.Kit.ShotPop). `src/server/Knock.lua`: a blow that would kill a player knocks them instead (attr Knocked,
  prompts PickUp X / Finish F, death after Knock.Seconds, once per Knock.Again; Combat.CanAct false; Stats crawl).
  Client `src/client/Style.lua` (Start(gui) from Main): middle-mouse lock-on (camera lerps to the target after the
  camera step; no mark through walls), `Intent()`, keys 1/2, the combo count (upper right), the lunge push, the swap
  reach (Joints.Pose), Prone_Idle/Prone_Crawl while knocked. Tests: "kit:", "knock:" in scenario.lua, "style:" in
  client.lua. Not done: a drawn knocked pose on other players' screens, magazines and meds shown in the pouches,
  NPCs that lock on.
- Guns and ammo (round 3 of docs/Reference-Picks-Plan.md; Andy: "a whisper emp round that discharges if it hits
  the target, no immediate alert if it hits a plate, and aggro if it hits flesh"; the rest of the round from his
  ticked rows, ideas from Tarkov and Metal Gear, nothing copied). Tuning: `Config.Guns`. Endeavor: `Weapons.Loads`
  (Round22Emp, Round9AP, Round9HP, Round556AP, Round762x39AP: Pen added, Damage, Flesh, Emp), `Weapons.Round(item)`,
  `LoadsOf(cal)`. Combat: `loaded/spares/heat` per player and weapon; `ammoOf` (the load in the magazine) replaced
  weapon.Ammo in magOf/Reload/spendAmmo; `Combat.SelectLoad` (Inventory.Use of a cartridge; profile data.Load[cal]);
  Reload kinds Swap (a loaded spare: Config.Guns.Spares + KitMags), Hand (HandBase x ReloadSeconds + PerRound per
  round; also a load change), Spare (R on a full magazine); char attrs AmmoItem, Load, MagSpares, Heat, Jam,
  ArmFatigue. Ranged pulse: st(char).round from spendAmmo; EMP sets the target's `Radio` false (fx "Emp"), on plate it
  returns before Ping/Deflected; `Combat.WearPlate(model, zone, rating, 0.5 x (1 + Pen))` -> `<zone>Wear`, at
  PlateHits x rating `<zone>` 0 + `<zone>Broken` (Kit.Apply keeps VestBroken); a stopped round with |look . normal| <
  Ricochet.Dot reflects into a second raycast (fx "Ricochet"). Heat per shot (Pistol/Rifle/Auto), a cooked gun is
  refused until under Hot; drift from heat and ArmFatigue joins WoundShake. Jams `Combat.Jam(player, kind)`
  (rollJam: Base + Heat x h^2 + wear), Rack (T) clears Feed/Stovepipe, Reload clears DoubleFeed. `fatigueTick` in
  the Combat Heartbeat. Stealth guards carry attr `Radio` (callOthers reaches Config.Guns.RadioRadius while it
  works). `Kit.DropGun(cf, id)` / `Kit.Grab` (NPC spoils drop their gun beside the body; X takes it into the hand).
  Permadeath remains carry a `Tag`; `Frontier.Buy("SellTags")`. Client: Main's round counter (load name, spare bars,
  red on a jam), Load button on cartridges, fx Emp/Ricochet/PlateBreak/Jam; `Style.Gun` (RangeMark under the dot
  while aiming, sway from ArmFatigue, HeatSmoke on the held gun). Front: `Firearms.Loads` (Ammo, AmmoAP, AmmoHP: locker
  units), `LoadOf`, `JamKinds`, `JamSeconds`; Recruit.Order `Load` (kept when an order omits it), Deploy `kit.Load`,
  `kit.Loose` (Config.War.LooseMagazines). Guns: w.Load/Loose/Heat/HeatAt/JamKind/Cooked, `Guns.Heat`, `HandLoad`
  (no spare: thumb loose rounds in), Rack clears a Stovepipe, Unjam by kind, a reload clears any jam, Trigger "hot",
  Shoot: load Pen/Damage, heat spread, a glance off plate (onHit returns true when Soldiers.Damage's stopped share >=
  0.6) continues once on the mirror line (Weapon "Ricochet"). Snapshot adds Load, Loose, Heat, JamKind, Fatigue.
  Soldiers: `FatigueTick` (0.5 s loop; Def.Weight), `DropGun`/`Grab` (a dead recruit's primary lies whole; X swaps),
  tags (`s.Tags`, taken by stripping, `PayTags` at standDown). Clients: Hud.Range + el.Load, jam kind text, HOT;
  GunMotion state `Tired` sway. Tests: "ammo:", "emp:", "plate:", "heat:", "jam:", "mags:", "arms:", "drop:",
  "tags:" in scenario.lua and war.lua. Not done: NPCs who pick up guns, radios that call outside a stealth level,
  tags with the dead conduit's name, the Front's other players' views of a hot barrel.
- Stealth (round 4 of docs/Reference-Picks-Plan.md; ideas from Metal Gear, nothing copied). All in
  `src/server/Stealth.lua` + Config.Stealth (Reflex, Sleep, Bolt, Hide, Disguise, Adapt, Question, Shift). `alert(g,
  player, instant)`: the first sighting puts the guard in state "Spotted" for Reflex seconds (halted, staring; World
  "Reflex" to that player; a throw or takedown still works in it) before the real alert; wounds, plate hits, blows,
  a broken hold and an opened locker are `instant`. A real alert adds to the level's attribute `Alarms` (to
  Adapt.Max): sight range x (1 + Sight x alarms), fill x (1 + Fill x alarms); from CheckHiding on `investigate` picks
  a locker near the spot (`g.checkSpot`) and the guard walks to its door. Lockers: `Stealth.HidingSpot(cf, parent)`
  (tag "HidingSpot", X prompt), `Hide`/`Unhide`/`Hidden`; hidden = char attr `Hidden`, root anchored, Exposure 0,
  Combat.CanAct false, the NPC fight filter skips you; client `Stealth.Locker` (Main) = helmetcam on/off. Placed in
  Barrens (4) and Subway (2). Sleeping dart: load `Round22Sleep` (Weapons.Loads `Sleep`), Combat fires
  `Combat.Slept` on flesh (no damage), `Stealth.Dart` -> `g.sleepAt` (head: at once) -> `fallAsleep` = Down + attr
  `Asleep`, wakeAt Sleep.Seconds. Bolt: item `Bolt` (Throwable "Bolt") -> Inventory.Use -> `Stealth.ThrowBolt` (arc
  by raycasts, World "Clatter", Noise "Clatter"); key 3 in client/Style. Clothes: Armor slot `Cloak` (SootPoncho
  Conceal 0.3, SentryUniform Disguise), Armor.Kit -> Kit.Apply char attrs `Conceal` (Exposure x (1 - Conceal)) and
  `Disguise` (fill x Disguise.Fill beyond Close unless Search/wary); drawn in drawKit. Question: Cqc "Question" ->
  `Stealth.Question` (once per guard): World "Question"(guard, line, crew, crate, seconds) -> client
  `Stealth.Answer` (subtitle + Highlights, DepthMode Occluded); prompt "E TALK". Shifts: state "Asleep"
  (`SetAsleep`, neck droop by Joints.Pose; sees only within Bump; non-step Noise within reach x WakeNoise wakes him;
  Rules.TakedownKind gives Rear from any side), `Stealth.Shift(level, share)` from Barrens.Reset (each hour).
  Tests: "reflex:", "adapt:", "hide:", "dart:", "bolt:", "clothes:", "question:", "shift:" in scenario.lua,
  "stealth4:" in client.lua. Not done: darts on players, a disguise that a guard can see through by behaviour,
  crawl spaces, the hour's time of day (round 6).
- Builds (round 5 of docs/Reference-Picks-Plan.md; ideas from Cursed Gear and Tarkov, nothing copied). Rules in
  `src/shared/Builds.lua` (pure), tuning `Config.Builds`, server `src/server/Builds.lua` (Init from Main in a pcall),
  client `src/client/Build.lua` (rows at the end of Main's renderLoadout, K, the open book readout, stone glow).
  Lineage: Gear compute rolls `data.Lineage` once per life (`RollLineage`: Empty 1%, Rare 6% = two stats, Good 25%
  = +2, else +1; `LineageStats`, `BatchName` "LINE 9 . BATCH nnnn"). Empty body: d.Empty (char attr `Empty`):
  Combat.Flicker refuses, SkillRunner refuses, autoSlot skips, ChargeGain 0, Health/Damage/Posture/ParryBonus up,
  applyDamage stretches the first stun on a victim per FirstWindow (`vs.emptyHit`). Implant load: `Builds.Load` walks
  Cybernetics.Slots in order against Base 7 + the core's `LoadCap` (Neural 4, Plated 3, Overclock 1); pieces past it
  are skipped in Gear compute (d.Load, d.LoadMax, d.Overloaded). Actives: piece `Active` (NeuralCore Quicken: cooldowns
  x0.5 for 10 s; OverclockCore Spike: next skill x2 within 15 s), Remote "Active" (K), `Builds.CooldownMult`,
  `TakeSpike` in SkillRunner.Use. Chips: items Type "Chip" (Data = true), `Rules.Chips[id].Skill`, `data.Chips[skillId]`,
  `Builds.Fit/Unfit` only at `Hideouts.AtBench` (Use from the pack fits); SkillRunner: Focus (cone, FocusReach), Hook
  (`SkillRunner.Hook`: pull + stun), Trail (`SkillRunner.Trail`: a "PhaseTrail" strip that hurts once per body), Breath
  (clears light bleeds, pain x0.5), Mirror (`Combat.State(char).mirrorUntil` -> applyDamage adds posture to the
  striker), Arc (`arcJumpUntil` -> a charged hit in pulse's strike jumps once). Vows: `data.Vow` (OpenBook: char attr
  `Vow` -> client stamina line for others, stamina + posture of whoever you face; LightHand: damage x0.75, xp x1.5;
  ThinSkin: health x0.7, charge x1.5), Terminal actions "Vow"/"Break". Grades: `Knowledge.Grade` (4 .. 0 = SPECIAL,
  survives with an uploaded stack); Terminal.BuildBoard sets def.Grade (Raid and High 3, Severe and bounties 2) and
  adds Trial_3 (a Medium site), Trial_2 (the raid), Trial_1 (a bounty), Trial_0 (a Severe site); State rows carry
  Lock/Trial; a passed trial sets the grade; `Builds.OnDeath` (Permadeath.Handle) drops trials in hand; the Blackout
  gate (Raids join) needs `Builds.CanRaid`. Carried pay: every Endeavor xp/credit source calls `Builds.Earn` (NPC
  kills, devour, player kills, quests, raids, contract credits): `data.Carried`, banked by `Builds.Bank` when
  `Hideouts.AtBay` (own built bay, or any free bay's lift with no bay; checked every second); the death screen shows
  what was lost; StatsChanged carries CarriedXp ("+n" on the level line). Practice: `data.Practice` (Endurance per
  second sprinting -> MaxStamina; Reload per reload -> Combat.Reload seconds x ReloadMult; Search per item revealed ->
  Loot reveal wait x SearchMult). The stack slot: `Knowledge.Stack` ({Id, Count}, Config.Builds.Stack.Slots 3) takes
  only `Items.Defs[id].Data`; Remote "Build"(Fit/Unfit/Store/Unstore). DataShard used at home = Stats.AddXp now.
  Respec: `StillBasin` in the Rootwork (pocket centre + (34, 0, -30)): stones touched in RAIN, ROOT, VINE, SEED
  (`Builds.Touch`) raise the basin for Respec.Window; `Builds.Respec` once a life (data.Respecced). Tests set
  Config.Builds.Lineage to zeros at the top of scenario.lua and stress.lua (a random batch would move the stats).
  Tests: "batch:", "empty body:", "load:", "active:", "chips:", "carried:", "vow:", "grade:", "practice:", "stack:",
  "respec:" in scenario.lua, "builds:" in client.lua. Chip and shard icons (2026-12-11): icons.py `chip()` /
  DataShard -> Assets.Icons (materials Board, Die, Gold, Chip<Skill>). Not done: a drawn look for the empty body,
  Hook/Trail/Mirror/Arc have no sound of their own, NPCs have no Stamina attribute (the open book reads full).
- World and money (round 6 of docs/Reference-Picks-Plan.md; ideas from Tarkov, nothing copied). Tuning
  `Config.World` (Sky, Party, Runs, Keys, Craft, Fuel, Condenser, Loyalty, Exchange, Drop). `src/server/Sky.lua`:
  Cycle.Run -> `Sky.Roll` (time of day: Natural share moves to the next in Sky.Order, else any other; weather
  Clear/Rain/Fog), `Apply` sets Lighting + workspace attrs TimeOfDay/Weather; `SightMult` (NPC aggro above Y -100),
  `NoiseMult` (Stealth.Noise; rain, open air only). Client Air: rain emitter on the camera, fog adds Atmosphere
  density/haze, `holdSky` keeps the green pockets ("Clean" air) at Sky.Pocket locally. `src/server/Party.lua`: player
  attr `Party` = leader UserId, `Allies` (Combat.applyDamage returns "none"), `Members`, Invite (InviteReach),
  Accept/Decline/Leave, Remote "Party", World "Party"(ids, leader)/"PartyInvite"(id, name); Terminal shares NPC kills
  within ShareRadius. `src/server/Keys.lua`: rooms with a LockedDoor (X "Unlock", key used up, World "Unlocked"), an
  anchored crate rolled from a table; Strongrooms (StrongroomKey, table Vault) by `clearSpot` near each core district,
  the S4 Store cage (ShelterKey, table Barrens + DataShard) in the hall; Cycle.Run -> `Keys.Reset`. `src/server/
  Runs.lua`: one run at a time in Barrens Hall 2, board "WorkOrders" at the shaft foot; tasks Drain/Carry/Fuses/Copy/
  Cage (Start/Step/Stop/Heard), members = party within JoinReach, `finish` pays Items.Roll("Barrens") +
  Builds.Earn; char attr `RunCrate` (Stats speed/jump, Combat.CanAct); Stealth.Noise -> `Runs.Heard`; World
  "Run"(task, seconds | nil). `src/server/Economy.lua`: `Powered`/`Refuel` (h.Fuel; Hideouts turret/alarm need
  `Hideouts.Powered`; bay model attrs Dark/Fuel/Craft/CraftLeft/Condensed via `Mark`), `Queue` (Inventory.Craft hands
  over recipes whose output Type is in Craft.Seconds: bench only, h.Craft, 2x pace + fuel burn while powered, done
  into the vault else the pack), `Condensed`/`Drain` (module Condenser, h.CondenserAt, os.time), `Loyalty`/
  `AddLoyalty` (Knowledge.Loyalty; Terminal `pay(.., contact, need)`, contracts PerContract; House/Market `Loyalty`
  fields; `Terminal.Swaps` -> `Swap`), `Found` (Loot.Take -> data.FoundRun) / `BankFound` (Builds' home tick ->
  data.Hideout.Found) / `Sellable` / `List` ("id:count:step", Mults x Values[type], Fee) / `Unlist` / `Take`
  ("sellerId:index"; online sellers only; Hideout.Rep -> Slots), `Drop` (Fixer, Loot crate at site.LiftCFrame after
  Delay), `State` -> Terminal.State.Economy; Terminal actions Swap/List/Unlist/Take/Drop. Client `src/client/Bay.lua`
  (Start from Main: party rows upper left, invite card, run clock, Unlocked flash, Dark bays flicker; `Rows` on the
  L panel: invite answer, members, Invite buttons; `TerminalRows` at the end of renderTerminal). Tests: "sky:",
  "party:", "keys:", "runs:", "fuel:", "craft:", "condenser:", "trust:", "swap:", "exchange:", "drop:" in
  scenario.lua, "bay:" in client.lua. Not done: the Fuses can only be cut (not shot), runs give no Front reward, the
  exchange has no search or partial buys, the strongroom look is plain parts.
- Things you make (round 7 of docs/Reference-Picks-Plan.md, the last). Tuning `Config.Make` (Arm, Breaker, Cable,
  Thrall incl. Front, Companion, Proxy). K: client/Build records KDown; a tap (< Make.Arm.Hold) fires Remote "Active"
  on release, client/Make fires Remote "Arm"(camera look) once the hold passes it. `src/server/Arms.lua`: Cybernetics
  pieces `BreakerArm` / `CableArm` (`ArmActive`; ImplantLibrary reuses the servo arm / gauntlet meshes); `ActiveOf`
  (right arm first, not overloaded, condition > 0), `Fire` (Breaker: Combat.State(char).spendUntil/spendArm, which
  Combat's strike spends on the first landed melee blow: x Mult, GuardBreak, Unblockable, launch, then `Arms.Spent`
  sets data.Condition[id] = 0; Cable: raycast, CombatEvent "Cable"(char, point) to all, a body is stunned and pulled
  (NPC velocity, a player's own client via World "Cable"), a wall pulls you), `Spent`. `src/server/Thralls.lua`:
  item `Shackle` (Inventory.Use -> `Capture`: nearest `Shackleable` NPC within Reach, needs bay module `Holding`,
  MaxKept; data.Hideout.Thralls {Type, Name "UNIT nnnn"}), `Draw` (Rigs.Statue per thrall in the model "HeldFigures"),
  `Release` (h.Debts -> unsigned Barrens crate at site.LiftCFrame after DebtDelay hours), `Reprogram` (data.War.Thralls),
  `Hour` from Cycle.Run (Escape / EscapePowered -> h.Invaders), `Invade` (NPCs.Spawn x InvaderHealth, attrs Invader +
  Investigate, OnDied takes it off the list), a loop every InvadeEvery. Terminal State `Thralls`, `Invaders`; actions
  Release / Reprogram. `src/server/Companions.lua`: data.Hideout.Companion {Kind, Name, Health}; part-built bodies
  (`buildDog` Dog/Cyberdog/Hybrid with a Humanoid, `buildDrone` anchored); `Summon` on every CharacterAdded, `Keep`,
  `Dismiss` (Remote "Companion"), `UseItem` (items Cyberdog, DroneShell; CyberGraft at site.AutonetAt turns a Dog into
  a Hybrid), strays per Megacity pocket (`Tame` with a Ration), `think` (follow, leash, nearest NPC-tagged hostile
  within Aggro, Bite / Shoot through Combat.Damage, Sniff -> World "Sniff"(parts)). Models carry attribute `Owner`:
  Combat.applyDamage returns "none" between an owned model and its owner. `src/server/Proxy.lua`: bay module
  `ProxyFrame` (X "Link / unlink"); `Link` / `Unlink` = `swap`: player attr `Proxy`, data.ProxyLinked, a pending spawn
  CFrame read by `Lifecycle.Override` in placeFor, Lifecycle.Spawn, tint, Stats.Apply (MaxHealth x Health), statue
  "Resting" in the bay; Items.Carry x Carry while linked; Combat melee x Melee, rounds x Gun, drift x Spread. Lifecycle
  onDied(player, char) ignores a body that is no longer player.Character and asks `Proxy.Lost` first (drops the pack
  as "Wrecked drone" remains, h.ProxyLost -> Rebuild cost, swap back; no permadeath). `Proxy.CombatLog` replaces the
  combat-log wipe while linked. `Hideouts.Rebuild(player)`. Front: `src/war/server/Thralls.lua` (`Field` from the end
  of Soldiers.Place: up to Front.Max soldier rigs in the side's kit with attrs Owner/Thrall/Faction, walk toward
  Battlefield.Crest(Hill.Current()), shoot enemy-faction players in sight through Soldiers.Damage; death removes it
  from data.War.Thralls; `Recall`, `Fielded`). Client `src/client/Make.lua` (Start from Main: the arm on K held, the
  cable pull, the line, sniff highlights; `Rows` on the L panel: companion + Dismiss, proxy linked; `TerminalRows`:
  the holding frame). Tests: "arms:", "thrall:", "companion:", "proxy:", "bay:" in scenario.lua (at the end), "make:"
  in client.lua, "thralls:" in war.lua. Not done: companion models are parts with no animation; NPCs do not attack
  companions; the drone and thralls on the Front are not seen by name; the invader's damage is the type's own.
- The gun in the hand and fingers on every body (owner, 2026-11-12, of the Front's v40-v43 gun work: "Can anything
  be gleamed from this for endeavor's side? They can also go first person, but it isnt a priority. I do think they
  should also get fingers, therefore theyd also need them in third person. Your call, i really want the melee to
  shine ... the particle effects sounds and everything else should be portable"). `src/shared/GunMotion.lua` and
  `src/shared/Fingers.lua` moved from war/client (the Front's files there forward to them). GunMotion shape
  `Manual` (a hand-racked gun: a shot does not cycle, the rack's Back mark throws the case) and `Marks` in Step's
  answer. `src/client/GunFeel.lua` (Init and reach through `Handling.GunFeel`; Config.GunFeel): every body within
  Range holding a gun (players + "NPC"-tagged) gets a GunMotion on its real HeldWeapon: pieces move by rewriting
  the welds locally (each part's Weld.C0 to the first part, the first part through Grip.C1; `D = F * whole * m *
  F^-1`, F = Grip.C1^-1 * PISTOL_TURN for whole pistols), whole-gun moves x WholeShare plus a spring kick per shot;
  `Shot(char)` -> muzzle point (Main's "Bolt" tracer starts there; flash with a shadow light within ShadowWithin,
  smoke puff), `Reload(char, seconds)` = MagOut (Keep) / MagIn / Rack or Release by Config.GunFeel.Reload shares of
  the server's time, `Rack`, `Click`, `LeftGrip(char)`; an IKControl "GunFeelLeft" on the left arm, weighted by
  the move; cases and dropped magazines in the camera. Sounds (tools/sounds/gunfeel.py): BrassTink, MagOut, MagIn,
  SlideBack, SlideHome, ActionCycle, MagDrop, ShotTail; shots past FarSound are ShotDistant. `src/client/Hands.lua`
  (`Handling.Hands`; Config.Hands): the nearest Max bodies within Range hide the skin piece "Hands_*" (attribute
  `JointedHands`, first person keeps it hidden) and wear two 17-piece hands from ReplicatedStorage.ViewHands (the
  Endeavor server clones Assets.FrontBodies.Hands there in the background), scaled by hand size (Reference = the
  soldier's hand), placed with BulkMoveTo at render priority 2006. A hold is solved once per kind/side/aim/radius
  against an analytic handle in the palm (`handleCast`), never by rays per body: Grip/Haft (melee, radius from the
  weapon's `GripRadius`), Fist, Pistol/Rifle (index along the frame, on the trigger while `Aiming`), Support, Cup,
  Mag, Pinch, Grab, Open; the off hand takes the haft's hold when its palm comes within OffHandReach of the weapon
  line. Melee handles are seated in the palm: `HeldWeapons.MeleeGrip` (the Grip_ part's radius out from the palm
  side at the palm's height, scaled to the hand, along -0.3 as before); verified on real Conduit/Brute/Raider
  bodies: finger pieces sit on the handle's surface (0.175 for a 0.14 grip). Pistols held by the grip (owner, 2026-11-13: "fix this please"):
  Endeavor's pistols (Weapons `Model = { Grip = "Handgun", Scale = 0.45 }`) are laid in the palm by
  `HeldWeapons.HandgunGrip` (the Grip_/Grips_ part, else the magazine, on the palm cylinder that client/Hands closes
  round: axis across the palm tilted 16, grip raked 18, the bore along the fingers' line). Attach's Grip weld puts
  the origin at C0 * C1^-2, not C0 (every older grip was tuned around that), so HandgunGrip multiplies by C1 twice.
  The model attribute `BarrelY` tells GunFeel the frame. Pistol_Ready, Aim_Pistol, Reload_Pistol, Cover_Idle,
  Intro_Draw and Intro_Rack were re-solved by analytic arm IK on the real body for that grip (scratch solver: the
  body's joint offsets dumped from a real server, numpy FK, elbow swivel and forearm twist chosen for the straightest
  wrist): change them with the grip. Real server: aiming, the bore is level and dead ahead (0.6 degrees); the grip
  centre sits on the palm; the right fingers rest 0.00-0.07 from the frame. The Front's pistols keep GRIPS.Pistol. First person in Endeavor got nothing new (not a priority). Tests: "gunfeel:", "hands:" in
  client.lua.
- Gait, weighted swings, the drag, limbs (owner, 2026-11-13, from two Studio clips: "all the attack animations are
  broken and so are the walking, the take down looks good, but instead of a carry the player should grab just like
  snake in metal gear, and loot them from there or drag them along. instead of gibbing like the characters do, limbs
  should specifically fall off, and only when impacted directly by enough of a damaging hit. blunt weapons break more
  often and dismember less ... the combat swinging needs more weight"; Devil May Cry clips as a reference for weight,
  ideas only). Pose previewer: `blender -b tools/models/out/Skin_Conduit.blend --python tools/anims/preview.py --
  <outdir> Walk@0,0.12 Swing_SlashR ...` renders any anims.py animation on the real skin (Cycles CPU; env W, H,
  SCALE, SAMPLES, BACK, SWING=light|heavy[,twoHandOffset] draws the IK arms and the weapon); look at poses there
  before uploading. Gait: anims.py `gait()` (stance/swing leg curves, `grounded` puts the lowest foot on the floor;
  `--speeds` prints studs/s at speed 1: Walk 4.7, Jog 15.1, Run 25.5, Crouch_Walk 3.0). `character/Animate` picks
  Walk / Jog (from 8) / Run (from 19) and plays each at speed / its pace, negative when moving backward; Movement
  turns the hips into a sideways move (Config.Movement.HipTurn). `Rigs.Animate(model, hum, stock)` gives NPCs the
  same Idle/Walk/Jog (Front callers pass stock = true). Arms: `src/client/ArmIK.lua` (`Hold(char, side, grip, aim,
  {Pole, Optional, Weight})` every frame in root space; two-bone solve from the real shoulder written to the joints'
  Transform on Stepped, fades back to the animation). Rule: swing and guard arms go through ArmIK, never C0 offsets.
  Main `swingPose` puts the right hand on the traced blade's grip (left hand on the haft for Hammer, Spear and heavy
  attacks), with a chambered elbow in the wind-up and overshoot after the strike; Swing_* body animations coil at
  0.26-0.4 and overshoot at 0.68. Drag: `Stealth.Carry` is a collar drag (forced crouch, body trails on the floor
  behind the hands: Config.Stealth.Cqc.Carry Ahead/Collar/Length; `Search` works on the body you hold; `DropBody`
  leaves it where it lies; arm animation "Drag"). Limbs: `src/server/Dismember.lua` (Config.Dismember): a blow counts
  only when its contact point is on an arm or leg (`LimbAt`); share of max health >= Sever[kind] takes it off at the
  elbow / knee, >= Break[kind] breaks it (Cut severs at 0.22, Blunt at 0.55; Blunt breaks at 0.16, Cut at 0.6);
  `Combat.LimbHit` hook before TakeDamage (enemies only; players' limbs stay with WoundService, which calls in for
  the look); attributes `Lost_<part>` / `Broken_<part>` / `Severed_<part>`, limb parts `Severed`; shared/Skin folds a
  severed limb's bone inside the upper limb (the one-piece mesh cannot be cut); falling "SeveredLimb" piece, "Stump"
  cap; enemy `LimbDamage` (NPCs strike) / `LimbSpeed`, bleed. Gore never scatters a body now (a blast takes 1-2
  limbs). `src/client/Limbs.lua`: blood, Lose_* reactions, the hanging broken arm, the hop. The head never comes
  off. Not done: a wider swing trail, a carry pose for a melee weapon at rest, a player's weapon when the right arm
  is lost, players seeing their own stump in first person. Tests: "drag:", "limbs:" in scenario.lua, "guard:",
  "swing:", "arm:" in client.lua.
  Melee feel (owner, 2026-12-10: "go back through each system and upgrade in this way ... then character models and
  gameplay"; melee first, Claude's pick): `src/client/SwingTrail.lua` puts a Trail on the HeldWeapon between
  Attachments TrailNear (Config.SwingTrail.Base of the way from the RightHand) and TrailFar (the weapon point
  farthest from the hand); Main starts it at the strike's release (Light/Heavy looks), stops it at 0.4 of the
  follow-through and in endSwing, and draws the old tip segments only when there is no trail (fists; guns and
  blades under 1 stud get none). A landed "Hit" holds the swinger's blade Config.Impacts.Hit.Bite.Light/Heavy and
  throws `spray` (Impacts.Hit.Spray) from the contact along ContactDir. Tests: "swingtrail:" in client.lua.
  Round 2 (Andy chose melee on the decision card): Combat's "Hit" fx carries an 8th argument, the surface ("Plate"
  when Combat.HitZone at the ContactPoint has a rating, else "Flesh"); the client rings HitClang with
  Impacts.Hit.PlateSparks on plate, HitFlesh (and a low BlockThud on a heavy blow) with the spray on flesh, and skips
  the generic root sound when a contact is given. Carry: Config.Aim.Carry[family] (Hammer on the shoulder, Spear
  upright) is held by ArmIK on every player's body within Carry.Range while not swinging, blocking, prone or busy;
  the own body in first person keeps the FirstPerson.Rest hold. Tests: "carry:", "hit surface:" in client.lua.
  Round 3 (Andy: "Continue"): Block/Parry/GuardBreak fx carry (contact point, attacker); `impact(kind, victim,
  attacker, heavy, at)` puts sparks and rings at `at`, the client plays the clang/thud there (the generic root sound
  is skipped). Camera jolt: `feel.jolt(worldDir, degrees)` kicks a damped spring (Impacts.Camera.Jolt: Taken, Strike,
  Block, HeavyMult, Kick, Stiffness, Damping, Max) applied in the EndeavorCameraShake render step; a Hit jolts the
  victim's camera along ContactDir and the attacker's a smaller amount. Main is AT the 200-local limit: `spray` and
  `jolt` live in the table `feel`; add new top-level helpers to a table, never as new locals. Tests: "jolt:" in
  client.lua.
  Round 4 (Andy: "Continue"): `feel.swingSound(char, heavy, at)` pitches/scales the swing by the weapon's Mass
  (Config.SwingTrail.Sound Light/Medium/Heavy, HeavyAttack). `feel.nearMiss(char, st, grip, tip)` in the strike
  branch follows another body's blade segment to my head (Swings.SegmentDistance); once it moves away after coming
  within Impacts.NearMiss.Radius and no Hit on me arrived for that swing (`st.hitMe`), a SwingLight whoosh plays at
  the nearest point and the camera flinches from it. Combat's Hit fx carries a 9th argument, killed
  (vhum.Health <= 0 after TakeDamage): impact() with the heavy hitstop and shake, Bite.Kill, jolt x Hit.Kill.JoltMult,
  a low BlockThud. Tests: "swing sound:", "near miss:", "kill:" in client.lua.
  Round 5, enemies fight back (Andy's card answers, 2026-12-10: "Some enemy types" block and parry, groups are a
  "Smart mix", "Yes, skilled types" feint; fight length and sounds stay). Config.City.AI.Duel.Types (Sentry, Rival,
  Warden): NPCs `duel` reads each of your swings in reach once (Combat.Threat now also returns windupUntil and
  activeUntil): Parry raises Combat.Guard ParryLead before your blade goes live, Block after React; the body holds
  behind it (facing, no attack) until activeUntil + Hold. strike(): Feint (x FeintOnGuard into a raised guard) at
  FeintAt of the wind-up through `Combat.FeintChar(char)` (Combat.Feint(player) calls it), then by Redirect a second
  cut of another shape with RedirectWindup. Smart mix: `openOf(target)` (Recovery or stunned) -> claimSwing allows
  AI.OpenAttackers, and a ring body within holdRadius + 3 lunges in (AI.OpenLunge) and strikes. Client: "Feint" ends
  the swing pose; NPC-tagged models get the guard pose from Blocking. Tests: "duel:", "smart mix:" in scenario.lua.
  Round 6, more gore (Andy's cards: "More", then "Both": blood that stays and visible wounds). Combat's Hit on
  Flesh calls `Combat.Wounded` (set by Gore.Init). `Gore.Wound(model, at, dir, kind, heavy)`: a thin Part
  "Wound" welded to the limb box nearest the point (pulled in by Config.Gore.Wounds.Sink, since the skin is
  slimmer than the box), Cut (blades/spears, laid along the blow), Bruise (blunt), Hole (rounds); in the model's
  Folder "Wounds", at most Max; makeCorpse copies them onto the corpse's limbs. `Gore.Blood(attacker, at)`: a
  "WeaponBlood" smear (tag WeaponBlood) wrapping the HeldWeapon part nearest the contact, at most WeaponBlood.Max;
  Gore.Clear (the hour) washes them. Kind: opts.WoundKind, else the attacker's Weapon attribute family (NPCs).
  Tests: "gore:" in scenario.lua.
- First person drawn, swings that follow the mouse (owner, 2026-11-14: "there is no first person drawn in conduit,
  and none of the animations but swinging worked, and even then they looked canned and non interactive"). The
  animations: Roblox's 64-track limit (the crash thread's v124 fix in shared/Anims). Also found: `Animator:
  StepAnimations(dt)` works in Open Cloud Luau execution, so a real-server probe CAN pose the real body (clone
  StarterCharacter into workspace, LoadAnimation, wait for Length > 0, Play(0), StepAnimations, task.wait(0.2), read
  Motor6D.Transform and part CFrames): all 62 animations load and drive the Motor6Ds; the Animator resets the skin's
  bones to identity each step (it does not pose them), which is why Skin writes them on Stepped. First person
  (Main, beside setHelmetcam; Config.Aim.FirstPerson): Roblox hides every part inside the character, and HeldWeapon
  is a Model in it, so the gun was invisible; the loop now shows HeldWeapon parts (`GunFeel.Hides(char, part)` keeps
  a pulled magazine hidden), owns Humanoid.CameraOffset while in first person (`Eye` in the head: Roblox's own eye is
  root + 1.5, shoulder height here; aiming: `gunSight` = above the top of the gun's parts, measured each frame),
  applyAim leaves CameraOffset alone there (`savedZoom.apply` puts the shoulder view back). Handling.wantArms plays
  the Aim_* arms whenever in first person (the ready poses are below the view). A melee weapon or the fists at rest
  are held up by ArmIK (`FirstPerson.Rest`, in the swing render loop). Swings: `Swings.Tilt(rootCF, pitch, scale)`
  tips the whole traced arc about the shoulder line by `Swings.LookPitch(aim)` (LookShare 0.8, LookMax 42); Combat
  `s.swingPitch` (from the Attack aim; Remote "SwingLook"(pitch) updates it until the active window ends; character
  attribute `SwingPitch` for other clients), used by traceBlade and guardThreat; the client tips swingPose, the trail
  and threatFor the same way (own swing: the camera, live). `Swings.FlickShape(family, flick)`: Attack's intent may
  be Left/Right/Up/Down (client/Style `Moved`/`Flick`: mouse travel over 0.14 s, 55 px) and replaces the combo
  step's shape (not for Spear, Fists, lunge, rising, roll). NPC swings are not tipped. Tests: "look:" in
  scenario.lua, "first person:", "flick:" in client.lua. Unseen in game: all of it; the eye and rest-hold numbers
  come from real-server measurements of the body, not from a look.
- Saves on ProfileStore (owner, 2026-11-24: "Yes" to "ProfileStore would make hideouts and gear harder to dupe or
  lose"). `src/common/ProfileStore.lua` (MadStudio, Apache-2.0, unmodified) replaced ProfileService on the SAME DataStore:
  ProfileStore reads and writes the ProfileService layout, so old saves load as they are and old and new servers share the
  session lock (verified on a real server). `PlayerData`: `StartSessionAsync` (Cancel when the player leaves), AddUserId,
  `OnSessionEnd` kicks only when another server took the profile, `PlayerData.Save(player | {players})` writes now:
  called by Reset (permadeath), Hideouts.StripVault (thief + owner) and Economy.Take (buyer + seller). Anything new that
  moves value between two profiles calls PlayerData.Save on both. Smoke stub: tools/smoke/profilestore_stub.lua; tests
  "save:" in scenario.lua.
- The lift street (owner, 2026-12-09/10: "Run the prompt and upgrade the game", the adapted special-forces street
  mission `docs/prompts/endeavor-street-mission.md`; Andy's answers are in its decisions and docs/LORE.md). One
  stealth level at Config.Street.Origin (-5000, 0, 0), local +Z = down the street: `src/server/Street.lua` (Init from
  Main in a pcall; Reset from Cycle.Run). Built from parts: arcaded blocks with shop glass (attr `Shatter`), puddles
  (attr `Puddle`), lamps on circuits "Street" (cut by the fuse box "Breaker", X "Cut"; level attr `PowerOn`) and "Lift"
  (Unbreakable), dead traffic as cover, the junction (wrecked carriers, bus, elevated span), the corner shop (ground,
  back stairs, floor 2, roof) with the Stash (X "Force", Items.LootTables.StreetStash, Terminal.Progress "Street"),
  three Line 9 lift cabs (`Cabs[i].Floor/Spawn/Glow`). Way in: a gap in a barricade cleared near
  Config.Street.EntrySearch in the Transit Hub (X "Slip through" -> `Street.Enter`, fade World "Shaft"; the kit is
  given once a contract). Checkpoints: passing a cab within CheckpointRadius lights it; Lifecycle.onDied asks
  `Street.Caught` first (a reboot, not a permadeath, RebootSeconds) and placeFor `Street.SpawnCFrame`. Regen
  Config.Street.Regen after Calm unless a `Bleed_<part>` attribute is non-empty (bleeds are strings, "" = none).
  Sentries: Stealth.SpawnGuard with `opts.Fight` (NPCs.Spawn hands the target to it before its own melee) ->
  `src/server/Gunners.lua` (`Arm(model, {Gun, Covers, Flank})`: cover picked by distance, line of fire and flank,
  bursts whose spread settles while held, reload behind cover, CombatEvent "Bolt", World "Struck" to the victim);
  guards' torches light only while PowerOn is false. Weapons `CarbineSD` (M4A1 parts, short barrel, suppressor).
  Low light: Cybernetics `LowLightOptic` (Eyes, `LowLight`; Dealer 600), `src/client/LowLight.lua` on U (grade, grain,
  Lighting override; also the Struck arrow, kill mark, glass and splash bits). Air "Street" (Megacity.AirAt inside
  Config.Street.Bounds) holds a night-after-rain sky. Dev: F2 Go to "Street". Not done: the stills-and-fps step rhythm of the prompt can only be
  finished with Andy's Shift+F5 numbers. Tests: "street:" in scenario.lua, "lowlight:" in client.lua.
  Polish (owner, 2026-12-10, "More polish on this one" on a card): Gunners `Suppress` (line just lost, at his spot:
  bursts into `seenAim`), `Flinch` (a wound taken in a fight -> hidden cover, aim reopens by Reopen), `radio()` ->
  World "Radio"(model) on reload / flank / hit, RadioEvery apart. `src/client/Impacts.lua` (Start from Main;
  Config.Street.Impacts / Wet): `Round(shooter, muzzle, hitAt, noise)` from Main's "Bolt" (replaces the plain sparks)
  -> `Land(part, position, normal)` by kind (attribute `Surface` Metal/Rubber, `Puddle`, else Material: Stone, Metal,
  Wood, Water, Glass, Soft): burst, chips, holes (HoleLife, HoleCap, folder workspace.RoundMarks), sound; near miss
  within NearMiss of the camera -> BulletCrack + small view jolt; `Wet(dt)` while Air is "Street": puddle ripples and
  road splashes. LowLight: OpticOn/OpticOff and a 0.45 s flare on switching on. Sounds tools/sounds/street.py
  (Pedalboard street echo): ImpactConcrete/Metal/Wood/Water, BulletCrack, RadioSquelch, OpticOn/Off. The mock's
  Raycast only hits characters, so tests call Impacts.Land directly. Tests: "street:" (flinch, radio, last seen) in
  scenario.lua, "impacts:" in client.lua.
  Round 3 (2026-12-10; Andy's cards: "Gun look and sound", "Very deadly", "Everywhere in Endeavor", "Cyber implant
  tint"): HoloBox rebuilt in gun_acc.py (clamp + thumb nuts, lofted housing, Gunmetal hood with a rounded window,
  battery cap, adjusters, buttons, front pane leaning back; height 0-2.7 and window middle 1.8 kept for OpticEye),
  GunParts.Accessories.Holo 78954263249756 (hand-edited; rebuild gun_uploads.txt before running gunparts_lua.py).
  Sounds tools/sounds/suppressed.py: ShotSuppressed / ShotMechanism (Range 22) / ShotSuppressedTail (Range 260) /
  BulletWhiz; `Impacts.Report(from, noise)` plays the layers for Subsonic < Noise < Suppressed (Config.Street.Impacts
  20 / 60; CarbineSD is 38) and Main's "Bolt" skips its usual report and tail then; a near miss from a gun at or under
  Subsonic whizzes. Impacts run on every round in Endeavor (they always did from "Bolt"); now terrain hits read the
  voxel material, holes are parented into the struck part, `Impacts.Clear` on World "Dematerialize" and "StreetReset".
  Sentries: Gunner.Guns Carbine Damage 38, DutyPistol 27 (scenario's gun checks drop them to 1 while they run).
  LowLight: cyan LOOK (Tint, Line), Scan lines, Slip band (Every/Seconds/Height), "> LOWLIGHT . GAIN" readout.
  The Blender build moved to /home/user/scratch-blender/blender-4.2.3-linux-x64 (download.blender.org reachable).
- First person and the gun in view (owner, 2026-12-10, of a clip and a reference GIF: "The player first person
  doesnt work, and i'd like the weapon and firstperson models to look like the ones from the gif"; the GIF is a
  reference for the look only). Andy's clip: the mouse wheel gave Roblox's own close camera (body half see-through,
  KitWorn plates filling the view); our first person (P) was never on. Main: the first-person transparency loop is a
  BindToRenderStep at 201 (after Roblox's camera scripts at 200, which also write LocalTransparencyModifier) and hides
  everything of the own body but LowerArm/Hand pieces (KitWorn, stowed weapon, cloak, worn gear too); the wheel in
  (camera focus within Config.Aim.FirstPerson.ZoomIn of the camera, focus on the own root) calls setHelmetcam(true),
  the wheel out while in it leaves and pushes the zoom to ZoomOut. Use numbers for render priorities (the mock has
  no Enum.RenderPriority values). `src/client/ViewModel.lua` (Config.ViewModel; started in Handling.Init, reached as
  `Handling.ViewModel`): in first person with a gun out, a local anchored copy of the HeldWeapon ("ViewGun" in the
  camera) is placed each frame (render step 203) from the camera: aimed, the sight line (an Optic component's window
  at OpticEye of its height, else the gun's top) runs through the eye and the firing hand sits Grip ahead; Hip/HipRoll
  at the hip; springs for turn lag and kick, bob, breath, sprint and reload poses. Every copy piece follows its real
  piece in the frame hand*Grip.C0 (so GunFeel's slide, carrier and magazine moves show). Gloved hands from
  ReplicatedStorage.ViewHands (HideLeather pieces, tinted Glove) posed by shared/Fingers and client/Hands holds, sleeves
  are cylinders to points below the screen (Shoulder), a Neon dot in the sight shows when aimed. GunFeel.InView /
  Hands.Skip = ViewModel.Shows (no flash on the hidden real gun; no jointed hands on the own body); Main's "Bolt"
  starts the own tracer at ViewModel.Muzzle() and kicks it. Holo sight: gun_acc.py variant HoloBox ->
  GunParts.Accessories.Holo (Optic). Weapons Model `Finish` (Color3) tints a gun's Gunmetal/Polymer pieces
  (HeldWeapons.Attach; not the optic or magazine); CarbineSD = M4A1, short barrel, suppressor, Holo, plain gunmetal (Andy, 2026-12-10: "the AR also shouldnt be pink"; Finish stays available).
  Tests: "view gun:" in client.lua. Unseen in game: all of it; the sizes and hip place are first guesses.
  Fit pass (owner, 2026-12-10: "go through the models and make them connect ... nothing is in their correct space";
  "a quick way to switch between two weapons"): the view gun's frame is hand * Grip.C0 * C1^-2 (Attach's weld origin),
  and GunFeel rewrites Grip.C1, so HeldWeapons.Attach saves the built C1 as model attribute `GripC1` (read it, never
  the live C1). The gun's def comes from the character attribute `Weapon` (HeldWeapon's `WeaponId` is the model id:
  CarbineSD = "M4A1"). Sleeves are a two-bone arm (Forearm, UpperArm, elbow toward `Pole`). Hip places were chosen
  from Blender renders of real-server probe numbers (/mnt/project-files/street-mission/view-*.png). Kit.MountFor gives
  "Hip" when no holster is worn, so key 1 always swaps two weapons.
- The arrival smoothed out (owner, 2026-12-10: "the intro scene is still disjointed and textures and blotchy and
  disconnected"). Cause found in his clips: the station sits in the sky at Y 2600 and took the city's rolled hour, so a
  day sky lit the underground car through Ambient/OutdoorAmbient and every metal and normal-mapped surface mirrored
  it (Roblox has no reflection probes: metal reflects the skybox even indoors). The station now has its own air:
  `Megacity.AirAt` returns "Station" inside `Config.Tutorial.Bounds` of any slot; client/Air `holdSky("Station")`
  sets `Config.Tutorial.Sky` (night, Brightness 0, dark ambient, EnvironmentDiffuse/SpecularScale 0.15/0.12, put back
  when leaving) and `Config.Tutorial.Air`. Textures (tools/textures/gen.py "Round 7"): Techcloth, Twill, Waxcloth,
  HideLeather, PlateSteel, CarPanel, Flesh have no large mottle in their height maps, higher even roughness, faint
  colour drift only; Base means kept. Rule: no low-frequency noise in a height map or roughness map (it reads as
  blotches under any sky). Assets.Materials Rust = Metal (CorrodedMetal read as orange camouflage). client/Intro:
  shot 1 to 2 dips to black, later shots blend over 0.9 s from the last camera; `Intro.GuardCamera` (render step 203)
  pulls the shoulder camera in to the first CanCollide part between the head and the camera (Roblox's own check
  starts at the CameraOffset, beside the head, so it let the camera through narrow walls); `Intro.Sealed()`.
  Events skip players with Stealth or WorldPhase.Busy; Main skips Flicker/Dematerialize fx in the station. The smoke
  mock runs BindToRenderStep functions in priority order now (a hash walk's order changed with any new binding).
  Tests: "station:" in scenario.lua.
  The rider (owner, 2026-12-10: "the character has no cloak, is still floating, and the weapon should start
  holstered, not clearly visible"): the car shell sat 3.4 studs under the collision floor (ModelAssets.Spawn's
  bottom comes from the bounding box, and the shell's rails and underframe meshes reach far below), so Subway now
  puts the shell's own Floor_CarFloor top on y 0. The player's body never had its textures: Body.Init ran before
  SurfaceLibrary.Init, so Assets.Dress had no SurfaceFor; SurfaceLibrary.Init is now first in Main. client/Intro
  waits up to 8 s for ReplicatedStorage.IntroKit under the title card, uses the body's own StowedWeapon instead of
  the kit's back piece when it has one, and a render step "IntroKeep" (priority 2100, after Roblox's camera,
  GunFeel, first person and ViewModel) keeps HeldWeapon hidden until the draw and StowedWeapon/KitWorn/Worn_* hidden
  until the cloak goes. The cloak is now draped on the real Conduit skin (train.py `rider_skin`: out/Skin_Conduit.blend from
  `figure.py -- Conduit --blend`, one voxel-remeshed shell as the cloth collider; `oldbody` drapes on the old proxy);
  Assets.Intro.Cloak 85056141806844. Rebuild it whenever the Conduit body changes.
  Round 4 (Andy's cards, 2026-12-10: the draw and the rack felt most disconnected; car cleaner and newer; tunnel,
  then the platform slides in; same length; keep the poncho). The holster: `tools/models/holster.py` (leather shell
  cut around the held Whisper, in the gun's pivot frame) -> Assets.Intro.Holster, hung on the RightUpperLeg below the
  belt, outside the coat. Measured: an FBX imports as Roblox (x, y, z) = Blender (-x, z, y) (a turn: the first upload
  put the buckle on the wrong side). The holstered gun is a clone of the body's own HeldWeapon placed where the
  draw's grab key (`DRAW.Grab`, solved by tools/anims/pistol_ik/holster.py) holds it, so the swap at DRAW.GrabAt is
  invisible; Intro_Draw re-keyed (grab, lift clear, turn, ready). The rack calls GunFeel.Rack on the real gun (the old
  rackSlide tween fought GunFeel's weld rewrites). Car textures in gen.py made new (no grime, light laminate).
  The tunnel: the walls' trailing end is placed from the distance still to travel (`TUNNEL.Remaining`) and stops at
  TUNNEL.StopZ behind the car, so Subway's real platform slides into the windows; lamps past the end go dark.
  Stills /mnt/project-files/realistic-pass/intro-round4/. preview.py now makes its own camera and light.
  Round 5 (Andy, 2026-12-11: "the model is invisible ... a rifle and pistol in the same single hand ... the cloak
  billows unrealistically and clips instead of being like a hood and cloak", with a long dark hooded cloak picture):
  Intro.play turns first person off (Main's first-person render step hid the whole body but the forearms, so only
  the stowed Carbine and pistol showed); IntroKeep draws every body part ("Body"). Cloth.lua no longer collides with
  parts inside the "Skin"/"Layer_*" models (a MeshPart's box is its whole bounds, so the coat's box pushed the cloth
  out into a tent): only proxy limbs and kit parts; Damping 0.92, Shape 7, Gravity 0.55. train.py `cloak_mesh`
  (CLOAK = True): shoulder cape into a long tube to the shins, open down the front from ring 10, same rows and bone
  grid -> Assets.Intro.Cloak 114138415245049. client/Air re-holds the Station/Street/Clean sky every check (the
  server's Lighting could arrive after it). Stills /mnt/project-files/realistic-pass/intro-round5/.
- Real lighting and scanned materials (realistic pass round 8; owner, 2026-12-10, of an Unreal 5.8 build made from
  the same street prompt: "start that", i.e. Unreal-quality textures, models, animation and Roblox lighting pushed as
  far as it goes). Found: neither project file set Lighting, so the live places ran Roblox's class defaults
  (GlobalShadows false, EnvironmentDiffuse/SpecularScale 0, old Technology, old materials). Scripts cannot set
  Lighting.Technology, MaterialService.Use2022Materials or MaterialVariant maps (and cannot even read the first two),
  so they live in the project files: both set Lighting Technology Future, GlobalShadows, ShadowSoftness 0.18, env
  scales 1, Use2022Materials. Endeavor's MaterialService holds 14 MaterialVariants "Ruin_<x>" overriding the built-in
  Concrete, Metal, CorrodedMetal, DiamondPlate, Asphalt, Slate, Brick, WoodPlanks, Fabric, Ground, Rock, Pavement,
  Cobblestone, Mud (Parts and Terrain): `tools/textures/scans.py` (fetch / build / upload / project / sheet) takes
  Poly Haven CC0 2k scans, multiplies AO into the colour, keeps Sat of the colour and sets the mean to Bright (the
  part's Color still tints it), floors roughness at 0.45 (0.3 metal; no reflection probes), cuts to 1024, uploads
  as Image assets (Open Cloud assetType "Image" works) -> tools/textures/scans.json, and writes the block into
  default.project.json (rerun `project` after changing SCANS; never hand-edit that block). Grass, LeafyGrass, Neon,
  Glass, SmoothPlastic, Plastic keep Roblox's own. `tools/textures/scan_preview.py` renders a test street corner
  (flat = the old look). City.Atmosphere adds DepthOfField "CityDepth" (far only). Hosts ambientcg.com,
  api.polyhaven.com, dl.polyhaven.org were allowed on the environment for this (polyhaven refuses urllib's default
  User-Agent). Unseen in game: all of it, and the frame-rate cost of Future + shadows on the whole city.
  Round 9: `scans.py surfaces` rebuilds library surfaces from scans: Techcloth (caban), Twill (denim_fabric_05),
  Gauze (rough_linen), HideLeather (brown_leather): old mean linear colour and roughness kept (Base sums hold), the
  scan's luminance high-passed (24 px periodic blur divided out) for detail only, its normal map; then swatches.py
  + upload.py -> new Assets.Surfaces Ids. Round 10: Gunmetal (ambientCG Metal046B), Polymer (Plastic006) and
  PlateSteel (Metal038) the same way; SURFACES rows with `Acg = true` read 1K-JPG sets from <SCANS_DL>/acg/<id>/
  (download https://ambientcg.com/get?file=<id>_1K-JPG.zip; the files come from acg-download.struffelproductions.com,
  allowed on the environment), `Metal` = the old mean metalness plus `MetalDetail` of the scan's high-passed metal map.
  Round 11, denser buildings: buildings.py v2 builds every standing (A) kit with depth: a core set back DEPTH 0.7
  behind piers and spandrels (windows are recesses), mullion + transom, sills, string courses, corner pilasters,
  stepped cornice and parapet, drainpipes, AC units, Sprawl balconies, half-drawn blinds (Assets.Materials Blind),
  tar roof (Roof = Asphalt), a shop recessed SHOP 1.5 with mullions, shutter and awning, roof fans, ducts, vents;
  Builder splits a material past 16,000 triangles into "<name>x<i>_<Mat>" parts. `blender -b --python buildings.py
  -- Style_i_C` rebuilds a named kit; with no names only the A kits (the collapsed C kits keep their old uploads).
  Roblox projects MaterialVariants on MeshParts by itself (no UVs needed), so the scanned city materials already
  show on every kit mesh. Still render: /tmp script (Cycles, scans box-projected); stills in round11/.
  Round 12, the street (Andy: "id like a pass like this over everything"; his cards: most seen first, both places,
  lots of clutter, lean ruined, cars a mix with no brands, PC only, publish then show stills). Printed matter is one
  atlas surface `Streetbill` (tools/textures/streetbill.py -> 1024 maps + streetbill.json cells P0-P9 posters, G0-G2
  graffiti, S0-S7 shop banners, R0-R3 district signs, V0-V3 vertical signs, VEND, SCREEN, NEWS; text checked against
  LORE: trades and places only, no corporation). `tools/models/kitlib.py` = the modelling kit (Kit: box/cyl/ring/ball/
  tube/prism/loft with a per-face material picker, `bill(cell, w, h, m)` = a sheet facing -Y with UVs on one cell,
  warp, one object per material "<Name>_<Mat>", split past 16,000 triangles). props.py v2 (every prop A-C rebuilt;
  CarWreck A-F: sedan, burnt, overturned (C, Street.lua's hulk), van, taxi, wedge coupe; Assets.PickProp reads A-F)
  and streetlight.py on it. Rust only creeps from sills, feet and chimes (never noise patches). Clutter:
  `tools/models/clutter.py` -> `Assets.Clutter` (Trash, Dumpster, Barrier, Pallets, CableDrum on the ground; Posters,
  Graffiti, Blade, Banner, MeterBox on walls, built back on y 0 facing -Y = the Roblox LookVector), placed by
  `src/server/Clutter.lua` (`Dress(model, rng, parent)` from City's tower() for standing kits: per face, raycast the
  real wall at the piece's heights, back on the wall; `Wires` after each district and after Megacity.Build: sagging
  Beams between neighbouring buildings; own Random `Clutter.Rng`, so the fixed city layout does not move; tuning
  Config.Clutter; only Dumpster/Barrier/Pallets/CableDrum collide; LightShare of signs get a PointLight).
  `tools/models/render_kit.py -- out.png [--az --el --rows ...] files.fbx` renders Cycles stills of kit FBXs with the
  game's materials (scans box-projected, the atlas through UVs).
  Round 13, collapsed buildings: buildings.py `collapse` v2 builds the standing facade (hollow, no core) through
  `Ruin`, a Builder that cuts every box at `break_line(w, d, h, floor, rng)` (a base share of the height, a tilt,
  waves and a deep bite out of one face; long bands are cut in 2.5-stud pieces so the break stays jagged; 80% of
  glass smashed out, 75% of neon dead), then floors as tiles with holes, sagging edges and rebar, burnt rooms, broken
  columns, a rubble slope with slabs and a fallen facade piece out of the bite, and four specks so the bounding box
  stays centred. Builder gained `tbox` (Euler-turned box), `rod` (a to b) and `lump` (rubble heap).
  `blender -b --python buildings.py -- C` rebuilds all 15 collapsed kits; no names builds everything.
  Round 14, the industrial ring: `tools/models/industry.py` v2 on kitlib (same names, sizes and origins, so
  Megacity's kit() scaling holds): banded brick smokestack with caged ladder, platforms and warning lamps; tanks with
  flanged pipes, valve and a Stacks poster; cooling tower with a stained lip, cracked shell and leg lattice; pylon with
  insulators and sagging lines; blast furnace with staves, walkways, stair tower, hot stoves and downcomers; junk pile;
  the giant tree with roots and lumpy canopy. Four specks keep each bounding box centred on the origin
  (ModelAssets.Spawn pivots at the box's bottom centre). Stills industry_before/after.png in round12/.
  Round 15, hideout and loot: `tools/models/hideout.py` v2 (benches per tier, vault, bunks, generator, turret,
  forge, medbay) and `loot.py` v2 (Crate_A, Crate_B, Stash, the Neural Net Terminal shell) on kitlib, same
  footprints, lived-in and patched (tools on a pegboard, posters, rope handles, keypads). Found: the game puts the
  terminal's neon screen on the shell's +Z side (Blender +Y), so the v1 bezel faced backward; v2 is turned to it.
  Stills hideout_before/after.png in round12/.
  Round 16, the frontier: `tools/models/frontier.py` v2 on kitlib (same names, origins and footprints): pines with
  11 drooping, ragged needle whorls, flared trunks and roots; broadleaf crowns of 16 clumps (light on top, dark
  underneath) on forked limbs; a split dead tree with snapped limbs and moss; cleaved boulders scaled to the old 6-stud
  footprint (Frontier.lua scales rocks by size / 6); a patched ridge tent with guy ropes, bedroll and fire ring; the
  greenhouse is now a real half dome (ribs, rings, missing panes, a door, beds inside; v1 was a whole ball); the solar
  tower is a guyed lattice mast with a panel array. Stills frontier_trees/camp_before/after.png in round12/.
  Round 17, the Front's field kit: `tools/models/front.py` v2 on kitlib (sandbag nests of lumpy tied sacks with
  stakes, B torn and slumped; low sandbags; Truck A = olive 6x6 lorry with a canvas cover over its ribs, B = burnt
  hulk on its rims, both cab at +Y; the hedgehog now stands on three ends; the ammo crate with lid, rope handles and
  latches) and the new `tools/models/front_field.py` (wire with pickets, eyes, barbs and a snagged rag; the broken
  chimney with a jagged top and fallen bricks; the smokestack with bands, cap and a red lamp; the dugout with log
  roof, corrugated sheets, steps down, gas curtain and lantern, door at -Y; the field gun with shield, brake, spoked
  wheels, spades and spent cases; stumps burnt at the break; the pylon with footings, insulator strings and a cut
  line). front_world.py still builds the calcified bodies and barrows. Same footprints; Street.lua's hauler uses
  Truck B. Stills front_props/front_field/front_tall_before/after.png in round12/.
  Round 18, the Front's buildings and bases (the last of the pass): `tools/models/front_buildings.py` v2 on kitlib
  (Farmhouse 18x16x9 and Hall 24x20x12, stages 1-4 as before): brick walls with quoins, sills, lintels, frames,
  shutters, a few plaster patches and soot over openings, RoofTile roofs (new Assets.Materials RoofTile) with holes,
  rafters and gables, a chimney stack standing on the ground (it shows whole in a ruin), plank floors burnt through,
  furniture, rubble heaps of bricks and timber; the kit is clamped to z >= 0 (the game pivots at the bounding box's
  bottom). `tools/models/base.py` v2: the bunker (buttresses, board lines, blast doors open, slit shutters, entrance
  sandbags and duckboards, drums and crates, roof seams, stores under a tarp, lookout ring, guyed mast, ceiling
  lamps), the flag (waving cloth "Base_Flag_Flag", still recoloured per faction), the locker (hood, louvred doors,
  keypad, conduit). Same footprints. Stills front_farmhouse/front_hall/front_base_before/after.png in round12/.
  Waxcloth and Car* belong to the train intro. Split with the street thread (2026-12-10): it reshapes gun
  geometry and keeps "<Group>_<Material>" names; this pass owns materials.
- The field kit screen (owner, 2026-12-11: "i want the inventory/ UI and menus reworked next"; his card picks:
  everything with the pack first, one screen with tabs, the pack full screen with gear on the body + pack + container,
  a darker military look, crafting its own tab, 3D renders of the real models, right-click menu plus drag, dim and blur
  the world, HUD kept minimal). `src/client/Screen.lua` (Init from Main into a `panel(.., bare)` layer, reached as
  `late.screen`): tabs PACK (TAB) / CRAFT / BODY (J, L); PACK = Worn column (slots Weapon, Second, Head, Chest, Legs,
  Rig, Belt, Cloak, Pack; drag a slot to the pack = take off; right-click = Put away / Swap / Take off), the pack
  column (Main's invPanel hosted), the side (Nearby = Main's containerPanel or the GROUND drop zone; Vault = the vault
  grid, drawn by renderHideout into `Screen.VaultPage`) and the item card (`Show`). `Screen.Choices(item, index,
  source, ctx)` = the right-click menu by source pack/container/vault; `Fits(slot, id)`; `SlotAt`/`GroundAt`/
  `PackAt`; `Host(frame, where)` takes Main's old panels through `Kit.Embed` (no chrome, no own dimming).
  Main: TOGGLES values that are strings are tabs; MENUS holds `late.screen.Root`; endDrag from the pack drops only on
  GROUND, a worn slot equips; CELL 42. `Screen.Icon` = the item's model side on (longest axis across, camera along
  the thinnest, fitted to the frame); server/IconLibrary builds guns with `HeldWeapons.Assemble(Weapons.Held(id))`.
  Theme (UI.lua Kit.Theme): olive-black panels, bone text, brass Accent, Oswald titles, Radius 1; LowLight keeps its
  cyan. Round 2: `Screen.AddTab(name, key, frame, hidden)` hosts hidePanel (Hideout, O), app (Recruit, N),
  terminalPanel (Computer) and marketPanel (Market); the last two are hidden tabs (`Screen.ShowTab`) shown from the
  World "Terminal"/"Market" push (the first push opens the screen there: `late.atComputer` / `late.atMarket`) to
  "TerminalClose"/"MarketClose". MENUS = { late.screen.Root, devPanel, deathScreen }. The HUD pass is round 3 ("The quiet HUD").
  Tests: "screen:" in client.lua.
- The quiet HUD (owner, 2026-12-11, through his own agent and two cards: "Only a thin health line stays on screen when
  nothing is happening. Everything else comes and goes"; bars bottom centre as plain lines, no words or numbers;
  stamina and posture slide in above health when they move; R/Y/V in a fight or while cooling down; quest and level
  lines only when they change; the controls card only on F1; nameplates kept; damage numbers were kept here, then
  removed on 2026-12-15, see "Fights you can see").
  `src/client/Vitals.lua` (Init(gui) from Main; tuning Config.Hud Lines / Skills / Notes / Gem): `Fill` (Health,
  Stamina, Posture, Charge; Main sizes them), `Step(now)` polls each fill's share (property signals are not fired by
  the smoke mock) and stacks moving lines above health (`Stack`), `Fight()` (Main: health dropped, any CombatEvent
  naming my body as a, c or e, a skill cooling down) shows `Skills` (the hotbar plates' CanvasGroup), `Note("Quest"
  | "Level", text, quiet)`, `Gem(frame)` (client/Stealth's LightMeter is a CanvasGroup now: shown while crouched or
  prone or Gem.Hold after Lit moves). Config.Hud.BarWidth / VitalsHold are gone. Tests: "quiet hud:" in client.lua.
- The city filled and lit (owner, 2026-12-11, from two clips: "City first", "Both", "Mix of both", "The cars are
  also way too small in proportion. You couldnt get inside those", "Signs light the street"; the lot reading, ruins and
  wrecks plus a small raider camp, no crowds, is his agent's and unconfirmed). A real-server height map (raycasts every
  8 studs) showed most of the core empty asphalt. `src/server/Lots.lua` (Init from Main in a pcall, after Landmarks,
  before Population; Config.Lots; own Random) reads every part already in the core into a 6-stud grid (TAKEN; loose
  Destruction props = PROP; Flat parts ignored), keeps clear the spawn pads, prompts, hideout sites (SiteClear), the
  lift street's EntrySearch, the Fixer's spots and the Crossroads, marks a LANE down every street line of each core
  district's grid, then places per district / outskirts quadrant: collapsed kits (Assets.PickBuilding collapsed),
  foundations (slab, brick/concrete wall stubs, rebar, rubble), heaps (outskirts: JunkPile), CarWreck props (some in
  lanes), StreetSign/Streetlight/FencePanel props, ground clutter. A raider camp in the (-s,-s) or (+s,+s) corner of
  each core district (the hideout sites hold the other two; a camp may close a side street and wall in loose props):
  scrap-sheet wall with a gap, Frontier tents, 3 burn barrels (tag CampFire, Fire + shadowed PointLight), seats, a
  refilling cache; its centre goes into district.Anchors, so Population settles the district's first pack there.
  `Lots.Camps`, `Lots.Counts`, `Lots.CellAt`. Cars: props.py CAR_SCALE (1.08 across, 1.28 along and up; wheels stay
  round) -> sedan 15.4 x 6.0 x 5.4; Street.lua's barricade steps 15.5 and the gap hulks sit at +-10.5. Lift street:
  `light()` takes kind "Surface" and opts Face/Angle/Tilt (a light on an attachment); each shop sign carries Road
  (SurfaceLight), Walk (PointLight), Wash (SpotLight up the wall), Config.Street.Signs (a shop after a signed one gets a
  sign at AfterLit odds: dark gaps); each cab has CabStrip + CabWorkLamp on circuit "Lift", Unbreakable
  (Config.Street.CabLight); Street.Sky ambient raised. Skyline towers get setbacks, masts and beacons from their own
  Random (`skyCrown`). Tests: "lots:", the new "street:" sign and cab checks in scenario.lua. Not done: the combat
  notes from the same clips (camera inside the sentry, red flashes, stacked damage numbers, the bat covering the
  target) and the death screen's "00:00 ALIVE" are the next round.
- Fights you can see (owner, 2026-12-15, answers relayed from the "darkness arc" / "denser city" clips: the camera
  "BOTH" pushes out/up and the body fades if no room; hits "just impact, no flash", the body flinches back with sparks
  or blood; damage numbers "remove them entirely"; the bat "BOTH" real size and a swing path beside the target).
  `src/client/CameraClear.lua` (render step 204, Config.CameraClear): every other player and NPC-tagged body within
  Range is a capsule (`Capsule`, sized by Swings.ScaleOf); a camera inside one is lifted over it (MaxLift, no wall
  above) else pulled in toward the head (`Solve`), looking at the same point; with no room the body fades
  (LocalTransparencyModifier, restored); the own melee weapon fades (WeaponFade) while it lies within WeaponClear of
  the camera's centre line. Main: FLASH has no Hit/Block/Parry/GuardBreak tints; `feel.flinch(char, dir, hard)` tips
  the Waist back along the blow (Config.Impacts.Hit.Flinch); flesh gets `IMP.Hit.Blood` at the contact (sparks only on
  plate); no damage numbers anywhere (floatWord stays for the words). Melee at real size: Weapons `Model = { Scale }`
  (PipeClub 0.62, RebarBlade 0.6, ShockBaton 0.56, ScrapSpear 0.72, Sledge 0.6; HeldWeapons shrinks toward the grip)
  and every melee Range = hand reach (2.1) + the scaled length, so the trace ends at the visible tip (club 5.2, was 7);
  NPC Ranges cut in step (Raider 4.4, Brute 4.8, Shocker 5.8, Rival 4.6, Sentry 4.2, Warden 5.6). Swings SlashR/SlashL
  pass mid-swing at pitch -7 (the chest, below the eye line). Death screen: `Vitals.DeathLine(summary)`; Street.Caught
  sends the real time alive (it sent 0) and the killer's name. Tests: "hits:", "camera clear:", "death screen:" in
  client.lua. Real server (v177): start 15.3s, 0 warnings; on the real body (7 studs tall) the club is 3.1 long, blade 3.5, baton 2.4, spear 5.7, sledge 3.5, each tip within 0.1 of hand + Range. Unseen in game: all of it; the reach change is Claude's reading of "real size".
- Rifles to real measurements (owner, 2026-12-19, through the project chat: "Rebuild Front's three rifle families from
  real measurements ... check renders against reference photos. Don't copy any outside mesh ... Straight in: no
  stills-approval step"). gun_rifle.py / gun_ak.py / gun_garand.py carry their published numbers in the header and lay
  the parts out from named landmarks: `BF` (closed bolt face; barrel length is measured from it), `SIGHT` (sight line
  over the bore), `RS`/`RSY` (rear sight), `muzzle(o)`, `marks(o)` (landmarks for the comparison). AR: the trigger group
  and grip moved back `FC` 0.75 (A1 pull 12.875), front sight base over the gas port (`gas(bl)`: rifle 12.8, carbine 7.8
  ahead of the upper), A1 loop handle, A1 triangular and M4 ribbed handguards (`hg`), A1/A2 birdcages (`device`), new
  barrel variant AR14 = the M4A1's Standard (14.5; Endeavor's Carbine uses it too). AK: magazine well, trigger, grip
  moved back `DT` 1.4 (origin OY -3.5), rear leaf notch at 2.3, stock length per receiver (`STOCK`), device reach
  `TIP`. Garand/M14: `frame(o)` (ring face, bolt face, butt) per family, heel over the trigger guard, the M14's front
  sight on its flash hider (Muzzle component). `tools/models/gun_compare.py` (Blender) assembles each game gun as
  gunparts_lua.GUNS does, measures the meshes and renders a true side view; `gun_compare_sheet.py` adds the ruler and
  the real-vs-model table (out/compare_<gun>.png; Andy's copies in /mnt/project-files/front-guns/real-measurements).
  `GUN_NOCUT=1` skips the boolean cuts for a quick layout check. Reference photos could not be fetched (wikipedia,
  wikimedia and wikiwand are not on the environment's network list), so the check is against published numbers only.
  Measured: every overall, barrel and sight radius within 0.05 in, except the M4A1 sight radius 14.75 (published 14.5).
  Photo check (Front v59, same day, after Andy opened the environment's web access): Wikimedia side views of an
  M16A1, AK-47, AK-74, M1 and M14 laid over gun_compare's renders at the same overall length (scratch overlay: align
  on the bare barrel's top edge, the AK-47 photo turned 2 degrees). Fixed from them: the AR front sight base is an A
  frame with the post at its front (`gas(bl)` is now the post: 14.45 / 9.2 ahead of the upper) and the rear aperture
  1.7 further forward (RS -1.85) in an A1 handle with a sloping rear leg and a rounded front loop; the AK rear sight
  block stands ahead of the receiver (notch RSY 3.4), the upper handguard and gas block 1-1.5 forward, the post 0.85
  behind the muzzle, a longer, more curved magazine, a longer, more raked grip (AK sight radius 14.15 on the photos
  against the published 14.9, which cannot fit their parts); the Garand/M14 stock has the half pistol grip under the
  wrist, the M14's magazine 0.6 back, its rear sight RS14 -1.4, its suppressor reaching HIDE 3.5 past the muzzle
  with the front sight on its back end, and its pull 13.2 (butt -15.35). Wikimedia answers 429 to fast requests:
  space them 20 s apart. Sheets: /mnt/project-files/front-guns/real-measurements/photo-check.
  Second photo check (Front v60, same day, after Andy: "you couldnt find photos of the most famous rifles in the
  world?"): Commons' API was rate-limited, but upload.wikimedia.org thumbnails at standard widths (1280, 1920) load
  directly by the md5 path of the file name. Photos: an AKM (Armémuseum, noBG, level), a Colt M4A1, a museum M14, an
  M1A NM. Method that works: scale each photo by a part of known size (the AR upper 7.2, or the sight radius), anchor
  it on one landmark (upper front, trigger, muzzle tip), measure each feature's distance in inches (scratch prof.py /
  overlay2.py), never scale by overall length (stocks collapse, ends distort). Found: v59 had levelled the AK-47 photo
  by 2 degrees instead of 0.5 and moved the M14 magazine the wrong way. Fixed: gun_ak.py LZ/COVER/GT/TS/BUTT (lower group
  0.3 higher, taller cover and gas tube, grip OY -4.1, trigger back 0.4, a two-circle magazine, AKM/AK-74 stock
  straighter than the AK-47's); gun_garand.py (trigger guard -3.15..-0.8, M14 magazine 3.0 ahead of the trigger and
  straight, M14 stock front and gas cylinder 0.9 back, M1 rear sight -1.2 and front sight 1.45 behind the muzzle);
  gun_rifle.py BFC 1.15 and gas 8.55 on carbine barrels, flat-top rear sight RSF -2.55, carbine stock 0.75 further out
  (M4A1 sight radius 14.5, overall 33.0). The M16A1 photo disagrees with its published sight radius (lens distortion),
  so the M16A1 stays on the published numbers. Sheets: .../real-measurements/photo-check-2/.
- The whole gun lineup rebuilt (owner, 2026-12-22: "redo them all please. the whisper should be modeled after a beretta
  spitfire 22 or ruger mk IV, actually do both"; "Rework the G17 ... same with the 1911 and add a 2011 and m45a1 marsoc
  variant"; "upload them all to Roblox and add the new variants to the game"). `Assets.GunKit` holds every whole gun and
  `Assets.Weapons` / `Icons` point into it. New guns: `WhisperMkIV` (Endeavor only: .22, 10 rounds, racked by hand;
  Dealer 550, 15% in Items.LootTables.Vault), `M45A1` (.45, 8, Union) and `M2011` (9x19, 20, both sides) on the Front
  (Endeavor got both the same day: next block). Sources: gun_sidearm.py, gun_pistols.py, gun_classic.py (SKS, Mosin).
  `tools/models/gun_ids.py list | upload | write` uploads every changed gun FBX and writes the ids into Assets.lua and
  GunParts.lua (it replaces editing out/gun_uploads.txt by hand). HeldWeapons: a one-piece gun's origin lands exactly on
  its grip; a component gun's place in the hand is fixed by `SEATS`, so a new mesh does not move it. Soldiers always
  passes Config.War.GunScale (one-piece guns were drawn at double size). The holster is cut round the Whisper in the
  gun's own frame: rebuild it (holster.py) whenever the Whisper changes. Tests: "mk iv:" in scenario.lua, "guns:" in
  war.lua. tools/lint/lsp_baseline.py now gives the same result on Windows and Linux.
- Suppressed pistols and the .45 (owner, 2026-12-22: "add the 2011 to Endeavor too the .45platfprms are quieter when
  suppressed"). `HeldWeapons.Device(id, attachments, origin)` screws a GunParts muzzle device onto a one-piece pistol whose
  `Assets.Weapons[id].Muzzle` names the end of its bore (M1911, M45A1, M2011, Glock17); Attach and IconLibrary use it,
  parts carry Component "Muzzle" and the attribute `Build` is the device id. ViewGun, GunFeel and ViewModel leave such a
  device out of the pistol's own measured shape (only the muzzle end and the sight line count it). Endeavor: calibre
  ".45" (Round45), `Calibers[c].Suppressed` = the Noise of a gun with a suppressor and no Noise of its own (.45 22, 9mm
  30, 5.56 38), weapons `M2011`, `M45A1`, `M45A1SD` (Dealer, Vault; Rival carries .45; sentries never). Front:
  sidearms have the Muzzle slot, `Firearms.Fits(def, attId)` (attachment `Sidearm = true`: only the Suppressor on a
  pistol), order field `SidearmMuzzle` (nil keeps the last, false takes it off) -> `kit.SidearmAttachments`,
  `Guns.Loudness(w)` (Ammo `Suppressed` .55 on .45ACP). Tests: "2011:", "45:" in scenario.lua, "sidearm:" in war.lua.
  On this Windows machine put the scratch python3/luau/lint folders on PATH before the tests: exit 49 = python3 missing.
- The station rebuilt and quieter neon (owner, 2026-12-22, of a clip of the station: "i need better enviornments";
  cards: "The train station level", "Dark, with lit pools", "Old transit, worn and wet"; then "all the neon is too
  bright"). `tools/models/station_kit.py` (kitlib) -> `Assets.Station` (Trough and Cage lamp housings, Bench, Bin,
  Turnstile, Track, ThirdRail, Booth, Pipes, Tray, Notice, Stain_1..3). `src/server/SubwayDress.lua` `Dress(level)`
  (end of Subway.Build, in a pcall; `Preload` from Tutorial.Init) keeps Subway's blocks as collision and dresses them:
  CeramicTiles to a green band, Plaster above, tiled pillars and hall floor, ceiling beams clear of lamps, services,
  grime, puddles (attr Puddle, drips), the old Rail/LiveRail/Turnstile/Booth blocks hidden under meshes. Dressing is
  CanQuery false (light rays and rounds pass it) except benches, bins, vending machines and puddles. Every lamp gets a
  SpotLight "Pool" (Face Bottom, SubwayDress.Pool) and a weaker PointLight spill; Stealth.ExposureAt counts both,
  so standing in a pool lights you more and its edge less (the scenario's body-by-the-fuse-box check needs Angle 130).
  Lights made by script must set Enabled = true (the mock's default is nil). Amber ExitLamps over doorways are not
  stealth lights. Config.Tutorial.Sky Ambient raised to (24, 25, 30). Neon: `src/client/Glow.lua` (Start from Main)
  shows every Neon part at Config.Glow.Scale (0.5) of its server colour and rescales after server changes; CityBloom
  from Config.Glow.Bloom. Blood pools (Main bloodPool) lie on the floor found by a raycast, in 3-5 dark lobes.
- The bodycam look (owner, 2026-12-22, of a screenshot of a bodycam shooter prompt: "i'd like something similar for our
  first person and for the front"; picks: the eye stays in the head, subtle, a terse timestamp, Endeavor first person
  only). `src/shared/BodyCam.lua` (`Start({ Active, Aiming, Label })`; tuning Config.BodyCam): ScreenGui "BodyCam"
  (DisplayOrder -5, under every screen) with tiled grain re-placed Grain.Fps a second and the lens edges
  (`Assets.BodyCam` Grain / Vignette, tools/textures/bodycam.py --upload), ColorCorrectionEffect "BodyCamGrade", the
  corner line `StampText` ("> STACK . REC . hh:mm:ss"; the Front's Label "LINK"; hour from Lighting.ClockTime). The
  camera sway (`Sway`: handheld drift, step roll/dip/drop, AimKeep while aiming) is put on at render priority 202 and
  taken off at 199 (`Unsway`), because Roblox's camera reads its next look from the last frame's: a camera change
  left on adds up. Eyes: `Light(position)` = open sky by rays + the hour + lamps within Exposure.Radius, `TargetFor`
  -> an exposure change followed slowly into the dark, quickly into light; it rides on the base exposure (a write by
  anyone else becomes the new base) and Lighting attribute `BodyCamExposure` holds its share (LowLight saves the base
  without it).
  The eye (owner, 2026-12-23, of github.com/RezAIT00/agent-demos prompts/backyard-pov, a first-person film path traced
  in Blender: "this kind of fidelity"; Claude explained a live game cannot match that; picks: "Its methods, live in
  game" and "both actually" (a pre-rendered cutscene test after), the eye first, rare quick blinks, only the far
  background soft). BodyCam also: `Head(rate, lag)` (roll into a turn, a spring on the clean camera's yaw rate carries a
  fast look on and settles; added to the sway, so Unsway takes it off), blinks (`Lids(t)`, Frames LidTop/LidBottom with
  soft UIGradient edges; not while aiming, LMB held, Blink.Busy after a health drop, or opts.Busy: Endeavor passes
  `Vitals.InFight`), glare (`SunGlare`, Assets.BodyCam.Glare sprites on the sun with a clear ray and on up to
  Glare.Lamps lamps found by Light()'s scan, the grade's Brightness/Contrast veil), far background (Config.BodyCam.Depth;
  borrows Lighting's DepthOfFieldEffect, e.g. CityDepth, and puts it back). Tests: "eye:" in client.lua, warclient.lua.
  Flipbook (Andy's card: "No, use a free picture flipbook"; a video upload costs 2,000 Robux each): pre-rendered shots
  as uploaded pictures. `tools/models/render_flipbook.py` (Cycles, imports render_intro; after train.py car door and
  tools/textures/gen.py; ~50 s a 960x540 frame on 4 cores) -> out/flipbook/f_###.png; `tools/textures/flipbook_upload.py`
  (ids kept in out/flipbook/ids.json) -> `Assets.Flipbook.Opening`; `src/client/Flipbook.lua` `Play(parent, name)`
  (preload up to Config.Flipbook.Preload, Fps 12, fades, Space skips) runs at the start of client/Intro's play(),
  before the title and the timeline. GIF for Andy: /mnt/project-files/flipbook-test/opening.gif. Tests: "flipbook:" in
  client.lua. Endeavor: Active = helmetcam; Front: always. `src/client/Impacts.lua` moved to `src/shared/Impacts.lua`
  (`Start(air)`; the Front's "Impact" event lands through `Impacts.At(position, normal)`, the old puff only when no
  part is found or a body was hit). Roblox has no lens warp, so there is no fisheye. Tests: "bodycam:" in client.lua
  and warclient.lua. Unseen in game: all of it.
- The flashlight (owner, 2026-12-22: "a flashlight, prefereably on f when in the inventory, and bindable when mounted
  on a weapon"; card picks: F with a gun out (melee keeps F for block/parry), clipped to the chest otherwise, rebind the
  light key only, guards see the beam, batteries drain, in the train kit, Endeavor only). Tuning `Config.Light`.
  `src/server/Flashlight.lua`: one light on or off (`data.Light` {On, Charge[Chest | weapon id]}); `Source` = the
  held gun's rail light (a HeldWeapon part named "LightLens_*" / "Light_*": the Whisper models carry one) else the
  chest torch. The torch is worn OFF the grid (`data.Clipped`, like a worn pack; the pockets were full at the
  manifest otherwise): a Flashlight entering the pack clips itself on (`AutoClip`) unless taken off by hand
  (`Unclip` -> data.NoClip; Use or Remote Light("Clip") puts it back); `Config.Tutorial.Clip` clips one on in
  Inventory.TrainKit; Permadeath drops it with the remains. The chest torch is parts ("ChestTorch" model, IntroKeep
  hides it under the cloak). Beam = Attachment "FlashlightBeam" + SpotLight (Shadows) + PointLight spill; the gun's
  beam is aimed along the bore from the GripC1 frame (BarrelY turn, as GunFeel). Drain every Tick; under Dim the
  beam fades, at 0 it goes out (DryClick at pitch 1.8 = the switch). Item `LightCell` (Consumable, Cell) loads the
  light in use; Dealer sells Flashlight and cells, loot tables carry cells. Remote "Light"(nil | "Chest" | "Clip" |
  "Unclip"), Remote "Setting"("LightKey", name in Config.Light.Keys) -> data.Settings (kept through wipe) + player
  attr LightKey. Char attrs LightOn, LightSource, LightCharge. Stealth: Exposure >= Config.Light.Exposure while on;
  a beam on a Patrol/Suspicious guard's chest (LightAt >= Notice, clear line) -> investigate the player's spot,
  every NoticeEvery. Client `src/client/Flashlight.lua`: `Began(key, packOpen)` before Style.Began in Main (F: gun
  out or pack open, else falls through to block; a rebound key always), `Rows` on the L panel (Change cycles the
  key, Unclip). Tests: "flashlight:" + 2 stealth lines in scenario.lua, "flashlight:" in client.lua. Not done: a
  Blender model for the chest torch, the Front, a visible cone in fog.
- The ruined city made real (owner, 2026-12-25: pasted a samurai-game Blender render prompt, "Can you use this to
  improve the game?"; card picks: "Upgrade the ruined city" (keep the story), "Wet only while it rains", "Yes, mirrored
  glow under signs", "Both, plus smog over the stacks", "Near pockets and drains only", "Stay at 1K", "All three").
  Tuning `Config.Weather` + `Config.Grime`. Wet ground: `tools/textures/scans.py wet` builds a "Wet_<x>" twin of 9
  ground/wall scans (darker, roughness Floor + Keep x dry; dry normal and metal maps) written into default.project.json
  as extra MaterialVariants; `src/client/Weather.lua` swaps them in with `MaterialService:SetBaseMaterialOverride`
  (works from scripts: real-server test) while `wetness` >= 0.5 (rises over Wet.Rise s of rain, dries over Wet.Dry;
  never in Under/Station/Clean air; always on the lift street). Puddles: a roll per Puddles.Cell ground cell round
  the camera (seeded by the cell, so the same puddles come back), open sky only, attribute `Puddle`, listed in
  `Impacts.Puddles` (shared/Impacts rings them whenever Air.RainOn). Neon on wet ground: lights (Neon parts, parts
  with a Light) filed in a 64-stud grid; each Streaks.Every the nearest Max get a streak (an unlit SurfaceGui on a flat
  part, picture Assets.Weather.Streak) where the eye's line to the light's mirror image under its ground meets the
  ground, if that ground is wet or a puddle and nothing blocks the light. Mist: banks per Mist.Cell on open ground,
  rate by weather (Fog thickest), x Dark off Day, green x Sludge over sludge. Litter: paper (flipbook Assets.Weather.
  Litter) and soot round the camera, `WindAffectsDrag`; `server/Sky` sets `workspace.GlobalWind` each hour
  (Weather.Wind by weather, rolled direction). Haze: World.Sky.Rain/Fog Density and Haze added in client/Air.
  `server/Megacity` buildSmog: SmogBank emitters over every Air "Smog" district (own Random 7071). `src/server/
  Grime.lua` (task.spawn from Main after the Waysigns): walks the city at street level every Grime.Step, open sky
  only; ground stains (Grime, Oil on asphalt) and a wall within Grime.Wall (Soot and Water on tall faces, Rust, Damp)
  as Decals on thin CanQuery-false parts in workspace.Grime; `Grime.Moss(pos)` (pocket edge, sludge banks within
  MossBand) turns them to MossGround / MossWall. Pictures `tools/textures/weather.py` -> tools/textures/weather.json
  -> `Assets.Weather`. `src/client/CameraTrail.lua`: on at 201, off at 198 (nests inside BodyCam's 202/199), swings the
  third-person camera round the focus against the turn rate (Trail.Lag, MaxYaw/MaxPitch), off while Aiming, in first
  person and held cameras. `src/client/FootPlant.lua` (Stepped): nearest Feet.Max bodies; FK from the joints'
  Transforms (never last frame's parts), hips lowered to the lower foot's ground (Root joint), the other knee bent to
  its ground (two-bone), feet kept level; fades out with speed (Still/Moving), in the air, prone, knocked, cutscenes.
  Roblox 4K: live since 2026-01-30 (devforum 4316229), not used (Andy: stay at 1K). Tests: "weather:", "camera
  trail:", "feet:" in client.lua; "grime:", "wind:", "smog:" in scenario.lua. Unseen in game: all of it.
## State (2026-11-13)
- Endeavor v200 (2026-12-26; v198-v199 the same without the F2 weather buttons, v198 with grime short of the east side): the ruined city made real
  (block "The ruined city made real"; F2 dev panel Weather: Rain / Fog / Clear). Real server: start 8.4s, 0 warnings; 9 wet variants swap in live, all 28 new
  pictures load; grime 1,342 ground, 577 walls, 260 moss. Awaits Andy: docs/TESTING.md "Endeavor: the ruined city
  made real".
- Endeavor v197 (2026-12-23): a pre-rendered opening for the train ride, played as a 48-picture flipbook (block "The
  bodycam look", Flipbook). Real server: start 10.2s, 0 warnings, all 48 frames load. Awaits Andy: docs/TESTING.md
  "Endeavor: a pre-rendered opening for the train ride".
- Endeavor v196 + Front v66 (2026-12-23): the eye in first person (block "The bodycam look", The eye). Real servers:
  Endeavor 10.9s, Front 4.9s, 0 warnings; the glare image loads. Awaits Andy: docs/TESTING.md "Endeavor and Front:
  the eye in first person".
- Endeavor v194 (2026-12-23): the way to the job and the first job (Andy's card picks: main loop "Contract runs",
  pointing the way "Both", first minutes "A fixed first job"). `Path.Step` returns a third value, the step's place
  (free bay / own bay / the freight district's centre) -> player attribute `PathTarget`. `src/server/Waysigns.lua`
  (Init from Main after Lots, in a pcall; Config.Path.Signs): dead "LINE 9" posts near every 140-stud grid node of
  the core on open ground, tag "Line9Post", part "Head". `src/client/Waysigns.lua` (`Look(from, target)`,
  `Direction`, `Lit`): the Max nearest posts within Range get a client-only Neon arrow + PointLight pointing down
  the longer street leg; posts within Arrive of the step stay dark and all go dark on arrival. `Terminal.FirstJob`
  (from Terminal.Open): once a life (`data.FirstJob`, wiped with the body) the freight of the district nearest the
  bay is put on the board; Path step "Report" ("> BAY nn . TERMINAL . WORK ASSIGNED") until then. Not done: the
  arrows follow the grid, not a walked route; no signs for raid, clear or bounty contracts. Tests: "loop:" in
  scenario.lua, "waysigns:" in client.lua. Real server: start 12.0s, 0 warnings, 71 posts, none inside another part.
  Unseen in game: all of it. Awaits Andy: docs/TESTING.md "Endeavor: Line 9 signs and the first job".
- Endeavor v193 (2026-12-23): the clear loop, first cut (Andy's card pick "No clear loop to play"; built on the
  recommended picks while his three loop cards were open: contract runs, a terse line, a first-job chain).
  Terminal board Kind "Freight" (`Freight_<i>` per core district, T.Rewards.Freight by Danger, T.FreightNeed 4;
  `def.Line` = the short form): accepted with no contact, counted from NPCs.Killed by City.DistrictAt(the body) (not
  `Owner` models), paid through Builds.Earn (carried until home), repeatable, quiet (no server-wide line, no Broker
  trust, never given as rival intel). Client: FREIGHT rows above RAIDS in renderTerminal. `src/server/Path.lua`
  (Init from Main in a pcall): `Path.Step(player)` reads the step from the profile, never stores it: Sign (manifest,
  no bay) -> Login (bay computer, no stack) -> Board (n open) -> Work (the held contract, d/n) -> Home (carried
  credits) -> Board; nil in the station or with no computer. A 1 s loop sends the line when it changes over
  Remotes.QuestChanged with no count (the client shows it as is in the quiet "Quest" note); Quests.Push defers to
  it, so the random task only shows when the loop has no line. Terminal requires City by name (`city()`): a plain
  require is a circle the type check refuses. Not done: lit Line 9 signs leading to the job (card open), a bay
  claimed with scrap has no computer and so no loop line. Tests: "loop:" in scenario.lua.
- Endeavor v192 + Front v65 (2026-12-23): Andy: "GET THE GAME TO A PLAYABLE STATE"; his card pick: "No clear loop to
  play" (the loop work follows; this round is the stuck spots a read-through of the new-player path found, none seen
  by the mock). Lifecycle.Spawn connects `Died` before anything else and protects the rest (a failed body retries
  after 3 s); `onDied` protects its consequences, so the next body always loads. WorldPhase.Place (the first bodies up
  through Emerge) now runs `arrive` (task, spawn protection): before, the first solo player on a server had no task.
  Tutorial.Finish keeps the station until the world is open. Both servers listen to TeleportService.TeleportInitFailed
  (NeuralNet `pendingTeleport` -> Uplink "Failed"; Soldiers `unlinking` -> a new recruit). client/Intro `ride` =
  pcall(play) + a watchdog at T.End + 12 -> `recover`; the server's IntroTimeout sends Intro "Timeout". Knock.Try
  refuses while the player attribute `Stealth` is set (alone in a level nobody can pick you up). The linked skills
  (github.com/AshExplained/roblox-skills, 40 generic guides) are reference only: Andy's decisions win over them, and
  its setup step (it rewrites CLAUDE.md) is never run. Not fixed, known: Roblox's Reset Character is a permadeath in
  the city; fast F taps can drop a block release at the rate limit; the title cover can lift before a slow first spawn.
- Endeavor v190 (2026-12-22): the flashlight (block "The flashlight"). Real server: start 10.7s, 0 warnings; both
  Whispers carry Light_Polymer + LightLens_GlassDark and the beam frame lies along the bore. Unseen in game: all of
  it, most of all the beam's look and brightness in the station. Awaits Andy: docs/TESTING.md "Endeavor: the flashlight".
- Endeavor v189 + Front v64 (2026-12-22): the bodycam look in first person and Endeavor's impacts on the Front (block
  "The bodycam look"). Real servers: Endeavor start 11.9s, Front 6.8s, 0 warnings; both overlay images load. Awaits
  Andy: docs/TESTING.md "Endeavor and Front: the bodycam look in first person".
- Endeavor v187 (2026-12-22): Andy: "the recruit menu didnt work, nothing was visible". The app's data only came from a
  terminal's M prompt, so N elsewhere showed an empty tab. `Screen.Shown(tab)` -> Remote "RecruitAsk" -> NeuralNet
  pushes the snapshot (picks the faction like the terminal). Real server: start 13.3s, 0 warnings. Awaits Andy:
  docs/TESTING.md "Endeavor: the recruit menu opens anywhere".
- Endeavor v184 + Front v63 (2026-12-22): Andy: "the unholster displays a carbine instead of the handgun, there shouldnt
  be a carbine in your inventory for the train mission at all. you can find one", "refine that grab and takedown
  animation". `Tutorial.Prepare` (Lifecycle.Spawn, before the first gear update) -> `Inventory.TrainKit`: carbines and
  whatever blocks the kit go to `profile.TrainStorage` (returned by Inventory.Push once Intro.Done, as space allows), the
  Whisper is equipped; no equip, swap or drop while `Cutscene`. "WeaponsCache" (Config.Tutorial.WeaponsCache) beside the
  ticket booth. HeldWeapons.Attach keeps only the last request per mount (a late load made a second weapon).
  `src/client/GuardContact.lua` fits both bodies' arms to the guard's collar through ArmIK (opts.Bare = no weapon
  grip) and hides weapons during a hold or takedown; the hold uses a shoulder camera, also from first person. Real servers:
  start 8.7s / 5.7s, 0 warnings; Whisper alone in the hand with a Carbine loading. Unseen in game: the grab in motion.
  Awaits Andy: docs/TESTING.md "Line 9 draw and guard holds".
- Endeavor v182 (2026-12-22) adds four Enemy Step tracks. Q near a launched NPC,
  then light for Sky Hook, Air Cross and Breakaway, or heavy for Starfall.
  Only confirmed hits on the stepped target refresh the hover. All five smoke
  suites passed. Roblox loaded all 16 swing tracks and started in 7s with 0 warnings.
- Endeavor v181 (2026-12-22): 12 new melee tracks in tools/anims/anims.py SIGNATURES. Swings.Animation selects
  by family, combo label and actual shape. Combat sends the family and Main forwards the range too. The third
  unarmed hit uses the SnapKick body and foot trail over the existing Jab trace. No changes to server hit windows
  or damage. tools/realserver/strikes.lua loaded all 12 on v181. Startup 10.2s, 0 warnings. Check motion in play.
- Endeavor v180 (2026-12-22): rebuilt all five melee models in tools/models/weapons.py. Same grip radii, scale
  and combat data. tools/realserver/melee.lua verified every equipped mesh set, palm, forward reach and icon
  on v180. Startup 15.6s, 0 warnings. Check swings in play (docs/TESTING.md, Endeavor melee models).
- Endeavor v179 + Front v62 (2026-12-22): the 2011 and the .45 in Endeavor, suppressors on the Front's pistols (block
  "Suppressed pistols and the .45"). Real servers: Endeavor start 13.8s, Front 7.3s, 0 warnings; the suppressor sits centred
  on the bore, flush with the slide, on all four pistols. Unseen in game: all of it. Awaits Andy: docs/TESTING.md "Endeavor and Front: the
  2011 and the quiet .45".
- Endeavor v178 + Front v61 (2026-12-22): every gun model rebuilt and uploaded, the Whisper Mk IV, M45A1 and 2011
  added (block "The whole gun lineup rebuilt"). Real servers: Endeavor start 13.8s, Front 8.1s, 0 warnings; rifle
  first parts moved under 0.02 studs. Unseen in game: all of it, most of all the new holster and draw in the intro and
  the Front's pistols at their new size. Known test noise: scenario fails in a chain in about one run in ten when a
  random hostile kills the test player (also before this round); run it again. Awaits Andy: docs/TESTING.md
  "Endeavor and Front: the new gun models".
- Front v60 (2026-12-19): second photo check, M4A1, AKM, M1A/M14 and the AK-47 fixed (block "Rifles to real
  measurements"). Awaits Andy: docs/TESTING.md "Front: rifles checked against more photos".
- Front v59 (2026-12-19): the rifles checked against photos and fixed (block "Rifles to real measurements", photo
  check). Awaits Andy: docs/TESTING.md "Front: rifles checked against photos".
- Front v58 (2026-12-19): the rifles rebuilt to real measurements (block "Rifles to real measurements"). Real server:
  start 8.1s, 0 warnings; every gun and barrel assembles from meshes, live lengths M16A1 38.80, M4A1 33.00, AKM 34.57,
  AK-47 34.30, AK-74 37.10, M1 43.50, M14 44.30, M1A 44.30. Unseen in game: the hands on the moved grips. Awaits Andy:
  docs/TESTING.md "Front: rifles built to real measurements".
- Endeavor v177 (2026-12-15): fights you can see (block above). Awaits Andy: docs/TESTING.md "Endeavor: fights you
  can see".
- Endeavor v176 (2026-12-11): the city filled and the lift street lit (block above). Awaits Andy: docs/TESTING.md
  "Endeavor: the city filled and the lift street lit".
- Endeavor v172 (2026-12-11): UI round 3, the quiet HUD (block above). Awaits Andy: docs/TESTING.md
  "Endeavor: the quiet HUD".
- Endeavor v171 (2026-12-11): chip and shard icons in the pack (six skill chips and the data shard). Awaits Andy:
  docs/TESTING.md "Endeavor: chip and shard icons".
- Endeavor v170 (2026-12-11): UI round 2, the hideout, recruit app, computer and market as tabs. Real server: start
  8.2s, 0 warnings. Awaits Andy: docs/TESTING.md "Endeavor: every menu on the one screen".
- Endeavor v169 (2026-12-11): UI round 1, the field kit screen (block above). Real server: start 8.3s, 0 warnings, 44
  item pictures, the four long guns assembled from parts. Awaits Andy: docs/TESTING.md
  "Endeavor: the field kit screen".
- Endeavor v159 (2026-12-10; v158 the same without the collapsed buildings): melee round 6, wounds that show where
  each blow landed and stay on the corpse, blood on the blade until the hour. Awaits Andy: docs/TESTING.md
  "Endeavor: wounds and bloody blades".
- Front v57 + Endeavor v164 (2026-12-10): the Front's farmhouses, halls and faction bases rebuilt (block "Real
  lighting and scanned materials", round 18), the last round of the detail pass. Real servers: Front start 4.2s,
  Endeavor 8.7s, 0 warnings; 80 stage-1 buildings and both bases load with meshes, every stage asset loads.
  Awaits Andy: docs/TESTING.md "Front: farmhouses, halls and the faction bases".
- Front v56 + Endeavor v163 (2026-12-10): the Front's field kit rebuilt (block "Real lighting and scanned
  materials", round 17). Real servers: Front start 3.9s, Endeavor 8.5s, 0 warnings; 951 Front field pieces all with
  meshes. Awaits Andy: docs/TESTING.md "Front: sandbags, wrecks, wire and the field pieces". Next: the Front's
  staged buildings and bases.
- Endeavor v162 (2026-12-10): the frontier kit rebuilt (block "Real lighting and scanned materials", round 16).
  Real server: start 9.3s, 0 warnings; 234 trees, 430 dead trees, 253 rocks, 8 tents, 9 domes, 6 solar towers, all
  with meshes. Awaits Andy: docs/TESTING.md "Endeavor: the frontier's trees, rocks and camps". Next: the Front.
- Endeavor v161 (2026-12-10): hideout modules and loot containers rebuilt (block "Real lighting and scanned
  materials", round 15). Real server: start 9.2s, 0 warnings, all 13 models load with their meshes, 12 terminal
  shells. Awaits Andy: docs/TESTING.md "Endeavor: hideout modules and loot crates". Next: frontier, then the Front.
- Endeavor v160 (2026-12-10): the industrial ring rebuilt (block "Real lighting and scanned materials", round 14).
  Real server: start 8.4s, 0 warnings, 93 industry kits all with meshes. Awaits Andy: docs/TESTING.md "Endeavor: the industrial ring". Next in his order: hideout and loot, frontier, Front.
- Endeavor v157 (2026-12-10): the collapsed buildings rebuilt (block "Real lighting and scanned materials", round
  13). Awaits Andy: docs/TESTING.md "Endeavor: collapsed buildings".
- Endeavor v156 (2026-12-10; v154-v155 the same with fewer cables): the street detail pass (block "Real lighting and scanned materials", round 12).
  Awaits Andy: docs/TESTING.md "Endeavor: streets full of detail". Next kits in his order: collapsed buildings,
  industry, hideout and loot, frontier, then the Front.
- Endeavor v153 (2026-12-10): intro round 4, the draw from a hip holster, the rack on the gun's own slide, a cleaner
  car, the platform slides in (block "The arrival smoothed out", round 4). Awaits Andy: docs/TESTING.md "Endeavor:
  the draw from the hip holster, a cleaner car, the platform slides in".
- Endeavor v152 (2026-12-10): melee round 5, skilled enemies guard, parry and feint; groups strike together when
  you are open. Awaits Andy: docs/TESTING.md "Endeavor: enemies that fight back".
- Endeavor v151 (2026-12-10): the street carbine's holo sight and layered suppressed sound, very deadly sentries,
  impacts everywhere, the cyan low-light eye (block "The lift street", Round 3). Awaits Andy: docs/TESTING.md
  "Endeavor: the street carbine's sight and sound, deadly sentries, a cyan night eye".
- Endeavor v149 (2026-12-10): the lift street polished (block "The lift street", Polish). Real server: start 9.4s,
  0 warnings. Awaits Andy: docs/TESTING.md "Endeavor: the lift street, polished".
- Endeavor v148 (2026-12-10; v146 had it without the cloak thread's v147): melee round 4, swing sounds by weight, near-miss whooshes, killing blows that
  land harder. Awaits Andy: docs/TESTING.md "Endeavor: swings that sound their weight, near misses, killing blows".
- Endeavor v145 (2026-12-10): melee round 3, the camera jolts with each blow and blocks spark where the blades
  meet. Awaits Andy: docs/TESTING.md "Endeavor: blows you feel in the camera, and guards that spark where the blades meet".
- Endeavor v150 (2026-12-10): denser city buildings (block "Real lighting and scanned materials", round 11).
  Real server: start 7.6s, 0 warnings; all 15 kits load with every part on a mapped material.
  Awaits Andy: docs/TESTING.md "Endeavor: city buildings with depth".
- Endeavor v144 (2026-12-10): melee round 2, blows that sound like what they hit and the sledge and spear carried.
  Awaits Andy: docs/TESTING.md "Endeavor: blows that sound like what they hit, and heavy weapons carried".
- Endeavor v143 (2026-12-10): melee blows with weight, the first gameplay upgrade (block "Gait, weighted swings,
  the drag, limbs", melee feel). Awaits Andy: docs/TESTING.md "Endeavor: melee blows with weight".
- Endeavor v142 + Front v55 (2026-12-10): every body reshaped on the same skeleton (block "Round 6" / "Body
  upgrade"). Awaits Andy: docs/TESTING.md "Endeavor and Front: the bodies reshaped". Stills realistic-pass/round9.
- Endeavor v141 + Front v54 (2026-12-10): the gun models reworked (block "Guns from components" / realistic pass round
  3, "Model upgrade"). Real servers: Endeavor start 6.5s, Front 3.8s, 0 warnings; all 31 new models load with the old
  part names, pistols with identical bounds. Awaits Andy: docs/TESTING.md "Endeavor and Front: the gun models
  reworked". Stills /mnt/project-files/realistic-pass/round9. Next in Andy's order: character models, then gameplay.
- Endeavor v140 + Front v53 (2026-12-10): scanned gun metal, gun plastic and armour plate (block "Real lighting
  and scanned materials", round 10). Real servers: Endeavor 9.6s, Front 4.8s, 0 warnings; live Assets loads all three.
  Awaits Andy: docs/TESTING.md "Endeavor and Front: scanned gun metal and plate".
- Endeavor v139 + Front v52 (2026-12-10): scanned cloth and leather on every body (block "Real lighting and
  scanned materials", round 9). Real servers: Endeavor start 7.4s, Front 4.9s, 0 warnings; the live game loads all
  four new swatches. Awaits Andy: docs/TESTING.md "Endeavor and Front: scanned cloth and leather on the bodies".
- Endeavor v136 + Front v51 (2026-12-10): real lighting and scanned materials (block above; v136 also carries the
  intro thread's f9b45dc). Real servers: Endeavor start 6.2s, Front 8.3s, 0 warnings; 14 variants are the base
  overrides, all 56 maps load. Awaits Andy: docs/TESTING.md "Endeavor and Front: real lighting and scanned materials".
- Endeavor v148 (2026-12-10): the intro cloak draped on the current body. Awaits Andy: the cloak line in docs/TESTING.md
  "Endeavor: the rider on the bench, under the cloak".
- Endeavor v136 (2026-12-10): the rider on the bench under the cloak (block "The arrival smoothed out"). Awaits
  Andy: docs/TESTING.md "Endeavor: the rider on the bench, under the cloak".
- Endeavor v137 (2026-12-10): the first-person gun and hands fit, key 1 swaps without a holster (block "First person
  and the gun in view", fit pass). Awaits Andy: docs/TESTING.md "Endeavor: the gun and hands fit together".
- Endeavor v134 (2026-12-10): the arrival smoothed out (block above). Awaits Andy: docs/TESTING.md "Endeavor: the
  train ride smoothed out".
- Endeavor v133 (2026-12-10): first person works from the mouse wheel and draws a big gun with gloved hands (block
  above). Awaits Andy: docs/TESTING.md "Endeavor: first person works, and the gun in view".
- Endeavor v130 (2026-12-10): the lift street (block above). Awaits Andy: docs/TESTING.md "Endeavor: the lift street".
- Endeavor v129 + Front v50 (2026-11-24): saves on ProfileStore (same DataStore) and tools/check.sh before every
  publish. Real servers: Endeavor start 12.8s, Front 8.3s, 0 warnings; a save written by ProfileService loads in
  ProfileStore with every field, a key left locked by a dead ProfileService server is taken over in 0.3s, live saves
  read with their Data and Hideout. Awaits Andy: docs/TESTING.md "Endeavor and Front: safer saves".
- Endeavor v128 (2026-11-14; v127 the same without the body exclusion): Andy: "the shots should break light sources
  like splinter cell". Stealth levels' "StealthLight" lamps already broke (Stealth.BreakLight); now
  `Stealth.ShootOut(inst, position, player)` (from the Combat.Shot handler) puts out any other lit part a round hits
  or the lit part of the same model within Config.Stealth.ShootOut.Reach of the hit: no bigger than MaxSize (8; so
  pylons, the obelisk and building signs stay), not Unbreakable, not inside a body (Humanoid, AnimationController,
  "Skin" tag, Skinned); Neon turns to dark glass, World "LightBreak", Glass noise; attribute ShotOut;
  `Stealth.RestoreFixtures` from Cycle.Run relights them. Real server: 483 of 512 small lights go out on a direct
  hit (the rest are bodies' glow and one Unbreakable lamp), all 9 breakable station lamps from the floor. Awaits
  Andy: docs/TESTING.md "Endeavor: shoot out the lights".
- Endeavor v126 (2026-11-14): Andy: the Whisper's shots "did NOT go to the crosshair ... it was drawn incorrectly".
  The server's round already follows the camera's aim from the shoulder (scenario check "gun: the round flies along
  the aim from the shoulder") and the tracer starts at the real muzzle (real server). What was wrong: the aim poses
  hold the bore level, so a pitched camera sent the tracer off at an angle from the barrel; the reticle sat half the
  top bar low (its ScreenGui did not ignore the inset; it has its own layer "ConduitReticle" now); GunFeel's flash
  and smoke went backward (the gun frame's barrel is +Z, LookVector is back). Now while a gun is aimed client/
  Handling bends the Waist (Transform, after the animation step, about the root's right axis) to the pitch from
  Config.Stealth.Aim.Pitch.GunHeight above the root to what the reticle is on; other bodies use attribute AimPitch
  (degrees, set by Combat setAim from each shot's aim) while their `Aiming` is on. Likely also part of Andy's view:
  he played before v124, when no animation played, so the gun hung at the side. Awaits Andy: docs/TESTING.md
  "Endeavor: shots go where the crosshair is".
- Endeavor v124 + Front v49 (2026-11-14): Andy's Studio play closed after the shaft with "AnimationTrack limit of 64 tracks exceeded for
  'Kinslauer'" on every Play (idle and walk included). Roblox refuses to play on an Animator that holds more than 64
  loaded tracks; the player's body had loaded ~60 of the game's animations (shared/Anims cached them forever) plus
  Animate's and Movement's own. Fix: shared/Anims holds at most `Anims.Cap` (36) per Animator and destroys the least
  recently asked track that is not playing; character/Animate fetches the game's own cycles through Anims (one Walk
  track, not two) and loads Roblox's stock ones on first use. Rule: never LoadAnimation outside shared/Anims for the
  game's own animations. Whether the 64-track limit also closed the test window is not proven. Tests: "anims:",
  "animate:" in client.lua (gen.py now emits TREE_CHARACTER). Awaits Andy: docs/TESTING.md "animations keep playing".
- Endeavor v125 (2026-11-14): first person draws the gun, hands and arms; swings follow the look and the mouse
  flick (block above). Real server: start 9.3s, 0 warnings; a mid-arc slash tip sits 1.5 above the root looking level, 2.1 below it looking down, 4.4 above looking up. Awaits Andy: docs/TESTING.md "Endeavor: first person is drawn, and swings follow the mouse".
- Endeavor v121 + Front v48 (2026-11-13): Andy's second look at the one-piece body (it animates now): new walk / jog
  / run, backward and sideways steps, swing and guard arms solved by ArmIK with coil and follow-through, the carry
  became a collar drag with search from the grab, limbs break or come off on direct hits and no body bursts (block
  "Gait, weighted swings, the drag, limbs" above). Real servers: Endeavor start 7.0s, Front 5.0s, 0 warnings; on real
  Raider and Sentry bodies a chest hit takes nothing, a blunt arm hit breaks, a cut takes the arm and the leg off,
  the piece and the stump cap are made, the weapon goes with the right hand. Unseen in game: all of it in motion,
  most of all the ArmIK arms against the live animation and the folded limb inside the stump. The scenario check
  "exchange: banked at home, it can be listed for a fee" fails in about one run in six (not looked into). Awaits
  Andy: docs/TESTING.md "Endeavor: walking, heavy swings, the drag, and limbs that break or come off".
- Endeavor v119 + Front v47 (2026-11-13): Andy's first play on the one-piece body: "the model had no animations, so
  he was crouching the entire time". Likely cause (not seen, no screenshot arrived): the skin's bones are named after
  the limbs, so the character's Animator wrote animation poses into them after Skin's render-step write. Skin.lua now
  also sets the bones on RunService.Stepped (after the animation step). Bones cannot be renamed (the mesh binds them
  by name). The seated pose was refitted to the new legs (_SEAT in anims.py). The throw has flight: Config.Stealth.
  Cqc.Throw Release/Speed/Lift/Radius/Slam; Stealth.Throw(player, model, fromHold, aim) sweeps a Spherecast along an
  arc the way the camera looks (Cqc remote's third argument), a wall faster than Slam.Speed hurts and doubles the
  time down (World "Slam"), another guard goes down too. Awaits Andy: docs/TESTING.md "Endeavor: the new body moves,
  and the throw has speed". If the body still does not move, get an F9 Client screenshot; the next thing to try is
  holding the skin outside the character model, away from its Animator.
- Endeavor v116 (2026-11-13): pistols held by the grip at life size, with new low-ready, aim, reload, wall, draw
  and rack arm poses. Real server: start 10.0s, 0 warnings; checks above. Unseen in game: all of it in motion.
  Awaits Andy: docs/TESTING.md "Endeavor: pistols held by the grip".
- Endeavor v114 + Front v45 (2026-11-12): the Front's gun handling on every gun in Endeavor and jointed fingers on
  every body. Real server: start 7.1s, 0 warnings (Front 5.3s, 0 warnings); on real bodies the Duty Pistol slide
  travels 0.46 back and home, the Carbine carrier 0.33, the Whisper does not cycle, magazines travel 1.2 and seat
  exactly, the left arm's IK is used. Unseen in game: all of it. Awaits Andy: docs/TESTING.md "Endeavor: the gun in
  the hand and fingers on every body".
- Endeavor v112 + Front v44 (2026-11-12): things you make, round 7 and the last of the reference picks (the Breaker
  and Cable arms on K held, the Neural Shackle and the holding frame, thralls released / sent to the Front /
  escaping as invaders, dogs, cyberdogs, drones and hybrids, the proxy frame's humanoid drone, thralls fighting on
  the Front). Real servers: Endeavor start 9.0s, Front 4.5s, 0 warnings; the three strays stand on the pockets'
  ground; the Front builds a thrall's soldier body in Pact kit. Awaits Andy: docs/TESTING.md "Endeavor and Front: things you make". All 7 rounds of
  docs/Reference-Picks-Plan.md are built.
- Endeavor v111 (2026-11-12; v110 the same round without the starting sky): world and money, round 6 of the reference picks (the hour's time of day and weather,
  parties, strongrooms and the S4 store cage, five party runs below the Sumps, generator fuel, timed crafting, the
  condenser, trust and swaps, the conduits' exchange, the Line 9 drop). Awaits Andy: docs/TESTING.md "Endeavor:
  world and money". Next: round 7 (things you make).
- Endeavor v109 (2026-11-12): builds, round 5 of the reference picks (Line 9 batches and the rare empty body, implant
  load and K actives, skill chips at the bench, vows at the computer, the Broker's grade trials, xp and credits
  carried until home, practice, the stack slot kept through a reboot, the riddle basin in the Rootwork). Real server:
  start 8.7s, 0 warnings; the basin and its 4 stones stand on the Rootwork's moss, the basin hidden under it; 4
  trials on the board; 2000 rolls gave 20 empty, 113 rare, 507 good. Awaits Andy: docs/TESTING.md "Endeavor:
  builds". Next: round 6 (world and money).
- Endeavor v108 (2026-11-12): stealth, round 4 of the reference picks (the second before a guard shouts, guards who
  adapt after alarms, lockers, sleeping darts, thrown bolts, soot poncho and sentry uniform, questioning a held
  guard, overseers asleep on shift). Real server: start 8.1s, 0 warnings; 4 lockers below the Sumps stand on the
  floor, 1 of 4 overseers asleep on the first shift. Awaits Andy: docs/TESTING.md "Endeavor: stealth". Next: round 5
  (builds).
- Endeavor v107 + Front v41 (2026-11-12): guns and ammo, round 3 of the reference picks (round types and the EMP
  .22 that kills guards' radios, magazines loaded by hand, plate that wears through, glances off plate, hot barrels,
  three kinds of jam, tired arms, range marks, dropped guns grabbed into the hand, stack tags). Real servers:
  Endeavor start 7.0-8.4s, Front 4.3s, 0 warnings; dropped Duty Pistol, Carbine and AK-47 lie flat on the floor
  (0.16-0.23 studs high). Awaits Andy: docs/TESTING.md "Endeavor and Front: guns and ammo". Next: round 4 (stealth).
- Endeavor v106 (2026-11-12): the kit and two weapons, round 2 of the reference picks (rig and belt, weapons
  carried at their mounts, key 1 swap mid-combo, key 2 quick dressing, lock-on with lunge and rising cut, delayed
  and out-of-a-roll attacks, the corner combo count, shots that keep a juggle up, knocked down not dead). Awaits Andy:
  docs/TESTING.md "Endeavor: the kit and two weapons".
- Endeavor v104 + Front v39 (2026-11-12): wounds, round 1 of the reference picks (body parts, bleeds, breaks,
  pain, concussion, bruising under plate, six treatment items, surgery, medbay healing, the Reach's doctor, scars,
  hunger, the body outline). Real servers: Endeavor start 9.4s, Front 3.9s, 0 warnings; on the real Conduit body
  every limb maps to its wound part. Awaits Andy: docs/TESTING.md "Endeavor and Front: wounds". Next: round 2 (the
  kit and two weapons). Andy answered the drone row: it carries a lot of weight and fights mainly with guns.
- Endeavor v103 (2026-11-12): fire actions. The Whisper is racked by hand (T) after every round, the Carbine,
  Garand and Duty Pistol are semi-automatic, the AK-47 automatic. Real server: start 7.8s, 0 warnings. Unseen in game: the rack animation
  on the standing body. Awaits Andy: docs/TESTING.md "Endeavor: single shot, semi-automatic, automatic".
- Endeavor v102 (2026-11-12): rifles. The 5.56 Carbine (AR parts), the AK-47 (7.62x39) and the M1 Garand (7.62x51)
  with a two-handed hold, automatic fire on the first two. Real server: start 10.7s, 0 warnings; all three assemble
  (3.3, 3.4 and 4.1 studs long) and the aim pose lines the bore up dead ahead on the real body. Unseen in game: the
  hold and the reload in motion, the rifle behind a wall, the feel of automatic fire. Awaits Andy: docs/TESTING.md
  "Endeavor: rifles".
- Endeavor v95 (2026-11-12): calibres and plate. The Whisper is a .22 (stopped by any plate, one round through
  the face), sentries wear helmet / vest / bracers / shin guards and carry 9mm or 5.56, the Duty Pistol (9mm) can
  be looted. Real server: start 12.1s, 0 warnings; hit zones read right on the real Sentry body (crown and back of
  the head = helmet, face = flesh, chest = vest, belly and thigh = flesh); 200 loot rolls gave 132 9mm, 68 5.56,
  44 pistols, never both calibres. Unseen in game: where the helmet line sits against the model, the ping sound.
  Awaits Andy: docs/TESTING.md "Endeavor: calibres and plate". Open: no 5.56 gun in Endeavor yet; players have no
  plate zones. The thread "Build Front stasis tank intro" is rebuilding the Front's guns from components: new guns
  should name a `Caliber` from Weapons.Calibers.
- Endeavor v94 (2026-11-12; real server: start 7.8s, 0 warnings, 18 skinned figures on their plinths, 4 overseers, 3 stores, the shaft head on the plaza island): the way down to the barrens (Sumps shaft, Barrens Hall 2, unhooking, the trail). Andy's
  lore answers are all in docs/LORE.md. Unseen in game: the hall's look, the statues' height at the cranks, the
  overseers' routes. Awaits Andy: docs/TESTING.md "Endeavor: the way down to the barrens".
- Endeavor v92 (2026-11-12): station fixes after Andy's play of v86 ("handles INCREDIBLY well"): guards path-find,
  the Whisper shoots visibly and headshots count, every guard can be searched, the whole UI scales with the screen.
  Real server: start 12.6s, 0 warnings; routes found from every guard post to the fuse box, up the stairs and into
  the control room. Unseen in game: the UI at the new scale (blind change: watch for text that overflows its plate),
  the tracer and kick. Awaits Andy: docs/TESTING.md "Endeavor: station fixes". Andy has not yet seen v86 on the
  one-piece bodies.
- Front v35 + Endeavor v99 (2026-11-12): cybernetic limbs shipped by the conduit (shop, order, body, effects,
  loot). Awaits Andy: docs/TESTING.md "Front: cybernetic limbs shipped by the conduit". A fallen body does not show
  its metal limbs yet.
- Front v33 + Endeavor v98 (2026-11-12): realistic pass round 6, strippable soldiers (bare clone body in the tank,
  battle attire from the barracks, kit and armour as layers, looted bodies stay stripped, cybernetic limbs and a
  heavy armour set rigged but given by no item yet). Endeavor only shares Rigs/Skin/Assets. Real servers: Front start
  5.3s, 0 warnings, every group hides and shows the right pieces on both sides, 4 layers of 15 bones on one body,
  fallen bodies strip 24 -> 14 pieces; Endeavor start 7.3s, 0 warnings. Unseen in game: all of it in motion, the
  shoulder of the bare body (a crease in the stills). Awaits Andy: docs/TESTING.md "Front: the realistic pass,
  round 6". Stills in /mnt/project-files/realistic-pass/round6.
- Front v28 + Endeavor v91 (2026-11-12): realistic pass round 5, one-piece soldiers on the Front (Union, Pact, the
  fallen, the calcified, simulation figures, tank clones); Endeavor only moved Rigs to common. Real servers: Front
  start 2.9s, 0 warnings, both skins 15 bones / 18 pieces, gear pieces hide and show, 9 simulation figures and 2 tank
  clones bodied; Endeavor start 10.3s, 0 warnings. Unseen in game: the rifle hold and stances on the new body, the
  first-person view of the own body. Awaits Andy: docs/TESTING.md "Front: the realistic pass, round 5". Stills in
  /mnt/project-files/realistic-pass/round5.
- Endeavor v90 (2026-11-12): realistic pass round 4, one-piece skinned bodies for the player and every enemy with
  human proportions; real-server start 11.1s, 0 warnings; all 7 kinds skinned, 15 bones each, bones follow limbs with
  0.000 error. Unseen in game (animation and rendering cannot be checked from Open Cloud): awaits Andy's look,
  docs/TESTING.md "Endeavor: the realistic pass, round 4". Stills in /mnt/project-files/realistic-pass/round4.
- Endeavor v88 (2026-11-11): realistic pass round 3, the gun parts library (Assets.GunKit, 13 guns; the Whisper is the
  hammer-fired railed suppressed build); start 6.1s, 0 warnings. Charts in /mnt/project-files/realistic-pass/round3.
  Only the Whisper is used in game so far; the other 12 wait for Andy's word on where they go.
- Endeavor v87 (2026-11-11): realistic pass round 2, the pistol kit (Whisper rebuilt from parts, 4 variants) and the
  live cloth cloak; real-server start 7.2s, 0 warnings, IntroKit cloak has 81 bones. Awaits Andy's look:
  docs/TESTING.md "Endeavor: the realistic pass, round 2".
- Endeavor v86 (2026-11-11): Metal Gear handling (stances, aim, sights, magazines, hold-up, throw, neck hold,
  carrying bodies, the wall); v85 the same day: playtest fixes (pistol every ride, third person, quiet screen, cloak,
  takedown alignment). Awaits Andy's play-through: docs/TESTING.md "Endeavor: Metal Gear handling". Andy reported
  "the right click broke" on v79; no fault was found beyond first person not turning the body (fixed); asked what failed.
- Front v47 (2026-11-13): the first-person view was filled by the inside of the coat (Andy: "my fpv is covered
  with the model"). The owner now sees only limb pieces of the own body (Main.client FIRST_PERSON_LIMBS: forearms,
  hands, legs; never the coat, torso, hips or chest gear); with a coat on, the upper arms are not drawn. The eye
  is still at shoulder height (root + 1.5), not moved. Awaits Andy: docs/TESTING.md "Front: the view is no longer
  covered by the body".
- Front v43 (2026-11-12): jointed fingers on the first-person hands, closed on the gun by code (CLAUDE.md "The
  gun in the view", step 4). Unseen in game: all of it; the hand frames are guesses checked only by drawings from
  real-server numbers. Real server: start 4.3s, 0 warnings, ReplicatedStorage.ViewHands holds 51 dressed pieces.
  Awaits Andy: docs/TESTING.md "Front: fingers".
- Front v42 (2026-11-12): gun handling a step at a time on R and T (magazine out, magazine in, the action), contact
  jolts, the magazine that falls, landing dip. Real server (the client modules run there on the M4A1, G17, Garand):
  the dropped magazine appears, the well is empty, the magazine seats exactly, the action waits for T, the left hand
  stays within 2.12 of its shoulder (arm 2.26), jolts turn the gun 1.3 to 2.4 degrees; start 4.2s, 0 warnings. Unseen in game: all of it; the
  jolt sizes are guesses. Awaits Andy: docs/TESTING.md "Front: the gun is worked step by step".
- Front v40 (2026-11-12): weapon animation made by code for every gun in the view (slide and carrier cycle, brass,
  lock back, the reload with the hand on the magazine, rack, check, draw, selector). Real server: the G17, M4A1, AKM
  and Garand copies have their moving pieces, the action runs its travel and comes home (M4A1 0.32 studs, G17 0.22),
  the left hand stays within the arm's length through the reload; start 3.2s, 0 warnings. Unseen in game:
  all of it. Awaits Andy: docs/TESTING.md "Front: weapon animation made by code".
- Front v38 (2026-11-12): the gun floats in the view and kicks on springs, the round follows the bore, the arms
  reach for the gun, muzzle flash, both-eyes-open scopes. Real server (the module run there against all 8 guns on the real soldier): sights on the eye line, hands 1.3 to 2.1 from the shoulders (arm 2.26); start 3.3s, 0 warnings. Unseen in game: all of it (the arms and the
  position of the gun most of all). Awaits Andy: docs/TESTING.md "Front: the gun floats and kicks".
- Front v37 (2026-11-12; real server 0 warnings): the three actions named and shown; M16A1 semi only; the Mosin's selector reads SINGLE.
- Front v36 (2026-11-12): AK-74, M4A1, M1A; the M16A1's own receiver; rifles shrunk to body scale (0.55).
  Real server: start 4.4s, 0 warnings, all four assemble (M4A1 3.6 studs in the hand, M1A 4.6). Unseen in game: the new size in the hands. Awaits Andy: docs/TESTING.md "Front: one more gun in each family".
- Front v34 (2026-11-12): gun families, carried spare parts, changing parts in the field (hold Y, 1-4) and
  everything at the barracks. Real server: start 4.2s, 0 warnings, all 5 rifles assemble. Awaits Andy: docs/TESTING.md "Front: gun families and changing parts in
  the field". Next: more guns from Andy's list, family by family.
- Front v31 (2026-11-12): guns built from components (AK, AR, Garand/M14 with three barrel lengths, muzzle devices,
  scopes, foregrip), new AK-47, M1 Garand, Glock 17, service revolver. Real server: start 3.0s, 0 warnings, all 5 rifles assemble in every barrel with suppressor, scope and foregrip. Unseen in game: the grip of the new
  models in the hands and in first person. Awaits Andy: docs/TESTING.md "Front: guns built from parts".
- Front v26 (2026-11-11): clean screen, crouch/prone/dive/roll, lean and peek, quick and careful reload, binoculars
  with marking. Awaits Andy's play-through: docs/TESTING.md "Front: clean screen, stances, Metal Gear handling".
- Endeavor v80 + Front v25 published (2026-11-10, the story joined up) and starting cleanly on real servers
  (Endeavor 5.8-9.6s, Front 2.4s, 0 warnings; intro probe ok); a real-server probe found 12 freight lifts, 12
  consignments and no city geometry inside any cab or shaft. The unlink teleport itself is only testable in the live
  game (the mock and Open Cloud cannot teleport). Awaits Andy's play-through: docs/TESTING.md "The story joined up".
- Endeavor v79 published (2026-11-10, the arrival) and starting cleanly on a real server (startup 5.8s, 0 warnings);
  a real-server probe built the station (204 parts, 0.5s), loaded the car shell, the Sentry rig, the IntroKit props
  and the new animations, and read exposure 1.0 under a hall lamp and 0.05 in the dark tunnel. Train intro, stealth
  station, takedowns, UI kit. New assets: Whisper,
  IntroCloak, SubwayCar, Rig Sentry (`tools/models/station.py`), 14 animations (Crouch_*, Takedown_*, Downed, Intro_*),
  7 sounds (`tools/sounds/station.py`). Unseen in-game: awaiting Andy's look at the ride and the station.
- Front v22 published (2026-11-10, the open world) and starting cleanly on a real server: startup 1.8s (models
  loaded in parallel 1.0s, terrain 0.7s), 0 warnings, ~3,850 parts (3,780 MeshParts), ~1,650 props.
- Endeavor v78 published (2026-11-10, the megacity) and starting cleanly on a real server: startup 4.4s (was 52.6s
  before City.Init preloaded every model in parallel), 0 warnings, ~12,250 parts in the workspace, megacity 2,800
  parts + 112 kit models + 180 props, 60 lights, 63 emitters.
- Endeavor v76 published (2026-11-10, geometric blocking) and starting cleanly on a real server: startup 52.6s,
  0 warnings (Front v19, unchanged since). Latest rounds: traced blades, keyframed animations, armoured dodge, frame
  data, group launches, guard, geometric blocking (see Decisions above).
- Earlier: both places published and starting cleanly (Endeavor v69, Front v19). Front v10 verified on a real server:
  Battlefield.Init builds 57 mesh structures, 621 sandbag nests, 14 wrecks, 36 hedgehogs, 27 crates in 3.9s, no warnings.
  Spawn fall-through fixed by anchoring the
  character for Config.SpawnSettle after placing it.
- User reported keys not working in Studio before v16; v16 adds visible swing arcs, block outline, sprint and a
  controls card. If keys still do nothing, get the F9 Client tab log.
- **Models are made here, not by the user** (they are "just a gamer"): Blender 4.2 runs headless in this env
  (`/home/user/scratch-blender/...`), props are built by script (`tools/models/`, see its README), previewed with a
  software rasterizer, uploaded as Model assets via Open Cloud (`tools/models/upload.py`, key needs Assets: Write,
  key user id 3155619052), and wired by ID in `src/shared/Assets.lua` with A/B/C condition variants. The nine street
  props + streetlight + 3 chunks, and the building kits (5 district styles x 3 heights x intact/collapsed,
  `tools/models/buildings.py`, bmesh-merged to ~7 MeshParts each, `Assets.Buildings` + `Assets.PickBuilding`) are
  done (Endeavor v18). Model loading is in `src/common/ModelAssets.lua` (cache, dress, anchor, bottom pivot).
  Enemy rigs (Raider/Brute/Shocker/Warden, `tools/models/raider.py` + `enemies.py`) are R15 limb meshes jointed by
  `src/server/Rigs.lua` (Motor6Ds from limb positions, Animator created before replication, Roblox's public R15
  idle/walk anims). The FBX import mirrors X, so every uploaded rig arrived with its Left limbs on its right (arms
  swung into the torso, user report 2026-11-03); `Rigs.Build` detects that from LeftUpperArm vs LowerTorso.RightVector
  and swaps the Left/Right names (verified live v68). Display mannequins stand on magenta pads by the test armory.
  Weapons in hand: `tools/models/weapons.py` + `firearms.py` -> `Assets.Weapons` (6 melee + 7 firearms), welded into
  RightHand by `src/common/HeldWeapons.lua` (Endeavor: every Stats.Apply, NPCs via `NPCs.Types[t].Weapon`, arena
  mannequins; Front: Soldiers.pushWeapon on deploy/switch). Grip offsets unverified in-game.
  Front props (`tools/models/front.py` -> `Assets.Front`): sandbag nests A/B tile the trench lips and nests, trucks A/B,
  hedgehogs on sector edges, ammo crates; a soldier's stacked sandbags carry the LowSandbags mesh inside the collider
  part. Everything falls back to the old generated boxes when an asset fails to load.
  Front staged buildings (`tools/models/front_buildings.py` -> `Assets.FrontBuildings`, Farmhouse 18x16x9 and Hall
  24x20x12, four stages each) replace the box structures; Battlefield picks the kit nearest the wanted width.
  Hideout modules (`tools/models/hideout.py` -> `Assets.Hideout`): bench per tier, vault, bunks, generator, turret, forge,
  medbay; each mesh sits inside its collider part (`dress()` in Hideouts.lua), prompts stay on the part.
  Sounds: 25 synthesized effects + 3 ambient loops (city hum, wind, Front wind with distant guns) (`tools/sounds/synth.py`, uploaded as Audio assets) in `src/shared/Sounds.lua`; both
  clients play them from their existing event handlers (`Sounds.Play(name, partOrPosition)`). Unheard by me: verify in-game.
  Prologue pod: WorldPhase.buildPlot shells the slab walls with `Assets.Compound.PodWall`; the tutorial console wears
  the Terminal shell and the supply locker is a crate.
  Barks: 12 synthesized hostile sounds (`Sounds.Ids.Bark<Type><Alert|Attack|Death>`), fired by NPCs.bark via World
  "Bark". City.Atmosphere sets Endeavor's night look (Atmosphere, bloom, grade) in City.Init; Arena defers to it.
  Loot meshes (`tools/models/loot.py` -> `Assets.Loot`): Loot.Spawn puts a crate/stash mesh inside the lootable part by
  label (or opts.Mesh); NeuralNet terminal body gets the Terminal shell; the Front's hill marker is a light column.
  Worn gear (`tools/models/worn.py` -> `Assets.Worn`, `src/common/WornGear.lua`): 18 pieces welded to Head/UpperTorso/
  both UpperLegs/LeftLowerArm; Endeavor applies Armor+Cyber in Stats.Apply, the Front applies vest+helmet in pushWeapon.
  Front soldier poses (war client): two-handed rifle hold on every character, kick on "Shot", left hand to the mag while
  the State snapshot says Reloading.
  Faction bases (`tools/models/base.py` -> `Assets.Base`): hollow bunker facing the grid, flag recoloured per faction,
  locker terminal with a recruit-app prompt (`Battlefield.Lockers`, prompt added in Soldiers.Init).
  Compound shells (`tools/models/compound.py` -> `Assets.Compound`): `ModelAssets.Shell(id, part, pitch)` tiles panel
  models along a wall part and hides it; used for hideout walls + gate frame and the raid arena walls/pillars/gate.
  Procedural animation (client, Motor6D C0 tweens under the Animator): windup/slash on "Swing" and NPC "Windup"
  (fired by NPCs.telegraph), flinch on Hit/GuardBreak, guard jolt on Parry/Block, block pose from the Blocking
  attribute (own and other players). Animation assets CAN be uploaded through Open Cloud (KeyframeSequence .rbxmx, assetType
  Animation; see tools/anims) — an earlier note here said otherwise and was wrong.
  Still placeholder: nothing major; everything below is polish and balance.
  Known limit: MeshPart CollisionFidelity can't be set from scripts, so collapsed stumps may collide as hulls.
- Ported from `origin/claude/combat-feel` (the user's other session's branch; 69 commits, its own world and systems;
  owner chose cherry-picking into this branch): attack input queue (`enqueue` in Combat, Config.Combat.InputQueue),
  impact feel (client `impact()`: sparks/ring/shards/ghost + trauma camera shake + FOV hitstop, tuning in
  Config.Impacts), combat stance (client `aimOn`/`aimActive`/`applyAim`, Config.Aim: faces camera yaw on Heartbeat,
  shoulder offset per weapon kind, LockCenter unless a MENUS panel is open or LeftAlt held), HUD v2 (Config.Hud:
  bottom-centre composite bars + health bar, hotbar under it, `floatWord` words/taken numbers, reticle with hit
  marker, damage vignette, nameplates for players and NPC-tagged models; "Hit" fx now carries the amount), enemy group
  behaviour (NPCs: `claimSwing`/`holdSpot` turn-taking ring, `newNavigator` PathfindingService follower with stuck-jump,
  leash home; Config.City.AI), momentum (Config.Momentum: side-dodge i-frames, launcher `holdForLauncher`/`launch`/`pop`
  in Combat on NPC-tagged non-player bodies, Juggled attribute, Enemy Step in Dodge, NPC strike lost when stunned
  mid-telegraph unless Hyperarmor). Its tree is exported to the scratchpad `cf/` for reading; its owner checklist is
  `production/qa/playtest-checklist-2026-10-25.md` there. Next ports: Aim stance, HUD v2 + nameplates, enemy turns +
  pathfinding, launcher/juggle, full-body cybernetics, Autonet, cycle/clues/computer, contacts/raids, Verdant Reach
  (all ported; the port list is done).
- Full-body cybernetics (ported from combat-feel): `src/shared/Cybernetics.lua` (8 slots Eyes/Ears/Nose/Core/LeftArm/
  RightArm/LeftLeg/RightLeg, 13 pieces, Fits/SlotsFor/Fitted/Renamed), Gear derives JumpMult/Hearing/Scent/Track/Lift/
  Conversion with paired-copy counting (`Gear.CyberSlot`, EquipGear(player,id,slot), Validate drops extra copies) and
  pushes player attrs Hearing/Scent/Track/Machine + character attrs Cyber_<slot>; rips only through `src/server/
  Autonet.lua` (Remote "Autonet" In/Out, tables registered by the hideout module `Autonet` and the arena; Config.Cyber);
  Inventory.Equip refuses cybernetics; PlayerData.Load migrates Optic->Eyes, Arm->RightArm; Stats sets JumpHeight;
  WornGear no longer draws cyber (client implants do: `implantDraw` shells/bits/icon-model fit, Config.Implants);
  client senses (hearing pips, scent markers; Loot parts carry the "Scent" tag), machine voice via TextChatService
  (`src/shared/Voice.lua`, Config.Voice). The 13 Studio-generated implant meshes from combat-feel are rebuilt at startup by
  `src/server/ImplantLibrary.lua` (AssetService:CreateMeshPartAsync, verified live) into ReplicatedStorage.Implants;
  the client fits limb segments by part name (UpperArm/Forearm/Hand, Thigh/Shin/Foot) and hides the flesh.
- Grid inventory (`src/server/Inventory.lua`, shapes in `Items.Shape`/`Items.Footprint`, `Config.Inventory`): profile.Grid.Items
  = { Id, X, Y, Rot, Count } is the truth, profile.Inventory the count cache (recount after every change). Add/Remove/
  AddAll keep their names; Add drops overflow through `Inventory.Overflow` (set by Loot) unless keepLeftover; placement
  tops up stacks, then first-free with rotation, then a full repack (`layout`). Packs (Type "Pack", Grid, Carry) set the
  grid via profile.Pack; EquipItem wears one, Unequip "Pack" takes it off (relayout, spill). Overweight -> Gear derived
  `Overweight` (stamina) + Stats walk speed + "Overweight" attribute. Remotes MoveItem(index,x,y,rot), DropItem(index,
  count?). Client: drag/drop grid in the Tab panel (`drawGrid`, R rotates). Hideout `Shelves` is a leveled module
  (h.Modules.Shelves = level, +RowsPerLevel rows). The vault is a box too: `Hideouts.VaultBox(h)` (h.VaultGrid.Items,
  size = Tier.VaultGrid + shelving rows); VaultPut/VaultTake go through `Inventory.PlaceIn/RemoveFrom`, VaultMove through
  `Inventory.MoveIn`; h.Vault stays the count cache. Client drags between the pack grid and the vault grid (`drawGridInto`).
- Pack upgrades: UpgradeCost.Pack; bench upgrade allows data.Pack == id; GridSize adds Upgrades[pack] rows, Carry adds
  CarryPerPackLevel per level (Items.Carry mirrors it). Remote "SortItems" -> Inventory.Sort (relayout).
- Loot containers: every Loot.Spawn part is a grid container (`containers[key]`, key on the part attribute ContainerKey);
  the prompt opens it on the looter's client (World "Container"), `Loot.Take(player, key, index|0)` moves stacks into the
  pack within 14 studs, `Loot.Contents(part)` reads what is left; the part is destroyed when empty. Searching: per-looter `Seen`/`Searching`
  (weak tables), reveal loop paced by Config.Inventory.SearchBase/PerCell, stops beyond SearchReach; snapshots mask
  unrevealed items as Hidden; `Loot.RevealAll(part, player)` for tests. Client: container
  panel beside the pack, drag/double-click/Take all. Remote "ContainerTake".
- Grid UX (client): `tooltip` on MouseEnter via `describe(item)`; drop preview tints cells through `gridCells[gridF]`
  (`preview`/`wouldFit`), cleared on drop, rotate and release.
- Inventory icons: `tools/models/icons.py` -> `Assets.Icons` + `Assets.IconFor(itemId)` (falls back to weapon/worn models);
  `src/server/IconLibrary.lua` clones them into ReplicatedStorage.Icons at startup; the client's `itemIcon` renders a
  ViewportFrame per grid block with 1/2/3 copies by stack size, label fallback until icons arrive.
- `src/server/DevTools.lua` + the client's F2 panel (Config.Dev.Enabled only): teleport to landmarks/districts/sites,
  spawn hostiles, fire events, heal, materials, open world, die. Remote "Dev".
- `src/server/Population.lua`: standing hostile packs per district Danger (Config.City.Population: cap 36, respawn 150s,
  wander via the NPC Investigate attribute); on top of events, raids and hideout defenders.
- `src/server/Landmarks.lua`: persistent markers (terminals, raid gate, armory) sent on world open and respawn.
- World markers: World "Marker"(key, position, label, seconds, color) / "MarkerClear"(key) -> client beacon with live
  distance (Endeavor client `setMarker`); the director marks drops, Wardens and salvage. Front client has a kill feed.
- Director events (`src/server/Events.lua`): supply drop, raider ambush, blackout (client dims Lighting), Warden
  patrol, salvage cache (Destruction.SpawnProp cluster), dead drop at a hideout site. Quests: 13 defs, kinds collect/
  kill/craft/explore/raid/break/feat/deploy (feats come from Combat.Used, breaks from Destruction.Broken).
- All balance numbers are first guesses pending the user's playtest checklist.

- Frontier (the world north of the wall; user directives 2026-10-31: winding route, 4 quadrants, then "procedural
  generation of prebuilt chunks, the Reach need not be central"): `src/shared/Frontier.lua` = `Frontier.Generate(seed)`
  rolls a layout `Frontier.L`: a 9x8 grid of 200-stud cells (row 1 Scarp, border Peaks, interior valley chunk types
  Forest/Glade/Boulders/Ruin/Marsh/Crater/Meadow + the 7 site chunks + the Reach cell in rows 4-6 cols 3-7), rolled
  switchback hairpins, a weighted random walk for the trail (6+ cells, checkpoints every 3rd point from TRAIL_STOPS),
  the Reach gate facing the trail (`Reach.GateAngle`); `Frontier.Height(x,z)` is the ground (seeded noise, border
  peaks, scarp, chunk modifiers, flattening for road/Reach/sites), `RegionAt`, `InMarket`, `Site`, `CellAt`.
  Config.Frontier.Seed = 0 -> random per server (folder attribute `Seed`; the mock's Random honours seeds).
  `src/server/Frontier.lua` writes smooth terrain in 128-stud chunks (`Terrain:WriteVoxels`, 4-stud voxels, air under the
  city plateau, occupancy filled 2 studs low because the live surface renders a half voxel high), builds roads (ribbon
  slabs on the height function), one `CHUNKS[type](cell)` builder per cell, the Reach, the sites, the checkpoints,
  spawns guards at world open (own cap Config.Frontier.Cap, respawn), refills containers, and runs a 1 Hz watch: region
  banners (kind "District"), `Safe` player attribute inside the market (Combat.applyDamage refuses both ways), route
  progress (profile.Frontier.Route, marker "Route"), site discovery (profile.Frontier.Found, markers "Site_<key>"),
  trader (Remote "Buy", World "Market"/"MarketClose", paid from profile.War.Credits). profile.Frontier survives
  permadeath (PlayerData.wipe keeps it). Items.LootTables.Relic; quest "northbound". Map: `tools/smoke/dumpworld.lua`
  emits a heightmap + labels, `map.py world.json out.png world` draws city + frontier (`docs/maps/world_map_seed*.png`;
  set Config.Frontier.Seed to draw a given roll). Live probe pattern: scratch `probe_frontier.lua` (City.Init +
  Frontier.Init + Populate, raycast heights vs Frontier.Height).
  Frontier kit (`tools/models/frontier.py` -> `Assets.Frontier`: Pines/Broad/Dead/Rocks/Tent/Dome/Tower, materials
  Bark/DeadBark/Needle/Leaf/LeafDark/Stone/StoneDark/Canvas/Frame/DomeGlass/SolarGlass): `kit()` in server/Frontier.lua
  spawns + `Model:ScaleTo`s them with part fallbacks; live v57: 574 trees, 256 rocks, 8 tents, 9 domes, 6 towers, 8.3s build.
  Encounters (shared ENCOUNTERS list, `cell.Encounter` rolled per non-site valley cell): Ambush (springs within
  Config.Frontier.AmbushRadius, rests AmbushRest, NoRespawn), Patrol (`Patrol` loop opts in spawnGuard), Nest (stash),
  Bounty (named Brute, Relic hoard on death). Standing ones wake within WakeRadius and stand down after SleepSeconds
  with nobody near; capped by EncounterCap separately from the post Cap (bodies carry the `Encounter` attribute).
  `Frontier.Encounters()` for tests.

- Hideout computer (ported from combat-feel Terminal/Contacts/Rivals, adapted): `src/shared/Terminal.lua` (Contacts
  Broker/Fixer/Dealer -> apps RAIDS/HOUSE/MARKET, House lots, Market stock, Rewards), `src/server/Terminal.lua`
  (`BuildBoard()` after Frontier.Init: Clear_<site> per site, Bounty_<name> per bounty cell, Raid; State/Push via World
  "Terminal"/"TerminalClose"; Remote "Terminal"(Accept/Abandon/Order/Buy/Close); progress from NPCs.Killed via guard
  attributes `Site`/`Bounty` and Raids.Completed; `Intel(player)` on a dead Rival), `src/server/Contacts.lua` (raider-rig
  bodies, `Contact` attribute refused by Combat, Broker in the market, Fixer under the Crossroads span, Dealer on the
  overlook deck), hideout module `Computer` (Terminal shell + prompt -> Terminal.Open, members only), NPCs.Types.Rival +
  Items.LootTables.Rival + Assets.Rigs.Rival, rival crews spawned in Frontier.Populate (Config.Frontier.RivalCrews/
  RivalCrewSize/RivalLeg, `Crew` attribute, Encounter-capped patrol between 3 sites). profile.Knowledge survives wipe.
  Client: terminalPanel in MENUS.

- The cycle (ported from combat-feel Cycle/Clues): `src/server/Cycle.lua` owns the dematerialization clock (period
  Config.Destruction.CycleSeconds / Dev.CycleSeconds, warning CycleWarning, Config.Cycle.FlickerSeconds/WhiteoutSeconds;
  World "DematerializeWarning"/"Flicker"/"Dematerialize"); `Cycle.Run()` = Destruction.Reset + clear loose Lootables by
  Label + `Frontier.StandDownAll()` + `Contacts.Place(rng)` (3 spots each, `Spot` attr) + contact lines (workspace attr
  `CycleLine_<id>`, used by Terminal.Meet) + `CluesServer.Draw(index, rng)`; first draw at world open; `Cycle.Trigger()`
  (Dev action "Cycle"). `src/shared/Clues.lua` = Lines + 8 Fragments (Where/Rule/Anomaly/Text), `src/server/CluesServer.lua`
  places pickup + anomaly parts (folder workspace.Clues, tag "Anomaly", "Scent"), `Take` -> profile.Knowledge.Fragments
  [id] = order (ARCHIVE in Terminal.State), World "Clues"(visible ids)/"Fragment"(id,name,text). Client: anomaly flicker
  loop, LocalTransparencyModifier hides unreadable fragments, Flicker/white-out FX, fragment card, ARCHIVE rows.
  Destruction no longer runs its own cycle loop.

- The test arena (Arena.lua: the Pit, armory, mannequins, dummies) is built at `Config.Dev.ArenaOrigin` (3000, 0, 0),
  off the map, on its own slab; its pads are tagged ArenaSpawn, not CitySpawn. The city's centre is `City.buildCrossroads`
  ("The Crossroads", Medium: `City.Crossroads`, `City.DistrictAt` returns it within 110 studs; Population adds a pack).

## Open items
- The arrival (2026-11-10) awaits Andy's in-game look: cutscene timing and poses, cloak fit, seat height on the
  bench, guard sight and hearing balance (Config.Stealth), takedown alignment, the look of the new UI.
- Megacity (v78) awaits Andy's walk-through: look, frame rate across the ring, sludge damage and pocket healing.
  Ideas not built yet: a respirator item or Nose cybernetic that cuts sludge damage; an elevated rail line; station
  entrances to the train intro's subway; StreamingEnabled (still off; the map is ~3400 x 4000 studs now).
- Awaiting the user's in-game look at v75/v76: the Conduit body v2, the 24 keyframed animations, the guard, reactions,
  launches (animation playback can't be verified from the Luau execution API: it does not run the simulation).
- Geometric blocking (2026-11-10, Endeavor v76) awaits Andy's in-game feel: frontal and side blows should stop on the guard,
  blows from behind and a second attacker's should land. Tuning knobs: Config.Combat.Guard*, Swings.Guard*.
- Publishing returns 409 "server busy" while the owner has the place open in Studio: ask them to close it.
- The owner's interactive checklist artifact: https://claude.ai/artifact/XEZw7en3WtuKyYqoQryQvz (ticks in its db
  collection "ticks"); it predates the 2026-11-04 rounds. docs/TESTING.md is the full list.
- `.claude/skills/fable-prompt` builds and audits Fable 5.2 prompts for this kind of project.
- The playtest checklist is `docs/TESTING.md`: add a line for every feature that lands; the user ticks it.
- Front: real 20-player frame-rate test (the open world adds ~1,600 props and terrain); vehicles are intentionally absent.
- Front open world (2026-11-10) awaits Andy's walk-through: docs/TESTING.md "Front open world".
- Front first link (stasis tank, barracks, wireframe simulation; Front v24, 2026-11-10; real-server check 0 warnings) awaits Andy's play-through: docs/TESTING.md
  "Front: the first link". Next: the drop panel in the barracks (the blast door) for later deployments.
- Experience internal name is still "Conduit" (cosmetic; rename in Configurations → Basic Settings).
