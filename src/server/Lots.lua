-- The open ground of the core filled in (Andy, 2026-12-11, of a clip where an empty lot lay between him and the
-- skyline: "City first", the lot "Both" ruins and a camp, "Mix of both"). The core's districts were blocks of a few
-- towers on a wide grid with open asphalt between them; a real-server height map showed most of the core empty.
-- After the city, the hideout sites and the landmarks stand, this module reads what is already there into a grid of
-- cells and fills the free ground, district by district and in the outskirts:
--   * ruins: collapsed building kits, foundations of pulled-down blocks (slab, wall stubs, rebar, rubble), heaps;
--   * wrecks: real-size car hulks, alone or piled, also in the roads (dead traffic);
--   * old street furniture: signs, dead lamps, fence runs, skips, barriers, pallets, cable drums;
--   * a small raider camp in one corner of each core district: a scrap-sheet wall with a gap, tents, burn barrels
--     (the only warm light on the lots), pallets and drums to sit on, a cache. The district's first raider pack
--     settles there (Population reads district.Anchors).
-- Roads stay open: a lane down every street line of the district grid is kept clear of anything but wrecks, and
-- nothing lands within reach of a spawn pad, a hideout site, a prompt or the lift street's barricade gap.
-- Own Random (Config.Lots.Seed), so the rest of the fixed city does not move. Cosmetic pieces are not salvage; the
-- car hulks, signs, lamps and fences are ordinary breakable props (Destruction), reset by the hour like any other.
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage.Shared
local Config = require(Shared.Config)
local Assets = require(Shared.Assets)
local Items = require(Shared.Items)
local ModelAssets = require(script.Parent.Common.ModelAssets)
local Destruction = require(script.Parent.Destruction)

local Lots = {}

local C = Config.Lots
local TOP = 2 -- the city's ground surface
local FREE, TAKEN, LANE, PROP = 0, 1, 2, 3 -- PROP: a loose breakable prop stands there (a camp may wall it in)

local rng
local folder
local grid -- [index] = FREE / TAKEN / LANE
local N, CELL, B0
local counts

local function idx(i, j) return i * N + j end

local function cellOf(v) return math.floor((v - B0) / CELL) end

-- Marks the XZ box [x0, x1] x [z0, z1] (studs) as `value`; LANE never overwrites TAKEN.
local function markRect(x0, z0, x1, z1, value)
	local i0, i1 = math.max(0, cellOf(x0)), math.min(N - 1, cellOf(x1))
	local j0, j1 = math.max(0, cellOf(z0)), math.min(N - 1, cellOf(z1))
	for i = i0, i1 do
		for j = j0, j1 do
			local k = idx(i, j)
			local v = grid[k]
			if value == TAKEN or v == FREE or (value == PROP and v == LANE) then grid[k] = value end
		end
	end
end

local function markCircle(x, z, r) markRect(x - r, z - r, x + r, z + r, TAKEN) end

-- The XZ bounds of a turned box.
local function bounds(cf, size)
	local r, u, l = cf.RightVector, cf.UpVector, cf.LookVector
	local hx, hy, hz = size.X / 2, size.Y / 2, size.Z / 2
	local ex = math.abs(r.X) * hx + math.abs(u.X) * hy + math.abs(l.X) * hz
	local ez = math.abs(r.Z) * hx + math.abs(u.Z) * hy + math.abs(l.Z) * hz
	local p = cf.Position
	return p.X - ex, p.Z - ez, p.X + ex, p.Z + ez
end

-- Is the box free (and, unless `road`, off the lanes; with `overProps`, loose props inside are fine)?
local function fits(x0, z0, x1, z1, road, overProps)
	if x0 < -C.Bounds or z0 < -C.Bounds or x1 > C.Bounds or z1 > C.Bounds then return false end
	for i = cellOf(x0), cellOf(x1) do
		for j = cellOf(z0), cellOf(z1) do
			local v = grid[idx(i, j)]
			if v == TAKEN or (v == LANE and not road) or (v == PROP and not overProps) or v == nil then return false end
		end
	end
	return true
