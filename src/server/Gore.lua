-- Gore (design doc section 9). Everything here is gated by Config.Destruction.GoreLevel:
--   Moderate   - light, distant blood on hits; bodies vanish on respawn.
--   Restricted - blood spray and pooling, dismemberment on heavy/explosive kills, bodies that
--                stay as persistent corpses (looted via their remains, frozen after settling).
-- The level is a server decision; clients only draw what the "World" remote tells them.
-- NOTE: the Restricted content label itself is applied in the Roblox Creator Dashboard
-- questionnaire; this module only makes the game match that label.
local CollectionService = game:GetService("CollectionService")
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage.Shared
local Config = require(Shared.Config)
local Remotes = require(Shared.Remotes)
local Weapons = require(Shared.Weapons)
local Combat = require(script.Parent.Combat)

local Gore = {}

local LIMBS = { "Left Arm", "Right Arm", "Left Leg", "Right Leg", "LeftUpperArm", "RightUpperArm", "LeftLowerArm", "RightLowerArm",
	"LeftHand", "RightHand", "LeftUpperLeg", "RightUpperLeg", "LeftLowerLeg", "RightLowerLeg", "LeftFoot", "RightFoot", "Head" }

local folder
local corpses = {} -- ordered; oldest first

local function restricted()
	return Config.Destruction.GoreLevel == "Restricted"
end

local function world(kind, ...)
	Remotes.World:FireAllClients(kind, ...)
end

-- ===== Blood on hits =====
local function onResolved(attacker, victim, result)
	if result ~= "hit" and result ~= "guardbreak" then
		return
	end
	local root = victim:FindFirstChild("HumanoidRootPart")
	if not root then
		return
	end
	local aroot = attacker:FindFirstChild("HumanoidRootPart")
	local dir = if aroot then (root.Position - aroot.Position) * Vector3.new(1, 0, 1) else Vector3.zero
	-- Moderate: a small distant spray. Restricted: spray + a pool on the ground.
	world("Blood", root.Position, if dir.Magnitude > 0.1 then dir.Unit else Vector3.zAxis, restricted())
end

-- ===== Wounds and blood that stay (Config.Gore.Wounds / WeaponBlood) =====
local CUT_FAMILIES = { Blade = true, Spear = true }
local BODY_LIMBS = { "Head", "UpperTorso", "LowerTorso", "LeftUpperArm", "LeftLowerArm", "LeftHand", "RightUpperArm",
	"RightLowerArm", "RightHand", "LeftUpperLeg", "LeftLowerLeg", "LeftFoot", "RightUpperLeg", "RightLowerLeg", "RightFoot",
	"Torso", "Left Arm", "Right Arm", "Left Leg", "Right Leg" }

local function mark(name, size, color, transparency)
	local p = Instance.new("Part")
	p.Name = name
	p.Size = size
	p.Color = color
	p.Material = Enum.Material.SmoothPlastic
	p.Transparency = transparency or 0
	p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow, p.Massless = false, false, false, false, true
	return p
end

local function weldTo(part, onto)
	local w = Instance.new("WeldConstraint")
	w.Part0, w.Part1 = onto, part
	w.Parent = part
end

-- the limb whose box is nearest the point, and the point clamped onto that box
local function nearestLimb(model, at)
	local best, bestD, bestP
	for _, name in BODY_LIMBS do
		local limb = model:FindFirstChild(name)
		if limb and limb:IsA("BasePart") and not limb:GetAttribute("Severed") then
			local local_ = limb.CFrame:PointToObjectSpace(at)
			local h = limb.Size / 2
			local c = Vector3.new(math.clamp(local_.X, -h.X, h.X), math.clamp(local_.Y, -h.Y, h.Y), math.clamp(local_.Z, -h.Z, h.Z))
			local d = (local_ - c).Magnitude
			if not bestD or d < bestD then
				best, bestD, bestP = limb, d, c
			end
		end
	end
	return best, bestP
end

local function kindOf(attacker, opts)
	if opts.WoundKind == "Bullet" then
		return "Hole"
	elseif opts.WoundKind == "Cut" then
		return "Cut"
	end
	-- an enemy's blow carries no weapon of its own here: its body says what it holds
	local def = Weapons.Defs[attacker:GetAttribute("Weapon") or ""]
	return if def and CUT_FAMILIES[def.Family] then "Cut" else "Bruise"
