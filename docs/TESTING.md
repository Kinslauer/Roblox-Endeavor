# Playtest checklist

Grows as features land. Tick what works, note what doesn't (an F9 → Client/Server tab screenshot is the most useful
report).

## Endeavor: the ruined city made real (2026-12-26, Endeavor v200)

Rain comes on about one hour in four. To test it at once, open the F2 dev panel and press Weather: Rain (also Fog
and Clear). The lift street is always wet.

- [ ] In a rain hour, after about half a minute, the streets turn dark and glossy. Walls of brick and concrete darken too.
- [ ] Puddles lie in open ground around you (never under a roof). Rain rings spread on them. Walk away and come
      back: the same puddles are in the same places.
- [ ] At night in the rain, each lit sign, window and lamp near you throws a soft coloured streak on the wet ground,
      stronger on a puddle. The streak moves as you move, like a real reflection. Say if it looks wrong or too bright.
- [ ] When the rain stops, the streets dry over about a minute and the puddles go.
- [ ] Low mist drifts on the ground: thin by day, more at night and in rain, thick in a fog hour, green over the sludge.
- [ ] Fog and rain hours grey out the distance more than before.
- [ ] Brown smog hangs high over the Stacks, Scrap Sea and the Foundry.
- [ ] Paper scraps and soot blow along the ground on the wind. In rain there is less paper and no soot. The wind
      changes direction each hour.
- [ ] Walls carry soot streaks, rust runs, tide marks and damp at the foot. The ground has grime and oil stains.
- [ ] Moss grows only near the edges of the green pockets (Last Garden, Rootwork, Fernwell) and the sludge banks
      in the Sumps. Nowhere else.
- [ ] Turn the camera fast in third person: it lags a touch behind and catches up. It does not lag while aiming
      or in first person. Say if it makes aiming or melee feel worse.
- [ ] Stand still on a kerb, a step or a slope: both feet touch the ground, one knee bent, nothing floating or sunk.
      Other players and enemies do the same. Running looks as before.
- [ ] Frame rate in a rain hour downtown at night: say if it drops.

## Endeavor: Line 9 signs and the first job (2026-12-23, Endeavor v194)

- [ ] Old "LINE 9" posts stand at street corners all over the city. They are dark until you have a next step.
- [ ] With the manifest and no bay: the two or three posts nearest you carry a lit amber arrow. Follow the arrows
      and you reach a free bay. The posts close to the bay are dark, and all go dark when you are about there.
- [ ] Claim the bay and log in at its computer. A freight job for the bay's own district is already on the board
      ("> LINE 9 . FREIGHT HELD . <district> . . . ASSIGNED"). You did not have to pick one.
- [ ] Walk out: the arrows now lead to that district. Finish the job: the arrows lead back to your bay.
- [ ] Die and come back with the bay still yours: the line reads "> BAY nn . TERMINAL . WORK ASSIGNED" and the
      arrows lead home. Open the computer and the first job is on the board again. No claiming a second time.
- [ ] After that first job, the jobs are yours to pick (FREIGHT, four open).
- [ ] Another player does not see your arrows. Nothing shows through walls.
- [ ] Say if the arrows are too bright, too few, or point into a wall (they follow the street grid, not a route).

## Endeavor: a clear loop (2026-12-23, Endeavor v193)

- [ ] New character: after the station you come up a freight lift in a free bay with the manifest. A line fades in
      low on the screen: "> LINE 9 . MANIFEST . UNSIGNED". Claim the bay.
- [ ] The line changes to "> BAY nn . TERMINAL . NO STACK". Log in at the bay's computer (X).
- [ ] The computer now has a FREIGHT section at the top with four jobs, one per city district, with no contact to
      find first. The line reads "> BAY nn . FREIGHT . 4 OPEN". Accept the Transit Hub one (the easiest).
- [ ] The line reads "> FREIGHT HELD . TRANSIT HUB . 0/4". Put down four hostiles inside the Transit Hub. The count
      on the line goes up with each one. A kill in another district does not count.
- [ ] After the fourth: "> PAY HELD . 60 CR . BAY nn". Die now and the pay is lost. Get home to your bay and the
      credits are banked, and the line goes back to "FREIGHT . 4 OPEN". Take the next job.
- [ ] The line only shows when it changes, then fades (the quiet HUD). RAIDS, HOUSE and MARKET are still locked
      until you find their contacts.
- [ ] A character whose bay has no computer still gets the old random task line.

## Endeavor and Front: no more stuck players (2026-12-23, Endeavor v192, Front v65)

- [ ] Start a new character alone on a server and finish the station. In the city, a goal line shows once (before,
      the first player on a server got no line at all).
- [ ] Die to a guard in the station. You are back at the checkpoint in about 2 seconds, with no 30 second crawl first.
- [ ] Tap in to the Front from a Neural Net terminal several times over a few days. If the trip ever fails, the dark
      uplink screen clears by itself and you can move (before, it stayed dark until you rejoined).
- [ ] On the Front, unlink at your locker (hold X) or with U. If the trip home ever fails, you get a new recruit
      (before, you were left with no body).
- [ ] If the train ride ever breaks, the screen comes back within about 40 seconds with you standing in the car.

## Endeavor: the flashlight (2026-12-22, Endeavor v190)

- [ ] Start a new character (or F2 → Train intro → Replay). Once the cloak is off, a small olive torch is clipped on
      the left of your chest. It is not in the pockets (Tab).
- [ ] In the dark station, with the Whisper out, press F. The light on the Whisper's rail comes on and points where
      the gun points. Press F again: off.
- [ ] Put the gun away (melee weapon or fists). F blocks and parries as before. Open the pack (Tab) and press F: the
      chest torch lights where you face. Close the pack and fight: the light stays on, F blocks.
- [ ] L (loadout): the "LIGHT KEY" line. Press Change to move the light to 4. Now 4 switches the light with anything
      in hand, and F only blocks. Change it back to F. The key is kept after a death.
- [ ] Leave a light on for about four minutes: it fades in the last minute and goes out at five. F then only clicks.
      Use a Light Cell from the pack: it comes back full. (The gun's light and the chest torch each have their own cell.)
- [ ] With the light on, walk up behind a guard and shine it on his back: he turns and comes to look. With it on,
      guards see you from much further away in the dark.
- [ ] L → Unclip puts the torch in the pack; right-click it → Clip on puts it back. The Dealer sells the flashlight
      and cells; guards and stores drop cells.

## Line 9 draw and guard holds (Endeavor v184, 2026-12-22)

- [ ] Equip a carbine, then use F2 → Train intro → Replay. The compact Whisper should come out of the hip holster and stay in hand when the doors open. Check Tab and key 1 for either carbine variant.
- [ ] In first person, approach the first guard from behind. Hold X and turn while walking. Check that the camera clears the helmet, the forearm follows the collar and neither weapon sticks through the pair.
- [ ] Press X again. Both bodies should stay visible as the guard drops, then the original view and gun should return. Try a direct tap on another guard and G to throw from a hold.
- [ ] Search the weapons cache beside the ticket booth. The carbine and 30 rounds should survive a checkpoint restart. At the lift, check that saved gear returns as pack space allows.

## Endeavor combat animations (2026-12-22)
- [ ] Stagger a raider with a light hit, then right-click to launch. Press Q near the airborne raider and left-click three times in rhythm. Sky Hook and Air Cross should keep you together, then Breakaway should send the raider away and end the hover.
- [ ] Repeat and right-click after Sky Hook or Air Cross once the heavy cooldown clears. Starfall should drive the raider straight down. Check the next grounded light starts a fresh chain.
- [ ] Turn away and miss after Q. The hover should expire without another lift. Try a second raider nearby and confirm hitting the bystander alone cannot advance the chain.
- [ ] In third person with fists, chain three left clicks. The jab leads into a cross and a high snap kick. Right click for a rising punch with a knee lift.
- [ ] Without flicking the mouse, try the blade's third and fourth hits, the baton's second hit and the spear's second thrust. The blade and baton turn through the recovery.
- [ ] Compare the club and sledge heavies. The sledge should settle into a deeper crouch. Check that a clash interrupts either attack.
- [ ] Middle-click to lock on. Attack moving toward the target for a lunge or away for a launcher. Unlock and attack straight out of a Q roll for a low thrust.
- [ ] Repeat in first person and watch another player. Check the timing of the kick and the weapon trails, especially on slopes and during hit pauses.

## Endeavor melee models (2026-12-22)
- [ ] Equip the Pipe Club, Rebar Blade, Shock Baton, Scrap Spear and Sledge. Check the wrapped or rubber grip sits in the palm in both views and the pack shows the matching model.
- [ ] Swing each one. The trail should follow the tip and the head should stay with the handle through impact.
- [ ] Check that the baton lights up, the spear has its red tie and a brute carries the new striped sledge.

## Endeavor and Front: the 2011 and the quiet .45 (2026-12-22)
- [ ] Endeavor, hideout computer, MARKET (the Dealer): 2011 (800 credits), M45A1 (500), M45A1 SD (850), and packs of
      9mm and .45 rounds. F2 gives credits.
- [ ] Endeavor: equip the 2011 and fire. It takes 9mm, holds 20, fires faster than the Duty Pistol, and is as loud.
- [ ] Endeavor: equip the M45A1 SD. The suppressor sits straight on the end of the barrel, in third person, in first
      person (P) and in its picture in the pack (Tab). Aim (RMB): you can see over the suppressor.
- [ ] Endeavor, the train station (or below the Sumps): fire the M45A1 SD away from the guards, about two rooms off.
      They do not come. Fire the M45A1 without the suppressor from the same place: they do.
- [ ] Front, recruit app (M): buy a Suppressor and an M45A1. Press Sidearm on the M45A1, then "On pistol" on the
      Suppressor. The Sidearm line reads "M45A1 + Suppressor". "Off pistol" takes it off again.
- [ ] Front: deploy and press 2. The suppressor is on the pistol, straight on the barrel. Have a second player fire
      the M45A1 and then the 2011, both suppressed: the M45A1 is clearly quieter.
- [ ] Front: the G17, M1911A1, M45A1 and 2011 take the Suppressor. The Makarov, the revolver and the Compensator do not
      show the "On pistol" button.

## Endeavor and Front: the new gun models (2026-12-22)
- [ ] Endeavor, the train ride: the pistol in the hip holster is the new compact Whisper (silver barrel, wood grips).
      The holster fits it: grip and hammer stick out of the top, the suppressor out of the bottom. The hand takes it
      by the grip and the slide moves when it is racked.
- [ ] Endeavor, F2 for materials and credits, then the hideout computer's MARKET (the Dealer): Whisper Mk IV, 550
      credits. Strongrooms can hold one too. It takes the same .22 rounds, holds 10, and is racked with T.
- [ ] Endeavor: hold each gun (Whisper, Mk IV, Duty Pistol, Arc Pistol, Carbine, AK-47, M1 Garand). The hand is on the
      grip, and on the rifles the left hand is under the handguard. Look in third person and with P (first person).
- [ ] Endeavor, Tab: every gun's picture shows the new model.
- [ ] Front, recruit app (M): the shop sells the M45A1 (480 credits, Union, .45, 8 rounds) and the 2011 (700 credits,
      both sides, 9x19, 20 rounds). Buy one, press Sidearm, deploy, press 2.
- [ ] Front: the M45A1 is tan. The G17 and the M1911A1 look like themselves, and not like each other.
- [ ] Front: look at another soldier's pistol, SKS or Mosin. They used to be drawn twice as big as they should be.
      Now they match the other guns.

## Endeavor: walking, heavy swings, the drag, and limbs that break or come off (2026-11-13)
- [ ] Walk slowly (thumbstick half way, or while aiming): a slow walk with feet that land where the ground moves.
      At normal speed: a jog. Shift: a sprint with a longer stride. The feet should not slide or flutter.
- [ ] Walk backward while aiming (RMB, then S): the legs step backward, they do not run forward in place.
- [ ] Walk sideways while aiming (A or D): the hips turn into the step and the chest stays on the target.
- [ ] Stand still: the arms hang a little bent, the feet are on the floor.
- [ ] Swing the pipe or the blade (LMB): the body coils back first, the elbow bends in the wind-up, the arm is
      thrown out along the arc of the blade, and it carries past the end before it comes back.
- [ ] A heavy attack (hold LMB) coils further and follows through further than a light one.
- [ ] Swing the sledge or the spear: both hands are on the haft through the swing.
- [ ] Hold F with a weapon: the weapon is held across the body with a bent elbow and the off hand braces it.
- [ ] Knock a guard down (takedown or throw). Hold X on him: you crouch, grab his collar and drag him along the
      floor behind you. He trails where you walked. You cannot stand up while you hold him.
- [ ] While you hold him, press X: his pockets open. Press G: you let go and he stays where he lies.
- [ ] Hit an enemy's arm or leg hard with a blade (a heavy attack on a common enemy): the limb comes off at the
      elbow or the knee, falls to the floor as its own piece, and the stump bleeds. A light cut does not do it.
- [ ] Hit the chest or the head as hard as you like: no limb comes off.
- [ ] Hit an arm or leg with the pipe or the sledge: it breaks (a crack, the arm hangs loose or the leg drags)
      much sooner than a blade breaks it, and it almost never comes off.
- [ ] An enemy with a broken or lost arm hits weaker; one without the right arm drops the weapon. An enemy with a
      broken or lost leg is slow and hops.
- [ ] Kill enemies any way, also with a grenade: the body stays in one piece (less any limb it lost). Nobody
      bursts into parts any more.
- [ ] Look at a lost limb's stump. If armour, a boot or a glove sticks out of it, say which enemy.

## Endeavor: the new body moves, and the throw has speed (2026-11-12)
- [ ] Your character and the guards now move: idle, walk, run, crouch, prone, swings and takedowns all show on the
      one-piece body. Nobody stays folded in one pose. (Same fix on the Front's soldiers.)
- [ ] The train ride: you sit on the bench with your thighs on the cushion and your feet on the floor. The car does
      not cut through your body. If it still does, say where (seat, wall, cloak).
- [ ] Throw a guard (tap X in front of him, or G with him in a neck hold): he leaves your hands fast and flies
      about 10 studs the way your camera looks.
- [ ] Throw him at a wall: he hits it with a thud and dust, drops at its foot, is hurt and stays down twice as long.
      It is loud, so nearby guards hear it.
- [ ] Throw him into another guard: both go down.
- [ ] During the throw your hands are on him. If they miss, say where they are (too high, too wide, too short).

## Front: cybernetic limbs shipped by the conduit (2026-11-12)
- [ ] Open the recruit app (M on the Front, N in the city). The shop sells four cybernetic limbs: left and right
      arm (650 credits), left and right leg (550). Buy one and press Fit on it in the locker: the order shows it
      under "Cybernetics". Remove takes it off the order.
- [ ] Deploy: the recruit has the metal limb in place of the flesh one, with no sleeve, glove or boot over it. In
      first person you see the metal forearm and hand. A new recruit's first link shows it in the tank already.
- [ ] A cybernetic arm makes shots group a little tighter. Any cybernetic limb makes arm and leg hits hurt a little
      less. Say if either should be stronger, weaker or different.
- [ ] Die with a limb fitted: the enemy who strips the body gets it, damaged. Unlink at your locker: it goes back
      into your locker. Fix repairs it.

## Front: the realistic pass, round 6 (strippable soldiers) (2026-11-12)
- [ ] First link (F2 skips stages in dev): in the tank you and the other clones are bare bodies with only a cloth
      wrap. When you land in the barracks you wear the basic battle attire: a sleeveless undershirt, trousers, boots
      and your side's armband (blue Union, red Pact).
- [ ] Deploy a recruit with a rifle: it wears its side's full kit over the attire (Union jacket, scarf, goggles and
      webbing; Pact greatcoat, gas mask and straps). A conscript with only the free pistol fights in the attire.
- [ ] Helmet, flak vest and steel plates still appear only when the recruit owns them, and vanish when it does not.
- [ ] Kill a recruit that carries gear and strip the body with X: the body stays on the ground, now in its attire
      only, and cannot be stripped again.
- [ ] No skin shows through the clothes and no clothes float off the body when you crouch, go prone, lean or sprint.
- [ ] Look at the stills of the cybernetic arm and leg and of the heavy armour set (not obtainable in game yet). Say
      where recruits should get them, and what to change in their look.

## Front: the realistic pass, round 5 (one-piece soldiers) (2026-11-12)
- [ ] On the Front you are no longer your Roblox avatar. Union recruits wear a short olive jacket, canvas belt and
      pouches, a scarf and dust goggles, with a blue armband. Pact recruits wear a long tan greatcoat, tall boots, a
      gas mask and a red armband. You can tell the sides apart at range.
- [ ] Look down in first person: you see your own sleeves, gloves, coat and boots, and never the inside of your
      helmet or mask. The rifle sits in the hands. Say if the hold is off (it was tuned on the old avatar).
- [ ] A recruit with no helmet is bare-headed (scarf or mask only). Buy or loot a Steel helmet, Flak vest or Steel
      plate carrier and it appears on the body as part of it: the vest for the flak vest, vest plus plates for the
      carrier.
- [ ] Crouch, go prone, dive, lean, walk and sprint: the body folds at the joints without gaps, on you and on others.
- [ ] Kill a recruit that carries gear: it leaves a fallen soldier in its side's uniform, face down, and X strips
      the gear from it. (A conscript with only the free kit leaves nothing to strip, as before.)
- [ ] The calcified dead on the barrows are now stone figures of the same soldier, crawling or kneeling with an arm
      raised.
- [ ] First link (F2 skips stages in dev): the two other tanks hold dark clone bodies, not blocks. In the
      simulation the targets and the hostiles are soldier figures made of light; shooting one still breaks it apart.
- [ ] Frame rate with many recruits in view is no worse than before.

## Endeavor: the realistic pass, round 4 (one-piece bodies) (2026-11-12)
- [ ] Your character is one smooth figure with human proportions (narrower shoulders, smaller head, longer legs):
      hooded long coat, respirator, lit visor, chest plate, gloves, boots. No gaps or separate blocks anywhere.
- [ ] Walk, run, jump, roll, crouch, go prone, swing a weapon, block: elbows, knees, shoulders and hips fold like
      sleeves and trouser legs, and the coat's skirt swings with the legs. Nothing is left behind or stretched.
- [ ] Aim with a gun in first person (P, or V while aiming): you see your forearms and gloves, not the inside of
      your body.
- [ ] Enemies are one-piece too: Raider (hood, goggles, wrapped arms), Brute (plate, pipes, slit helmet), Shocker
      (long coat, coil pack), Warden (plate, crest, red cape), station Sentry (helmet, vest). They walk and attack
      without gaps at the joints.
- [ ] A killed enemy lies as a whole body. One blown apart scatters as plain dark limbs.
- [ ] Worn armour and helmets still sit on the body and are not far too big or too small.
- [ ] The ride (F2 -> "Train intro" -> Replay): the rider sits on the bench, the cloak covers the new body, hands
      reach the pistol. Say what is off (the body is slimmer than the one the ride was posed for).
- [ ] Frame rate in a fight with many enemies is no worse than before.

## Endeavor: the realistic pass, round 3 (every gun part) (2026-11-11)
- [ ] The pistol in the ride is the new hammer-fired one: a 1911-style frame and slide with rear grooves, an outside
      hammer, a grip safety, chequered grips, a rail under the front with a light, and a suppressor on a threaded
      barrel. It sits in the hand the right way round and the slide moves alone when racked.
- [ ] The parts charts (in the project files, realistic-pass/round3) show every part from the charts you sent.

## Endeavor: the realistic pass, round 2 (pistol kit, live cloak) (2026-11-11)
Replay the ride: F2 → "Train intro" → Replay.
- [ ] The cloak moves like cloth: seated, it falls over the knees and onto the bench and floor; nothing of the body
      or the pistol on the thigh pokes through, and the cloak shows the shape of the pistol under it.
- [ ] Standing up, the cloak slides off the knees and hangs straight; when it is thrown, it trails and flaps in the
      air instead of flying off as one stiff shape.
- [ ] The pistol is the new one, built from parts like a 1990s .45 service pistol: a long flat-sided slide with rear
      grooves and sights, a squared trigger guard with a hook at the front, a thick raked grip, an outside hammer,
      a threaded barrel, a big suppressor and a boxy light module under the front. Racking it moves only the slide.

## Endeavor: the realistic pass, round 1 (train car, pistol, poncho) (2026-11-11)
Replay the ride: F2 → "Train intro" → Replay.
- [ ] The car is roomier (about a third wider and taller) and looks like a real metro car: rounded windows with black
      rubber seals, pale laminate walls, studded rubber floor, moulded seats with blue patterned cushions, steel poles,
      handrails and hanging grab loops. Surfaces show texture (scratches, grime, fabric weave) up close.
- [ ] Seen from the platform: grey fluted sides with a red stripe, the doors with windows, wheels and bogies underneath.
- [x] (replaced in round 2) The rider's poncho is a dark waxed cloth with a deep hood, no flat boxes; nothing pokes through it.
- [x] (replaced in round 2) The pistol is the new one (black slide with grooves, suppressor) in the hand at the end of the ride.

## Endeavor: the way down to the barrens (2026-11-12, Endeavor v94)
Fastest way there: F2 → "Shaft" (next to Armory and Gate). The real way: the Sumps, south-east of the city, the
middle island (the plaza with the water tower). Nothing marks it.
- [ ] By the shaft on the Sumps plaza: a concrete collar with a rusted grate, a winch with a red lamp, a plate
      "SERVICE . S4 . NO ENTRY". A low hum comes up through the grate.
- [ ] Hold X "Descend": the screen goes black and you stand at the foot of a ladder in a dark shaft. The air turns
      brown and close, and the light meter appears (it is a stealth level like the station).
- [ ] East along the pipe gallery: an overseer stands at the far end looking your way. A grey fuse box on the left
      wall cuts the hall's lamps (X "Cut").
- [ ] The hall, "BARRENS . HALL 2": three rows of six pale figures, each at a crank with a screen that reads
      OUTPUT 0.86 to 1.00 and changes every few seconds, a line from each head up into a cable along the ceiling.
      Two overseers walk the aisles between the rows.
- [ ] The office past the far end: a console reads "> BARRENS . HALL 2 / > HANDS 18/18 / > OUTPUT NOMINAL",
      and two crates hold implants, arc cells, batteries and wire (more than a city cache). A third crate stands
      at the gallery's hall end.
- [ ] Take an overseer down and search him: rounds, arc cells, sometimes a baton or an implant.
- [ ] Hold X "Unhook" at a figure: it slumps over its crank, its line and screen die, the two lamps of its row go
      out, nearby overseers come to look, you lose some health, the screen drains for a moment and the top of the
      screen says "> STACK . . . NO CARRIER". The console now reads HANDS 17/18, OUTPUT FALLING. If your stack was
      uploaded, it no longer is: log in at your hideout computer again, or a death down here is final.
- [ ] Die down there: you respawn up top as normal (it is a real death).
- [ ] Hold X "Climb" at the ladder: black, then you stand on the plaza by the shaft.
- [ ] Wait for the hour (or F2 → Cycle): the figure stands at its crank again, the row is lit, the overseers are
      back and the crates are full.
- [ ] The trail (over several hours): a "Shift Card" fragment lies near the shaft head; once read, a "Hands"
      fragment can turn up in the hall. The Broker, the Fixer and the Dealer each have one new line about the
      Sumps.

## Endeavor: single shot, semi-automatic, automatic (2026-11-12, Endeavor v103)
- [ ] The Whisper is single shot. Fire one round, then press LMB again: only a dry click, and the round counter is
      red. Press T: the left hand works the slide, the counter turns white, and the next press of LMB fires.
- [ ] R on the Whisper changes the magazine and leaves a round chambered: no T is needed after a reload.
- [ ] The Carbine, the M1 Garand and the Duty Pistol are semi-automatic: one round for each press of LMB, no T.
      Holding LMB fires one round only.
- [ ] The AK-47 is automatic: it keeps firing while LMB is held.
- [ ] Hover a gun in the pack (Tab): the card's last line says "single shot: rack after each round",
      "semi-automatic" or "automatic".

## Endeavor: rifles (2026-11-12, Endeavor v102)
Fastest way to all three: F2 → "Armory", then "Weapons Rack" (every weapon) and "Supplies" (60 of every cartridge).
In the station, about one sentry in eight carries a Carbine with his 5.56 (search him: tap X on the body).
- [ ] Equip the Carbine (Tab, Equip). It sits in both hands: right hand on the grip, left hand under the handguard,
      muzzle down and a little left. It is about as long as from your shoulder to your knee.
- [ ] Hold RMB: the rifle comes up to the right shoulder and points where the reticle is, level. V goes to the sights.
- [ ] Each press of LMB fires one round with a rifle's boom, and the counter runs down from 30. (It was automatic
      in v101 and v102; it is semi-automatic since the fire-action round above.)
      The pack loses one 5.56 per round. Every sentry on the floor hears it.