end

-- ===== reading what is already there =====
local function readWorld()
	local props = workspace:FindFirstChild("Destruction") or Instance.new("Folder")
	local bound = C.Bounds + 40
	for _, d in workspace:GetDescendants() do
		if d:IsA("BasePart") and not d:IsA("Terrain") then
			local ok, x0, z0, x1, z1, top = pcall(function()
				local a, b, c2, e = bounds(d.CFrame, d.Size)
				return a, b, c2, e, d.Position.Y + d.Size.Y / 2
			end)
			if ok and x1 > -bound and x0 < bound and z1 > -bound and z0 < bound and top > TOP + C.Flat then
				if not d:FindFirstAncestorOfClass("Model") or not d:FindFirstAncestorOfClass("Model"):FindFirstChildOfClass("Humanoid") then
					markRect(x0 - C.Margin, z0 - C.Margin, x1 + C.Margin, z1 + C.Margin, if d:IsDescendantOf(props) then PROP else TAKEN)
				end
			end
		elseif d:IsA("ProximityPrompt") and d.Parent and d.Parent:IsA("BasePart") then
			local p = d.Parent.Position
			markCircle(p.X, p.Z, C.PromptClear)
		end
	end
	for _, pad in CollectionService:GetTagged("CitySpawn") do
		if pad:IsA("BasePart") then markCircle(pad.Position.X, pad.Position.Z, C.SpawnClear) end
	end
	-- hideout sites stand empty until claimed: keep each compound's ground (Config.Hideouts.Radius) and its lift free
	local okH, Hideouts = pcall(require, script.Parent.Hideouts)
	if okH and type(Hideouts.Sites) == "table" then
		for _, site in Hideouts.Sites do
			if site.Position then markCircle(site.Position.X, site.Position.Z, C.SiteClear) end
		end
	end
	-- the lift street's barricade gap is put in a clear spot near here after this runs
	local entry = Config.Street and Config.Street.EntrySearch
	if entry then markCircle(entry.X, entry.Z, C.EntryClear) end
	for _, p in C.Keep do
		markCircle(p.X, p.Z, p.Y)
	end
	-- the Crossroads keep their ring road and the span
	markCircle(0, 0, C.CrossroadsClear)
end

-- Lanes down every street line of the core districts' grid, the avenues between districts.
local function markLanes(districts)
	local h = C.Lane / 2
	for _, d in districts do
		local c, size = d.Center, d.Size
		local pitch = size / d.Blocks
		for i = 0, d.Blocks do
			local x = c.X - size / 2 + pitch * i
			markRect(x - h, c.Z - size / 2, x + h, c.Z + size / 2, LANE)
			local z = c.Z - size / 2 + pitch * i
			markRect(c.X - size / 2, z - h, c.X + size / 2, z + h, LANE)
		end
	end
	for _, v in { 0 } do
		markRect(v - h, -C.Bounds, v + h, C.Bounds, LANE)
		markRect(-C.Bounds, v - h, C.Bounds, v + h, LANE)
	end
end

-- ===== pieces =====
local function part(props)
	local p = Instance.new("Part")
	p.Anchored = true
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	for k, v in props do
		p[k] = v
	end
	p.Parent = props.Parent or folder
	counts.parts += 1
	return p
end

