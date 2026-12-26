# Endeavor: the canon

This is the story of Endeavor as it stands in the game. It is the reference every new addition is checked against.
Started 2026-11-12 at Andy's request: "every new addition consults the canon and anything outside is rejected or
changed to fit".

How to read it:
- **Canon** is true and is already in the game (a place, an object, a line of machine text, a fragment).
- **Hinted** is in the game only as a hint. Keep it a hint. Never state it in text.
- **Truth** is decided by Andy but not yet shown in the game. It is what new work builds toward. Like everything
  else, it reaches the player only through places, objects and hints, never stated in text.
- **Open** has no answer yet. Andy decides. Until then, new work must not answer it, and must not contradict the
  limits written under it.
- The source of each fact is in brackets: who decided it and where it shows in the game.

## The rules for new work (read before adding anything)
1. Read this file before you add a place, a character, an item, a line of text or a system with a story reason.
2. Check the addition against every **Canon**, **Truth** and **Hinted** line. If it contradicts one, change the addition to fit,
   or drop it. Do not quietly change the canon to fit the addition.
3. If an addition needs a new fact, write the fact here in the same commit, marked **Canon** (if the game now shows
   it) or **Hinted**, with its source. If the fact answers an **Open** question, stop and ask Andy first.
4. Show, don't tell (Andy, 2026-10-31). The game never explains its lore in a banner or a tutorial. The story is told
   through places, objects, terse machine text ("> STACK RESIDENT . . . REBOOTING"), contact lines and fragments.
   Contacts and fragments hint; they never state.
5. Everything is original to Endeavor. Draw on genres, never on a named game's characters, art, places or story.
6. Names and words in the game are fixed once used. Use the glossary below; do not invent synonyms.

## Glossary (the game's own words)
- **Conduit**: a player in Endeavor. A person who lives as an uploaded consciousness in a body. [Andy 2026-10-31]
- **Stack**: a conduit's uploaded consciousness. It can be "resident" (uploaded) or "none". [Andy 2026-10-31]
- **Reboot**: what death is for a conduit whose stack is uploaded. [Andy 2026-10-31; death screen]
- **Recruit**: a clone soldier on the Front that a conduit's stack links into. [Front]
- **Link / unlink**: a conduit's stack joining a recruit / leaving it. [Front machine text]
- **Neural Net**: the terminals in the city that link a conduit to the Front ("tap in"). [NeuralNet terminals]
- **The hour / the cycle**: the hourly reset of the world. Never called "reset" in the game's text. [Cycle]
- **Line 9**: the train line that brings stack hardware up into the city. [Claude 2026-11-10; the arrival]
- **Stack hardware**: what Line 9 carries: new bodies, and the tanks recruits grow in. [Claude 2026-11-10; crates]
- **Bay**: a hideout site, seen as a Line 9 delivery point ("LINE 9 . BAY 07"). [Claude 2026-11-10]
- **Fragment**: a recovered piece of the truth, read into the stack's ARCHIVE. [Clues]
- **Stack tag**: what is left on a dead body of the link between a body and its stack: a conduit's remains and a
  fallen recruit each carry one. Traders and the Front's lockers pay for them. [Claude 2026-11-12, round 3; Hinted]

## The world

**Canon**
- The planet is almost all industry and pollution. Green survives only in a few small pockets. [Andy 2026-11-10;
  the megacity, the valley]
- The megacity is a ruined cyberpunk city: a core of four districts (Transit Hub, Corp Plaza, The Sprawl, Blackout
  Zone) around the Crossroads, ringed by industrial districts (Scrap Sea, The Foundry, The Sumps, Slag Flats, The Hab
  Blocks, The Stacks, Pylon Fields). Toxic sludge burns. [megacity]
- The city's green pockets are The Last Garden, The Rootwork and Fernwell. They heal the body. [megacity]
- North of the city wall is a dead valley, reached by the Scarp's switchbacks, with Verdant Reach hidden in it: the
  one living settlement, with a market. [frontier]
- The world is wrecked but inhabited: raiders, Brutes, Shockers, Wardens, rival conduit crews. [NPCs]
- Raiders camp in the core's empty lots behind walls of scrap sheet, round burn barrels, with a stash; the lots between
  the towers are the footings of pulled-down blocks, rubble and dead cars. [Claude 2026-12-11; Lots]
