# Endeavor: handoff to Duet

Written 2026-12-11 for Duet (Claude Duet, a Claude coding agent with access to this repository), who takes over
building some of Endeavor's assets and mechanics. Until now Claude built
everything (code, models, animations, sounds, uploads, publishing). This page is the starting point. The long,
detailed record is `CLAUDE.md` at the repository root: read it next, because it holds every rule and every system's
internals. Where this page and `CLAUDE.md` differ, `CLAUDE.md` wins, because sessions update it every round.

## 1. Read these first, in this order

1. This page.
2. `CLAUDE.md` (the project's memory: layout, tools, owner decisions, approvals, state, every system).
3. `docs/LORE.md` (the canon: every new thing with a story reason is checked against it).
4. `docs/TESTING.md` (Andy's playtest checklist: each feature has a block of lines for Andy to tick).
5. `docs/DESIGN.md` (the long design), `README.md` (features and controls), `docs/Reference-Picks-Plan.md` (the
   7 rounds of reference-game features, all built).
6. `tools/models/README.md`, `tools/sounds/README.md`, `tools/smoke/README.md` for the pipelines.

## 2. The owner and how to work with him

- The owner is Andy (Roblox: Kinslauer). He is a player, not a programmer. He gives short directions, often in the
  middle of a round, then comes back later and tests in Roblox Studio ("File, Open from Roblox", so DataStores
  work) or in the Roblox app.
- **Ask before building.** Andy (2026-12-10): "Please ask as many questions as you need before any building." Put
  each question as a choice with a recommended option, one question at a time. His latest answer wins, and he may
  change an answer later.
- When you report, say what to try in the game: the key, the place, what should happen. Do not name functions.
  End a round with the version number and the `docs/TESTING.md` lines to tick.
- Andy cannot read logs easily. When a bug needs logs, ask for a screenshot of the F9 console (Server or Client tab).
- Every decision Andy makes goes into `CLAUDE.md` ("Decisions the user made") with his words and the date.

## 3. The game

One Roblox experience (universe 10773835758) with two places.

**Endeavor** (start place 120490278050491, built from `default.project.json`). A permadeath, always-on PvP open
world in a ruined cyberpunk megacity. Players are *conduits*: people living as an uploaded consciousness (*stack*)
in a body. Death reboots the stack into a new body if it was uploaded at the hideout computer; otherwise nothing
survives. Systems: Mordhau-style traced melee (the blade hurts only along its real path), posture, parry, feint,
Black Flash timing (tap E before impact), cybernetics, skills unlocked by stats and gear tags (no classes), stealth
levels (light and noise, takedowns, guards with radios), guns with real calibres, plate and jams, wounds per body
part, hideouts that outlive death and can be raided, a destructible city that rematerialises every hour (*the
hour*), a procedural valley north of the wall with the hidden settlement Verdant Reach, the train intro (Line 9) and
the lift street mission.

**Front** (place 81481823786216, built from `war.project.json`). A Cold War war world. Factions Union and Pact, a
moving hill that awards tickets, ever-tipping ticket scales, no rounds. A conduit taps in at a Neural Net terminal in
Endeavor, is teleported to the Front and links into a clone *recruit*. Recruits die for good and drop their gear
damaged. Simulated firearms built from components, first-person handling with code-made gun animation and fingers,
digging in (foxholes and low sandbags only), artillery.

Both places share one save: ProfileStore on DataStore `ConduitCharacter_v2`.

## 4. Decisions that must not be reopened

Full list with dates in `CLAUDE.md`. The ones most likely to matter for new work:

- **Show, don't tell.** No banner or tutorial text explains a system or the story. Machine text is terse and in the
  world ("> STACK RESIDENT . . . REBOOTING"). The hour shows itself by flicker, colour drain and white-out, with no
  countdown.
- **The canon.** Every addition with a story reason is checked against `docs/LORE.md`. If it contradicts the canon,
  change the addition or drop it. Write new facts into LORE.md in the same commit. Never answer one of its Open
  questions without Andy's word. Signs and posters name trades and places, never a corporation.
- **Original content only.** Take ideas from the genres the game draws on (Cursed Gear, Deepwoken, Mordhau, Metal
  Gear, Tarkov, Splinter Cell, TTK Testing). Never copy a named game's characters, art, levels or code.
  `vendor/combat-system` and the uncopylocked archive are reference only.
- No classes: the weapon is the moveset.
- Gore level is Restricted: limbs come off on direct hits, blood pools, corpses persist.
- The hideout outlives permadeath; raids can strip it; a compound stands only while its owner is online.
- No world markers through walls; a place name shows on entering, at most once per 5 minutes.
- Front: realistic handling, no rounds, recruit permadeath drops everything damaged, conscript bodies are not loot,
  income only while deployed, foxholes and low sandbags only.
- Weapon animation is made by code (`src/shared/GunMotion.lua`), never hand-drawn or recorded.

## 5. Controls

Endeavor: E flicker, F block/parry, Q dodge, X interact, M devour/app, R/Y/V skills, Z feint, G grab/throw, H drop,
Shift sprint, C crouch (hold: prone; while sprinting: dive), Space up a stance, B whistle, Tab inventory, L loadout,
J attributes, O hideout, N recruit app, P first person, K the core implant's active (held: the arm's), 1 swap
weapon, 2 quick dressing, 3 throw a bolt, middle mouse lock-on, U low-light eye. With a gun out: RMB aim, V sights,
R reload, T rack, Q the wall, X close quarters (tap: takedown, throw or search; hold: neck grab or drag).

Front: LMB fire, RMB aim, R the magazine's next step, T the action, B selector, 1/2 switch, G frag, H dressing, Q/E
lean, C crouch/prone/dive, Space up a stance or mantle, Z binoculars, Y check weapon (held: 1-4 change a part), K
artillery, F dig, V sandbags, M app, U unlink.

Do not move a key without asking Andy.

## 6. The code

Rojo 7.5.1 and Luau. One branch, one repository.

- `src/shared` -> ReplicatedStorage.Shared: `Config` (every tunable number), `Weapons`, `Armor`, `Cybernetics`,
  `Skills`, `Items`, `Props`, `Firearms`, `Hideout`, `Remotes`, `Assets` (every uploaded asset id), `GunParts`,
  `GunMotion`, `Fingers`, `Swings`, `Wounds` and more.
- `src/common` -> both places' servers: `Net`, `PlayerData`, `ProfileStore`, `Recruit`, `ModelAssets`, `Rigs`,
  `HeldWeapons`, `WoundService`, `SurfaceLibrary`.
- `src/server` = Endeavor's systems. `src/war/server` = the Front's. `src/client` and `src/war/client` = the two
  clients. `src/character` = the character scripts.
- Every client-to-server remote goes through `Net.On` (rate limit and argument types). Clients send intent only;
  the server decides.
- Each place's `Main.server.lua` wraps startup in pcall and prints `STARTUP FAILED: ...` on an error.
- The Endeavor client's `Main` is at Luau's 200-local limit at top level: put new helpers in tables or `do` blocks.
- Saves: anything that moves value between two profiles calls `PlayerData.Save` on both.

## 7. The asset pipeline

Everything is made by script in this repository, then uploaded to Roblox through Open Cloud and wired in by asset id.

- **Models**: Blender 4.2 headless (`blender -b --python tools/models/<kit>.py`). Objects are named
  `<Part>_<Material>`; the game applies material and colour from the suffix (`Assets.Materials`) and clones a
  SurfaceAppearance from the library for library names. 1 Blender unit = 1 stud (`global_scale=0.01`). A Blender
  point (x, y, z) lands in Roblox at (-x, z, y). Kits pivot at their bounding box's bottom centre. Newer kits use
  `tools/models/kitlib.py`. Characters are one-piece skinned bodies (`figure.py` + `figures.py`) on a fixed
  15-bone skeleton: never move the joints, because grips, two-hand poses and solved animations depend on them.
  Guns are built from parts (`gunparts.py` and the `gun_*.py` platforms) and assembled in game from components.
- **Textures**: `tools/textures/gen.py` makes tileable PBR sets; `scans.py` builds from CC0 scans (Poly Haven,
  ambientCG). No low-frequency noise in height or roughness maps (it reads as blotches).
- **Animations**: keyframes written in code (`tools/anims/anims.py`), checked on stick-figure sheets or on the real
  skin (`tools/anims/preview.py`), uploaded as Animation assets. Load them only through `src/shared/Anims.lua`
  (Roblox refuses to play past 64 loaded tracks on one Animator).
- **Sounds**: synthesized in Python (`tools/sounds/*.py`), uploaded as Audio, listed in `src/shared/Sounds.lua`.
- **Upload**: `tools/models/upload.py`, `tools/sounds/upload.py`, `tools/anims/anims.py --upload`. Put the new id
  into `src/shared/Assets.lua` (or `GunParts.lua` / `Sounds.lua`). Every model has a fallback when it fails to load.
- **Look before you upload**: render stills (`tools/models/render_kit.py`, `preview.py`), and show Andy
  before-and-after stills when a look changes (they go in the project files folder, `realistic-pass/round<N>/`).

## 8. Checks before every push

- `tools/check.sh`: parse, selene lint, luau-lsp type check against a baseline, StyLua report. A new type error
  fails it. Format the files you write with StyLua (not the whole tree).
- Smoke tests, no Roblox needed: `python3 tools/smoke/gen.py tools/smoke/<scenario|war|warclient|stress|client>.lua
  > /tmp/x.lua && luau /tmp/x.lua`. They run the real scripts against a mock of Roblox. Add checks for what you build.
  Known flaky: "exchange: banked at home" and sometimes "loot: emptied into the pack".
- Real-server start check (needs the Open Cloud key, see 9): `python3 tools/realserver/startcheck.py > /tmp/start.lua`
  then `python3 tools/realserver/run_luau.py <placeId> /tmp/start.lua`. Expect `startup ok true` and `warnings 0`.
- Tool paths in the cloud environment are in `CLAUDE.md` ("How to work").

## 9. Branch, publishing and the key

- **Branch**: `claude/roblox-permadeath-openworld-cj3jfk` is the only branch. No pull requests. One commit per
  round. Andy reads and publishes from it.
- **Others push to it too.** Claude sessions keep working on the same branch. Fetch and rebase before you push,
  and **before you publish**: a publish from an old tree puts the live place back to before other rounds (this
  happened on 2026-11-12). Tell Claude's threads which systems you are taking, so two builders do not edit the same
  files in the same hour.
- **Publishing**: `ROBLOX_API_KEY=... ROJO=<rojo> tools/publish.sh [endeavor|front|all]`. Andy allows a publish
  without asking once the smoke tests and the real-server start check pass. Report the new version number.
  Roblox answers 409 "server busy" while Andy has the place open in Studio; retry later.
- **The key**: the Open Cloud key can publish over the live game. It lives only as a network secret on Andy's cloud
  environment "Roblox-Endeavor", where a proxy adds it to every request to apis.roblox.com (scripts pass the
  placeholder `ROBLOX_API_KEY=proxy-injected`). Never write the key into a file, a log or a commit: the repository
  is on GitHub. **How Duet uploads and publishes is Andy's call**: run on that environment, use a key of its own
  that Andy creates, or push only and let a Claude session publish.

## 10. What needs Andy's yes

Needs a yes naming the action ("Yes, publish Endeavor", not only "go"): changing the save store name or wiping saved
profiles, deleting uploaded assets or old place versions, spending Robux, changing experience settings in the
Creator Dashboard, turning `Config.Dev.Enabled` off for a release, answering an Open question in LORE.md, moving a
key binding.

Needs no yes: smoke tests, builds, real-server checks, uploading new models, sounds, animations and icons, commits
and pushes to the branch, publishing a round whose checks pass.

## 11. Where things stand (2026-12-11)

- **Endeavor v170, Front v57.**
- Latest Endeavor rounds: the UI rework (v169 the field kit screen: pack, craft and body tabs, worn slots,
  right-click menu, 3D item pictures, a darker military look; v170 the hideout, recruit app, computer and market as
  tabs of the same screen; the HUD pass is next in that work). Before that: the intro's long hooded cloak (v168),
  the detail pass over every kit in both places (rounds 12-18, v156-v164), six melee feel rounds (weight, sound,
  camera jolt, near misses, enemies that guard and feint, wounds and bloody blades), the lift street mission
  (v130-v151), first person with the gun in view (v133, v137), real lighting and scanned materials (v136-v140).
- Front: the detail pass finished with the farmhouses, halls and bases (v57); guns from components, code-made gun
  animation and fingers (v31-v43); stances and Metal Gear-style handling (v26); the first link (stasis tank,
  barracks, wireframe simulation).
- Almost every recent round is published but **unseen by Andy in the game**. Each waits on its `docs/TESTING.md`
  block. All balance numbers are first guesses.

## 12. Open items

- Andy's in-game look at the recent rounds (the newest `docs/TESTING.md` blocks).
- UI rework: the HUD pass is still to do (Andy picked "keep it minimal").
- Endeavor: sentries do not hold rifles yet; no rifle pose behind a wall; players have no plate zones of their own;
  a lost limb has no look on players; wounds do not survive a rejoin; companions are part-built with no animation;
  NPCs do not pick up guns; chip and shard icons are missing.
- Front: the revolver's cylinder and hammer, a bolt for the Mosin; the tracer starts at the eye, not the muzzle;
  other players still see mitten hands; a 20-player frame-rate test; the drop panel in the barracks.
- Megacity ideas not built: a respirator against sludge, an elevated rail line, station entrances to the subway,
  StreamingEnabled (off; the map is about 3400 x 4000 studs).
- The frame-rate cost of Future lighting with shadows over the whole city is unmeasured.
- The experience's internal name is still "Conduit" (Creator Dashboard; needs Andy).

## 13. A round, start to end

1. Fetch and rebase the branch. Read the `CLAUDE.md` block for the system you touch.
2. Ask Andy the questions the work needs, one choice each, with a recommended option.
3. Build. Check anything with a story reason against `docs/LORE.md`.
4. Run `tools/check.sh` and the smoke tests; add checks for the new work.
5. Add a block to `docs/TESTING.md`; record new decisions and the state in `CLAUDE.md`; new story facts in LORE.md.
6. Commit once, fetch and rebase again, push.
7. Publish (if Andy has set up how), run the real-server start check, and tell Andy the version and what to try.