- [ ] R reloads: the left hand takes the magazine out, goes to the chest and brings a new one up. About 2.4 seconds.
- [ ] 5.56 goes through a sentry's helmet and his chest plate (he is hurt less through the plate).
- [ ] The AK-47 takes 7.62x39 only, 30 rounds, automatic (hold LMB), harder hitting than the Carbine.
- [ ] The M1 Garand takes 7.62x51 only, 8 rounds, one round for each press of LMB. One round to the chest drops a
      sentry. Its kick on the camera is the strongest.
- [ ] Hover each cartridge in the pack: the card names its calibre and the gun it fits. No gun takes another's rounds.
- [ ] In the city, raiders sometimes carry 7.62x39 (rarely the AK-47) and rival crews in the valley 7.62x51 (rarely
      the Garand).
- [ ] Look for anything wrong with the hold: the rifle through the body, the left hand off the handguard, the rifle
      pointing off to one side when you aim. A screenshot from the side helps most.

## Endeavor: calibres and plate (2026-11-12, Endeavor v95)
Try it in the station (F2 → "Train intro" → Replay).
- [ ] You start with the Whisper and 21 rounds of .22 LR (7 in the magazine, 14 spare). Hover the rounds in the
      pack (Tab): the card says "calibre .22" and "fits Whisper". Hover the Whisper: "calibre .22  magazine 7".
- [ ] Shoot an unaware sentry in the face or neck, under the helmet brim: he drops with one round.
- [ ] Shoot a sentry in the top or back of the helmet: a high ping, sparks, no wound, and he turns on you at once
      (red diamond). Shoot his chest plate, forearm guard or shin guard: a dull knock, no wound, and the same alert.
- [ ] Shoot a sentry in the thigh, upper arm or belly: he is hurt, not dead, and he comes for you.
- [ ] Search a downed sentry (tap X): he carries 9mm or 5.56, never both and never .22. About one in five has a
      Duty Pistol as well. The Whisper cannot fire either calibre: its count does not go up.
- [ ] Equip a Duty Pistol (Tab, Equip): it takes the 9mm you looted, 15 to a magazine, and it is loud: every sentry
      near comes to look. It goes through a helmet. The chest plate stops it.
- [ ] A character saved before this round keeps its old Whisper rounds as .22 LR.

## Endeavor: station fixes (2026-11-12, Endeavor v92)
Try it in the station (F2 → "Train intro" → Replay).
- [ ] Left click with the Whisper: a pale tracer leaves the muzzle, the muzzle flashes, the hand kicks, dust jumps
      where the round lands. Nobody swings an arm. The round lands where the reticle is, also in third person.
- [ ] Shoot a ceiling lamp in the ticket hall: it goes out. One round in an unaware sentry's head puts him down
      for good; body shots take several.
- [ ] Cut the fuse box (X on the grey box to the right as you leave the corridor): one guard walks to it through
      a turnstile lane or along the corridor, does not stick on a turnstile or a wall, and stands with his face in
      the box. Try it three times: he arrives every time.
- [ ] Stand over a guard you took down: the prompt reads SEARCH . HOLD: CARRY. Tap X: his pockets open like any
      container (rounds for the Whisper every time, often scrap, a ration or cloth). Take everything: the prompt
      now only offers CARRY. A guard you killed leaves a bag with the same things.
- [ ] Every bar, number, prompt, panel and key cap is larger than before and the same share of the screen at any
      window size. Text is sharp. Open the pack (Tab) and drag an item: the item follows the mouse and drops in the
      cell under it. The panel frame still sits exactly around each panel.
- [ ] Station signs (LINE 9, CONCOURSE, TICKETS, CONTROL) are sharp up close.

## Endeavor: Metal Gear handling (stances, the gun, hands) (2026-11-11)
Try it in the station (F2 → "Train intro" → Replay) with the Whisper out. Stances, aiming and reload work anywhere.
- [ ] Tap C: crouch. Tap C again: stand. Hold C for a third of a second: you lie prone and crawl slowly; the
      camera is at floor height. Space comes up one stance (prone → crouch → stand) and does not jump while you
      are low. Shift from low stands you up and runs.
- [ ] Sprint and press C: you dive forward onto your front. Prone, Q rolls you sideways (to the right while you hold D).
- [ ] Prone in a dark part of the station, a guard walks past within a few steps and does not see you. Prone
      under a lamp he still does.
- [ ] Hold the right mouse button with the pistol out: the camera comes in over the right shoulder and narrows,
      the reticle tightens, both hands bring the pistol up, you walk slower. Let go: the pistol comes back to the
      chest. Left mouse fires either way.
- [ ] While holding right mouse, V looks down the sights (first person, forearms and pistol only). V again, or
      letting go of right mouse, comes back out.
- [ ] Bottom right the count reads rounds in the magazine (large, of 7) and spare rounds (small). R changes the
      magazine (about a second and a half, a click and a rack). An empty magazine changes itself when you pull
      the trigger; with no rounds left the gun only clicks.
- [ ] With a blade or fists out nothing changed: right mouse is the heavy attack, R Y V are skills, Q dodges.
- [ ] Hold right mouse on a guard who has not made you, from within about 13 studs: he stops and puts his hands
      up. He stays so while the gun is on him and for 5 seconds after; then he goes looking for you.
- [ ] X in front of or beside a guard (prompt: X THROW): you throw him down. He is out for about 25 seconds, then
      gets up and searches. It makes some noise.
- [ ] Behind a guard the prompt reads X TAKEDOWN . HOLD: GRAB. A tap is the quiet takedown as before. Holding X
      puts your arm round his neck: he walks where you walk, slowly, for up to 12 seconds. Then X chokes him out
      (he stays down) or G shoves him down (he gets up later). If the time runs out he breaks free and attacks.
- [ ] Hold X over a body (prompt: HOLD: CARRY): it goes over your right shoulder; you walk slower and cannot
      jump. X or G puts it down in front of you. A body left in the light is found; one left in the dark is not.
- [ ] Q with the pistol out next to a wall: your back goes to the wall, pistol up by the shoulder. A and D slide
      along it and you stop at its end. Hold right mouse near the end: you step out past the corner and aim; let
      go and you step back. Q again, Shift, or pushing away from the wall leaves it.
- [ ] Known rough edges to look at: the prone and wall poses and the reload are new and unseen in the game; prone
      does not let you crawl under things yet (only the picture of the body is low).

## Endeavor: the arrival (train, station, stealth) (2026-11-10)
A new character starts on a train, alone, whatever the rest of the server is doing. To see it again on an existing
character: F2 → "Train intro" → Replay. Hold Space during the ride to skip it.
- [ ] The ride: black screen, the title, then the inside of a train car in a tunnel with lights going by. A hooded
      figure in a cloak sits on the bench. The train brakes (squeal, the car lights stutter) into a dead station.
- [ ] The figure stands, throws the cloak off (a pistol on the thigh and a pipe across the back show), draws the
      pistol and racks the slide (the slide moves, you hear it), steps into the aisle.
- [ ] The camera comes round behind the right shoulder and stays there (third person; P is first person, where you
      see only your forearms and the pistol). The doors open and you can move. The whole ride is about 27 seconds.
- [ ] Under the cloak nothing shows: the thigh holster and the pipe on the back appear only when the cloak leaves
      the shoulders.
- [ ] F2 → "Train intro" → Replay after using up rounds or losing the pistol: you still leave the train with the
      pistol in hand and 9 rounds.
- [ ] You hold the Whisper, a suppressed pistol with 9 rounds. LMB fires where you look: a quiet cough, a faint
      streak. Shooting a ceiling lamp puts it out (glass breaks) and that part of the room goes dark.
- [ ] Bottom right: one small diamond (the light gem) over the round count. The gem is bright under a lamp and dark
      in the dark. The thin line under it grows with the noise you make (sprinting is loud, walking is quieter,
      crouch-walking is silent). The round count goes red at 0.
- [ ] The screen is quiet: the health, stamina and posture bars fade out about 4 seconds after they last moved (they
      stay while health is under 60%), empty skill slots are not drawn, and the station shows no quest line and no
      controls card (F1 opens the card).
- [ ] C crouches: lower stance, slower, lower camera, harder to see. C again stands.
- [ ] Guards walk rounds. A diamond over a guard fills as it notices you (white: unsure, amber: coming to look, red:
      it has you) and a wedge at the screen centre points at whoever is noticing. In the dark they must be very close
      to see you; in the light they see you across the room.
- [ ] B whistles: a guard that hears it walks over to look.
- [ ] Behind a guard that has not seen you, a prompt shows: X TAKEDOWN. X chokes it out quietly: you stand square
      behind him, your left forearm across his throat, your right hand behind his head; you kneel and he falls
      forward, face down, with no snap at the end. From a ledge above a guard the prompt is X DROP.
- [ ] Jump while running or crouch-walking: on landing the run or the crouch walk carries on (no slide in the
      standing pose).
- [ ] The room helps: a guard standing by the fuse box gives X FUSE BOX, one beside the live rail in the service
      tunnel gives X LIVE RAIL (sparks), one at the edge of the pit in the lower hall gives X LEDGE.
- [ ] The yellow fuse box in the ticket hall (hold X) cuts that hall's lights; a guard walks over to turn them back
      on, which is a good moment to take it at the box.
- [ ] A guard that finds a body starts searching; a guard that sees you clearly shouts and the others nearby come.
      Fighting them with the pistol or fists works but is hard. Dying in the station costs nothing: you restart at
      the last part of the station you reached and the guards go back to their rounds.
- [ ] The way down: platform → corridor → ticket hall → stairs → service tunnel → lower hall → control room. Seven
      guards in all.
- [ ] Control room: the supply locker (hold X) has a blade, a vest, medkits, rounds and scrap. The console (hold X,
      "Copy") gives a fragment card, LINE 9 MANIFEST. Then the lift light goes green: hold X on the lift to leave.
- [ ] After the lift you are in the city (or the starting room if the world has not opened yet). The train does not
      play again for that character, also not after death.
- [ ] Guards wear dark fatigues, grey armour and a helmet with one amber visor strip that glows in the dark.

## Endeavor: first minutes
- [ ] Returning players do not ride the train: a short title, "> STACK RESIDENT . . . LINKING", and the world.
- [ ] F2 opens the dev panel (test build only): Heal, Mats, Die, Open world, Go to armory/gate/districts/terminals/
      hideout sites, Spawn each hostile, fire each event. Use it to reach anything on this list quickly.
- [ ] The F2 dev panel fits the window: it ends just above the bottom edge, and the mouse wheel (or the cyan bar on its
      right) scrolls down to the Spawn, Event and Cycle rows.
- [ ] The HUD (2026-11-10 look): bottom centre, flat dark bars with a thin edge: a cyan charge line, red HEALTH and
      pale STAMINA with numbers in a mono face, an amber posture line. When a bar drops, a pale trail stays for a
      moment and then follows. Under them three skill slots, each with its key in a small cap (R, Y, V), the skill's
      name and the seconds left.
- [ ] Every panel (Tab, L, J, O, N, the computer, the market) sits in a dark plate with cyan corner ticks and a title
      strip, and the world behind it dims and blurs while it is open.
- [ ] Entering a place: its name fades in over a thin line that opens from the middle, then fades out.
- [ ] Dying: the screen darkens, FLATLINE in red, your time alive / level / kills in mono, then the stack line.
- [ ] F1: the controls card is a plate with two columns of keys (it now lists C crouch, X use / takedown, B whistle).
- [ ] A small reticle sits at the screen centre while the stance is on; it flares orange when your hit lands.
- [ ] Taking damage: a red "-N" floats off you and the screen edges flash red (stronger for bigger hits). Over
      whoever is hit the words BLOCKED / PARRIED / GUARD BREAK / DODGED float up.
- [ ] Nameplates: no Roblox name or health bar over anyone; a small plate at hip height, lower-left (white for
      players, red for hostiles), fading out past about 30 studs. Do bodies read first?
- [ ] F1 shows the controls card. Tab inventory, L loadout, J attributes, O hideout, N recruit app all open and close.
- [ ] City hum and wind are audible from the start (ambient loops).
- [ ] The city reads as late night: purple haze, neon bloom, cold grade; you can still see where you're going.

## Endeavor: your body, swings and the look of the screens
- [ ] You spawn as the Conduit, rebuilt rounder (v2): hooded head with a wraparound visor band and a small respirator,
      long coat with a split skirt that moves with your hips, chest plate, layered shoulder plates, gloves with
      knuckle plates, knee guards and armoured boots. Not your Roblox avatar. It idles, walks, runs, jumps, falls and
      climbs; the coat and plates stay on the right limbs (shoulder plates on the arms, knee guards on the shins).
- [ ] Each life rolls its own jacket colour (gunmetal, olive, oxblood, navy, bone, black) and trim colour (cyan,
      magenta, amber, acid, red, white) on the seams, armband, stack port and visor. Dying gives you a new combination.
- [ ] Your own swings move your arms: windup and slash per weapon family, a block pose on F, a flinch when hit, and the
      lean into movement. Other players see them too.
- [ ] Worn armor, cybernetic implants and the weapon in your right hand sit on the new body correctly.
- [ ] Every panel (Tab inventory, L loadout, J attributes, O hideout, N recruit app, the computer, the market, F2 dev):
      rounded dark glass with a thin cyan edge, a wide sci-fi title face for section headers with a line under them,
      text that wraps instead of being cut off, uppercase buttons that brighten on hover.
- [ ] The HUD bars are rounded with a subtle shade; banners use the title face with an outline.
- [ ] Front: soldiers still hold the rifle in both hands, kick on shots and reach for the magazine on reload.

## Endeavor: movement (ported from Roblox's Platformer template)
- [ ] The body has weight: starting, stopping and turning ease in over a fraction of a second; jumps feel a little
      floatier (gravity 160, jump height 8) and the body leans into turns and runs.
- [ ] Space on the ground jumps, and still works for a moment after walking off a ledge. Space again in the air is a
      double jump (once per airtime, with a flip animation).
- [ ] Q on the ground is a roll in your move direction (backward with no input) that slows over its length; Q in the
      air is a short dash that holds your height, once per airtime. Both still cost stamina, give the dodge i-frames,
      and Enemy Step off a juggled enemy still hops you up (and gives the air dash and double jump back).
- [ ] Space right after a roll starts is a long jump; flying into a wall during it knocks you back and down for a beat.
- [ ] Landing refills the double jump and the dash. No stamina, no roll.
- [ ] In light gear (every worn piece Light, not overweight) Q works as above in every direction.
- [ ] Wearing any Medium or Heavy piece: Q toward where you face still rolls, but Q to the sides or back is a short,
      heavy step with its own animation (sinks, pushes off one leg, guard up) that loses speed quickly. More armour
      (Riot Plate + Plated Helm + Plated Greaves) makes it noticeably shorter and slower than one Medium piece, and it
      gives fewer i-frames (easier to get hit through it). No air dash at all while armoured.

## Endeavor: the body's own animations (keyframed in code, tools/anims)
- [ ] Standing still is a fighting stance (knees soft, left foot forward, guard hand up) with slow breathing, not
      Roblox's default idle. Walking and sprinting use the new walk/run cycle (arms pumping opposite the legs at a
      run); feet should not skate badly at walk or sprint speed.
- [ ] Every swing moves the whole body, not just the arm: it coils (torso turns away, weight on the back leg), then
      uncoils onto the front foot through the strike and holds the follow-through a moment. Overheads rise then drop
      the weight; thrusts lunge; uppercuts sink then drive up; jabs are short. The right arm still follows the
      weapon's actual arc. Light and heavy attacks keep their timing.
- [ ] Getting hit: the body reacts to where it was struck (right side folds left, left side folds right, a high hit
      snaps the head back, otherwise a recoil backwards). A guard break is a longer stumble with the arms out.
- [ ] Blocking (F) is a raised guard with a slight breathing sway; a parry or blocked hit jolts it. A clash or a
      wall glance throws you back into a short recoil.
- [ ] Enemies use the same swing and hit animations. Other players see your swings, hits and guard too.
- [ ] (v2 reactions) Hits read clearly: the body rocks back and steps to catch itself, held for as long as the
      hit-stun lasts (a baton's stun shows longer than a jab's). A heavy hit (20+ damage) throws the body back with two
      stumbling steps.
- [ ] The guard (F) with a weapon: the weapon is held across the front of the body and the other hand braces it. When
      an enemy winds up or swings, the guard turns toward that blade: across the head for a high blow, upright on the
      side it comes from. A parry sweeps the blade out and away; a blocked hit shoves the guard back into the chest.
      With fists: both forearms up in front of the face. Releasing F drops the arms.
