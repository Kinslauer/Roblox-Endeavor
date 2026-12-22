-- Procedural ruined megacity. Generated from code so the world exists before any art is made;
-- replace districts with hand-built ones by giving a folder the same attributes.
--
-- Layout (top-down): the arena/Pit sits at the origin. Districts are square blocks of streets
-- and ruined towers placed around it. Each district has a flavour, loot caches, and (for one of
-- them) the raid gate. Players get a banner when they cross into a new district.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage.Shared
local Config = require(Shared.Config)
local Items = require(Shared.Items)
local Remotes = require(Shared.Remotes)
local Assets = require(Shared.Assets)
local Destruction = require(script.Parent.Destruction)
local ModelAssets = require(script.Parent.Common.ModelAssets)
local Loot = require(script.Parent.Loot)
local Quests = require(script.Parent.Quests)
local MegaShared = require(Shared.Megacity)
local Megacity = require(script.Parent.Megacity)
local Clutter = require(script.Parent.Clutter)

local City = {}
City.Entered = Instance.new("BindableEvent") -- (player, districtName)

local GROUND_TOP = 2
local rng = Random.new(1337) -- fixed seed: the city is the same every server

-- Center, size (studs), block grid, tower height range, palette, cache count, danger label.
City.Districts = {
	{ Name = "Transit Hub", Style = "Transit", Center = Vector3.new(0, 0, -420), Size = 420, Blocks = 4, Height = { 14, 40 }, Caches = 8, Danger = "Low",
		Color = Color3.fromRGB(60, 64, 78), Neon = Color3.fromRGB(0, 220, 255), Collapse = 0.25, Lockup = "Weak" },
	{ Name = "Corp Plaza", Style = "Corp", Center = Vector3.new(420, 0, 0), Size = 420, Blocks = 3, Height = { 40, 110 }, Caches = 6, Danger = "Medium",
		Color = Color3.fromRGB(70, 72, 90), Neon = Color3.fromRGB(255, 50, 160), Collapse = 0.15, Lockup = "Reinforced", Sealed = true },
	{ Name = "The Sprawl", Style = "Sprawl", Center = Vector3.new(-420, 0, 0), Size = 420, Blocks = 6, Height = { 8, 22 }, Caches = 12, Danger = "Medium",
		Color = Color3.fromRGB(78, 66, 56), Neon = Color3.fromRGB(255, 170, 40), Collapse = 0.4, Lockup = "Standard" },
	{ Name = "Blackout Zone", Style = "Blackout", Center = Vector3.new(0, 0, 420), Size = 420, Blocks = 4, Height = { 20, 70 }, Caches = 6, Danger = "High",
		Color = Color3.fromRGB(30, 30, 38), Neon = Color3.fromRGB(255, 30, 30), Collapse = 0.5, Raid = true, Lockup = "Reinforced" },
}

-- The industrial ring around the core (shared/Megacity.lua): its districts join the list so population,
-- terminals, clues and events reach them; server/Megacity.lua builds them (Outer = true).
for _, d in MegaShared.Districts do
	d.Outer = true
	table.insert(City.Districts, d)
end
City.Pockets = MegaShared.Pockets

local folder

local function part(props)
	local p = Instance.new("Part")
	p.Anchored = true
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	for k, v in props do
		p[k] = v
	end
	p.Parent = folder
	return p
end

