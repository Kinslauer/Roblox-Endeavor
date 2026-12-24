# The train intro: style and feel (DRAFT: Andy's card picks in, references still to come)

Reread this file before every change to the train intro (src/client/Intro.lua, src/server/Subway.lua car block,
IntroKit, the car and cloak models, the flipbook opening, its sounds). A change that breaks a rule here is changed
or dropped; a rule changes only when Andy says so.

## Scope (Andy, 2026-12-24: "start small ... until it's perfect, don't go any further")
- One area: the Line 9 car, from the first frame to the doors opening. Nothing past the doors is touched in this pass.
- One character: the conduit on the bench.
- One action that must feel good: customizing on the ride (Andy's pick, 2026-12-24). Everything can change: body
  (build, skin, face, hair, scar, eyes), gear (hood, mask, visor) and colours (coat, trim).
- It happens on the conduit's own reflection in the dark window beside the seat, never in a menu (Andy's pick).
- Worked out first in a three.js browser prototype (Andy's pick): tools/prototype/train-intro/index.html, then
  ported to Roblox. The real game keeps the pre-rendered opening in front of the ride (Andy's pick).
- One change at a time. Each change gets a before and after still, and Andy's word before the next.

## References and what to take from each
(Andy's library goes here: pictures, clips, music. One line each: what to take, and what to leave.)

## The feel
One feeling per beat, in order (Andy's pick "All three in order"):
- Riding: lonely mystery. The car is near empty, the window is black, amber lamps sweep by, a tube flickers, the
  face in the glass is a stranger's until it is made yours.
- The brake: dread. The squeal, the lamps slowing, the lit platform drowning the reflection.
- The draw: cold readiness. Stand, step to the door, the doors open, and the car waits: your own press draws the pistol and racks it.
(Andy may add what makes each feeling, as in his cat example.)

## Style rules (proposed from Andy's earlier picks; confirm or change)
- Colours, five only:
  1. Tunnel black, blue-grey: (10, 12, 16)
  2. Worn car laminate, dirty cream: (150, 144, 128)
  3. Sodium lamp amber, the light that passes the windows: (255, 168, 88)
  4. Bone, for every line of text: (218, 212, 192), the UI kit's Text
  5. Oxide red, for one thing only at a time (a warning lamp, the brake): (170, 52, 40)
- One kind of light: the car's own tired fluorescent strips, plus amber tunnel lamps sweeping past the windows. No
  other coloured light inside the car.
- One font: Oswald (the UI kit's Title), all caps, spaced.
- Text is machine text and terse (show, don't tell): the title, the car display, nothing that explains.

- The face is always obscured: the lower half is covered by a respirator, a wrap or a cybernetic jaw, on every look
  (Andy, 2026-12-24). There is no bare choice.
- The pistol rides in the thigh holster from the first frame, and only the player's own press draws it (Andy,
  2026-12-24). It never draws by itself; it comes straight up out of the leather, in the hand.

## Things we do not want to see
- Neon everywhere, purple or magenta gradients, cyan glow on things inside the car.
- Any line of text that explains a control, the story or a system.
- Blotchy textures, large mottles, a bright sky mirrored in metal (no low-frequency noise in height or roughness maps).
- A floating or sinking body, a seat that does not meet the body, a cloak that tents, clips or billows like a flag.
- The camera inside a wall, a body or the bench; hard cuts that jump; a pose that snaps.
- Two weapons in one hand, a weapon visible before the cloak comes off.

## Change log
- 2026-12-24: prototype 3: a thigh holster, the draw on the player's press (E or left click), masks are Respirator /
  Wrap / Jaw plate with no bare face; the Jaw scar went, since every mask hides it.
- 2026-12-24: prototype 2, "just needs a better modeling job" (Andy): a real human head and hands, a simulated jacket
  and hood, modelled gear, car, tunnel, platform and pistol. Layout, timing, camera and the kind of light are as in prototype 1.
- 2026-12-24: Andy's card picks written in; first browser prototype.
- 2026-12-24: draft written from Andy's method; references, feel and the action to perfect still open.
