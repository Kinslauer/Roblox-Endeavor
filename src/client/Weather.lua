-- The ruined city's weather at street level (2026-12-25, Andy's cards; tuning Config.Weather). Client only: nothing
-- here changes the world for anyone else or for the server's checks.
--  * Wet streets: while the hour rains (and always on the lift street) the built-in ground and wall materials point
--    at their wet twins (MaterialService:SetBaseMaterialOverride -> "Wet_<x>", tools/textures/scans.py WET): darker,
--    glossier. The streets soak over Wet.Rise seconds and dry over Wet.Dry after it stops.
--  * Puddles: flat pools on open ground round the camera, the same ones in the same places each time you come back
--    (a roll per ground cell); client/Impacts rings them in the rain (`Impacts.Puddles`).
--  * Neon on the wet ground: Roblox has no real reflections, so every lit sign, window and lamp near the camera
--    throws a soft streak where its mirror image would meet the ground: the line from the camera to the light's
--    image under the ground plane crosses the ground there. Stronger on a puddle, broken up by the rain.
--  * Ground mist: banks of slow, low smoke on open ground, thick in fog hours and at night, green over the sludge.
--  * Litter: paper and soot carried on the hour's wind (workspace.GlobalWind, server/Sky).
local CollectionService = game:GetService("CollectionService")
local MaterialService = game:GetService("MaterialService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("Config"))
local Assets = require(Shared:WaitForChild("Assets"))
local Megacity = require(Shared:WaitForChild("Megacity"))

local Weather = {}
local W = Config.Weather
local player = Players.LocalPlayer

local air -- client/Air (Current, RainOn)
local impacts -- client/Impacts (Puddles list)
local wetness = 0 -- 0 dry .. 1 soaked
local swapped = false
local dryNames = {} -- built-in material name -> the variant it used before the rain
local folder

local function fx()
	if not folder or not folder.Parent then
		folder = Instance.new("Folder")
		folder.Name = "WeatherFx"
		folder.Parent = workspace
	end
	return folder
end

local function image(name)
	local id = Assets.Weather and Assets.Weather[name]
	return if id and id ~= 0 then "rbxassetid://" .. id else ""
end

-- ===== where we are =====
local function airName() return air and air.Current and air.Current() or nil end

local function raining()
	local name = airName()
	if not name or W.Wet.DryAirs[name] then return false end
	return workspace:GetAttribute("Weather") == "Rain" or name == "Street"
end

local function open(name) return name ~= nil and not W.Wet.DryAirs[name] end

-- ===== wet materials =====
local function setWet(on)
	if on == swapped then return end
	swapped = on
	for base, wetName in W.Wet.Materials do
		local mat = (Enum.Material :: any)[base]
		if not mat then continue end
		pcall(function()
			if on then
				if dryNames[base] == nil then dryNames[base] = MaterialService:GetBaseMaterialOverride(mat) end
				MaterialService:SetBaseMaterialOverride(mat, wetName)
			elseif dryNames[base] ~= nil then
				MaterialService:SetBaseMaterialOverride(mat, dryNames[base])
			end
		end)
	end
end
Weather.SetWet = setWet

-- ===== ground under a point =====
local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Exclude
params.IgnoreWater = true

local function filter()
	local list = { fx(), workspace.CurrentCamera }
	if player.Character then table.insert(list, player.Character) end
	for _, p in Players:GetPlayers() do
		if p.Character then table.insert(list, p.Character) end
	end
	params.FilterDescendantsInstances = list
end

local WET_MATERIALS = {}
for base in W.Wet.Materials do
	local mat = (Enum.Material :: any)[base]
	if mat then WET_MATERIALS[mat] = true end
end

local function inBody(inst)
	local model = inst:FindFirstAncestorOfClass("Model")
	return model ~= nil and (model:FindFirstChildOfClass("Humanoid") ~= nil or CollectionService:HasTag(model, "NPC"))
end

-- Open ground straight down from `from`: hit or nil. `sky` also asks for nothing overhead (no puddle under a roof).
local function groundAt(from, depth, sky)
	local hit = workspace:Raycast(from, Vector3.new(0, -depth, 0), params)
	if not hit or hit.Normal.Y < 0.96 then return nil end
	local inst = hit.Instance
	if inst:IsA("BasePart") and (not inst.CanCollide or inBody(inst)) then return nil end
	if not WET_MATERIALS[hit.Material] then return nil end
	if sky and workspace:Raycast(hit.Position + Vector3.new(0, 0.5, 0), Vector3.new(0, 220, 0), params) then return nil end
	return hit
end

local function cellRandom(ix, iz, salt) return Random.new(bit32.bxor(ix * 73856093, iz * 19349663, salt)) end

-- ===== puddles =====
local P = W.Puddles
local puddles = {} -- key -> { Model, Parts, Center, Radius }
Weather.Puddles = puddles
local puddleParts = {} -- flat list for client/Impacts

local function makePuddle(hit, r)
	local model = Instance.new("Model")
	model.Name = "Puddle"
	local parts = {}
	local lobes = r:NextInteger(1, 3)
	local base = r:NextNumber(P.Size[1], P.Size[2])
	local maxR = 0
	for k = 1, lobes do
		local d = if k == 1 then base else base * r:NextNumber(0.45, 0.8)
		local off = if k == 1 then Vector3.zero else Vector3.new(r:NextNumber(-0.5, 0.5) * base, 0, r:NextNumber(-0.5, 0.5) * base)
		local p = Instance.new("Part")
		p.Name = "PuddleLobe"
		p.Shape = Enum.PartType.Cylinder
		p.Anchored, p.CanCollide, p.CanTouch, p.CastShadow = true, false, false, false
		p.CanQuery = false
		p.Material = Enum.Material.SmoothPlastic
		p.Color = P.Color
		p.Reflectance = P.Reflectance
		p.Transparency = 1
		p.Size = Vector3.new(0.04, d, d)
		p.CFrame = CFrame.new(hit.Position + off + Vector3.new(0, 0.02 + k * 0.004, 0)) * CFrame.Angles(0, 0, math.pi / 2)
		p:SetAttribute("Puddle", true)
		p:SetAttribute("GlowFull", true)
		p.Parent = model
		table.insert(parts, p)
		maxR = math.max(maxR, off.Magnitude + d / 2)
	end
	model.Parent = fx()
	return { Model = model, Parts = parts, Center = hit.Position, Radius = maxR }
end

local function rebuildPuddleList()
	table.clear(puddleParts)
	for _, e in puddles do
		for _, p in e.Parts do
			table.insert(puddleParts, p)
		end
	end
	if impacts then impacts.Puddles = puddleParts end
end

local function placePuddles(here)
	filter()
	local keep = {}
	local count = 0
	local c = P.Cell
	local reach = math.ceil(P.Radius / c)
	local cx, cz = math.floor(here.X / c), math.floor(here.Z / c)
	for ix = cx - reach, cx + reach do
		for iz = cz - reach, cz + reach do
			local key = ix .. ":" .. iz
			local mx, mz = (ix + 0.5) * c, (iz + 0.5) * c
			if (Vector3.new(mx - here.X, 0, mz - here.Z)).Magnitude > P.Radius then continue end
			if puddles[key] then
				keep[key] = true
				count += 1
				continue
			end
			local r = cellRandom(ix, iz, 911)
			if r:NextNumber() > P.Share or count >= P.Max then continue end
			local x, z = (ix + r:NextNumber()) * c, (iz + r:NextNumber()) * c
			local hit = groundAt(Vector3.new(x, here.Y + 40, z), 90, true)
			if hit then
				puddles[key] = makePuddle(hit, r)
				keep[key] = true
				count += 1
			end
		end
	end
	for key, e in puddles do
		if not keep[key] then
			e.Model:Destroy()
			puddles[key] = nil
		end
	end
	rebuildPuddleList()
end

local function clearPuddles()
	for key, e in puddles do
		e.Model:Destroy()
		puddles[key] = nil
	end
	rebuildPuddleList()
end

local function shadePuddles()
	local t = 1 - (1 - P.Transparency) * math.clamp(wetness * 1.4 - 0.2, 0, 1)
	for _, e in puddles do
		for _, p in e.Parts do
			if math.abs(p.Transparency - t) > 0.01 then p.Transparency = t end
		end
	end
end

local function onPuddle(point)
	for _, e in puddles do
		local d = Vector3.new(point.X - e.Center.X, 0, point.Z - e.Center.Z).Magnitude
		if d < e.Radius * 0.8 and math.abs(point.Y - e.Center.Y) < 0.6 then return true end
	end
	return false
end

-- ===== lights for the streaks =====
local S = W.Streaks
local CELL = 64
local grid = {} -- "ix:iz" -> { part = true }
local known = setmetatable({}, { __mode = "k" }) -- part -> true once filed
local groundY = setmetatable({}, { __mode = "k" }) -- part -> ground height under it (false = none)
local indexed = false

local function lightOf(part)
	for _, c in part:GetChildren() do
		if c:IsA("Light") then return c end
	end
	return nil
end

local function isSource(part)
	if not part:IsA("BasePart") then return false end
	if part.Material == Enum.Material.Neon then return part.Size.Magnitude > 0.6 end
	return lightOf(part) ~= nil
end

local function file(part)
	if known[part] or not isSource(part) or inBody(part) then return end
	if part:IsDescendantOf(fx()) or (workspace.CurrentCamera and part:IsDescendantOf(workspace.CurrentCamera)) then return end
	known[part] = true
	local key = math.floor(part.Position.X / CELL) .. ":" .. math.floor(part.Position.Z / CELL)
	local bucket = grid[key]
	if not bucket then
		bucket = {}
		grid[key] = bucket
	end
	bucket[part] = true
end
Weather.File = file

local function index()
	if indexed then return end
	indexed = true
	task.spawn(function()
		local n = 0
		for _, d in workspace:GetDescendants() do
			if d:IsA("BasePart") then file(d) end
			n += 1
			if n % S.Scan == 0 then task.wait() end
		end
	end)
	workspace.DescendantAdded:Connect(function(d)
		if d:IsA("BasePart") then
			file(d)
		elseif d:IsA("Light") and d.Parent and d.Parent:IsA("BasePart") then
			file(d.Parent)
		end
	end)
end

-- The colour a light throws: its Light's colour, else the part's own (brought up to full: Glow halves neon).
local function lightColor(part)
	local light = lightOf(part)
	if light and not light.Enabled then return nil end
	if part.Transparency > 0.9 and not light then return nil end
	if part.Material ~= Enum.Material.Neon and not light then return nil end
	local c = if light then light.Color else part.Color
	local m = math.max(c.R, c.G, c.B)
	if m < 0.08 then return nil end
	return Color3.new(c.R / m, c.G / m, c.B / m)
end

local function groundUnder(part)
	local y = groundY[part]
	if y == nil then
		local hit = workspace:Raycast(part.Position, Vector3.new(0, -90, 0), params)
		y = if hit and hit.Normal.Y > 0.8 then hit.Position.Y else false
		groundY[part] = y
	end
	return y
end

local streaks = {} -- pool of { Part, Gui, Image }
local function streak(i)
	local s = streaks[i]
	if s and s.Part.Parent then return s end
	local p = Instance.new("Part")
	p.Name = "WetStreak"
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Transparency = 1
	p.Size = Vector3.new(1, 0.05, 4)
	p:SetAttribute("GlowFull", true)
	local gui = Instance.new("SurfaceGui")
	gui.Face = Enum.NormalId.Top
	gui.LightInfluence = 0
	gui.Brightness = S.Brightness
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 16
	gui.AlwaysOnTop = false
	gui.Parent = p
	local img = Instance.new("ImageLabel")
	img.BackgroundTransparency = 1
	img.Size = UDim2.fromScale(1, 1)
	img.Image = image("Streak")
	img.ImageTransparency = 1
	img.Parent = gui
	p.Parent = fx()
	s = { Part = p, Gui = gui, Image = img }
	streaks[i] = s
	return s
end

local function hideStreaks(from)
	for i = from, #streaks do
		local s = streaks[i]
		if s.Image.ImageTransparency < 1 then s.Image.ImageTransparency = 1 end
	end
end

-- One streak per light near the camera. Returns how many were drawn (tests).
function Weather.Streaks(cam)
	if wetness < 0.05 then
		hideStreaks(1)
		return 0
	end
	local C = cam.CFrame.Position
	local found = {}
	local cx, cz = math.floor(C.X / CELL), math.floor(C.Z / CELL)
	local reach = math.ceil(S.Range / CELL)
	for ix = cx - reach, cx + reach do
		for iz = cz - reach, cz + reach do
			local bucket = grid[ix .. ":" .. iz]
			if not bucket then continue end
			for part in bucket do
				if not part.Parent then
					bucket[part] = nil
					continue
				end
				local d = (part.Position - C).Magnitude
				if d <= S.Range then table.insert(found, { part, d }) end
			end
		end
	end
	table.sort(found, function(a, b) return a[2] < b[2] end)
	filter()
	local used = 0
	for _, f in found do
		if used >= S.Max then break end
		local part = f[1]
		local color = lightColor(part)
		local g = color and groundUnder(part)
		if not g then continue end
		local L = part.Position
		if L.Y - g < S.MinHeight or C.Y <= g + 0.3 then continue end
		-- the light's image under the ground plane, and where the eye's line to it crosses the ground
		local M = Vector3.new(L.X, 2 * g - L.Y, L.Z)
		local t = (C.Y - g) / (C.Y - M.Y)
		local at = C + (M - C) * t
		local flat = Vector3.new(at.X - C.X, 0, at.Z - C.Z)
		local dist = flat.Magnitude
		if dist > S.Reach or dist < 1 then continue end
		local hit = workspace:Raycast(Vector3.new(at.X, g + 2, at.Z), Vector3.new(0, -4, 0), params)
		if not hit or hit.Normal.Y < 0.9 or math.abs(hit.Position.Y - g) > 0.7 then continue end
		local puddle = onPuddle(hit.Position)
		if not puddle and not WET_MATERIALS[hit.Material] then continue end
		-- nothing between the ground there and the light
		local up = workspace:Raycast(hit.Position + Vector3.new(0, 0.2, 0), L - hit.Position, params)
		if up and up.Instance ~= part and not up.Instance:IsDescendantOf(part.Parent :: Instance) then continue end
		used += 1
		local s = streak(used)
		local dir = flat.Unit
		local height = L.Y - g
		local length = math.clamp(S.Length[1] + dist * 0.1 + height * 0.35, S.Length[1], S.Length[2])
		local width = math.clamp(math.max(part.Size.X, part.Size.Z) * 0.35 + 0.6, S.Width[1], S.Width[2])
		local center = hit.Position + dir * length * 0.3 + Vector3.new(0, 0.035, 0)
		s.Part.Size = Vector3.new(width, 0.05, length)
		s.Part.CFrame = CFrame.lookAt(center, center + dir)
		s.Image.ImageColor3 = color
		local base = if puddle then S.Puddle else S.Road
		local fade = math.clamp((S.Reach - dist) / 30, 0, 1) * math.clamp(wetness, 0, 1)
		local jitter = if raining() then (math.random() - 0.5) * 2 * S.Jitter else 0
		s.Image.ImageTransparency = math.clamp(1 - (1 - base) * fade + jitter, 0, 1)
	end
	hideStreaks(used + 1)
	return used
end

-- ===== ground mist =====
local M = W.Mist
local banks = {} -- key -> part

local function mistRate(name)
	local weather = workspace:GetAttribute("Weather")
	local rate = M.Rate[weather] or M.Rate.Clear
	local time = workspace:GetAttribute("TimeOfDay")
	if time ~= "Day" then
		rate *= M.Dark
	end
	if name == "Street" then rate = M.Rate.Rain * M.Dark end
	return rate
end

local function makeBank(hit, r)
	local p = Instance.new("Part")
	p.Name = "MistBank"
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Transparency = 1
	p.Size = Vector3.new(M.Cell * 0.8, 1, M.Cell * 0.8)
	p.CFrame = CFrame.new(hit.Position + Vector3.new(0, 1, 0))
	local sludge = Megacity.InSludge(hit.Position + Vector3.new(0, 2, 0))
	local e = Instance.new("ParticleEmitter")
	e.Name = "Mist"
	e.Texture = "rbxasset://textures/particles/smoke_main.dds"
	e.Color = ColorSequence.new(if sludge then M.SludgeColor else M.Color)
	local sz = r:NextNumber(M.Size[1], M.Size[2])
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, sz * 0.5), NumberSequenceKeypoint.new(1, sz) })
	e.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.3, M.Transparency),
		NumberSequenceKeypoint.new(0.7, M.Transparency),
		NumberSequenceKeypoint.new(1, 1),
	})
	e.Lifetime = NumberRange.new(M.Lifetime[1], M.Lifetime[2])
	e.Speed = NumberRange.new(0.3, 1.2)
	e.SpreadAngle = Vector2.new(70, 70)
	e.EmissionDirection = Enum.NormalId.Top
	e.Acceleration = Vector3.new(0, -0.06, 0)
	e.Drag = 0.4
	e.WindAffectsDrag = true
	e.RotSpeed = NumberRange.new(-6, 6)
	e.Rotation = NumberRange.new(0, 360)
	e.LightEmission = 0
	e.LightInfluence = 1
	e.Rate = 0
	e:SetAttribute("Sludge", sludge)
	e.Parent = p
	p.Parent = fx()
	return p