end

-- a mark where the blow landed, on the limb under it (it moves with the limb, and the skin follows the limb)
function Gore.Wound(model, at, dir, kind, heavy)
	local W = Config.Gore.Wounds
	local limb, p = nearestLimb(model, at)
	if not limb then
		return nil
	end
	-- the face of the box the point is on: its normal, and the point pulled in toward the slimmer skin
	local h = limb.Size / 2
	local rel = Vector3.new(p.X / math.max(h.X, 1e-3), p.Y / math.max(h.Y, 1e-3), p.Z / math.max(h.Z, 1e-3))
	local ax = math.abs(rel.X)
	local normal = Vector3.new(math.sign(rel.X), 0, 0)
	if math.abs(rel.Y) > ax and math.abs(rel.Y) >= math.abs(rel.Z) then
		normal = Vector3.new(0, math.sign(rel.Y), 0)
	elseif math.abs(rel.Z) > ax then
		normal = Vector3.new(0, 0, math.sign(rel.Z))
	end
	if normal.Magnitude < 0.5 then
		normal = Vector3.zAxis
	end
	local sink = normal * (normal * h).Magnitude * W.Sink
	local worldN = limb.CFrame:VectorToWorldSpace(normal)
	local pos = limb.CFrame:PointToWorldSpace(p - sink)
	local mult = if heavy then W.Heavy else 1
	local part
	if kind == "Cut" then
		local len = (W.Cut.Length[1] + math.random() * (W.Cut.Length[2] - W.Cut.Length[1])) * mult
		part = mark("Wound", Vector3.new(W.Cut.Width * mult, 0.03, len), W.Cut.Color)
	elseif kind == "Hole" then
		part = mark("Wound", Vector3.new(W.Hole.Size, 0.03, W.Hole.Size), W.Hole.Color)
		part.Shape = Enum.PartType.Cylinder
		part.Size = Vector3.new(0.03, W.Hole.Size, W.Hole.Size)
	else
		local d = (W.Bruise.Size[1] + math.random() * (W.Bruise.Size[2] - W.Bruise.Size[1])) * mult
		part = mark("Wound", Vector3.new(0.03, d, d), W.Bruise.Color, W.Bruise.Transparency)
		part.Shape = Enum.PartType.Cylinder
	end
	-- lay it flat on the face: a cut runs along the blow, a round mark faces out
	local along = if typeof(dir) == "Vector3" then dir - worldN * dir:Dot(worldN) else Vector3.zero
	if along.Magnitude < 0.05 then
		along = limb.CFrame.UpVector - worldN * limb.CFrame.UpVector:Dot(worldN)
	end
	if along.Magnitude < 0.05 then
		along = limb.CFrame.RightVector
	end
	along = along.Unit
	local cf = CFrame.fromMatrix(pos, worldN:Cross(along).Unit, worldN, -along) -- Y = out of the face, Z = along
	if part.Shape == Enum.PartType.Cylinder then
		cf = CFrame.fromMatrix(pos, worldN, along, worldN:Cross(along).Unit) -- a cylinder's axis is X
	end
	part.CFrame = cf
	part:SetAttribute("Limb", limb.Name)
	part:SetAttribute("Kind", kind)
	local holder = model:FindFirstChild("Wounds")
	if not holder then
		holder = Instance.new("Folder")
		holder.Name = "Wounds"
		holder.Parent = model
	end
	weldTo(part, limb)
	part.Parent = holder
	local all = holder:GetChildren()
	if #all > W.Max then
		all[1]:Destroy() -- GetChildren keeps the order they were added in
	end
	return part
end

