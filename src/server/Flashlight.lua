-- Flashlight (Endeavor; owner, 2026-12-22: "a flashlight, prefereably on f when in the inventory, and bindable when
-- mounted on a weapon"). One light at a time, on or off (profile data.Light.On):
--   * a gun whose model carries a light on its rail (parts named "Light_*" / "LightLens_*": the Whisper) lights from
--     there, along the bore, while it is in the hand;
--   * otherwise the Flashlight in the pack rides clipped to the chest and lights where the body faces.
-- The flashlight is worn off the grid (data.Clipped = "Flashlight", like a worn pack): a Flashlight that comes into
-- the pack clips itself on when none is worn; Remote "Light"("Unclip") puts it back in the pack (and keeps it there
-- until "Clip"). The train kit clips one on (Config.Tutorial.Clip).
-- Each light runs on its own cell (data.Light.Charge[Chest | weapon id], 0..1, Config.Light.Seconds when full); a
-- Light Cell used from the pack loads the one in use. Below Config.Light.Dim the beam fades, at 0 it goes out.
-- Stealth reads the attribute LightOn (server/Stealth: the lamp shows you; a beam across a guard sends him to look)
-- and `Flashlight.Beam(char)`. Remote "Light"(which?): toggle; "Chest" asks for the chest light whatever is in hand.
-- Remote "Setting"("LightKey", name): the key the light is bound to (kept through death: data.Settings).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared.Config)
local Items = require(Shared.Items)
local Sounds = require(Shared.Sounds)
local Net = require(script.Parent.Common.Net)
local PlayerData = require(script.Parent.Common.PlayerData)

local L = Config.Light
local lazy = require :: any -- Inventory and Gear require this module back: fetched when used
local Flashlight = {}

local CLICK = { Pitch = 1.8, Volume = 0.45 } -- the switch
local beams = {} -- [player] = { Source = "Chest" | weaponId, Light = SpotLight, Holder = Instance, Base = brightness }

local function stateOf(data)
	data.Light = data.Light or { On = false, Charge = {} }
	data.Light.Charge = data.Light.Charge or {}
	return data.Light
end

local function carried(data) return data.Clipped == L.Item end

local function chargeOf(light, source)
	local c = light.Charge[source]
	return if c == nil then 1 else c -- a light you have never used comes with a full cell
end

-- The light parts of a held gun, if its rail carries one.
local function gunLamp(held)
	if not held then return nil end
	local lens, body
	for _, p in held:GetDescendants() do
		if p:IsA("BasePart") then
			if p.Name:find("^LightLens") then
				lens = p
			elseif p.Name:find("^Light_") then
				body = p
			end
		end
	end
	return lens or body
end

-- Which light would shine now: the gun's, else the chest's, else none.
function Flashlight.Source(player, char)
	local data = PlayerData.Get(player)
	char = char or player.Character
	if not (data and char) then return nil end
	local held = char:FindFirstChild("HeldWeapon")
	local weapon = data.Equipped
	if weapon and weapon ~= "Fists" and held and held:GetAttribute("WeaponId") ~= nil and gunLamp(held) then return weapon, gunLamp(held) end
	if carried(data) then return "Chest", nil end
	return nil
end

-- A flashlight in the pack clips itself on when none is worn (unless it was taken off by hand).
function Flashlight.AutoClip(player)
	local data = PlayerData.Get(player)
	if not data or data.Clipped or data.NoClip or (data.Inventory[L.Item] or 0) <= 0 then return false end
	local Inventory = lazy(script.Parent.Inventory)
	if not Inventory.Remove(player, L.Item, 1) then return false end
	data.Clipped = L.Item
	Inventory.Push(player)
	return true
end

function Flashlight.Unclip(player)
	local data = PlayerData.Get(player)
	if not (data and data.Clipped) then return false end
	local Inventory = lazy(script.Parent.Inventory)
	local id = data.Clipped
	data.Clipped = nil
	data.NoClip = true
	Inventory.Add(player, id, 1) -- a full pack drops it at your feet
	Inventory.Push(player)
	Flashlight.Apply(player)
	return true