local function pickOf(list) return list[rng:NextInteger(1, #list)] end

local function templateSize(id)
	local ok, t = pcall(ModelAssets.Template, id)
	if not (ok and t) then return nil end
	if t:IsA("BasePart") then return t.Size end
	local okE, size = pcall(function() return t:GetExtentsSize() end)
	return if okE and size and size.Magnitude > 0.5 then size else nil
end

local function spawnKit(id, cf, name, parent, solid)
	local ok, model = pcall(ModelAssets.Spawn, id, cf, name, parent or folder)
	if not (ok and model) then return nil end
	if solid ~= nil then
		for _, p in model:GetDescendants() do
			if p:IsA("BasePart") then
				p.CanCollide = solid
				p.CanTouch = false
			end
		end
	end
	counts.kits += 1
	return model
end

-- Tries `tries` random spots in the rectangle `area` for a w x d footprint (turned by a quarter turn or not);
-- calls build(cf) at the first that fits and marks it. Returns the CFrame or nil.
local function place(area, w, d, road, build, turn)
	for _ = 1, C.Tries do
		local x = rng:NextNumber(area.X0, area.X1)
		local z = rng:NextNumber(area.Z0, area.Z1)
		local yaw = if turn then rng:NextNumber(0, math.pi * 2) else rng:NextInteger(0, 3) * math.pi / 2
		local cf = CFrame.new(x, TOP, z) * CFrame.Angles(0, yaw, 0)
		local x0, z0, x1, z1 = bounds(cf, Vector3.new(w, 1, d))
		if fits(x0, z0, x1, z1, road) then
			local g = C.Gap
			markRect(x0 - g, z0 - g, x1 + g, z1 + g, TAKEN)
			build(cf)
			return cf
		end
	end
	return nil
end

local RUBBLE = { Color3.fromRGB(92, 90, 88), Color3.fromRGB(78, 74, 70), Color3.fromRGB(104, 98, 90), Color3.fromRGB(70, 64, 60) }
local BRICK = { Color3.fromRGB(112, 72, 58), Color3.fromRGB(96, 66, 54), Color3.fromRGB(120, 86, 70) }

local function rubble(at, spread, n, parent)
	for _ = 1, n do
		local s = rng:NextNumber(0.8, 3.2)
		local p = at + Vector3.new(rng:NextNumber(-spread, spread), 0, rng:NextNumber(-spread, spread))
		part({
			Name = "Rubble",
			Size = Vector3.new(s * rng:NextNumber(0.8, 1.6), s * rng:NextNumber(0.4, 0.9), s),
			CFrame = CFrame.new(p.X, TOP + s * 0.2, p.Z) * CFrame.Angles(rng:NextNumber(-0.5, 0.5), rng:NextNumber(0, 6.3), rng:NextNumber(-0.5, 0.5)),
			Color = pickOf(RUBBLE),
			Material = if rng:NextNumber() < 0.3 then Enum.Material.Brick else Enum.Material.Concrete,
			Parent = parent,
		})
	end
end

-- A collapsed building from the district's own kit (or the sprawl's in the outskirts).
local ruinSizes = {}
local function ruin(area, style)
	local entry = Assets.PickBuilding(style, 6, 60, 1, rng)
	if not entry or not entry.Collapsed then return false end
	local size = ruinSizes[entry.Id]
	if size == nil then
		size = templateSize(entry.Id) or false
		ruinSizes[entry.Id] = size
	end
	if not size then return false end
	return place(area, size.X, size.Z, false, function(cf)
		local m = spawnKit(entry.Id, cf, "LotRuin")
		if m then
			m:SetAttribute("Style", style)
			counts.ruins += 1
		end
	end) ~= nil
end

-- The footing of a pulled-down block: its floor slab, jagged wall stubs on two or three sides, rebar, rubble.
local function foundation(area)
	local w, d = rng:NextNumber(16, 32), rng:NextNumber(16, 30)
	return place(area, w, d, false, function(cf)
		local m = Instance.new("Model")
		m.Name = "LotFoundation"
		local slabColor = pickOf(RUBBLE)
		part({
			Name = "Slab",
			Size = Vector3.new(w, 0.8, d),
			CFrame = cf * CFrame.new(0, 0.4, 0) * CFrame.Angles(0, 0, rng:NextNumber(-0.02, 0.02)),
			Color = slabColor,
			Material = Enum.Material.Concrete,
			Parent = m,
		})
		local brick = rng:NextNumber() < 0.5
		local wallColor = if brick then pickOf(BRICK) else pickOf(RUBBLE)
		local sides = { { 0, d / 2, w, 0 }, { 0, -d / 2, w, 0 }, { w / 2, 0, d, math.pi / 2 }, { -w / 2, 0, d, math.pi / 2 } }
		for _ = 1, rng:NextInteger(2, 3) do
			local side = table.remove(sides, rng:NextInteger(1, #sides))
			local len = side[3]
			local t = -len / 2
			while t < len / 2 - 1 do
				local seg = math.min(rng:NextNumber(2.5, 6), len / 2 - t)
				local h = if rng:NextNumber() < 0.25 then 0 else rng:NextNumber(1.2, 9)
				if h > 0 then
					local along = t + seg / 2
					part({
						Name = "WallStub",
						Size = Vector3.new(seg, h, 1.2),
						CFrame = cf * CFrame.new(side[1], 0.8 + h / 2, side[2]) * CFrame.Angles(0, side[4], 0) * CFrame.new(along, 0, 0) * CFrame.Angles(
							rng:NextNumber(-0.04, 0.04),
							0,
							rng:NextNumber(-0.04, 0.04)
						),
						Color = wallColor,
						Material = if brick then Enum.Material.Brick else Enum.Material.Concrete,
						Parent = m,
					})
					if h > 4 and rng:NextNumber() < 0.45 then
						for r = 1, rng:NextInteger(2, 4) do
							part({
								Name = "Rebar",
								Shape = Enum.PartType.Cylinder,
								Size = Vector3.new(rng:NextNumber(1.5, 3.5), 0.16, 0.16),
								CFrame = cf
									* CFrame.new(side[1], 0.8 + h, side[2])
									* CFrame.Angles(0, side[4], 0)
									* CFrame.new(along + (r - 2) * 0.7, 1, 0)
									* CFrame.Angles(rng:NextNumber(-0.3, 0.3), 0, math.pi / 2 + rng:NextNumber(-0.35, 0.35)),
								Color = Color3.fromRGB(90, 56, 40),
								Material = Enum.Material.CorrodedMetal,
								CanCollide = false,
								Parent = m,
							})
						end
					end
				end
				t += seg
			end
		end
		-- a column or two still standing in the middle
		for _ = 1, rng:NextInteger(0, 2) do
			local h = rng:NextNumber(3, 12)
			part({
				Name = "Column",
				Size = Vector3.new(1.6, h, 1.6),
				CFrame = cf * CFrame.new(rng:NextNumber(-w / 3, w / 3), 0.8 + h / 2, rng:NextNumber(-d / 3, d / 3)),
				Color = slabColor,
				Material = Enum.Material.Concrete,
				Parent = m,
			})
		end
		rubble((cf * CFrame.new(rng:NextNumber(-w / 4, w / 4), 0, rng:NextNumber(-d / 4, d / 4))).Position, math.min(w, d) / 3, rng:NextInteger(4, 9), m)
		m.Parent = folder
		counts.foundations += 1
	end) ~= nil
end

-- A heap of broken concrete, sometimes a slab or two leaning on it, sometimes a pile of scrap.
local function heap(area, outskirts)
	local r = rng:NextNumber(5, 9)
	return place(area, r * 2, r * 2, false, function(cf)
		local m = Instance.new("Model")
		m.Name = "LotHeap"
		local at = cf.Position
		if outskirts and Assets.Industry and Assets.Industry.JunkPile and rng:NextNumber() < 0.3 then
			local junk = spawnKit(Assets.Industry.JunkPile, cf, "LotJunk", m)
			if junk then pcall(function() junk:ScaleTo(r * 2 / 50) end) end
		else
			part({
				Name = "Mound",
				Size = Vector3.new(r * 1.6, r * 0.5, r * 1.3),
				CFrame = cf * CFrame.new(0, r * 0.1, 0) * CFrame.Angles(0, 0, rng:NextNumber(-0.1, 0.1)),
				Color = pickOf(RUBBLE),
				Material = Enum.Material.Concrete,
				Parent = m,
			})
			rubble(at, r * 0.8, rng:NextInteger(6, 12), m)
		end
		m.Parent = folder
		if rng:NextNumber() < 0.5 then
			Destruction.SpawnProp("Slab", cf * CFrame.new(rng:NextNumber(-r, r) * 0.6, 0, r * 0.7) * CFrame.Angles(0, rng:NextNumber(0, 6.3), 0))
			counts.props += 1
		end
		counts.heaps += 1
	end, true) ~= nil
end

-- Dead traffic: one hulk, or two or three piled into each other; may stand in a road.
local function wrecks(area)
	local n = if rng:NextNumber() < 0.6 then 1 else rng:NextInteger(2, 3)
	local w, d = 8, 17
	local road = rng:NextNumber() < C.WrecksInRoad
	return place(area, w + (n - 1) * 7, d + (n - 1) * 4, road, function(cf)
		for k = 1, n do
			local off = cf * CFrame.new((k - 1) * 7 - (n - 1) * 3.5, 0, (k - 1) * rng:NextNumber(-4, 4)) * CFrame.Angles(0, rng:NextNumber(-0.5, 0.5), 0)
			Destruction.SpawnProp("CarWreck", off)
			counts.props += 1
		end
		counts.wrecks += n
	end, true) ~= nil
end

-- Old street furniture left on the lot: a sign post, a dead lamp, a run of fence.
local function furniture(area)
	local kind = rng:NextInteger(1, 3)
	if kind == 3 then
		local n = rng:NextInteger(3, 6)
		return place(area, n * 6.5, 2, false, function(cf)
			for k = 1, n do
				if rng:NextNumber() < 0.85 then
					Destruction.SpawnProp(
						"FencePanel",
						cf * CFrame.new((k - (n + 1) / 2) * 6.5, 0, 0) * CFrame.Angles(0, rng:NextNumber(-0.12, 0.12), rng:NextNumber(-0.06, 0.06))
					)
					counts.props += 1
				end
			end
		end, true) ~= nil
	end
	return place(area, 3, 3, false, function(cf)
		Destruction.SpawnProp(if kind == 1 then "StreetSign" else "Streetlight", cf * CFrame.Angles(0, 0, rng:NextNumber(-0.08, 0.08)))
		counts.props += 1
	end, true) ~= nil
end

local GROUND = { "Dumpster_1", "Dumpster_2", "Barrier_1", "Barrier_2", "Pallets", "CableDrum", "Trash_1", "Trash_2", "Trash_3" }
local SOLID = { Dumpster = true, Barrier = true, Pallets = true, CableDrum = true }
local function clutter(area, name)
	name = name or pickOf(GROUND)
	local id = Assets.Clutter and Assets.Clutter[name]
	if not id or id == 0 then return false end
	return place(area, 6, 6, false, function(cf)
		local kind = string.match(name, "^(%a+)")
		local m = spawnKit(id, cf, "Clutter", folder, SOLID[kind] == true)
		if m then m:SetAttribute("Clutter", kind) end
	end, true) ~= nil
end

-- ===== the camp =====
local SHEET = { Color3.fromRGB(110, 70, 48), Color3.fromRGB(84, 78, 70), Color3.fromRGB(96, 60, 44), Color3.fromRGB(70, 74, 72), Color3.fromRGB(120, 96, 64) }

local function burnBarrel(cf, parent)
	local barrel = part({
		Name = "BurnBarrel",
		Shape = Enum.PartType.Cylinder,
		Size = Vector3.new(3.2, 2.4, 2.4),
		CFrame = cf * CFrame.new(0, 1.6, 0) * CFrame.Angles(0, 0, math.pi / 2),
		Color = Color3.fromRGB(70, 44, 32),
		Material = Enum.Material.CorrodedMetal,
		Parent = parent,
	})
	local embers = part({
		Name = "Embers",
		Shape = Enum.PartType.Cylinder,
		Size = Vector3.new(0.2, 2.1, 2.1),
		CFrame = cf * CFrame.new(0, 3.1, 0) * CFrame.Angles(0, 0, math.pi / 2),
		Color = Color3.fromRGB(255, 110, 30),
		Material = Enum.Material.Neon,
		CanCollide = false,
		Parent = parent,
	})
	local fire = Instance.new("Fire")
	fire.Size, fire.Heat = 4, 7
	fire.Color, fire.SecondaryColor = Color3.fromRGB(255, 140, 50), Color3.fromRGB(200, 50, 10)
	fire.Parent = embers
	local smoke = Instance.new("Smoke")
	smoke.Opacity, smoke.RiseVelocity, smoke.Size = 0.08, 4, 3
	smoke.Color = Color3.fromRGB(60, 56, 52)
	smoke.Parent = embers
	local light = Instance.new("PointLight")
	light.Color, light.Range, light.Brightness, light.Shadows = C.Camp.FireColor, C.Camp.FireRange, C.Camp.FireBrightness, true
	light.Parent = embers
	CollectionService:AddTag(embers, "CampFire")
	counts.fires += 1
	return barrel
end

local function camp(district, corner, size, slack)
	local half = size / 2
	local cx, cz = corner.X, corner.Z
	local found
	-- search inward from the corner for a square of free ground
	for ring = 0, 11 do
		for k = 0, math.max(0, ring * 4 - 1) do
			local a = if ring == 0 then 0 else k / (ring * 4) * math.pi * 2
			local x, z = cx + math.cos(a) * ring * 14, cz + math.sin(a) * ring * 14
			-- inside the district's square; a camp may close a side street (the raiders walled it off)
			local room = district.Size / 2 - half - 4 + (slack or 0)
			local inside = math.abs(x - district.Center.X) <= room and math.abs(z - district.Center.Z) <= room
			if inside and fits(x - half - 2, z - half - 2, x + half + 2, z + half + 2, true, true) then
				found = Vector3.new(x, TOP, z)
				break
			end
		end
		if found then break end
	end
	if not found then return nil end
	markRect(found.X - half - 4, found.Z - half - 4, found.X + half + 4, found.Z + half + 4, TAKEN)
	local cf = CFrame.new(found) * CFrame.Angles(0, rng:NextInteger(0, 3) * math.pi / 2, 0)
	local m = Instance.new("Model")
	m.Name = "RaiderCamp"
	m:SetAttribute("District", district.Name)
	-- the scrap wall: sheets of corrugated steel and plate on posts, leaning, one gap facing the street
	local sheetW = 6
	for side = 0, 3 do
		local sideCF = cf * CFrame.Angles(0, side * math.pi / 2, 0) * CFrame.new(0, 0, half)
		local n = math.floor(size / sheetW)
		for k = 0, n - 1 do
			local along = (k + 0.5) * sheetW - size / 2
			if not (side == 0 and math.abs(along) < C.Camp.Gap / 2) then
				local h = rng:NextNumber(6, 8.5)
				part({
					Name = "ScrapSheet",
					Size = Vector3.new(sheetW + 0.6, h, 0.25),
					CFrame = sideCF
						* CFrame.new(along, h / 2, rng:NextNumber(-0.3, 0.3))
						* CFrame.Angles(rng:NextNumber(-0.1, 0.1), rng:NextNumber(-0.06, 0.06), rng:NextNumber(-0.05, 0.05)),
					Color = pickOf(SHEET),
					Material = if rng:NextNumber() < 0.7 then Enum.Material.CorrodedMetal else Enum.Material.DiamondPlate,
					Parent = m,
				})
				if k % 2 == 0 then
					part({
						Name = "Post",
						Size = Vector3.new(0.5, h + 1, 0.5),
						CFrame = sideCF * CFrame.new(along - sheetW / 2, (h + 1) / 2, -0.4),
						Color = Color3.fromRGB(60, 50, 42),
						Material = Enum.Material.Wood,
						Parent = m,
					})
				end
			end
		end
	end
	-- the barrels: one in the middle, two by the tents
	burnBarrel(cf, m)
	burnBarrel(cf * CFrame.new(-half + 6, 0, half - 6), m)
	if size >= 36 then burnBarrel(cf * CFrame.new(half - 7, 0, half - 12), m) end
	-- tents along the back wall
	for _, x in { -half + 8, half - 9 } do
		local tcf = cf * CFrame.new(x, 0, -half + 6) * CFrame.Angles(0, rng:NextNumber(-0.2, 0.2), 0)
		local tent = Assets.Frontier and Assets.Frontier.Tent and spawnKit(Assets.Frontier.Tent, tcf, "CampTent", m)
		if not tent then
			for _, s in { -1, 1 } do
				part({
					Name = "TentSide",
					Size = Vector3.new(7, 0.3, 6),
					CFrame = tcf * CFrame.new(s * 2.2, 2.2, 0) * CFrame.Angles(0, 0, s * 0.9),
					Color = Color3.fromRGB(96, 92, 70),
					Material = Enum.Material.Fabric,
					Parent = m,
				})
			end
		end
	end
	-- bedrolls and seats round the middle fire
	for k = 1, 4 do
		local a = k / 4 * math.pi * 2 + rng:NextNumber(-0.3, 0.3)
		local scf = cf * CFrame.new(math.cos(a) * 6.5, 0, math.sin(a) * 6.5) * CFrame.Angles(0, -a, 0)
		if k % 2 == 0 then
			part({
				Name = "Bedroll",
				Size = Vector3.new(2.4, 0.5, 6),
				CFrame = scf * CFrame.new(0, 0.25, 0),
				Color = pickOf({ Color3.fromRGB(80, 74, 60), Color3.fromRGB(62, 66, 70), Color3.fromRGB(96, 70, 52) }),
				Material = Enum.Material.Fabric,
				Parent = m,
			})
		else
			local id = Assets.Clutter and (if k == 1 then Assets.Clutter.Pallets else Assets.Clutter.CableDrum)
			if not (id and id ~= 0 and spawnKit(id, scf, "CampSeat", m, true)) then
				part({
					Name = "Crate",
					Size = Vector3.new(2.5, 2, 2.5),
					CFrame = scf * CFrame.new(0, 1, 0),
					Color = Color3.fromRGB(90, 70, 50),
					Material = Enum.Material.WoodPlanks,
					Parent = m,
				})
			end
		end
	end
	-- a rack of scrap and a drum or two by the gap
	for _, x in { -C.Camp.Gap / 2 - 3, C.Camp.Gap / 2 + 3 } do
		Destruction.SpawnProp("Barrel", cf * CFrame.new(x, 0, half - 3))
		counts.props += 1
	end
	m.Parent = folder
	-- the camp's stash: a cache like the city's, refilling after it is emptied
	local stashAt = (cf * CFrame.new(0, 1.5, -half + 3)).Position
	local Loot = require(script.Parent.Loot)
	local function stash()
		local crate = Loot.Spawn(
			CFrame.new(stashAt),
			Items.Roll("Supply"),
			{ Label = "Cache", Action = "Open", Hold = 2, Lifetime = 1e9, Size = Vector3.new(3, 3, 3), Color = Color3.fromRGB(60, 70, 60) }
		)
		if crate then
			crate.Anchored = true
			crate.Parent = folder
			CollectionService:AddTag(crate, "Cache")
			crate.Destroying:Connect(function()
				task.delay(Config.City.CacheRespawn, function()
					if folder.Parent then stash() end
				end)
			end)
		end
	end
	pcall(stash)
	counts.camps += 1
	return found
end

-- ===== entry =====
function Lots.Init()
	if not C.Enabled then return end
	local t0 = os.clock()
	rng = Random.new(C.Seed)
	CELL, B0 = C.Cell, -C.Bounds
	N = math.ceil(2 * C.Bounds / CELL) + 1
	grid = table.create(N * N, FREE)
	counts = { parts = 0, kits = 0, props = 0, ruins = 0, foundations = 0, heaps = 0, wrecks = 0, fires = 0, camps = 0 }
	folder = Instance.new("Folder")
	folder.Name = "Lots"
	folder.Parent = workspace
	local City = require(script.Parent.City)
	local core = {}
	for _, d in City.Districts do
		if not d.Outer and d.Blocks then table.insert(core, d) end
	end
	readWorld()
	markLanes(core)
	Lots.Camps = {}
	-- a camp in the corner of each district the hideout sites leave alone ((+s, +s) and (-s, -s) hold sites)
	for _, d in core do
		local s = d.Size / 2 - C.Camp.Inset
		local corners = { d.Center + Vector3.new(-s, 0, -s), d.Center + Vector3.new(s, 0, s) }
		if rng:NextNumber() < 0.5 then
			corners[1], corners[2] = corners[2], corners[1]
		end
		-- the full camp at either corner, else a smaller one (the Sprawl's blocks are close-set)
		local at
		-- the Sprawl's blocks are close-set: there the camp may stand just past the district's edge, on its corner
		for _, slack in { 0, C.Camp.Slack } do
			for _, size in C.Camp.Sizes do
				at = camp(d, corners[1], size, slack) or camp(d, corners[2], size, slack)
				if at then break end
			end
			if at then break end
		end
		if not at then print("[Lots] no ground for a camp in", d.Name) end
		if at then
			table.insert(Lots.Camps, at)
			-- the district's first raider pack settles in the camp
			d.Anchors = d.Anchors or {}
			table.insert(d.Anchors, Vector3.new(at.X, TOP, at.Z))
		end
	end
	local ORDER = { "Ruins", "Foundations", "Heaps", "Wrecks", "Furniture", "Clutter" }
	local function fill(area, style, plan, outskirts)
		-- round by round through the kinds, so every kind gets ground in every part of the area
		local most = 0
		for _, n in plan do
			most = math.max(most, n)
		end
		for round = 1, most do
			for _, kind in ORDER do
				if (plan[kind] or 0) < round then continue end
				if kind == "Ruins" then
					ruin(area, style)
				elseif kind == "Foundations" then
					foundation(area)
				elseif kind == "Heaps" then
					heap(area, outskirts)
				elseif kind == "Wrecks" then
					wrecks(area)
				elseif kind == "Furniture" then
					furniture(area)
				elseif kind == "Clutter" then
					clutter(area)
				end
			end
		end
	end
	for _, d in core do
		local h = d.Size / 2
		fill({ X0 = d.Center.X - h, X1 = d.Center.X + h, Z0 = d.Center.Z - h, Z1 = d.Center.Z + h }, d.Style, C.District, false)
	end
	-- the outskirts: the four corner quadrants between the districts
	for _, q in { { 1, 1 }, { -1, 1 }, { 1, -1 }, { -1, -1 } } do
		local lo, hi = C.CrossroadsClear, C.Bounds
		local area = {
			X0 = if q[1] > 0 then lo else -hi,
			X1 = if q[1] > 0 then hi else -lo,
			Z0 = if q[2] > 0 then lo else -hi,
			Z1 = if q[2] > 0 then hi else -lo,
		}
		fill(area, pickOf({ "Sprawl", "Transit", "Blackout" }), C.Outskirts, true)
	end
	Lots.Counts = counts
	print(
		("[Lots] %d camps, %d ruins, %d foundations, %d heaps, %d wrecks, %d props, %d fires, %d parts, %d kits in %.2fs"):format(
			counts.camps,
			counts.ruins,
			counts.foundations,
			counts.heaps,
			counts.wrecks,
			counts.props,
			counts.fires,
			counts.parts,
			counts.kits,
			os.clock() - t0
		)
	)
end

-- For tests: what a cell holds (FREE 0 / TAKEN 1 / LANE 2) at a world position.
function Lots.CellAt(x, z)
	if not grid then return nil end
	return grid[idx(cellOf(x), cellOf(z))]
end

return Lots