- [ ] The Arc Pistol is aimed, not swung: shooting no longer winds the arm up and out to the right.
- [ ] Weapon tooltips (Tab, hover a weapon) show frame data: "light 7f startup 8f active 14f recovery" and the heavy.
- [ ] Light attacks have a little more recovery than before (a whiffed swing can be punished); pressing the next
      attack or heavy early still queues it.

## Endeavor: launchers and juggles
- [ ] A heavy on a staggered hostile launches it. It rises, then floats down slowly enough to land two more hits.
- [ ] Pipe Club (Medium) or Sledge (Heavy): the launcher throws up every hostile around the impact (about 6 / 10
      studs), not just the one struck. Blades, batons, spears and fists launch only their target.
- [ ] Q next to a floating enemy (Enemy Step) springs you up to its height, just in front of it, facing it, and
      holds you there briefly; it stays up a little longer too, so you can keep hitting it.
- [ ] Enemy mannequins (F2, Armory): arms hang at their sides and swing outward, not into the body; the weapon is in
      the right hand.

## Endeavor: combat
- [ ] Combat stance (on by default): the body turns to where the camera looks even standing still, the camera sits
      over the right shoulder (far and high with a melee weapon, closer with the arc pistol) and the mouse is locked.
      LeftControl toggles the classic camera; with a panel open LeftControl closes the panels instead. Hold LeftAlt to
      free the mouse without leaving the stance; any panel (Tab, O, J, L, N, F2) frees it on its own.
- [ ] Swings and arc pistol bolts go where the reticle/centre of the screen points.
- [ ] Light swing (LMB) and heavy swing (RMB/hold) show an arc and make a whoosh (heavy is deeper).
- [ ] Swings animate: the arm winds up and back, the torso twists, then the arm snaps down through the arc.
      Heavy swings wind up higher and slower. Other conduits' swings animate too.
- [ ] Each weapon family swings differently: fists jab, blades/batons/clubs cut across, the sledge comes overhead,
      the spear thrusts, the arc pistol aims and kicks. Brutes (sledge) and Wardens (blade) use theirs too.
- [ ] Blocking (F) raises both arms into a guard (yours and other players'); a blocked or parried hit jolts the guard.
- [ ] Getting hit flinches head and torso; a guard break staggers harder.
- [ ] Your own hits float a damage number off the target (yellow normal, orange big, grey blocked, cyan arc) with a
      small camera nudge; nobody else sees your numbers.
- [ ] Hostiles raise their arm for the whole telegraph (red glow) and slash when it lands; dodge/parry on the slash.
- [ ] Input queue: click light, light, then heavy at a natural pace; no press is dropped, the heavy plays as soon as
      the second light ends. A dodge, a block or getting staggered cancels a queued press.
- [ ] Impact feel: hits spark orange and punch the FOV for a frame, heavies shake harder; blocks spark blue; a parry
      throws a white ring and freezes the frame; a guard break scatters orange shards; a dodge leaves a cyan
      after-image; explosions shake by distance. Too much or too little? (Config.Impacts)
- [ ] Hitting a dummy or hostile thuds and flashes it red; parry (F just before impact) clangs and flashes white.
- [ ] Guard break (blocking too long) plays the deep crack; posture bar empties.
- [ ] Flicker (E just before your hit lands) ticks; three chained = BLACK FLASH banner, red shockwave, boom.
- [ ] Dodge (Q) has i-frames (longer when you dodge sideways); feint (Z) cancels a swing; sprint (Shift) drains stamina.
- [ ] Launcher: light, light, then heavy on a Raider sends it up ("LAUNCHED", a yellow streak); hits while it is
      airborne pop it back up ("AIR x2...") and hurt more; it lands stunned. A Brute cannot be launched mid-swing
      (hyperarmor); players are never launched. Does the rhythm read? Too floaty or too short?
- [ ] Enemy Step: dodge (Q) next to a launched hostile hops you up and refunds stamina ("ENEMY STEP").
- [ ] A hostile staggered during its wind-up loses that strike (the red glow ends with no hit).
- [ ] Equipping a weapon from Tab puts its model in your right hand; fists show nothing. Check each: pipe club,
      rebar blade, shock baton, scrap spear, sledge, arc pistol. Note any that point the wrong way or float.

### Traced blades (Mordhau-style swings)
- [ ] A swing only hurts where the weapon actually passes: stepping back out of the arc, or ducking under a high slash
      with a dodge, makes it miss. The body flinches away from the point the weapon touched (a hit on the right
      shoulder turns it left; a high hit snaps the head back), not straight back.
- [ ] A hit bites: the swing freezes for a split second at the contact, sparks fly from the contact point.
- [ ] Enemies' swings work the same way on you: their weapon arm follows a visible arc and you are pushed from where it
      landed.
- [ ] Two weapons meeting mid-air (you and an enemy swinging at each other at range) clang, spark, and both swings
      stop with a short recovery; neither lands. "CLASH" shows.
- [ ] Swinging into a wall stops the blade with a glance (sparks, short recovery). Swinging through a streetlight,
      crate or breach point still breaks it.
- [ ] Each weapon family swings its own arcs: blades right-left-right-diagonal, blunt/batons right-left-overhead,
      hammers right-overhead, spears thrust-thrust-slash-thrust, fists jabs then an uppercut. Heavies use the big arc.
- [ ] Blocking needs the guard in the way (F): an enemy's blow from the front or either side (up to about 100 degrees
      round) stops on your guard with a clang and the enemy's swing ends there. A blow from behind lands even with F
      held. With two enemies swinging at once, the guard turns to one and the other's blow gets round it. A parry
      (F pressed just before the blow) only works if the guard meets the blade too. Fists cover with the forearms.
      Say if a blow you could see coming went through a guard that looked like it was in the way.

## Endeavor: inventory (Tab)
- [ ] Tab shows a grid (pockets 6x4 without a pack). Items are coloured blocks sized by footprint: materials 1x1 stacking
      to 20, a pipe club 1x3, a sledge 2x4, vests 3x3, sheet metal 2x1, a satchel 2x2. Stacks show their count, gear its
      condition %. Worn/held items have a green bar.
- [ ] Blocks show the item as a small 3D model (scrap pile, wire coil, medkit, the actual weapon or armor piece);
      stacks of 2+ show two copies, 10+ three. Icons may take a few seconds after joining to appear.
- [ ] Drag a block to move it; press R while dragging to rotate; drop onto a same-item stack to merge; a drop that
      overlaps or leaves the grid snaps back. Dropping outside the grid drops the stack at your feet ("Dropped gear").
- [ ] Hovering a block shows a tooltip: name, count, footprint, weight each, condition, and a pack's grid and carry.
- [ ] While dragging, the cells under the ghost tint green where the stack would fit and red where it would not
      (overlap, outside the grid, or an illegal move such as container to vault).
- [ ] Click a block for actions (Use / Equip / Wear / Drop / Drop 1) and its size and weight.
- [ ] Looting is a search: X on a crate, stash, corpse or salvage opens its own grid beside your pack. Drag items into
      your pack, double-click to quick-move, or Take all. The container closes and vanishes when empty; what does not
      fit stays in it ("No room in your pack for the rest"). You must stay within reach to take.
- [ ] Searching takes time: blocks start as dark "?" shapes and reveal one by one (big items slower, about half a
      second each plus a bit per cell); walking away stops the search where it was and reopening resumes it. The
      header shows "searching n/m", then the container's total weight once everything is found. Hidden items
      cannot be taken, by drag or Take all.
- [ ] Crafting into a full grid drops the result at your feet.
- [ ] Double-click moves a stack between your pack and the vault when the hideout panel is open.
- [ ] Craft a Satchel (4 cloth, 1 scrap), click it, Wear: the grid becomes 7x5 and the satchel leaves the grid. Rucksack
      9x6 and Frame Pack 11x7 likewise. "Take off" shrinks the grid; anything that no longer fits spills at your feet.
- [ ] Sort (Tab header) repacks the grid biggest-first without losing anything.
- [ ] At the bench (O) the worn pack has a +1/+2/+3 row: each upgrade adds a row to the grid and 5 carry
      (+1: 4 cloth 4 scrap; +2 needs a Forge like other gear).
- [ ] Weight shows as "Weight x / carry"; over the carry limit (15 pockets, 25/40/60 packs) you walk at 60% speed and
      stamina costs more; the row turns red and says OVERWEIGHT.
- [ ] Hideout vault (O) is a grid too: 6x4 at Tinkerer, 8x6 Workshop, 10x8 Foundry. Drag a stack from your pack onto
      the vault grid to store it, from the vault onto your pack to take it, within the vault to rearrange (R rotates).
      The server places stored items; a full vault refuses and says so.
- [ ] Build Shelving (20 scrap, 6 sheet metal) up to three times; each level adds two rows to the vault grid.

## Endeavor: worn gear
- [ ] Wearing armor from Tab shows it on your body: helms on the head (Scav cap with goggles, Plated with a red slit,
      Arc hood with cyan lines), vests on the chest (Scrap plates, Riot plate with collar, Conduit harness with a glowing
      core), greaves on both thighs. Unequipping removes it. Other players' gear is visible too.
- [ ] Cybernetics show: optics on the face, Servo Arm / Arc Gauntlet on the left forearm, cores on the upper back.
- [ ] Nothing floats off the body or clips badly through the head; say which piece if one does.

## Endeavor: cybernetics (the whole body)
- [ ] Tab: a cybernetic in your pack has no Wear button in the field; the tooltip/row says it is ripped in at an Autonet.
- [ ] Hideout (O): build the Autonet module (6 sheet metal, 10 wire, 3 battery, 2 glass); a red-lit table appears.
      The arena has one beside the Cybernetics Bay (which now hands out two of each arm and leg piece).
- [ ] X on the table: "On the Autonet"; Tab now shows Rip in / Rip out on cybernetics. Arm and leg pieces show
      Rip in L and Rip in R. Walking away from the table (about 12 studs) takes the buttons away.
- [ ] Rip one in: a third of your max health goes at once, you are held in place about 4 s with the screen whiting
      at the edges and the camera shaking, "RIPPING" over you, then it is in. A swap costs and takes twice as much.
      Getting hurt during a rip cancels it (the cost stays). Fighting (recent combat) refuses the table.
- [ ] L loadout: eight slots (Eyes, Ears, Nose, Core, Left/Right arm, Left/Right leg), each "flesh" until filled,
      and "Body: N% metal". Two Servo Arms need two in the pack; the row says "in you (left arm, right arm)".
- [ ] Implants show on the body for everyone, using the generated implant meshes (a Servo Arm's upper arm,
      forearm and hand replace the flesh; optics, ear pods, nose pieces and cores sit on the head and chest).
      If a mesh fails to load, that piece falls back to a plain metal shell with a lit seam. Say which look wrong.
- [ ] Audio Pickup (ears): a moving raider behind you or behind a wall puts a pip on the ring around the screen
      centre pointing at it; it goes quiet when the raider stands still or you can see it.
- [ ] Chem Sniffer (nose): loot containers within ~45 studs get a green dot through walls. Blood Tracer: hurt a
      raider below half health and it gets a red dot too.
- [ ] Strider legs: faster walk. Piston legs: noticeably higher jump. Two Servo Arms: the heaviest debris lifts
      without the Strength requirement.