- Off the Transit Hub, behind a barricade of dead cars, a short core street is held by armed sentries in corporate
  plate. They hold it because a Line 9 freight lift comes up on it: three lift cabs stand along the street and at the
  junction at its end. The armoured carriers at the junction are old wrecks with no markings, and nobody drives them.
  The street keeps its power on its own fuse box ("CIRCUIT 4 . STREET"); the lift's lamps are on another circuit.
  [Andy 2026-12-09; the lift street, Endeavor v130]
- A conduit who dies in the street wakes in a new body in the last Line 9 lift cab it passed, with the contract's
  kit: Line 9 brings the body up there instead of to the bay. Out of fire the body mends by itself, but an open bleed
  or a break stays until it is treated. [Andy 2026-12-09]
- The Broker posts a contract to clear the site: a locked case on the corner shop's roof. It pays only once its
  contents are carried home. [Andy 2026-12-10]
- Most people with money uploaded their stacks and left. The conduits are the ones still here. [Andy 2026-10-31]

**Truth**
- Conduits try to leave, and fail. The only routes out they have ever found drop them into the Front. Every
  expedition beyond the city ends in a reset: they can never get far enough before they need to extract.
  [Andy 2026-11-12] (Read with the game as it stands: the valley north of the wall is as far as anyone gets; the
  border peaks are where expeditions turn back or end. Nothing in the game may show a conduit getting further.)

**Hinted**
- The rich who "left" did not go anywhere physical. Fragment "The Departed": a receipt for one stack, one upload,
  one exit, signed by a name on a city tower that nobody living has.
- The city's street paper (2026-12-10, Claude, the detail pass): posters sell UPLOAD, "leave it all behind, one stack,
  one exit", with no seller named; MISSING notices from the Sprawl; BOUNTY: ASK THE BROKER; LINE 9 FREIGHT, UP
  ONLY. Graffiti answers them: NO CARRIER, STACKS ROT, WHO SIGNS. Shop signs name trades (noodles, clinic, repair,
  rooms, pawn, parts, bar) in English and Japanese; street signs name districts. No sign or poster names a
  corporation (open question 2). [Streetbill atlas: tools/textures/streetbill.py]

## The stack and death

**Canon**
- A conduit uploads its stack once, through the hideout computer. That first log-in is initialization
  ("> INIT 1/1 . . . STACK READ . . . RESIDENT"). From then on the computer runs on the conduit. [Andy 2026-10-31]
- With an uploaded stack, death is a reboot: what the stack knows survives (contacts, contracts, the ARCHIVE), and the
  conduit wakes at its hideout computer ("> STACK RESIDENT . . . REBOOTED"). [Andy 2026-10-31; Claude 2026-11-10]
- Without an upload, death is the end of that conduit: "> NO STACK . . . NO RECOVERY". Everything the body carried
  and knew is lost. A new body arrives up Line 9. [Andy 2026-10-31; Claude 2026-11-10]
- The body is always lost on death. Gear drops where it falls, for anyone to take. Bodies stay. [permadeath]
- The hideout and the route north belong to the crew and outlive any one conduit. [Andy 2026-10-31]
- Contacts, the computer's apps and fragments are learned by meeting people in the world. [Andy 2026-10-31]

