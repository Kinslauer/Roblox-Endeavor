-- The lift street (docs/prompts/endeavor-street-mission.md; Andy 2026-12-09/10: "Run the prompt and upgrade the game").
-- One street of the core cut off from the rest behind barricades, held by sentries because a Line 9 freight lift comes
-- up on it (docs/LORE.md). It is night after rain there, always. A conduit slips in through a gap in a barricade in
-- the Transit Hub; the level itself stands off the map at Config.Street.Origin, built by script like the barrens.
--
-- Route (local +Z): the north barricade and its fuse box -> ~400 studs of approach between arcaded blocks, dead
-- traffic every 30 or so -> a wide transit junction jammed with a stalled bus, a pile of cabs and two burned-out
-- carriers -> the corner shop (shutters half down) -> out its back into the alley -> the back stairs -> the roof.
-- Nothing explains itself: the lift, its crates and where the sentries stand say why they are here.
--   * The fuse box (X "Cut") puts out every lamp, window and sign on circuit "Street". The lift has its own feed.
--     In the dark the sentries' torches come on; the one with the shortest walk goes to fix it (Stealth.Breaker).
--     The level's attribute PowerOn follows the box.
--   * Once the alarm is up the sentries fight with their guns from cover (server/Gunners.lua).
--   * Three freight-lift cabs along the way: passing one lights its red lamp. Dying in the street is a reboot in the
--     last cab passed (or at the gap), with the kit (Lifecycle asks Street.Caught / Street.SpawnCFrame).
--   * Health comes back after Config.Street.Regen.Calm seconds unhurt, never while a bleed is open.
--   * The roof's locked stash (hold X "Force"): the Broker's contract "Street" is done; the pay rides with the body
--     until it is home (server/Builds), as every contract's does.
-- The hour (Cycle.Run -> Street.Reset) puts the street back: lights, sentries, the stash, the glass.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage.Shared
local Config = require(Shared.Config)
local Assets = require(Shared.Assets)
local Items = require(Shared.Items)
local Remotes = require(Shared.Remotes)
local Stealth = require(script.Parent.Stealth)
local Loot = require(script.Parent.Loot)
local Gunners = require(script.Parent.Gunners)
local Inventory = require(script.Parent.Inventory)
local PlayerData = require(script.Parent.Common.PlayerData)
local ModelAssets = require(script.Parent.Common.ModelAssets)

local C = Config.Street
local Street = {}