-- a smear on the weapon where it went in: the part of the weapon nearest the contact, coated over a short stretch
function Gore.Blood(attacker, at)
	local B = Config.Gore.WeaponBlood
	local held = attacker:FindFirstChild("HeldWeapon")
	if not held then
		return nil
	end
	local best, bestD, bestP
	for _, p in held:GetDescendants() do
		if p:IsA("BasePart") and p.Name ~= "WeaponBlood" and (p.Transparency or 0) < 1 then
			local l = p.CFrame:PointToObjectSpace(at)
			local h = p.Size / 2
			local c = Vector3.new(math.clamp(l.X, -h.X, h.X), math.clamp(l.Y, -h.Y, h.Y), math.clamp(l.Z, -h.Z, h.Z))
			local d = (l - c).Magnitude
			if not bestD or d < bestD then
				best, bestD, bestP = p, d, c
			end
		end
	end
	if not best then
		return nil
	end
	-- along the part's thin axis it wraps the whole thickness; along the others a short stretch
	local s = best.Size
	local thin = math.min(s.X, s.Y, s.Z)
	local function side(v)
		return if v == thin then v * 1.12 + 0.01 else math.min(v * 1.02, B.Size * (0.6 + math.random() * 0.4))
	end
	local size = Vector3.new(side(s.X), side(s.Y), side(s.Z))
	local function within(v, whole, part)
		local room = math.max(0, (whole - part) / 2)
		return math.clamp(v, -room, room)
	end
	local centre = Vector3.new(
		if s.X == thin then 0 else within(bestP.X, s.X, size.X),
		if s.Y == thin then 0 else within(bestP.Y, s.Y, size.Y),
		if s.Z == thin then 0 else within(bestP.Z, s.Z, size.Z))
	local smear = mark("WeaponBlood", size, B.Color, 0.15)
	smear.CFrame = best.CFrame * CFrame.new(centre)
	weldTo(smear, best)
	smear.Parent = held
	CollectionService:AddTag(smear, "WeaponBlood")
	local mine = {}
	for _, x in held:GetChildren() do
		if x.Name == "WeaponBlood" then
			table.insert(mine, x)
		end
	end
	if #mine > B.Max then
		mine[1]:Destroy()
	end
	return smear
end

local function onWounded(attacker, victim, at, dir, opts, amount)
	if not restricted() or typeof(at) ~= "Vector3" then
		return
	end
	local kind = kindOf(attacker, opts)
	Gore.Wound(victim, at, dir, kind, (amount or 0) >= Config.Impacts.Hit.HeavyAmount)
	if kind ~= "Hole" then
		Gore.Blood(attacker, at)
	end
end

-- ===== Death: dismemberment + persistent corpse =====
local function freezeCorpse(corpse)
	for _, p in corpse:GetDescendants() do
		if p:IsA("BasePart") then
			p.Anchored = true
			p.CanCollide = not p:GetAttribute("Skin")
		end
	end
end

