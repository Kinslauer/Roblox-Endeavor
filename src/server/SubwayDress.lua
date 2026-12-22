-- The station's look (2026-12-22; Andy, of a clip of the station: "i need better enviornments"; his cards: "The train
-- station level", "Dark, with lit pools", "Old transit, worn and wet"). server/Subway.lua builds the level's walls,
-- floors and collision from blocks; this dresses them: tiled walls under plaster, tiled pillars, a tiled hall floor,
-- grime runs, ceiling beams, services on the walls, puddles that drip, track and a third rail on insulators, benches,
-- bins, notice boards, posters, a ticket booth and gates, lamp housings, and light that falls in pools.
-- Models: tools/models/station_kit.py -> Assets.Station (plus Assets.Clutter posters / graffiti / trash and the
-- vending machine prop). Everything here is cosmetic and is neither cover nor a ray blocker (CanQuery false), except
-- benches, bins and vending machines (they collide) and the puddles (rounds splash in them: attribute Puddle).
-- Coordinates are Subway's local ones: +X east, +Z north, y 0 = the arrival platform.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Assets = require(Shared.Assets)
local ModelAssets = require(script.Parent.Common.ModelAssets)

local SubwayDress = {}

local TILE = Color3.fromRGB(168, 172, 150) -- old glazed tile, gone grey-green
local BAND = Color3.fromRGB(38, 74, 60) -- the line's colour band
local PLASTER = Color3.fromRGB(96, 92, 84)
local SKIRT = Color3.fromRGB(30, 30, 32)
local FLOOR = Color3.fromRGB(74, 72, 66)
local WATER = Color3.fromRGB(12, 14, 16)
local AMBER = Color3.fromRGB(255, 150, 60)

