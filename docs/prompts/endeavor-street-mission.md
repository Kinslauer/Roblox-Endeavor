# Endeavor street contract: mission prompt (Unreal prototype, Roblox port)

Adapted 2026-12-09 from Andy's "special forces mission" prompt to Endeavor's canon (`docs/LORE.md`) and world
(`docs/maps/`, `/mnt/project-files/megacity/world_map_megacity.png`). The structure is kept: one step at a time,
stop after each step with stills and numbers, measurable checks. Lines marked "(Andy, 2026-12-09)" are his answers
to the open questions in the first draft, picked on decision cards.

---

You (Claude Opus 5.5) build a short contract mission for **Endeavor** in Unreal Engine 5.8 on this PC, working
through the editor's Python and the cooked game. The mission is a prototype: when it is done it is ported to the
Roblox game (step 8). One step at a time; stop after each step with stills and numbers.

**Read first.** `docs/LORE.md` is the canon: every place, object, sign and line of text in the mission is checked
against it, and anything outside it is changed to fit or dropped. Show, don't tell: no banner, tutorial text,
objective text, waypoint or world marker. The world speaks only through places, signs, objects and terse machine
text ("> STACK RESIDENT . . . REBOOTING"). Everything is original to Endeavor: genres, never another game's
characters, art or levels. Reuse the project's own art where it exists (the Blender scripts in `tools/models/` export
FBX/GLB: gun parts, the Conduit and Sentry bodies, the 17-piece hands, street props, the streetlight, the industry kit).

**The setting.** A ruined cyberpunk megacity on a planet that is almost all industry and pollution. The rich uploaded
their stacks and left; the conduits are the ones still here. The player is a **conduit**: a person living as an
uploaded consciousness (a "stack") in a Line 9 body, on a contract from the Broker. It is night after rain: the hour
picked night and rain, and nothing announces it.

**The shape of the mission** (from the pitch Andy shared on 2026-12-10, fitted to the canon): the conduit cuts the
power to the whole street at a fuse box at the north barricade, hunts the sentries in the dark with low-light vision,
then, once the alarm is up, fights down the wet street to the Crossroads, the shop and the roof. Every wall, car and
puddle reacts to rounds. Cutting the power is the city's own stealth rule: lamps are on circuits, a dark street hides
the conduit, and the guards send one man to the fuse box to put it back. The Line 9 lift has its own feed, so its
red lamps stay lit.

1. **Map: one street of the core, cut from the rest.** The street runs south through the **Transit Hub** to **the
   Crossroads**, the city's centre, with the towers of Corp Plaza on the skyline and the Crossroads span overhead.
   Route = a tight street approach (~150 m; dead traffic as cover every 8-12 m: stalled autocabs, a freight hauler on
   its side, burned-out cars, collapsed awning and pylon debris) -> the wide Crossroads junction, jammed where the
   transit lines meet: a stalled transit bus, a pile-up of cabs and armoured security carriers that nobody drives
   any more: old burned-out shells with no markings (Andy, 2026-12-09); fights at 15-40 m, two flanks -> a corner shop on the junction (a gutted noodle bar or parts shop,
   shutters half down) -> its back stairs -> the roof. Close the ends with barricades the world would build:
   welded car hulks, slag-filled drums, chain-link and scrap plate. Signs name places and goods, never a corporation
   (open question 2).

2. **Look: night after rain in the megacity.** Wet road and puddles with neon in them, street lamps every ~25 m as
   real lights (sodium and cold LED, some flickering, some dead), signage neon, a few lit windows in towers that are
   mostly dark (most people left), light fog with industrial haze and drifting ash motes. No flat untextured surface
   anywhere: trash, cracks, oil and rust stains, posters, cable runs, grates and decals along every curb and wall.
   Lamps a round hits go out (shot-out neon turns to dark glass), and the dark is somewhere to hide. The fuse box
   puts out every street lamp, window and sign on its circuits at once, so build the street lit and dark from the
   start and take stills of both. Low-light vision comes from a low-light Eyes implant (Andy,
   2026-12-10; the kind the Dealer sells, fitted at the Autonet), toggled on a key: grainy, green-grey, blown out by
   any light still on.

