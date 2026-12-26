-- Runs the Endeavor client script against the mock with a fake LocalPlayer. Catches any error
-- in the client's top-level setup (which would otherwise kill input handling silently).
CLIENT_MODE = true
local game_, workspace_ = M.game, M.workspace
local RS = game_:GetService("ReplicatedStorage")
local Players = game_:GetService("Players")
M.mkTree({ Shared = { class = "Folder", children = TREE_SHARED } }, RS)
-- the server normally creates the remotes; build them here
local remotesFolder = M.newInstance("Folder"); remotesFolder.Name = "Remotes"; remotesFolder.Parent = RS
local src = TREE_SHARED.Remotes.source
for name in src:gmatch('"(%a+)"') do if name ~= "Remotes" and name ~= "Folder" and name ~= "RemoteEvent" then local r = M.newInstance("RemoteEvent"); r.Name = name; r.Parent = remotesFolder end end
local player = M.newInstance("Player"); player.Name, player.DisplayName, player.UserId = "Tester", "Tester", 1
local pg = M.newInstance("PlayerGui"); pg.Name = "PlayerGui"; pg.Parent = player
player.Parent = Players; Players.LocalPlayer = player
local cam = M.newInstance("Camera"); cam.Name = "CurrentCamera"; cam.CFrame = M.CF.new(0, 5, 0); cam.Parent = workspace_
-- the client folder as Rojo builds it: StarterPlayerScripts.Client = { Main (LocalScript), Movement, ... }
M.mkTree({ Client = { class = "Folder", children = TREE_CLIENT } }, game_:GetService("StarterPlayer"))
local client = game_:GetService("StarterPlayer").Client.Main
local ok, err = pcall(function() M.loadSource(client)() end)
print("client ran:", ok, err or "")
for _ = 1, 30 do M.step(1/30) end
-- movement (client/Movement): a character arrives, the controller takes over jump and dodge
local function check(label, ok) print((ok and "PASS  " or "FAIL  ") .. label) end
local char = M.newInstance("Model"); char.Name = "Tester"
local root = M.newInstance("Part"); root.Name = "HumanoidRootPart"; root.Parent = char
local lower = M.newInstance("Part"); lower.Name = "LowerTorso"; lower.Parent = char
local rootJoint = M.newInstance("Motor6D"); rootJoint.Name = "Root"; rootJoint.Transform = M.CF.new(); rootJoint.Parent = lower
player.CameraMinZoomDistance, player.CameraMaxZoomDistance = 0.5, 128
local hum = M.newInstance("Humanoid"); hum.Name = "Humanoid"; hum.WalkSpeed = 16; hum.JumpHeight = 8; hum.Parent = char
local animator = M.newInstance("Animator"); animator.Name = "Animator"; animator.Parent = hum
char:SetAttribute("Stamina", 100); char:SetAttribute("MaxStamina", 100); char:SetAttribute("Posture", 0); char:SetAttribute("MaxPosture", 100); char:SetAttribute("Charge", 0); char:SetAttribute("MaxCharge", 100)
hum.Health, hum.MaxHealth = 100, 100
char.Parent = workspace_
player.Character = char
player.CharacterAdded:Fire(char)
for _ = 1, 10 do M.step(1/30) end
local Movement = M.mockEnv.__require(game_:GetService("StarterPlayer").Client.Movement)
-- momentum: full input does not arrive in one frame
hum.MoveDirection = M.V3.new(1, 0, 0)
M.step(1/60)
local moved = rawget(hum, "_moved")
check("movement: the move direction eases toward the input", moved and moved.X > 0 and moved.X < 1)
for _ = 1, 30 do M.step(1/30) end
check("movement: and reaches it", rawget(hum, "_moved") and math.abs(rawget(hum, "_moved").X - 1) < 1e-6)
-- jump on the ground goes through the humanoid
hum.Jump = true; M.step(1/30); hum.Jump = false; M.step(1/30)
local jumped = false
for _, e in M.FireLog do if e[1] == "HumanoidState" and e[2]:find("Jumping") then jumped = true end end
check("movement: Space on the ground jumps", jumped and Movement.Action() == "Jump")
-- in the air (past coyote time) the next Space is the double jump
hum.FloorMaterial = "Material.Air"
for _ = 1, 12 do M.step(1/30) end
hum.Jump = true; M.step(1/30); hum.Jump = false; M.step(1/30)
check("movement: Space in the air double jumps", Movement.Action() == "DoubleJump" and root.AssemblyLinearVelocity.Y > 20)
hum.Jump = true; M.step(1/30); hum.Jump = false; M.step(1/30)
check("movement: only once per airtime", Movement.Action() == "DoubleJump")
-- Q in the air: a dash, once; it tells the server
local fired = 0
local before = #M.FireLog
check("movement: Q in the air dashes", Movement.Dodge(M.V3.new(0, 0, -1)) == true and root:FindFirstChild("DashVelocity") ~= nil and Movement.Action() == "Dash")
for _ = 1, 30 do M.step(1/30) end
check("movement: the dash ends on its own", root:FindFirstChild("DashVelocity") == nil)
check("movement: one air dash per airtime", Movement.Dodge(M.V3.new(0, 0, -1)) == false)
-- landing refills both; Q on the ground rolls
hum.FloorMaterial = "Material.Concrete"
for _ = 1, 3 do M.step(1/30) end
check("movement: landing ends the airborne action", Movement.Action() == "None")
check("movement: Q on the ground rolls", Movement.Dodge(M.V3.new(1, 0, 0)) == true and root:FindFirstChild("RollVelocity") ~= nil and Movement.Action() == "Roll")
-- jump right after the roll starts = long jump
hum.Jump = true; M.step(1/30); hum.Jump = false; M.step(1/30)
check("movement: a jump out of a roll is a long jump", Movement.Action() == "LongJump" and root:FindFirstChild("LongJumpVelocity") ~= nil)
local played = {}
for _, e in M.FireLog do if e[1] == "AnimPlay" then played[e[2]] = true end end
check("movement: the template's animations play", played["rbxassetid://14181171022"] and played["rbxassetid://14145234694"])
-- no stamina, no dodge
for _ = 1, 40 do M.step(1/30) end
char:SetAttribute("Stamina", 0)
check("movement: no stamina, no dodge", Movement.Dodge(M.V3.new(1, 0, 0)) == false)
-- armour changes Q: forward still rolls, sides/back become a heavy step, no air dash; light gear is unchanged
char:SetAttribute("Stamina", 100)
hum.FloorMaterial = "Material.Concrete"
for _ = 1, 40 do M.step(1/30) end
char:SetAttribute("GearWeight", 4)
check("dodge: armoured, Q to the side is a heavy step", Movement.Dodge(M.V3.new(1, 0, 0)) == true and root:FindFirstChild("StepVelocity") ~= nil and Movement.Action() == "Step")
for _ = 1, 40 do M.step(1/30) end
check("dodge: armoured, Q forward still rolls", Movement.Dodge(M.V3.new(0, 0, -1)) == true and root:FindFirstChild("RollVelocity") ~= nil)
for _ = 1, 40 do M.step(1/30) end
char:SetAttribute("GearWeight", 1)
check("dodge: any armour at all makes a backstep heavy", Movement.Dodge(M.V3.new(0, 0, 1)) == true and Movement.Action() == "Step")
for _ = 1, 40 do M.step(1/30) end
hum.FloorMaterial = "Material.Air"
for _ = 1, 12 do M.step(1/30) end
check("dodge: no air dash in armour", Movement.Dodge(M.V3.new(0, 0, -1)) == false)
char:SetAttribute("GearWeight", 0)
check("dodge: light gear keeps the air dash", Movement.Dodge(M.V3.new(1, 0, 0)) == true and Movement.Action() == "Dash")
hum.FloorMaterial = "Material.Concrete"
for _ = 1, 40 do M.step(1/30) end
check("dodge: light gear rolls sideways", Movement.Dodge(M.V3.new(1, 0, 0)) == true and Movement.Action() == "Roll")
for _ = 1, 40 do M.step(1/30) end
-- combat animations (tools/anims via shared/Anims): a traced swing plays its body animation and stretches
-- each phase to the server's timing; hits, clashes, parries and the guard play theirs
local Assets = M.mockEnv.__require(RS.Shared.Assets)
local function playedId(name, from)
	local want = "rbxassetid://" .. tostring(Assets.Anims[name])
	for i = from + 1, #M.FireLog do local e = M.FireLog[i]; if e[1] == "AnimPlay" and e[2] == want then return true end end
	return false
end
local CE = RS.Remotes.CombatEvent
local mark = #M.FireLog
CE.OnClientEvent:Fire("Swing", char, "Light", "SlashR", 0.3, 0.2, 0.8, 6)
M.step(1/30)
check("anims: a traced swing plays its body animation", playedId("Swing_SlashR", mark))
for _ = 1, 9 do M.step(1/30) end -- into the strike
local Anims = M.mockEnv.__require(RS.Shared.Anims)
local track = Anims.Track(char, "Swing_SlashR")
check("anims: the strike phase is stretched to the server's Active", track and track.Speed and math.abs(track.Speed - 0.2 / 0.2) < 1e-6)
CE.OnClientEvent:Fire("Hit", char, 12, M.V3.new(1, 0.2, 0), M.V3.new(-1, 0, 0), nil)
M.step(1/30)
check("anims: a hit plays a reaction", playedId("Hit_Right", mark) or playedId("Hit_Left", mark) or playedId("Hit_Front", mark) or playedId("Hit_High", mark))
CE.OnClientEvent:Fire("Swing", char, "Light", "Overhead", 0.3, 0.2, 0.8, 6)
M.step(1/30)
CE.OnClientEvent:Fire("Clash", char, M.V3.new(0, 3, -2), nil)
M.step(1/30)
check("anims: a clash stops the swing and recoils", playedId("Recoil", mark) and not Anims.Track(char, "Swing_Overhead").IsPlaying)
do
	local moves = M.mockEnv.__require(RS.Shared.Swings)
	for _, case in {
		{ "Blade", "SkyHook", "Uppercut", "SkyHook" }, { "Fists", "AirCross", "SlashL", "AirCross" },
		{ "Hammer", "Breakaway", "SlashR", "Breakaway" }, { "Blade", "Starfall", "Overhead", "Starfall" },
		{ "Fists", 2, "Jab", "Cross" }, { "Fists", 3, "Jab", "SnapKick" },
		{ "Fists", "Heavy", "Uppercut", "Breaker" }, { "Blade", 3, "SlashR", "DrawCut" },
		{ "Blade", 4, "Diagonal", "Splitter" }, { "Blunt", "Heavy", "Overhead", "ClubCrash" },
		{ "Baton", 2, "SlashL", "ReverseArc" }, { "Hammer", "Heavy", "Overhead", "Quake" },
		{ "Spear", 2, "Thrust", "SpearDrive" }, { "Blade", "Lunge", "Thrust", "Lunge" },
		{ "Blunt", "Rising", "Uppercut", "Rising" }, { "Spear", "Roll", "Thrust", "RollDrive" },
	} do
		local family, step, shape, name = table.unpack(case)
		local start = #M.FireLog
		CE.OnClientEvent:Fire("Swing", char, step, shape, 0.2, 0.15, 0.65, 5.5, family)
		check("anims: " .. name .. " plays on its combo step", playedId("Swing_" .. name, start))
	end
	check("anims: flick overrides the planned cut", moves.Animation("Blade", 3, "Overhead") == "Swing_Overhead")
	CE.OnClientEvent:Fire("Clash", char, M.V3.new(0, 3, -2), nil)
	check("anims: a clash cancels a signature attack", not Anims.Track(char, "Swing_RollDrive").IsPlaying)