local function tower(district, x, z, footprint)
	-- Blender kit first: a building whose height class fits the district, collapsed by the district's odds
	local entry = Assets.PickBuilding(district.Style, district.Height[1], district.Height[2], district.Collapse, rng)
	if entry then
		local yaw = rng:NextInteger(0, 3) * math.pi / 2
		local model, size = ModelAssets.Spawn(entry.Id, CFrame.new(x, GROUND_TOP, z) * CFrame.Angles(0, yaw, 0), "Building", folder)
		if model then
			model:SetAttribute("Style", district.Style)
			if not entry.Collapsed then
				Clutter.Dress(model, Clutter.Rng, folder)
			end
			if not entry.Collapsed and entry.Height > 24 and rng:NextNumber() < 0.5 then
				-- a walkable ledge partway up for verticality (gameplay, so it stays generated)
				part({ Name = "Ledge", Size = Vector3.new(size.X + 6, 1, 4), Position = Vector3.new(x, GROUND_TOP + entry.Height * 0.5, z + size.Z / 2 + 2), Color = district.Color, Material = Enum.Material.Metal })
			end
			return model
		end
	end
	local h = rng:NextInteger(district.Height[1], district.Height[2])
	local collapsed = rng:NextNumber() < district.Collapse
	if collapsed then
		-- a broken stump plus rubble you can climb
		h = math.max(6, math.floor(h * rng:NextNumber(0.2, 0.5)))
		part({ Name = "Rubble", Size = Vector3.new(footprint * 0.8, 3, footprint * 0.6), Position = Vector3.new(x + footprint * 0.2, GROUND_TOP + 1.5, z - footprint * 0.3),
			Color = district.Color, Material = Enum.Material.Concrete, Orientation = Vector3.new(0, rng:NextNumber(0, 90), rng:NextNumber(5, 20)) })
	end
	local body = part({ Name = "Tower", Size = Vector3.new(footprint, h, footprint), Position = Vector3.new(x, GROUND_TOP + h / 2, z),
		Color = district.Color, Material = Enum.Material.Concrete })
	if not collapsed and rng:NextNumber() < 0.7 then
		-- neon signage strip, the only light in most streets
		local y = GROUND_TOP + rng:NextNumber(6, h - 3)
		local strip = part({ Size = Vector3.new(footprint * 0.6, 0.6, 0.4), Position = Vector3.new(x, y, z - footprint / 2 - 0.2),
			Material = Enum.Material.Neon, Color = district.Neon, CanCollide = false })
		local light = Instance.new("PointLight")
		light.Color, light.Range, light.Brightness = district.Neon, 30, 1.2
		light.Parent = strip
	end
	if not collapsed then
		-- window panes on the street face: cheap, breakable, drop glass
		for k = 1, math.min(3, math.floor(h / 10)) do
			Destruction.SpawnProp("WindowPane", CFrame.new(x + (k - 2) * 8, GROUND_TOP + 4 + (k - 1) * 3, z - footprint / 2 - 0.3))
		end
	end
	if h > 24 and rng:NextNumber() < 0.5 then
		-- a walkable ledge partway up for verticality
		part({ Name = "Ledge", Size = Vector3.new(footprint + 6, 1, 4), Position = Vector3.new(x, GROUND_TOP + h * 0.5, z + footprint / 2 + 2), Color = district.Color, Material = Enum.Material.Metal })
	end
	return body
end

local function cache(district, position)
	local bundle = Items.Roll("Supply")
	local crate = Loot.Spawn(CFrame.new(position), bundle, { Label = "Cache", Action = "Open", Hold = 2, Lifetime = 1e9, Size = Vector3.new(3, 3, 3), Color = Color3.fromRGB(60, 70, 60) })
	if crate then
		crate.Anchored = true
		crate.Parent = folder
		CollectionService:AddTag(crate, "Cache")
		-- caches refill after a while so exploration stays rewarding
		crate.Destroying:Connect(function()
			task.delay(Config.City.CacheRespawn, function()
				if folder.Parent then
					cache(district, position)
				end
			end)
		end)
	end
end