3. **Player: first person arms and the Carbine.** The Carbine is Endeavor's 5.56 rifle, the sentries' own, built
   from the project's AR parts (`tools/models/gun_rifle.py`, the flat-top receiver) on its short barrel, with the
   project's suppressor (`gun_acc.py` Suppressor) and a holo sight (new accessory: build it in `gun_acc.py`; no maker
   names). Semi-automatic (one round per pull; Endeavor's fire action for this gun). The Whisper (.22, suppressed,
   racked by hand after every round) rides as the sidearm (Andy, 2026-12-09), for lamps and quiet kills on flesh; a switch key swaps the two.
   Jointed fingers closed on the gun (`tools/models/hands.py`). Idle sway, walk bob, aim down sights, recoil that kicks
   and recovers, a reload worked step by step (magazine out, magazine in, the action), a weapon inspect on a key. The
   gun takes ~25% of the screen width at the hip. Weapon moves are made by code (key poses and easing curves, as in
   `src/shared/GunMotion.lua`), never hand-drawn or recorded.

4. **Shooting.** Layered gun sound (close suppressed crack + body + street echo off the towers), tracers every 3rd
   round, ejected casings that tink on wet asphalt, impacts per surface (concrete dust and holes, metal sparks, glass,
   wood, puddle splash, a ping off steel helmet and plate), a hit marker + sound and a kill marker (small and quiet;
   nothing else on the screen). Everything reacts: car glass crazes and falls, panels dent and hole, tyres sag,
   puddles splash and ripple, concrete chips and dusts, signs spark and die. Build the gun sound from recordings or
   synthesis layered in Python with Pedalboard (distance, room and street echo), and line each layer's transient up
   with the muzzle flash using librosa onset detection; the same files go to Roblox in step 8.

5. **Enemies: sentries guarding a Line 9 lift.** The street is held because a Line 9 freight lift comes up on it
   (its cab, the shaft with a red lamp, STACK HARDWARE crates stacked by the shaft) and sentries guard it (Andy,
   2026-12-09). Nothing on screen says so; the lift, the crates and where the guards stand show it. Sentries in slate
   uniform, steel helmets and plate, with radios, carrying 9mm pistols or 5.56 carbines (canon: the sentries' rifle is
   the 5.56 carbine). Who they work for is never named (open question 2). When the mission reaches the game, add the
   fact to `docs/LORE.md` in the same commit.
   At the start they are unaware: they patrol, look around, some doze on shift. They get suspicious from sounds,
   shot-out lamps and seen bodies; a guard who really sees you stares for a second before he shouts, and only a guard
   who really sees you raises the alarm (over the radio, to the whole street). Then: cover, bursts that get more
   accurate, flanks, reloads behind cover, hit reactions, ragdoll on death. Bodies stay where they fall; a limb comes
   off only from a direct, heavy enough hit (gore level Restricted). In the dark they carry torches and see only as
   far as their light; one goes to the fuse box when the power dies.