end

local function placeMist(here, name)
	local keep = {}
	local c = M.Cell
	local reach = math.ceil(M.Radius / c)
	local cx, cz = math.floor(here.X / c), math.floor(here.Z / c)
	local count = 0
	local rate = if open(name) then mistRate(name) else 0
	for ix = cx - reach, cx + reach do
		for iz = cz - reach, cz + reach do
			local key = ix .. ":" .. iz
			if (Vector3.new((ix + 0.5) * c - here.X, 0, (iz + 0.5) * c - here.Z)).Magnitude > M.Radius then continue end
			if not banks[key] then
				local r = cellRandom(ix, iz, 4271)
				if r:NextNumber() > M.Share or count >= M.Max then continue end
				local hit = groundAt(Vector3.new((ix + r:NextNumber()) * c, here.Y + 40, (iz + r:NextNumber()) * c), 90, false)
				if not hit then continue end
				banks[key] = makeBank(hit, r)
			end
			keep[key] = true
			count += 1
			local e = banks[key]:FindFirstChild("Mist")
			if e then e.Rate = rate * (if e:GetAttribute("Sludge") then M.Sludge else 1) end
		end
	end
	for key, p in banks do
		if not keep[key] then
			p:Destroy()
			banks[key] = nil
		end
	end
	return count