end

local function makeLight(parent, look, brightness, range, angle)
	local att = Instance.new("Attachment")
	att.Name = "FlashlightBeam"
	att.CFrame = look
	local light = Instance.new("SpotLight")
	light.Name = "Flashlight"
	light.Face = Enum.NormalId.Front
	light.Brightness = brightness
	light.Range = range
	light.Angle = angle
	light.Color = L.Color
	light.Shadows = true
	light.Enabled = true
	light.Parent = att
	local glow = Instance.new("PointLight") -- the lens itself, and a little spill round it
	glow.Name = "FlashlightSpill"
	glow.Brightness = 0.35
	glow.Range = 4
	glow.Color = L.Color
	glow.Shadows = false
	glow.Parent = att
	att.Parent = parent
	return att, light
end

-- The chest torch: a right-angle body on a clip, worn on the left of the chest (the right hand holds the weapon).
-- Drawn whenever the Flashlight is in the pack, lit or not.
local function drawTorch(char, carried)
	local old = char:FindFirstChild("ChestTorch")
	if not carried then
		if old then old:Destroy() end
		return nil
	end
	if old then return old end
	local torso = char:FindFirstChild("UpperTorso") or char:FindFirstChild("Torso") or char:FindFirstChild("HumanoidRootPart")
	if not torso then return nil end
	local t = torso.Size / 2
	local model = Instance.new("Model")
	model.Name = "ChestTorch"
	local base = torso.CFrame * CFrame.new(L.Chest.Offset.X * t.X * 2, L.Chest.Offset.Y * t.Y, -t.Z + L.Chest.Offset.Z)
	local function part(name, size, cf, color, material, shape)
		local p = Instance.new("Part")
		p.Name = name
		p.Size = size
		p.Color = color
		p.Material = material or Enum.Material.Metal
		if shape then p.Shape = shape end
		p.CanCollide, p.CanQuery, p.CanTouch, p.Massless = false, false, false, true
		p.CFrame = base * cf
		local weld = Instance.new("WeldConstraint")
		weld.Part0, weld.Part1 = torso, p
		weld.Parent = p
		p.Parent = model
		return p
	end
	local olive, dark = Color3.fromRGB(64, 68, 50), Color3.fromRGB(28, 29, 30)
	part("Clip", Vector3.new(0.26, 0.5, 0.04), CFrame.new(0, 0, 0.02), dark)
	part(
		"Body",
		Vector3.new(0.62, 0.26, 0.26),
		CFrame.new(0, -0.08, -0.15) * CFrame.Angles(0, 0, math.rad(90)),
		olive,
		Enum.Material.Metal,
		Enum.PartType.Cylinder
	)
	part("Head", Vector3.new(0.3, 0.3, 0.22), CFrame.new(0, 0.26, -0.24), olive)
	part(
		"Bezel",
		Vector3.new(0.06, 0.26, 0.26),
		CFrame.new(0, 0.26, -0.37) * CFrame.Angles(0, math.rad(90), 0),
		dark,
		Enum.Material.Metal,
		Enum.PartType.Cylinder
	)
	local lens = part(
		"Lens",
		Vector3.new(0.02, 0.2, 0.2),
		CFrame.new(0, 0.26, -0.405) * CFrame.Angles(0, math.rad(90), 0),
		Color3.fromRGB(200, 196, 170),
		Enum.Material.Glass,
		Enum.PartType.Cylinder
	)
	lens.Transparency = 0.2
	part("Switch", Vector3.new(0.08, 0.1, 0.08), CFrame.new(0.15, 0.02, -0.15), dark)
	model.PrimaryPart = lens
	model.Parent = char
	return model
end

local function clear(player)
	local b = beams[player]
	if b then
		if b.Holder and b.Holder.Parent then b.Holder:Destroy() end
		beams[player] = nil
	end
	local char = player.Character
	if char then
		char:SetAttribute("LightOn", nil)
		char:SetAttribute("LightSource", nil)
	end
end