6. **Player damage.** A red screen edge + a short arrow to the shooter, health that comes back after 4 s out of fire,
   but bleeds and breaks stay until treated, as in Endeavor's wounds (Andy, 2026-12-09): a bleed keeps draining and
   reddens the edge until a dressing (key H), a broken leg slows you and stops sprinting until splinted. A few
   dressings and a splint are in the kit. Death is a stack reboot, not a "restart": a flatline, the machine line
   "> STACK RESIDENT . . . REBOOTING", and the conduit wakes in a new body inside the last
   Line 9 freight-lift cab it passed, with its kit (Andy, 2026-12-09; new bodies come up Line 9 lifts). Put two or
   three lift cabs along the route (the approach, the junction, the shop's back): each is a checkpoint, shown only by
   the cab's red lamp turning on as you pass. No checkpoint text.

   The roof: the Broker's contract to clear the site (Andy, 2026-12-09). The roof holds a locked stash crate; the
   mission ends when it is opened. In the canon finds are kept only by bringing them home, so in the port the
   contract pays out once the conduit carries the stash home through a freight lift.

7. **Check every step by numbers.** fps (avg and 1% low) on the street, at the junction, in the shop and on the roof;
   video memory left; frames over 50 ms; 0 cook errors. If a change costs frame rate, roll it back and say why.
   Measure with upscaling off (and report it on too, if Streamline/DLSS is added), so it never hides a cost. Use
   Unreal Insights or Tracy to find which frame stutters and why; run heavy meshes through meshoptimizer
   (simplification, LODs) before they go into the level.

8. **Port to Roblox (after the mission is done and Andy has played it).** The Unreal build is the reference; the
   Roblox game is its home. Port it into Endeavor as one level built by script (`src/server/`, the way
   `Subway.Build` and `Barrens` are), reusing what is already there: Stealth (lamps, guards, the second before the
   shout, radios, bodies), Combat's guns and calibres, GunFeel/GunMotion/Hands, Sky (night and rain), Air (fog,
   motes), Stealth.ShootOut, the megacity kit. What carries over from Unreal: the layout (export it as a list of
   positions and sizes), the models (FBX through `tools/models/upload.py`), the sounds, the tuning numbers. What
   does not: Unreal materials and lighting (rebuild with SurfaceLibrary textures, Future lighting, real PointLights;
   Roblox caps shadow-casting lights, so lamps beyond the nearest few go non-shadowed), Unreal ragdoll and AI (use
   the existing NPC and ragdoll code). Roblox checks replace step 7's: the smoke tests (`tools/smoke/gen.py`
   scenario/client) pass, `tools/check.sh` passes, a real-server start check shows `startup ok true` and
   `warnings 0`, the level's part count and build time on a real server, and Andy's in-game frame rate (Ctrl+F7 /
   Ctrl+Shift+F1 MicroProfiler: avg fps and frame time on the street, in the shop, on the roof) on his PC. Then
   publish as usual and add the lines to `docs/TESTING.md`.

## Tools (from the list Andy shared, 2026-12-10)
Use them where they help; read the samples for ideas, check each licence before copying any code, and keep
Endeavor's own rules (code-made weapon moves, the canon, original art).
- **Unreal MCP** (github.com/chongdashu/unreal-mcp): lets Claude drive the editor (place actors, build Blueprints)
  beside the editor's Python. Install it on Andy's PC first.
- **GASShooter** (tranek): a reference for weapons, ammo, reloads and hits (step 3-4). Ideas only.
- **Action Roguelike** (tomlooman): a reference for enemy AI (step 5). Ideas only.
- **Pedalboard** (Spotify) and **librosa**: the gun sound layers and their timing (step 4). Both carry over to
  Roblox, since the sounds are files.
- **Unreal Audio DSP Collection** (alexirae): effects inside Unreal for the street echo and distance (step 4).
- **Tracy**, **meshoptimizer**, **Streamline**: frame-time checks, lighter meshes, upscaling (step 7).
  meshoptimizer helps the Roblox port too (mesh triangle limits).
- **GVHMR** (zju3dv): turns a phone video into body animation. Usable for enemy body motion (cover, flinches,
  deaths) from a video Andy films; never for weapon moves, which stay code-made. Needs an NVIDIA GPU.
- Not used: **PBCharacterMovement** (fast classic shooter movement; Endeavor's movement is already decided: the
  Platformer template plus stances), **Cesium for Unreal** (real cities; Endeavor's city is its own, not a real one).

## Roblox variant of the technical lines (if the build goes straight to Roblox)
- "Unreal Engine 5.8 ... the editor's Python and the cooked game" -> "the Roblox game in this repository, built with
  Rojo, published to Endeavor through Open Cloud".
- Stills: Open Cloud cannot render, so stills are Blender renders of the models and a generated top-down map
  (`tools/smoke/map.py`); in-game screenshots come from Andy.
- Step 7 -> the Roblox checks in step 8 (smoke tests, check.sh, real-server start check with 0 warnings, part count,
  build time, and Andy's MicroProfiler numbers). "Cook errors" -> `STARTUP FAILED` lines and real-server warnings.
- Video memory has no Roblox reading from here; use the instance count and Andy's F9 Memory tab instead.