end

-- ===== litter on the wind =====
local L = W.Litter
local litterPart, paper, soot

local function ensureLitter()
	if litterPart and litterPart.Parent then return end
	litterPart = Instance.new("Part")
	litterPart.Name = "Litter"
	litterPart.Anchored, litterPart.CanCollide, litterPart.CanQuery, litterPart.CanTouch = true, false, false, false
	litterPart.Transparency = 1
	litterPart.Size = Vector3.new(90, 1, 90)
	paper = Instance.new("ParticleEmitter")
	paper.Name = "Paper"
	paper.Texture = image("Litter")
	paper.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid2x2
	paper.FlipbookMode = Enum.ParticleFlipbookMode.Random
	paper.Size = NumberSequence.new(L.Size[1], L.Size[2])
	paper.Lifetime = NumberRange.new(5, 9)
	paper.Speed = NumberRange.new(1, 4)
	paper.SpreadAngle = Vector2.new(50, 50)
	paper.EmissionDirection = Enum.NormalId.Top
	paper.Acceleration = Vector3.new(0, -2, 0)
	paper.Drag = 1.2
	paper.WindAffectsDrag = true
	paper.RotSpeed = NumberRange.new(-220, 220)
	paper.Rotation = NumberRange.new(0, 360)
	paper.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.1, 0),
		NumberSequenceKeypoint.new(0.9, 0),
		NumberSequenceKeypoint.new(1, 1),
	})
	paper.LightInfluence = 1
	paper.Rate = 0
	paper.Parent = litterPart
	soot = Instance.new("ParticleEmitter")
	soot.Name = "Soot"
	soot.Color = ColorSequence.new(Color3.fromRGB(40, 38, 36))
	soot.Size = NumberSequence.new(0.08, 0.16)
	soot.Lifetime = NumberRange.new(4, 7)
	soot.Speed = NumberRange.new(0.5, 3)
	soot.SpreadAngle = Vector2.new(180, 180)
	soot.Acceleration = Vector3.new(0, -0.8, 0)
	soot.Drag = 0.8
	soot.WindAffectsDrag = true
	soot.RotSpeed = NumberRange.new(-120, 120)
	soot.LightInfluence = 1
	soot.Rate = 0
	soot.Parent = litterPart
	litterPart.Parent = fx()