-- Put the beam where it belongs now (called on every change and from the tick).
function Flashlight.Apply(player)
	local data = PlayerData.Get(player)
	local char = player.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if not (data and char and hum) then
		clear(player)
		return
	end
	local light = stateOf(data)
	local torch = drawTorch(char, carried(data))
	local source, lamp = Flashlight.Source(player, char)
	local on = light.On and source ~= nil and hum.Health > 0 and chargeOf(light, source) > 0
	local b = beams[player]
	if not on then
		clear(player)
		return
	end
	local holder = if source == "Chest" then (torch and torch.PrimaryPart) else lamp
	if b and b.Source == source and b.Holder and b.Holder.Parent == holder and holder and holder.Parent then
		return -- already shining from there
	end
	clear(player)
	if not holder then return end
	local att, spot
	if source == "Chest" then
		-- the lens faces the front of the chest, tipped down a little so it lights the floor ahead
		local look = CFrame.Angles(math.rad(-L.Chest.Tilt), 0, 0)
		local torso = char:FindFirstChild("UpperTorso") or char:FindFirstChild("Torso") or char:FindFirstChild("HumanoidRootPart")
		local rel = holder.CFrame:ToObjectSpace(torso.CFrame * look)
		att, spot = makeLight(holder, rel - rel.Position + Vector3.new(0, 0, -0.03), L.Chest.Brightness, L.Chest.Range, L.Chest.Angle)
	else
		-- along the bore: the gun's frame in the first part's space is Grip.C1^-1 (turned for a pistol authored
		-- barrel +Y, like client/GunFeel), its barrel +Z
		local held = char:FindFirstChild("HeldWeapon")
		local primary = held and held.PrimaryPart
		local grip = primary and primary:FindFirstChild("Grip")
		local barrel = Vector3.new(0, 0, -1)
		if grip and grip:IsA("Weld") then
			local c1 = held:GetAttribute("GripC1") or grip.C1 or CFrame.new()
			local turn = if held:GetAttribute("BarrelY")
				then CFrame.fromMatrix(Vector3.zero, Vector3.new(-1, 0, 0), Vector3.new(0, 0, 1), Vector3.new(0, 1, 0))
				else CFrame.new()
			local frame = c1:Inverse() * turn -- in the primary part's space
			local q = CFrame.new()
			if holder ~= primary then
				for _, w in holder:GetChildren() do
					if w:IsA("Weld") and w.Part0 == primary then
						q = w.C0 or CFrame.new()
						break
					end
				end
			end
			barrel = q:VectorToObjectSpace(frame.ZVector) -- in the lamp's own space
		end
		att, spot = makeLight(holder, CFrame.lookAt(Vector3.zero, barrel), L.Gun.Brightness, L.Gun.Range, L.Gun.Angle)
	end
	beams[player] = { Source = source, Light = spot, Holder = att, Base = spot.Brightness }
	char:SetAttribute("LightOn", true)
	char:SetAttribute("LightSource", if source == "Chest" then "Chest" else "Gun")
	Flashlight.Shade(player)
end

-- The cell's state shows in the beam: full, then fading under Dim, then out.
function Flashlight.Shade(player)
	local b = beams[player]
	local data = PlayerData.Get(player)
	local char = player.Character
	if not (b and data) then return end
	local charge = chargeOf(stateOf(data), b.Source)
	local share = if charge >= L.Dim then 1 else L.DimFloor + (1 - L.DimFloor) * charge / L.Dim
	b.Light.Brightness = b.Base * share
	b.Light.Range = (if b.Source == "Chest" then L.Chest.Range else L.Gun.Range) * (0.6 + 0.4 * share)
	if char then char:SetAttribute("LightCharge", math.floor(charge * 100 + 0.5) / 100) end
end

-- The beam on a body, for server/Stealth.
function Flashlight.Beam(char)
	local player = char and Players:GetPlayerFromCharacter(char)
	local b = player and beams[player]
	return b and b.Light and b.Light.Parent and b.Light or nil
end