local ASPHALT = Color3.fromRGB(30, 30, 34)
local WALK = Color3.fromRGB(56, 56, 60)
local CURB = Color3.fromRGB(78, 76, 74)
local DARK = Color3.fromRGB(24, 24, 28)
local STEEL = Color3.fromRGB(62, 66, 72)
local RUST = Color3.fromRGB(86, 56, 40)
local BURNT = Color3.fromRGB(34, 30, 28)
local HAZARD = Color3.fromRGB(216, 166, 26)
local SODIUM = Color3.fromRGB(255, 170, 92)
local LED = Color3.fromRGB(200, 220, 255)
local RED = Color3.fromRGB(255, 46, 36)
local PUDDLE = Color3.fromRGB(16, 20, 26)
local FACADES = { Color3.fromRGB(58, 58, 66), Color3.fromRGB(66, 60, 56), Color3.fromRGB(48, 52, 60), Color3.fromRGB(72, 70, 70), Color3.fromRGB(54, 50, 52) }
local NEONS = {
	Color3.fromRGB(255, 60, 170),
	Color3.fromRGB(0, 220, 255),
	Color3.fromRGB(255, 176, 40),
	Color3.fromRGB(120, 255, 140),
	Color3.fromRGB(255, 80, 60),
	Color3.fromRGB(170, 120, 255),
}
-- signs name places and goods, never a corporation (the prompt's open question 2 stays open)
local GOODS = {
	"NOODLES",
	"PARTS . REPAIR",
	"PAWN",
	"CELLS . CHARGE",
	"SOY . RICE",
	"CLINIC . NIGHT",
	"OPTICS",
	"LAUNDRY",
	"TEA",
	"SCRAP BOUGHT",
	"KEYS CUT",
	"DUMPLINGS",
	"WIRE . CABLE",
	"BEDS . HOUR",
}

local level -- everything built: { Model, Origin, Lamps, Cabs, Guards, GuardSpecs, Covers, Breaker, Stash, ... }
local entry -- the gap in the city: { Model, Prompt, Out = CFrame }
local inside = {} -- player -> true
local checkpoint = {} -- player -> index of the last cab passed (0 = the gap)
local rebooting = {} -- player -> true from a caught death to the new body
local lastHurt = {} -- player -> os.clock() of the last wound
local rng = Random.new(91)

-- ===== building helpers =====
local function box(parent, name, cf, size, material, color, opts)
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.Size = size
	p.CFrame = cf
	p.Material = material or Enum.Material.Concrete
	p.Color = color or WALK
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	if opts then
		if opts.NoCollide then p.CanCollide = false end
		if opts.Transparency then p.Transparency = opts.Transparency end
		if opts.Reflectance then p.Reflectance = opts.Reflectance end
		if opts.Shape then p.Shape = opts.Shape end
	end
	p.Parent = parent
	return p
end

local function sign(part, face, text, color, pps, font)
	local gui = Instance.new("SurfaceGui")
	gui.Face = face
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = pps or 48
	gui.LightInfluence = 0
	gui.Parent = part
	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.Text = text
	label.Font = font or Enum.Font.Michroma
	label.TextScaled = true
	label.TextColor3 = color or Color3.fromRGB(214, 220, 226)
	label.Parent = gui
	return label
end

local function prompt(parent, action, hold, distance)
	local pr = Instance.new("ProximityPrompt")
	pr.ObjectText, pr.ActionText = "", action
	pr.KeyboardKeyCode = Enum.KeyCode.X
	pr.HoldDuration, pr.MaxActivationDistance, pr.RequiresLineOfSight = hold, distance or 8, false
	pr.Parent = parent
	return pr
end

-- A model from the kit, sat on the ground at `cf` (its lowest point on the ground), or nil.
local function kit(id, cf, name, parent)
	if not id or id == 0 then return nil end
	local ok, model = pcall(ModelAssets.Spawn, id, cf, name, parent)
	if not (ok and model) then return nil end
	local bcf, bsize = model:GetBoundingBox()
	local bottom = bcf.Position.Y - bsize.Y / 2
	model:PivotTo(model:GetPivot() + Vector3.new(0, cf.Position.Y - bottom, 0))
	return model
end

local function pick(list) return list[rng:NextInteger(1, #list)] end

-- ===== the level =====
local function build()
	local O = C.Origin
	local model = Instance.new("Model")
	model.Name = "LiftStreet"
	model:SetAttribute("Ambient", C.Ambient)
	model:SetAttribute("PowerOn", true)
	local L = {
		Model = model,
		Origin = O,
		Lamps = {},
		Flicker = {},
		Cabs = {},
		Guards = {},
		GuardSpecs = {},
		Covers = { Ground = {}, Shop1 = {}, Shop2 = {}, Roof = {} },
		Glass = {},
		Puddles = {},
		Parts = 0,
	}
	local function at(x, y, z) return O + Vector3.new(x, y, z) end
	local function block(name, x0, x1, y0, y1, z0, z1, material, color, opts)
		return box(
			model,
			name,
			CFrame.new(at((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)),
			Vector3.new(math.abs(x1 - x0), math.abs(y1 - y0), math.abs(z1 - z0)),
			material,
			color,
			opts
		)
	end
	local function cover(group, x, z, y) table.insert(L.Covers[group], at(x, y or 0, z)) end
	-- a light on the street's circuit (or its own: the lift's feed); `kind` "Spot" points down
	local function light(part, kind, range, brightness, color, shadows, circuit, opts)
		part:SetAttribute("Circuit", circuit or "Street")
		part:SetAttribute("Lit", true)
		if opts and opts.Unbreakable then part:SetAttribute("Unbreakable", true) end
		if range and range > 0 then
			local l = Instance.new(if kind == "Spot" then "SpotLight" elseif kind == "Surface" then "SurfaceLight" else "PointLight")
			l.Range, l.Brightness, l.Color, l.Shadows = range, brightness or 1, color, shadows == true
			if kind == "Spot" or kind == "Surface" then
				l.Face, l.Angle = (opts and opts.Face) or Enum.NormalId.Bottom, (opts and opts.Angle) or 120
			end
			-- opts.Tilt: the light hangs on an attachment turned by this CFrame (a wash aimed up a wall)
			if opts and opts.Tilt then
				local a = Instance.new("Attachment")
				a.Name = "LightAim"
				a.CFrame = opts.Tilt
				a.Parent = part
				l.Parent = a
			else
				l.Parent = part
			end
		end
		CollectionService:AddTag(part, "StealthLight")
		table.insert(L.Lamps, part)
		return part
	end
	local function glass(part)
		part:SetAttribute("Shatter", true)
		table.insert(L.Glass, { Part = part, Transparency = part.Transparency, CanCollide = part.CanCollide })
		return part
	end

	-- ground: the street, its curbs and sidewalks, the junction, a slab under it all
	block("Ground", -90, 90, -4, -0.6, -40, 580, Enum.Material.Concrete, DARK)
	block("Road", -14, 14, -0.6, 0, -30, 437, Enum.Material.Asphalt, ASPHALT)
	block("JunctionRoad", -75, 75, -0.6, 0, 437, 505, Enum.Material.Asphalt, ASPHALT)
	block("SouthRoad", -14, 14, -0.6, 0, 505, 552, Enum.Material.Asphalt, ASPHALT)
	for _, s in { -1, 1 } do
		block("Sidewalk", s * 14, s * 25, -0.6, 0.5, -30, 437, Enum.Material.Concrete, WALK)
		block("Curb", s * 13.6, s * 14.2, -0.6, 0.55, -30, 437, Enum.Material.Concrete, CURB)
		block("SouthWalk", s * 14, s * 25, -0.6, 0.5, 505, 552, Enum.Material.Concrete, WALK)
	end
	-- lane marks, worn
	for z = -20, 430, 24 do
		if rng:NextNumber() < 0.8 then
			block("LaneMark", -0.25, 0.25, 0, 0.03, z, z + 10, Enum.Material.SmoothPlastic, Color3.fromRGB(150, 140, 110), { NoCollide = true })
		end
	end
	for x = -60, 60, 8 do
		block("Crossing", x - 1.5, x + 1.5, 0, 0.03, 431, 435, Enum.Material.SmoothPlastic, Color3.fromRGB(140, 140, 136), { NoCollide = true })
	end
	-- puddles: wet black glass the lamps and signs shine in
	local function puddle(x, z, w, d)
		local p = block(
			"Puddle",
			x - w / 2,
			x + w / 2,
			0,
			0.06,
			z - d / 2,
			z + d / 2,
			Enum.Material.Glass,
			PUDDLE,
			{ NoCollide = true, Reflectance = 0.32, Transparency = 0.15 }
		)
		p:SetAttribute("Puddle", true)
		table.insert(L.Puddles, p)
		return p
	end
	for _ = 1, 26 do
		puddle(rng:NextNumber(-12, 12), rng:NextNumber(-10, 425), rng:NextNumber(3, 9), rng:NextNumber(3, 12))
	end
	for _ = 1, 14 do
		puddle(rng:NextNumber(-65, 65), rng:NextNumber(440, 500), rng:NextNumber(4, 10), rng:NextNumber(3, 9))
	end
	-- trash and grates along the curbs: nothing flat and clean
	for z = -20, 430, 9 do
		for _, s in { -1, 1 } do
			local r = rng:NextNumber()
			if r < 0.18 then
				block("Grate", s * 12.4, s * 13.6, 0, 0.05, z, z + 2.4, Enum.Material.DiamondPlate, Color3.fromRGB(40, 40, 42), { NoCollide = true })
			elseif r < 0.42 then
				local w = rng:NextNumber(0.6, 1.6)
				box(
					model,
					"Trash",
					CFrame.new(at(s * rng:NextNumber(15, 20), 0.5 + w / 4, z)) * CFrame.Angles(0, rng:NextNumber(0, 3), 0),
					Vector3.new(w, w / 2, w * 1.3),
					Enum.Material.Fabric,
					pick({ Color3.fromRGB(30, 34, 30), Color3.fromRGB(40, 36, 30), Color3.fromRGB(26, 26, 32) }),
					{ NoCollide = true }
				)
			elseif r < 0.5 then
				block(
					"OilStain",
					s * 11,
					s * 7,
					0,
					0.02,
					z,
					z + rng:NextNumber(3, 6),
					Enum.Material.SmoothPlastic,
					Color3.fromRGB(14, 14, 16),
					{ NoCollide = true, Reflectance = 0.2 }
				)
			end
		end
	end

	-- the blocks either side of the approach: an arcade over the sidewalk, storefronts set back under it, floors of
	-- dark windows above with a few still lit, a sign over every other shop
	local signs = 0
	local function facade(s, z0, z1, height)
		local color = pick(FACADES)
		local depth = 38
		-- the body above the arcade, flush with the sidewalk's edge
		block("Block", s * 25, s * (25 + depth), 0.5, height, z0, z1, Enum.Material.Concrete, color)
		block("Upper", s * 21, s * 25, 11, height, z0, z1, Enum.Material.Concrete, color)
		block("Soffit", s * 14.8, s * 21, 10.4, 11, z0, z1, Enum.Material.Concrete, DARK)
		block("Fascia", s * 14.6, s * 15.2, 10.4, 12.4, z0, z1, Enum.Material.Metal, Color3.fromRGB(44, 44, 48))
		-- pillars of the arcade (cover in the dark)
		for z = z0 + 5, z1 - 4, 12 do
			block("Pillar", s * 15.2, s * 16.6, 0.5, 10.4, z - 0.7, z + 0.7, Enum.Material.Concrete, color:Lerp(DARK, 0.3))
			cover("Ground", s * 16, z - 2.4)
			cover("Ground", s * 16, z + 2.4)
		end
		-- storefronts: shutter or dark glass, a recessed door
		local z = z0 + 1
		local lastSigned = false
		while z < z1 - 6 do
			local w = math.min(rng:NextNumber(9, 15), z1 - 1 - z)
			if rng:NextNumber() < 0.5 then
				local sh =
					block("Shutter", s * 24.6, s * 24.9, 0.5, rng:NextNumber(5.5, 9.8), z, z + w, Enum.Material.CorrodedMetal, Color3.fromRGB(78, 74, 70))
				sh:SetAttribute("Surface", "Metal")
			else
				glass(block("Shopfront", s * 24.7, s * 24.9, 1.4, 9.4, z, z + w, Enum.Material.Glass, Color3.fromRGB(22, 26, 30), { Transparency = 0.25 }))
				block("Sill", s * 24.4, s * 25, 0.5, 1.4, z, z + w, Enum.Material.Metal, STEEL)
			end
			-- signs light the street (Andy, 2026-12-11): each throws its colour onto the road, the walk under the arcade and
			-- the wall above; a shop beside a signed one is mostly left dark, so pools of colour alternate with shadow
			if rng:NextNumber() < (if lastSigned then C.Signs.AfterLit else C.Signs.AfterDark) and signs < C.Signs.Max then
				signs += 1
				local neon = pick(NEONS)
				local sp = block("Sign", s * 14.9, s * 14.5, 10.8, 12.0, z + 1, z + w - 1, Enum.Material.Neon, neon)
				local face = if s < 0 then Enum.NormalId.Right else Enum.NormalId.Left
				sign(sp, face, pick(GOODS), Color3.fromRGB(16, 16, 20), 40)
				local L2 = C.Signs
				light(sp, "Surface", L2.Road.Range, L2.Road.Brightness, neon, false, nil, { Face = face, Angle = L2.Road.Angle })
				light(sp, "Point", L2.Walk.Range, L2.Walk.Brightness, neon, false)
				-- the wash: up from the sign's top, leaning back onto the block's face (the part's +X is the road side
				-- on the east, so the lean flips with the side)
				light(sp, "Spot", L2.Wash.Range, L2.Wash.Brightness, neon, false, nil, {
					Face = Enum.NormalId.Top,
					Angle = L2.Wash.Angle,
					Tilt = CFrame.new(0, 0.6, 0) * CFrame.Angles(0, 0, -s * math.rad(L2.Wash.Lean)),
				})
				lastSigned = true
				-- the sign in the wet road
				puddle(s * rng:NextNumber(8, 12.5), z + w / 2, 4, w * 0.6)
				if rng:NextNumber() < 0.12 then table.insert(L.Flicker, sp) end
			else
				lastSigned = false
			end
			z += w + 1
		end
		-- windows: a dark glass band a floor, and a few lit ones (on the street's circuit: the cut puts them out too)
		for y = 15, height - 5, 9 do
			block(
				"WindowBand",
				s * 20.85,
				s * 21.05,
				y,
				y + 4,
				z0 + 1,
				z1 - 1,
				Enum.Material.Glass,
				Color3.fromRGB(18, 20, 26),
				{ Transparency = 0.05, Reflectance = 0.15 }
			)
			for wz = z0 + 3, z1 - 5, 6.5 do
				if rng:NextNumber() < 0.11 then
					local warm = rng:NextNumber() < 0.6
					light(
						block(
							"LitWindow",
							s * 20.7,
							s * 20.9,
							y + 0.3,
							y + 3.7,
							wz,
							wz + 3.6,
							Enum.Material.Neon,
							if warm then Color3.fromRGB(255, 196, 130) else Color3.fromRGB(170, 200, 255)
						),
						nil
					)
				end
			end
		end
		-- cable runs and a drainpipe on the face
		block("Cable", s * 20.8, s * 21, 13.6, 13.9, z0, z1, Enum.Material.Metal, DARK, { NoCollide = true })
		block("Drain", s * 20.6, s * 21, 11, height, z1 - 1.2, z1 - 0.6, Enum.Material.CorrodedMetal, RUST, { NoCollide = true })
	end
	-- the east side leaves a freight bay open at Z 163..177 for the first lift cab
	for _, s in { -1, 1 } do
		local runs = if s > 0 then { { -30, 163 }, { 177, 437 } } else { { -30, 437 } }
		for _, run in runs do
			local z = run[1]
			while z < run[2] do
				local len = math.min(rng:NextNumber(34, 66), run[2] - z)
				if run[2] - z - len < 20 then len = run[2] - z end
				facade(s, z, z + len, rng:NextNumber(30, 78))
				z += len
			end
		end
	end
	block("BayFloor", 25, 44, -0.6, 0.5, 163, 177, Enum.Material.Concrete, Color3.fromRGB(46, 46, 48))
	block("BayBack", 44, 46, 0.5, 30, 163, 177, Enum.Material.Concrete, DARK)

	-- street lamps every ~75 studs a side, staggered: sodium on the west, cold LED on the east; two dead, two failing
	local lampIndex = 0
	local function streetLamp(s, z)
		lampIndex += 1
		local x = s * 15.6
		box(
			model,
			"LampPole",
			CFrame.new(at(x, 9.5, z)) * CFrame.Angles(0, 0, math.pi / 2),
			Vector3.new(18, 0.7, 0.7),
			Enum.Material.Metal,
			STEEL,
			{ Shape = Enum.PartType.Cylinder }
		)
		block("LampArm", x - s * 0.2, x - s * 4.4, 18, 18.5, z - 0.25, z + 0.25, Enum.Material.Metal, STEEL)
		local color = if s < 0 then SODIUM else LED
		local head = block("LampHead", x - s * 3.2, x - s * 5.4, 17.6, 18.1, z - 0.8, z + 0.8, Enum.Material.Neon, color)
		light(head, "Spot", 42, 2.4, color, true)
		if lampIndex == 4 or lampIndex == 9 then
			head:SetAttribute("Dead", true) -- dead long before tonight
			head:SetAttribute("Broken", true)
			Stealth.ApplyLight(head)
		elseif lampIndex == 2 or lampIndex == 7 then
			table.insert(L.Flicker, head)
		end
		puddle(x - s * 4.3, z + rng:NextNumber(-3, 3), 6, 5)
	end
	for i = 0, 5 do
		streetLamp(-1, 20 + i * 75)
		streetLamp(1, 58 + i * 75)
	end

	-- the north barricade: welded car hulks, slag drums, chain-link and scrap plate, and the gap the conduit came in by
	local function hulk(cf, name, color)
		local m = kit(Assets.Props.CarWreck and Assets.Props.CarWreck.C, cf, name or "Hulk", model)
		if m then return m end
		local holder = Instance.new("Model")
		holder.Name = name or "Hulk"
		local body = box(holder, "Body", cf * CFrame.new(0, 1.6, 0), Vector3.new(6, 2.6, 13), Enum.Material.CorrodedMetal, color or BURNT)
		box(holder, "Cabin", cf * CFrame.new(0, 3.7, -0.5), Vector3.new(5.4, 1.8, 6.5), Enum.Material.CorrodedMetal, (color or BURNT):Lerp(DARK, 0.3))
		glass(
			box(
				holder,
				"Windscreen",
				cf * CFrame.new(0, 3.7, -3.85) * CFrame.Angles(math.rad(-25), 0, 0),
				Vector3.new(5, 1.8, 0.15),
				Enum.Material.Glass,
				Color3.fromRGB(40, 46, 50),
				{ Transparency = 0.35 }
			)
		)
		for _, w in { { -3, -4 }, { 3, -4 }, { -3, 4 }, { 3, 4 } } do
			local tyre = box(
				holder,
				"Tyre",
				cf * CFrame.new(w[1], 1, w[2]),
				Vector3.new(0.9, 2, 2),
				Enum.Material.Rubber,
				Color3.fromRGB(20, 20, 20),
				{ Shape = Enum.PartType.Cylinder }
			)
			tyre:SetAttribute("Surface", "Rubber")
		end
		body:SetAttribute("Surface", "Metal")
		holder.PrimaryPart = body
		holder.Parent = model
		return holder
	end
	local function drums(x, z, n)
		for i = 1, n do
			local a = rng:NextNumber(0, math.pi * 2)
			local d = box(
				model,
				"Drum",
				CFrame.new(at(x + math.cos(a) * i * 0.9, 1.9, z + math.sin(a) * i * 0.9)),
				Vector3.new(3.4, 2.8, 2.8),
				Enum.Material.CorrodedMetal,
				pick({ RUST, Color3.fromRGB(60, 70, 54), Color3.fromRGB(70, 40, 34) }),
				{ Shape = Enum.PartType.Cylinder }
			)
			d.CFrame = d.CFrame * CFrame.Angles(0, 0, math.pi / 2)
			d:SetAttribute("Surface", "Metal")
		end
		cover("Ground", x, z - 4)
		cover("Ground", x, z + 4)
	end
	local function barricade(x0, z0, x1, z1, gapAt)
		local a, b = at(x0, 0, z0), at(x1, 0, z1)
		local along = (b - a)
		local len = along.Magnitude
		local dir = along.Unit
		local t = 0
		while t < len - 4 do
			local mid = a + dir * (t + 7.75) -- a hulk is 15.4 long since the cars came to real size (2026-12-11)
			if not (gapAt and math.abs(t + 7.75 - gapAt) < 8.5) then
				local cf = CFrame.lookAt(mid, mid + dir) * CFrame.Angles(0, rng:NextNumber(-0.15, 0.15), 0)
				hulk(cf, "Barricade")
				box(
					model,
					"Plate",
					CFrame.lookAt(mid + Vector3.new(0, 7.6, 0), mid + dir + Vector3.new(0, 7.6, 0)) * CFrame.Angles(0, 0, rng:NextNumber(-0.08, 0.08)),
					Vector3.new(0.4, 4.5, 12),
					Enum.Material.CorrodedMetal,
					pick({ RUST, STEEL, Color3.fromRGB(70, 66, 60) })
				)
			end
			t += 15.5
		end
		-- the barricade cannot be climbed or jumped
		local wall = box(
			model,
			"BarricadeWall",
			CFrame.lookAt((a + b) / 2 + Vector3.new(0, 20, 0), (a + b) / 2 + Vector3.new(0, 20, 0) + dir),
			Vector3.new(2, 40, len),
			Enum.Material.SmoothPlastic,
			DARK,
			{ Transparency = 1 }
		)
		wall.Name = "BarricadeWall"
		-- chain-link above the hulks
		local fence = box(
			model,
			"ChainLink",
			CFrame.lookAt((a + b) / 2 + Vector3.new(0, 11, 0), (a + b) / 2 + Vector3.new(0, 11, 0) + dir),
			Vector3.new(0.1, 6, len),
			Enum.Material.DiamondPlate,
			Color3.fromRGB(90, 92, 96),
			{ Transparency = 0.6, NoCollide = true }
		)
		fence.Name = "ChainLink"
	end
	barricade(-25, -3, 25, -3, 25)
	drums(-9, 4, 4)
	-- the gap: a hung plate to slip past
	local gapPlate = block("GapPlate", -1.8, 1.8, 0, 7.5, -3.6, -3.3, Enum.Material.CorrodedMetal, RUST)
	L.GapPrompt = prompt(gapPlate, "Slip through", C.SlipHold, 8)
	L.Arrive = CFrame.lookAt(at(0, 3, 6), at(0, 3, 30))

	-- the fuse box on the west arcade wall beside the barricade
	local breaker = block("Breaker", -24.4, -23.6, 2.6, 6.4, 13, 15.6, Enum.Material.Metal, Color3.fromRGB(108, 110, 102))
	breaker:SetAttribute("Circuit", "Street")
	breaker:SetAttribute("Takedown", "Panel")
	breaker:SetAttribute("Stand", at(-21.6, 3, 14.3))
	CollectionService:AddTag(breaker, "Breaker")
	CollectionService:AddTag(breaker, "TakedownSpot")
	block("BreakerStripe", -23.62, -23.5, 5.6, 6, 13.1, 15.5, Enum.Material.Neon, HAZARD, { NoCollide = true })
	block("BreakerConduit", -24.6, -24.2, 6.4, 10.4, 14.1, 14.5, Enum.Material.Metal, DARK, { NoCollide = true })
	sign(
		block("BreakerPlate", -23.62, -23.55, 3.2, 3.9, 13.4, 15.2, Enum.Material.Metal, Color3.fromRGB(30, 30, 30), { NoCollide = true }),
		Enum.NormalId.Right,
		"CIRCUIT 4 . STREET",
		HAZARD,
		60
	)
	L.Breaker = breaker
	L.BreakerPrompt = prompt(breaker, "Cut", 0.6, 7)

	-- dead traffic down the approach: cover every 25-35 studs
	local function car(x, z, yaw, name)
		local cf = CFrame.new(at(x, 0, z)) * CFrame.Angles(0, yaw, 0)
		hulk(cf, name or "Wreck", pick({ BURNT, Color3.fromRGB(60, 44, 40), Color3.fromRGB(40, 48, 56), Color3.fromRGB(70, 64, 40) }))
		local look = cf.LookVector
		for _, d in { -9, 9 } do
			local p = at(x, 0, z) + look * d
			cover("Ground", p.X - O.X, p.Z - O.Z)
		end
		cover("Ground", x + 5, z)
		cover("Ground", x - 5, z)
	end
	car(6, 38, math.rad(20), "Autocab")
	drums(-10, 70, 3)
	car(-5, 100, math.rad(-30), "Autocab")
	-- the freight hauler on its side
	local hauler = kit(
		Assets.Front and Assets.Front.Truck and Assets.Front.Truck.B,
		CFrame.new(at(3, 0, 136)) * CFrame.Angles(0, math.rad(8), math.rad(90)),
		"Hauler",
		model
	)
	if not hauler then
		block("Hauler", -2, 8, 0, 6.5, 124, 150, Enum.Material.CorrodedMetal, Color3.fromRGB(70, 74, 62))
		block("HaulerCab", -2, 8, 0, 5.5, 150, 157, Enum.Material.CorrodedMetal, Color3.fromRGB(80, 50, 40))
	end
	for _, p in { { -5, 132 }, { -5, 146 }, { 11, 132 }, { 11, 146 }, { 3, 120 }, { 3, 160 } } do
		cover("Ground", p[1], p[2])
	end
	car(10, 172, math.rad(160), "Burned car")
	-- a collapsed awning from the east block down onto the road
	local aw = box(
		model,
		"Awning",
		CFrame.new(at(13, 5.2, 205)) * CFrame.Angles(0, 0, math.rad(-28)),
		Vector3.new(16, 0.5, 22),
		Enum.Material.CorrodedMetal,
		Color3.fromRGB(96, 70, 50)
	)
	aw:SetAttribute("Surface", "Metal")
	cover("Ground", 8, 192)
	cover("Ground", 8, 218)
	-- pylon debris lying across the road
	local pylon = box(
		model,
		"PylonDebris",
		CFrame.new(at(-1, 1.6, 232)) * CFrame.Angles(0, math.rad(62), 0) * CFrame.Angles(0, 0, math.pi / 2),
		Vector3.new(30, 3.2, 3.2),
		Enum.Material.CorrodedMetal,
		RUST,
		{ Shape = Enum.PartType.Cylinder }
	)
	pylon.CFrame = CFrame.new(at(-1, 1.6, 232)) * CFrame.Angles(0, math.rad(62), 0)
	pylon:SetAttribute("Surface", "Metal")
	box(model, "PylonStrut", CFrame.new(at(6, 3, 228)) * CFrame.Angles(math.rad(30), math.rad(40), 0), Vector3.new(0.8, 9, 0.8), Enum.Material.Metal, RUST)
	cover("Ground", -6, 226)
	cover("Ground", 4, 240)
	car(-8, 262, math.rad(80), "Burned car")
	car(8, 268, math.rad(-100), "Autocab")
	-- jersey barriers
	for i = -1, 1 do
		box(
			model,
			"Barrier",
			CFrame.new(at(i * 4.4, 1.6, 296)) * CFrame.Angles(0, rng:NextNumber(-0.2, 0.2), 0),
			Vector3.new(4, 3.2, 1.6),
			Enum.Material.Concrete,
			Color3.fromRGB(110, 108, 100)
		)
	end
	cover("Ground", 0, 292)
	cover("Ground", 0, 300)
	car(5, 330, math.rad(-12), "Autocab")
	drums(-9, 362, 4)
	car(9, 392, math.rad(190), "Burned car")

	-- ===== the junction (X -75..75, Z 437..505), where the transit lines meet =====
	-- corner blocks
	local function corner(x0, x1, z0, z1, h)
		local color = pick(FACADES)
		block("CornerBlock", x0, x1, 0.5, h, z0, z1, Enum.Material.Concrete, color)
		for y = 15, h - 5, 9 do
			for _, face in { { z0 - 0.1, z0 }, { z1, z1 + 0.1 } } do
				block(
					"WindowBand",
					x0 + 1,
					x1 - 1,
					y,
					y + 4,
					face[1],
					face[2],
					Enum.Material.Glass,
					Color3.fromRGB(18, 20, 26),
					{ Transparency = 0.05, Reflectance = 0.15 }
				)
			end
		end
	end
	corner(-90, -25, 505, 560, 64) -- SW: the lift's block
	corner(-90, -75, 437, 505, 46) -- the west arm's far side
	corner(75, 90, 437, 505, 52)
	corner(75, 90, 505, 560, 40) -- beyond the alley
	corner(-25, -14, 552, 560, 30)
	corner(14, 25, 552, 560, 30)
	block("SouthCap", -14, 14, 0, 40, 556, 560, Enum.Material.Concrete, DARK)
	-- the north corners are the approach blocks' ends: give them faces onto the junction
	for _, s in { -1, 1 } do
		block("CornerFace", s * 25, s * 90, 0.5, 48, 425, 437, Enum.Material.Concrete, pick(FACADES))
	end
	-- the west and east arms are closed off, as is the south road
	barricade(-75, 438, -75, 504, nil)
	barricade(75, 438, 75, 504, nil)
	barricade(-14, 550, 14, 550, nil)
	-- junction lamps: tall ones on the corners
	for _, p in { { -22, 440, -1 }, { 22, 440, 1 }, { -22, 502, -1 }, { 22, 502, 1 }, { -60, 440, -1 }, { 60, 502, 1 } } do
		local x, z, s = p[1], p[2], p[3]
		box(
			model,
			"LampPole",
			CFrame.new(at(x, 11, z)) * CFrame.Angles(0, 0, math.pi / 2),
			Vector3.new(22, 0.8, 0.8),
			Enum.Material.Metal,
			STEEL,
			{ Shape = Enum.PartType.Cylinder }
		)
		local head = block("LampHead", x - 1.2, x + 1.2, 21.6, 22.2, z - 1.2, z + 1.2, Enum.Material.Neon, if s < 0 then SODIUM else LED)
		light(head, "Spot", 52, 2.2, head.Color, true)
	end
	-- the stalled transit bus across the west half
	do
		local cf = CFrame.new(at(-34, 0, 470)) * CFrame.Angles(0, math.rad(84), 0)
		local bus = Instance.new("Model")
		bus.Name = "TransitBus"
		local body = box(bus, "Body", cf * CFrame.new(0, 5.6, 0), Vector3.new(8.6, 9.2, 40), Enum.Material.Metal, Color3.fromRGB(150, 136, 100))
		body:SetAttribute("Surface", "Metal")
		box(bus, "Skirt", cf * CFrame.new(0, 1.3, 0), Vector3.new(8.4, 1.4, 38), Enum.Material.Metal, DARK)
		for _, sx in { -1, 1 } do
			glass(
				box(
					bus,
					"Windows",
					cf * CFrame.new(sx * 4.35, 6.6, 1),
					Vector3.new(0.2, 3.2, 34),
					Enum.Material.Glass,
					Color3.fromRGB(26, 32, 36),
					{ Transparency = 0.2 }
				)
			)
			box(
				bus,
				"Stripe",
				cf * CFrame.new(sx * 4.33, 4.2, 0),
				Vector3.new(0.1, 0.6, 39),
				Enum.Material.SmoothPlastic,
				Color3.fromRGB(40, 120, 150),
				{ NoCollide = true }
			)
		end
		local dest = box(
			bus,
			"Destination",
			cf * CFrame.new(0, 9.4, -20.05),
			Vector3.new(6, 1.2, 0.1),
			Enum.Material.SmoothPlastic,
			Color3.fromRGB(10, 10, 10),
			{ NoCollide = true }
		)
		sign(dest, Enum.NormalId.Front, "6 . NOT IN SERVICE", Color3.fromRGB(255, 150, 40), 40)
		bus.PrimaryPart = body
		bus.Parent = model
		for _, d in { -14, 0, 14 } do
			for _, sx in { -1, 1 } do
				local p = (cf * CFrame.new(sx * 7, 0, d)).Position
				cover("Ground", p.X - O.X, p.Z - O.Z)
			end
		end
	end
	-- the pile of cabs
	for i, c in { { 14, 452, 30 }, { 20, 459, -60 }, { 10, 463, 120 }, { 24, 449, 200 } } do
		car(c[1], c[2], math.rad(c[3]), "Autocab" .. i)
	end
	-- two armoured carriers nobody drives any more: old burned-out shells, no markings (Andy, 2026-12-09)
	local function carrier(x, z, yaw)
		local cf = CFrame.new(at(x, 0, z)) * CFrame.Angles(0, math.rad(yaw), 0)
		local m = Instance.new("Model")
		m.Name = "Carrier"
		local hull = box(m, "Hull", cf * CFrame.new(0, 3.6, 0), Vector3.new(8.4, 4.6, 18), Enum.Material.CorrodedMetal, Color3.fromRGB(46, 46, 40))
		hull:SetAttribute("Surface", "Metal")
		local glacis = Instance.new("WedgePart")
		glacis.Name = "Glacis"
		glacis.Anchored = true
		glacis.Size = Vector3.new(8.4, 3, 4.5)
		glacis.CFrame = cf * CFrame.new(0, 4.4, -11.2) * CFrame.Angles(0, math.pi, 0)
		glacis.Material, glacis.Color = Enum.Material.CorrodedMetal, Color3.fromRGB(42, 42, 38)
		glacis.Parent = m
		box(m, "Turret", cf * CFrame.new(0, 6.6, 2), Vector3.new(4, 1.6, 5), Enum.Material.CorrodedMetal, BURNT)
		for _, w in { -6, -2, 2, 6 } do
			for _, sx in { -1, 1 } do
				box(
					m,
					"Wheel",
					cf * CFrame.new(sx * 4.4, 1.5, w),
					Vector3.new(1.2, 3, 3),
					Enum.Material.Rubber,
					Color3.fromRGB(18, 18, 18),
					{ Shape = Enum.PartType.Cylinder }
				)
			end
		end
		m.PrimaryPart = hull
		m.Parent = model
		for _, d in { { 0, -15 }, { 0, 13 }, { -7, 0 }, { 7, 0 } } do
			local p = (cf * CFrame.new(d[1], 0, d[2])).Position
			cover("Ground", p.X - O.X, p.Z - O.Z)
		end
	end
	carrier(-6, 446, 20)
	carrier(40, 482, -70)
	for i = -1, 1 do
		box(
			model,
			"Barrier",
			CFrame.new(at(-58 + i * 4.4, 1.6, 490)) * CFrame.Angles(0, 0.3, 0),
			Vector3.new(4, 3.2, 1.6),
			Enum.Material.Concrete,
			Color3.fromRGB(110, 108, 100)
		)
	end
	cover("Ground", -58, 486)
	cover("Ground", -58, 494)
	drums(55, 446, 4)
	-- the transit stop
	block("StopShelter", 26, 40, 9, 9.4, 431, 436, Enum.Material.Metal, STEEL)
	for _, x in { 26.5, 39.5 } do
		block("StopPost", x - 0.2, x + 0.2, 0.5, 9, 434, 434.4, Enum.Material.Metal, STEEL)
	end
	local stop = block("StopSign", 27, 32, 6, 8, 435.6, 435.8, Enum.Material.Neon, Color3.fromRGB(0, 190, 230))
	sign(stop, Enum.NormalId.Front, "TRANSIT . 2 . 4 . 6", Color3.fromRGB(8, 20, 26), 48)
	light(stop, "Point", 10, 0.7, stop.Color, false)
	-- the elevated line over the junction, broken: a deck on two pillars, its end hanging
	do
		local deckCF = CFrame.new(at(0, 46, 470)) * CFrame.Angles(0, math.rad(-38), 0)
		box(model, "Span", deckCF, Vector3.new(14, 3, 170), Enum.Material.Concrete, Color3.fromRGB(66, 64, 62))
		box(model, "SpanRail", deckCF * CFrame.new(0, 2.2, 0), Vector3.new(10, 1.4, 170), Enum.Material.Metal, RUST)
		for _, d in { -58, 58 } do
			local p = (deckCF * CFrame.new(0, 0, d)).Position
			box(model, "SpanPillar", CFrame.new(Vector3.new(p.X, O.Y + 22.5, p.Z)), Vector3.new(5, 45, 5), Enum.Material.Concrete, Color3.fromRGB(70, 68, 66))
			cover("Ground", p.X - O.X + 4, p.Z - O.Z)
			cover("Ground", p.X - O.X - 4, p.Z - O.Z)
		end
		box(
			model,
			"SpanBroken",
			deckCF * CFrame.new(0, -10, 96) * CFrame.Angles(math.rad(-28), 0, 0),
			Vector3.new(13, 2.6, 30),
			Enum.Material.Concrete,
			Color3.fromRGB(60, 58, 56)
		)
	end

	-- ===== Line 9: the freight lifts (the guarded one on the junction, a cab on the approach, one behind the shop) =====
	-- each is a checkpoint: passing it lights its red lamp
	local function cab(i, cx, cz, facing, crates)
		local cf = CFrame.lookAt(at(cx, 0, cz), at(cx, 0, cz) + facing)
		local m = Instance.new("Model")
		m.Name = "FreightLift_" .. i
		local function rel(x, y, z, size, name, material, color, opts) return box(m, name, cf * CFrame.new(x, y, z), size, material, color, opts) end
		rel(0, 0.6, 0, Vector3.new(8, 0.6, 8), "LiftFloor", Enum.Material.DiamondPlate, Color3.fromRGB(70, 66, 58))
		rel(0, 6, 4, Vector3.new(8.6, 11, 0.6), "LiftWall", Enum.Material.CorrodedMetal, Color3.fromRGB(40, 40, 44))
		for _, sx in { -1, 1 } do
			rel(sx * 4, 6, 0, Vector3.new(0.6, 11, 8), "LiftWall", Enum.Material.CorrodedMetal, Color3.fromRGB(40, 40, 44))
		end
		rel(0, 11.8, 0, Vector3.new(8.6, 0.6, 8.6), "LiftRoof", Enum.Material.Metal, Color3.fromRGB(40, 40, 44))
		local header = rel(0, 10.4, -4, Vector3.new(8.6, 2, 0.6), "LiftHeader", Enum.Material.Metal, Color3.fromRGB(30, 30, 34))
		sign(header, Enum.NormalId.Front, ("LINE 9 . LIFT %02d"):format(20 + i), Color3.fromRGB(255, 176, 60), 60)
		rel(0, 0.95, -3.6, Vector3.new(8, 0.15, 0.8), "LiftSill", Enum.Material.SmoothPlastic, HAZARD, { NoCollide = true })
		-- the shaft above, with a red lamp on top (its own feed: the street's fuse box does not reach it)
		rel(0, 12 + 20, 1, Vector3.new(5, 40, 5), "LiftShaft", Enum.Material.CorrodedMetal, Color3.fromRGB(34, 34, 38))
		local beacon = rel(0, 52.6, 1, Vector3.new(1.2, 1.2, 1.2), "LiftBeacon", Enum.Material.Neon, RED, { NoCollide = true })
		light(beacon, "Point", 14, 1, RED, false, "Lift", { Unbreakable = true })
		-- the checkpoint lamp in the cab: dark until a conduit passes
		local lamp =
			rel(0, 11.2, 0, Vector3.new(1.6, 0.3, 1.6), "CabLamp", Enum.Material.Glass, Color3.fromRGB(90, 20, 18), { NoCollide = true, Transparency = 0.2 })
		local glow = Instance.new("PointLight")
		glow.Color, glow.Range, glow.Brightness, glow.Enabled = RED, 12, 1.2, false
		glow.Parent = lamp
		-- the cab's own lamps, on the lift's feed like its beacon (the street's fuse box does not reach them): a strip
		-- over the floor and a work lamp over the opening, so a new body wakes where it can see (Andy, 2026-12-11)
		local CL = C.CabLight
		local strip = rel(0, 11.42, 1.6, Vector3.new(5, 0.2, 0.7), "CabStrip", Enum.Material.Neon, CL.Color, { NoCollide = true })
		light(strip, "Surface", CL.Range, CL.Brightness, CL.Color, true, "Lift", { Unbreakable = true, Face = Enum.NormalId.Bottom, Angle = 150 })
		local work = rel(0, 9.2, -3.55, Vector3.new(1.4, 0.5, 0.5), "CabWorkLamp", Enum.Material.Neon, CL.Work, { NoCollide = true })
		light(work, "Spot", CL.WorkRange, CL.WorkBrightness, CL.Work, false, "Lift", {
			Unbreakable = true,
			Face = Enum.NormalId.Front,
			Angle = 100,
			Tilt = CFrame.Angles(math.rad(-35), 0, 0),
		})
		-- stack hardware crates stacked by the shaft
		for n = 1, crates do
			local spot = Vector3.new(-6.5 - ((n - 1) % 2) * 3.2, 1.5 + math.floor((n - 1) / 2) * 3, 1.5 - ((n - 1) % 2) * 0.4)
			local crate = rel(spot.X, spot.Y, spot.Z, Vector3.new(3, 3, 3), "StackCrate", Enum.Material.Metal, Color3.fromRGB(60, 66, 60))
			sign(crate, Enum.NormalId.Front, ("STACK HARDWARE\nLINE 9 . %02d/40"):format((i * 7 + n * 3) % 40 + 1), Color3.fromRGB(235, 225, 200), 40)
		end
		m.Parent = model
		-- a new body stands in the cab facing out of its opening (`facing`)
		local spawnAt = (cf * CFrame.new(0, 3.6, 0.5)).Position
		table.insert(
			L.Cabs,
			{
				Index = i,
				Model = m,
				Lamp = lamp,
				Glow = glow,
				Floor = (cf * CFrame.new(0, 0.9, 0)).Position,
				Spawn = CFrame.lookAt(spawnAt, spawnAt + cf.LookVector),
			}
		)
		local beside = cf.Position + cf.LookVector * 7 + cf.RightVector * 6
		cover("Ground", beside.X - O.X, beside.Z - O.Z)
	end
	-- cab 1 in a freight bay between two blocks on the approach, opening onto the street
	cab(1, 33, 171, Vector3.new(-1, 0, 0), 4)
	-- cab 2: the guarded lift on the junction's south-west, its crates stacked beside it
	cab(2, -46, 500.5, Vector3.new(0, 0, -1), 6)
	-- cab 3: at the end of the alley behind the shop
	cab(3, 69, 546.5, Vector3.new(0, 0, -1), 0)
	block("BehindShop", 25, 63, 0.5, 34, 537, 556, Enum.Material.Concrete, Color3.fromRGB(50, 48, 50))

	-- ===== the corner shop (X 25..63, Z 507..537): a noodle bar and a parts counter, shutters half down =====
	local SX0, SX1, SZ0, SZ1 = 25, 63, 507, 537
	local wallC = Color3.fromRGB(64, 58, 54)
	-- walls with the openings: front (north) with two shopfronts, west side window, east back door under the stairs
	block("ShopBack", SX0, SX1, 0.5, 23, SZ1 - 1, SZ1, Enum.Material.Concrete, wallC)
	block("ShopWest", SX0, SX0 + 1, 0.5, 23, SZ0, SZ1, Enum.Material.Concrete, wallC) -- (window cut below by a glass pane? kept solid low)
	-- the east wall: the back door at Z 527..531 (under the stairs), the flat's door onto the landing at Z 531..535
	block("ShopEastA", SX1 - 1, SX1, 0.5, 23, SZ0, 527, Enum.Material.Concrete, wallC)
	block("ShopEastDoorHead", SX1 - 1, SX1, 7.5, 23, 527, 531, Enum.Material.Concrete, wallC)
	block("ShopEastB", SX1 - 1, SX1, 0.5, 12, 531, 535, Enum.Material.Concrete, wallC)
	block("ShopEastBHead", SX1 - 1, SX1, 19, 23, 531, 535, Enum.Material.Concrete, wallC)
	block("ShopEastC", SX1 - 1, SX1, 0.5, 23, 535, SZ1, Enum.Material.Concrete, wallC)
	-- the front: pillars, two openings with shutters half down (walk in under them), floor 2 face with windows
	block("ShopFrontPier1", SX0, SX0 + 3, 0.5, 12, SZ0, SZ0 + 1, Enum.Material.Concrete, wallC)
	block("ShopFrontPier2", 42, 46, 0.5, 12, SZ0, SZ0 + 1, Enum.Material.Concrete, wallC)
	block("ShopFrontPier3", SX1 - 3, SX1, 0.5, 12, SZ0, SZ0 + 1, Enum.Material.Concrete, wallC)
	for _, o in { { SX0 + 3, 42 }, { 46, SX1 - 3 } } do
		local sh = block("ShutterHalf", o[1], o[2], 6.8, 12, SZ0 + 0.2, SZ0 + 0.6, Enum.Material.CorrodedMetal, Color3.fromRGB(90, 84, 76))
		sh:SetAttribute("Surface", "Metal")
	end
	block("ShopUpperLow", SX0, SX1, 12, 15, SZ0, SZ0 + 1, Enum.Material.Concrete, wallC)
	block("ShopUpperHigh", SX0, SX1, 19, 23, SZ0, SZ0 + 1, Enum.Material.Concrete, wallC)
	for _, pier in { { SX0, 27.4 }, { 32.6, 36.4 }, { 41.6, 45.4 }, { 50.6, 54.4 }, { 59.6, SX1 } } do
		block("ShopUpperPier", pier[1], pier[2], 15, 19, SZ0, SZ0 + 1, Enum.Material.Concrete, wallC)
	end
	-- floor 2 windows onto the junction (holes are glass that shatters; sentries shoot from behind them)
	for _, x in { 30, 39, 48, 57 } do
		glass(block("ShopWindow", x - 2.6, x + 2.6, 15, 19, SZ0 - 0.05, SZ0 + 1.05, Enum.Material.Glass, Color3.fromRGB(30, 34, 38), { Transparency = 0.3 }))
		cover("Shop2", x, SZ0 + 2.5, 12)
	end
	-- the neon over the bar
	local barSign = block("ShopSign", SX0 + 4, 41, 12.6, 14.4, SZ0 - 0.6, SZ0 - 0.1, Enum.Material.Neon, Color3.fromRGB(255, 70, 160))
	sign(barSign, Enum.NormalId.Front, "NOODLES . OPEN LATE", Color3.fromRGB(20, 8, 16), 40)
	light(barSign, "Point", 16, 1, barSign.Color, false)
	local partsSign = block("ShopSign", 47, SX1 - 4, 12.6, 14.4, SZ0 - 0.6, SZ0 - 0.1, Enum.Material.Neon, Color3.fromRGB(0, 220, 255))
	sign(partsSign, Enum.NormalId.Front, "PARTS . REPAIR", Color3.fromRGB(6, 18, 22), 40)
	light(partsSign, "Point", 16, 1, partsSign.Color, false)
	puddle(36, SZ0 - 5, 8, 4)
	puddle(52, SZ0 - 4, 7, 3)
	-- floors: the ground floor, floor 2 (Y 11..12) with the stair hole along the east wall... the stairs are outside
	block("ShopFloor", SX0, SX1, 0, 0.5, SZ0, SZ1, Enum.Material.WoodPlanks, Color3.fromRGB(70, 56, 44))
	block("ShopFloor2", SX0, SX1, 11, 12, SZ0, SZ1, Enum.Material.Concrete, Color3.fromRGB(60, 56, 52))
	block("ShopRoof", SX0, SX1, 22, 23, SZ0, SZ1, Enum.Material.Concrete, Color3.fromRGB(56, 54, 52))
	-- ground floor: the bar along the west, the parts counter on the east, a partition with a doorway to the back room
	block("BarCounter", SX0 + 4, SX0 + 6, 0.5, 4, SZ0 + 5, SZ0 + 15, Enum.Material.WoodPlanks, Color3.fromRGB(90, 60, 40))
	for z = SZ0 + 6, SZ0 + 14, 2.6 do
		box(
			model,
			"Stool",
			CFrame.new(at(SX0 + 7.6, 1.8, z)) * CFrame.Angles(0, 0, math.pi / 2),
			Vector3.new(2.6, 1.2, 1.2),
			Enum.Material.Metal,
			STEEL,
			{ Shape = Enum.PartType.Cylinder }
		)
	end
	block("Counter", 48, SX1 - 4, 0.5, 4, SZ0 + 9, SZ0 + 11, Enum.Material.Metal, Color3.fromRGB(70, 74, 80))
	for _, x in { 49, 54, 59 } do
		block("Shelf", x - 1.8, x + 1.8, 0.5, 8, SZ1 - 10, SZ1 - 9, Enum.Material.Metal, STEEL)
	end
	block("Partition1", SX0 + 1, 44, 0.5, 11, 524, 525, Enum.Material.Concrete, wallC)
	block("Partition2", 48, SX1 - 1, 0.5, 11, 524, 525, Enum.Material.Concrete, wallC)
	block("PartitionHead", 44, 48, 8, 11, 524, 525, Enum.Material.Concrete, wallC)
	cover("Shop1", 32, 521)
	cover("Shop1", 46, 520)
	cover("Shop1", 56, 517)
	cover("Shop1", 34, 512)
	local inLamp = block("ShopLamp", 36, 38, 10.6, 10.9, 513, 515, Enum.Material.Neon, Color3.fromRGB(255, 200, 150), { NoCollide = true })
	light(inLamp, "Point", 18, 0.9, inLamp.Color, false)
	local inLamp2 = block("ShopLamp", 52, 54, 10.6, 10.9, 515, 517, Enum.Material.Neon, Color3.fromRGB(220, 236, 255), { NoCollide = true })
	light(inLamp2, "Point", 16, 0.8, inLamp2.Color, false)
	-- floor 2: an empty flat, a mattress, the door onto the stair landing (east wall, Z 531..535)
	block("Mattress", SX0 + 3, SX0 + 9, 12, 12.8, SZ1 - 8, SZ1 - 3, Enum.Material.Fabric, Color3.fromRGB(80, 74, 66))
	local lamp2 = block("FlatLamp", 44, 46, 21.6, 21.9, 520, 522, Enum.Material.Neon, Color3.fromRGB(255, 190, 140), { NoCollide = true })
	light(lamp2, "Point", 16, 0.7, lamp2.Color, false)
	cover("Shop2", 50, 526, 12)
	cover("Shop2", 36, 528, 12)
	-- the back stairs in the alley (X 63..75): two flights against the shop's east wall up to the roof
	local function flight(x0, x1, za, ya, zb, yb, name)
		local len = math.sqrt((zb - za) ^ 2 + (yb - ya) ^ 2)
		local mid = at((x0 + x1) / 2, (ya + yb) / 2, (za + zb) / 2)
		local cf = CFrame.lookAt(mid, mid + Vector3.new(0, yb - ya, zb - za))
		local ramp = box(model, name, cf * CFrame.new(0, -0.25, 0), Vector3.new(x1 - x0, 0.5, len), Enum.Material.DiamondPlate, Color3.fromRGB(70, 72, 76))
		ramp:SetAttribute("Surface", "Metal")
		-- treads to read as stairs (visual)
		local steps = math.floor(math.abs(yb - ya) / 0.9)
		for i = 1, steps do
			local t = (i - 0.5) / steps
			local p = at((x0 + x1) / 2, ya + (yb - ya) * t, za + (zb - za) * t)
			box(
				model,
				"Tread",
				CFrame.new(p) * CFrame.Angles(0, 0, 0),
				Vector3.new(x1 - x0, 0.15, 0.4),
				Enum.Material.Metal,
				Color3.fromRGB(50, 52, 56),
				{ NoCollide = true }
			)
		end
		return ramp
	end
	flight(64, 68, 511, 0.5, 530, 12, "StairFlight1")
	block("Landing1", 64, 72, 11.5, 12, 530, 536, Enum.Material.DiamondPlate, Color3.fromRGB(70, 72, 76))
	flight(68, 72, 530, 12, 512, 23, "StairFlight2")
	block("Landing2", 63, 72, 22.5, 23, 507, 512, Enum.Material.DiamondPlate, Color3.fromRGB(70, 72, 76))
	block("StairPost", 71.6, 72, 0.5, 23, 535.5, 536, Enum.Material.Metal, STEEL)
	block("StairPost", 71.6, 72, 0.5, 23, 507, 507.4, Enum.Material.Metal, STEEL)
	block("AlleyWall", 74, 75, 0.5, 40, 505, 552, Enum.Material.Concrete, Color3.fromRGB(52, 50, 50))
	block("AlleyEnd", 63, 75, 0.5, 40, 552, 554, Enum.Material.Concrete, Color3.fromRGB(52, 50, 50))
	block("AlleyFloor", 63, 75, -0.6, 0.5, 505, 554, Enum.Material.Concrete, Color3.fromRGB(46, 46, 48))
	local alleyLamp = block("AlleyLamp", 73.2, 74, 9, 9.6, 520, 521.2, Enum.Material.Neon, SODIUM, { NoCollide = true })
	light(alleyLamp, "Spot", 26, 1.4, SODIUM, true)
	cover("Ground", 70, 515)
	cover("Ground", 66, 540)
	-- the roof: a parapet (open where the stairs arrive), units to hide behind, the water tank, the mast, the stash
	for _, w in { { SX0, SX1, SZ0 - 0.2, SZ0 + 0.6 }, { SX0, SX1, SZ1 - 0.6, SZ1 + 0.2 } } do
		block("Parapet", w[1], w[2], 23, 25.6, w[3], w[4], Enum.Material.Concrete, Color3.fromRGB(70, 68, 64))
	end
	block("Parapet", SX0 - 0.2, SX0 + 0.6, 23, 25.6, SZ0, SZ1, Enum.Material.Concrete, Color3.fromRGB(70, 68, 64))
	block("Parapet", SX1 - 0.6, SX1 + 0.2, 23, 25.6, 512, SZ1, Enum.Material.Concrete, Color3.fromRGB(70, 68, 64))
	block("ACUnit", 30, 35, 23, 26.6, 515, 519, Enum.Material.Metal, Color3.fromRGB(110, 112, 110))
	block("ACUnit", 48, 52, 23, 26, 526, 531, Enum.Material.Metal, Color3.fromRGB(100, 102, 100))
	for _, p in { { 28, 517 }, { 37, 517 }, { 46, 528 }, { 54, 528 }, { 57, 514 } } do
		cover("Roof", p[1], p[2], 23)
	end
	for _, x in { 54, 59 } do
		for _, z in { 512, 517 } do
			block("TankLeg", x - 0.3, x + 0.3, 23, 29, z - 0.3, z + 0.3, Enum.Material.Metal, RUST)
		end
	end
	box(
		model,
		"WaterTank",
		CFrame.new(at(56.5, 32, 514.5)),
		Vector3.new(7, 6, 7),
		Enum.Material.WoodPlanks,
		Color3.fromRGB(80, 64, 50),
		{ Shape = Enum.PartType.Cylinder }
	).CFrame = CFrame.new(
		at(56.5, 32, 514.5)
	) * CFrame.Angles(0, 0, math.pi / 2)
	block("Mast", 27, 27.5, 23, 41, 534, 534.5, Enum.Material.Metal, STEEL)
	local mastLamp = block("MastLamp", 26.85, 27.65, 41, 41.6, 533.85, 534.65, Enum.Material.Neon, RED, { NoCollide = true })
	light(mastLamp, "Point", 8, 0.6, RED, false, "Lift", { Unbreakable = true })
	-- the stash: a locked case chained to the roof
	do
		local cf = CFrame.lookAt(at(40, 23, 530), at(40, 23, 520))
		local stash = Instance.new("Model")
		stash.Name = "Stash"
		local body = box(stash, "Case", cf * CFrame.new(0, 1.3, 0), Vector3.new(4.4, 2.6, 2.8), Enum.Material.Metal, Color3.fromRGB(40, 44, 50))
		box(stash, "Lid", cf * CFrame.new(0, 2.75, 0), Vector3.new(4.5, 0.3, 2.9), Enum.Material.Metal, Color3.fromRGB(50, 54, 60))
		local lock =
			box(stash, "Lock", cf * CFrame.new(0, 2, -1.45), Vector3.new(0.8, 0.8, 0.2), Enum.Material.Neon, Color3.fromRGB(255, 60, 50), { NoCollide = true })
		box(stash, "Chain", cf * CFrame.new(2.6, 0.4, 0), Vector3.new(1, 0.3, 0.3), Enum.Material.Metal, STEEL, { NoCollide = true })
		stash.PrimaryPart = body
		stash.Parent = model
		L.Stash = { Model = stash, Body = body, Lock = lock, CFrame = cf, Prompt = prompt(body, "Force", C.StashHold, 7) }
	end

	-- the skyline: the towers of the core, mostly dark (most people left), a few lit windows, red lights on top
	local sky = Instance.new("Model")
	sky.Name = "Skyline"
	local function tower(x, z, w, d, h, plaza)
		box(
			sky,
			"Tower",
			CFrame.new(at(x, h / 2, z)),
			Vector3.new(w, h, d),
			Enum.Material.Concrete,
			if plaza then Color3.fromRGB(34, 36, 46) else Color3.fromRGB(30, 30, 34)
		)
		for _ = 1, (if plaza then 9 else 4) do
			local wy = rng:NextNumber(20, h - 10)
			local face = rng:NextInteger(1, 2)
			local warm = rng:NextNumber() < 0.5
			if face == 1 then
				box(
					sky,
					"TowerWindow",
					CFrame.new(at(x, wy, z - d / 2 - 0.1)),
					Vector3.new(rng:NextNumber(2, 8), 2.4, 0.2),
					Enum.Material.Neon,
					if warm then Color3.fromRGB(255, 196, 130) else Color3.fromRGB(150, 190, 255),
					{ NoCollide = true }
				)
			else
				box(
					sky,
					"TowerWindow",
					CFrame.new(at(x - w / 2 - 0.1, wy, z)),
					Vector3.new(0.2, 2.4, rng:NextNumber(2, 8)),
					Enum.Material.Neon,
					if warm then Color3.fromRGB(255, 196, 130) else Color3.fromRGB(150, 190, 255),
					{ NoCollide = true }
				)
			end
		end
		box(sky, "AirLight", CFrame.new(at(x, h + 0.6, z)), Vector3.new(1.2, 1.2, 1.2), Enum.Material.Neon, RED, { NoCollide = true })
	end
	for i = 1, 14 do
		tower(-150 - rng:NextNumber(0, 120), -20 + i * 42, rng:NextNumber(40, 70), rng:NextNumber(40, 70), rng:NextNumber(70, 170), false)
	end
	for i = 1, 14 do
		tower(150 + rng:NextNumber(0, 140), -20 + i * 42, rng:NextNumber(50, 80), rng:NextNumber(50, 80), rng:NextNumber(150, 320), i > 6) -- Corp Plaza to the east, the tallest
	end
	for i = -3, 3 do
		tower(i * 70, 680 + rng:NextNumber(0, 60), 60, 60, rng:NextNumber(90, 220), false)
		tower(i * 70, -110 - rng:NextNumber(0, 60), 60, 60, rng:NextNumber(60, 140), false)
	end
	sky.Parent = model

	-- where the sentries stand: the street's own guard on a Line 9 lift (Andy, 2026-12-09). Gun: what each carries.
	L.GuardSpecs = {
		{ At = at(-18, 3, 50), Patrol = { at(-18, 3, 50), at(-18, 3, 126) }, Wait = 4, Gun = "Carbine", Covers = "Ground" },
		{ At = at(19, 3, 181), Post = CFrame.lookAt(at(19, 3, 181), at(19, 3, 140)), Gun = "DutyPistol", Covers = "Ground" },
		{ At = at(0, 3, 190), Patrol = { at(0, 3, 190), at(-4, 3, 250), at(2, 3, 330) }, Wait = 3, Gun = "Carbine", Covers = "Ground", Flank = true },
		{ At = at(-12, 3, 256), Post = CFrame.lookAt(at(-12, 3, 256), at(10, 3, 256)), Gun = "DutyPistol", Covers = "Ground", Sleepy = true },
		{ At = at(8, 3, 384), Post = CFrame.lookAt(at(8, 3, 384), at(8, 3, 300)), Gun = "Carbine", Covers = "Ground" },
		{ At = at(-38, 3, 496), Post = CFrame.lookAt(at(-38, 3, 496), at(-20, 3, 440)), Gun = "Carbine", Covers = "Ground" },
		{ At = at(-62, 3, 492), Post = CFrame.lookAt(at(-62, 3, 492), at(-50, 3, 440)), Gun = "Carbine", Covers = "Ground", Sleepy = true },
		{ At = at(-50, 3, 452), Patrol = { at(-50, 3, 452), at(48, 3, 446), at(50, 3, 498) }, Wait = 4, Gun = "Carbine", Covers = "Ground", Flank = true },
		{ At = at(44, 3, 466), Post = CFrame.lookAt(at(44, 3, 466), at(0, 3, 440)), Gun = "DutyPistol", Covers = "Ground", Flank = true },
		{ At = at(44, 3, 515), Post = CFrame.lookAt(at(44, 3, 515), at(44, 3, 505)), Gun = "DutyPistol", Covers = "Shop1" },
		{ At = at(30, 15, 512), Patrol = { at(30, 15, 512), at(57, 15, 512), at(57, 15, 528) }, Wait = 5, Gun = "Carbine", Covers = "Shop2" },
		{ At = at(36, 26, 526), Post = CFrame.lookAt(at(36, 26, 526), at(36, 26, 508)), Gun = "Carbine", Covers = "Roof" },
	}
	-- lockers in the arcades and the back room
	L.Lockers = {}
	for _, spot in
		{ { at(-24.2, 0.5, 88), Vector3.new(1, 0, 0) }, { at(24.2, 0.5, 300), Vector3.new(-1, 0, 0) }, { at(SX0 + 2, 0.5, 532), Vector3.new(1, 0, 0) } }
	do
		local ok, body = pcall(Stealth.HidingSpot, CFrame.lookAt(spot[1], spot[1] + spot[2]), model)
		if ok then table.insert(L.Lockers, body) end
	end
	model.Parent = workspace
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			L.Parts += 1
		end
	end
	return L
end

-- ===== the gap in the city =====
local function clearSpot(center, size)
	for ring = 0, 6 do
		for k = 0, 7 do
			local a = k / 8 * math.pi * 2 + ring * 0.4
			local r = ring * 24
			local pos = center + Vector3.new(math.cos(a) * r, 0, math.sin(a) * r)
			local cf = CFrame.lookAt(Vector3.new(pos.X, 2, pos.Z), Vector3.new(pos.X, 2, pos.Z + 10))
			local ok, parts = pcall(function() return workspace:GetPartBoundsInBox(cf * CFrame.new(0, size.Y / 2 + 0.6, 0), size + Vector3.new(4, 0, 4)) end)
			if ok and parts and #parts == 0 then return cf end
		end
	end
	return CFrame.lookAt(Vector3.new(center.X, 2, center.Z), Vector3.new(center.X, 2, center.Z + 10))
end

local function buildEntry()
	local cf = clearSpot(C.EntrySearch, Vector3.new(30, 10, 8))
	local m = Instance.new("Model")
	m.Name = "LiftStreetGap"
	for _, x in { -10.5, 10.5 } do -- the real-size hulks leave the gap between them as wide as before
		local hulkCF = cf * CFrame.new(x, 0, 0) * CFrame.Angles(0, math.pi / 2 + rng:NextNumber(-0.1, 0.1), 0)
		if not kit(Assets.Props.CarWreck and Assets.Props.CarWreck.C, hulkCF, "Hulk", m) then
			box(m, "Hulk", hulkCF * CFrame.new(0, 2, 0), Vector3.new(6, 4, 13), Enum.Material.CorrodedMetal, BURNT)
		end
		box(m, "Plate", cf * CFrame.new(x, 7.6, 0), Vector3.new(13, 4.5, 0.4), Enum.Material.CorrodedMetal, pick({ RUST, STEEL }))
	end
	box(
		m,
		"ChainLink",
		cf * CFrame.new(0, 11, 0),
		Vector3.new(30, 6, 0.1),
		Enum.Material.DiamondPlate,
		Color3.fromRGB(90, 92, 96),
		{ Transparency = 0.6, NoCollide = true }
	)
	box(m, "Wall", cf * CFrame.new(0, 20, 0), Vector3.new(30, 40, 1), Enum.Material.SmoothPlastic, DARK, { Transparency = 1 })
	local plate = box(m, "GapPlate", cf * CFrame.new(0, 3.75, 0), Vector3.new(3.6, 7.5, 0.3), Enum.Material.CorrodedMetal, RUST)
	box(m, "Drum", cf * CFrame.new(-3.5, 1.5, -2), Vector3.new(2.8, 3, 2.8), Enum.Material.CorrodedMetal, RUST, { Shape = Enum.PartType.Cylinder }).CFrame = cf
		* CFrame.new(-3.5, 1.5, -2)
		* CFrame.Angles(0, 0, math.pi / 2)
	m.PrimaryPart = plate
	m.Parent = workspace
	return { Model = m, Prompt = prompt(plate, "Slip through", C.SlipHold, 8), Out = cf * CFrame.new(0, 3, -6) * CFrame.Angles(0, math.pi, 0), At = cf.Position }
end

-- ===== state =====
local function setPower(on) level.Model:SetAttribute("PowerOn", on) end

local function spawnGuards()
	for _, m in level.Guards do
		if m.Parent then m:Destroy() end
	end
	level.Guards = {}
	local sleepy = {}
	for _, spec in level.GuardSpecs do
		local holder: { fight: ((any, number, number) -> boolean)? } = {}
		local ok, model = pcall(Stealth.SpawnGuard, spec.At, {
			Level = level.Model,
			Patrol = spec.Patrol,
			Post = spec.Post,
			Wait = spec.Wait,
			Loot = "Sentry",
			Torch = true,
			Fight = function(target, dist, now) return holder.fight ~= nil and holder.fight(target, dist, now) end,
		})
		if ok and model then
			model:SetAttribute("Weapon", spec.Gun)
			pcall(function()
				local Weapons = require(ReplicatedStorage.Shared.Weapons)
				local HeldWeapons = require(script.Parent.Common.HeldWeapons)
				HeldWeapons.Attach(model, Weapons.Held(spec.Gun))
			end)
			holder.fight = Gunners.Arm(model, { Gun = spec.Gun, Covers = level.Covers[spec.Covers or "Ground"], Flank = spec.Flank })
			table.insert(level.Guards, model)
			if spec.Sleepy then table.insert(sleepy, model) end
		else
			warn("[Street] sentry failed:", model)
		end
	end
	-- this shift: one or two of the posted ones have nodded off
	for _, m in sleepy do
		if rng:NextNumber() < 0.6 then pcall(Stealth.SetAsleep, m, true) end
	end
end

local function lockStash()
	local s = level.Stash
	s.Opened = nil
	s.Prompt.Enabled = true
	s.Model.Parent = level.Model
	if s.Loot and s.Loot.Parent then s.Loot:Destroy() end
	s.Loot = nil
end

-- The hour: the street as it was.
function Street.Reset()
	if not level then return end
	Stealth.SetCircuit(level.Model, "Street", true)
	Stealth.SetCircuit(level.Model, "Lift", true)
	for _, p in level.Lamps do
		if not p:GetAttribute("Dead") then
			p:SetAttribute("Broken", nil)
			p:SetAttribute("Powered", true)
			Stealth.ApplyLight(p)
		end
	end
	level.Breaker:SetAttribute("Cut", nil)
	setPower(true)
	level.Model:SetAttribute("Alarms", nil)
	for _, c in level.Cabs do
		c.Glow.Enabled = false
		c.Lamp.Material, c.Lamp.Color = Enum.Material.Glass, Color3.fromRGB(90, 20, 18)
	end
	for _, g in level.Glass do
		g.Part.Transparency, g.Part.CanCollide = g.Transparency, g.CanCollide
		g.Part:SetAttribute("Shattered", nil)
	end
	spawnGuards()
	lockStash()
end

-- ===== going in and out =====
local function giveKit(player)
	local data = PlayerData.Get(player)
	local k = data and data.Knowledge
	local c = k and k.Contracts and k.Contracts.Street
	if not c or c.Kit then return false end
	c.Kit = true -- once per contract
	for id, n in C.Kit do
		Inventory.Add(player, id, n)
	end
	local Gear = require(script.Parent.Gear)
	if Gear.EquipWeapon(player, "CarbineSD") then require(script.Parent.Stats).Apply(player) end
	Inventory.Push(player)
	return true
end
Street.GiveKit = giveKit

local function enterLevel(player)
	inside[player] = true
	player:SetAttribute("Street", true)
	Stealth.Enter(player, level.Model)
	lastHurt[player] = os.clock()
end

function Street.Enter(player, force)
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if not (level and entry and root and hum and hum.Health > 0) or inside[player] then return false end
	if not force and (root.Position - entry.At).Magnitude > 16 then return false end
	Remotes.World:FireClient(player, "Shaft", C.FadeSeconds)
	task.wait(C.FadeSeconds)
	if not (char.Parent and hum.Health > 0) then return false end
	char:PivotTo(level.Arrive)
	checkpoint[player] = checkpoint[player] or 0
	enterLevel(player)
	giveKit(player)
	return true
end

function Street.Out(player)
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	if not (level and root and inside[player]) then return false end
	if (root.Position - level.Arrive.Position).Magnitude > 16 then return false end
	Remotes.World:FireClient(player, "Shaft", C.FadeSeconds)
	task.wait(C.FadeSeconds)
	Street.Leave(player)
	if char.Parent then char:PivotTo(entry.Out) end
	return true
end

function Street.Leave(player)
	if not inside[player] then return end
	inside[player] = nil
	checkpoint[player] = nil
	player:SetAttribute("Street", nil)
	if Stealth.LevelOf(player) == (level and level.Model) then Stealth.Leave(player) end
end

function Street.Inside(player) return inside[player] == true end

-- Lifecycle, on a death: a body lost in the street is a reboot in the last cab passed, with the kit. true = caught.
function Street.Caught(player, char)
	if not (level and inside[player]) then return false end
	rebooting[player] = true
	local data = PlayerData.Get(player)
	-- GetKiller returns the name first (the second value is the killer's player, if any)
	local _, killer = pcall(function() return (require(script.Parent.Combat).GetKiller(char)) end)
	local born = data and tonumber(data.BornAt) or 0
	Remotes.Died:FireClient(
		player,
		{
			-- the life goes on after a reboot here: the time it has lived so far (it read "00:00 ALIVE" before)
			Survived = if born > 0 then math.max(os.time() - born, 0) else nil,
			Reboot = true,
			Kills = data and data.Kills or 0,
			Level = data and data.Level or 1,
			Killer = if typeof(killer) == "string" then killer else nil,
			Uploaded = true,
		}
	)
	return true
end

-- Lifecycle.PlaceFor: where a rebooting body wakes (once), else nil.
function Street.SpawnCFrame(player)
	if not (level and rebooting[player]) then return nil end
	local i = checkpoint[player] or 0
	local cab = level.Cabs[i]
	return if cab then cab.Spawn else level.Arrive
end

-- ===== the stash =====
function Street.Force(player)
	local s = level and level.Stash
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	if not (s and not s.Opened and root and inside[player]) or (root.Position - s.Body.Position).Magnitude > 9 then return false end
	s.Opened = true
	s.Prompt.Enabled = false
	Stealth.Noise(s.Body.Position, C.StashNoise, "Glass", player)
	Remotes.World:FireAllClients("Sparks", s.Lock.Position)
	local cf = s.CFrame * CFrame.new(0, 0.7, 0)
	s.Model.Parent = nil
	local part = Loot.Spawn(cf, Items.Roll("StreetStash"), { Label = "Stash", Mesh = "CrateB", Hold = 0.4 })
	if part then
		part.Anchored = true
		part.Parent = level.Model
		s.Loot = part
		pcall(Loot.Open, player, part)
	end
	-- the Broker's contract: done; the pay rides home with the body (server/Builds)
	local ok, Terminal = pcall(require, script.Parent.Terminal)
	if ok and Terminal.Progress then pcall(Terminal.Progress, player, "Street", "Street", 1) end
	return true
end

-- ===== the watch: checkpoints, mending, failing lamps =====
local WOUND_PARTS = require(Shared.Wounds).Parts
local function bleeding(char)
	for _, part in WOUND_PARTS do
		local b = char:GetAttribute("Bleed_" .. part)
		if b ~= nil and b ~= "" and b ~= false then return true end
	end
	return false
end

local function watch(dt)
	local now = os.clock()
	for player in inside do
		local char = player.Character
		local root = char and char:FindFirstChild("HumanoidRootPart")
		local hum = char and char:FindFirstChildOfClass("Humanoid")
		if root and hum and hum.Health > 0 then
			for _, c in level.Cabs do
				if c.Index > (checkpoint[player] or 0) and (root.Position - c.Floor).Magnitude <= C.CheckpointRadius then
					checkpoint[player] = c.Index
					c.Glow.Enabled = true
					c.Lamp.Material, c.Lamp.Color = Enum.Material.Neon, RED
				end
			end
			if now - (lastHurt[player] or 0) >= C.Regen.Calm and hum.Health < hum.MaxHealth and not bleeding(char) then
				hum.Health = math.min(hum.MaxHealth, hum.Health + C.Regen.Rate * dt)
			end
		end
	end
end

local function flicker()
	while level do
		task.wait(rng:NextNumber(C.FlickerEvery[1], C.FlickerEvery[2]))
		for _, p in level.Flicker do
			if p:GetAttribute("Lit") then
				local on = rng:NextNumber() < 0.7
				for _, l in p:GetChildren() do
					if l:IsA("Light") then
						l.Brightness = if on then (l:GetAttribute("Base") or l.Brightness) else 0.05
						if not l:GetAttribute("Base") and on then l:SetAttribute("Base", l.Brightness) end
					end
				end
				p.Transparency = if on then 0 else 0.6
			end
		end
	end
end

-- A round in the street: glass crazes and falls, a puddle splashes.
local function onShot(_char, inst, position)
	if not (level and inst and inst:IsDescendantOf(level.Model)) then return end
	if inst:GetAttribute("Shatter") and not inst:GetAttribute("Shattered") then
		inst:SetAttribute("Shattered", true)
		inst.Transparency, inst.CanCollide = 1, false
		Remotes.World:FireAllClients("Shatter", position, inst.Size.Magnitude)
		Stealth.Noise(position, Config.Stealth.Noise.Glass, "Glass", nil)
	elseif inst:GetAttribute("Puddle") then
		Remotes.World:FireAllClients("Splash", position)
	end
end

function Street.Level() return level end

function Street.Entry() return entry end

function Street.Checkpoint(player) return checkpoint[player] end

function Street.Init()
	if not C.Enabled then return end
	local t0 = os.clock()
	level = build()
	entry = buildEntry()
	entry.Prompt.Triggered:Connect(function(player) task.spawn(Street.Enter, player) end)
	level.GapPrompt.Triggered:Connect(function(player) task.spawn(Street.Out, player) end)
	level.BreakerPrompt.Triggered:Connect(function(player)
		if inside[player] then Stealth.Breaker(player, level.Breaker) end
	end)
	level.Breaker:GetAttributeChangedSignal("Cut"):Connect(function() setPower(level.Breaker:GetAttribute("Cut") ~= true) end)
	level.Stash.Prompt.Triggered:Connect(function(player) Street.Force(player) end)
	local Combat = require(script.Parent.Combat)
	Combat.Shot.Event:Connect(onShot)
	-- a sentry you dropped: a small quiet mark on your crosshair
	require(script.Parent.NPCs).Killed.Event:Connect(function(_type, model, killer)
		if killer and inside[killer] and model and model:IsDescendantOf(level.Model) then Remotes.World:FireClient(killer, "StreetKill") end
	end)
	local function watchPlayer(player)
		player.CharacterAdded:Connect(function(char)
			if rebooting[player] then
				rebooting[player] = nil
				enterLevel(player) -- the new body is already in the street: still inside
			else
				Street.Leave(player) -- any other new body is not
			end
			local hum = char:WaitForChild("Humanoid", 10)
			if hum then
				local last = hum.Health
				hum.HealthChanged:Connect(function(h)
					if h < last - 0.01 then lastHurt[player] = os.clock() end
					last = h
				end)
				-- a death in here is always a reboot (Lifecycle asks Street.Caught): nothing to undo on Died
			end
		end)
	end
	for _, p in Players:GetPlayers() do
		watchPlayer(p)
	end
	Players.PlayerAdded:Connect(watchPlayer)
	Players.PlayerRemoving:Connect(function(player)
		Street.Leave(player)
		rebooting[player], lastHurt[player] = nil, nil
	end)
	game:GetService("RunService").Heartbeat:Connect(function(dt)
		if next(inside) then watch(dt) end
	end)
	Street.Reset()
	task.spawn(flicker)
	print(
		("[Street] %d parts, %d lamps, %d sentries, %d cabs, %d cover points in %.2fs"):format(
			level.Parts,
			#level.Lamps,
			#level.Guards,
			#level.Cabs,
			#level.Covers.Ground + #level.Covers.Shop1 + #level.Covers.Shop2 + #level.Covers.Roof,
			os.clock() - t0
		)
	)
end

return Street