end

local function setLitter(name, here)
	ensureLitter()
	local on = open(name) and name ~= "Street"
	local wet = raining()
	paper.Rate = if on then (if wet then L.RainRate else L.Rate) else 0
	soot.Rate = if on and not wet then L.Soot else 0
	local hit = workspace:Raycast(here + Vector3.new(0, 4, 0), Vector3.new(0, -40, 0), params)
	litterPart.CFrame = CFrame.new(if hit then hit.Position + Vector3.new(0, 0.6, 0) else here - Vector3.new(0, 4, 0))
end

-- ===== the loop =====
local function where()
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	if root then return root.Position end
	local cam = workspace.CurrentCamera
	return if cam then cam.CFrame.Position else Vector3.zero
end

-- One slow step (tests call it with dt): soak or dry, swap the materials, place puddles, mist and litter.
function Weather.Step(dt)
	local name = airName()
	local rain = raining()
	if rain then
		wetness = math.min(1, wetness + dt / W.Wet.Rise)
	else
		wetness = math.max(0, wetness - dt / W.Wet.Dry)
	end
	if not open(name) then wetness = 0 end
	setWet(wetness >= 0.5)
	local here = where()
	if wetness > 0 then
		placePuddles(here)
		shadePuddles()
		index()
	elseif next(puddles) then
		clearPuddles()
	end
	placeMist(here, name)
	setLitter(name, here)
end

function Weather.Wetness() return wetness end
function Weather.SetWetness(v) wetness = v end -- tests
function Weather.Banks() return banks end
function Weather.Litter() return paper, soot end

local started = false
local warned = false
local function guard(ok, err)
	if not ok and not warned then
		warned = true
		warn("[Weather] " .. tostring(err))
	end
end

function Weather.Start(airModule, impactsModule)
	if started or not (W and W.Enabled) then return end
	started = true
	air, impacts = airModule, impactsModule
	local slow, fast = 0, 0
	RunService.Heartbeat:Connect(function(dt)
		slow += dt
		fast += dt
		if slow >= P.Every then
			guard(pcall(Weather.Step, slow))
			slow = 0
		end
		if fast >= S.Every then
			fast = 0
			local cam = workspace.CurrentCamera
			if cam then guard(pcall(Weather.Streaks, cam)) end
		end
	end)
end

return Weather