**Canon (Endeavor v109, round 5)**
- On death an uploaded stack keeps one small slot of what it uploaded: data shards and chips, never materials.
  Without an upload the slot dies with the body like everything else. [Andy 2026-11-12: "data uploaded from the
  stack upon death is kept in an inventory slot"; the STACK slot]
- A conduit keeps what it earns only by bringing it home: xp and credits earned out in the city are carried until
  the body is in its own bay ("> BANKED"), and lost if it dies first. [Andy 2026-11-12: "You must extract to keep
  what you find"]
- Every body is a Line 9 batch ("LINE 9 . BATCH 0417"), and batches differ: each gives its body a small bonus to one
  attribute, a rare batch a strong one. About one body in a hundred is empty: it cannot hold a flicker or a skill,
  and is harder for it. A batch is not a class. [Claude 2026-11-12, round 5; fits the stack hardware canon]
- The Broker grades conduits, GRADE 4 up to SPECIAL, by trials on the RAIDS board. A grade opens the Blackout gate
  and the harder contracts. The stack remembers its grade; a trial in hand fails with a death. [Claude 2026-11-12]
- Vows are sworn at the hideout computer: OPEN BOOK, LIGHT HAND, THIN SKIN. The machine says only the name.
  [Claude 2026-11-12]
- In the Rootwork, four standing stones (SEED, RAIN, VINE, ROOT) and a riddle cut into a root ("FIRST WHAT FALLS /
  THEN WHAT DRINKS IT / THEN WHAT CLIMBS ON IT / LAST WHAT SLEEPS IN IT"). Answered, they raise a basin of still
  water where a body lets go of what it was trained into ("> ATTRIBUTES . . . RELEASED"), once a life. Nothing
  says why it works there (open question 5 stays open). [Claude 2026-11-12]

**Truth**
- Conduits can build a humanoid drone and send it out on a run in their place. It has less health, needs armour,
  is poor in melee and good with guns. [Andy 2026-11-12]

## Line 9 and the arrival (Claude's links, 2026-11-10; Andy may revise)

**Canon**
- A new conduit arrives riding a Line 9 train, cloaked and armed, into a dead station at SUBLEVEL 3. The station is
  held by sentries. At its bottom the CONTROL room holds the line's manifest. [the arrival]
- The manifest: "INBOUND: 1 . OUTBOUND: 0 / CARGO: STACK HARDWARE, 40 CRATES / DELIVERY: FREIGHT LIFTS, CITY BAYS
  01-12 / CONSIGNEE: WHOEVER SIGNS / NOTE: NOTHING ON THIS LINE COMES BACK DOWN." [Config.Tutorial.Manifest]
- A service lift takes the conduit up into the city, into a freight lift at one of the twelve bays. Each bay is a
  hideout site. Unclaimed bays hold crates stencilled STACK HARDWARE. [freight lifts]
- Signing the manifest at a bay claims it; its crates become the conduit's computer. [freight lifts]
- Line 9 runs one way: up. Nothing goes back down. [manifest]
- Guns take real calibres, and a cartridge fits every gun chambered for it. The conduit arrives with a suppressed
  .22 pistol (the Whisper): a small, very quiet round that only kills through flesh. A longer make of it, the Mk IV,
  turns up with the Dealer and in strongrooms. [Andy 2026-12-22; where it is found is Claude's] The station's sentries wear
  steel helmets and plate, and carry 9mm or 5.56, the common pistol and rifle calibres; none of them carries .22.
  The sentries' rifle is a 5.56 carbine. The AK-47 fires 7.62x39 and the Garand 7.62x51 (.308): the same old
  patterns the Front is fought with.
  [Andy 2026-11-12]
- The 2011 (9mm, twenty rounds) and the M45A1 (.45) reach the city too: the Dealer sells them, strongrooms hold them,
  and rival crews sometimes carry the .45. A suppressed .45 is quieter than any other suppressed gun but the .22s,
  because its round is slower than sound. Station sentries carry no .45. [Andy 2026-12-22: "add the 2011 to Endeavor
  too the .45 platforms are quieter when suppressed"; the M45A1 in the city and where they are found are Claude's]

**Hinted**
- New conduits are themselves the stack hardware Line 9 delivers. (The manifest counts one inbound passenger among
  the cargo; the Broker: "Forty crates. Never forty-one.")

## The corporations and the underground (Andy, 2026-11-12)

**Truth**
- Corporations own Line 9, as they own everything. [Andy 2026-11-12]
- The corporations fund the Front's endless war, on both sides. [Andy 2026-11-12]
- Most corporations operate out of bomb shelters deep underground. [Andy 2026-11-12]
- The cloning facilities are in those shelters: the recruits' tanks, and the stack hardware that Line 9 carries up,
  come from there. [Andy 2026-11-12; fits Line 9 and the tank plates]
- The shelters also hold the barrens: halls where the corporations keep cybernetic brain slaves, wired to screens,
  making power with their own hands. [Andy 2026-11-12]
- The world the conduits experience seems to run on the power the brain slaves make. Conduits and slaves live in
  symbiosis: once a conduit tried to free them, and lost the connection to his stack. [Andy 2026-11-12]
- Players can go down to the shelters and the barrens. Something in the game leads them there, either an incentive
  or the story. [Andy 2026-11-12] Limit from the canon: the way down is not Line 9 (it runs up only, and nothing
  goes back down on it).
- Conduits can use the brain-slave tech themselves: to trap an enemy and enslave it for their own needs. A trapped
  enemy can be released (and remembers), reprogrammed and sent to the Front to fight for its conduit, or it breaks
  free and later finds the conduit out in the world as an invader. [Andy 2026-11-12]

**Canon (Endeavor v112 + Front v44, round 7: the slave tech in a conduit's hands)**
- A Neural Shackle takes a beaten body down the line to its conduit's holding frame, where it stands pale, as the
  barrens' slaves do. It is given a unit number ("UNIT nnnn"), never its old name. [Thralls]
- Released, it walks free and remembers: an hour later an unsigned crate comes up Line 9 to the bay. Reprogrammed,
  it is written for the Front and fights beside its conduit's recruit, and dies for good like any recruit. Kept, it
  may break out (a running generator holds the frame shut) and later hunts its conduit in the city, harder than it
  was. [Thralls; the Truth above]
- The conduit's humanoid drone: the body rests in the bay's proxy frame while the conduit runs the drone. A lost
  drone costs what it carried, never the stack: the stack never left the bay. [Proxy; fits "The stack and death"]
- Natural dogs live only in the green pockets, as all natural life does; the cyberdog, the drone and the hybrid are
  made. [Companions; fits the pocket Truth]

**Canon (Endeavor v94, Claude's build of the way down; Andy chose "story and incentive")**
- A service shaft on the Sumps plaza ("SERVICE . S4 . NO ENTRY", a winch, a red lamp, a hum through the grate)
  drops to Barrens Hall 2 in Shelter 4: a pipe gallery, the hall, and the overseers' office. [Barrens]
- In the hall the brain slaves stand at stations in rows: pale figures working cranks, each wired from the head into
  a trunk cable, each with a screen reading its OUTPUT. Overseers patrol; the office console counts HANDS and
  OUTPUT. The office stores hold implants and cells, more than anything in the city. [Barrens]
- Unhooking a slave is never a clean win: the figure slumps, the lights of its row go out, the overseers hear it,
  and the conduit's own link kicks back. It loses health, and an uploaded stack loses its upload ("> STACK . . . NO
  CARRIER") until the conduit logs in at its computer again. [Barrens; fits the symbiosis above]
- The hour reaches the barrens like everywhere outside the green pockets: every hour the slave is back at its crank.
  [Barrens]
- Signs down there name places (S4, Barrens, Hall 2), never a corporation (open question 2).
- (Endeavor v111) A WORK ORDERS board at the shaft foot hands out orders to whoever takes them: drain the pipe
  gallery, carry a STACK HARDWARE crate to the freight cage, blind the office's OUTPUT counter, copy the HANDS roll,
  hold the freight cage while it climbs. Who posts the orders is never said (open question 2). The S4 store, a wire
  cage in the hall's corner, opens only to an S4 store key. [Runs, Keys]

**Hinted**
- Fragment "Shift Card" (by the shaft head): a punch card for S4 . BARRENS . HALL 2, clocked in every hour, never
  out. Fragment "Hands" (in the hall, after the card): "he came down to cut them loose. he got one. the lights went
  out in both of them. he never found his way back in." (Andy's conduit who lost his stack.)
- The Broker feels something under the Sumps plaza; the Fixer says the Sumps drain people who are curious; the
  Dealer's best lenses "came up a shaft in the Sumps. I didn't ask whose they were."

**Canon (already in the game, now explained by the Truth above)**
- Line 9 comes up from below the city (the station is at SUBLEVEL 3), and nothing goes back down. [the arrival]
- The manifest's consignee is withheld, and the Front Dispatch is stamped by both factions at once. [Config, Clues]

**Hinted (how this may reach the player)**
- Corporate marks on Line 9 hardware, the tanks and the Front's supply crates, never with a company explained.
- The barrens only through traces: power lines running down, a fragment, a contact who will not talk about it.

## The hour (the cycle)

**Canon**
- Every hour the world dematerializes and comes back exactly as it was: everything broken is whole again, loose
  remains are gone, contacts stand in new places and say new lines. People stay where they stand with what they
  carry. Hideouts are untouched. [Cycle]
- It shows itself: debris flickers, colour drains, a second of white. No countdown, no explanation. [Andy 2026-10-31]
- The green pockets stand outside the hour: colour does not drain there, and what lies there is not cleared.
  [Claude 2026-11-10]

**Truth**
- Every hour the time of day changes. Sometimes it moves on naturally (dawn, midday, night), but it can come in any
  order. [Andy 2026-11-12]

**Canon (Endeavor v111, round 6)**
- The hour picks the time of day (dawn, day, dusk, night; half the time the next one in order) and the weather
  (clear, rain, fog). Nothing announces it. In the dark, rain and fog, guards and hostiles see less far; rain hides
  footsteps in the open. [Sky; Andy's Truth above]
- The green pockets keep their own quiet afternoon whatever the hour picked (their "outside the hour" holds for the
  sky too). [Claude 2026-11-12; fits the pocket Truth]
- In the rain the streets run wet: dark, glossy, puddled, the signs' light smeared across them. Low mist lies in the
  streets at night and in fog; brown smog hangs over the stacks, the scrap sea and the foundry; the wind of the hour
  carries paper and soot. Soot, rust and damp stain every wall. Moss grows only at the edges of the green pockets and
  on the sludge banks; nowhere else in the city is anything green. [Claude 2026-12-25; Andy's cards: wet only while
  it rains, smog over the stacks, moss near pockets and drains only]
- The hour also relocks the strongrooms and the S4 store cage and fills their crates again: a locked room comes
  back like everything else. [Keys]

**Truth**
- In the green pockets grass grows, trees and flowers bloom, and the hour's effects are nullified, for reasons
  nobody knows. [Andy 2026-11-12]

**Truth**
- There is some kind of glitch or disconnection between reality and what the conduits experience. Little more is
  known, and more is to be uncovered as the game goes on. [Andy 2026-11-12]
- The green pockets are where the hour does not reach (see above). Andy's guess, not settled: the connection to the
  old earth may be strongest there. [Andy 2026-11-12]

**Hinted**
- The world is not what it looks like. It may be a held, repeating record. Fragments: "Hour Zero" ("RESET HOLDS.
  SUBJECTS UNAWARE. BEGIN AGAIN AT HOUR ZERO."), "Lamp Count", "The Gatekeeper" (a guard who always stands back up
  facing the city), "Seed Packet" (a strain named for tomorrow's date), "Pressed", "The Door" ("outside the hour").
- The Neural Net does not really run to the Front; it runs "up" to something labelled ARCHIVE (fragment "Uplink").
- Hideouts keep through the hour, and the Fixer wonders why.

## The Front

**Canon**
- The Front is a separate war world, Cold War in look and weapons: Union (blue) against Pact (red), with no rounds and
  no end. A moving hill and the ever-tipping ticket scales decide who is winning. [Andy; Front]
- A conduit taps in at a Neural Net terminal and its stack links into a recruit: a clone grown in a stasis tank. The
  tanks are Line 9 stack hardware ("LINE 9 . STACK HARDWARE . nn/40"). [Front; Claude 2026-11-10]
- The first link: the recruit wakes panicking in the tank, remembers the battlefield in flashes ("> STACK SYNC"),
  drops down a chute into a barracks where the conduit's kit waits, and trains in a wireframe simulation of a city
  before it is sent to the field. [Andy 2026-11-10; Front intro]
- A clone leaves the tank bare but for a wrap. The barracks gives it the basic battle attire: undershirt, trousers,
  boots, its side's armband. Everything over that is kit the conduit shipped, and it can be stripped from the body.
  [Andy 2026-11-12]
- Cybernetics on the Front come shipped from the conduits, like the rest of a recruit's kit. A clone wakes with the
  limbs its conduit sent already fitted. [Andy 2026-11-12; the fitting before waking is Claude's]
- Recruits die for good. Their gear drops damaged. Their bodies calcify where they fall, and the dead build the hills
  the war is fought over. [Andy 2026-11-10]
- The conduit is not hurt by a recruit's death; it costs gear. The conduit can unlink at its own base or between
  recruits and goes back to the city, to the terminal it left from. [Andy 2026-10-31; Claude 2026-11-10]
- What the Front gives back is credits, spent in the city (the Reach's trader, the hideout computer's HOUSE and
  MARKET). [Recruit, Terminal]
- One glade on the Front is the last green there. [Andy 2026-11-10; Front world]

**Truth**
- The Front has been forgotten by progress. It has looked the way it does now since the 1970s. Nothing is made
  there: everything on the Front (weapons, kit, tanks, recruits) arrived by shipment. [Andy 2026-11-12]
- A recruit can change small parts of its gun in the field (a scope, a muzzle device, and a barrel where the pattern
  has a quick change); every other change is a barracks job. Guns are known by their model designation, not by a
  maker. [Andy 2026-11-12: "Front soldiers can do it on the fly with smaller attachments or quick change barrels.
  But they can do everything at the barracks"]
- Guns of one pattern take each other's barrels and muzzle devices (AK-74 and AKM; M4A1 and M16A1; M1A and M14). [Front]
- The Front's guns are real Cold War patterns (AK, AR, Garand and M14, 1911, service revolver), and they come as
  parts: a locker order can fit a different barrel, muzzle device or sight to the same receiver. A few later arms
  (the Glock 17, the M45A1, the double-stack 2011) are there too, and the Garands there are chambered in 7.62x51; like everything else they arrived by shipment, and neither side makes them. The automatic pistols take the rifles' suppressor. [Claude's, from Andy's .45 line of 2026-12-22]
  [Andy 2026-11-12: "All the cold war era weapons ... should be remade in game, like the glock, ak47, m1 garand"]
- Modern weapons do reach the Front, by shipment like everything else. The world itself (places, structures, kit
  outside the guns) stays as it has been since the 1970s. [Andy 2026-11-12, choosing "Modern guns shipped to Front"]
- The conduits supply the Front. Each conduit can link into, and supply, as many recruits as it can afford.
  [Andy 2026-11-12; fits the recruit locker, where a conduit orders recruits and kit with its own credits]

**Hinted**
- The war is managed, not fought to be won. Fragment "Front Dispatch", stamped by both factions: "Ticket scales reset
  to balance. Recruit losses: acceptable. Conduit retention: nominal." The Dealer: "Recruits come back as hills. You
  come back as you. Somebody's paying for the difference."

## The people

**Canon**
- Three contacts, met in the world, each brings an app online on the hideout computer:
  - The Broker (at the Verdant Market): RAIDS, contracts on sites, bounties and the Blackout raid.
  - The Fixer (under the Crossroads span): HOUSE, materials for the hideout.
  - The Dealer (on the Scarp Overlook): MARKET, cybernetics "pulled from people who no longer need them".
- Contacts change place and line every hour. A few of their lines slip and show they half-notice the hour.
  [Contacts, Clues]
- Rival conduit crews work the same contracts out in the valley. [Frontier]
- The Gatekeeper guards the Scarp Overlook and has died there countless times. [Frontier, fragment]

**Hinted (Claude's addition, 2026-11-12; Andy may revise)**
- A doctor works a cot beside the trader in Verdant Reach and mends anything, lost limbs too, for war credits.
  Nothing is said about who he is. [wounds round]

## Power in the body

**Canon**
- Conduits fight with flickering cursed energy: timed strikes chain into a Black Flash and the Zone. [Andy]
- Cybernetics replace eyes, ears, nose, core, arms and legs. They are ripped in and out on an Autonet table at a
  hideout, at a cost in blood. [cybernetics]
- Conduits can devour the remains of the dead for strength. [Andy]

**Open**
- What cursed energy is in this world, and why conduits have it. Limit: it belongs to conduits' bodies; never give it
  to recruits on the Front.

## Open questions (Andy decides; new work must not answer these)
1. What the glitch behind the hour is, beyond "a disconnection between reality and what conduits experience"
   (Andy, 2026-11-12: "more can be uncovered as we go"). Limit: never confirm it in text. Fragments may only add
   evidence, one piece at a time.
2. Which corporations, by name, and who signs as the withheld consignee. (That corporations run Line 9 and fund the
   Front is now Truth.) Limit: nobody in the city can name them yet.
3. Where "up" goes, and what the departed rich became. Limit: no one who left is ever met.
4. How shipments reach the Front, and why it was left in the 1970s. (That it is forgotten by progress, supplied
   only by shipment, and that the conduits supply it, is now Truth.) Limit: the two worlds must stay visibly different eras in their places;
   only shipped goods such as weapons may be modern on the Front.
5. What the green pockets really are, and whether Andy's guess (the connection to the old earth is strongest there)
   is right. Limit: they stay rare, small and quiet; no text confirms the guess.
6. What stops conduits from getting far enough, and what lies beyond. (That they try and always fail is now Truth.)
   Limit: no exit exists in the game; a conduit never gets further than the valley.
7. Whether the world truly runs on the slaves' power ("seems to"), and what freeing them would do beyond cutting a
   stack's connection. (The symbiosis is now Truth.) Limit: freeing them is never a clean win for a conduit.
8. Whether there are other ways down, and what else the shelters hold (the corporations' own floors, the cloning
   facilities). (One way down, the Sumps shaft to Barrens Hall 2, is now Canon.) Limit: not by Line 9.

## Change log
- 2026-12-23: Line 9 way posts (Andy's card picks "Both" and "A fixed first job"; the links are Claude's, Andy may
  revise). Old freight way posts marked "LINE 9" stand at the city's street corners, dead. They light only for the
  conduit they are routing, toward its bay or its freight work. A new body's first freight job is assigned by the
  bay's terminal, for the bay's own district. Who routes or assigns is never said (open question 2 untouched).
- 2026-12-23: FREIGHT on the bay computer (Andy: "No clear loop to play"; the link is Claude's, Andy may revise). The
  computer is built from Line 9 crates, so it lists the line's freight from the first log-in, with no contact:
  "LINE 9 . FREIGHT HELD . <district>", one per core district. Whoever lives there holds the crates; putting four of
  them down clears the entry and credits the conduit, paid when the pay is home. Who posts the freight and who pays
  is never said (open question 2). The Broker's RAIDS, the Fixer and the Dealer are unchanged and still must be found.
- 2026-12-22: the 2011 and the .45 in the city, and suppressors on the Front's pistols (Andy's request; places and prices
  Claude's). Sentries still carry only 9mm and 5.56. Nothing here touches an open question.
- 2026-12-11: the core's lots filled (Endeavor round "Fill and light the city"): raider camps behind scrap walls in
  the empty lots, ruins and dead cars (Claude, from Andy's "Both" / "Mix of both"). The lift cabs' own lamps follow
  the canon line that the lift's lamps are on another circuit. Nothing here touches an open question.
- 2026-12-10: the street detail pass (Endeavor v156): posters, graffiti and shop signs on the city's walls (Hinted
  line under "Hinted" in The world). They repeat what the game already hints (the upload, Line 9 going up, the
  Broker, NO CARRIER) and name no corporation; nothing here touches an open question.
- 2026-12-10: the lift street (Endeavor v130), from Andy's street mission prompt: the sentries' street off the Transit
  Hub, its Line 9 freight lift and cabs, the reboot in the last cab passed, the Broker's roof contract (all Andy's
  answers, now Canon). Claude: the fuse box's sign, the junction left unnamed (the Crossroads is elsewhere), the
  low-light optic as an Eyes implant the Dealer sells. Nothing here touches an open question.
- 2026-11-12: round 7, things you make (Endeavor v112 + Front v44): Andy's slave-tech Truth is now Canon (shackle,
  holding frame, release that is remembered, reprogrammed for the Front, escape and invasion); thralls are given unit
  numbers, not names (Claude). The humanoid drone and the companions; strays only in the green pockets. Nothing here
  touches an open question (open question 7 stays open: shackling is not freeing).
- 2026-11-12: round 6, world and money (Endeavor v111): the hour's time of day and weather are Canon (Andy's Truth);
  the green pockets keep their own sky (Claude). Strongrooms in the core districts and the S4 store open to keys and
  relock each hour. The work orders below the Sumps come from nobody named. The Fixer can send a Line 9 consignment
  up to a bay's freight lift (Line 9 still only runs up). Parties, trust with contacts, swaps, the conduits' exchange
  and bay fuel carry no story of their own; nothing here touches an open question.
- 2026-11-12: round 5, builds (Endeavor v109): Andy's stack slot and extraction are now Canon; Line 9 batches and the
  empty body; the Broker's grades; vows at the computer; the still basin in the Rootwork (it hints at nothing about
  what the pockets are). Chips are skill modules sold and found like implants; nothing here touches an open question.
- 2026-11-12: round 4, stealth (Endeavor v108): the station's sentries and the barrens' overseers work shifts and
  some sleep on them (Canon, Claude's addition); a held guard will say how many of his crew are on shift; sleeping
  darts in a .22 case; a soot poncho; the sentries' own slate uniform. Nothing here touches an open question.
- 2026-11-12: round 3, guns and ammo: guards carry radios that call the whole level (Andy: an EMP .22 kills them; on
  plate there is no alert, on flesh the guard feels it); stack tags on the dead (Hinted, Claude's word, see the
  glossary); the Front's AP and soft point ammunition comes by shipment like the guns.
- 2026-11-12: Endeavor v104 / Front v39, wounds: a doctor in Verdant Reach (Hinted, Claude's addition). Scars last one
  life (wiped with the body); nothing about them is story.
- 2026-11-12: Andy's notes on the reference pick list (docs/Reference-Picks-Plan.md): the stack keeps a data slot
  through death; finds are kept only by extracting; the hour changes the time of day in any order; conduits can use
  brain-slave tech to trap enemies (release, reprogram for the Front, or they escape and invade); humanoid drones.
- 2026-11-12: Andy: long guns. A 5.56 carbine (the sentries' rifle), the AK-47 in 7.62x39, the Garand in 7.62x51.
  Claude placed them: 7.62x39 with raiders, 7.62x51 with the valley's rival crews (Hinted, Andy has not confirmed).
- 2026-11-12: Andy: cybernetics on the Front come shipped from conduits.
- 2026-11-12: Andy: modern guns reach the Front by shipment; the Front's places stay 1970s.
- 2026-11-12: Andy: realistic ammunition. Calibres (.22, 9mm, 5.56) shared between guns; the Whisper is a .22; the
  sentries carry 9mm or 5.56 and their helmets stop a .22.
- 2026-11-12: Endeavor v94, the way down: the Sumps shaft, Barrens Hall 2, unhooking, fragments "Shift Card" and
  "Hands", three contact lines. Question 8 narrowed.
- 2026-11-12: Andy: recruits can be stripped of all gear; the basic battle attire is acquired after leaving the tank
  and entering the barracks.
- 2026-11-12: Andy: the conduits supply the Front; each can link into and supply as many recruits as it can afford.
- 2026-11-12: Andy's answers to 7 and 8: the world seems to run on the brain slaves' power; conduits and slaves are
  symbiotic (a conduit who tried to free them lost the connection to his stack); players can go down to the shelters,
  drawn by an incentive or the story. Questions 7 and 8 narrowed.
- 2026-11-12: Andy's answers to 4, 5 and 6: the Front was forgotten by progress, looks as it has since the 1970s and
  gets everything by shipment; pockets grow and bloom and nullify the hour (maybe the old earth's connection is
  strongest there); conduits try to leave, find only routes into the Front, and every expedition beyond the city
  ends in a reset. Questions 4, 5 and 6 narrowed to what is still unknown.
- 2026-11-12: Andy's answers: the hour is a glitch or disconnection between reality and what conduits experience;
  corporations own Line 9 and fund both sides of the Front; corporations, cloning facilities and the barrens of
  brain slaves are in underground bomb shelters. New open questions 7 and 8.
- 2026-11-12: written from the game as of Endeavor v90 / Front v26 and docs/DESIGN.md "The stack" (Andy's request).
