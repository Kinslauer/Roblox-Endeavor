# The guns' uploads and their ids (2026-12-22). Three steps, run from the repo root after firearms.py has built out/:
#   python gun_ids.py upload   uploads every gun model whose FBX is not in out/gun_uploads.txt yet (needs ROBLOX_API_KEY)
#   python gun_ids.py write    writes the ids into Assets.GunKit, Assets.Intro.Holster and shared/GunParts.lua
#   python gun_ids.py list     names what would be uploaded
# out/gun_uploads.txt holds "name assetId" lines (later lines win); out/gun_hashes.json what each id was made from, so a
# second run only sends what changed and an upload that failed is simply tried again.
import hashlib, json, os, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
import gunparts_lua

S = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(S, "out")
IDS, HASHES = os.path.join(OUT, "gun_uploads.txt"), os.path.join(OUT, "gun_hashes.json")
ASSETS = os.path.join(S, "..", "..", "src", "shared", "Assets.lua")
ACC = ["Suppressor", "Compensator", "ScopePSO", "ScopeColt", "Foregrip", "HoloBox"]


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return f.read()


def kit_names():
    block = re.search(r"Assets\.GunKit = \{.*?\r?\n\}", read(ASSETS), re.S).group(0)
    return re.findall(r"^\t(\w+) = \d+", block, re.M)


def names():
    out = ["Gun_" + n for n in kit_names()]
    for recv, muz, barrels in gunparts_lua.GUNS.values():
        out += [f"Gun_{recv}_Receiver", f"Gun_{muz}_Muzzle"] + [f"Gun_{b}_Barrel" for b in barrels.values()]
    return list(dict.fromkeys(out + ["Gun_" + a for a in ACC] + ["Intro_Holster"]))


def ids():
    if not os.path.exists(IDS):
        return {}
    return {l.split()[0]: l.split()[1] for l in open(IDS) if len(l.split()) == 2 and l.split()[1].isdigit()}


def digest(name):
    with open(os.path.join(OUT, name + ".fbx"), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def pending():
    done, seen = ids(), json.load(open(HASHES)) if os.path.exists(HASHES) else {}
    return [n for n in names() if n not in done or seen.get(n) != digest(n)]


def upload():
    seen = json.load(open(HASHES)) if os.path.exists(HASHES) else {}

    refused = []

    def one(name):
        h, line = digest(name), "not tried: the key is not allowed to upload"
        for wait in (0, 15, 40):
            if refused:
                break
            time.sleep(wait)
            r = subprocess.run([sys.executable, os.path.join(S, "upload.py"), name, os.path.join(OUT, name + ".fbx")], capture_output=True, text=True)
            line = r.stdout.strip() or r.stderr.strip()[-300:]
            if "FAILED 401" in line or "FAILED 403" in line:
                refused.append(name)  # no key permission: nothing else will go through either
            if "FAILED 429" not in line:
                break
        return name, h, line

    with ThreadPoolExecutor(4) as pool:
        for name, h, line in pool.map(one, pending()):
            print(line, flush=True)
            if re.fullmatch(re.escape(name) + r" \d+", line):
                with open(IDS, "a") as f:
                    f.write(line + "\n")
                seen[name] = h
                json.dump(seen, open(HASHES, "w"), indent=1)
    left = pending()
    print("left:", left or "none")
    return 1 if left else 0


def write():
    got = ids()
    lua = read(ASSETS)
    start = lua.index("Assets.GunKit = {")
    end = lua.index("\n}", start)
    block = re.sub(r"(?m)^(\t(\w+) = )\d+", lambda m: m[1] + got["Gun_" + m[2]], lua[start:end])
    lua = lua[:start] + block + lua[end:]
    lua, n = re.subn(r"(Assets\.Intro = \{[^\n]*Holster = )\d+", lambda m: m[1] + got["Intro_Holster"], lua)
    assert n == 1, "Assets.Intro.Holster not found"
    with open(ASSETS, "w", newline="", encoding="utf-8") as f:
        f.write(lua)
    print("wrote Assets.lua", block.count(" = ") - 1, "models")
    return subprocess.call([sys.executable, os.path.join(S, "gunparts_lua.py")])


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else "list"
    if step == "list":
        p = pending()
        print(len(p), "to upload:", *p)
    else:
        sys.exit({"upload": upload, "write": write}[step]())