-- Lamp light (Subway's lamp() makes a PointLight; here it becomes a pool under the lamp plus a little spill).
SubwayDress.Pool = { Angle = 130, RangeMult = 0.9, BrightMult = 1.35, SpillRange = 0.75, SpillBright = 0.45 }

-- Starts loading every station model at once (the first station otherwise waits for each in turn).
function SubwayDress.Preload()
	local ids = {}
	for _, id in Assets.Station or {} do
		table.insert(ids, id)
	end
	for _, name in { "Posters_1", "Posters_2", "Posters_3", "Graffiti_1", "Graffiti_2", "Trash_1", "Trash_2", "MeterBox" } do
		table.insert(ids, Assets.Clutter[name])
	end
	for _, id in (Assets.Props.VendingMachine or {}) do
		table.insert(ids, id)
	end
	for _, id in ids do
		task.spawn(ModelAssets.Template, id)
	end
end

function SubwayDress.Dress(level)
	local model, origin = level.Model, level.Origin
	local folder = Instance.new("Folder")
	folder.Name = "Dressing"
	folder.Parent = model
	local rng = Random.new(9)
	local function at(x, y, z) return origin + Vector3.new(x, y, z) end
	local function quiet(inst, solid)
		for _, p in inst:GetDescendants() do
			if p:IsA("BasePart") then
				p.CanCollide, p.CanQuery, p.CanTouch = solid == true, solid == true, false
			end
		end
		if inst:IsA("BasePart") then
			inst.CanCollide, inst.CanQuery, inst.CanTouch = solid == true, solid == true, false
		end
		return inst
	end
	local function slab(name, cf, size, material, color, transparency)
		local p = Instance.new("Part")
		p.Name = name
		p.Anchored = true
		p.Size = size
		p.CFrame = cf
		p.Material, p.Color = material, color
		p.Transparency = transparency or 0
		p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		p.CastShadow = false
		p.Parent = folder
		return quiet(p)
	end
	-- a station model: bottom centre at (x, y, z); `facing` = where its front looks (a wall piece's normal); `wall`
	-- puts its back on the wall it faces away from; `yaw` turns a ground piece instead
	local function put(id, x, y, z, facing, opts)
		opts = opts or {}
		if not id or id == 0 then return nil end
		local p = at(x, y, z)
		local cf = if facing then CFrame.lookAt(p, p + facing) else CFrame.new(p) * CFrame.Angles(0, opts.yaw or 0, 0)
		local m, size = ModelAssets.Spawn(id, cf, opts.name or "Dress", folder)
		if not m then return nil end
		if opts.wall and facing then m:PivotTo(cf + facing * (size.Z / 2 + 0.03)) end
		quiet(m, opts.solid)
		return m, size
	end
	local S = Assets.Station or {}

	-- ===== walls: glazed tile to the band, plaster above, a dark skirting =====
	-- a, b = the wall face's ends (x, z); n = into the room; y0..y1 = floor to ceiling
	local function tileWall(a, b, n, y0, y1)
		local mid = { X = (a[1] + b[1]) / 2, Y = (a[2] + b[2]) / 2 }
		local len = math.sqrt((b[1] - a[1]) ^ 2 + (b[2] - a[2]) ^ 2)
		local function band(name, h0, h1, material, color, off)
			local c = at(mid.X, (h0 + h1) / 2, mid.Y) + Vector3.new(n.X, 0, n.Z) * off
			slab(name, CFrame.lookAt(c, c + Vector3.new(n.X, 0, n.Z)), Vector3.new(len, h1 - h0, 0.1), material, color)
		end
		local top = math.min(y0 + 6.5, y1)
		band("WallTile", y0, top, Enum.Material.CeramicTiles, TILE, 0.06)
		if y1 > top + 0.6 then
			band("WallBand", top, top + 0.6, Enum.Material.CeramicTiles, BAND, 0.07)
			band("WallPlaster", top + 0.6, y1, Enum.Material.Plaster, PLASTER, 0.05)
		end
		band("WallSkirt", y0, y0 + 0.45, Enum.Material.Concrete, SKIRT, 0.1)
	end
	local E, W, N, Sth = Vector3.new(1, 0, 0), Vector3.new(-1, 0, 0), Vector3.new(0, 0, 1), Vector3.new(0, 0, -1)
	-- the platform
	tileWall({ 20, -44 }, { 20, 26 }, W, 0, 14)
	tileWall({ 20, 34 }, { 20, 44 }, W, 0, 14)
	tileWall({ -3, -44 }, { 20, -44 }, N, 0, 14)
	tileWall({ -3, 44 }, { 20, 44 }, Sth, 0, 14)
	-- the corridor
	tileWall({ 22, 26 }, { 44, 26 }, N, 0, 9)
	tileWall({ 22, 34 }, { 44, 34 }, Sth, 0, 9)
	-- the ticket hall
	tileWall({ 46, 0 }, { 46, 26 }, E, 0, 14)
	tileWall({ 46, 34 }, { 46, 60 }, E, 0, 14)
	tileWall({ 106, 0 }, { 106, 44 }, W, 0, 14)
	tileWall({ 106, 52 }, { 106, 60 }, W, 0, 14)
	tileWall({ 46, 0 }, { 106, 0 }, N, 0, 14)
	tileWall({ 46, 60 }, { 106, 60 }, Sth, 0, 14)
	-- the control room
	tileWall({ 114, -126 }, { 114, -102 }, E, -8, 4)
	tileWall({ 114, -126 }, { 146, -126 }, N, -8, 4)

	for _, p in model:GetChildren() do
		if p:IsA("BasePart") then
			if p.Name == "Pillar" then
				p.Material, p.Color = Enum.Material.CeramicTiles, TILE
			elseif p.Name == "HallFloor" or p.Name == "CorridorFloor" then
				p.Material, p.Color = Enum.Material.CeramicTiles, FLOOR
			elseif (p.Name == "Rail" and S.Track) or (p.Name == "LiveRail" and S.ThirdRail) then
				p.Transparency = 1
			end
		end
	end

	-- ===== ceiling beams (none where a lamp hangs) =====
	local lampsAt = {}
	for _, lamp in level.Lamps do
		table.insert(lampsAt, lamp.Position - origin)
	end
	local function clearOfLamps(x, z, alongX)
		for _, l in lampsAt do
			if (alongX and math.abs(l.Z - z) < 2) or (not alongX and math.abs(l.X - x) < 3.2) then
				if (alongX and math.abs(l.X - x) < 40) or (not alongX and math.abs(l.Z - z) < 40) then return false end
			end
		end
		return true
	end
	for z = -36, 36, 12 do -- the platform: across, wall to wall
		if clearOfLamps(2, z, true) then
			slab("Beam", CFrame.new(at(2, 13.4, z)), Vector3.new(36, 1.2, 1.1), Enum.Material.Concrete, Color3.fromRGB(40, 40, 44))
		end
	end
	for x = 52, 100, 12 do -- the hall: north to south
		if clearOfLamps(x, 30, false) then
			slab("Beam", CFrame.new(at(x, 13.3, 30)), Vector3.new(1.2, 1.4, 60), Enum.Material.Concrete, Color3.fromRGB(40, 40, 44))
		end
	end

	-- ===== lamps: housings, and the light falls in a pool =====
	local P = SubwayDress.Pool
	for _, lamp in level.Lamps do
		local red = lamp.Color.R > 0.8 and lamp.Color.G < 0.5
		local y = lamp.Position.Y - origin.Y
		local ceiling = y + 0.5
		local id = if red then S.Cage else S.Trough
		local tpl = ModelAssets.Template(id)
		if tpl then
			local _, size = tpl:GetBoundingBox()
			local rel = lamp.Position - origin
			put(id, rel.X, ceiling - size.Y, rel.Z, nil, { name = "LampHousing" })
		end
		local spill = lamp:FindFirstChildOfClass("PointLight")
		if spill and not red then
			local spot = Instance.new("SpotLight")
			spot.Name = "Pool"
			spot.Face = Enum.NormalId.Bottom
			spot.Angle = P.Angle
			spot.Range = spill.Range * P.RangeMult
			spot.Brightness = spill.Brightness * P.BrightMult
			spot.Color = spill.Color
			spot.Shadows = true
			spot.Enabled = true
			spot.Parent = lamp
			spill.Range *= P.SpillRange
			spill.Brightness *= P.SpillBright
			spill.Shadows = false
		end
	end
	-- dim amber lamps over the doorways: you can always tell where the ways out are (not stealth lights: they do not
	-- light you for a guard, and they cannot be shot out)
	for _, e in { { 19.7, 9.8, 30, W }, { 105.7, 9.8, 48, W }, { 130, 3.6, -99.7, N } } do
		local c = at(e[1], e[2], e[3])
		local glow = slab("ExitLamp", CFrame.lookAt(c, c + e[4]), Vector3.new(1.4, 0.35, 0.2), Enum.Material.Neon, AMBER)
		glow:SetAttribute("Unbreakable", true)
		local l = Instance.new("PointLight")
		l.Color, l.Range, l.Brightness, l.Shadows = AMBER, 16, 0.35, false
		l.Parent = glow
	end

	-- ===== the track, the live rail =====
	for z = -40, 40, 16 do
		put(S.Track, -9.5, -4, z, nil, { yaw = math.pi / 2, name = "Track" })
	end
	for z = -32, 32, 16 do
		put(S.ThirdRail, 138.5, -8, z, nil, { yaw = math.pi / 2, name = "ThirdRail" })
	end

	-- ===== services on the walls =====
	for z = -32, 32, 16 do -- over the track, across from the platform
		put(S.Pipes, -16, 9.5, z, E, { wall = true })
	end
	for z = -32, 32, 16 do -- the tunnel's east wall, over the live rail
		put(S.Pipes, 140, -1, z, W, { wall = true })
	end
	for _, z in { 35, 8, -26 } do
		put(S.Tray, 128, 0.4, z, E, { wall = true })
	end
	put(S.Tray, 33, 7.6, 26, N, { wall = true })
	for _, z in { -92, -76, -60 } do
		put(S.Pipes, 100, 4, z, E, { wall = true })
	end
	for _, x in { 106, 122, 138, 154 } do
		put(S.Pipes, x, 4.5, -100, N, { wall = true })
	end
	for _, x in { 122, 138 } do
		put(S.Tray, x, 2.2, -126, N, { wall = true })
	end
	for _, x in { 60, 92 } do
		put(S.Tray, x, 11.6, 60, Sth, { wall = true })
	end

	-- ===== grime =====
	local stains = { S.Stain_1, S.Stain_2, S.Stain_3 }
	local function grime(x, y, z, n) put(stains[rng:NextInteger(1, #stains)], x, y, z, n, { wall = true, name = "Stain" }) end
	grime(20, 0, -30, W)
	grime(20, 0, 40, W)
	grime(-16, -4, -20, E)
	grime(-16, -4, 22, E)
	grime(33, 0, 34, Sth)
	grime(46, 0, 8, E)
	grime(80, 0, 60, Sth)
	grime(106, 0, 30, W)
	grime(140, -8, -12, W)
	grime(140, -8, 20, W)
	grime(128, -8, -30, E)
	grime(100, -8, -84, E)
	grime(146, -8, -100, N)
	grime(120, -8, -40, Sth)

	-- ===== puddles that drip =====
	local function puddle(x, y, z, r, drip)
		local blobs = rng:NextInteger(2, 4)
		for i = 1, blobs do
			local rr = r * rng:NextNumber(0.45, 1)
			local off = Vector3.new(rng:NextNumber(-r, r) * 0.6, 0, rng:NextNumber(-r, r) * 0.6)
			local p = slab(
				"Puddle",
				CFrame.new(at(x, y + 0.03 + i * 0.002, z) + off) * CFrame.Angles(0, 0, math.pi / 2),
				Vector3.new(0.04, rr * 2, rr * 2 * rng:NextNumber(0.6, 1)),
				Enum.Material.Glass,
				WATER,
				0.25
			)
			p.Shape = Enum.PartType.Cylinder
			p.Reflectance = 0.18
			p.CanQuery = true -- rounds splash in it (client/Impacts: attribute Puddle)
			p:SetAttribute("Puddle", true)
		end
		if drip then
			local a = Instance.new("Attachment")
			a.WorldPosition = at(x, drip - 0.1, z)
			local anchor = slab("Drip", CFrame.new(at(x, drip - 0.05, z)), Vector3.new(0.2, 0.1, 0.2), Enum.Material.Concrete, SKIRT, 1)
			a.Parent = anchor
			local e = Instance.new("ParticleEmitter")
			e.Texture = "rbxasset://textures/particles/sparkles_main.dds"
			e.Color = ColorSequence.new(Color3.fromRGB(170, 185, 195))
			e.LightEmission, e.LightInfluence = 0.15, 1
			e.Size = NumberSequence.new(0.07)
			e.Transparency = NumberSequence.new(0.35)
			local fall = math.sqrt((drip - y) / 40) -- seconds to fall that far at 80 studs/s²
			e.Lifetime = NumberRange.new(fall, fall)
			e.Speed = NumberRange.new(0)
			e.Acceleration = Vector3.new(0, -80, 0)
			e.Rate = rng:NextNumber(0.8, 2)
			e.EmissionDirection = Enum.NormalId.Bottom
			e.Parent = a
		end
	end
	puddle(4, 0, -14, 2.6, 14)
	puddle(15, 0, 36, 2.0)
	puddle(36, 0, 31, 1.8, 9)
	puddle(60, 0, 40, 3.2, 14)
	puddle(95, 0, 24, 2.2)
	puddle(66, 0, 12, 1.8, 14)
	puddle(132, -8, 10, 2.4, 2)
	puddle(134, -8, -20, 3.0, 2)
	puddle(131, -8, 30, 1.6)
	puddle(120, -8, -76, 3.0, 10)
	puddle(140, -8, -90, 2.0)
	puddle(155, -14, -70, 4.0, 10)
	puddle(-6, -4, 36, 2.4, 14) -- on the track bed, past the car

	-- ===== the platform: benches, bins, notices, posters across the track =====
	for _, z in { -20, -36, 39 } do
		put(S.Bench, 20, 0, z, W, { wall = true, solid = true, name = "Bench" })
	end
	for _, z in { -12, 15 } do
		put(S.Bin, 18.6, 0, z, W, { solid = true, name = "Bin" })
	end
	put(S.Notice, 20, 0, -28, W, { wall = true })
	put(S.Notice, 20, 0, 12, W, { wall = true })
	for i, z in { -38, 0, 36 } do
		put(Assets.Clutter["Posters_" .. i], -16, 0.8, z, E, { wall = true, name = "Posters" })
	end
	put(Assets.PickProp("VendingMachine", rng), 18.4, 0, 42, W, { solid = true, name = "Vending" })

	-- ===== the ticket hall =====
	for _, p in model:GetChildren() do
		if p:IsA("BasePart") and p.Name == "Turnstile" and S.Turnstile then
			local rel = p.Position - origin
			if put(S.Turnstile, rel.X, rel.Y - p.Size.Y / 2, rel.Z, nil, { name = "Gate" }) then p.Transparency = 1 end
		end
	end
	local booth = model:FindFirstChild("Booth")
	if booth and S.Booth then
		local rel = booth.Position - origin
		-- the shell's box reaches 0.46 further forward (the counter) than back: centre the walls on the block
		if put(S.Booth, rel.X, 0, rel.Z + 0.46, N, { name = "BoothShell" }) then
			booth.Transparency = 1
			for _, g in booth:GetChildren() do
				if g:IsA("SurfaceGui") then g.Parent = nil end
			end
			local c = at(rel.X, 8.7, rel.Z + 5.33)
			local fascia = slab("BoothSign", CFrame.lookAt(c, c + N), Vector3.new(9, 1.1, 0.05), Enum.Material.SmoothPlastic, Color3.fromRGB(110, 34, 30), 1)
			local gui = Instance.new("SurfaceGui")
			gui.Face = Enum.NormalId.Front
			gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
			gui.PixelsPerStud = 72
			gui.LightInfluence = 0.8
			gui.Parent = fascia
			local label = Instance.new("TextLabel")
			label.Size = UDim2.fromScale(1, 1)
			label.BackgroundTransparency = 1
			label.Text = "TICKETS"
			label.Font = Enum.Font.Michroma
			label.TextScaled = true
			label.TextColor3 = Color3.fromRGB(226, 214, 190)
			label.Parent = gui
		end
	end
	put(S.Notice, 106, 0, 20, W, { wall = true })
	put(S.Notice, 70, 0, 0, N, { wall = true })
	put(S.Notice, 88, 0, 60, Sth, { wall = true })
	put(Assets.Clutter.Posters_2, 46, 0, 48, E, { wall = true, name = "Posters" })
	put(Assets.Clutter.Posters_3, 56, 0, 60, Sth, { wall = true, name = "Posters" })
	put(Assets.PickProp("VendingMachine", rng), 66, 0, 58.4, Sth, { solid = true, name = "Vending" })
	put(S.Bench, 98, 0, 0, N, { wall = true, solid = true, name = "Bench" })
	put(S.Bin, 92, 0, 1.6, N, { solid = true, name = "Bin" })
	put(Assets.Clutter.Trash_1, 101, 0, 56.5, Sth, { name = "Trash" })

	-- ===== below =====
	put(Assets.Clutter.Graffiti_1, 140, -8, -24, W, { wall = true, name = "Graffiti" })
	put(Assets.Clutter.MeterBox, 140, -8, 4, W, { wall = true, name = "MeterBox" })
	put(Assets.Clutter.Graffiti_2, 112, -8, -40, Sth, { wall = true, name = "Graffiti" })
	put(Assets.Clutter.Trash_2, 104, -8, -96, N, { name = "Trash" })
	put(S.Notice, 146, -8, -122, W, { wall = true })
	return folder
end

return SubwayDress