end
CE.OnClientEvent:Fire("Parry", char)
CE.OnClientEvent:Fire("GuardBreak", char)
char:SetAttribute("Blocking", true)
M.step(1/30)
check("anims: parry, guard break and the guard play", playedId("Parry", mark) and playedId("Stagger", mark) and playedId("Block", mark))
-- the guard: with a weapon in hand the arms are driven (weapon across the front, off hand bracing it) and turn
-- toward an incoming swing; letting go of F relaxes them
do
	-- a small arm rig: the shoulders hang off the root, the arms are solved to the guard every step (client/ArmIK)
	local ArmIK = M.mockEnv.__require(game_:GetService("StarterPlayer").Client.ArmIK)
	local function joint(name, at)
		local j = M.newInstance("Motor6D"); j.Name = name; j.C0 = M.CF.new(at); j.C1 = M.CF.new(); j.Transform = M.CF.new()
		j.Part0 = root; j.Parent = char; return j
	end
	local rs, ls = joint("RightShoulder", M.V3.new(0.86, 1.5, 0)), joint("LeftShoulder", M.V3.new(-0.86, 1.5, 0))
	local re = joint("RightElbow", M.V3.new(0, -1, 0)); joint("LeftElbow", M.V3.new(0, -1, 0))
	joint("RightWrist", M.V3.new(0, -0.9, 0)); joint("LeftWrist", M.V3.new(0, -0.9, 0))
	local held = M.newInstance("Model"); held.Name = "HeldWeapon"; held.Parent = char
	char:SetAttribute("Blocking", false)
	for _ = 1, 40 do M.step(1/30) end
	char:SetAttribute("Blocking", true)
	for _ = 1, 10 do M.step(1/30) end
	local DOWN = M.V3.new(0, -1, 0)
	local function angle(cf) return math.acos(math.clamp(cf:VectorToWorldSpace(DOWN):Dot(DOWN), -1, 1)) end -- how far the limb is lifted
	check("guard: the weapon arm is solved up into the guard", ArmIK.Active(char, "Right") and angle(rs.Transform) > 0.5)
	check("guard: the off hand comes up to brace it", ArmIK.Active(char, "Left") and angle(ls.Transform) > 0.5)
	check("guard: the elbow is bent, not locked", angle(re.Transform) > 0.3)
	-- an enemy winding up a slash off to the right: the guard swings toward it
	local foe = M.newInstance("Model"); foe.Name = "Foe"
	local froot = M.newInstance("Part"); froot.Name = "HumanoidRootPart"; froot.Parent = foe
	local fh = M.newInstance("Humanoid"); fh.Parent = foe
	froot.CFrame = M.CF.lookAt(root.Position + M.V3.new(5, 0, -3), root.Position)
	foe.Parent = workspace_
	local before = rs.Transform:VectorToWorldSpace(DOWN)
	CE.OnClientEvent:Fire("Swing", foe, "Light", "SlashL", 0.5, 0.2, 0.9, 6)
	for _ = 1, 8 do M.step(1/30) end
	check("guard: turns toward the blade coming in", (rs.Transform:VectorToWorldSpace(DOWN) - before).Magnitude > 0.05)
	-- the swing: the hand is put on the traced blade's grip, the elbow coiled in the wind-up
	char:SetAttribute("Blocking", false)
	for _ = 1, 12 do M.step(1/30) end
	check("guard: let go, the arms go back to the animation", not ArmIK.Active(char, "Right") and not ArmIK.Active(char, "Left"))
	CE.OnClientEvent:Fire("Swing", char, "Light", "SlashR", 0.3, 0.2, 0.8, 6)
	for _ = 1, 6 do M.step(1/30) end
	local coil = angle(re.Transform)
	check("swing: the arm is driven to the blade's grip", ArmIK.Active(char, "Right"))
	for _ = 1, 6 do M.step(1/30) end
	check("swing: coiled in the wind-up, thrown out in the strike", coil > angle(re.Transform) + 0.15)
	for _ = 1, 40 do M.step(1/30) end
	check("swing: after it the arm is handed back", not ArmIK.Active(char, "Right"))
	-- the blade's smear: a Trail on the held weapon, lit through the strike, off once the swing settles
	do
		local hadHand = char:FindFirstChild("RightHand")
		local hand = hadHand or M.newInstance("Part")
		hand.Name = "RightHand"; hand.Size = M.V3.new(0.3, 0.3, 0.3); hand.CFrame = root.CFrame * M.CF.new(0.9, 0, -0.5); hand.Parent = char
		local blade = M.newInstance("Part"); blade.Name = "Blade_Steel"; blade.Size = M.V3.new(0.1, 0.2, 3.2)
		blade.CFrame = hand.CFrame * M.CF.new(0, 0, -1.7); blade.Parent = held; held.PrimaryPart = blade
		CE.OnClientEvent:Fire("Swing", char, "Heavy", "SlashR", 0.3, 0.2, 0.8, 6)
		for _ = 1, 11 do M.step(1/30) end
		local trail = held:FindFirstChild("SwingTrail", true)
		check("swingtrail: the strike lights a ribbon along the blade", trail ~= nil and trail.Enabled == true and trail.Attachment0 ~= nil and trail.Attachment1 ~= nil)
		for _ = 1, 40 do M.step(1/30) end
		check("swingtrail: it goes out after the swing", trail ~= nil and trail.Enabled == false)
		blade.Parent = nil; held.PrimaryPart = nil
		if not hadHand then hand.Parent = nil end
	end
	-- a sledge at rest goes on the shoulder; with a blade the arm is left to the animation
	do
		local was = char:GetAttribute("Weapon")
		char:SetAttribute("Weapon", "Sledge")
		for _ = 1, 4 do M.step(1/30) end
		check("carry: a sledge at rest is held on the shoulder", ArmIK.Active(char, "Right"))
		char:SetAttribute("Weapon", "RebarBlade")
		for _ = 1, 30 do M.step(1/30) end
		check("carry: a blade at rest hangs from the hand", not ArmIK.Active(char, "Right"))
		char:SetAttribute("Weapon", was)
	end
	-- a blow on plate rings and throws sparks; on flesh it sprays
	do
		local fxf = workspace_:FindFirstChild("FX")
		local before = fxf and #fxf:GetChildren() or 0
		CE.OnClientEvent:Fire("Hit", char, 30, root.Position + M.V3.new(0, 1, -1), M.V3.new(1, 0, 0), nil, 0, "Plate")
		CE.OnClientEvent:Fire("Hit", char, 30, root.Position + M.V3.new(0, 1, -1), M.V3.new(1, 0, 0), nil, 0, "Flesh")
		fxf = workspace_:FindFirstChild("FX")
		check("hit surface: plate and flesh blows both draw their effects", fxf ~= nil and #fxf:GetChildren() >= before + 3)
		-- owner, 2026-12-15: no colour flash and no damage numbers on a blow
		local tinted, numbers = false, false
		for _, d in char:GetDescendants() do
			if d:IsA("Highlight") then tinted = true end
			if d:IsA("BillboardGui") and d.Name ~= "Nameplate" then numbers = true end
		end
		CE.OnClientEvent:Fire("Damage", char, { 30, "hit", "Physical" })
		for _, d in char:GetDescendants() do
			if d:IsA("BillboardGui") and d.Name ~= "Nameplate" then numbers = true end
		end
		check("hits: a struck body is not tinted", not tinted)
		check("hits: no damage numbers float off the body", not numbers)
		M.step(1/30)
		-- a blocked blade sparks where it met the guard, and a blow taken knocks the camera along it
		local before2 = #fxf:GetChildren()
		local guardAt = root.Position + M.V3.new(0.5, 1.5, -1.6)
		CE.OnClientEvent:Fire("Block", char, guardAt, nil)
		local sparked = false
		for _, p in fxf:GetChildren() do
			if p:IsA("BasePart") and (p.Position - guardAt).Magnitude < 0.01 then sparked = true end
		end
		check("jolt: a block sparks where the blades met", sparked and #fxf:GetChildren() > before2)
		local cam = workspace_.CurrentCamera
		for _ = 1, 30 do M.step(1/30) end
		local look0 = cam.CFrame.LookVector
		CE.OnClientEvent:Fire("Hit", char, 30, root.Position + M.V3.new(0, 1, -1), M.V3.new(1, 0, 0), nil, 0, "Flesh")
		M.step(1/30); M.step(1/30)
		check("jolt: a blow taken turns the camera", (cam.CFrame.LookVector - look0).Magnitude > 1e-3)
		for _ = 1, 30 do M.step(1/30) end
	end
	-- round 4: the swing sounds the weapon's weight, a blade that only just misses whooshes, a kill lands lower
	do
		local function sounds(parent, id)
			local out = {}
			for _, x in parent:GetDescendants() do
				if x:IsA("Sound") and x.SoundId == "rbxassetid://" .. id then table.insert(out, x) end
			end
			return out
		end
		local Snd = M.mockEnv.__require(game_:GetService("ReplicatedStorage").Shared.Sounds)
		local foe = M.newInstance("Model"); foe.Name = "Swinger"
		local froot = M.newInstance("Part"); froot.Name = "HumanoidRootPart"; froot.Parent = foe
		local fh = M.newInstance("Humanoid"); fh.Parent = foe
		froot.CFrame = M.CF.lookAt(root.Position + M.V3.new(0, 0, -30), root.Position + M.V3.new(0, 0, -60))
		foe.Parent = workspace_
		foe:SetAttribute("Weapon", "Sledge")
		CE.OnClientEvent:Fire("Swing", foe, "Light", "SlashR", 0.1, 0.2, 0.5, 6)
		for _ = 1, 5 do M.step(1/30) end
		local heavyS = sounds(froot, Snd.Ids.SwingLight)
		for _ = 1, 20 do M.step(1/30) end
		foe:SetAttribute("Weapon", nil)
		CE.OnClientEvent:Fire("Swing", foe, "Light", "SlashR", 0.1, 0.2, 0.5, 6)
		for _ = 1, 5 do M.step(1/30) end
		local all = sounds(froot, Snd.Ids.SwingLight)
		local lightS = all[#all]
		check("swing sound: a sledge's swing is lower than a bare hand's", #heavyS >= 1 and lightS ~= nil
			and heavyS[1].PlaybackSpeed < 0.9 and lightS.PlaybackSpeed > 0.95)
		for _ = 1, 20 do M.step(1/30) end
		-- the swinger beside me, the arc passing my head: a whoosh at the near point, but not when it lands
		local terrain = workspace_.Terrain
		local function whooshes() return #sounds(terrain, Snd.Ids.SwingLight) end
		local best, bestN
		for _, off in { M.V3.new(2, 0, -2), M.V3.new(-2, 0, -2), M.V3.new(3, 0, -3), M.V3.new(-3, 0, -3), M.V3.new(0, 0, -4) } do
			froot.CFrame = M.CF.lookAt(root.Position + off, root.Position)
			local n0 = whooshes()
			CE.OnClientEvent:Fire("Swing", foe, "Light", "SlashR", 0.1, 0.3, 0.5, 6)
			for _ = 1, 25 do M.step(1/30) end
			if whooshes() > n0 then best, bestN = off, whooshes() - n0 break end
		end
		check("near miss: an enemy blade passing the head whooshes", best ~= nil and bestN == 1)
		if best then
			froot.CFrame = M.CF.lookAt(root.Position + best, root.Position)
			local n0 = whooshes()
			CE.OnClientEvent:Fire("Swing", foe, "Light", "SlashR", 0.1, 0.3, 0.5, 6)
			M.step(1/30); M.step(1/30)
			CE.OnClientEvent:Fire("Hit", char, 10, root.Position + M.V3.new(0, 1.5, -0.5), M.V3.new(1, 0, 0), foe, 0, "Flesh")
			for _ = 1, 25 do M.step(1/30) end
			check("near miss: none when the blade lands", whooshes() == n0)
		end
		foe.Parent = nil
		-- the killing blow: a low thud under the hit
		local thuds0 = {}
		for _, x in sounds(terrain, Snd.Ids.BlockThud) do thuds0[x] = true end
		CE.OnClientEvent:Fire("Hit", char, 12, root.Position + M.V3.new(0, 1, -1), M.V3.new(1, 0, 0), nil, 0, "Flesh", true)
		local low = false
		for _, x in sounds(terrain, Snd.Ids.BlockThud) do
			if not thuds0[x] and x.PlaybackSpeed < 0.5 then low = true end
		end
		check("kill: the blow that kills lands with a low thud", low)
		for _ = 1, 30 do M.step(1/30) end
	end
	local S0, G0 = M.V3.new(0, 0, 0), M.V3.new(0, -1, -1)
	local E0 = ArmIK.Solve(S0, G0, 1, 0.9, M.V3.new(0.5, -0.7, 0.4))
	check("arm: the solved elbow keeps both bone lengths", math.abs((E0 - S0).Magnitude - 1) < 1e-3 and math.abs((G0 - E0).Magnitude - 0.9) < 1e-3)
	char:SetAttribute("Blocking", true)
	for _ = 1, 3 do M.step(1/30) end
	char:SetAttribute("Blocking", false)
	for _ = 1, 3 do M.step(1/30) end
	check("guard: released, the arms are let go", not Anims.Track(char, "Block").IsPlaying)
end
-- air: the smog follows where you stand (client/Air.lua)
do
	local Air = M.mockEnv.__require(game_:GetService("StarterPlayer").Client.Air)
	local MS = M.mockEnv.__require(RS.Shared.Megacity)
	local saved = root.CFrame
	root.CFrame = M.CF.new(0, 5, 0)
	for _ = 1, 20 do M.step(1/30) end
	check("air: the core breathes city air", Air.Current() == "City")
	root.CFrame = M.CF.new(MS.Pockets[1].Center.X, 5, MS.Pockets[1].Center.Z)
	for _ = 1, 20 do M.step(1/30) end
	check("air: a green pocket clears it", Air.Current() == "Clean")
	local slag = MS.GetDistrict("Slag")
	root.CFrame = M.CF.new(slag.Center.X, 5, slag.Center.Z)
	for _ = 1, 20 do M.step(1/30) end
	check("air: over the slag it turns toxic", Air.Current() == "Toxic")
	char:SetAttribute("Toxic", true)
	M.step(1/30)
	check("air: standing in sludge tints the screen", game_:GetService("Lighting"):FindFirstChild("ToxicGrade") ~= nil)
	char:SetAttribute("Toxic", false)
	root.CFrame = saved
	for _ = 1, 20 do M.step(1/30) end
end
-- handling (client/Handling.lua): stances on C / Space, and with a gun out RMB aims, V is the sights, R reloads
do
	local Handling = M.mockEnv.__require(game_:GetService("StarterPlayer").Client.Handling)
	local ConfigC = M.mockEnv.__require(RS.Shared.Config)
	local UIS = game_:GetService("UserInputService")
	local sent = {}
	for _, name in { "Stance", "Aim", "Reload", "Heavy", "UseSkill", "Attack" } do
		sent[name] = {}
		remotesFolder[name].OnServerEvent:Connect(function(_, a) table.insert(sent[name], a == nil and true or a) end)
	end
	local function last(name) return sent[name][#sent[name]] end
	local function down(key, kind) UIS.InputBegan:Fire({ KeyCode = key or "KeyCode.Unknown", UserInputType = kind or "UserInputType.Keyboard" }, false) end
	local function up(key, kind) UIS.InputEnded:Fire({ KeyCode = key or "KeyCode.Unknown", UserInputType = kind or "UserInputType.Keyboard" }, false) end
	local function wait(seconds) for _ = 1, math.ceil(seconds * 30) do M.step(1/30) end end
	char:SetAttribute("Weapon", "RebarBlade"); wait(0.1)
	local y0 = hum.CameraOffset.Y
	down("KeyCode.C"); wait(0.1); up("KeyCode.C"); wait(0.1)
	check("handling: a tap of C asks for a crouch", last("Stance") == "Crouch")
	char:SetAttribute("Stance", "Crouch"); char:SetAttribute("Crouched", true); wait(0.2)
	check("handling: crouched, the camera comes down", y0 - hum.CameraOffset.Y > 1)
	down("KeyCode.C"); wait(0.5)
	check("handling: holding C asks for prone", last("Stance") == "Prone")
	up("KeyCode.C"); wait(0.1)
	check("handling: letting go after the hold asks for nothing more", last("Stance") == "Prone")
	char:SetAttribute("Stance", "Prone"); wait(0.2)
	check("handling: prone, the camera is on the floor", y0 - hum.CameraOffset.Y > 2)
	down("KeyCode.Space"); wait(0.1)
	check("handling: Space comes up one stance, not a jump", last("Stance") == "Crouch")
	char:SetAttribute("Stance", "Stand"); char:SetAttribute("Crouched", false); wait(0.2)
	-- a blade out: the right button is the heavy attack, R is a skill
	local heavies = #sent.Heavy
	down(nil, "UserInputType.MouseButton2"); wait(0.1); up(nil, "UserInputType.MouseButton2")
	down("KeyCode.R"); wait(0.1)
	check("handling: with a blade RMB is the heavy and R a skill", #sent.Heavy == heavies + 1 and #sent.UseSkill >= 1 and #sent.Reload == 0 and not Handling.Aiming())
	-- the pistol out
	char:SetAttribute("Weapon", "Whisper"); wait(0.3)
	check("handling: the pistol is held at the ready", Anims.Track(char, "Pistol_Ready") ~= nil and Anims.Track(char, "Pistol_Ready").IsPlaying)
	heavies = #sent.Heavy
	local skills = #sent.UseSkill
	down(nil, "UserInputType.MouseButton2"); wait(0.3)
	check("handling: with a gun RMB aims (no heavy), in over the shoulder", Handling.Aiming() and last("Aim") == true and #sent.Heavy == heavies
		and math.abs(hum.CameraOffset.X - ConfigC.Stealth.Aim.ShoulderOffset.X) < 0.01 and Anims.Track(char, "Aim_Pistol").IsPlaying)
	do -- the gun follows the reticle up: the upper body bends at the waist (Andy, 2026-11-14: shots "did NOT go to the crosshair")
		local cam = workspace_.CurrentCamera
		if not char:FindFirstChild("UpperTorso") then
			local upper = M.newInstance("Part"); upper.Name = "UpperTorso"; upper.Parent = char
			local w = M.newInstance("Motor6D"); w.Name = "Waist"; w.Transform = M.CF.new(); w.Parent = upper
		end
		-- the Animator writes every joint each step (the idle keys the waist): before Stepped, as in Roblox
		local animStep = game_:GetService("RunService").RenderStepped:Connect(function()
			char.UpperTorso.Waist.Transform = M.CF.new()
		end)
		local keep = cam.CFrame
		local rootPos = char.HumanoidRootPart.Position
		local eye = rootPos + M.V3.new(1.6, 2, 4.5)
		local look = M.V3.new(0, math.sin(math.rad(30)), -math.cos(math.rad(30)))
		local moving = hum.MoveDirection
		hum.MoveDirection = M.V3.new(0, 0, 0) -- standing (a sideways step turns the hips under it)
		cam.CFrame = M.CF.lookAt(eye, eye + look)
		wait(0.5)
		local waist = char.UpperTorso:FindFirstChild("Waist")
		local up = waist.Transform.LookVector.Y
		-- where the reticle is (nothing in the way up there) seen from the gun
		local want = ((cam.CFrame.Position + cam.CFrame.LookVector * 400) - (char.HumanoidRootPart.Position + M.V3.new(0, ConfigC.Stealth.Aim.Pitch.GunHeight, 0))).Unit.Y
		check("aim: looking up with a gun aimed bends the body up to the reticle", math.abs(up - want) < 0.03)
		cam.CFrame = keep
		animStep:Disconnect()
		hum.MoveDirection = moving
	end
	down("KeyCode.V"); wait(0.2)
	check("handling: V goes down the sights", Handling.Sights() and player.CameraMaxZoomDistance == 0.5)
	down("KeyCode.R"); wait(0.1)
	check("handling: R changes the magazine, not a skill", #sent.Reload == 1 and #sent.UseSkill == skills)
	up(nil, "UserInputType.MouseButton2"); wait(0.3)
	check("handling: letting go lowers the gun and leaves the sights", not Handling.Aiming() and last("Aim") == false and not Handling.Sights() and player.CameraMaxZoomDistance > 1
		and not Anims.Track(char, "Aim_Pistol").IsPlaying)
	char:SetAttribute("Weapon", "Fists"); wait(0.2)
end
do -- the wounds seen from inside (shared/WoundFx): the body outline shows only while something is wrong
	local WoundFx = M.mockEnv.__require(RS.Shared.WoundFx)
	local el = WoundFx.Elements()
	local c = player.Character
	local function steps(n) for _ = 1, n do WoundFx.Step(c, os.clock(), 1 / 30) end end
	steps(40)
	check("woundfx: a whole body shows no outline", el.Body ~= nil and el.Body.Visible == false)
	c:SetAttribute("W_ArmL", 0.2); c:SetAttribute("Bleed_ArmL", "Heavy"); c:SetAttribute("Broken_LegR", true); c:SetAttribute("Pain", 0.6)
	steps(40)
	check("woundfx: a wound shows the outline, the hurt arm red, the break marked, pain blurs", el.Body.Visible == true
		and el.Boxes.ArmL.BackgroundColor3 ~= el.Boxes.Chest.BackgroundColor3 and el.Boxes.LegR.Break.Visible == true and el.Blur.Size > 1)
	for _, k in { "W_ArmL", "Bleed_ArmL", "Broken_LegR", "Pain" } do c:SetAttribute(k, nil) end
end
do -- client/Style: the quiet combo count, the lunge, the swap and quick-med keys
	local Style = M.mockEnv.__require(game_:GetService("StarterPlayer").Client.Style)
	local c = player.Character
	Style.Event("Hit", workspace_, 5, nil, nil, c); Style.Event("Hit", workspace_, 5, nil, nil, c)
	check("style: hits you land count up in the corner", Style.Count() >= 2)
	Style.Event("Lunge", M.V3.new(0, 0, -70), 0.2)
	check("style: a lunge pushes the body forward", c.HumanoidRootPart:FindFirstChild("LungeVelocity") ~= nil)
	local okKeys, keysErr = pcall(function()
		return Style.Began({ UserInputType = "UserInputType.Keyboard" }, "KeyCode.One") == true and Style.Began({ UserInputType = "UserInputType.Keyboard" }, "KeyCode.Two") == true
	end)
	if not okKeys then print("style keys error:", keysErr) end
	check("style: 1 and 2 are the swap and the quick dressing", okKeys and keysErr == true)
	-- round 3: the range under the dot while aiming a gun, tired arms, a hot barrel
	c:SetAttribute("Aiming", true); c:SetAttribute("Mag", 7); c:SetAttribute("ArmFatigue", 0.5); c:SetAttribute("Heat", 0.9)
	local okGun, gunErr = pcall(Style.Gun, 1 / 30)
	if not okGun then print("style gun error:", gunErr) end
	check("style: a gun aimed runs the range mark, the sway and the heat without error", okGun)
	for _, k in { "Aiming", "Mag", "ArmFatigue", "Heat" } do c:SetAttribute(k, nil) end
	Style.Gun(1 / 30)
end
-- round 4: the second before he shouts, a bolt, a locker, what a held guard says
do
	local StealthC = M.mockEnv.__require(game_:GetService("StarterPlayer").Client.Stealth)
	local c = player.Character
	local guard = M.newInstance("Model"); guard.Name = "G"
	local gr = M.newInstance("Part"); gr.Name = "HumanoidRootPart"; gr.Parent = guard
	guard.Parent = workspace_
	local ok, err = pcall(function()
		assert(StealthC.World("Reflex", guard, 1) == true)
		assert(StealthC.World("Clatter", M.V3.new(0, 1, 10), M.V3.new(0, 2, 0), 0.3) == true)
		assert(StealthC.World("Hide", c, gr, true) == true)
		assert(StealthC.World("Hide", c, gr, false, true) == true)
		assert(StealthC.World("Question", guard, "Two more on shift.", { guard }, gr, 5) == true)
	end)
	if not ok then print("stealth4 error:", err) end
	check("stealth4: the spotted flash, the clatter, the locker and the answer draw without error", ok)
	local okKey2, three = pcall(function()
		return M.mockEnv.__require(game_:GetService("StarterPlayer").Client.Style).Began({ UserInputType = "UserInputType.Keyboard" }, "KeyCode.Three")
	end)
	check("stealth4: 3 throws a bolt", okKey2 and three == true)
	for _ = 1, 30 do M.step(1 / 30) end
end
-- builds (round 5): the loadout panel's rows and the open book readout
do
	local BuildC = M.mockEnv.__require(game_:GetService("StarterPlayer").Client.Build)
	local rows = {}
	local okRows, n = pcall(function()
		BuildC.Pack = { FocusChip = 1, DataShard = 2, Scrap = 4 }
		return BuildC.Rows({}, function(_, text) table.insert(rows, text) end, { Build = {
			Lineage = { Batch = 417, Stat = "Strength", Bonus = 2 }, Batch = "LINE 9 . BATCH 0417", Grade = "GRADE 4", Vow = "OPEN BOOK",
			Load = 5, LoadMax = 11, Active = "Quicken", Chips = { Surge = "FocusChip" }, Practice = { Endurance = 1, Reload = 0, Search = 2 },
			Carried = { Xp = 40, Credits = 25 }, Stack = { { Id = "DataShard", Count = 1 } }, StackSlots = 3 } })
	end)
	local text = table.concat(rows, "|")
	if not okRows then print("builds error:", n) end
	check("builds: the loadout shows the batch, grade, load, carried pay, chips and the stack", okRows and text:find("BATCH 0417", 1, true) ~= nil and text:find("CARRIED", 1, true) ~= nil
		and text:find("FOCUS CHIP", 1, true) ~= nil and text:find("[1] Data Shard", 1, true) ~= nil and text:find("Scrap", 1, true) == nil)
	local okStep = pcall(function()
		local c = player.Character
		if c then c:SetAttribute("Vow", "OpenBook") end
		for _ = 1, 10 do M.step(1 / 30) end
		if c then c:SetAttribute("Vow", nil) end
	end)
	check("builds: the open book readout runs without error", okStep and #M.errors == 0)
end
-- things you make (round 7): K held fires the arm, the cable pull, the companion and holding-frame rows
do
	local MakeC = M.mockEnv.__require(game_:GetService("StarterPlayer").Client.Make)
	local BuildC = M.mockEnv.__require(game_:GetService("StarterPlayer").Client.Build)
	BuildC.KDown = M.mockEnv.os.clock() - 1
	for _ = 1, 3 do M.step(1 / 30) end
	check("make: K held past the threshold fires the arm once", BuildC.ArmFired == true)
	BuildC.KDown, BuildC.ArmFired = nil, nil
	local World = game_:GetService("ReplicatedStorage").Remotes.World
	local okPull = pcall(function()
		World.OnClientEvent:Fire("Cable", player.Character.HumanoidRootPart.Position + M.V3.new(0, 0, -30))
		for _ = 1, 5 do M.step(1 / 30) end
		World.OnClientEvent:Fire("Sniff", {})
	end)
	check("make: the cable pulls this body", okPull and player.Character.HumanoidRootPart.AssemblyLinearVelocity.Magnitude > 20)
	local rows = {}
	local okRows = pcall(function()
		MakeC.TerminalRows({}, function(_, text) table.insert(rows, text) end, { Thralls = { { Index = 1, Name = "UNIT 4471", Type = "Raider" } }, Invaders = 1 }, function() return function() end end)
	end)
	local text = table.concat(rows, "|")
	check("make: the computer lists the holding frame and who is out", okRows and text:find("UNIT 4471", 1, true) ~= nil and text:find("1 OUT", 1, true) ~= nil and #M.errors == 0)
end
-- the loop's way signs: the nearest Line 9 posts light an arrow down the street grid toward the next step
do
	local WS = M.mockEnv.__require(game_:GetService("StarterPlayer").Client.Waysigns)
	local CS = game_:GetService("CollectionService")
	local made = {}
	local function post(x, z)
		local m = M.newInstance("Model"); m.Name = "Line9Post"
		local head = M.newInstance("Part"); head.Name = "Head"; head.Position = M.V3.new(x, 11, z); head.Parent = m
		m.Parent = workspace_; CS:AddTag(m, "Line9Post")
		table.insert(made, m)
		return m
	end
	local a, b, c, d, far = post(20, 0), post(60, 10), post(100, 0), post(380, 0), post(900, 0)
	local from, target = M.V3.new(0, 3, 0), M.V3.new(400, 0, 120)
	local okLook = pcall(WS.Look, from, target)
	local n = 0
	for _ in WS.Lit do n += 1 end
	check("waysigns: the nearest posts light, far ones and ones at the step stay dark", okLook and n == 3 and WS.Lit[a] ~= nil and WS.Lit[c] ~= nil and WS.Lit[d] == nil and WS.Lit[far] == nil)
	check("waysigns: the arrow points down the longer street leg", WS.Lit[a] ~= nil and WS.Lit[a].Dir == M.V3.new(1, 0, 0) and WS.Direction(M.V3.new(0, 0, 0), M.V3.new(10, 0, -90)) == M.V3.new(0, 0, -1)
		and WS.Lit[a].Arrow:FindFirstChild("ArrowBar") ~= nil)
	pcall(WS.Look, M.V3.new(390, 3, 100), target)
	n = 0
	for _ in WS.Lit do n += 1 end
	check("waysigns: all go dark on arrival, and with no step", n == 0 and (function() pcall(WS.Look, from, target); pcall(WS.Look, from, nil); for _ in WS.Lit do return false end return true end)() and #M.errors == 0)
	for _, m in made do m:Destroy() end
end
-- world and money (round 6): the party list, the invite, the run clock, the computer's economy rows
do
	local BayC = M.mockEnv.__require(game_:GetService("StarterPlayer").Client.Bay)
	local World = game_:GetService("ReplicatedStorage").Remotes.World
	local okEv = pcall(function()
		World.OnClientEvent:Fire("Party", { player.UserId, 999 }, player.UserId)
		World.OnClientEvent:Fire("PartyInvite", 999, "Mate")
		World.OnClientEvent:Fire("Run", "Fuses", 420)
		for _ = 1, 12 do M.step(1 / 30) end
	end)
	check("bay: the party, the invite and the work-order clock draw", okEv and BayC.Elements ~= nil and BayC.Elements.Invite.Visible == true and BayC.Elements.Clock.Visible == true
		and BayC.Elements.Clock.Text:find("FUSES", 1, true) ~= nil)
	local rows = {}
	local okRows = pcall(function()
		BayC.Rows({}, function(_, text) table.insert(rows, text) end)
		BayC.TerminalRows({}, function(_, text) table.insert(rows, text) end, { Credits = 100, Apps = { RAIDS = true, HOUSE = true, MARKET = true }, Economy = {
			Loyalty = { Broker = 1, Fixer = 2, Dealer = 1 }, Swaps = { { Id = "A", Contact = "Fixer", Text = "10 Scrap for 6 Cloth" }, { Id = "B", Contact = "Dealer", Text = "x", Lock = 2 } },
			Board = { { Key = "1:1", Seller = "Mate", Name = "Splint", Count = 2, Price = 50 } }, Mine = {}, Found = { { Id = "Splint", Name = "Splint", Count = 1, Value = 25 } },
			Slots = 2, Rep = 0, Mults = { 1, 1.5, 2 }, Fee = 0.1, Drop = { Price = 250, Wait = 0 } } }, function() return function() end end)
	end)
	local text = table.concat(rows, "|")
	check("bay: the loadout answers the invite; the computer shows trust, swaps, the exchange and the drop", okRows and text:find("Mate asks you to join", 1, true) ~= nil
		and text:find("TRUST", 1, true) ~= nil and text:find("EXCHANGE", 1, true) ~= nil and text:find("LINE 9 DROP", 1, true) ~= nil and text:find("found: Splint", 1, true) ~= nil)
	World.OnClientEvent:Fire("Run", nil)
	for _ = 1, 5 do M.step(1 / 30) end
	check("bay: the clock goes when the order closes", BayC.Elements and BayC.Elements.Clock.Visible == false and #M.errors == 0)
end
-- the Front's gun handling on Endeavor's guns (client/GunFeel.lua) and jointed fingers on every body (client/Hands.lua)
do
	local Hd = M.mockEnv.__require(game_:GetService("StarterPlayer").Client.Handling)
	local GF, HandsC = Hd.GunFeel, Hd.Hands
	local Config = M.mockEnv.__require(RS.Shared.Config)
	local HP = M.mockEnv.__require(RS.Shared.HandParts)
	local Combat = RS.Remotes.CombatEvent
	char = player.Character
	char:SetAttribute("Weapon", "DutyPistol"); char:SetAttribute("Mag", 15); char:SetAttribute("MagSize", 15)
	local hand = char:FindFirstChild("RightHand") or M.newInstance("Part"); hand.Name = "RightHand"; hand.Size = M.V3.new(0.28, 0.56, 0.35); hand.Parent = char
	local lhand = char:FindFirstChild("LeftHand") or M.newInstance("Part"); lhand.Name = "LeftHand"; lhand.Size = M.V3.new(0.28, 0.56, 0.35); lhand.CFrame = M.CF.new(-1, 3, 0); lhand.Parent = char
	for _, n in { "LeftUpperArm", "RightUpperArm" } do
		if not char:FindFirstChild(n) then local p = M.newInstance("Part"); p.Name = n; p.Parent = char end
	end
	while char:FindFirstChild("HeldWeapon") do char.HeldWeapon:Destroy() end -- an earlier check's gun
	-- a whole pistol as HeldWeapons leaves it: authored barrel +Y, grip down -Z, every part welded to the first
	local held = M.newInstance("Model"); held.Name = "HeldWeapon"; held:SetAttribute("WeaponId", "DutyPistol"); held:SetAttribute("Build", "")
	local frame = M.newInstance("Part"); frame.Name = "Frame_Polymer"; frame.Size = M.V3.new(0.25, 1.4, 0.9); frame.CFrame = M.CF.new(); frame.Parent = held
	local grip = M.newInstance("Weld"); grip.Name = "Grip"; grip.Part0, grip.Part1 = hand, frame; grip.C0 = M.CF.new(0, -0.1, 0) * M.CF.Angles(-math.pi / 2, 0, 0); grip.C1 = M.CF.new(); grip.Parent = frame
	local welds = {}
	for name, v in { Slide_Gunmetal = { M.V3.new(0.24, 1.5, 0.25), M.V3.new(0, 0.2, 0.35) }, Magazine_Polymer = { M.V3.new(0.18, 0.2, 0.8), M.V3.new(0, -0.3, -0.5) },
		Trigger_Polymer = { M.V3.new(0.05, 0.08, 0.12), M.V3.new(0, 0.1, -0.1) } } do
		local p = M.newInstance("Part"); p.Name = name; p.Size = v[1]; p.CFrame = M.CF.new(v[2].X, v[2].Y, v[2].Z); p.Parent = held
		local w = M.newInstance("Weld"); w.Part0, w.Part1 = frame, p; w.C0 = p.CFrame; w.Parent = p
		welds[string.split(name, "_")[1]] = w
	end
	held.PrimaryPart = frame
	held.Parent = char
	for _ = 1, 20 do M.step(1 / 30) end
	local st = GF.State()
	local g = st.Guns[char]

	check("gunfeel: the gun in the hand is measured: its slide, magazine and trigger move on their own", g ~= nil and g.Shape.Action == "Slide" and g.Moving.Magazine ~= nil and g.Moving.Trigger ~= nil)
	local base = welds.Slide.C0
	local muzzle = GF.Shot(char)
	M.step(1 / 60); M.step(1 / 60)
	local cycled = (welds.Slide.C0.Position - base.Position).Magnitude > 0.05
	for _ = 1, 30 do M.step(1 / 30) end
	check("gunfeel: a shot cycles the slide, flashes at the muzzle and throws a case", muzzle ~= nil and cycled and #st.Casings >= 1)
	check("gunfeel: the slide comes home", (welds.Slide.C0.Position - base.Position).Magnitude < 1e-3)
	local magBase = welds.Magazine.C0
	local shown = GF.Reload(char, 1.8)
	for _ = 1, 9 do M.step(1 / 30) end
	local hum = char:FindFirstChildOfClass("Humanoid")
	local ik = hum and hum:FindFirstChild("GunFeelLeft")
	check("gunfeel: a reload strips the magazine out with the off hand on it", shown == true and (welds.Magazine.C0.Position - magBase.Position).Magnitude > 0.05 and ik ~= nil and ik.Enabled == true)
	for _ = 1, 80 do M.step(1 / 30) end
	check("gunfeel: the magazine is driven home and the hand lets go", (welds.Magazine.C0.Position - magBase.Position).Magnitude < 1e-3 and ik.Enabled == false and #M.errors == 0)
	char:SetAttribute("Mag", 0)
	GF.Shot(char)
	for _ = 1, 20 do M.step(1 / 30) end
	check("gunfeel: on the last round the slide stays back", (welds.Slide.C0.Position - base.Position).Magnitude > 0.05)
	char:SetAttribute("Mag", 15)
	-- a hand-racked gun: the shot leaves its case in, the rack throws it
	char:SetAttribute("Weapon", "Whisper"); held:SetAttribute("WeaponId", "Whisper")
	for _ = 1, 20 do M.step(1 / 30) end
	g = st.Guns[char]
	local before = st.Casings[#st.Casings]
	GF.Shot(char)
	for _ = 1, 10 do M.step(1 / 30) end
	local kept = st.Casings[#st.Casings] == before
	Combat.OnClientEvent:Fire("Rack", char, 0.55)
	for _ = 1, 25 do M.step(1 / 30) end
	check("gunfeel: the Whisper keeps its case until it is racked, then throws it", g ~= nil and g.Shape.Manual == true and kept and st.Casings[#st.Casings] ~= before)
	-- the fingers: the pieces the server leaves, the body's mitten hands hidden, a jointed hand on each wrist
	local viewHands = M.newInstance("Folder"); viewHands.Name = "ViewHands"
	for piece in HP.Centres do
		for _, mat in { "Flesh", "HideLeather", "PlateSteel" } do
			local p = M.newInstance("Part"); p.Name = piece .. "_" .. mat; p.Size = M.V3.new(0.05, 0.1, 0.05); p.Parent = viewHands
		end
	end
	viewHands.Parent = RS
	local skin = M.newInstance("Model"); skin.Name = "Skin"
	local mitts = M.newInstance("Part"); mitts.Name = "Hands_HideLeather"; mitts.Transparency = 0; mitts.Color = M.mockEnv.Color3.fromRGB(158, 148, 140); mitts.Parent = skin
	skin.Parent = char
	for _ = 1, 30 do M.step(1 / 30) end
	local hs = HandsC.State()
	local b = hs.Bodies[char]
	local count = 0
	if b and b.Sides.Right then for _ in b.Sides.Right.Parts do count += 1 end end
	check("hands: the body's mittens are hidden and a jointed hand is on each wrist", b ~= nil and b.Sides.Right ~= nil and b.Sides.Left ~= nil and count == 17 and mitts.LocalTransparencyModifier == 1
		and b.Sides.Right.Model.Parent == cam)
	check("hands: the pieces are the body's own material and colour", b ~= nil and b.Sides.Right.Parts.Palm.Name == "Palm_HideLeather" and b.Sides.Right.Parts.Palm.Color == mitts.Color)
	local function curl(p, name) return p[name][2] + p[name][3] + p[name][4] end
	local relax, fist, grip = HandsC.Hold("Open", 1), HandsC.Hold("Fist", 1), HandsC.Hold("Grip", 1)
	local wide = HandsC.Hold("Haft", 1)
	check("hands: a fist closes tighter than a sword grip, and a haft is wider still", curl(fist, "Middle") > curl(grip, "Middle") and curl(grip, "Middle") > curl(wide, "Middle") and curl(wide, "Middle") > curl(relax, "Middle"))
	local off, on = HandsC.Hold("Pistol", 1, false), HandsC.Hold("Pistol", 1, true)
	check("hands: the firing finger lies along the frame until the gun is aimed", curl(on, "Index") > curl(off, "Index") + 20 and curl(off, "Middle") > 60)
	char:SetAttribute("Aiming", true)
	for _ = 1, 10 do M.step(1 / 30) end
	check("hands: aiming puts the right hand's finger on the trigger", b.Sides.Right.Goal == on)
	char:SetAttribute("Aiming", nil)
	-- a melee weapon: the right hand round its grip
	held:Destroy()
	char:SetAttribute("Weapon", "RebarBlade")
	local blade = M.newInstance("Model"); blade.Name = "HeldWeapon"; blade:SetAttribute("WeaponId", "RebarBlade")
	local bp = M.newInstance("Part"); bp.Name = "Blade_Steel"; bp.Parent = blade
	local bg = M.newInstance("Weld"); bg.Name = "Grip"; bg.Part0, bg.Part1 = hand, bp; bg.C1 = M.CF.new(); bg.Parent = bp
	blade.PrimaryPart = bp
	blade.Parent = char
	for _ = 1, 10 do M.step(1 / 30) end
	check("hands: a blade in the hand is gripped, the empty off hand hangs open", b.Sides.Right.Goal == grip and b.Sides.Left.Goal == HandsC.Hold("Open", -1) and #M.errors == 0)
	blade:Destroy()
	char:SetAttribute("Weapon", "Fists")
	for _ = 1, 10 do M.step(1 / 30) end
	check("hands: fists are closed", b.Sides.Right.Goal == fist and b.Sides.Left.Goal == HandsC.Hold("Fist", -1))
	skin:Destroy()
	for _ = 1, 30 do M.step(1 / 30) end
	check("hands: a body that loses its skin loses the jointed hands", HandsC.State().Bodies[char] == nil and #M.errors == 0)
end
do
	-- anims: a long run plays every animation the game has on one body; the cache stays under Roblox's 64 tracks
	local Anims = M.mockEnv.__require(RS.Shared.Anims)
	local AssetsS = M.mockEnv.__require(RS.Shared.Assets)
	local body = M.newInstance("Model"); body.Name = "Rig"
	local bh = M.newInstance("Humanoid"); bh.Parent = body
	local ba = M.newInstance("Animator"); ba.Parent = bh
	body.Parent = workspace_
	local names = {}
	for name in AssetsS.Anims do table.insert(names, name) end
	table.sort(names)
	local most = 0
	for _, name in names do
		local tr = Anims.Play(body, name)
		if tr then tr:Stop() end
		most = math.max(most, Anims.Loaded(body))
	end
	check(("anims: %d animations played on one body, at most %d tracks held (cap %d)"):format(#names, most, Anims.Cap), #names > Anims.Cap and most <= Anims.Cap and #M.errors == 0)
	local idle = Anims.Track(body, "Idle")
	check("anims: an evicted track is loaded again when it is wanted", idle ~= nil and Anims.Play(body, "Idle") ~= nil)
	body:Destroy()
end
do
	-- character/Animate: the walk and idle are the same tracks shared/Anims holds, and they play
	local Anims = M.mockEnv.__require(RS.Shared.Anims)
	local body = M.newInstance("Model"); body.Name = "Walker"
	local bh = M.newInstance("Humanoid"); bh.Parent = body
	local ba = M.newInstance("Animator"); ba.Name = "Animator"; ba.Parent = bh
	local br = M.newInstance("Part"); br.Name = "HumanoidRootPart"; br.Parent = body
	for _, name in { "Running", "Climbing", "Swimming", "StateChanged" } do rawset(bh, name, M.sig(bh, name)) end
	body.Parent = workspace_
	local scr = M.newInstance("LocalScript"); scr.Name = "Animate"; scr._source = TREE_CHARACTER.Animate.source; scr.Parent = body
	local okRun, errRun = pcall(function() M.loadSource(scr)() end)
	for _ = 1, 3 do M.step(1 / 30) end
	local idle = Anims.Track(body, "Idle")
	check("animate: the idle plays from the shared track " .. tostring(errRun or ""), okRun and idle ~= nil and idle.IsPlaying)
	bh.Running:Fire(12)
	local jog = Anims.Track(body, "Jog")
	check("animate: running plays the shared jog and stops the idle", jog ~= nil and jog.IsPlaying and not idle.IsPlaying and Anims.Loaded(body) <= 3 and #M.errors == 0)
	body:Destroy()
end
do
	-- first person (P): the held weapon is drawn, the eye sits in the head, a melee weapon is held up in view
	local UIS = game_:GetService("UserInputService")
	local ConfigC = M.mockEnv.__require(RS.Shared.Config)
	local ArmIK = M.mockEnv.__require(game_:GetService("StarterPlayer").Client.ArmIK)
	local StyleC = M.mockEnv.__require(game_:GetService("StarterPlayer").Client.Style)
	local function wait(seconds) for _ = 1, math.ceil(seconds * 30) do M.step(1/30) end end
	for _, name in { "Stance", "Crouched", "Blocking", "Takedown", "Cutscene", "Carrying", "NeckHold", "Knocked", "Hidden" } do char:SetAttribute(name, nil) end
	while char:FindFirstChild("HeldWeapon") do char.HeldWeapon:Destroy() end
	char:SetAttribute("Weapon", "RebarBlade")
	local held = M.newInstance("Model"); held.Name = "HeldWeapon"; held:SetAttribute("WeaponId", "RebarBlade")
	local blade = M.newInstance("Part"); blade.Name = "Blade_Steel"; blade.Parent = held
	held.Parent = char
	wait(1.2)
	blade.LocalTransparencyModifier = 1 -- what Roblox does to everything in the character in first person
	UIS.InputBegan:Fire({ KeyCode = "KeyCode.P", UserInputType = "UserInputType.Keyboard" }, false)
	wait(0.6)
	check("first person: the held weapon is drawn", blade.LocalTransparencyModifier == 0)
	check("first person: the eye is in the head", math.abs(hum.CameraOffset.Y - ConfigC.Aim.FirstPerson.Eye.Y) < 0.1)
	check("first person: a melee weapon at rest is held up in view", ArmIK.Active(char, "Right"))
	UIS.InputBegan:Fire({ KeyCode = "KeyCode.P", UserInputType = "UserInputType.Keyboard" }, false)
	wait(0.8)
	check("first person: back in third person the arm is handed back", not ArmIK.Active(char, "Right") and #M.errors == 0)
	-- first person with a gun: the view model draws its own big gun with gloved hands; the body, its kit and the real
	-- gun are hidden; the mouse wheel goes in and out of first person
	do
		local VM = M.mockEnv.__require(game_:GetService("StarterPlayer").Client.ViewModel)
		blade.Parent = nil
		local hand = char:FindFirstChild("RightHand")
		if not hand then
			hand = M.newInstance("Part"); hand.Name = "RightHand"; hand.Size = M.V3.new(0.4, 0.4, 0.4); hand.Parent = char
		end
		hand.CFrame = root.CFrame * M.CF.new(0.8, 0.6, -0.6)
		held:SetAttribute("WeaponId", "M4A1")
		char:SetAttribute("Weapon", "CarbineSD")
		local function piece(name, size, at)
			local p = M.newInstance("Part"); p.Name = name; p.Size = size; p.Transparency = 0; p.CFrame = hand.CFrame * M.CF.new(at); p.Parent = held
			return p
		end
		local receiver = piece("Receiver_Gunmetal", M.V3.new(0.25, 0.5, 2), M.V3.new(0, 0.1, 0))
		piece("Trigger_Gunmetal", M.V3.new(0.04, 0.1, 0.05), M.V3.new(0, -0.15, 0.2))
		local optic = piece("Holo_Polymer", M.V3.new(0.2, 0.25, 0.35), M.V3.new(0, 0.45, 0.1)); optic:SetAttribute("Component", "Optic")
		held.PrimaryPart = receiver
		local grip = M.newInstance("Weld"); grip.Name = "Grip"; grip.Part0 = hand; grip.Part1 = receiver
		grip.C0 = M.CF.new(); grip.C1 = M.CF.new(0, -0.1, 0); grip.Parent = receiver
		local kit = M.newInstance("Folder"); kit.Name = "KitWorn"; kit.Parent = char
		local plate = M.newInstance("Part"); plate.Name = "Plate"; plate.Parent = kit
		root.AssemblyLinearVelocity = M.V3.new(0, 0, 0) -- standing still (no sprint lowering)
		UIS.InputBegan:Fire({ KeyCode = "KeyCode.P", UserInputType = "UserInputType.Keyboard" }, false)
		wait(0.6)
		check("view gun: P with a gun out draws the gun in view", VM.Active())
		check("view gun: the real gun is hidden, the copy is in the camera", receiver.LocalTransparencyModifier == 1
			and workspace_:FindFirstChild("ViewGun", true) ~= nil)
		check("view gun: worn kit is hidden in first person", plate.LocalTransparencyModifier == 1)
		local copy = workspace_:FindFirstChild("ViewGun", true)
		local rc = copy and copy:FindFirstChild("Receiver_Gunmetal")
		local rel = rc and workspace_.CurrentCamera.CFrame:PointToObjectSpace(rc.CFrame.Position)
		check("view gun: the gun sits ahead of the eye, low and to the right", rel ~= nil and rel.Z < -0.5 and rel.Z > -4
			and rel.X > 0 and rel.X < 1.2 and rel.Y < 0 and rel.Y > -1.2)
		local state = VM.State()
		check("view gun: both sleeves and the sight's red dot are built", state and state.Sleeves == 2 and state.Dot ~= nil)
		char:SetAttribute("Weapon", "Whisper")
		wait(0.1)
		check("view gun: a late rifle model cannot stand in for the Whisper", not VM.Active())
		char:SetAttribute("Weapon", "CarbineSD")
		wait(0.2)
		local stealth = M.mockEnv.__require(game_:GetService("StarterPlayer").Client.Stealth)
		local guard = M.newInstance("Model"); guard.Name = "G"; guard.Parent = workspace_
		local gr = M.newInstance("Part"); gr.Name = "HumanoidRootPart"; gr.CFrame = root.CFrame * M.CF.new(0, 0, -0.95); gr.Parent = guard
		local chest = M.newInstance("Part"); chest.Name = "UpperTorso"; chest.Size = M.V3.new(2, 1.6, 1)
		chest.CFrame = gr.CFrame * M.CF.new(0, 0.65, 0); chest.Parent = guard
		local cam = workspace_.CurrentCamera
		local previous = cam.CameraType
		char:SetAttribute("NeckHold", true)
		stealth.World("Hold", char, guard, true)
		wait(0.45)
		check("hold: a clear shoulder view and both arms on the guard", not VM.Active() and receiver.LocalTransparencyModifier == 1
			and (cam.CFrame.Position - gr.Position).Magnitude > 2 and ArmIK.Active(char, "Left") and ArmIK.Active(char, "Right"))
		char:SetAttribute("NeckHold", nil)
		stealth.World("Hold", char, guard, false)
		char:SetAttribute("Takedown", "Rear")
		stealth.World("Takedown", "Rear", char, guard, nil, 1.7, true)
		wait(0.25)
		check("hold: finish starts in contact with both bodies visible", cam.CameraType == "CameraType.Scriptable" and plate.LocalTransparencyModifier == 0
			and Anims.Track(char, "Takedown_Rear").TimePosition == 0.24 and receiver.LocalTransparencyModifier == 1)
		wait(1.5)
		char:SetAttribute("Takedown", nil)
		wait(0.4)
		check("hold: release returns the camera, arms and gun", cam.CameraType == previous and VM.Active() and not ArmIK.Active(char, "Left") and not ArmIK.Active(char, "Right"))
		guard:Destroy()
		UIS.InputChanged:Fire({ UserInputType = "UserInputType.MouseWheel", Position = M.V3.new(0, 0, -1) }, false)
		wait(0.6)
		check("view gun: the wheel out leaves first person", not VM.Active() and #M.errors == 0)
		kit:Destroy()
		for _, k in held:GetChildren() do k:Destroy() end
		blade.Parent = held
		held:SetAttribute("WeaponId", "RebarBlade")
	end
	-- a flick of the mouse picks the cut
	check("flick: no mouse move, no pick", StyleC.Flick() == nil)
	StyleC.Moved({ X = -90, Y = 10 })
	check("flick: the mouse thrown left asks for the cut to the left", StyleC.Flick() == "Left")
	wait(0.4)
	StyleC.Moved({ X = 5, Y = 120 })
	check("flick: thrown down asks for the overhead, and an old flick is forgotten", StyleC.Flick() == "Down")
	held:Destroy()
	-- the low-light optic: U does nothing without it, sees in the dark with it
	local LowLightC = M.mockEnv.__require(game_:GetService("StarterPlayer").Client.LowLight)
	char:SetAttribute("Cyber_Eyes", nil)
	UIS.InputBegan:Fire({ KeyCode = "KeyCode.U", UserInputType = "UserInputType.Keyboard" }, false)
	wait(0.3)
	check("lowlight: U does nothing without the optic", not LowLightC.On())
	char:SetAttribute("Cyber_Eyes", "LowLightOptic")
	UIS.InputBegan:Fire({ KeyCode = "KeyCode.U", UserInputType = "UserInputType.Keyboard" }, false)
	wait(0.3)
	check("lowlight: with the optic U turns it on", LowLightC.On())
	do
		local look = LowLightC.Look
		check("lowlight: the eye sees in cold cyan, not green", look.Tint.B > look.Tint.G and look.Tint.R < look.Tint.G)
	end
	UIS.InputBegan:Fire({ KeyCode = "KeyCode.U", UserInputType = "UserInputType.Keyboard" }, false)
	wait(0.3)
	check("lowlight: U again turns it off", not LowLightC.On() and #M.errors == 0)
	char:SetAttribute("Cyber_Eyes", nil)
	-- where a round lands: the surface decides what it throws, a hole stays, a near miss cracks past
	do
		local ImpactsC = M.mockEnv.__require(game_:GetService("StarterPlayer").Client.Impacts)
		local Enum = M.mockEnv.Enum
		local function slab(material, at, attrs)
			local p = M.newInstance("Part")
			p.Name = "ImpactSlab"
			p.Anchored, p.CanCollide = true, true
			p.Size = M.V3.new(10, 1, 10)
			p.CFrame = M.CF.new(at)
			p.Material = material
			for k, v in attrs or {} do p:SetAttribute(k, v) end
			p.Parent = workspace_
			return p
		end
		local steel = slab(Enum.Material.Metal, M.V3.new(400, 0, 400))
		local stone = slab(Enum.Material.Concrete, M.V3.new(430, 0, 400))
		local car = slab(Enum.Material.SmoothPlastic, M.V3.new(460, 0, 400), { Surface = "Metal" })
		check("impacts: concrete is stone, steel is metal, a car body marked Metal is metal", ImpactsC.KindOf(stone) == "Stone" and ImpactsC.KindOf(steel) == "Metal" and ImpactsC.KindOf(car) == "Metal")
		local holes = ImpactsC.Holes()
		local up = M.V3.new(0, 1, 0)
		local k1 = ImpactsC.Land(steel, M.V3.new(400, 0.5, 400), up)
		local k2 = ImpactsC.Land(stone, M.V3.new(430, 0.5, 400), up)
		ImpactsC.Round(nil, M.V3.new(400, 10, 400), M.V3.new(400, 0.5, 400), 120) -- the ray finds nothing in the mock: no harm
		check("impacts: a round on steel sparks, on concrete it dusts, and each leaves a hole", k1 == "Metal" and k2 == "Stone" and ImpactsC.Holes() == holes + 2)
		check("impacts: a puddle is water", ImpactsC.KindOf(slab(Enum.Material.Glass, M.V3.new(490, 0, 400), { Puddle = true })) == "Water")
		check("impacts: the distance from a point to a round's line", math.abs(ImpactsC.SegDistance(M.V3.new(0, 3, 0), M.V3.new(-10, 0, 0), M.V3.new(10, 0, 0)) - 3) < 1e-6)
		-- round 3 (Andy, 2026-12-10): everywhere in Endeavor, holes go with their wall, a suppressed rifle in layers
		local hole = nil
		for _, c in steel:GetChildren() do
			if c.Name == "RoundHole" then hole = c end
		end
		check("impacts: a hole lives inside the part it was shot into", hole ~= nil)
		check("impacts: terrain is read by its voxel's material", ImpactsC.KindOf(workspace_.Terrain, Enum.Material.Grass) == "Soft" and ImpactsC.KindOf(workspace_.Terrain, Enum.Material.Rock) == "Stone")
		ImpactsC.Clear()
		check("impacts: the hour clears every hole", ImpactsC.Holes() == 0)
		check("impacts: a suppressed rifle plays its own layers, other guns do not", ImpactsC.Report(M.V3.new(0, 0, 0), 38) == true and ImpactsC.Report(M.V3.new(0, 0, 0), 7) == false and ImpactsC.Report(M.V3.new(0, 0, 0), 120) == false)
		check("impacts: no errors", #M.errors == 0)
	end
end
-- the field kit screen (owner, 2026-12-11: the inventory, UI and menus reworked; the pack first)
do
	local ScreenC = M.mockEnv.__require(game_:GetService("StarterPlayer").Client.Screen)
	local RS = game_:GetService("ReplicatedStorage")
	local Remotes = RS.Remotes
	local sent = {}
	local function spy(name)
		Remotes[name].OnServerEvent:Connect(function(_, ...) table.insert(sent, { name, ... }) end)
	end
	for _, n in { "EquipItem", "Unequip", "DropItem", "UseItem", "Craft", "VaultPut", "ContainerTake", "RecruitAsk" } do
		spy(n)
	end
	check("screen: built, closed until asked", ScreenC.Root ~= nil and ScreenC.Root.Visible == false and ScreenC.Elements.Card ~= nil)
	Remotes.InventoryChanged.OnClientEvent:Fire({ Medkit = 2, Scrap = 3, Cloth = 4 }, "Fists", {}, {}, { W = 6, H = 4, Pack = "", Weight = 2.4, Carry = 15,
		Items = { { Id = "Medkit", X = 1, Y = 1, Rot = false, Count = 2 }, { Id = "Scrap", X = 2, Y = 1, Rot = false, Count = 3 }, { Id = "Cloth", X = 3, Y = 1, Rot = false, Count = 4 } } })
	ScreenC.Toggle("Pack")
	check("screen: Tab opens the pack tab, full screen", ScreenC.IsOpen() and ScreenC.Tab == "Pack" and ScreenC.Root.Size.X.Scale == 1 and ScreenC.Root.Size.Y.Scale == 1)
	check("screen: the load reads from the pack", ScreenC.Elements.Weight.Text:find("2.4 / 15", 1, true) ~= nil)
	local choices = ScreenC.Choices({ Id = "Medkit", Count = 2 }, 1, "pack", { vault = true })
	local names = {}
	for _, c in choices do names[c.text] = c end
	check("screen: a medkit's menu offers use, store, drop and drop one", names.Use ~= nil and names.Store ~= nil and names.Drop ~= nil and names["Drop one"] ~= nil)
	names.Use.fn()
	names["Drop one"].fn()
	local gotUse, gotDrop = false, false
	for _, e in sent do
		if e[1] == "UseItem" and e[2] == "Medkit" then gotUse = true end
		if e[1] == "DropItem" and e[2] == 1 and e[3] == 1 then gotDrop = true end
	end
	check("screen: menu choices tell the server", gotUse and gotDrop)
	local take = ScreenC.Choices({ Id = "Scrap", Count = 3 }, 2, "container", { key = "C1" })
	check("screen: a container's item can only be taken", #take == 1 and take[1].text == "Take")
	local vault = ScreenC.Choices({ Id = "Scrap", Count = 3 }, 2, "vault", {})
	check("screen: a vault stack takes one or all", #vault == 2)
	local weapons = M.mockEnv.__require(RS.Shared.Weapons)
	local someGun
	for id, def in weapons.Defs do
		if weapons.IsGun(def) then someGun = id break end
	end
	check("screen: guns fit the hand and the carried mount, not a head slot", someGun ~= nil and ScreenC.Fits("Weapon", someGun) and ScreenC.Fits("Second", someGun) and not ScreenC.Fits("Head", someGun))
	ScreenC.Show({ Id = "Medkit", Count = 2 })
	check("screen: the card names the item", ScreenC.Elements.Card.name.Text == "MEDKIT")
	ScreenC.Toggle("Craft")
	local rows = 0
	for _, c in ScreenC.Elements.CraftList:GetChildren() do
		if c:IsA("Frame") then rows += 1 end
	end
	check("screen: J/L and Craft switch tabs; crafting lists the recipes", ScreenC.Tab == "Craft" and ScreenC.IsOpen() and rows > 0)
	ScreenC.Toggle("Body")
	check("screen: the body tab holds the attributes and the loadout", ScreenC.Tab == "Body" and #ScreenC.Elements.BodyLeft:GetChildren() > 0 and #ScreenC.Elements.BodyRight:GetChildren() > 0)
	ScreenC.Toggle("Body")
	check("screen: the same key closes it", not ScreenC.IsOpen())
	-- round 2: the hideout, the recruit app, the computer and the market are tabs of the same screen
	local World = RS.Remotes.World
	local tabs = {}
	for _, t in ScreenC.Tabs do tabs[t] = true end
	check("screen: the hideout, recruit, computer and market are tabs", tabs.Hideout and tabs.Recruit and tabs.Computer and tabs.Market)
	local strip = ScreenC.Root:FindFirstChild("Strip")
	local function tabShown(name)
		local b = strip and strip:FindFirstChild("Tab" .. name)
		return b ~= nil and b.Visible == true
	end
	do
		local asked = false
		ScreenC.Toggle("Recruit")
		for _, e in sent do
			if e[1] == "RecruitAsk" then asked = true end
		end
		local holder = ScreenC.Root:FindFirstChild("PageRecruit", true)
		local text = false
		for _, d in (holder and holder:GetDescendants() or {}) do
			if d:IsA("TextLabel") and d.Text ~= "" then text = true end
		end
		check("screen: N away from a terminal asks for the recruit app and shows something", asked and text and ScreenC.Tab == "Recruit")
		ScreenC.Close()
	end
	check("screen: the computer's tab is hidden away from the computer", not tabShown("Computer") and tabShown("Hideout"))
	World.OnClientEvent:Fire("Terminal", { Credits = 5, Completed = 0, Apps = {}, Locked = {}, Contracts = {}, House = {}, Market = {}, Archive = {} })
	check("screen: at the computer the screen opens on its tab", ScreenC.IsOpen() and ScreenC.Tab == "Computer" and tabShown("Computer"))
	ScreenC.Toggle("Pack")
	World.OnClientEvent:Fire("Terminal", { Credits = 6, Completed = 0, Apps = {}, Locked = {}, Contracts = {}, House = {}, Market = {}, Archive = {} })
	check("screen: a later push from the computer does not pull you off the pack", ScreenC.Tab == "Pack")
	World.OnClientEvent:Fire("TerminalClose")
	check("screen: logging out hides the computer's tab", not tabShown("Computer"))
	ScreenC.Close()
	check("screen: round 2 no errors", #M.errors == 0)
	check("screen: no errors", #M.errors == 0)
end
-- the quiet HUD (owner, 2026-12-11): a thin health line stays; the rest comes and goes (client/Vitals.lua)
do
	local V = M.mockEnv.__require(game_:GetService("StarterPlayer").Client.Vitals)
	local UDim2 = M.mockEnv.UDim2
	local clock = M.mockEnv.os.clock
	local H = M.mockEnv.__require(game_:GetService("ReplicatedStorage").Shared.Config).Hud
	local t = clock() + 1000
	V.Step(t)
	check("quiet hud: at rest only the health line shows", V.Shown.Health and not V.Shown.Stamina and not V.Shown.Posture and not V.Shown.Charge and not V.Shown.Skills and not V.Shown.Quest)
	local words = 0
	for _, g in V.Line do
		for _, d in g:GetDescendants() do
			if d:IsA("TextLabel") then words += 1 end
		end
	end
	check("quiet hud: the lines carry no words or numbers", words == 0)
	V.Fill.Stamina.Size = UDim2.fromScale(0.4, 1)
	local now = clock()
	V.Step(now)
	check("quiet hud: stamina slides in above health when it moves", V.Shown.Stamina and V.Stack[1] == "Stamina" and not V.Shown.Posture)
	V.Fill.Posture.Size = UDim2.fromScale(0.7, 1)
	V.Step(clock())
	check("quiet hud: posture joins it, stacked above", V.Shown.Posture and V.Stack[1] == "Stamina" and V.Stack[2] == "Posture")
	V.Step(clock() + H.Lines.Hold + 0.5)
	check("quiet hud: both slide away once they stop moving", not V.Shown.Stamina and not V.Shown.Posture and V.Shown.Health and #V.Stack == 0)
	V.Fight(t)
	V.Step(t + 0.1)
	check("quiet hud: the skill slots show in a fight", V.Shown.Skills)
	V.Step(t + H.Skills.Hold + 0.1)
	check("quiet hud: and fade a few seconds after", not V.Shown.Skills)
	local hud = game_:GetService("Players").LocalPlayer.PlayerGui:FindFirstChild("ConduitHUD")
	local plates = 0
	for _, c in V.Skills:GetChildren() do
		if c:IsA("Frame") then plates += 1 end
	end
	check("quiet hud: the R/Y/V plates live in the fading group", plates == 3)
	V.Note("Quest", "> A TEST   0/1")
	V.Step(clock())
	check("quiet hud: the quest line shows when it changes", V.Shown.Quest)
	V.Step(clock() + H.Notes.Hold + 0.5)
	check("quiet hud: and fades after", not V.Shown.Quest)
	M.step(H.Notes.Hold + 1)
	V.Note("Quest", "> A TEST   0/1")
	V.Step(clock())
	check("quiet hud: the same quest line again stays hidden", not V.Shown.Quest)
	V.Note("Level", "LV 03", true)
	V.Step(clock())
	check("quiet hud: the level line is quiet on its first value", not V.Shown.Level)
	V.Note("Level", "LV 04")
	V.Step(clock())
	check("quiet hud: and shows when the level line changes", V.Shown.Level)
	local controls = hud and hud:FindFirstChild("Controls")
	check("quiet hud: the controls card does not show itself", controls ~= nil and controls.Visible == false)
	check("quiet hud: no errors", #M.errors == 0)
end
-- the camera never inside a body (owner, 2026-12-15; client/CameraClear.lua) and the death screen's line
do
	local CC = M.mockEnv.__require(game_:GetService("StarterPlayer").Client.CameraClear)
	local Cfg = M.mockEnv.__require(game_:GetService("ReplicatedStorage").Shared.Config)
	local V3 = M.V3
	local body = { model = nil, bottom = V3.new(0, 1, 0), top = V3.new(0, 5, 0), radius = 1.25 }
	local head = V3.new(0, 4.5, 6)
	local inside = V3.new(0.3, 3.5, 0.4)
	local p = CC.Solve(inside, head, { body })
	check("camera clear: a camera inside a body is lifted or pulled out of it", p ~= nil and p ~= false and CC.Depth(p, body.bottom, body.top, body.radius) <= 0)
	check("camera clear: a clear camera is left alone", CC.Solve(V3.new(0, 4, 6), head, { body }) == nil)
	local old = Cfg.CameraClear.MaxLift
	Cfg.CameraClear.MaxLift = 0.1
	local q = CC.Solve(inside, head, { body })
	check("camera clear: with no room above it pulls in toward the head", q ~= nil and q ~= false and CC.Depth(q, body.bottom, body.top, body.radius) <= 0 and (q - head).Magnitude < (inside - head).Magnitude)
	local r = CC.Solve(inside, V3.new(0, 3.5, 0.2), { body })
	check("camera clear: with no room at all the body fades instead", r == false)
	Cfg.CameraClear.MaxLift = old
	local V = M.mockEnv.__require(game_:GetService("StarterPlayer").Client.Vitals)
	local reboot = V.DeathLine({ Survived = 0, Level = 3, Kills = 1 })
	check("death screen: no 00:00 when the time is not known", not reboot:find("00:00") and reboot:find("LV 3") ~= nil)
	check("death screen: the time alive reads minutes and seconds", V.DeathLine({ Survived = 125, Level = 1, Kills = 0 }):find("02:05 ALIVE") ~= nil)
	check("death screen: and hours past the hour", V.DeathLine({ Survived = 3725, Level = 1, Kills = 0 }):find("1:02:05 ALIVE") ~= nil)
	check("camera clear: no errors", #M.errors == 0)
end
-- the first-person camera's image (owner, 2026-12-22; shared/BodyCam.lua): grain, edges, sway, eyes, the corner line
do
	local BC = M.mockEnv.__require(game_:GetService("ReplicatedStorage").Shared.BodyCam)
	local UIS = game_:GetService("UserInputService")
	local function wait(seconds) for _ = 1, math.ceil(seconds * 30) do M.step(1/30) end end
	local Lighting = game_:GetService("Lighting")
	check("bodycam: a dark scene is turned up a little, a bright one down more", BC.TargetFor(0.05) > 0 and BC.TargetFor(3) < 0 and BC.TargetFor(0.001) <= 0.25 and BC.TargetFor(100) >= -0.5)
	local still = BC.Sway(1, 0, false, 0)
	local walking = BC.Sway(1, 1, false, 1)
	local aimed = BC.Sway(1, 1, true, 1)
	local function roll(cf) return math.abs(cf.RightVector.Y) end
	check("bodycam: walking rolls the camera, aiming steadies it", roll(walking) > roll(still) and roll(aimed) < roll(walking))
	check("bodycam: the corner line is terse machine text", BC.StampText(0):match("^> STACK %. [REC ]+ %. %d%d:%d%d:%d%d$") ~= nil)
	BC.Step(1 / 60, 100)
	check("bodycam: off in third person", BC.Elements().Gui == nil or BC.Elements().Gui.Enabled == false)
	Lighting.ExposureCompensation = 0.2
	UIS.InputBegan:Fire({ KeyCode = "KeyCode.P", UserInputType = "UserInputType.Keyboard" }, false)
	wait(0.1)
	local camera = workspace_.CurrentCamera
	root.AssemblyLinearVelocity = M.V3.new(12, 0, 0)
	BC.Unsway()
	local before = camera.CFrame
	BC.Step(1 / 60, 101)
	local e = BC.Elements()
	check("bodycam: on in first person (P)", e.Gui ~= nil and e.Gui.Enabled == true and e.Active == true)
	BC.Unsway()
	check("bodycam: the sway comes off before the camera, so it never adds up", (camera.CFrame.Position - before.Position).Magnitude < 1e-4 and camera.CFrame.LookVector:Dot(before.LookVector) > 0.99999)
	check("bodycam: the eyes' share rides on the base exposure", math.abs(Lighting.ExposureCompensation - (0.2 + BC.Elements().Exposure)) < 1e-4)
	-- the eye (owner, 2026-12-23: the backyard film's fidelity; blinks, head, glare, far background)
	check("eye: a blink closes fast, stays shut a moment, opens slower", BC.Lids(0.02) > 0 and BC.Lids(0.02) < 1 and BC.Lids(0.07) == 1 and BC.Lids(0.12) > 0 and BC.Lids(1) == 0)
	local rollL, _ = BC.Head(300, 300)
	local rollR, _ = BC.Head(-300, -300)
	local rollHuge, _ = BC.Head(5000, 5000)
	check("eye: the head rolls into a turn, both ways, and never far", rollL > 0 and rollR < 0 and rollHuge <= 2.2 + 1e-6)
	local _, steady = BC.Head(200, 200)
	local _, carry = BC.Head(0, 200)
	check("eye: a fast look that stops carries on a little, a steady turn does not", math.abs(steady) < 1e-6 and carry > 0 and carry <= 1.4 + 1e-6)
	local sunUp = M.V3.new(0, 0.5, -0.866)
	check("eye: the sun glares when looked at, not when behind or blocked or set",
		BC.SunGlare(M.V3.new(0, 0.5, -0.866), sunUp, true) > 0.9 and BC.SunGlare(M.V3.new(0, 0, 1), sunUp, true) == 0
		and BC.SunGlare(M.V3.new(0, 0.5, -0.866), sunUp, false) == 0 and BC.SunGlare(M.V3.new(0, -0.5, -0.866), M.V3.new(0, -0.5, -0.866), true) == 0)
	local ee = BC.Elements()
	check("eye: the far background goes soft in first person", ee.Depth ~= nil and ee.Depth.Enabled == true and ee.Depth.NearIntensity == 0 and ee.Depth.FocusDistance + ee.Depth.InFocusRadius >= 150)
	check("eye: lids and glare sprites are built", ee.Lids.Top ~= nil and ee.Lids.Bottom ~= nil and #ee.Glares >= 2)
	M.mockEnv.__require(game_:GetService("StarterPlayer").Client.Vitals).Fight(-1e6) -- no fight lately
	BC.Step(1 / 60, 300)
	local shut = ee.Lids.Top.Visible == true and ee.Lids.Bottom.Visible == true
	BC.Step(1 / 60, 300.5)
	check("eye: a blink comes, and is gone half a second later", shut and ee.Lids.Top.Visible == false)
	local depthPart = ee.Depth
	UIS.InputBegan:Fire({ KeyCode = "KeyCode.P", UserInputType = "UserInputType.Keyboard" }, false)
	wait(0.1)
	BC.Step(1 / 60, 102)
	check("eye: back in third person the far background is sharp again", depthPart.Enabled == false or depthPart.FarIntensity ~= 0.18)
	check("bodycam: back in third person the base exposure is put back", math.abs(Lighting.ExposureCompensation - 0.2) < 1e-4 and BC.Elements().Gui.Enabled == false)
	root.AssemblyLinearVelocity = M.V3.new(0, 0, 0)
	check("bodycam: no errors", #M.errors == 0)
end
-- the pre-rendered flipbook (owner, 2026-12-23; client/Flipbook.lua)
do
	local FB = M.mockEnv.__require(game_:GetService("StarterPlayer").Client.Flipbook)
	check("flipbook: frames step at the book's pace and end after the last", FB.FrameAt(0, 48) == 1 and FB.FrameAt(1, 48) == 13 and FB.FrameAt(3.99, 48) == 48 and FB.FrameAt(4.01, 48) == nil)
	check("flipbook: it fades in and out, and holds clear between", FB.Fade(0, 4) == 1 and FB.Fade(2, 4) == 0 and FB.Fade(4, 4) == 1)
	check("flipbook: the opening has frames", #FB.Frames("Opening") > 0)
	check("flipbook: an unknown book does not play", FB.Play(game_:GetService("Players").LocalPlayer.PlayerGui, "Nothing") == false)
end
-- the flashlight's key (client/Flashlight): F with a gun out or the pack open, F still blocks with a blade, a rebound key always
do
	local FLC = M.mockEnv.__require(game_:GetService("StarterPlayer").Client.Flashlight)
	local RemotesC = M.mockEnv.__require(game_:GetService("ReplicatedStorage").Shared.Remotes)
	local sent = {}
	RemotesC.Light.OnServerEvent:Connect(function(_, which) table.insert(sent, which or "auto") end)
	local me = game_:GetService("Players").LocalPlayer
	local body = me.Character
	me:SetAttribute("LightKey", nil)
	body:SetAttribute("Weapon", "PipeClub")
	check("flashlight: F with a blade is still block and parry", FLC.Began("KeyCode.F", false) == false and #sent == 0)
	check("flashlight: F with the pack open switches the chest light", FLC.Began("KeyCode.F", true) == true and sent[1] == "Chest")
	body:SetAttribute("Weapon", "Whisper")
	check("flashlight: F with a gun out switches the light", FLC.Began("KeyCode.F", false) == true and sent[2] == "auto")
	me:SetAttribute("LightKey", "Four")
	body:SetAttribute("Weapon", "PipeClub")
	check("flashlight: rebound, F blocks again and the new key works with anything in hand", FLC.Began("KeyCode.F", false) == false and FLC.Began("KeyCode.Four", false) == true and #sent == 3)
	me:SetAttribute("LightKey", nil)
	local rows = {}
	FLC.Rows(nil, function(_, text, buttons) table.insert(rows, { text, buttons }) end)
	check("flashlight: the loadout panel shows the key and lets it change", #rows == 1 and rows[1][1]:find("LIGHT KEY") ~= nil and rows[1][2][1].text == "Change")
	check("flashlight: no errors", #M.errors == 0)
end
-- the ruined city's weather (client/Weather, CameraTrail, FootPlant; Config.Weather)
do
	local WX = M.mockEnv.__require(game_:GetService("StarterPlayer").Client.Weather)
	local CT = M.mockEnv.__require(game_:GetService("StarterPlayer").Client.CameraTrail)
	local FP = M.mockEnv.__require(game_:GetService("StarterPlayer").Client.FootPlant)
	local ImpactsC = M.mockEnv.__require(game_:GetService("ReplicatedStorage").Shared.Impacts)
	local MSv = game_:GetService("MaterialService")
	local me = game_:GetService("Players").LocalPlayer
	local body = me.Character
	local hrp = body:FindFirstChild("HumanoidRootPart")
	local saved = hrp.CFrame
	hrp.CFrame = M.CF.new(3, 5, 3)
	for _ = 1, 20 do M.step(1/30) end
	-- open asphalt everywhere at y 2, the sky clear overhead
	local ground = M.newInstance("Part")
	ground.Name = "TestGround"
	ground.Anchored, ground.CanCollide = true, true
	ground.Parent = workspace_
	local lamp = M.newInstance("Part")
	lamp.Name = "TestSign"
	lamp.Material = "Material.Neon"
	lamp.Color = M.mockEnv.Color3.new(1, 0.2, 0.6)
	lamp.Size = M.V3.new(4, 1, 0.4)
	lamp.Transparency = 0
	lamp.Position = M.V3.new(12, 14, 30)
	lamp.CFrame = M.CF.new(12, 14, 30)
	lamp.Parent = workspace_
	workspace_.Raycast = function(_, origin, dir)
		if dir.Y < 0 and origin.Y > 2 and origin.Y + dir.Y <= 2.01 then
			return { Position = M.V3.new(origin.X, 2, origin.Z), Normal = M.V3.new(0, 1, 0), Material = "Material.Asphalt", Instance = ground, Distance = origin.Y - 2 }
		end
		return nil
	end
	workspace_:SetAttribute("Weather", "Rain")
	WX.SetWetness(0)
	WX.Step(30)
	check("weather: rain soaks the streets and the ground turns to its wet twin", WX.Wetness() == 1 and MSv:GetBaseMaterialOverride("Material.Asphalt") == "Wet_Asphalt" and MSv:GetBaseMaterialOverride("Material.Brick") == "Wet_Brick")
	local n = 0
	for _ in WX.Puddles do n += 1 end
	check("weather: puddles lie on the open ground round you, and the rain rings them", n > 3 and #ImpactsC.Puddles > 3 and ImpactsC.Puddles[1]:GetAttribute("Puddle") == true)
	local first = {}
	for k in WX.Puddles do first[k] = true end
	WX.Step(0.5)
	local same = true
	for k in WX.Puddles do if not first[k] then same = false end end
	check("weather: the same puddles stay in the same places", same)
	WX.File(lamp)
	workspace_.CurrentCamera.CFrame = M.CF.new(0, 7, 0)
	local drawn = WX.Streaks(workspace_.CurrentCamera)
	local streak = workspace_:FindFirstChild("WeatherFx") and workspace_.WeatherFx:FindFirstChild("WetStreak")
	local img = streak and streak:FindFirstChildOfClass("SurfaceGui") and streak:FindFirstChildOfClass("SurfaceGui"):FindFirstChildOfClass("ImageLabel")
	-- the line from the eye (y 7) to the sign's image (y 2 - 12 = -10) meets the ground 5/17 of the way to it
	local want = M.V3.new(12 * 5 / 17, 2, 30 * 5 / 17)
	check("weather: a lit sign throws its streak where its reflection meets the wet ground", drawn == 1 and img ~= nil and img.ImageTransparency < 1 and (M.V3.new(streak.Position.X, 2, streak.Position.Z) - want).Magnitude < 8 and streak.Position.Y < 2.2)
	check("weather: the streak takes the sign's colour", img ~= nil and img.ImageColor3.R > 0.99 and img.ImageColor3.G < 0.3)
	local banks = 0
	for _ in WX.Banks() do banks += 1 end
	local someBank = next(WX.Banks()) and WX.Banks()[next(WX.Banks())]
	check("weather: mist banks lie on the ground and drift in the rain", banks > 0 and someBank:FindFirstChild("Mist").Rate > 0)
	local paper, sootE = WX.Litter()
	check("weather: wet paper blows on the wind, the soot is rained out", paper.Rate == M.mockEnv.__require(RS.Shared.Config).Weather.Litter.RainRate and sootE.Rate == 0 and paper.WindAffectsDrag == true)
	workspace_:SetAttribute("Weather", "Clear")
	WX.Step(70)
	check("weather: it dries after the rain, the dry ground comes back and the puddles go", WX.Wetness() == 0 and MSv:GetBaseMaterialOverride("Material.Asphalt") ~= "Wet_Asphalt" and next(WX.Puddles) == nil)
	check("weather: no streak on dry ground", WX.Streaks(workspace_.CurrentCamera) == 0)
	workspace_:SetAttribute("Weather", "Fog")
	WX.Step(0.5)
	check("weather: fog thickens the mist", someBank.Parent == nil or someBank:FindFirstChild("Mist").Rate > M.mockEnv.__require(RS.Shared.Config).Weather.Mist.Rate.Rain)
	workspace_:SetAttribute("Weather", "Clear")
	workspace_.Raycast = nil
	ground:Destroy()
	lamp:Destroy()
	-- the camera trails a fast turn, and the trail comes off before the next camera step
	local camera = workspace_.CurrentCamera
	camera.CameraType = "CameraType.Custom"
	camera.CFrame = M.CF.new(0, 8, 10)
	camera.Focus = M.CF.new(0, 6, 0)
	CT.Step(1/60)
	camera.CFrame = M.CF.new(0, 8, 10) * M.CF.Angles(0, math.rad(-4), 0) -- a quick turn right
	local clean = camera.CFrame
	local yaw = CT.Step(1/60)
	check("camera trail: a quick turn right leaves the camera a little behind, to the left", yaw > 0.01 and yaw <= 3.5)
	CT.Undo()
	check("camera trail: it comes off exactly before the next camera step", (camera.CFrame.Position - clean.Position).Magnitude < 1e-4 and camera.CFrame.LookVector:Dot(clean.LookVector) > 0.99999)
	body:SetAttribute("Aiming", true)
	for _ = 1, 30 do CT.Step(1/60); CT.Undo() end
	local y2 = CT.Step(1/60)
	CT.Undo()
	body:SetAttribute("Aiming", nil)
	check("camera trail: never while aiming", math.abs(y2) < 0.05)
	-- feet: the knee bends to put a sole on a higher step, bones keep their length
	local H, G = M.V3.new(0, 3, 0), M.V3.new(0, 0.8, 0.2)
	local K = FP.Knee(H, G, 1.2, 1.2, M.V3.new(0, 0, 1))
	check("feet: the raised leg keeps its bones' lengths and bends forward", K ~= nil and math.abs((K - H).Magnitude - 1.2) < 1e-3 and math.abs((G - K).Magnitude - 1.2) < 1e-3 and K.Z > 0.2)
	check("feet: a body without leg joints is left alone", FP.Body(body, 1/60) == 0)
	hrp.CFrame = saved
	check("weather: no errors", #M.errors == 0)
end
print("errors:", #M.errors)
for _, e in M.errors do print(e) end