-- A locked building: a box with a breach door of the district's tier and a vault cache inside.
local function lockup(district, position, tier)
	local w, h, dpth = 24, 12, 24
	local c = position
	part({ Name = "LockupFloor", Size = Vector3.new(w, 1, dpth), Position = c + Vector3.new(0, GROUND_TOP + 0.5, 0), Color = district.Color, Material = Enum.Material.Concrete })
	part({ Name = "LockupRoof", Size = Vector3.new(w, 1, dpth), Position = c + Vector3.new(0, GROUND_TOP + h, 0), Color = district.Color, Material = Enum.Material.Concrete })
	part({ Name = "LockupWall", Size = Vector3.new(w, h, 1), Position = c + Vector3.new(0, GROUND_TOP + h / 2, dpth / 2), Color = district.Color, Material = Enum.Material.Concrete })
	part({ Name = "LockupWall", Size = Vector3.new(1, h, dpth), Position = c + Vector3.new(w / 2, GROUND_TOP + h / 2, 0), Color = district.Color, Material = Enum.Material.Concrete })
	part({ Name = "LockupWall", Size = Vector3.new(1, h, dpth), Position = c + Vector3.new(-w / 2, GROUND_TOP + h / 2, 0), Color = district.Color, Material = Enum.Material.Concrete })
	-- front wall with an opening filled by the breach door
	local doorW, doorH = 8, 9
	part({ Name = "LockupWall", Size = Vector3.new((w - doorW) / 2, h, 1), Position = c + Vector3.new(-(doorW / 2 + (w - doorW) / 4), GROUND_TOP + h / 2, -dpth / 2), Color = district.Color, Material = Enum.Material.Concrete })
	part({ Name = "LockupWall", Size = Vector3.new((w - doorW) / 2, h, 1), Position = c + Vector3.new(doorW / 2 + (w - doorW) / 4, GROUND_TOP + h / 2, -dpth / 2), Color = district.Color, Material = Enum.Material.Concrete })
	part({ Name = "LockupWall", Size = Vector3.new(doorW, h - doorH, 1), Position = c + Vector3.new(0, GROUND_TOP + doorH + (h - doorH) / 2, -dpth / 2), Color = district.Color, Material = Enum.Material.Concrete })
	local breach = Destruction.SpawnBreach(tier, CFrame.new(c + Vector3.new(0, GROUND_TOP + doorH / 2, -dpth / 2)), Vector3.new(doorW, doorH, 1))
	local sign = part({ Size = Vector3.new(doorW, 1, 0.3), Position = c + Vector3.new(0, GROUND_TOP + doorH + 1, -dpth / 2 - 0.6), Material = Enum.Material.Neon, Color = district.Neon, CanCollide = false })
	sign:SetAttribute("Label", breach:GetAttribute("Label"))
	-- the prize: a vault cache and a supply cache, refilling like any cache
	local function vault(pos, tableName)
		local crate = Loot.Spawn(CFrame.new(pos), Items.Roll(tableName), { Label = "Vault Cache", Action = "Open", Hold = 2.5, Lifetime = 1e9, Size = Vector3.new(3.5, 3.5, 3.5), Color = Color3.fromRGB(120, 100, 40) })
		if crate then
			crate.Anchored = true
			crate.Parent = folder
			CollectionService:AddTag(crate, "Cache")
			crate.Destroying:Connect(function()
				task.delay(Config.City.CacheRespawn * 2, function()
					if folder.Parent then
						vault(pos, tableName)
					end
				end)
			end)
		end
	end
	vault(c + Vector3.new(-5, GROUND_TOP + 2.8, 6), "Vault")
	vault(c + Vector3.new(5, GROUND_TOP + 2.8, 6), "Supply")
	return breach
end

local STREET_PROPS = { "Streetlight", "StreetSign", "Crate", "Barrel", "FencePanel", "VendingMachine", "Terminal", "CarWreck", "Slab" }