- [ ] Fill all eight slots: "Body: 100% metal", a lore line, and chat comes out flat and capitalised ("lol I'm sooooo
      done!!" becomes "I AM SO DONE.") in grey-blue with a terminal-style bubble. Rip one out: the voice returns.
- [ ] Old characters: an Optic implant is now in Eyes, an Arm implant in the Right arm.

## Endeavor: enemy spacing (ideas from KrugKrew's sword-fighting AI)
- [ ] Raiders, Shockers and Rival conduits read your swing: as you wind up, some of the time they slip sideways out of
      your reach after a short reaction (Rivals most often and fastest, Raiders least). A feint baits that step back.
- [ ] Your recovery after a swing (or a stagger) is their opening: they come straight in.
- [ ] While their own attack is on cooldown they circle you, facing you, instead of standing still, and switch
      direction now and then. A wall in the way makes them circle the other way.
- [ ] Hold a guard and they sometimes circle it for a moment instead of swinging into it.
- [ ] Charge a Shocker or a Rival and it gives ground with a sidestep.
- [ ] Badly wounded (under about a third of their health), they keep outside your reach and only come in on an opening.
- [ ] Brutes and Wardens don't back off at all: they walk through your swings (hyperarmor).
- [ ] Packs still take turns: only one swings at you at a time.

## Endeavor: enemies and rigs
- [ ] The city has standing hostiles: Raider packs in the Transit Hub, mixed packs (Shockers, Brutes) in Corp Plaza and
      the Sprawl, tougher packs and sometimes a Warden in the Blackout Zone. They wander near where they spawned,
      chase on sight and come back a couple of minutes after dying.
- [ ] Mannequins on the magenta pads by the test armory: Raider, Brute, Shocker, Warden. Limbs in the right place
      (left arm on the character's left), idle animation playing, weapon in the right hand.
- [ ] Groups take turns: with three raiders on you only one winds up at a time; the others hold a ring a few studs
      out, circling and spreading apart, and step in when it is their turn. Can you fight a pack now?
- [ ] Hostiles path around walls and props instead of pushing into them, jump when stuck, and walk back to their
      post if you lead them too far (about 110 studs).
- [ ] Hostiles bark: a shout when they first spot you, another on each attack windup, a death cry. Raiders shout,
      Brutes roar low, Shockers crackle, the Warden sounds a horn.
- [ ] Live hostiles walk with moving legs, telegraph attacks, and die with gore (dismemberment, pools, corpse stays).
- [ ] Loot looks right: caches and supply drops are olive crates with a hazard stripe, vault caches dark with a cyan
      lock, remains/spoils/salvage a canvas stash bag; the prompt still works on each.
- [ ] Corpses can be looted; your own corpse after death cannot be looted by you for 60 s.

## Endeavor: destruction and salvage
- [ ] Props break (barrels, crates, signs, terminals, vending machines, window panes) with the right crunch
      (glass, wood, metal) and drop salvage chunks.
- [ ] Grab a chunk (G), charge and throw; a thrown chunk can be caught with G within 0.25 s of impact ("CAUGHT").
- [ ] Explosions (grenades, barrels) boom, push, and breach lockup doors by tier.
- [ ] Buildings come from the kits (five district styles, intact and collapsed variants); props show A/B/C wear.
- [ ] After a dematerialize cycle the world returns in a different condition.

## Endeavor: random events (every 1 to 2.5 minutes once the world is open)
- [ ] Nothing is drawn through walls: no floating diamonds or distances. Walking up to a marked place (a Neural Net
      terminal, the Blackout Gate, a supply drop, a Warden, a dead drop, your salvage cache, the next route stop, a
      site) shows its name in the banner at the top of the screen for about 4 s.
- [ ] A place's banner (marked places, districts, frontier regions, sites) shows once, then not again for 5 minutes
      even if you walk out and back in; another place's name still shows.
- [ ] Nameplates only show within about 70 studs and not through walls.
- [ ] Supply drop: announced, a glowing crate lands; opening takes 3 s.
- [ ] Raider ambush: "Raiders have found you", 2 to 4 hostiles close in.
- [ ] Blackout: the city goes dark for a minute or two (neon stays), Shockers spawn; light returns afterwards.
- [ ] Warden patrol: announced by district; a Warden walks there and drops Supply loot.
- [ ] Salvage cache: intact props appear near you to break for salvage.
- [ ] Dead drop: a purple stash at a numbered hideout site, announced to everyone.
- [ ] Quests cycle through: scrap run, raiders, medkit, bounty, survey, brute, raid, wrecker (break 10), catcher,
      black flash, tap in (deploy to the Front), shockers. Completing one assigns the next.

## Endeavor: the Crossroads (the city's heart)
- [ ] The centre of the city is no longer the test arena: it is the Crossroads, where the four districts meet. A ring
      road, a 46-stud obelisk with a yellow seam lit from below, a collapsed interchange (one span up on pillars, one
      fallen at an angle, a stub), wrecks and rubble, two caches under the span, two spawn pads, and a standing pack.
- [ ] Walking into it banners "The Crossroads - danger: Medium"; it counts for the Survey quest.
- [ ] The Pit and the Test Armory still exist, 3000 studs east off the map on their own slab; F2 "Go to: Armory" gets
      there and back ("Go" on any district). Nobody spawns there any more.

## Endeavor: the megacity (the industrial ring, green pockets, smog)
- [ ] Walk out of the core city east, west or south: the ground goes on into seven new districts, each with its own
      banner as you cross in (map: docs/maps/world_map_megacity.png). Roads run along the core's sides and the
      south artery, with streetlights and wrecks.
- [ ] The Stacks (west, north half): smokestacks pouring dark smoke, tank farms with ladders you can climb, flare stacks
      burning, pipe racks with a walkway on top, one giant stack by the plaza with a red light on top.
- [ ] Slag Flats (west, south half): glowing green pools. Standing in one hurts and tints the screen green; stepping
      out clears it. Slag heaps, dead cranes, conveyors, a tipped giant ladle glowing orange by the plaza.
- [ ] Pylon Fields (east, north half): power lines on lattice pylons, fenced transformer yards (one sparks), cooling
      towers steaming, a blue coil spire by the plaza. Mostly Shockers here.
- [ ] The Hab Blocks (east, south half): huge apartment blocks on stilts with neon floors and signs; market stalls in
      the shade under them; low terrace blocks with a ladder up and skybridges between their roofs; a very tall
      spire block with a pink crown.
- [ ] Scrap Sea (south-west): junk mountains you can climb, walls of crushed cubes, magnet cranes with a car hanging.
- [ ] The Foundry (south): furnace halls you can walk through (molten channel down the middle, a catwalk with a
      ladder), blast furnaces with a glowing taphole, ore piles and rails; the mother furnace by the plaza. Brutes.
- [ ] The Sumps (south-east): islands between sunken canals of sludge, bridges between them. Fall in and it burns;
      a ramp in each stretch lets you climb out. Stilt shacks, pump houses, outfall pipes, a water tower by the plaza.
- [ ] Each new district has a Neural Net terminal by its plaza, caches that refill, a locked building with a breach
      door (the Foundry also a red Sealed one), and its own pack of hostiles.
- [ ] The edge: a wall of dark megablocks with lit windows closes the map. Past it the skyline goes on into the smog:
      huge dark towers and a few chimneys smoking far away. You cannot reach or touch them.
- [ ] The air: thicker, browner smog in the Stacks, Foundry and Scrap Sea; green-tinged over the Slag Flats and the
      Sumps; ash drifting in the air there; grey ash north of the wall. It blends, with no text.
- [ ] Green pockets (no banner text explains them): The Last Garden (a broken glass dome full of trees, flowers and
      a pond, between the Foundry and the Sumps), The Rootwork (one huge old tree in a ruined courtyard, glowing
      caps in its roots, between Scrap Sea and the Foundry), Fernwell (a spring with ferns and a shaft of light,
      inside the Hab Blocks). Inside one the air clears, pollen and fireflies drift, and after about 8 seconds
      without being hurt your health slowly comes back. No hostiles settle there (they can still follow you in).
- [ ] North of the wall the valley is mostly dead now: grey ground, dead trees, rusted tanks and toppled pylons;
      only rare glades and the meadows around Verdant Reach are still green.
- [ ] Performance: walk the whole ring and say if any district drops your frame rate.

## Endeavor: north of the wall (the frontier)
Maps: `docs/maps/world_map_seed7919.png` and `world_map_seed23757.png` (two rolls). The valley is a 9x8 grid of
200-stud chunks dealt by a seed each server: the Reach, the sites, the hairpins, the trail and the checkpoints all
move; the city and the scarp overlook stay put. The server's seed is printed in the F9 log ("[Frontier] seed ...").
- [ ] Two servers (or a server restart) give a different valley: the Reach somewhere else, sites in other cells.
- [ ] The route north is marked by place, not beacon: walking up to the next stop ("Route north 1/N: Rail Yard")
      banners its name; standing at it banners "Checkpoint 1/N" and the next stop takes over to the next one (Sprawl Market, Canal Bridge, Blackout Toll,
      North Gate, Scarp Overlook, Second Hairpin, Scarp Foot, then rolled valley stops such as Valley Ford, Fallen
      Bridge, Dead Crossing, Burnt Clearing, Stone Steps, then Reach Gate, Verdant Reach). It is never a straight line.
- [ ] Chunks read as places: forest (dense trees), glade (open middle, fallen logs, flowers), boulders (rock field on
      bumpy ground), ruin (two collapsed Sprawl buildings and a yard of breakable props), marsh (a pond in a hollow,
      dead trees), crater (a bowl ringed by scorched rocks with "Blast Remains" loot in the middle), meadow (flowers
      around the Reach). The border cells are the peaks.
- [ ] Each checkpoint has a numbered sign on a post with an orange light, a barricade of breakable props facing the
      way you come, and a pack behind it that gets nastier north of the Blackout Zone (Brutes, Shockers, scaled).
- [ ] The North Gate (x 120, past the Blackout Zone) leads to the Scarp Overlook: a railed deck and a "CITY LIMITS -
      VERDANT REACH 1.2 km" sign, with a view down over the valley. A boss Warden named Gatekeeper holds it.
- [ ] Banners: "The Scarp - danger: High" past the wall, "The Valley", "The Ridge - danger: Severe" in the mountains,
      "Verdant Reach - safe haven" inside the hedge.
- [ ] The switchback road zigzags down the cliff face: asphalt with a faded centre line, hazard lamps (half dead),
      wrecks on the verge, dead trees and boulders between the hairpins. The ground under it is flattened to the road.
      An ambush pack waits at the second hairpin, another at the foot.
- [ ] The valley is forest (trees you can walk between, rocks on the slopes) on smooth terrain; a dirt trail winds from
      the scarp foot to the Reach's south gate with Shockers at the ford and a pack at the gate.
- [ ] Verdant Reach: hedge ring with a gate where the trail arrives and one opposite, sand paths (cross + ring), glass greenhouse domes with pink
      grow light, solar towers, planter beds, trees, warm lamps. The green ring at the centre is the market.
- [ ] Inside the green ring nobody can hurt you and you cannot hit anyone (PvP and hostiles both). Leaving it, you can.
- [ ] Trader counter (X "Browse wares") opens the Verdant Market panel: prices in war credits (the Front's pay). Buying
      with too few credits warns; with enough it takes the credits and the item lands in the pack (overflow drops).
      Stock: Medkit, Ration, Arc Cells x5, Pipe Grenade, Breaching Charge, Rucksack, Frame Pack, Arc Pistol, Plated
      Helm, Servo Greaves, Reflex Optic, Audio Pickup.
- [ ] Reaching the Reach completes the "Northbound" quest when it is active.
- [ ] Ring sites, found by walking within 150 studs (banner; remembered even after permadeath): Ridge Watch
      and Logging Camp (encampments: tents, campfire, fence barricade, a stockpile crate), Hunter's Shack and Pump
      Station (concrete huts with a store crate), Signal Mast (70-stud mast with a red beacon on the mountain, relay
      vault), Crashed Dropship (hull, broken wing, fire, cargo + pilot's locker, a boss Warden "Pilot"), Old Mine
      (timbered tunnel into the mountain with lamps, vault at the end + a miner's cache).
- [ ] Relic sites' containers hold cybernetics, armor and weapons the city rarely drops (and one guaranteed: Echo Array,
      Conduit Harness, Overclock Core); emptied containers refill after 10 minutes.
- [ ] Site guards return to their posts 4 minutes after dying.
- [ ] Chunk encounters (most valley cells roll one; F9 log line "[Frontier] encounters rolled"): an **ambush** springs
      with an "Ambush!" banner when you walk into its cell, hostiles closing from behind and beside you, and does not
      spring again for 5 minutes; a **patrol** (2 to 3 bodies) walks a loop through its cell and the neighbours and only
      stands up once you are within 420 studs; a **nest** is three Shockers around a "Shocker Nest" stash; a **bounty**
      is a named, oversized Brute (Hollowjaw, The Culler, Ten-Ton Vey, Rebar Saint, Mother Gravel) that drops a
      "<name>'s Hoard" crate of relic-table loot and is announced to everyone when it falls.
- [ ] Encounters nobody is near for 90 s stand down (their bodies vanish) and wake again when someone returns.
- [ ] Dev panel (F2): "North" row (Scarp, Hairpin, Reach) and "Sites" row (Ridge, Mast, Mine, Ship) teleports.
- [ ] Nothing falls through the terrain: walk the switchbacks, the trail and a mountain slope.
- [ ] The valley is dressed with real models: low-poly pines and broadleaf trees of varied size, bare dead trees on
      the scarp and in marshes, faceted rocks, canvas ridge tents at the camps, glass geodesic domes with white ribs
      and a door in the Reach, solar towers with a tilted blue panel. Trees stand on the ground, not in it or above it.

## Endeavor: the hideout computer (contacts, contracts, rival crews)
- [ ] Three contacts stand in the world with a Talk prompt (X) and cannot be hurt: the Broker by the trader in the
      Verdant Market, the Fixer under the Crossroads span, the Dealer on the Scarp Overlook deck (the Gatekeeper's
      ground). Talking banners their line; the first time also "RAIDS/HOUSE/MARKET unlocked on your hideout computer".
- [ ] Hideout module "Computer" (4 Battery, 12 Wire, 3 Glass, 4 Sheet Metal): a terminal shell with a green screen in
      the compound; "Log in" (X, members only) opens the computer panel; locked apps read "locked: find the Broker".
- [ ] RAIDS: a contract per frontier site ("Clear Ridge Watch (Encampment)", needs every guard there), one per named
      bounty, and the Blackout raid; Accept (two held at most), Drop. Kills at the site count ("Clear ...: 3/5");
      the last one pays credits + items with a banner, and everyone sees "<you> completed a contract".
- [ ] HOUSE: material lots (scrap, sheet, wire, cells, powder, glass, cloth) delivered to the pack for credits.
- [ ] MARKET: cybernetics, riot plate, a sledge and breaching charges at black-market prices.
- [ ] Rival conduit crews (2 crews of 3, purple-grey raider rigs named Rival, rebar blades) walk between the frontier's
      sites and fight whoever they meet. Killing one drops rival loot and may put "Rival intel: <contract>" on your board
      even without RAIDS.
- [ ] The first log-in reads "> INIT 1/1 . . . STACK READ . . . RESIDENT" and the panel's second line "> STACK: RESIDENT".
      Nothing explains what that means.
- [ ] Before the upload, dying wipes what the computer knew (contacts met die with the body) and the death screen ends
      "> NO STACK . . . NO RECOVERY". After it, "> STACK RESIDENT . . . REBOOTING" and contacts, contracts and the archive
      survive. Tapping in to the Front shows "> LINK: RECRUIT STACK . . . OK". Meeting a contact: "> RAIDS: ONLINE".

## Endeavor: the cycle and the clues
- [ ] Every hour (10 minutes while Dev is on), with no countdown text: debris flickers for a minute, colour drains
      over the last 5 s, then a second of white: broken props, breaches and structures are back, loose remains and
      dropped gear nobody looted are gone, woken valley encounters are gone. Nothing announces it. You stay
      where you stand with what you carry; the hideout is untouched. F2 "Cycle: Run now" does it on demand.
- [ ] After a cycle the contacts have moved: the Broker to one of three spots in the Reach (by the trader, inside the
      gate, by a dome), the Fixer (under the span, Transit Hub plaza, Sprawl plaza), the Dealer (overlook deck, second
      hairpin, scarp foot). Their Talk line changes with the cycle; a few lines slip.
- [ ] Fragments lie at anomalies: a glitching cube, a flickering silhouette, a sign that reads wrong (they stutter
      in and out). "Read" (X) shows the text on screen for 12 s and files it in the ARCHIVE app on the computer.
      Hour Zero and Lamp Count every cycle; the Ledger, the Gatekeeper and the Dispatch on even cycles; Seed Packet
      and Uplink every third; The Door every fourth. A fragment whose prerequisites you have not read is invisible to
      you and "means nothing to you. Not yet." A nose implant scents fragments.
- [ ] The archive survives permadeath and lists fragments in the order read.

## Endeavor: hideouts and raids
- [ ] Claim a site, open the bench (X). Bench model matches the tier (Tinkerer planks, Workshop steel, Foundry chrome).
- [ ] Build Vault, Walls, Bunks, Generator, Turret, Forge, Medbay: each shows its model; prompts still work on them.
- [ ] Walls are scrap panels with a hazard stripe and razor coil, the gate has a frame with a lamp; the gate panel
      still breaches by tier; vault can be stripped by a raider.
- [ ] Blackout Gate is a dark arch with red seams; the raid arena has ribbed concrete walls and red-banded pillars.
- [ ] Raid arena: waves spawn, rewards at the vault, extraction works.

## Endeavor → Front
- [ ] Neural Net terminals are dark cabinets with a cyan pulse either side of the purple screen.
- [ ] Neural Net terminal (X) plays the uplink sequence and teleports to the Front (needs the Roblox app or
      "Open from Roblox", not Studio Play).

## Front
- [ ] Deploy from the locker with a kit; spawn on solid ground. Your faction's base (in the rear): a hollow concrete bunker
      with its door toward the front line, a flag in your faction's colour, and a locker terminal (X opens the app).
- [ ] Your rifle or pistol shows in your right hand (AKM, M16A1, SKS, M14, Mosin, Makarov, M1911); switching (1/2)
      swaps the model; other soldiers' guns are visible too. Note if the barrel points the wrong way or the gun floats.
- [ ] Flak vest / steel plate carrier show on the torso and the steel helmet on the head of anyone wearing them.
- [ ] Soldiers hold their rifle with both hands (not arms hanging); each shot kicks the arms; reloading (R) drops the
      left hand to the magazine and brings it back.
- [ ] Sectors have farmhouse/hall buildings, sandbag nests, trucks, tank traps, ammo crates. No floating or sunken props.
- [ ] Explosives degrade buildings through four stages (intact → damaged → ruined → rubble).
- [ ] Shots crack nearby, roll in the distance; dry click on empty; rack (T) clicks; impacts puff dirt or blood.
- [ ] Dig (F) makes a foxhole with a thump; sandbags (V) stack a low wall with the mesh on it.
- [ ] Artillery (K): warning, then whistle about two seconds before the shells land.
- [ ] Wind with distant guns is audible as ambience.
- [ ] The hill is marked by a column of yellow light from ground to sky with the beacon on top; it moves with the hill.
- [ ] Hill moves, tickets tip the scales HUD, income only while deployed.
- [ ] Kills show in a feed at the top right (last five, fading after 7 s); your own death still banners.
- [ ] Recruit death drops damaged gear that anyone can loot; conscript bodies give nothing.

### Front open world (2026-11-10; map of one roll: docs/maps/front_world_map.png)
- [ ] The Front is a big terrain world now (about 2,000 x 1,200 studs inside the walls): 7 x 5 sectors of 200 studs
      between two rears, rolled fresh each server (F9 Server log: "[Front] world seed ...").
- [ ] Every sector has a crest: a pale mound of calcified clone bodies (helmets, reaching arms, rifles sticking out).
      The hill's yellow light column stands on the crest of the hot sector.
- [ ] The Spine: a long pale ridge of the dead runs north-south down the middle column, with low saddles to cross at.
      Shorter broken ridges stand between the other columns.
- [ ] Both outer columns are each faction's line: one long zigzag trench down the whole map, wire in front of it, a
      field gun behind it. Trench sectors in the middle have two trench lines either side of their crest.
- [ ] A sunken canal with brown standing water crosses west-east; three fords let you wade across.
- [ ] The old highway (dark asphalt) runs from base to base. Village sectors have 5-7 buildings, Works sectors have
      halls, ruined brick chimneys and a leaning pylon, Deadwood is a forest of dead trees and stumps, Craters is
      churned mud with flooded shell holes.
- [ ] Somewhere in the middle columns one sector is still green: grass and a living tree on its crest.
- [ ] The map ends in tall pale cliffs (the outer barrows); you cannot walk past them. Far beyond them, giant
      smokestacks smoke on the skyline.
- [ ] You deploy from a sandbagged dugout one sector behind the hill on your side (Union west, Pact east), facing the
      fight; when the hill is on your own line you deploy at the base.
- [ ] A recruit's body turns into a pale calcified figure where it fell about 45 s after death. Every 4 deaths in a
      sector the crest grows: dust breathes off it and the ground groans.
- [ ] Ash falls around you; guns flash on the horizon now and then, sometimes with a far boom. The light is a brown,
      drained overcast.
- [ ] Foxholes (F) dig into the terrain wherever you stand; sandbags (V) sit on the ground on slopes too.
- [ ] Frame rate with many players stays playable (report your FPS with Shift+F5 if it drops).

### Front: the first link (stasis tank, barracks, simulation) (2026-11-10)
Your first join of the Front plays this once (while Config.Dev.Enabled is on it plays on your first join of each server,
and F2 skips to the next stage).
- [ ] You wake in black, then jolt awake in a glass tank of green fluid: the view darts around in a panic, blurred and
      tinted, bubbles rising past your face, a heartbeat thudding. Two other tanks hold dark, unfinished bodies.
- [ ] A few seconds in, the view cuts in quick white-framed flashes to places on the battlefield (the memories), then
      whites out and settles; "> STACK SYNC . . . 100%" and "> RECRUIT ### . . . RESIDENT" type out at the bottom.
      After that you can look around the tank yourself.
- [ ] The fluid drains away (gurgling), you settle onto the tank floor; the cables on your back let go with a hiss and
      clacks and fall; the floor slides open and you drop down a lit steel chute into a barracks.
- [ ] The barracks: bunks at the back, a sealed blast door with a red lamp, and your kit laid out on benches, a rifle,
      a pistol, a vest on a stand, a helmet, an ammo crate. X takes each one ("> SUPPLY . . . n/5"); your HUD shows them.
      With an empty locker it is your faction's issue kit; with an order in the recruit app it is your ordered gear.
- [ ] Once everything is taken the door lamp turns green, the room stutters into static and whites out, and you
      stand in a dark wireframe city: glowing cyan blocks on a grid, a wall of light at the edge.
- [ ] Drill 1 RANGE: six white figures in the open; shoot them (LMB, aim RMB, reload R, selector B).
- [ ] Drill 2 BREACH: three figures sealed in a block bunker; break in (a frag, G, or enough rounds) and drop them.
- [ ] Drill 3 ASCENT: climb the block steps to the green beacon: sprint (Shift) and pull yourself up a ledge
      (Space at a wall up to one block high).
- [ ] Drill 4 CONTACT: five red figures walk in through the streets and shoot back; walls stop their shots; dressing (H),
      lean (Q/E). If they "kill" you, the screen flashes red ("> DESYNC . . . RELOAD") and you start the drill over.
- [ ] Drill 5 FIRE MISSION: look at the tall tower and call artillery (K); the shells take its base out and it falls
      apart block by block.
- [ ] Everything in the city breaks: blocks shatter into cyan shards with a glassy crunch, the column above a broken
      block falls, a building whose base is half gone collapses. Frags and dressings refill in the simulation.
- [ ] "> SIMULATION . . . COMPLETE", a white-out, "> LINK 1/1 . . . FRONT", and you stand at your dugout with full
      magazines, the Front's normal light and ash back.
- [ ] On the Front: Shift sprints (no firing while sprinting), Space at a wall pulls you up onto ledges.
- [ ] If you die later, the issued kit is not dropped as loot. Leaving during the intro gives ordered gear back to the locker.

### Front: clean screen, stances, Metal Gear handling (2026-11-11, Front v26)
The screen:
- [ ] Bottom right shows only a big rounds number, the magazine size, the fire mode and one small pip per spare
      magazine. The weapon's name shows for a moment when you switch (1 / 2), then fades.
- [ ] No list of gun parts on screen. Hold Y: a small panel shows the five parts, vest and helmet as thin bars. A jam
      shows the same panel for three seconds and a red "JAM [T]" above the rounds.
- [ ] Bottom left: a thin health bar, a stance stroke (tall, short, flat) and three small icons with numbers
      (grenades, dressings, sandbags).
- [ ] Top: one thin two-colour bar for the scales, a hairline under it that fills while a side holds the hill, and one
      small dim line (sector, head count, time). The old long HILL sentence is gone.
- [ ] The centre is a small dot; on the sights (RMB) it shrinks to a fine dot. Machine lines are smaller.
Stances:
- [ ] Tap C: you crouch (the view drops, you walk slower). Tap C again or press Space: you stand.
- [ ] Hold C: you go prone (the view is near the ground, you crawl). Space or a tap on C: up to a crouch.
- [ ] Sprint (Shift) and tap C: you dive forward and land prone.
- [ ] Prone, tap Q or E: you roll to that side.
- [ ] Crouched and prone shots group tighter and kick less. Other players see your body crouch and lie down, and
      shots at where you stood pass over you. In the simulation the hostiles hit you less when you are low.
- [ ] Shift while low: you stand and run. You cannot jump while crouched or prone.
Controls and gunplay:
- [ ] RMB snaps to the sights fast (a pistol faster than a rifle); walking with the sights up is slow and level.
- [ ] Q / E lean: the view moves to the side and tilts. Next to a wall or corner the lean goes further, past the
      edge, and your shots start from there.
- [ ] Crouched behind low cover (sandbags), hold RMB: you rise over it to aim; let go: you drop back.
- [ ] Tap R with a half-used magazine: a fast reload, and the spare pips drop by one (the old magazine is lost).
      Hold R: a slower reload that keeps it (the pip count stays the same).
- [ ] Hold Z: binoculars. Hold an enemy (or a simulation hostile) in the centre for a moment: a red diamond marks it
      for about nine seconds, for your whole side, also through walls. LMB does nothing while Z is held.

### Front: guns built from parts (2026-11-12, Front v31)
Open the recruit app (M at the base, or the locker) and look at the weapons list.
- [ ] New guns are in the list: AK-47 (Pact), M1 Garand (Union), G17 (the Glock 17) and Service Revolver (both sides).
- [ ] Deploy with an AKM, AK-47, M16A1, M14 or M1 Garand: the rifle in your hands is the new detailed model (separate
      receiver, barrel and muzzle device), it sits in the hands the right way round and the hands are on the grip.
- [ ] The AK-47 has wood furniture and a plain muzzle nut; the AKM has the slanted muzzle brake.
- [ ] The M1 Garand holds 8 rounds of 7.62x51 (the M14's round), fires one shot per pull and has no magazine under it; the M14 has a box magazine.
- [ ] On one of those five rifles, buy "Short barrel", deploy: the barrel is visibly shorter, the muzzle device sits
      at its new end, shots spread and kick a little more and are louder.
- [ ] Buy "Long barrel" instead: visibly longer, shots group tighter.
- [ ] Mount a suppressor: it sits on the end of whichever barrel is fitted. Mount a scope: it sits on top of the
      receiver. Mount the foregrip: it hangs under the barrel.
- [ ] A mounted attachment's button reads "Remove"; pressing it takes the part off and the standard barrel returns.
- [ ] The M1911, Glock 17 and Service Revolver (sidearm, key 2) show the new pistol models. The revolver holds 6.
- [ ] SKS, Mosin and Makarov still show their old one-piece models (not rebuilt yet).

### Front: gun families and changing parts in the field (2026-11-12, Front v34)
- [ ] In the recruit app (M), each attachment in the locker has a "Carry" button. Carried parts show on the line
      "Carried spare parts" (at most four). "Leave" takes one off the list. You need a second copy to both mount
      and carry the same part.
- [ ] Deployed with a rifle, hold Y: above the parts bars a small list shows what is fitted, one line per slot
      (1 barrel, 2 optic, 3 muzzle, 4 grip). "+1" means you carry a spare for that slot. White = can be changed
      right here, dim = only at the barracks.
- [ ] Hold Y and press 2, 3 or 4 away from the base: the carried part goes on (the model changes), the old one goes
      in the pouch, and you cannot fire for two or three seconds. With no spare for the slot, the fitted part comes off.
- [ ] Each family has its own rule in the field. AK pattern (AKM, AK-47): scope and muzzle device. AR pattern
      (M16A1): everything, also the barrel (about seven seconds). Garand pattern (M1 Garand, M14): muzzle device only.
- [ ] Try a barracks-only change in the field (Y + 1 on an AK): the word BARRACKS flashes and nothing changes.
- [ ] Stand near your own base locker (about 40 studs): every slot can be changed, and it takes one second.
- [ ] Die: the carried spare parts are in your body's loot, damaged. Unlink: they go back in the locker.
- [ ] The Glock shows as "G17" and the Union scope as "3x scope" (model names, no maker names).

### Front: one more gun in each family (2026-11-12, Front v36)
- [ ] The recruit app lists three new rifles: AK-74 (Pact), M4A1 and M1A (Union).
- [ ] AK-74: a straighter black magazine and a long round muzzle brake. It kicks less than the AKM. The short and
      long AK barrels fit it.
- [ ] M4A1: flat top and short collapsing stock, 30 rounds. Its long barrel is the M16A1's barrel.
- [ ] M16A1: it now has its own carry handle and long fixed stock. A scope sits on top of the handle.
- [ ] M1A: the M14 in a black stock, single shots only, tighter groups. M14 barrels fit it.
- [ ] Rifle size: every parts-built rifle is now about 0.55 of its old size in the hands, close to real scale
      against the body (before, a rifle was longer than the soldier is tall). Say if it now looks too small.

### Front: single shot, semi-automatic, automatic (2026-11-12, Front v37)
- [ ] In the recruit app each gun in the locker says its kind: single shot, semi-auto or automatic.
- [ ] Single shot (Mosin): one shot, then nothing happens until you rack it with T. The selector (B) reads SINGLE.
- [ ] Semi-automatic (M1 Garand, M16A1, M1A, SKS, the pistols): one shot for each click, no racking. Holding the
      button fires once. The M16A1 no longer has an automatic setting.
- [ ] Automatic (AKM, AK-47, AK-74, also M4A1 and M14): with B on AUTO, rounds keep leaving while LMB is held.


### Front: the view is no longer covered by the body (2026-11-13, Front v47)
Andy's report: the first-person view was filled by the inside of the coat.
- [ ] Deploy on the Front, with and without the coat. The view is clear. Looking down you see your forearms, hands
      and legs, and no chest, collar or coat.
- [ ] Crouch, go prone, lean with Q and E. Nothing of the body covers the view.
- [ ] With the coat on, do the forearms look cut off at the elbow at the edge of the screen? Say so if it shows.

### Front: fingers (2026-11-12, Front v43)
The hands in the first-person view now have a thumb and four fingers with three joints each. No pose is drawn by
hand: each finger closes until it touches the gun. Nothing was seen in game before publishing, so say what looks
wrong (a screenshot helps most).
- [ ] Deploy with a rifle and look down at the gun. The right hand wraps the pistol grip and the left hand holds
      the handguard from below. No mitten hands show.
- [ ] Stand without aiming. The right index finger lies straight along the side of the gun, off the trigger.
- [ ] Hold RMB to aim. The index finger moves onto the trigger. Fire: it stays there, and goes back off the
      trigger a moment after you stop aiming.
- [ ] Switch to the pistol (2). Both hands wrap the grip, the left around the right.
- [ ] Tap R, then R. The left hand goes to the magazine and its fingers close on it, then return to the gun.
- [ ] Empty the M4A1, reload, press T. The left hand's fingers take the charging handle.
- [ ] Do the hands match the body? Bare hands on a conscript, gloves with the full kit, steel with a cyber arm.
- [ ] Do the wrists join the sleeves cleanly, or is there a gap or a twisted forearm?
- [ ] Do any fingers pass through the gun, or float off it?

### Front: the gun is worked step by step (2026-11-12, Front v42)
Every step of handling a gun is its own press, on two keys: R works the magazine, T works the action. Nothing racks
the gun for you any more. This replaces the two reload lines in the v40 list below. Nothing was seen in game before
publishing: say what looks or feels wrong.
- [ ] With rounds left, tap R. The magazine drops out of the gun and falls to the ground. The gun stays tipped
      with an empty well, the counter shows "--" and the screen says NO MAGAZINE [R]. Nothing else happens.
- [ ] Tap R again. A fresh magazine comes up from the belt, stops just short, is driven home with a jolt of the
      whole gun, and the hand tugs it once. There was a round in the chamber, so you can fire at once.
- [ ] Hold R instead of tapping, with rounds left. The hand pulls the magazine out and puts it in the pouch (slower).
      Tap R: the fullest magazine goes in, and the part-used one is still carried.
- [ ] Fire a magazine empty. The action stays back and the screen says MAGAZINE EMPTY [R]. Tap R (out), tap R (in).
      The screen now says BOLT OPEN [T] and the gun does not fire.
- [ ] Press T. On the M4A1 the hand pulls the charging handle and lets it fly; on the G17 the thumb lets the slide
      run forward with no hand leaving the gun. The gun jolts as the action shuts. Now it fires.
- [ ] Press T with a round already chambered. The round is thrown out and the next one goes in (one round lost).
- [ ] Take the magazine out and fire. The one round in the chamber fires and then the gun is empty.
- [ ] With no spare magazines but loose rounds (the "+20" by the counter): tap R (the magazine comes out and stays
      in the hand), tap R again: the rounds are thumbed in one by one and the magazine goes back.
- [ ] Jump, and land from a drop. The gun dips and comes back on its springs.
- [ ] Wait a second, then fire a burst. The first round kicks the view a little harder than the rest.
- [ ] Is two presses of R plus T too slow in a fight? Say so and the times can be shortened.

### Front: weapon animation made by code (2026-11-12, Front v40)
No animation here was drawn or recorded: every move is worked out by code each frame. Start with the G17 pistol and
the M4A1 carbine; the other guns use the same moves. Nothing was seen in game before publishing: say what looks
wrong, a short clip or a screenshot mid-reload helps most.
- [ ] Draw a gun (deploy, or 1 / 2). It comes up from below and settles a little past its place.
- [ ] Fire the G17. The slide snaps back and runs forward on every shot, the trigger moves, and a brass case flies
      out to the right, spins, bounces once on the ground and lies there for a moment.
- [ ] Fire the M4A1. The bolt carrier moves behind the ejection port on every shot and cases fly out.
- [ ] Fire the last round of a magazine. The G17's slide stays back; the M4A1's bolt stays back.
- [ ] Press R with rounds left. The gun tips, the left hand goes to the magazine, pulls it down and takes it away,
      brings a fresh one up from the belt and pushes it in. The gun bumps when the magazine seats. The left hand
      goes back to the gun.
- [ ] Press R with the gun empty. The same, and then the left hand works the action: it pulls the M4A1's charging
      handle back and lets it fly forward; on the G17 it pulls the slide back over the top and lets go.
- [ ] Press T. The left hand racks the gun once.
- [ ] Press B. The gun rocks a little as the thumb moves the selector.
- [ ] Pull the trigger on an empty gun. The trigger moves and the gun twitches with the click.
- [ ] Hold Y. The gun turns to show its right side while the check panel is up, and turns back when you let go.
- [ ] M1 Garand: the reload pushes a clip in from the top, not a magazine from below.
- [ ] Does the left hand ever stretch, bend the wrong way or pass through the gun? Say which gun and which move.

### Front: the gun floats and kicks (2026-11-12, Front v38)
First step toward the feel of the helmet-camera shooter Andy named. Nothing here was seen in game before publishing:
say what looks wrong, a screenshot of the first-person view helps most.
- [ ] Deploy with a rifle. The gun shows in front of you, low and to the right, with both hands on it: right hand on
      the grip, left hand under the handguard.
- [ ] Turn quickly. The gun trails the view for a moment and then catches up. It also drifts a little with your
      breath and bobs as you walk.
- [ ] The small dot on the screen follows the gun, not the middle of the screen. A shot goes to the dot.
- [ ] Hold right mouse. The gun comes up so that its sights (or the middle of a scope) sit in front of your eye,
      and it trails much less.
- [ ] Fire. The gun jumps back and up, twists a little, overshoots and settles. The view punches and comes back.
      The slow climb of the view stays: you pull down against it yourself.
- [ ] Fire automatic (AKM). The dot wanders with each kick, so long bursts spread.
- [ ] A flash lights the muzzle and the ground near you for an instant, and the tracer starts at the barrel.
- [ ] With a scope fitted, hold right mouse: the scope's body turns see-through (both eyes open).
- [ ] Sprint (Shift): the gun drops across your body. Raise the binoculars (Z): the same.
- [ ] Reload (R): the gun tips over and the left hand goes to the magazine.
- [ ] Crouch and go prone: the gun is steadier each time.
- [ ] Pistol: held out at arm's length with both hands.
- [ ] Things to tell me about: arms that bend the wrong way or do not reach the gun, the gun too close or too far,
      the view sitting too low on the body (it may look out from the chest instead of the helmet).

### Endeavor: the kit and two weapons (2026-11-12, Endeavor v106)
Round 2 of the reference picks. Nothing here was seen in game before publishing; a screenshot of a carried weapon on
the body helps most.
- [ ] New kit in the trader's stock (Verdant Reach) and on the bench: Tactical Vest, Duty Belt, Drop-Leg Rig, and a
      Plate Carrier (also from the armory's stores and, rarely, a sentry). Equip them from the inventory (Tab): the
      vest or carrier shows on the chest with magazine pouches, the belt shows round the hips.
- [ ] Hold one weapon, then equip a second: the first goes onto the body. A rifle, spear, club, blade or sledge goes
      across the back; a pistol or baton goes to the belt (hip), the drop-leg rig (thigh) or the vest (chest). With
      no belt or rig, a pistol has nowhere to go and goes back in the pack.
- [ ] Press 1: the hand reaches to the carried weapon and the two change places. Press 1 again to change back.
- [ ] Mid-combo: swing twice, press 1, swing again. The new weapon carries on from the next step of the chain.
- [ ] Pause for a beat between two swings of a chain (about half a second), then swing: a heavier blow.
- [ ] Attack right out of a roll (Q, then click): a quick thrust with longer reach.
- [ ] Middle mouse locks on to the enemy you face (a small diamond on it; it never shows through walls). The view
      keeps it ahead. Hold toward it and attack: you lunge in. Hold away and attack: a rising cut that lifts it.
      Middle mouse again, or losing sight of it for a second, lets go.
- [ ] Land hits: a small number counts them in the upper right corner and fades after a few quiet seconds.
- [ ] Juggle an enemy, then shoot it: each round keeps it floating a little longer.
- [ ] Wearing a plate carrier, a round of a smaller calibre that hits the chest pings off (as on a guard).
- [ ] Magazine pouches make a gun's reload quicker. With a bleed, press 2: the right treatment from your pack goes
      on (the rig or belt needs a med pouch).
- [ ] Knocked down, not dead: a blow that would kill you leaves you lying on the ground instead. You can crawl and
      you keep bleeding. Another player can hold X on you to pick you up, or hold F to finish you. After 30 seconds
      with no help you die. It happens once every 90 seconds at most; the next fatal blow inside that time kills.

### Endeavor and Front: wounds (2026-11-12, Endeavor v104, Front v39)
Round 1 of the reference picks. Every body now takes its hits part by part: head, chest, stomach, both arms, both
legs. Health still ends a life, and a head or chest that reaches zero ends it too. Nothing here was seen in game
before publishing.
- [ ] Take a few hits. A small body outline fades in at the lower left. The hit parts turn from pale to red; a part
      at zero goes dark. When you are whole again the outline fades away.
- [ ] A cut or a round sometimes starts a bleed: that part pulses red and your health slowly drops.
- [ ] Use a Bandage from the inventory (Tab) on a light bleed: the pulse stops. On a heavy bleed the bandage does
      nothing and stays in your pack. A Tourniquet stops a heavy bleed on an arm or leg; a Hemostatic Pack stops
      any bleed. A Medkit heals and also closes a light bleed.
- [ ] A hard fall or a heavy blunt hit can break a leg: a white bar crosses it, you walk slower, cannot sprint or
      jump. A Splint sets it. A broken or dead arm shakes your aim and weakens your swings.
- [ ] A leg or arm at zero (dark) stays dead until a Surgery Kit brings it back, weaker than before.
- [ ] Pain blurs the edges of the view; Painkillers clear it for a while (and let you limp faster on a bad leg).
- [ ] Stand near an explosion: the view greys and swims for a few seconds (concussion).
- [ ] A round that a guard's plate would stop, landing on you, still hurts a little (a bruise) and adds pain.
- [ ] A deep cut leaves a dark scar on that limb. Respawn after a reboot: the scars of this life are still there.
      Die for good: they are gone with the body.
- [ ] Hunger: after a long time a thin amber line appears under the body outline; when it pulses, stamina comes back
      slower, and at empty you slowly starve. A Ration Pack fills it.
- [ ] At home with a medbay, parts heal over time and a broken bone mends after about a minute and a half.
- [ ] In Verdant Reach, beside the trader, a cot with a lamp: hold X for the doctor (120 credits). After a few
      seconds everything is mended, dead limbs too.
- [ ] Fit a cybernetic arm or leg where a limb is dead: the loss ends.
- [ ] The Reach's trader sells the new items; the bench crafts Bandages, a Tourniquet and a Splint.
- [ ] Front: rounds and shrapnel wound recruits the same way. The dressing (H) goes on the worst thing first (a
      bleed, then a break); with nothing to dress it heals as before. A broken leg slows the walk and stops the
      sprint; pain or a bad arm widens the spread.
- [ ] Front: plate that stops a round still leaves a bruise and pain, until the plate is worn through.
- [ ] Things to tell me about: the outline in the way of something, bleeds too fast or too slow, heads or chests
      that end fights too soon.

## The story joined up (2026-11-10, new this round: Endeavor v80, Front v25)
Play these on the published places (Studio's Play button cannot teleport between places).
- [ ] At the bottom of the station, copying the manifest at the console also puts a "Line 9 Manifest" in your pack (Tab).
- [ ] The station lift comes up inside a freight lift in the city, not on a street: a dark cab with "LINE 9 . BAY nn"
      over the door, a tall shaft above it with a red lamp on top, and three crates stencilled STACK HARDWARE beside it.
- [ ] Every hideout site in the city has one of these lifts; the red lamps on the shafts can be seen over the roofs.
- [ ] At that bay's orange post, claim the site (X) while carrying the manifest: no scrap is taken, the crates are gone,
      "> LINE 9 . BAY nn . . . CONSIGNMENT SIGNED", and a computer stands in the new hideout. It does not use up one
      of the hideout's module slots.
- [ ] Log in at that computer (it uploads your stack), then die: you wake standing at your computer, with
      "> STACK RESIDENT . . . REBOOTED".
- [ ] Die before you ever upload (or with no hideout): the new body comes up a freight lift, at your own bay if you
      have one, else at a free bay, with a fresh manifest if you have no site (once per life).
- [ ] On the Front, at your own base's locker, hold X on "Unlink" (2.5 s): the screen goes black,
      "> UNLINKING . . . STACK RETURNING", and you arrive in Endeavor at the Neural Net terminal you tapped in from.
      The recruit's gear (guns, armor, spare magazines, frags, dressings) is back in your locker.
- [ ] Unlinking is refused away from your own locker and within 10 seconds of being hit ("> LINK HELD . . . UNDER FIRE").
- [ ] When a recruit dies, "> LINK OPEN . . . [U] UNLINK" shows until the next recruit: U takes you home from anywhere.
- [ ] Back in Endeavor: "> LINK CLOSED . . . RECRUITS LOST n . . . KILLS n . . . CREDIT +n" (what the trip cost and earned).
- [ ] The stasis tanks on the Front's first link have a plate on the lid: "LINE 9 . STACK HARDWARE . nn/40".
- [ ] Stand in a green pocket (the Last Garden, the Rootwork, Fernwell) when the hour turns: the colour does not drain
      and the white-out only grazes the screen. Remains dropped in a pocket are still there after the reset.
- [ ] New contact lines now and then (Broker about Line 9, Fixer about the Garden, Dealer about the hills), and a new
      fragment ("Pressed") that lies in a green pocket every second cycle once you have read Hour Zero.

## Known / expected
- Weapon grip angles and sound levels are first guesses: say what feels off.
- Collapsed building stumps may collide as solid hulls (MeshPart collision can't be set from scripts).
- Studio's Play button cannot teleport between places.

### Endeavor: builds (2026-11-12, Endeavor v109)
Round 5 of the reference picks. Nothing here was seen in game before publishing. Most of it shows on the loadout
panel (L), at the bottom, under STACK.
- [ ] Every new body has a batch line under STACK, like "LINE 9 . BATCH 0417 . STRENGTH +1". The attribute it names
      is that much higher than the points you spent (J). A rare batch adds to two attributes and shows in gold.
- [ ] (Rare, about one body in a hundred.) The batch line reads EMPTY: E does nothing, no skills unlock, but the body
      has more health and posture, parries a little more easily, and its first blow on someone stuns longer.
- [ ] LOAD n/m on the loadout panel. Rip implants in at the Autonet until the number passes the limit: the pieces
      past it stay in you but give nothing. A Neural Core raises the limit most, a Plated Core a little less, an
      Overclock Core hardly at all.
- [ ] With a Neural Core in: press K. Skill cooldowns run at half speed for 10 seconds, then K waits 90 seconds.
      With an Overclock Core: press K, and the next skill within 15 seconds hits twice as hard.
- [ ] Chips (the Dealer sells them; overseers, rivals, relic sites and the barrens stores carry them). At your own
      bench, Use one from the pack (or Fit on the loadout panel): it goes onto its skill and shows under STACK.
      Away from the bench it refuses with "> BENCH". Remove takes it back out, at the bench.
- [ ] What each chip does: Focus (Surge reaches much further, only ahead of you), Hook (Shatter Strike drags the body
      to you and holds it), Trail (Phase Step leaves a glowing line that hurts whoever crosses it), Breath (Second
      Wind also stops light bleeding and halves pain), Mirror (blows that land on you during Iron Bastion break the
      striker's posture), Arc (during Overload, a charged hit jumps to the next body nearby).
- [ ] Xp and credits earned out in the city do not count yet: the level line shows "+120" beside the xp, and the
      loadout panel shows CARRIED. Walk into your own bay (or, with no bay yet, to any free bay's freight lift):
      "> BANKED . . . 120 XP . 300 CR" and the level goes up. Die before that: the death screen adds
      "> CARRIED . . . LOST ...".
- [ ] Vows at the hideout computer: OPEN BOOK, LIGHT HAND, THIN SKIN. Swear one: OPEN BOOK puts a green stamina line
      over your head for everyone, and over whoever you face you see their stamina and posture. LIGHT HAND: weaker
      hits, half as much xp again. THIN SKIN: less health, more charge. Break ends it; a death ends it too.
- [ ] Grades: the computer's top line shows GRADE 4. The Blackout gate refuses you ("> BLACKOUT . GRADE 3"), and High
      sites need GRADE 3, Severe sites and bounties GRADE 2. The Broker's board has one TRIAL at a time (in blue).
      Pass it and the grade rises (GRADE 3, then 2, 1, SPECIAL). Die with a trial in hand and it is gone.
- [ ] Practice: sprint, reload and search containers a lot. "> ENDURANCE 1" (more stamina), "> RELOAD 1" (faster
      reloads), "> SEARCH 1" (faster searching). The levels show under STACK. They die with the body.
- [ ] The stack slot: three places under STACK. A chip or a Data Shard in the pack has a Stack button there; scrap
      and other materials never do. With an uploaded stack, what is in the slot is still there after a death. Take
      puts it back in the pack. A Data Shard used at home gives 300 xp at once ("> SHARD READ").
- [ ] The Rootwork (the green pocket with the giant tree): four standing stones (SEED, RAIN, VINE, ROOT) around a
      patch of moss, and a slab with a riddle. Touch the stones in the riddle's order (X): each one glows. The last
      one raises a basin of still water for two minutes. Kneel there (hold X): every attribute point comes back to
      spend again (J). Once per life.

### Endeavor: stealth (2026-11-12, Endeavor v108)
Round 4 of the reference picks. Nothing here was seen in game before publishing. Try it in the station (the ride
in) or below the Sumps (the shaft on the Sumps plaza).
- [ ] Let a guard see you clearly. The screen drains of colour for a second, his outline flashes red, a heartbeat
      sounds. In that second he only stares. Reach him and tap X (the throw) before it ends: he goes down and nobody
      else comes. Let the second pass: he shouts and the fight starts.
- [ ] After an alarm, the same place is harder: guards see you from further and sooner. Each alarm adds a little,
      up to three. A checkpoint restart (or the hour, below the Sumps) resets it.
- [ ] Lockers: two in the station (the ticket hall by the way in, the lower hall), four below the Sumps. X by one:
      you step in, the view goes first person, the light gem goes dark. X again: you step out.
- [ ] Before any alarm, a guard searching right in front of the locker does not look in. After an alarm, a guard
      who comes to search nearby walks to the locker and pulls you out with a bang.
- [ ] Sleeping darts (.22 Dart: craft 4 from powder and glass; overseers carry some). Load them like any round
      (Tab, Load). A dart in the body: he feels it, goes to look where it came from, and drops asleep a few seconds
      later. A dart in the face: he drops at once. He sleeps about 75 seconds, then gets up and searches.
- [ ] Bolts (craft 3 from one scrap; sentries carry some). Press 3: a bolt flies where you look and clatters where it
      lands. Guards who hear it go to look there.
- [ ] Soot Poncho (craft from cloth and powder; it goes in a new Cloak slot): a grey poncho over the body, and the
      light gem reads about a third darker.
- [ ] Sentry Uniform (sometimes in a sentry's or overseer's pockets): a slate tunic and a yellow armband. From more
      than about 9 studs away, a calm guard is slow to make you. Up close, or once he is wary, it does not help.
- [ ] Grab a guard from behind (hold X). The prompt now also shows E TALK. Press E: he says how many of his crew are
      still on shift, and the stores if there are any near. Those guards and the crate get an outline for 20 seconds,
      only where you can see them (not through walls). He talks once.
- [ ] Below the Sumps, after each hour, about a third of the overseers are asleep at their posts, heads down. You can
      take one down from any side. A loud noise close by (a shot, glass, a bolt next to him) wakes him.

### Endeavor and Front: guns and ammo (2026-11-12, Endeavor v107 + Front v41)
Round 3 of the reference picks. Nothing here was seen in game before publishing.
Endeavor:
- [ ] Rounds come in loads: .22 EMP (the station's armory locker has 8), 9mm AP and hollow point, 5.56 AP, 7.62x39 AP
      (from sentries, overseers and raiders, and the bench makes .22 EMP and 9mm HP). Select one in the pack (Tab) and
      press Load: the magazine is changed for it at once, by hand. The round counter shows the load's name under it.
- [ ] Shoot a guard with an EMP round. On his helmet or vest: a small blue crackle and nothing else, he does not turn.
      On flesh: he feels it (less than a normal round) and comes for you. Either way his radio is dead: when he
      raises the alarm, only the guards close enough to hear him come, not the whole station.
- [ ] A guard with his radio working: alert one, and guards from all over the station come.
- [ ] Shoot the same plate over and over: it wears through (about 8 .22 rounds on a helmet, 20 on a carrier) and
      then the rounds reach the body. A round that hits a plate at a slant glances off with a streak; it can hit
      whoever stands behind.
- [ ] Fire a lot quickly (the AK-47 on automatic): the barrel smokes, the rounds wander, and at the end it will not
      fire ("> AK-47 . . . TOO HOT") until it cools.
- [ ] Jams: now and then a gun stops (more when hot or worn) with a dull click and a red round counter. T clears a
      feed failure or a stovepipe. A double feed needs R (the magazine out).
- [ ] Magazines: with the pack full of rounds, bars after the spare count show loaded spare magazines. R swaps one in
      quickly. With none loaded, R thumbs rounds in one by one (slower). R on a full magazine loads a spare by hand.
- [ ] Hold a gun up aiming (RMB) for a while: the view starts to sway and the rounds drift, more with a rifle.
      Lower it and the arms come back.
- [ ] While aiming, the distance in metres shows under the dot.
- [ ] Kill a sentry who carried a pistol or carbine: the gun lies on the floor beside the body. Hold X on it: it goes
      straight into your hand.
- [ ] A dead player's remains hold a Stack Tag. The trader in Verdant Reach buys tags (a Sell row in the market).
Front:
- [ ] The shop sells AP and soft point ammunition. In the locker, press Load on one: the next recruit's magazines carry
      it (its name shows above the spare pips). AP goes through vests better and hurts less; soft point the opposite.
- [ ] Every recruit with magazines also carries a magazine's worth of loose rounds (+20 or +30 by the pips). With no
      magazine left, R thumbs them into the one in the gun.
- [ ] Long bursts heat the barrel: the spread opens and the gun stops at "HOT" until it cools.
- [ ] Jams have kinds: STOVEPIPE (T clears it fast), FAILURE TO FEED (T, slower), DOUBLE FEED (T, slowest; a reload
      also clears any jam).
- [ ] A round that glances off a vest or helmet goes on with a streak and can hit someone behind.
- [ ] Aim for a long time: the gun starts to wander in the view and the spread widens; heavier rifles tire you sooner.
- [ ] Aiming or on binoculars, the range in metres shows under the dot.
- [ ] A killed recruit's rifle lies beside the body. Hold X on it: it is yours on the spot (its wear and the rounds in
      it), and your own rifle goes down where you stood.
- [ ] Strip a fallen recruit (hold X): you also take its stack tag. Unlink at your locker: the tags are paid in
      credits.

### Endeavor: world and money (2026-11-12, Endeavor v111)
Round 6 of the reference picks. Nothing here was seen in game before publishing.
- [ ] The hour: after each white-out the sky may change (dawn, day, dusk or night, often the next one in order, but
      sometimes any other) and so may the weather (clear, rain or fog). Rain falls around you and hides footsteps out
      in the open; fog closes in the haze. At night and in fog, enemies notice you from less far away. Nothing
      announces it. Inside a green pocket the sky stays a quiet afternoon whatever the hour picked.
- [ ] Party: stand next to another conduit, open the loadout panel (L): their name has an Invite button. They see
      "> PARTY . YOUR NAME . [L]" and answer Join or No on their own L panel. Up to four. Members show at the upper
      left with a health line; no markers through walls. You cannot hurt each other, a kill counts on every nearby
      member's contracts, and Leave on the L panel quits.
- [ ] Keys: a Strongroom Key (rare from rivals, sentries, raiders and the valley's relic sites) opens a small concrete
      STRONGROOM near the middle of each core district (hold X on its door). The key is used up, the crate inside is
      worth it, and the next hour locks the door and fills the crate again. An S4 Store Key (overseers below the
      Sumps carry it sometimes) opens the wire cage "S4 . STORE" in the corner of Barrens Hall 2.
- [ ] Party runs: below the Sumps, the WORK ORDERS board at the shaft foot (hold X "Take order"). Everyone in your
      party standing with you joins. A clock at the top of the screen counts 7 minutes. The five orders:
      DRAIN THE GALLERY (sludge rises in the pipe gallery; turn the three valves in the order their gauges show; an
      overseer comes for each), CARRY THE CRATE (one runner lifts the STACK HARDWARE crate in the hall and walks it,
      slow and unarmed, to the yellow square at the shaft foot; it clatters), BLIND THE COUNTER (cut the four fuses
      around the office counter within 40 seconds of the first; each cut wakes the room), COPY THE ROLL (stand at the
      office console in the light while no guard is up; any noise pauses it), HOLD THE CAGE (take three blue cells
      from the hall, load them on the yellow square, then stay on it while waves of overseers come). A closed order
      gives each runner barrens stores, xp and credits (carried until home). Time out or all dead: "> ORDER . VOID".
- [ ] Fuel: a built generator now runs on fuel. Hold X on it with a Fuel Can (supply crates, raiders, the Fixer) to
      load it. The turret and alarm burn it slowly and stop when it is dry; then your bay's lights stutter.
- [ ] Timed crafting: weapons, armour and cybernetics are now made at your bench over time (90, 120, 150 seconds,
      quicker at a higher workshop tier, twice as fast while the generator runs). "> BENCH . DONE" when it is ready,
      in the vault (or your pack). One job at a time. Dressings, ammo and packs are still made at once.
- [ ] The Condenser (a new bay module): it makes a ration every 15 minutes of real time, also while you are away,
      up to six. Hold X "Drain" to take them.
- [ ] Trust: the computer's TRUST line shows your level with each contact. Spending credits with a contact and closing
      the Broker's contracts raises it ("> THE DEALER . TRUST 2"). Some goods read "> TRUST 3" until you reach it
      (chips, AP rounds, fuel, keys). SWAPS trade goods for goods (10 Scrap for 6 Cloth, stack tags for 9mm, ...).
- [ ] The exchange (on the computer): loot you take from containers during a life counts as found. Once you are
      home it shows under EXCHANGE as "found: ..." with three price buttons. Listing costs a 10% fee and the item
      leaves your pack. Other conduits see it while you are online and can Buy it; you get the credits and a point of
      reputation (more slots at 5 and 10). Bought or crafted items can never be listed. Pull takes a listing back.
- [ ] LINE 9 DROP (on the computer, needs the Fixer): pay 250 credits and 40 seconds later a consignment crate stands
      in your bay's freight lift ("> LINE 9 . BAY nn . ARRIVED"). Once every 10 minutes.

### Endeavor and Front: things you make (2026-11-12, Endeavor v112 + Front v44)
Round 7 of the reference picks, the last one. Nothing here was seen in game before publishing. The bodies of the
companions are plain parts for now.
- [ ] K: a tap still fires the core implant. Holding K (about a third of a second) fires an arm instead.
- [ ] Breaker Arm (bench, or the Dealer at trust 2): hold K, then hit someone within 6 seconds. That one blow lands
      four times as hard, through any guard, and throws them. "> BREAKER ARM . SPENT": the arm now gives nothing
      until you repair it at your bench.
- [ ] Cable Arm (bench, or the Dealer at trust 2): hold K and aim. A yellow line shoots out up to 70 studs. If it
      hits a body, that body is dragged to you and stunned. If it hits a wall or the ground, you are pulled there.
      It waits 5 seconds before the next.
- [ ] Neural Shackle (barrens stores, the Dealer, or the bench). Build the Holding frame module in your bay first.
      Beat an enemy down (under a third of its health, or knock it down, put it to sleep or hold it), then Use the
      shackle next to it: "> SHACKLED . UNIT nnnn". It now stands pale in the holding frame. Three at most.
- [ ] On the computer, HOLDING FRAME lists each one. Release: an hour later an unsigned crate stands in your bay's
      freight lift. Front: it goes to the war world (see the last line).
- [ ] Each hour a kept one may break out ("> HOLDING FRAME . OPEN"), less often while your generator runs. Later,
      out in the city, it comes for you, tougher than before. Kill it and it is off the list.
- [ ] Dog: a stray stands in each green pocket. With a ration in the pack, hold X "Feed": it follows you, fights what
      is near you, and every few seconds containers near you glow for a moment.
- [ ] Cyberdog (the Dealer, trust 3): Use the frame from the pack. Tougher, and its bite shocks. Drone (Drone Shell,
      made at the bench): Use it; it flies at your shoulder and shoots. Hybrid: with a dog, Use a Cyber Graft
      (the Dealer) next to your bay's Autonet: the dog gets a gun on its back.
- [ ] One companion at a time. It comes back with your next body after a death, but if it dies it is gone. The
      loadout panel (L) shows it with Dismiss.
- [ ] Proxy frame (a workshop-tier bay module): hold X on it. Your body rests in the frame and you wake in a grey
      drone beside it, with the same pack. It has less health, hits weakly in melee, shoots straighter and harder,
      and carries much more. Hold X on the frame again to come back. If the drone dies, what it carried drops where
      it fell ("Wrecked drone"), you wake in your own body at the frame with nothing lost but that, and the drone
      needs 4 Sheet Metal, 6 Wire and 2 Batteries before the next link.
- [ ] Front: with thralls sent there, deploy a recruit. Up to two of them stand up at your base in your side's kit,
      walk toward the hill and shoot the other side. One that falls is gone for good ("> UNIT nnnn . LOST").

### Endeavor: the gun in the hand and fingers on every body (2026-11-12, Endeavor v114)
The Front's gun handling carried over to Endeavor, seen over the shoulder on your own gun and everyone else's.
Nothing here was seen in game before publishing.
- [ ] Fire the Duty Pistol, the Carbine or the AK-47: the slide (or the bolt carrier) snaps back and forward on every
      shot, a brass case flies out to the right and rings when it lands, the flash lights the walls round you, a breath
      of smoke leaves the muzzle, and the tracer starts at the end of the barrel.
- [ ] Empty the Duty Pistol: its slide stays back. Reload (R): the off hand goes to the magazine, pulls it out, takes
      it away, brings one back, stops it short, drives it home and tugs it; then the slide runs forward. Each step has
      its own click or clack.
- [ ] The Whisper: a shot leaves the slide shut (no case comes out). Rack it (T): the hand draws the slide back and the
      case flies out then.
- [ ] Watch a guard or another player reload or rack: the same moves play on their gun.
- [ ] Loud shots have an echo after them; a shot far away (180+ studs) is heard as a dull distant report.
- [ ] Fingers: your hands and every nearby body's hands have jointed fingers. Holding a blade, baton, spear, hammer
      or sledge, the fingers close round the grip; with Fists equipped both hands are fists; with nothing held the
      hands hang half open.
- [ ] In a guard or a two-handed swing, when your off hand comes to the weapon, its fingers close on the haft too.
- [ ] With a gun: the trigger finger lies straight along the gun until you aim (RMB), then it goes to the trigger. A
      rifle's off hand closes round the handguard; during a reload it closes on the magazine.
- [ ] Melee weapons now sit a little deeper in the hand (in the palm, where the fingers close), not out at the
      fingertips. Check that swings and the guard still look right.
- [x] ~~Known: pistols held from the top of the slide~~: fixed in Endeavor v116 (next section).
- [ ] Look for: fingers that sit in the wrong place on a big body (Brute, Warden), hands that look too big or too
      small for the sleeve, a gun that twists too far in the hand when it kicks, frame rate in a crowd.

## Endeavor: pistols held by the grip (2026-11-13, Endeavor v116)
Andy: "fix this please" (of pistols held from the top of the slide). Try with the Whisper (the starting kit), the Duty
Pistol and the Arc Pistol, in third person.
- [ ] The pistol sits in the hand by its grip: the grip across the palm, the fingers round it, the slide above the
      hand and the barrel pointing on along the line of the forearm. It is smaller than before (about life size).
- [ ] Gun out, not aiming: both hands hold it low in front, arms long, the muzzle a little down.
- [ ] Aiming (right mouse): both arms out, the off hand wrapped over the firing hand, the gun at chin height and
      pointing straight where you look. Shots still go where the dot is.
- [ ] Reload (R): the gun comes up by the chest, turned in, and the off hand goes to the belt and then up under the
      grip to push the magazine in.
- [ ] Rack the Whisper (T): the off hand comes over the top of the slide and pulls it back.
- [ ] Back to a wall (Q with a pistol): the pistol is held up by the right shoulder, muzzle up.
- [ ] The train ride: the draw from the holster ends with the pistol low in front, and the rack looks right.
- [ ] Other players and guards holding pistols look the same.
- [ ] Look for: a hand that bends too far at the wrist, an off hand that does not meet the gun, the pistol too small.

## Endeavor: animations keep playing on a long run (2026-11-14, Endeavor v124)
Andy: "the game crashed while i was trying the new areas" (Studio, just out of the shaft; the Output said
"AnimationTrack limit of 64 tracks exceeded" before the test window closed). Each body now holds at most 36 of the
game's own animations at once, and the walk and idle are shared instead of loaded twice.
- [ ] Play a long run in one life: the train ride, the station (takedowns, prone, reload, rack), the city, the shaft
      down and back up. The idle, walk and run keep playing all the way, and no "AnimationTrack limit" line shows in
      the Output (F9 in the Roblox app).
- [ ] If the window still closes, send the last lines of the Output (or F9 Client and Server tabs).

## Endeavor: first person is drawn, and swings follow the mouse (2026-11-14, Endeavor v125)
Andy: "there is no first person drawn in conduit, and none of the animations but swinging worked, and even then
they looked canned and non interactive". The animations were the 64-animation limit (section above, v124). First
person hid the held weapon with the body; it is drawn now. Swings are tipped with your look and cut the way you
flick the mouse.
- [ ] Press P with the pistol out: the pistol, both hands and the forearms are in view, held up. Hold RMB: the view
      moves behind the top of the pistol. Fire, reload (R) and rack (T): the hands and the gun move in view.
- [ ] The same with a rifle (Carbine, AK-47 or Garand from the armory): RMB puts the eye behind the sights.
- [ ] Press P with a melee weapon: it is held up on the right of the view; a swing passes through the view and the
      weapon comes back up. With bare fists, both fists are up.
- [ ] Press P again: the view goes back over the shoulder and the body is whole.
- [ ] Third person, melee: look down at a crouched or downed enemy and swing. The cut goes down at him and lands.
      Look up and swing: the cut goes high. Move the look during the swing: the blade follows.
- [ ] Throw the mouse left as you click: the cut goes right to left. Throw it right: left to right. Throw it down:
      an overhead. Throw it up: a rising cut. With no flick, the weapon's usual chain plays. (Spear and fists keep
      their own attacks.)
- [ ] Tell me if the flick picks a cut when you did not mean it (it needs about 55 pixels of mouse travel in the
      0.14 seconds before the click).

## Endeavor: shots go where the crosshair is (2026-11-14, Endeavor v126)
Andy: "the whispers shots did NOT go to the crosshair, not even remotely ... it was drawn incorrectly". The aim
poses held the gun level whatever the camera did, so looking up or down sent the tracer off at an angle from the
barrel; and the crosshair sat about half of Roblox's top bar below the real centre of the screen.
- [ ] With the Whisper out, hold RMB and look up at a high lamp: the upper body leans back and the gun points at the crosshair; the tracer leaves along the barrel and ends on the crosshair.
- [ ] Look down at a guard close in front: the body bends forward and the gun points down at him; the round lands on the crosshair.
- [ ] Standing still, aim at a small mark on a far wall and fire: the impact dust is on the crosshair's centre dot.
- [ ] Another player aiming and firing up or down: their body bends to where their shots went.
- [ ] The muzzle flash and the puff of smoke come out of the front of the barrel, not back toward the hand.
- [ ] First person while aiming (V or P with RMB): looking up and down, the gun stays in front of the eye.

## Endeavor: shoot out the lights (2026-11-14, Endeavor v128)
Andy: "the shots should break light sources like splinter cell". The station's and the barrens' lamps already went
out when shot; now every small light in the world does too.
- [ ] In the station, shoot a ceiling lamp: it pops with glass, the room goes darker, your light gem drops, and a guard nearby comes to look. (The small red emergency lamps stay lit on purpose.)
- [ ] In the city, shoot a street lamp's lens, a stall lamp, a neon strip or a screen: it goes dark with glass and a pop.
- [ ] Shoot a district pylon, the obelisk or a building-sized neon sign: it stays lit (people steer by them).
- [ ] Shoot a mannequin's or an enemy's visor: it stays lit.
- [ ] After the hour turns (the white-out), every lamp you shot out is lit again.

## Endeavor and Front: safer saves (2026-11-24, Endeavor v129 + Front v50)
Saves moved from ProfileService to ProfileStore on the same save store, so nothing was reset. Nothing new to see; this
checks that your character and hideout came through.
- [ ] Join Endeavor: your character, pack, hideout and vault are as you left them.
- [ ] Tap in at a Neural Net terminal and go to the Front: your faction, credits and locker are there, and you get in within a few seconds (not stuck loading).
- [ ] Unlink back to Endeavor: you arrive with what you had, quickly.
- [ ] Die (permadeath), leave right away and rejoin: you are the new character, not the old one.
- [ ] With a friend: strip their vault, then both leave and rejoin. You still have the loot and their vault is still empty (no copy came back).

## Endeavor: the lift street (2026-12-10, Endeavor v130)
Your street mission prompt, built in Endeavor. A cordoned street off the Transit Hub, held by twelve armed sentries
because a Line 9 freight lift comes up on it. Quick way in: F2, Go to, Street (it gives you the contract, the kit and
the low-light optic). The normal way: take the Broker's contract at the hideout computer, then find the barricade of
dead cars in the Transit Hub.
- [ ] At the barricade, hold X on the gap ("Slip through"): the screen fades and you are behind it, in a dark wet street at night, with the suppressed carbine in hand, 5.56 rounds, dressings and a splint.
- [ ] Walk down the street without being seen. The sentries carry no torch while the street lamps are on.
- [ ] Find the fuse box on the right-hand wall a few steps in ("CIRCUIT 4 . STREET") and hold X to cut it: the street lamps, signs and windows go dark; the red lift lamps stay lit; the sentries switch on their torches and one walks over to fix it.
- [ ] Press U: nothing happens unless you have the low-light optic in your Eyes slot. With it (the Dealer sells it, fit it at the Autonet), U turns on a green night view; U again turns it off.
- [ ] Get seen and fight: sentries run to cover (cars, pillars, barriers), shoot in short bursts and get more accurate the longer they hold on you, reload behind cover, and some try to flank you. Their tracers come from their guns. A red arrow shows where a hit came from.
- [ ] Shoot a sentry: a small mark shows the kill. Shoot shop glass: it breaks. Shoot a puddle: it splashes.
- [ ] Walk past a lift cab ("LINE 9 . LIFT 21"): its red lamp lights. Die after that: you wake in that cab in a new body, with your kit, still in the street. It is not a permadeath.
- [ ] Stay out of fire for about 4 seconds: health comes back by itself, but not while you bleed. Use key 2 or a bandage to stop the bleed.
- [ ] At the junction: two wrecked carriers with no markings, a bus, stacked cars, a broken elevated track overhead.
- [ ] Clear the corner shop: ground floor, the back stairs outside, the second floor (windows look over the junction), then the roof.
- [ ] On the roof, hold X on the locked case ("Force"). It is loud. It opens, and you take what is inside.
- [ ] The contract is done, but the pay (credits and rounds) comes only when you reach home (your bay's lift) alive.
- [ ] Walk back to the barricade and hold X on the gap to leave into the Transit Hub.
- [ ] After the hour turns, the street is lit again, the case is locked again, and the sentries are back.
- [ ] Frame rate: press Shift+F5 in the street with the lamps on, then after the fuse box is cut, and tell me the numbers (or a screenshot).

## Endeavor: the street carbine's sight and sound, deadly sentries, a cyan night eye (2026-12-10, Endeavor v151)
Your four picks on the cards: gun look and sound next, very deadly sentries, bullet impacts everywhere, and a cyber
tint on the low-light eye. Quick way in: F2, Go to, Street (it hands you the suppressed carbine).
- [ ] Look at the carbine (third person or first person): the holo sight is a box with a metal hood, a rounded window, a battery cap on the right side, and a clamp with two thumb nuts on the rail.
- [ ] Fire the carbine: you hear a muffled cough, the clack of the action, and a short echo off the street. It no longer sounds like an open pistol shot.
- [ ] Walk about 30 studs from another player who fires it: the clack drops out, the cough and the echo remain. From far off, only the echo carries.
- [ ] Get into a gunfight with the street sentries: two or three of their rifle rounds put you down, so the dark and cover matter.
- [ ] Shoot walls, cars and puddles anywhere in the city, the station or the barrens, not only on the street: the same dust, sparks, splashes and holes.
- [ ] Shoot grass or rock terrain: a soft puff on the grass, dust and chips on the rock.
- [ ] Shoot a wall that later breaks or comes back with the hour: its bullet holes go with it.
- [ ] Have someone fire the Whisper past your head: a soft whiz, not a sharp crack (the .22 is slower than sound).
- [ ] Press U with the low-light optic: the view is cold cyan, with fine scan lines, a band of the image that slips now and then, and "> LOWLIGHT . GAIN" in the lower left corner. Switching on shows "> LOWLIGHT . INIT" while it flickers.

## Endeavor: the lift street, polished (2026-12-10, Endeavor v149)
Your pick on the card: "More polish on this one". Smarter sentries, rounds that land differently on every surface,
rain on the street, and a night view that switches on like a machine. Quick way in: F2, Go to, Street.
- [ ] Shoot a wall: grey dust and stone chips fly, and a small dark hole stays for about a minute and a half.
- [ ] Shoot a car body or a lamp post: bright sparks and a metal ping. Shoot a wooden crate or door: splinters and a knock.
- [ ] Shoot a puddle: a spray of water and a splash sound.
- [ ] Get shot at: a round that passes close to your head makes a sharp crack and jolts the view a little.
- [ ] Hit a sentry who is shooting at you: he ducks behind cover for a second, and you hear a radio squelch from him.
- [ ] Duck behind a car while a sentry has you: he keeps firing a few bursts into where you were for a couple of seconds.
- [ ] Sentries' radios also squelch when they reload and when one goes wide to flank you.
- [ ] In the rain, rings spread on the puddles around you and drops bounce off the road.
- [ ] Press U with the low-light optic: the view flares white and settles into green over half a second, with a rising whine. U again: a falling whine.

## Endeavor: first person works, and the gun in view (2026-12-10, Endeavor v133)
Your clip showed the mouse wheel giving Roblox's own close-up camera, with the body half see-through and the kit's
plates in the view. Now the wheel goes into the game's own first person. With a gun out, a large gun is drawn in the
view with gloved hands and grey sleeves. Quick test: F2, Go to, Street (it hands you the street carbine).
- [ ] In third person, scroll the mouse wheel all the way in: you switch to first person (the same view as P). Scroll out once: you are back over the shoulder.
- [ ] P still switches first person on and off.
- [ ] In first person you see no part of your own body, coat, cloak, vest plates or stowed weapon. Only the arms that hold things.
- [ ] With the street carbine out in first person: a big gun low on the right of the screen, black gloves on both hands, grey sleeves to the edge of the screen. The carbine is plain dark gunmetal (since v138), with a short barrel, a suppressor and a box sight on top.
- [ ] Hold right mouse: the gun comes up and you look through the box sight; a small red dot shows in its window.
- [ ] Fire: the gun kicks up and back and settles. The tracer starts at the suppressor.
- [ ] Turn quickly: the gun trails a little and catches up. Walk: it sways gently. Sprint: it tips down and to the side.
- [ ] Reload (R): the gun dips and rolls and the left hand leaves for the magazine and comes back.
- [ ] Take out the Whisper or another pistol in first person: it is drawn the same way, with both hands.
- [ ] In third person, nothing changed: the carbine shows on your body with the same finish and box sight.

## Endeavor: the train ride smoothed out (2026-12-10, Endeavor v134)
Your clips showed the car blown out in white, the cloak and clothes covered in blotches, rusty boxes on the back,
the camera going through the car wall at the end, and an ambush announced inside the station. The station now has
its own underground light whatever the hour is in the city, the cloth, leather, plate and wall textures were
remade without blotches, and the shots of the ride flow into each other. Quick test: F2, Train intro, Replay.
- [ ] The car is lit by its ceiling tubes only: the grab poles and window frames are grey metal, not glowing white.
- [ ] The cloak is an even dark olive cloth, with no camouflage-like patches.
- [ ] After the cloak comes off: the jacket, trousers and gloves are even (no pale blotches or white specks, no reptile pattern on the gloves).
- [ ] Any scrap plates you wear are plain dark rust-brown metal, not orange camouflage.
- [ ] The first cut (from the long view of the car to the rider) dips to black for a moment; after that the camera glides from shot to shot with no jump.
- [ ] When the ride ends, walk to the doors and turn: the camera stays inside the car (it never shows the car's outside or a white wall).
- [ ] In the station no "Raiders have found you" message and no raiders from the city; no white flash from the city's reset.
- [ ] Leave the station by the lift: the city has its normal sky and light again.

## Endeavor: the body after the cloak, the rifle on the back, a long hooded cloak (2026-12-11, intro round 5, Endeavor v168)
Your clips: the body vanished when the cloak came off (first person was still on from before the ride, so only the
guns showed and both looked held in one hand), and the cloak billowed and clipped. Quick test: F2, Train intro,
Replay. Also try it after playing in first person.
- [ ] The ride is always seen from outside the body, even if you were in first person before it.
- [ ] When the cloak comes off, the whole body is there: coat, hood, legs. Nothing floats.
- [ ] The rifle hangs on the back. Only the pistol comes out of the hip holster into the hand.
- [ ] The cloak is long and dark, to the shins, open down the front, with a deep hood. It hangs and sways a little; it does not balloon out or sink into the body.
- [ ] Seated on the bench, the cloak lies over the lap and the bench and does not stick through the legs.
- [ ] The car stays dark and underground for the whole ride; no flash of a day sky at the start.
## Endeavor: the draw from the hip holster, a cleaner car, the platform slides in (2026-12-10, intro round 4, Endeavor v153)
Your answers: the draw and the slide rack felt the most disconnected, the car should be cleaner and newer, and the
platform should slide into the windows as the train stops. Quick test: F2, Train intro, Replay.
- [ ] When the cloak comes off, a leather holster hangs on the right hip below the belt, outside the coat, with the pistol in it.
- [ ] The hand reaches down, takes the grip, lifts the pistol clear of the holster, turns it forward and brings it up. The pistol never jumps or blinks between the holster and the hand.
- [ ] The empty holster stays on the hip after the draw.
- [ ] The slide racks back and snaps home on the pistol itself, with the slide sounds.
- [ ] The car looks newer: clean paint, light clean wall panels, clean rubber floor, bright seats and steel. No grime or heavy scuffs.
- [ ] The tunnel walls and lamps go by in the windows. As the train brakes, the end of the tunnel wall passes the windows and the platform slides into view; it stops as the train stops.
- [ ] The ride is the same length as before, and the hooded poncho is the same.
## Endeavor: the rider on the bench, under the cloak (2026-12-10, Endeavor v136)
Your clips showed no cloak, the rider floating over the bench, the pistol already in the hand, the vest and the back
weapon in plain view, and speckled clothes. The car you saw sat 3.4 studs below the floor you stand on; the body was
built before its textures loaded; the cloak was not loaded yet when the ride started in a Studio test. All three are
fixed. Quick test: F2, Train intro, Replay (also try a fresh Studio play, where the ride starts with the server).
- [ ] Seated: the rider sits on the bench cushion with the boots on the car floor. Standing in the aisle, the boots touch the floor.
- [ ] The rider wears the cloak from the first shot, over the shoulders and the lap.
- [ ] Under the cloak nothing shows: no pistol in the hand, no vest, pouches or belt, no weapon over the shoulder.
- [ ] The cloak is thrown off: the vest, belt and the weapon on the back appear, and the pistol is in its holster on the right thigh.
- [ ] The hand goes to the holster and only then is the pistol in the hand; the slide is racked.
- [ ] The coat, hood and trousers are smooth dark cloth in this life's colour, not brown speckles with white dots (the same everywhere, not only in the station).
- [ ] The car doors fit their openings, and the seats, poles and windows sit where the car's walls are.
- [ ] The cloak fits the body: it hangs from the shoulders to below the knees, and no part of the coat pokes through it. The cloak's hood sits close over the body's own hood.
## Endeavor and Front: real lighting and scanned materials (2026-12-10, Endeavor v136 + Front v51)
The live places never set their lighting, so they ran with no sun or moon shadows, no light from the sky on
shiny surfaces, and Roblox's older lighting and materials. Both places now use Roblox's best lighting (Future),
with shadows and sky light, and the 2022 materials. In Endeavor, every concrete, metal, rusted metal, tread plate,
asphalt, slate, brick, plank, cloth, ground, rock, pavement, cobble and mud surface (walls, roads, props and
terrain) now wears a photo-scanned texture set, the same kind Unreal projects use. Far buildings blur softly.
- [ ] Walk the city at night: streetlights and neon cast hard-edged shadows from people, cars and crates.
- [ ] Concrete walls show formwork lines and pits up close; roads show cracks and grit; brick shows mortar depth when light grazes it.
- [ ] Rusted metal shows orange rust patches over grey steel; tread plate shows its raised diamonds.
- [ ] Nothing looks like a mirror (no bright sky reflected in walls, floors or metal indoors).
- [ ] The colours of buildings are the same as before (only the surfaces gained detail).
- [ ] Buildings far down a street are slightly soft; anything you can fight or shoot at is sharp.
- [ ] The frontier's ash ground and rocks show scanned detail too.
- [ ] Front: the battlefield casts sun shadows from soldiers, sandbags and buildings.
- [ ] Tell me your frame rate (Shift+F5) in the busiest part of the city, before and after if you remember it.
## Endeavor: the gun and hands fit together, and key 1 swaps weapons (2026-12-10, Endeavor v137)
Your clip showed the gun parts and hands out of place in first person. The view copied the gun from the wrong point of
the hand weld, so every piece sat off by the grip's own offset. That is fixed, and the arms now bend at the elbow to
reach the gun. Key 1 now swaps two weapons even with no belt or holster: a short gun is tucked at the hip, a long one
slung on the back. Quick test: F2, Go to, Street (it hands you the street carbine; you keep the Whisper).
- [ ] Street carbine in first person: the box sight sits right of the middle of the screen, the gun runs down to the bottom right, and the left glove holds the handguard under the barrel.
- [ ] Hold right mouse: the gun comes up to the middle and the red dot shows through clear glass in the box sight. Both gloves stay on the gun.
- [ ] Press 1: the carbine goes onto your back and the Whisper comes out (no belt needed). Press 1 again: the carbine comes back.
- [ ] Whisper in first person: held in both hands low on the right; right mouse brings it to the middle with the sights lined up.
- [ ] The sleeves bend at the elbow and run off the bottom of the screen. No floating hands, no gap between glove and gun.

## Endeavor and Front: scanned cloth and leather on the bodies (2026-12-10, Endeavor v139 + Front v52)
The coat cloth, trouser twill, linen wraps and leather (gloves, boots, belts, straps, holsters) on every body now
use photo-scanned textures with the same colours as before. Look up close in third person or at an enemy.
- [ ] Your coat shows a fine wool weave; trousers show a diagonal twill; nothing has blotches or patches.
- [ ] Gloves, boots and belts show a pebbled leather grain that catches the light.
- [ ] Colours of each life's coat and trim are the same as before.
- [ ] On the Front, soldiers' clothes and webbing look the same way.

## Endeavor and Front: scanned gun metal and plate (2026-12-10, Endeavor v140 + Front v53)
Every gun's steel and plastic, and the armour plates on bodies, now use photo-scanned textures with the same colours
and shine as before. Look at your gun in first person (mouse wheel in) and at an enemy's plates up close.
- [ ] Gun steel shows a fine worn, speckled finish; it is not a flat black or grey.
- [ ] The pistol frame and grip show faint rub marks; no large grey patches.
- [ ] Armour plates show a faint scuffed steel grain and a few scratches; no blotches.
- [ ] Guns and plates keep their colours (the street carbine stays plain gunmetal).

## Endeavor and Front: the gun models reworked (2026-12-10, Endeavor v141 + Front v54)
Every gun built from the parts charts you sent was rebuilt with better shapes. All guns now have smooth shading on
their rounded parts and crisp edges on their flats, instead of every face showing as a flat facet. The AR family
(street carbine, M4A1, M16A1) got a real curved magazine that sits inside a flared magazine well, a shaped stock with
a sling slot and cheek line, a dust cover with a hinge and rib, a brass deflector, and a charging handle latch. The
Whisper got front slide serrations, a roomier trigger guard and a rounded weapon light. Quick test: F2, Go to,
Street (street carbine + Whisper); the Front's locker for the others.
- [ ] Street carbine: the magazine comes out of a well in the lower receiver (not stuck on the outside), and it curves forward.
- [ ] Street carbine: the stock is rounded and deeper at the butt; there is no spike or gap where it meets the tube.
- [ ] Whisper: grooves at the front of the slide as well as the back; the light under the barrel is rounded, with a ring round the lens.
- [ ] Duty Pistol, AK-47, M1 Garand and the Front's rifles: same guns as before, but round parts (barrels, tubes, grips) look smooth, not faceted.
- [ ] Every gun still sits in the hands as before (first person and third person), and reloads still move the magazine in and out of the well.
## Endeavor and Front: the bodies reshaped (2026-12-10, Endeavor v142 + Front v55)
Every body (you, every enemy, the Front's soldiers in every layer) was rebuilt on the same skeleton, so walking,
swings and how guns sit in the hands do not change. Arms and legs are slimmer, like a person's, not tube-thick. The
chest is fuller, so arms hang against the coat instead of apart from it. Hands are human-sized (they were mittens),
boots are slimmer with a low toe, coat skirts fall in soft pleats, and cloth has finer folds.
- [ ] Your body in third person: arms rest against the coat; no gap between arm and body when standing still.
- [ ] Your hands and an enemy's hands look like gloved hands, not mittens; boots are not clogs.
- [ ] Walk and run: the coat skirt shows pleats and swings with the legs.
- [ ] Swing a melee weapon and aim a gun: the weapon is still in the hand, same as before.
- [ ] Front: the bare clone body, the battle attire and both kits look slimmer; nothing pokes through clothes.

## Endeavor: melee blows with weight (2026-12-10, gameplay upgrade, melee first)
A swing now leaves a wide fading smear along the whole blade, the real path it took (it was one thin line at the
tip). Light blows smear pale and short, heavy blows warm, wider and longer. When a blow lands, the blade holds
where it bit for longer on a heavy blow, and dark drops spray out in the direction the blade was moving.
- [ ] Swing a sword, axe or bat (LMB): a ribbon follows the blade from near the hand to the tip, then fades.
- [ ] A heavy attack leaves a warmer, longer ribbon than a light one.
- [ ] The ribbon carries a little into the follow-through, then stops; it is not drawn back to rest.
- [ ] Fists and guns leave no ribbon (fists keep their thin line).
- [ ] Hit an enemy: the blade stops for a moment where it hit; a heavy attack stops it longer.
- [ ] Drops spray out along the swing's direction, not as a ball around the body.

## Endeavor: blows that sound like what they hit, and heavy weapons carried (2026-12-10, melee, round 2)
A melee blow now sounds and looks like what it landed on. A hit on a helmet, a vest, bracers or shin guards rings
and throws a shower of bright sparks. A hit on flesh makes a wet hit sound and sprays; a heavy hit adds a deep thud.
The sledge rests on the shoulder and the spear stands upright at your side when you are not swinging, instead of
hanging and dragging. Other weapons still hang from the hand.
- [ ] Hit a Sentry on the helmet or chest with a blade: a metal ring and bright sparks, no spray.
- [ ] Hit a Sentry on the bare belly or a Raider anywhere: a flesh sound and the dark spray.
- [ ] A heavy attack that lands on flesh has a deeper thud under it.
- [ ] Equip the sledge and stand or walk: it sits on your right shoulder, head behind you.
- [ ] Equip the spear: it stands upright at your right side.
- [ ] Swing either one: the swing starts from the carry and goes back to it after.
- [ ] Other players carrying a sledge or spear look the same to you.

## Endeavor: blows you feel in the camera, and guards that spark where the blades meet (2026-12-10, melee, round 3)
Your camera now moves with each blow. A hit you take knocks the view the way the blade travelled, and it springs
back. A hit you land carries the view a little way through the swing. A blow you block pushes the view back from
where it struck your guard. A blocked, parried or guard-breaking blow sparks and rings at the point where the two
weapons met, not in front of the chest.
- [ ] Let an enemy hit you from the side: the view jerks the way the blade was going, then settles.
- [ ] Land a heavy attack: the view follows through a little, more than for a light attack.
- [ ] Hold F and take a blow on the guard: sparks where the blades meet, a thud, the view pushed back a little.
- [ ] Parry (tap F just before the hit): a bright ring at the meeting point.
- [ ] The view never stays tilted after the jolt.

## Endeavor: swings that sound their weight, near misses, killing blows (2026-12-10, melee, round 4)
A swing now sounds like the weapon swinging it: a knife or bare hands hiss high, a pipe club hums lower, a sledge
drones low and loud. When an enemy's blade passes close to your head and misses, you hear it whoosh past from the
side it came, and the view flinches away a little. The blow that kills lands harder than the rest: the blade holds
in the body longer, the screen pauses and shakes like a heavy hit, and a low thud sits under the hit sound.
- [ ] Swing a knife, then the Pipe Club, then the Sledge: each swing sounds deeper and heavier than the last.
- [ ] Step back from an enemy's swing so it only just misses: a whoosh past your head, from the blade's side.
- [ ] Let the same swing hit you: no whoosh, only the hit.
- [ ] Kill an enemy: the last blow holds, shakes and thuds more than the blows before it.
## Endeavor: city buildings with depth (2026-12-10, Endeavor v150)
Every standing building in the city was rebuilt with real depth. Walk any district at night and look up close.
- [ ] Windows sit back in the wall and cast a shadow; each has a frame and a sill.
- [ ] Walls have floor bands, corner columns, a stepped roof edge and drainpipes.
- [ ] Some windows have air conditioners, half-drawn blinds or (in the brick district) small balconies.
- [ ] The street-level shop sits back under an awning, with glass panels and a part-closed shutter.
- [ ] Roofs have vents, fans, ducts and water tanks; no building floats or sinks into the ground.
- [ ] The frame rate in the tallest districts is no worse than before (Shift+F5 numbers help).


## Endeavor: enemies that fight back (2026-12-10, melee, round 5)
Skilled enemies (station Sentries, rival conduits on the frontier, Wardens) now read your swings. Often they raise
their guard against a swing that can reach them, and sometimes they time it just before your blade lands, which is
a parry that staggers you. Their own swings can stop halfway through the wind-up and come again from another side,
more often when your guard is up. Raiders, Shockers and Brutes still never guard. A group still mostly takes turns,
but when you are open (just after your swing, or staggered) up to three of them lunge in and strike together.
- [ ] Swing at a Warden or a rival conduit: it often raises its guard (blue outline), and your blow is blocked.
- [ ] Sometimes the guard comes up just before your blow lands: you are parried and staggered.
- [ ] Watch a skilled enemy wind up: now and then it stops and swings again from another side.
- [ ] Raise your guard (F) against one: it fakes its swing more often.
- [ ] Fight three raiders: they take turns, but swing and miss, and more than one comes in at once.


## Endeavor: streets full of detail (2026-12-10, detail pass round 12, Endeavor v156)
Every street prop was rebuilt, and the walls and pavements of the city are now cluttered. Walk any district at night.
- [ ] Car wrecks come in six kinds: a blue sedan on flat tyres, a burnt one on its rims, one on its roof, a van, a
      taxi with a smashed windscreen, and a low wedge-shaped coupe. Rust starts at the sills, not in blotches.
- [ ] Crates, barrels, street signs, fences, vending machines, Neural Net terminals, road slabs and windows look old
      and used, with posters, stencils and graffiti on them. Every one still breaks for salvage.
- [ ] Streetlights have posters pasted round the base, a green district sign and a cable box.
- [ ] Building walls carry poster patches, big graffiti, meter boxes, shop banners over the ground floor and
      vertical blade signs higher up. Some signs light the wall under them; some neon tubes are dead.
- [ ] All printed text reads the right way round (not mirrored). Signs name trades and districts only.
- [ ] Bin bags, boxes and cans pile at the foot of walls; skips, pallets and cable drums stand by them, and jersey
      barriers sit out in the street. Skips, barriers, pallets and drums block you; bags do not.
- [ ] Dark cables sag across the streets between buildings.
- [ ] The frame rate is no worse than before (Shift+F5 numbers help).


## Endeavor: collapsed buildings (2026-12-10, detail pass round 13, Endeavor v157)
Every collapsed building in the city was rebuilt to match the standing ones. Find a ruin in any district.
- [ ] The ruin is the same building as its standing neighbours (windows, sills, floor bands, shopfront), torn off
      along a jagged line, lower on the side where it fell.
- [ ] Inside you see the floors, with holes, sagging broken edges and rebar sticking out; some rooms are burnt black.
- [ ] Broken columns stand inside, with rebar out of their tops.
- [ ] A slope of rubble, slabs and a fallen piece of wall spills out from the side that came down.
- [ ] Most windows are smashed and most neon is dead.
- [ ] You can climb the rubble and walk on the low floors; nothing floats or sinks into the ground.

## Endeavor: wounds and bloody blades (2026-12-10, melee, round 6, Endeavor v159)
Blows now leave marks where they land. A blade or spear leaves a dark cut that runs the way the blow travelled, a
club or fist leaves a bruise, and a round leaves a small hole. The marks move with the body and stay on it, and the
corpse keeps them. A blade that cuts flesh gets blood on it where it went in, and it stays there until the hour
resets the city. Blows on plate leave no wound.
- [ ] Cut an enemy a few times: dark cuts appear where the blade hit, running along each swing.
- [ ] Club an enemy: bruises appear instead of cuts.
- [ ] Kill it: the body on the ground still shows its wounds.
- [ ] Look at your blade after a cut: there is blood on it near the tip or edge that hit.
- [ ] After the hour resets the city, your blade is clean again.

## Endeavor: the industrial ring (2026-12-10, detail pass round 14, Endeavor v160)
Every big industrial shape in the outer districts was rebuilt with detail. Walk the Stacks, the Foundry and the Scrap Sea.
- [ ] Smokestacks: brick with bands, a caged ladder, platforms and red lamps near the top; they still smoke.
- [ ] Tanks: rusted bands, pipes with flanges and a valve at the foot, a STACKS poster.
- [ ] Cooling towers: stained lip, cracks in the shell, the leg lattice at the base, NO CARRIER graffiti that reads the right way.
- [ ] Pylons: insulators and lines hanging off the arms.
- [ ] Blast furnaces: walkways and a stair tower round the shaft, hot stoves beside it, the glowing taphole still in front.
- [ ] Junk piles and the giant tree in the green pocket look rough and detailed; nothing floats or sits off its spot.

## Front: farmhouses, halls and the faction bases (2026-12-10, detail pass round 18, Front v57)
Deploy on the Front, look at your base, then walk to the nearest village and shell a house.
- [ ] The bunker has sloped buttresses, steel blast doors standing open, shutters over the firing slits, sandbag
      walls and duckboards at the door, drums and crates, and a mast and lookout ring on the roof.
- [ ] The flag waves (in your side's colour) on a pole with a rope; the locker has a hood, louvred doors and a keypad,
      and still opens the recruit app.
- [ ] Farmhouses and halls are brick with tiled roofs, window frames, sills and shutters, a chimney and furniture
      inside.
- [ ] Shelling one steps it down: a holed roof and a broken wall, then a burnt shell, then a heap of bricks and
      timber. Nothing floats; the chimney stands on the ground.

## Front: sandbags, wrecks, wire and the field pieces (2026-12-10, detail pass round 17, Front v56)
Deploy on the Front and walk the lines between your base and the hill.
- [ ] Sandbag nests are stacks of lumpy, tied sacks with timber stakes; some are torn and slumped with sacks fallen
      in front. The sandbags you stack with V look the same.
- [ ] Truck wrecks: an olive lorry with a torn canvas cover over the bed, or a burnt hulk sitting on its rims.
- [ ] Tank traps stand on three ends; ammo crates have a lid, rope handles and latches.
- [ ] Wire has pickets, a sagging coil with barbs and two strung lines; the dugout has a log roof under sheets and
      sandbags, steps going down and a curtain over the door.
- [ ] The field gun, stumps, broken chimneys, skyline smokestacks and pylons all look detailed and stand on the ground.
- [ ] In Endeavor, the hauler on its side on the lift street still blocks the street as cover.

## Endeavor: the frontier's trees, rocks and camps (2026-12-10, detail pass round 16, Endeavor v162)
Go north through the city wall into the valley and walk to the Verdant Reach.
- [ ] Pines have layered, drooping branches with ragged tips; broadleaf trees have lumpy crowns, darker underneath.
- [ ] Dead trees are split and bare, with snapped limbs; boulders look cleaved, with moss on top and chips around them.
- [ ] Tents at the camps are patched, with guy ropes, a bedroll and a fire ring.
- [ ] In the Reach, the greenhouses are half domes of ribs and glass with some panes missing, a door facing the middle
      and beds inside; the solar towers are lattice masts on guy wires with a panel array on top.
- [ ] No tree, rock or camp piece floats or sinks deeper than before.

## Endeavor: hideout modules and loot crates (2026-12-10, detail pass round 15, Endeavor v161)
Every hideout module and loot container was rebuilt with detail. Open your hideout (O) and build what you can.
- [ ] Benches: tier 1 is an old door on crates with a vise and a clamp lamp; tier 2 has drawers, a pegboard of tools
      and tube lamps; tier 3 has screens and a glowing coil.
- [ ] The vault is a round safe door with a wheel, bolts and a dial; bunks are pipe frames with mattresses and pillows.
- [ ] The generator has a fuel tank, exhaust and a control box with lights; the turret stands on a tripod with an ammo can.
- [ ] The forge glows with coals under a hood, with an anvil on a stump and a quench drum; the medbay has a cot, a
      cabinet with a red cross and an IV stand.
- [ ] Loot crates, vault caches and dropped duffels look detailed; the Neural Net terminal's screen sits inside its
      bezel, with the keyboard under it on the same side.
- [ ] Nothing floats, sinks or sits off its spot, and prompts still work on every module.


## Endeavor: the field kit screen (2026-12-11, UI rework round 1, Endeavor v169)
The pack, crafting, attributes and loadout are now one full-screen screen with tabs, in a darker military look
(olive-black panels, brass accent). The world behind it dims and blurs. Item pictures are the real models: guns
show the same gun you hold, built from its parts with its sight and muzzle.
- [ ] Press Tab: the screen fills the view on the PACK tab. Your worn gear is on the left, the pack grid in the middle, and the ground, an open container or the vault on the right, with an item card under it.
- [ ] Point at an item in the pack: the card on the right shows a large picture, its name and its details.
- [ ] Right-click an item: a small menu shows what it can do (Use, Equip, Wear, Load next, Drop, Drop one, Store at the vault). Each choice works.
- [ ] Drag a weapon or armour piece from the pack onto the matching worn slot on the left: you wear it or hold it.
- [ ] Drag something from a worn slot into the pack: you take it off.
- [ ] Drag an item onto GROUND on the right: it drops. Letting go anywhere else keeps it in the pack (no more accidental drops).
- [ ] Open a crate (X): the screen opens and the crate's grid is on the right. Drag or right-click Take to loot it.
- [ ] At your hideout with a vault: the VAULT tab on the right holds the vault grid; drag between it and the pack.
- [ ] Press Tab again, or Close: the screen goes and the world is clear.
- [ ] J or L opens the BODY tab (attributes and the loadout, skills). The CRAFT tab lists every recipe with what you have and what it needs, and Craft works.
- [ ] The other panels (O hideout, N app, the computer) use the new colours. They become tabs in a later round.

## Endeavor: every menu on the one screen (2026-12-11, UI rework round 2, Endeavor v170)
The hideout, the recruit app, the hideout computer and the Reach's market are now tabs of the same full-screen
screen as the pack, in the same look.
- [ ] Press O: the screen opens on the HIDEOUT tab. Press O again: it closes.
- [ ] Press N: the screen opens on the RECRUIT tab (the Neural Net app).
- [ ] Use the hideout computer: the screen opens on a COMPUTER tab, which is there only while you are logged in. Switch to PACK and back while logged in. Log out: the tab goes.
- [ ] Walk up to the Reach's trader: a MARKET tab appears and opens. Walk away: it goes.
- [ ] With any tab open, the world behind is dimmed and blurred, and the mouse is free.

## Endeavor: chip and shard icons (2026-12-11, Endeavor v171)
Skill chips and data shards now have their own pictures in the pack instead of a plain label. Each chip is a small
dark circuit card with gold contacts and a lit band in its own colour; the data shard is a glowing blue sliver in a
steel collar.
- [ ] Get chips (the Dealer sells them; overseers, rivals and the barrens stores carry them). In the pack (Tab) each chip shows a circuit card, not a word.
- [ ] Each chip has its own colour: Focus yellow, Hook orange, Trail purple, Breath green, Mirror white, Arc cyan.
- [ ] Point at a chip: the item card on the right shows the same card, large.
- [ ] A Data Shard in the pack shows a glowing blue sliver.
- [ ] Open a barrens store or an overseer's pockets: chips and shards show their pictures in the container grid too.

## Endeavor: the quiet HUD (2026-12-11, UI rework round 3, Endeavor v172)
When nothing is happening, the only thing on screen is one thin red health line at the bottom centre. Everything
else comes and goes. Damage numbers, combat words (PARRY, CLASH) and close nameplates stay as they were.
- [ ] Spawn and stand still: only the thin health line is on screen. No words or numbers on it, no controls card.
- [ ] Sprint or dodge (Shift, Q): a thin white stamina line slides in just above health, then slides away about 2 seconds after it refills.
- [ ] Block a few blows (F): a thin orange posture line slides in above the others, and goes when posture stops moving.
- [ ] Tap E into a flicker chain: a thin gold charge line shows while the charge moves.
- [ ] Take damage: the health line drops, a pale trail catches up, and under 60% health the line reads brighter.
- [ ] Out of a fight, the R / Y / V skill slots are hidden. Get hit, swing at an enemy or block: they show above the lines, and fade about 4 seconds after the fight. A skill cooling down keeps them up until it is ready.
- [ ] Take or advance a quest: the quest line shows top right for about 5 seconds, then fades.
- [ ] Gain XP or a level: the "LV .. XP" line shows above the skill slots for about 5 seconds, then fades. It does not flash on joining.
- [ ] Press F1: the controls card opens; F1 again closes it. It never opens by itself.
- [ ] In the station or the lift street: the light gem (bottom right) shows while you crouch or go prone, and for a few seconds after the light on you changes; standing still in steady light it fades out.
- [ ] The gun's round count still shows bottom right whenever a gun is in hand.

## Endeavor: the city filled and the lift street lit (2026-12-11, Endeavor v176)
The core's empty ground between the towers is filled, every car is real size, the lift street's signs light it, and
the lift cabs you wake in have their own lamps.
- [ ] Walk any core district or the outskirts between them: the open asphalt now holds pulled-down blocks (a floor slab with broken brick or concrete walls and rebar), collapsed buildings, rubble heaps, dead cars alone or piled up, old signs, dead lamps, fence runs, skips and barriers. The streets themselves stay open to walk and fight in.
- [ ] Stand next to a car wreck: it is about as tall as your chest and long enough that you could sit inside it.
- [ ] In a corner of each of the four core districts there is a raider camp: a wall of rusty scrap sheets with one gap, two tents, three burn barrels with fire and warm light, bedrolls and seats round the middle fire, a cache by the back wall. Raiders hang about it.
- [ ] Look out past the city: the far towers have stepped tops, masts and red lamps instead of flat box tops.
- [ ] In the lift street: each shop sign throws its colour onto the road, the walk under the arcade and up the wall above it. Between signs there are dark stretches where the light gem drops.
- [ ] Cut the street's fuse box (X): the signs go dark with the lamps.
- [ ] Die in the lift street: you wake in a lift cab lit by a white strip overhead and an amber lamp over the opening, not in the dark. The lamps stay on when the fuse box is cut.


## Endeavor: fights you can see (2026-12-15)
From the "darkness arc" and "denser city" clips: the camera stays out of bodies, blows land without a red flash, no
damage numbers, weapons at real size, and the death screen's time.
- [ ] Fight a raider pack, then back into a wall with one behind you (or stand inside a sentry in the lift street): the camera rises over the body or slides in toward your head. It never shows the inside of a body. If there is no room at all, that body goes see-through instead.
- [ ] Hit raiders with the pipe club (LMB): they no longer flash solid red. Each one tips back along the blow, with a burst of blood where the club landed (sparks if it hit plate, like a sentry's helmet or vest).
- [ ] No numbers float off anyone you hit, and none over your own head when you are hit. Words like BLOCKED and PARRIED still show.
- [ ] Look at the pipe club, blade, baton, spear and sledge in your hand: each is about real size (the club about as long as an arm), not as tall as you. Raiders hold the same smaller club.
- [ ] Swing at a raider: the forehand and backhand cut through the chest, below your eye line, so you still see the raider's head. If the club crosses right between the camera and what you look at, it goes faint for that moment.
- [ ] Reach feels right for the smaller weapons: you have to stand closer to hit, and so do the enemies. Say if it now feels too short.
- [ ] Die in the lift street: the death screen shows how long this body has been alive (not 00:00) and who killed you. A permadeath elsewhere shows the time as before.

## Front: rifles checked against more photos (2026-12-19, Front v60)
New photos of an AKM, a Colt M4A1, an M14 and an M1A were measured part by part and the models moved to match.
Photo-over-model sheets: /mnt/project-files/front-guns/real-measurements/photo-check-2/.
- [ ] AKM, AK-47, AK-74: the trigger guard and magazine sit higher on the receiver, the dust cover and gas tube are
      taller, the grip sits a little further back, the magazine curves forward more; the AKM's and AK-74's stock is
      straighter than the AK-47's. The hands still close on the grip and the magazine.
- [ ] M4A1: the barrel ahead of the front sight is shorter, the rear sight sits further back; with the stock out it
      is the same overall length. Aim down the irons: the rear sight and front post line up.
- [ ] M14 and M1A: the magazine hangs well ahead of the trigger guard (not right behind it); the stock and gas
      cylinder end a bit further back. M1 Garand: the rear sight sits closer to the trigger and the front sight a
      little back from the muzzle.

## Front: rifles checked against photos (2026-12-19, Front v59)
The rifles were laid over real side-view photos and fixed where they differed. Photo-over-model sheets:
/mnt/project-files/front-guns/real-measurements/photo-check/.
- [ ] M16A1: the carry handle's rear leg slopes up to the rear sight, and the handle ends in a rounded loop at the
      front. The front sight is a triangle with the post at its front edge, right where the handguard ends.
- [ ] M4A1: the same triangle front sight; aiming down the irons, the rear sight and front post still line up.
- [ ] AKM, AK-47, AK-74: the rear sight block sits just ahead of the receiver, the upper wood handguard and the gas
      block are further forward, the front sight is near the muzzle, the magazine is longer and curves more, the
      grip is longer and leans back more. Aim: the rear notch and front post line up.
- [ ] M1 Garand, M14, M1A: the stock dips into a half pistol grip behind the trigger guard (your hand sits in it).
- [ ] M14 / M1A: the magazine sits right ahead of the trigger guard with no gap; the flash hider is
      longer and carries the front sight at its back end; the rifle feels a little shorter to the shoulder.

## Front: rifles built to real measurements (2026-12-19, Front v58)
Every parts-built rifle was rebuilt from the real gun's published numbers (overall length, barrel, sight radius, sight
height) and laid out to match them. Side views beside the numbers: /mnt/project-files/front-guns/real-measurements/.
- [ ] Order an M16A1 from the locker (N): a loop carry handle with the rear sight at its back, smooth three-sided
      handguards, a tall A-frame front sight, a long fixed stock, a slotted flash hider. No rail slots on top.
- [ ] Order an M4A1: shorter (14.5-inch barrel), a ribbed round handguard, the same tall front sight, a small fixed
      rear sight on the rail, the stock pulled out to the last stop.
- [ ] Aim down the iron sights (RMB) on each AR: the rear sight and the front post line up at the same height.
- [ ] AKM, AK-47 and AK-74: the magazine, trigger and grip sit further back under the receiver than before (the hand
      is further from the rear sight). The rear sight leaf and the front post line up when aiming. The AK-74's brake
      is longer than the AKM's slanted one.
- [ ] M1 Garand: the receiver's back end sits over the trigger guard; the front sight is on the gas cylinder at the
      muzzle. M14 / M1A: the front sight is on the flash hider, the 20-round magazine just ahead of the trigger guard.
- [ ] Size in the hands: a rifle should look about as long as a real one against the soldier (the M16A1 from the
      shoulder to past the outstretched hand). Say if any looks too big or too small.
- [ ] Change barrels on each family at the barracks (hold Y, 1-4): short, standard and long barrels still fit the
      receiver with no gap, and suppressors, scopes and the foregrip still sit in their places.

## Endeavor: the recruit menu opens anywhere (2026-12-22)
- [ ] Press N away from any terminal: the Recruit tab shows your faction, credits, next order, locker and shop (for a blink it may read "> NEURAL NET . . . LINKING").
- [ ] Buy, Fix, Primary, Mount and Fit buttons in that tab still work, and the M prompt at a Neural Net terminal still opens the same tab.

## Endeavor: the station rebuilt, and quieter neon (2026-12-22)
- [ ] F2 → Train intro → Replay. When the doors open, the platform should have tiled walls with a green band, plaster above, benches, bins, notice boards, posters across the track, pipes over it, and real track with sleepers under the car.
- [ ] Walk the platform and the ticket hall. Each lamp sits in a steel housing and throws a clear pool of light on the floor; between pools it is dark but you can still make out the walls. Amber lamps glow over the doorways.
- [ ] Stand in a pool, then step out of it: the light meter should drop. Guards should still see you in a pool and lose you in the dark.
- [ ] The ticket booth is a real booth with windows and a TICKETS sign; the gates have arms. The carbine cache beside the booth is still there.
- [ ] In the tunnel, the live rail is a steel rail on brown insulators under a yellow board, not a glowing yellow bar. Water drips from the ceiling into puddles; shoot a puddle and it splashes.
- [ ] Shoot a guard: blood should pool on the floor under him in dark uneven patches, not a flat red circle.
- [ ] Neon everywhere (the test arena pads, lit city windows, signs, the raid gate) should glow about half as hard as before, with less bloom.
## Endeavor and Front: the bodycam look in first person (2026-12-22, Endeavor v189, Front v64)
- [ ] Endeavor, press P (or wheel in): a fine grain moves over the picture, the corners darken a little, and a dim line
      in the top left reads "> STACK . REC . hh:mm:ss" with REC blinking. Press P again: all of it goes.
- [ ] Walk and run in first person: the camera rolls and dips gently with each step; aiming (right mouse) steadies it.
      Standing still it drifts very slightly, like a hand-held camera. Shots still go where the reticle is.
- [ ] Stand in a dark room for a few seconds, then step out into a lit street or under a lamp: the picture is too
      bright for about a second, then settles. Going back into the dark it is darker first and opens up over a few
      seconds. It should never brighten the station's dark stretches much.
- [ ] Low-light eye (U) on and off in first person: the light level comes back the same as before.
- [ ] Front: the same grain, edges and sway always; the corner line reads "> LINK . REC . hh:mm:ss".
- [ ] Front: shoot a wall, a truck, wood, glass and the ground: each throws its own dust, sparks, splinters or glitter
      and leaves a small hole, like Endeavor's.

## Endeavor and Front: the eye in first person (2026-12-23, Endeavor v196, Front v66)
- [ ] First person (Endeavor P, or the Front): every 5 to 11 seconds the view blinks, very quickly, with soft lids
      from above and below (dark red outside in daylight, black in the dark). No blink while aiming, holding the left
      mouse button, or for a few seconds after a fight or a wound.
- [ ] Turn quickly left and right: the view tilts a little into the turn. Flick and stop: the view carries on a hair
      and settles back. Aiming makes both smaller. Shots still go where the reticle is.
- [ ] Look toward the sun with open sky between: a soft glow with faint rays sits on it, and the whole picture goes a
      little lighter and flatter. A building in the way takes it off.
- [ ] Look at a bright lamp close by (station or lift street): a small soft glow on it, gone when a wall hides it.
- [ ] Far away things (past about 200 studs) are slightly soft; anything at fighting range is sharp. Endeavor third
      person: the city's own soft distance as before.

## Endeavor: a pre-rendered opening for the train ride (2026-12-23, Endeavor v197)
- [ ] Start the train ride (a new character, or F2 > Train intro > Replay): before the title, a 4-second shot of the
      empty car plays, rendered in Blender: the camera drifts down the aisle while warm tunnel lamps sweep past the
      windows. It fades in and out, then the live ride starts as before. Space skips it.
- [ ] Judge: is the rendered look worth more scenes like it, even at 12 pictures a second? If the pictures load
      slowly, the shot is left out (after at most 6 seconds) and the ride still starts.
