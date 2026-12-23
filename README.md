# CONDUIT (working title)

A permadeath, always-on-PvP Roblox game. It plays like a solo game until the world "emerges"
into a shared, ruined cyberpunk megacity full of quests, random events and combat. Conduits are the ones
who could not buy their way out: they upload their consciousness stack through a hideout computer, and every
death is a reboot of that upload (see docs/DESIGN.md, "The stack").
Combat and progression are inspired by Cursed Gear and Deepwoken.

See [docs/DESIGN.md](docs/DESIGN.md) for the design and roadmap.

## Publishing
Both places publish straight to the Endeavor experience (universe 10773835758) through Open Cloud:

    ROBLOX_API_KEY=... tools/publish.sh          # builds and publishes both places (or: endeavor | front)

The key is an Open Cloud API key with Place Management: Write on the experience. Never commit it. Start place
120490278050491 is Endeavor (the city); 81481823786216 is the Front.

## Setup
1. Install [Rojo](https://rojo.space) and the Rojo Studio plugin.
2. `rojo serve` in this folder, then connect from Studio (File > New place first).
3. Press Play. Set `Config.PrologueSeconds` to ~20 while testing the Emergence.
4. Build your city, then tag spawn parts with `CitySpawn` (CollectionService) — until then a
   placeholder slab is generated.

Enable *Game Settings > Security > Enable Studio Access to API Services* to test DataStores.

## Movement
Ported from Roblox's Platformer template: momentum, gravity 160, jump height 8, coyote time, a double jump, a roll
(Q on the ground) that becomes a long jump if you jump out of it, an air dash (Q in the air), and a lean into movement.
The dodge keeps its stamina cost and i-frames on the server.

## Controls (Cursed Gear layout)
`LMB` attack (your weapon's combo) · `RMB` heavy/critical · `F` block (tap just before a hit to parry; with a gun out or the pack open: the flashlight, rebindable on L) · `Q` dodge ·
**`E` flicker** · `Z` feint (cancel a swing's windup) · `R` / `Y` / `V` skill slots 1-3 · `X` interact (loot, armory) ·
`C` crouch (hold: prone; sprinting: dive) · `Space` up a stance · `B` whistle (stealth) · `X` close quarters (tap behind a guard: takedown; tap in front: throw; hold behind: neck grab, then `X` choke or `G` shove; hold over a body: carry) ·
With a gun out: `RMB` aim over the shoulder (an unaware guard up close puts his hands up) · `V` sights · `R` reload · `Q` back to a wall (hold `RMB` at its end to lean out; prone: roll) ·
`Tab` inventory/crafting/equip · `L` loadout · `J` attributes · `M` devour remains · `P` helmetcam (first person, forearms and weapon) · `G` grab debris / hold to charge a throw · `H` drop.
With a gun: `T` also clears a jam (a double feed needs `R`), `R` on a full magazine loads a spare by hand, select a cartridge in the pack and press Load to change the load, `X` on a dropped gun takes it into the hand. `1` swap to the carried second weapon (works mid-combo) · `2` dress the worst wound from the kit's pouches · middle mouse lock on (then attack toward the target: lunge; away: rising cut) · `X` on a knocked-down player: pick up · `F` held on one: finish.
Stealth: `3` throw a bolt (a noise where it lands) · `X` by a locker: hide / step out · `E` with a guard in a neck hold: question him (once).
Builds: `K` fire the core implant's active (Neural Core: Quicken, Overclock Core: Spike) · loadout (`L`) shows the body's batch, grade, implant load, carried pay, chips and the stack slot.
World and money: loadout (`L`) invites nearby conduits to a party (up to 4; no friendly fire) · X on a locked STRONGROOM / S4 STORE door with its key · the WORK ORDERS board below the Sumps starts a party run · X on the generator loads a fuel can · weapons, armour and cybernetics take time at the bench · the computer shows trust, swaps, the exchange (found-in-run items only) and the LINE 9 DROP.
Things you make: `K` tap = the core implant, `K` held = the arm (Breaker Arm: one blow four times as hard, then the arm is spent; Cable Arm: drag a body to you or pull yourself to a wall) · Use a Neural Shackle by a beaten enemy (needs the Holding frame; Release / Front on the computer) · feed a stray dog in a green pocket, or Use a Cyberdog Frame / Drone Shell / Cyber Graft · X on the Proxy frame links to the humanoid drone.

## Flickering cursed energy (Black Flash)
Tap `E` just *before* your swing connects (within ~0.28s). A well-timed flick boosts that hit (x1.25) and starts a chain;
the next flicked hit is x1.6; the **third consecutive flicked hit is a Black Flash**: x2.5 damage, guard-breaking, long
stun, charge refund, and you enter **the Zone** for 8s (wider window, Flash needs one fewer link). Each flick costs
Charge (built by landing hits). Mis-timed flicks just waste charge; taking a hit, being dodged or parried breaks the chain.
Blocking is not enough against a Flash - parry or dodge it. Everything is tunable in `Config.Flicker`.

## The arrival (train intro and the stealth station)
A new conduit rides a train into a dead station (`src/client/Intro.lua`: title, the cloaked rider, cloak thrown off,
pistol drawn and racked, the camera round to the shoulder and into first person). From there it is a stealth level
(`src/server/Subway.lua` builds it per player, off the map; `src/server/Stealth.lua` runs the rules): get down through
the ticket hall, the service tunnel and the lower hall to the control room without the seven guards noticing, take the
locker's gear, copy the manifest from the console, leave by the lift. Nothing is explained on screen.
- **Light**: your exposure (0..1) comes from the lamps that reach you; a guard's sight range scales with it. Lamps can be
  shot out with the Whisper (suppressed pistol) and the ticket hall's fuse box cuts its circuit.
- **Noise**: sprinting, walking, shots, breaking glass and `B` (whistle) are heard within a radius; `C` crouch is silent.
- **Guards**: Patrol → Suspicious → Search → Alert, shown by a diamond over each guard and wedges at the screen centre.
- **Takedowns** (`X`): from behind (Rear), from above (Drop), and with the room: a fuse box (Panel), the live rail
  (Rail), a drop (Ledge). `src/shared/Stealth.lua` decides which one is on offer for both sides.
`profile.Intro` remembers the ride for the account, so it plays once (F2 → Train intro → Replay plays it again).
Everything is tunable in `Config.Stealth` and `Config.Tutorial`.

## The city, raids and devouring
- **City** (`src/server/City.lua`, map: `docs/maps/conduit_map.png`): four generated districts around the Crossroads (the
  city's heart: ring road, obelisk, a collapsed interchange, caches and a standing pack), with ruined outskirts filling the corners between them - Transit Hub (low danger), Corp Plaza and
  The Sprawl (medium), Blackout Zone (high). Ruined towers with ledges, rubble, neon signage, a pylon per district for
  navigation, refilling loot caches, and a banner when you cross into a district. Replace any district with hand-built
  art later; the generator is only there so the world exists now.
- **The megacity** (`src/shared/Megacity.lua` = layout, sludge, air; `src/server/Megacity.lua` = builders; `src/client/Air.lua`
  = smog per place; map: `docs/maps/world_map_megacity.png`): the core is ringed by seven industrial districts out to
  X ±1700, Z -1700 - The Stacks (refinery), Slag Flats (toxic pools), Pylon Fields (power), The Hab Blocks (arcology on
  stilts), Scrap Sea (junk mountains), The Foundry (furnace halls), The Sumps (sludge canals and islands) - closed by a
  wall of dead megablocks with the skyline going on past it. Toxic sludge burns; three green pockets left from before
  (The Last Garden, The Rootwork, Fernwell) clear the air and slowly heal the unhurt. Industrial shapes come from the
  Blender kit `tools/models/industry.py` (`Assets.Industry`) with part fallbacks.
- **The frontier** (`src/shared/Frontier.lua` = seeded layout + ground height, `src/server/Frontier.lua` = chunk
  builders, maps: `docs/maps/world_map_seed*.png`): the map is four quadrants; the city fills the two southern ones.
  The north is a 9x8 grid of 200-stud prebuilt chunks (forest, glade, boulders, ruin, marsh, crater, meadow, peaks,
  the seven sites, the Reach) dealt by a seed each server, so every server's valley is a different hack-and-slash run
  over the same kit. A winding route of held checkpoints (barricade, sign, pack of rising tier; the next is marked for you, and the crew remembers how far
  you got through permadeath) leads through the city to the North Gate and the **Scarp**: the city limits, an overlook
  above a valley. Switchbacks zigzag down the cliff into a forest **valley** (smooth terrain, trees, a winding trail with
  ambushes) to **Verdant Reach**, a green terrace at the map's centre-north: hedge ring, greenhouse domes, solar towers,
  and a covered market that is a safe zone with a trader who sells for war credits. Around the valley is the **Ridge**:
  a mountain range and forest with encampments, stockpiles and relic sites (Signal Mast, Crashed Dropship, Old Mine)
  whose guarded containers hold gear the city rarely drops, refilling over time. The valley is dressed with a Blender
  kit (`tools/models/frontier.py`): pines, broadleaf trees, dead trees, rocks, tents, greenhouse domes, solar towers.
  Most valley chunks also roll an encounter: an ambush that springs when you walk in, a patrol that walks a loop, a
  Shocker nest around a stash, or a named bounty Brute with a relic hoard. They wake as you come near and stand down
  when nobody is around.
- **Raids** (`src/server/Raids.lua`): the Blackout Gate opens a 20s join window for up to 6 players, teleports them to
  a sealed arena and runs four waves (Raiders, Shockers, a Brute, then the **Warden** boss with a telegraphed slam and
  lunge). Enemies scale with party size. Clearing it drops a vault (3x supply rolls + a guaranteed implant) and 400 xp,
  then extracts you. Dying inside is still permadeath.
- **Enemies** (`src/server/NPCs.lua`): Raider, Brute (hyperarmor, big knockback), Shocker (arc damage, stuns), Warden.
  They read your swing and keep their distance: some step out of your reach as you wind up, come in on your recovery,
  circle while their attack recovers, wait out your guard, and get cagey when wounded. Brutes and Wardens just walk
  through it.
  Every attack is telegraphed with a red flash (orange = unblockable) so parry/dodge timing is readable.
- **Devour** (`M` on remains): consume a body for xp, full charge and a heal instead of looting it. Takes longer than
  looting and destroys the loot, so it is a choice and a risk.
- **Spawn protection**: 8s of invulnerability after spawning into the open world or extracting from a raid.
- **Net** (`src/server/Net.lua`): every client->server remote is rate-limited and type-checked before any system sees it.

## Inventory (Tab)
A grid, Tarkov-style (`src/server/Inventory.lua`, `Items.Shape`): every item has a footprint, a weight and a stack size;
the grid is your pockets (6x4) or the pack you wear (Satchel 7x5, Rucksack 9x6, Frame Pack 11x7, all craftable). Drag to
move, `R` to rotate while dragging, drop onto a matching stack to merge, drop outside the grid to drop it on the ground.
Looting is a search: a container opens as its own grid to drag from. What does not fit stays in the container or lands at your feet; placing into a fragmented grid repacks it. Carrying more
than the pack's limit slows you to 60% and raises stamina costs. Hideout Shelving (three levels) extends the vault.
`profile.Inventory` stays a plain id→count cache rebuilt from the grid, so crafting, equipping, quests and the vault read
counts as before.

## Cybernetics: the whole body
Eyes, ears, nose, core, both arms and both legs can be ripped out and replaced with metal (`src/shared/Cybernetics.lua`,
thirteen pieces, each slot kind doing something no other does: timing, hearing, scent, the engine, force and lift,
movement). Rips happen only at an Autonet (a hideout module, or the arena's table): a third of your max health up front
and four seconds on the table, a swap twice that. What is in a body shows on it for everyone. Fill all eight slots and
you are 100% metal: your chat comes out flat and capitalised until you rip a piece back out.

## Destruction & salvage
Built from [docs/systems/destruction-and-salvage.md](docs/systems/destruction-and-salvage.md), stories 1-7.
- **Props** (`src/shared/Props.lua`, `src/server/Destruction.lua`): streetlights, signs, crates, barrels, fences, vending
  machines, terminals, car wrecks, slabs and window panes are placed through the city. Each has health and per-type
  resistances; weapon families map to Blunt / Blade / Arc (sledge heavies count as Sledge). Breaking one spawns
  salvage remains (hold `X`) and grabbable chunks. Volatile barrels explode when broken by Arc or Explosive.
- **Grab and throw**: `G` picks up the nearest chunk within 8 studs; hold `G` to charge, release to throw at the camera
  aim. Light chunks are one-handed (pipes and sign plates double as improvised clubs that wear out); Medium chunks stop
  you blocking and slow you; Heavy ones need Strength 15. Throws run through the normal combat path (block, dodge,
  stun, knockback) and a **parry deflects a thrown chunk back at the thrower**. Speed and damage come from the server
  formula, never the client. **Catching:** press `G` as an incoming chunk is about to hit (0.25s window) to take it out of
  the air with no damage - it is yours to throw back. Pressing early costs stamina and leaves you open for 0.5s.
- **Explosions**: one shared `Destruction.Explode` with distance falloff and line-of-sight for people and world.
  **Pipe Grenade** (throwable) and **Breaching Charge** (plants on the nearest breach point) are crafted from salvage.
- **Breach points**: each district has a locked building with a door tier - Weak (blunt/thrown), Standard (sledge
  heavies), Reinforced (explosive only); Corp Plaza also has a Sealed vault that nothing opens yet. Inside: a Vault
  cache with the best loot (implants, charges, gear). Breaching is loud: nearby NPCs come to look.
- **Salvage materials and recipes**: Glass, Sheet Metal, Pipe, Battery, Powder, Sign Plating; Arc Cells (the Arc Pistol
  is now cell-fed), Pipe Grenade, Breaching Charge, Sign Plating (now part of Riot Plate).
- **Dematerialization**: every hour (10 min in Dev) the city warns for 60s, then every broken prop, door and loose
  chunk returns to intact. Doors won't reseal on someone standing in them. Taken salvage stays yours.
- **Budgets**: loose chunks cap at 150 (oldest settled ones go first), settle after 3s at rest, and fade after 3 min;
  client debris caps at 300. `Config.Destruction` holds every knob.

## Gore (Restricted)
`Config.Destruction.GoreLevel = "Restricted"` (`src/server/Gore.lua`): blood spray and pooling on hits, dismemberment on
explosive and heavy kills, and persistent corpses that settle, freeze into cover and stay for 5 minutes (capped at 60 per
server, cleared by dematerialization). `"Moderate"` keeps only a light distant spray. **The content label itself is set
in the Roblox Creator Dashboard questionnaire** (Restricted = age-verified 18+ only, blocked in some regions, cannot be
changed back - see the design doc, section 9); the code only makes the game match it.

## The hideout computer
Build the **Computer** module and log in (X). Three apps, each locked until you meet its contact somewhere in the
world: the **Broker** (RAIDS: contracts on the frontier's sites, the named bounties and the Blackout raid, paid in war
credits and gear, two held at once) in the Verdant Market, the **Fixer** (HOUSE: material lots delivered to your pack)
under the Crossroads span, the **Dealer** (MARKET: the black market for cybernetics and heavy gear) on the Scarp
Overlook. **Rival conduit crews** walk between the sites working the same contracts; a dead rival's intel can put a
contract on your board. What the computer knows survives permadeath.

## The cycle and the clues
Every hour the world dematerializes and comes back exactly as it was: everything broken is restored, everything loose
is gone, the valley's woken encounters vanish, and the draw moves the three contacts between their spots and changes
their lines. **Fragments** of the truth lie at anomalies (a glitching cube, a flickering silhouette, a sign that reads
wrong); reading one files it in the computer's **ARCHIVE**. Some only appear on certain cycles, some only make sense
once you have read others. The conduits suspect the world is a simulation; the cycle is the evidence.

## Hideouts, wear and upgrades
- **Wear**: every conduit weapon, armor piece and implant has a condition (shown in `Tab` and `L`). Landing hits wears
  your weapon; taking hits wears what you wear. Worn gear does less (down to half); at 0% a weapon swings as fists and
  armor protects nothing. Repair costs salvage by kind (weapons: scrap + pipe; armor: sheet metal + cloth; implants:
  wire + batteries). Upgrades (+1/+2/+3) add damage, resist or implant strength and cost more each level.
- **Hideouts** (`src/server/Hideouts.lua`, `src/shared/Hideout.lua`): twelve orange site posts in the city and outskirts;
  claim one for 10 scrap (`X`). `X` at your bench (or `O`) opens the panel. Tiers: Tinkerer's Bench -> Workshop -> Foundry,
  each raising the upgrade cap, vault size and module count. Modules: vault, walls + gate (gate tier rises with your
  workshop), alarm, generator, arc turret, forge (+2 and up), bunks (your crew spawns there), medbay.
- **Crew**: invite other conduits; they use your bench and vault and spawn at your bunks.
- **Raids**: a compound with a vault rolls NPC raids on its own clock, faster at higher tiers and with a bigger crew;
  raiders also work the gate. Any player who breaches the gate can strip the vault - the stolen gear keeps its
  condition and upgrades, so a raid can erase your progress. The hideout outlives permadeath (a crew keeps it) but only
  stands while its owner is on the server; a site taken while you were away is lost.

## The Front (war world)
A second place built from `war.project.json` (`rojo build war.project.json -o build/Front.rbxlx`), sharing the conduit
profile (same ProfileStore save, same universe). Code lives in `src/war/` and `src/common/`.
- **Tapping in**: use a Neural Net terminal in any district plaza (`X`). The uplink sequence plays, then you are
  teleported to the Front controlling a recruit. **Set `Config.War.PlaceId`** after publishing the Front place;
  Studio cannot teleport between places, so test the Front by opening `Front.rbxlx` directly.
- **Recruit app** (`M` at a terminal, `N` anywhere in the city, `M` on the Front): credits, locker, shop (your faction's
  gear only), repair, and the order for your next recruit. A conduit with nothing ordered deploys as a conscript with
  the faction sidearm. Everything on a dead recruit stays on the battlefield for anyone to strip (`X`), with every part
  damaged; repair costs credits.
- **Factions and the scales**: Union vs Pact, assigned on first deployment (balanced). Tickets are global across every
  server (DataStore) and decay, so the scales keep tipping forever; a faction's share sets its conduits' credit income.
- **The hill**: one sector of the 3x3 front is hot. Presence earns tickets every 5s, kills inside earn more, holding the
  majority for 60s captures it (+50) and moves it. It moves anyway after 7 minutes. Sectors it leaves rebuild.
- **Weapons** (`src/shared/Firearms.lua`, `src/war/server/Guns.lua`): AKM, AK-47, AK-74, SKS, Mosin, Makarov (Pact); M16A1, M14,
  M1 Garand, M1A, M4A1, M1911 (Union); Glock 17 and a service revolver (both). The AK, AR and Garand / M14 rifles are put
  together in game from components (`src/shared/GunParts.lua`): receiver, a short / standard / long barrel, a muzzle
  device, scope and foregrip. Each is a mechanism: chamber, magazine, bolt, safety, selector, and five wearing parts (receiver,
  barrel, bolt, magazine, stock). Worn parts jam, spread and kick more. Reloads are worked by hand a step at a time (R: magazine out, R: magazine in, T: the action); a quick
  reload drops a partial mag, a careful one (hold `R`) puts it back in the pouch. Bullets are simulated with velocity, drop, falloff and hit zones (head x2.5,
  limbs x0.6); armor plates absorb damage by condition and penetration.
- **Controls** (Metal Gear handling, first person): `LMB` fire · `RMB` sights · `R` quick reload (hold: keep the
  magazine) · `T` rack / clear jam · `B` selector · `1`/`2` weapon · `C` crouch (hold: prone; at a sprint: dive) ·
  `Space` up a stance / over a ledge · `Z` binoculars (mark) · `Y` check weapon (held: `1`-`4` change the part in that slot) ·
  `G` frag · `H` field dressing · `Q`/`E` lean, peek past cover (prone: roll) · `K` call artillery on your aim point (inside the hill, 2 min cooldown) ·
  `M` recruit app · `F` dig a foxhole (4s, stay still; a hit stops you) · `V` stack a low sandbag section (3 per
  deployment from the shop). Entrenching only works on open ground, away from buildings and other works; digging
  through fallen recruits buries them. Always first person.
- **Destruction**: structures have four stages (Intact -> Damaged -> Ruined -> Rubble) and only explosives damage them;
  shells and grenades carve craters (terrain when present, scorch otherwise). Bodies persist up to the sector cap.
- Test it without Roblox: `python3 tools/smoke/gen.py tools/smoke/war.lua > /tmp/hw.lua && luau /tmp/hw.lua`.

## Art, sound and animation
- **Models are built by script in Blender** (`tools/models/*.py`, see `tools/models/README.md`), previewed with a
  software rasterizer and uploaded as Model assets through Open Cloud. Every id lives in `src/shared/Assets.lua`;
  `src/common/ModelAssets.lua` loads, caches, dresses (materials ride in part names), anchors and places them, and
  everything falls back to generated blocks if an asset is missing. Done: street props with A/B/C wear, building kits
  per district, the four enemy rigs (R15 skeletons built by `src/server/Rigs.lua`), melee weapons and firearms held in
  the right hand (`src/common/HeldWeapons.lua`), hideout modules, walls and gate, the raid arena, the Front's props,
  staged buildings and faction bases.
- **Sounds are synthesized** (`tools/sounds/synth.py`, numpy + ffmpeg, no samples) and uploaded as Audio assets;
  `src/shared/Sounds.lua` holds the ids and `Sounds.Play(name, at)` is the one call the clients make. Ambient loops:
  city hum and wind in Endeavor, wind and distant guns on the Front.
- **Animation is procedural**: the clients tween Motor6D offsets under Roblox's idle/walk animations for swings (windup,
  slash), hostile telegraphs, flinches, guard poses and guard jolts. Animation assets can't be uploaded through Open
  Cloud, so there are none.
- **The director** (`src/server/Events.lua`) throws events at an open world every 1 to 2.5 minutes: supply drops,
  raider ambushes, blackouts (the city goes dark, Shockers come out), Warden patrols, salvage caches and dead drops at
  hideout sites. Quests (`src/server/Quests.lua`) chain forever and now include breaking things, catches, Black Flash
  and tapping in to the Front.
- **Playtest checklist**: `docs/TESTING.md`.

## Test arena
Built 3000 studs east of the city (`Config.Dev.ArenaOrigin`), off the map; F2 "Armory" teleports there.
With `Config.Dev.Enabled = true` (default for now) the prologue is 15s and the world opens into a generated neon arena:
ring with 4 gates, pillars, cover, a center platform and 8 spawn pads. The **Test Armory** outside the south gate has free
weapons / armor / cybernetics / materials, an Instructor (+10 attribute points), Respec, Recharge (also on the center
platform), and three regenerating dummies that show damage numbers. Set `Dev.Enabled = false` for a real release.

## Build model
- **Weapon = moveset.** Each weapon defines its own combo chain, heavy attack, timings and reach (`src/shared/Weapons.lua`).
- **Stats + armor = everything else.** Skills (`src/shared/Skills.lua`) have no class or weapon lock. They unlock from
  *effective* stats (base + armor bonuses) and armor *tags* (Scav / Plated / Conduit), and their power scales with the same
  stats and tags, so swapping a chest piece can unlock or lock an ability. Armor (`src/shared/Armor.lua`) also sets
  resistances, posture, weight (stamina cost / speed) and block strength.
- Saving uses [ProfileStore](https://github.com/MadStudioRoblox/ProfileStore) (vendored, Apache-2.0; see `licenses/`), on the DataStore ProfileService used before.

## Layout
| Path | Purpose |
|---|---|
| `src/shared` | Config (all tuning), Weapons, Armor, Skills, Items/recipes/loot tables, Remotes |
| `src/server` | Authoritative systems: PlayerData (ProfileStore), Gear, Stats, Combat, SkillRunner, WorldPhase, Inventory, Loot, Quests, NPCs, Events, Permadeath, Lifecycle |
| `src/client` | Input and HUD |
| `vendor/combat-system` | Reference combat implementation this was ported from (not loaded by Rojo) |