-- The four corner quadrants between districts: unnamed outskirts of low ruins, wrecks and
-- rubble so the city reads as one continuous place instead of four islands.
local OUTSKIRTS = { Style = "Outskirts", Color = Color3.fromRGB(52, 50, 56), Neon = Color3.fromRGB(120, 120, 140), Height = { 6, 16 }, Collapse = 0.6 }
local function buildOutskirts()
	local inner, outer = 150, 620 -- stay clear of the Pit/armory and the district squares
	for _, sx in { -1, 1 } do
		for _, sz in { -1, 1 } do
			for i = 1, 14 do
				local x = sx * rng:NextNumber(inner, outer)
				local z = sz * rng:NextNumber(inner, outer)
				-- skip anything that lands inside a district square
				if not City.DistrictAt(Vector3.new(x, 0, z)) then
					tower(OUTSKIRTS, x, z, rng:NextNumber(14, 26))
					local propId = STREET_PROPS[rng:NextInteger(1, #STREET_PROPS)]
					Destruction.SpawnProp(propId, CFrame.new(x + rng:NextNumber(-20, 20), GROUND_TOP, z + rng:NextNumber(-20, 20)) * CFrame.Angles(0, rng:NextNumber(0, math.pi * 2), 0))
				end
			end
			-- a wrecked road between the quadrant's two districts
			for k = 1, 6 do
				local along = rng:NextNumber(inner, outer)
				Destruction.SpawnProp(if k % 2 == 0 then "CarWreck" else "Slab", CFrame.new(sx * along, GROUND_TOP, sz * rng:NextNumber(90, 130)) * CFrame.Angles(0, rng:NextNumber(0, math.pi * 2), 0))
				Destruction.SpawnProp(if k % 2 == 0 then "Barrel" else "Streetlight", CFrame.new(sx * rng:NextNumber(90, 130), GROUND_TOP, sz * along))
			end
		end
	end
end

-- The Crossroads: the city's heart, where the four districts' roads meet under a collapsed
-- interchange. A ring road, a fallen overpass on cracked pillars, the old city's obelisk, wrecks,
-- caches, and (Population) a standing pack: Medium danger, the first place every road leads.
local CROSSROADS = { Name = "The Crossroads", Danger = "Medium", Neon = Color3.fromRGB(255, 230, 120) }
City.Crossroads = CROSSROADS
local function buildCrossroads()
	local y = GROUND_TOP
	-- ring road
	local n = 36
	for i = 0, n - 1 do
		local a = (i + 0.5) / n * math.pi * 2
		local p = Vector3.new(math.cos(a) * 96, y + 0.1, math.sin(a) * 96)
		part({ Name = "RingRoad", Size = Vector3.new(2 * math.pi * 96 / n + 1, 0.3, 18), CFrame = CFrame.lookAt(p, Vector3.new(0, p.Y, 0)) * CFrame.Angles(0, math.pi / 2, 0), Color = Color3.fromRGB(52, 54, 60), Material = Enum.Material.Asphalt })
	end
	-- the obelisk at the centre: the old city's marker, lit from below
	part({ Name = "ObeliskBase", Size = Vector3.new(18, 3, 18), Position = Vector3.new(0, y + 1.5, 0), Color = Color3.fromRGB(70, 70, 78), Material = Enum.Material.Concrete })
	local obelisk = part({ Name = "Obelisk", Size = Vector3.new(5, 46, 5), Position = Vector3.new(0, y + 3 + 23, 0), Color = Color3.fromRGB(40, 40, 48), Material = Enum.Material.Slate })
	local seam = part({ Name = "ObeliskSeam", Size = Vector3.new(0.4, 40, 5.3), Position = Vector3.new(0, y + 3 + 22, 0), Color = CROSSROADS.Neon, Material = Enum.Material.Neon, CanCollide = false })
	local light = Instance.new("PointLight")
	light.Color, light.Range, light.Brightness = CROSSROADS.Neon, 70, 1.5
	light.Parent = seam
	obelisk:SetAttribute("District", CROSSROADS.Name)
	-- the fallen interchange: one span still up on pillars, one collapsed at an angle
	for _, sx in { -1, 1 } do
		for k = -2, 2 do
			part({ Name = "Pillar", Size = Vector3.new(4, 24, 4), Position = Vector3.new(sx * 60, y + 12, k * 28), Color = Color3.fromRGB(80, 78, 76), Material = Enum.Material.Concrete })
		end
	end
	part({ Name = "Overpass", Size = Vector3.new(14, 2, 130), Position = Vector3.new(-60, y + 25, 0), Color = Color3.fromRGB(64, 62, 60), Material = Enum.Material.Concrete })
	part({ Name = "OverpassFallen", Size = Vector3.new(14, 2, 70), CFrame = CFrame.new(60, y + 14, 20) * CFrame.Angles(-0.35, 0, 0.08), Color = Color3.fromRGB(64, 62, 60), Material = Enum.Material.Concrete })
	part({ Name = "OverpassStub", Size = Vector3.new(14, 2, 40), Position = Vector3.new(60, y + 25, -50), Color = Color3.fromRGB(64, 62, 60), Material = Enum.Material.Concrete })
	-- wrecks and rubble where the roads meet, caches under the span
	for i = 1, 10 do
		local a, r = i / 10 * math.pi * 2 + 0.3, rng:NextNumber(24, 80)
		local propId = ({ "CarWreck", "Slab", "Barrel", "Streetlight", "Crate" })[(i % 5) + 1]
		Destruction.SpawnProp(propId, CFrame.new(math.cos(a) * r, y, math.sin(a) * r) * CFrame.Angles(0, rng:NextNumber(0, math.pi * 2), 0))
	end
	cache(CROSSROADS, Vector3.new(-60, y + 1.5, 14))
	cache(CROSSROADS, Vector3.new(54, y + 1.5, -70))
	-- a spawn pad pair like the districts have
	for k = 1, 2 do
		local pad = part({ Name = "SpawnPad", Size = Vector3.new(6, 0.4, 6), Position = Vector3.new(k == 1 and -30 or 30, y + 0.2, 60), Material = Enum.Material.Neon, Color = CROSSROADS.Neon, Transparency = 0.6 })
		CollectionService:AddTag(pad, "CitySpawn")
	end
end

local function buildDistrict(district)
	local c, size, blocks = district.Center, district.Size, district.Blocks
	local pitch = size / blocks
	local footprint = pitch * 0.55
	local spots = {}
	for i = 0, blocks - 1 do
		for j = 0, blocks - 1 do
			local x = c.X - size / 2 + pitch * (i + 0.5)
			local z = c.Z - size / 2 + pitch * (j + 0.5)
			-- leave a plaza in the middle of each district
			local mid = (blocks - 1) / 2
			if math.abs(i - mid) < 0.6 and math.abs(j - mid) < 0.6 then
				continue
			end
			tower(district, x, z, footprint)
			table.insert(spots, Vector3.new(x + footprint / 2 + 3, GROUND_TOP + 1.5, z + footprint / 2 + 3))
			-- street furniture on the block corners: every one of these is breakable salvage
			local corner = Vector3.new(x - footprint / 2 - 4, GROUND_TOP, z - footprint / 2 - 4)
			Destruction.SpawnProp("Streetlight", CFrame.new(corner))
			for k = 1, 2 do
				local propId = STREET_PROPS[rng:NextInteger(1, #STREET_PROPS)]
				local pos = Vector3.new(x + rng:NextNumber(-pitch / 2 + 4, pitch / 2 - 4), GROUND_TOP, z + footprint / 2 + 4 + k * 4)
				Destruction.SpawnProp(propId, CFrame.new(pos) * CFrame.Angles(0, rng:NextNumber(0, math.pi * 2), 0))
			end
		end
	end
	Clutter.Wires(Clutter.Rng, folder)
	-- locked buildings at the district edge (tier by danger); Corp Plaza also keeps a Sealed one
	lockup(district, Vector3.new(c.X - size / 2 + 20, 0, c.Z + size / 2 - 20), district.Lockup or "Weak")
	if district.Sealed then
		lockup(district, Vector3.new(c.X + size / 2 - 20, 0, c.Z + size / 2 - 20), "Sealed")
	end
	for _ = 1, math.min(district.Caches, #spots) do
		local idx = rng:NextInteger(1, #spots)
		cache(district, table.remove(spots, idx))
	end
	-- district marker: a tall neon pylon in the plaza so players can navigate by sight
	local pylon = part({ Name = "Pylon", Size = Vector3.new(2, 60, 2), Position = Vector3.new(c.X, GROUND_TOP + 30, c.Z), Material = Enum.Material.Neon, Color = district.Neon, CanCollide = false })
	local light = Instance.new("PointLight")
	light.Color, light.Range, light.Brightness = district.Neon, 60, 2
	light.Parent = pylon
	pylon:SetAttribute("District", district.Name)
	-- open-world spawn pads near the plaza
	for k = 1, 2 do
		local pad = part({ Name = "SpawnPad", Size = Vector3.new(6, 0.4, 6), Position = Vector3.new(c.X + (k == 1 and -18 or 18), GROUND_TOP + 0.2, c.Z), Material = Enum.Material.Neon, Color = district.Neon, Transparency = 0.6 })
		CollectionService:AddTag(pad, "CitySpawn")
	end
end

-- The Crossroads counts as a district for banners and population (radius 110 around the origin).
local CROSSROADS_RADIUS = 110
function City.DistrictAt(position)
	local pocket = MegaShared.PocketAt(position)
	if pocket then
		return pocket
	end
	if Vector3.new(position.X, 0, position.Z).Magnitude <= CROSSROADS_RADIUS then
		return CROSSROADS
	end
	for _, d in City.Districts do
		if math.abs(position.X - d.Center.X) <= d.Size / 2 and math.abs(position.Z - d.Center.Z) <= d.Size / 2 then
			return d
		end
	end
	return nil
end

function City.GetDistrict(name)
	for _, d in City.Districts do
		if d.Name == name then
			return d
		end
	end
	return nil
end

local current = {} -- [player] = district name
local visited = {} -- [player] = { [name] = true }, reset on death by Lifecycle

function City.ResetVisits(player)
	visited[player] = nil
	current[player] = nil
end

-- The look of the megacity: late night, dense haze that neon cuts through, a little bloom, cold grade.
function City.Atmosphere()
	local Lighting = game:GetService("Lighting")
	Lighting.ClockTime = 22.5
	Lighting.Brightness = 1.1
	Lighting.Ambient, Lighting.OutdoorAmbient = Color3.fromRGB(38, 36, 62), Color3.fromRGB(42, 40, 70)
	Lighting.FogEnd, Lighting.FogColor = 1400, Color3.fromRGB(26, 22, 44)
	if not Lighting:FindFirstChildOfClass("Atmosphere") then
		local atmo = Instance.new("Atmosphere")
		atmo.Density, atmo.Offset, atmo.Glare, atmo.Haze = 0.42, 0.35, 0.25, 2.2
		atmo.Color, atmo.Decay = Color3.fromRGB(120, 90, 160), Color3.fromRGB(60, 40, 90)
		atmo.Parent = Lighting
	end
	if not Lighting:FindFirstChild("CityBloom") then
		local bloom = Instance.new("BloomEffect")
		local B = Config.Glow.Bloom -- softer since 2026-12-22 ("all the neon is too bright")
		bloom.Name, bloom.Intensity, bloom.Size, bloom.Threshold = "CityBloom", B.Intensity, B.Size, B.Threshold
		bloom.Parent = Lighting
	end
	if not Lighting:FindFirstChild("CityGrade") then
		local cc = Instance.new("ColorCorrectionEffect")
		cc.Name, cc.Contrast, cc.Saturation, cc.TintColor = "CityGrade", 0.12, -0.08, Color3.fromRGB(225, 235, 255)
		cc.Parent = Lighting
	end
	-- distance falls softly out of focus (only far away: aiming and fighting range stay sharp), the way a real lens
	-- and a film camera read a city in haze
	if not Lighting:FindFirstChild("CityDepth") then
		local dof = Instance.new("DepthOfFieldEffect")
		dof.Name, dof.FarIntensity, dof.NearIntensity, dof.FocusDistance, dof.InFocusRadius = "CityDepth", 0.14, 0, 180, 160
		dof.Parent = Lighting
	end
end

-- Loads every world model at once before anything is built (one at a time this cost most of the
-- server's startup; the Front cut its own from ~20 s to ~2 s the same way).
local function preloadModels()
	local ids = {}
	local function collect(t)
		for _, v in t do
			if type(v) == "number" and v > 1e8 then
				ids[v] = true
			elseif type(v) == "table" then
				collect(v)
			end
		end
	end
	for _, group in { "Props", "Clutter", "Chunks", "Buildings", "Frontier", "Industry", "Loot", "Compound", "Hideout", "Weapons", "Worn" } do
		if type(Assets[group]) == "table" then
			collect(Assets[group])
		end
	end
	local pending, total = 0, 0
	for id in ids do
		pending += 1
		total += 1
		task.spawn(function()
			pcall(ModelAssets.Template, id)
			pending -= 1
		end)
	end
	local t0 = os.clock()
	while pending > 0 and os.clock() - t0 < 30 do
		task.wait(0.05)
	end
	print(("[City] preloaded %d models in %.1fs"):format(total - pending, os.clock() - t0))
end

function City.Init()
	preloadModels()
	City.Atmosphere()
	folder = Instance.new("Folder")
	folder.Name = "City"
	folder.Parent = workspace
	-- ground large enough for all districts (the arena adds its own slab in the middle)
	part({ Name = "CityGround", Size = Vector3.new(1400, 4, 1400), Position = Vector3.new(0, 0, 0), Color = Color3.fromRGB(42, 44, 50), Material = Enum.Material.Asphalt })
	for _, district in City.Districts do
		if not district.Outer then
			buildDistrict(district)
		end
	end
	buildOutskirts()
	buildCrossroads()
	Megacity.Build(folder, { cache = cache, lockup = lockup, tower = tower })
	Clutter.Wires(Clutter.Rng, folder)

	-- district banners (1 Hz; cheap)
	task.spawn(function()
		while true do
			task.wait(1)
			for _, player in Players:GetPlayers() do
				local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
				if root then
					local d = City.DistrictAt(root.Position)
					local name = d and d.Name
					if name ~= current[player] then
						current[player] = name
						if d then
							Remotes.Announce:FireClient(player, ("%s  -  danger: %s"):format(d.Name, d.Danger), "District")
							visited[player] = visited[player] or {}
							if not visited[player][name] then
								visited[player][name] = true
								Quests.Progress(player, "explore", "District", 1)
							end
							City.Entered:Fire(player, name)
						end
					end
				end
			end
		end
	end)
	Players.PlayerRemoving:Connect(function(player)
		current[player], visited[player] = nil, nil
	end)
end

return City