local function makeCorpse(model, violent)
	local corpse = Instance.new("Model")
	corpse.Name = "Corpse"
	local parts = {}
	for _, p in model:GetChildren() do
		if p:IsA("BasePart") and p.Name ~= "HumanoidRootPart" then
			local c = p:Clone()
			for _, child in c:GetChildren() do
				if child:IsA("JointInstance") or child:IsA("Attachment") or child:IsA("ProximityPrompt") then
					child:Destroy()
				end
			end
			c.Anchored, c.CanCollide = false, true
			c:SetAttribute("Corpse", true)
			c.Parent = corpse
			table.insert(parts, c)
		elseif p:IsA("Accessory") then
			local handle = p:FindFirstChild("Handle")
			if handle then
				local c = handle:Clone()
				c.Anchored, c.CanCollide = false, false
				c.Parent = corpse
			end
		end
	end
	if #parts == 0 then
		corpse:Destroy()
		return nil
	end
	-- A one-piece body (server/Rigs.lua): the limbs cloned above are its invisible stand-ins. A body that holds
	-- together keeps its skin, which follows the cloned limbs on every client (shared/Skin.lua). A body blown apart
	-- cannot (one mesh cannot be in five places), so its limbs show themselves instead.
	require(script.Parent.Dismember).CopyTo(model, corpse)
	-- the marks the blows left go with the body
	local wounds = model:FindFirstChild("Wounds")
	if wounds then
		for _, w in wounds:GetChildren() do
			local limb = corpse:FindFirstChild(w:GetAttribute("Limb") or "")
			if w:IsA("BasePart") and limb then
				local c = w:Clone()
				for _, j in c:GetChildren() do
					j:Destroy()
				end
				c.CFrame = w.CFrame
				weldTo(c, limb)
				c.Parent = corpse
			end
		end
	end
	local skin = model:FindFirstChild("Skin")
	if skin and not violent then
		local copy = skin:Clone()
		local holder = copy:FindFirstChild("RootPart")
		local hips = corpse:FindFirstChild("LowerTorso")
		local old = holder and holder:FindFirstChild("SkinWeld")
		if old then
			old:Destroy()
		end
		if holder and hips then
			local weld = Instance.new("WeldConstraint")
			weld.Name = "SkinWeld"
			weld.Part0, weld.Part1 = hips, holder
			weld.Parent = holder
			copy.Parent = corpse
		else
			copy:Destroy()
			skin = nil
		end
	end
	if skin and violent or (not skin and model:GetAttribute("Skinned")) then
		for _, c in parts do
			if c:GetAttribute("Proxy") then
				c.Transparency = 0
			end
		end
	end
	-- a violent death (explosive / heavy) scatters limbs; otherwise the body holds together loosely
	if violent then
		for _, c in parts do
			if table.find(LIMBS, c.Name) then
				c.AssemblyLinearVelocity = (c.Position - corpse:GetPivot().Position + Vector3.new(0, 1, 0)) * 6 + Vector3.new(0, 20, 0)
			end
		end
		world("Dismember", corpse:GetPivot().Position)
	else
		local torso = corpse:FindFirstChild("Torso") or corpse:FindFirstChild("UpperTorso") or parts[1]
		for _, c in parts do
			if c ~= torso then
				local weld = Instance.new("WeldConstraint")
				weld.Part0, weld.Part1 = torso, c
				weld.Parent = c
			end
		end
	end
	CollectionService:AddTag(corpse, "Corpse")
	corpse.Parent = folder
	for _, c in parts do
		c:SetNetworkOwner(nil)
	end
	table.insert(corpses, corpse)
	-- settle, then freeze so bodies stop costing physics and become cover
	task.delay(4, function()
		if corpse.Parent then
			freezeCorpse(corpse)
		end
	end)
	Debris:AddItem(corpse, Config.CorpseLifetime)
	corpse.Destroying:Connect(function()
		local i = table.find(corpses, corpse)
		if i then
			table.remove(corpses, i)
		end
	end)
	while #corpses > Config.Gore.BodyCap do
		local oldest = table.remove(corpses, 1)
		if oldest and oldest.Parent then
			oldest:Destroy()
		end
	end
	world("Pool", corpse:GetPivot().Position, 1.5)
	return corpse
end

-- Call when any character dies. `violent` = killed by explosive or a heavy/flash hit.
function Gore.OnDied(model)
	if not restricted() then
		return
	end
	-- No body bursts apart any more (owner, 2026-11-13): a limb comes off only where a blow took it (server/
	-- Dismember), and the corpse keeps what the body had lost. A blast takes the limbs nearest to it first.
	if model:GetAttribute("LastHitType") == "Explosive" and not model:GetAttribute("Contact") then
		local Dismember = require(script.Parent.Dismember)
		local parts = { "ArmL", "ArmR", "LegL", "LegR" }
		for _ = 1, math.random(1, 2) do
			local part = table.remove(parts, math.random(#parts))
			Dismember.Sever(model, part, Vector3.new(math.random() - 0.5, 0, math.random() - 0.5))
		end
	end
	makeCorpse(model, false)
end

function Gore.Init()
	folder = Instance.new("Folder")
	folder.Name = "Gore"
	folder.Parent = workspace
	Combat.Resolved.Event:Connect(onResolved)
	Combat.Wounded = onWounded
	Players.PlayerAdded:Connect(function(player)
		player.CharacterAdded:Connect(function(char)
			local hum = char:WaitForChild("Humanoid", 10)
			if hum then
				hum.Died:Connect(function()
					Gore.OnDied(char)
				end)
			end
		end)
	end)
end

-- Rematerialization hook (called by Destruction.Reset)
function Gore.Clear()
	for _, corpse in table.clone(corpses) do
		corpse:Destroy()
	end
	-- the hour washes the blades
	for _, smear in CollectionService:GetTagged("WeaponBlood") do
		smear:Destroy()
	end
	world("ClearGore")
end

return Gore