function Flashlight.Toggle(player, which)
	local data = PlayerData.Get(player)
	local char = player.Character
	if not (data and char) or char:GetAttribute("Cutscene") then return false end
	if which == "Unclip" then
		return Flashlight.Unclip(player)
	elseif which == "Clip" then
		data.NoClip = nil
		return Flashlight.AutoClip(player)
	end
	local light = stateOf(data)
	local source = Flashlight.Source(player, char)
	if which == "Chest" and carried(data) then source = "Chest" end
	if not light.On then
		if not source then return false end
		if chargeOf(light, source) <= 0 then
			Sounds.Play("DryClick", char:FindFirstChild("UpperTorso") or char.PrimaryPart, CLICK) -- a dead cell: the switch clicks, nothing more
			return false
		end
	end
	light.On = not light.On
	Sounds.Play("DryClick", char:FindFirstChild("UpperTorso") or char.PrimaryPart, CLICK)
	Flashlight.Apply(player)
	return light.On
end

-- A Light Cell from the pack: loads the light in use (the gun's if it carries one, else the chest's). Returns true
-- if it was used.
function Flashlight.Recharge(player)
	local data = PlayerData.Get(player)
	if not data then return false end
	local source = Flashlight.Source(player)
	if not source then return false end
	local light = stateOf(data)
	if chargeOf(light, source) >= 0.98 then return false end
	light.Charge[source] = 1
	Flashlight.Apply(player)
	Flashlight.Shade(player)
	return true
end

function Flashlight.SetKey(player, name, value)
	if name ~= "LightKey" then return end
	local allowed = false
	for _, k in L.Keys do
		if k == value then allowed = true end
	end
	local data = PlayerData.Get(player)
	if not (allowed and data) then return end
	data.Settings = data.Settings or {}
	data.Settings.LightKey = value
	player:SetAttribute("LightKey", value)
	lazy(script.Parent.Gear).Push(player) -- the loadout panel redraws its row
end

function Flashlight.Drain(dt)
	for player, b in beams do
		local data = PlayerData.Get(player)
		if not (data and b.Light.Parent) then
			beams[player] = nil
			continue
		end
		local light = stateOf(data)
		local charge = math.max(0, chargeOf(light, b.Source) - dt / L.Seconds)
		light.Charge[b.Source] = charge
		if charge <= 0 then
			light.On = false
			Flashlight.Apply(player)
		else
			Flashlight.Shade(player)
		end
	end
end

local function watch(player)
	local function ready()
		local data = PlayerData.Get(player)
		if data and data.Settings and data.Settings.LightKey then player:SetAttribute("LightKey", data.Settings.LightKey) end
	end
	task.delay(2, ready)
	player.CharacterAdded:Connect(function()
		beams[player] = nil
		task.delay(1, function() Flashlight.Apply(player) end)
	end)
end

function Flashlight.Init()
	Net.On("Light", { rate = 4, burst = 4, args = { "string?" } }, Flashlight.Toggle)
	Net.On("Setting", { rate = 2, burst = 4, args = { "string", "string" } }, Flashlight.SetKey)
	for _, p in Players:GetPlayers() do
		watch(p)
	end
	Players.PlayerAdded:Connect(watch)
	Players.PlayerRemoving:Connect(function(p) beams[p] = nil end)
	local acc = 0
	RunService.Heartbeat:Connect(function(dt)
		acc += dt
		if acc < L.Tick then return end
		local step = acc
		acc = 0
		Flashlight.Drain(step)
		-- weapons drawn and put away, the flashlight dropped or picked up, a gun model that finished loading
		for _, player in Players:GetPlayers() do
			local data = PlayerData.Get(player)
			if data and player.Character then
				if (data.Inventory[L.Item] or 0) > 0 and not data.Clipped and not data.NoClip then Flashlight.AutoClip(player) end
				if (data.Light and data.Light.On) or player.Character:FindFirstChild("ChestTorch") or data.Clipped then Flashlight.Apply(player) end
			end
		end
	end)
	assert(Items.Defs[L.Item] and Items.Defs[L.Cell], "flashlight items missing")
end

return Flashlight
