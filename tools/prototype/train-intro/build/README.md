# The prototype's models

Everything the page draws is built here by script and saved in `../assets`.

Order (Blender 4.2, output in `RIDER_OUT`, default /tmp/rider; copy the .glb files to `../assets`):
1. `blender -b --python sim.py -- coat` and `-- stand` (the jacket seated and standing), then `-- up` and `-- down` (the hood).
2. `blender -b --python rider.py` -> rider.glb (six faces, five hairs, clothes, gear, poses Sit / Stand / Ready).
3. `blender -b --python car.py` -> car.glb and tunnel.glb (tunnel bay, lamp, track, platform).
4. `blender -b --python ../../../models/gunparts.py -- hammer Whisper --export`, then `gun.py` -> gun.glb.
5. `python3 -I textures.py` -> ../assets/tex.

Sources: the head, hands, body shape, hair cards, trousers, boots, skin and eye pictures start from MakeHuman's data
(`MH_DIR`, default /home/user/scratch-mh), which its authors released as CC0 (public domain). No MakeHuman program code
is used. The jacket, hood, gear, car, tunnel, platform and pistol are this project's own.

Test: serve the folder (`python3 -m http.server`), wait for `__line9.loaded`, then drive frames with `__line9.step(seconds)`.

`rider.py` also builds the jaw plate and the thigh holster, and writes `holster.json` (where the pistol lies in the holster). Copy it to `assets/` with `rider.glb`.
