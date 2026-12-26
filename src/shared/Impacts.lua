-- Where a round lands, and the street's rain (docs/prompts/endeavor-street-mission.md steps 2 and 4: "impacts per
-- surface ... every wall, car and puddle reacts to your bullets"). Client only; nothing here changes the fight.
--
-- Impacts.Round(shooter, muzzle, hitAt, noise) from Main's "Bolt" (every round anyone fires in Endeavor, guns only):
--   * the surface: a short ray along the round's line finds what it struck. The part's attribute `Surface` wins
--     (the street marks car bodies "Metal" and tyres "Rubber"), else its Material. Each kind has its own burst
--     (concrete dust and chips, metal sparks, wood splinters, a water spray, glass glitter, a cloth puff) and sound.
--   * a hole: a small dark disc on anything anchored and solid, left HoleLife seconds, at most HoleCap at once.
--   * a near miss: a round from someone else whose line passes within NearMiss studs of the camera cracks past
--     (a subsonic .22 whizzes instead).
-- Impacts.Report(from, noise): a suppressed rifle's shot in layers (cough, action, echo).
-- Impacts.Wet: while the street's air holds (client/Air "Street"), rings spread on the puddles round the camera
-- and drops bounce off the road. Impacts.Start(Air) from Endeavor's Main, Impacts.Start() from the Front's (whose
-- "Impact" event lands each round through Impacts.At).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Debris = game:GetService("Debris")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("Config"))
local Remotes = require(Shared:WaitForChild("Remotes"))
local Sounds = require(Shared:WaitForChild("Sounds"))

local player = Players.LocalPlayer
local C = Config.Street.Impacts
local W = Config.Street.Wet

local Impacts = {}

-- Material -> kind. Anything not listed is "Stone" (the city is mostly concrete).
local KINDS = {
	[Enum.Material.Metal] = "Metal",
	[Enum.Material.CorrodedMetal] = "Metal",
	[Enum.Material.DiamondPlate] = "Metal",
	[Enum.Material.Foil] = "Metal",
	[Enum.Material.Wood] = "Wood",
	[Enum.Material.WoodPlanks] = "Wood",
	[Enum.Material.Water] = "Water",
	[Enum.Material.Glass] = "Glass",
	[Enum.Material.Ice] = "Glass",
	[Enum.Material.Fabric] = "Soft",
	[Enum.Material.Plastic] = "Soft",
	[Enum.Material.Rubber] = "Soft",
	[Enum.Material.Grass] = "Soft",
	[Enum.Material.LeafyGrass] = "Soft",
	[Enum.Material.Mud] = "Soft",
	[Enum.Material.Sand] = "Soft",
	[Enum.Material.Neon] = "Metal",
	[Enum.Material.Ground] = "Soft",
	[Enum.Material.Snow] = "Soft",
}
Impacts.Kinds = KINDS

-- what each kind throws: particle colour, count, size, speed, life, gravity, glow; sound; hole colour (nil = none)
local LOOK = {
	Stone = {
		Color = Color3.fromRGB(150, 146, 138),
		Count = 9,
		Size = 0.35,
		Speed = 9,
		Life = 0.9,
		Gravity = -6,
		Glow = 0,
		Sound = "ImpactConcrete",
		Chips = { Count = 4, Color = Color3.fromRGB(110, 106, 100) },
		Hole = Color3.fromRGB(28, 27, 26),
	},
	Metal = {
		Color = Color3.fromRGB(255, 214, 150),
		Count = 10,
		Size = 0.16,
		Speed = 18,
		Life = 0.3,
		Gravity = -40,
		Glow = 1,
		Sound = "ImpactMetal",
		Hole = Color3.fromRGB(18, 18, 20),
	},
	Wood = {
		Color = Color3.fromRGB(120, 92, 62),
		Count = 6,
		Size = 0.22,
		Speed = 10,
		Life = 0.6,
		Gravity = -30,
		Glow = 0,
		Sound = "ImpactWood",
		Chips = { Count = 5, Color = Color3.fromRGB(150, 118, 80) },
		Hole = Color3.fromRGB(34, 24, 16),
	},
	Water = { Color = Color3.fromRGB(150, 160, 175), Count = 14, Size = 0.18, Speed = 12, Life = 0.5, Gravity = -50, Glow = 0, Sound = "ImpactWater" },
	Glass = {
		Color = Color3.fromRGB(200, 220, 235),
		Count = 8,
		Size = 0.12,
		Speed = 10,
		Life = 0.6,
		Gravity = -40,
		Glow = 0.4,
		Sound = "BreakGlass",
		Hole = Color3.fromRGB(220, 230, 235),
	},
	Soft = { Color = Color3.fromRGB(90, 86, 80), Count = 6, Size = 0.3, Speed = 5, Life = 0.6, Gravity = -4, Glow = 0, Sound = "ImpactDirt" },
}
Impacts.Look = LOOK

local folder
local holes = {}
local rayParams = RaycastParams.new()
rayParams.FilterType = Enum.RaycastFilterType.Exclude

local function fx()
	if folder and folder.Parent then return folder end
	folder = Instance.new("Folder")
	folder.Name = "RoundMarks"
	folder.Parent = workspace
	return folder
end

local function burst(position, normal, spec)
	local anchor = Instance.new("Part")
	anchor.Name = "ImpactFx"
	anchor.Anchored, anchor.CanCollide, anchor.CanQuery, anchor.CanTouch, anchor.CastShadow = true, false, false, false, false
	anchor.Transparency = 1
	anchor.Size = Vector3.new(0.2, 0.2, 0.2)
	-- the emitter throws out of the surface: Top of a part faces +Y, so turn +Y onto the normal
	anchor.CFrame = CFrame.lookAt(position, position + normal) * CFrame.Angles(-math.pi / 2, 0, 0)
	local e = Instance.new("ParticleEmitter")
	e.Color = ColorSequence.new(spec.Color)
	e.LightEmission = spec.Glow
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, spec.Size), NumberSequenceKeypoint.new(1, spec.Size * (if spec.Glow > 0.5 then 0 else 2.2)) })
	e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.1), NumberSequenceKeypoint.new(1, 1) })
	e.Lifetime = NumberRange.new(spec.Life * 0.5, spec.Life)
	e.Speed = NumberRange.new(spec.Speed * 0.4, spec.Speed)
	e.SpreadAngle = Vector2.new(35, 35)
	e.Acceleration = Vector3.new(0, spec.Gravity, 0)
	e.Drag = if spec.Glow > 0.5 then 1 else 3
	e.Rate, e.Enabled = 0, false
	e.EmissionDirection = Enum.NormalId.Top
	e.Parent = anchor
	anchor.Parent = fx()
	e:Emit(spec.Count)
	Debris:AddItem(anchor, spec.Life + 0.2)
end

local function chips(position, normal, spec)
	for _ = 1, spec.Count do
		local p = Instance.new("Part")
		p.Name = "Chip"
		p.Size = Vector3.new(0.12 + math.random() * 0.1, 0.08, 0.12 + math.random() * 0.1)
		p.Color, p.Material = spec.Color, Enum.Material.Concrete
		p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = false, false, false, false
		p.CFrame = CFrame.new(position + normal * 0.15) * CFrame.Angles(math.random() * 6, math.random() * 6, math.random() * 6)
		local out = normal * (4 + math.random() * 6) + Vector3.new(math.random() * 4 - 2, math.random() * 3, math.random() * 4 - 2)
		p.AssemblyLinearVelocity = out
		p.Parent = fx()
		Debris:AddItem(p, 0.8)
	end
end

local function hole(part, position, normal, color)
	if not (part.Anchored and part.CanCollide) then return end
	local h = Instance.new("Part")
	h.Name = "RoundHole"
	h.Shape = Enum.PartType.Cylinder
	h.Anchored, h.CanCollide, h.CanQuery, h.CanTouch, h.CastShadow = true, false, false, false, false
	local d = 0.16 + math.random() * 0.08
	h.Size = Vector3.new(0.02, d, d)
	h.Color, h.Material = color, Enum.Material.SmoothPlastic
	-- a cylinder's axis is its X: turn X onto the normal, a hair off the face
	h.CFrame = CFrame.lookAt(position + normal * 0.012, position + normal * 2) * CFrame.Angles(0, math.pi / 2, 0)
	-- the hole lives inside what it was shot into, so a wall that is broken or rebuilt takes its holes with it
	h.Parent = if part:IsA("Terrain") then fx() else part
	table.insert(holes, { Part = h, Until = os.clock() + C.HoleLife })
	while #holes > C.HoleCap do
		local old = table.remove(holes, 1)
		old.Part:Destroy()
	end
end

-- The kind of surface a part is.
function Impacts.KindOf(part, material)
	if part:IsA("Terrain") then return KINDS[material] or "Stone" end -- terrain: the voxel's own material
	local tagged = part:GetAttribute("Surface")
	if tagged == "Metal" then return "Metal" end
	if tagged == "Rubber" then return "Soft" end
	if part:GetAttribute("Puddle") then return "Water" end
	return KINDS[part.Material] or "Stone"
end

-- distance from point p to the segment a-b
local function segDistance(p, a, b)
	local ab = b - a
	local len2 = ab:Dot(ab)
	if len2 < 1e-6 then return (p - a).Magnitude end
	local u = math.clamp((p - a):Dot(ab) / len2, 0, 1)
	return (p - (a + ab * u)).Magnitude
end
Impacts.SegDistance = segDistance

function Impacts.Round(shooter, muzzle, hitAt, noise)
	if typeof(muzzle) ~= "Vector3" or typeof(hitAt) ~= "Vector3" then return nil end
	local line = hitAt - muzzle
	if line.Magnitude < 0.1 then return nil end
	local dir = line.Unit
	-- a near miss: the crack of a round going past your head
	local cam = workspace.CurrentCamera
	local mine = shooter == player.Character
	if cam and not mine then
		local eye = cam.CFrame.Position
		local miss = segDistance(eye, muzzle, hitAt)
		if miss <= C.NearMiss and (hitAt - eye).Magnitude > 1.5 then
			local past = muzzle + dir * math.clamp((eye - muzzle):Dot(dir), 0, line.Magnitude)
			local subsonic = type(noise) == "number" and noise <= C.Subsonic
			Sounds.Play(if subsonic then "BulletWhiz" else "BulletCrack", past, { Volume = 0.5 + 0.5 * (1 - miss / C.NearMiss) })
			cam.CFrame = cam.CFrame * CFrame.Angles((math.random() - 0.5) * C.NearShake, (math.random() - 0.5) * C.NearShake, 0)
		end
	end
	-- what it struck
	local ignore = { fx() }
	if typeof(shooter) == "Instance" then table.insert(ignore, shooter) end
	if cam then table.insert(ignore, cam) end
	rayParams.FilterDescendantsInstances = ignore
	local result = workspace:Raycast(hitAt - dir * 1.5, dir * 3, rayParams)
	if not result then return nil end
	return Impacts.Land(result.Instance, result.Position, result.Normal, result.Material)
end

-- The sound of a suppressed rifle's shot from `from` (a part or point), in layers that each carry their own distance:
-- the can's cough, the action cycling (only up close), the street throwing it back (far). Returns false for any
-- other gun (Main plays its usual report).
function Impacts.Report(from, noise)
	if type(noise) ~= "number" or noise <= C.Subsonic or noise >= C.Suppressed then return false end
	Sounds.Play("ShotSuppressed", from)
	Sounds.Play("ShotMechanism", from)
	Sounds.Play("ShotSuppressedTail", from, { Pitch = 0.92 + math.random() * 0.16 })
	return true
end

-- What a round does to the part it struck at `position` (surface `normal`). Returns the kind, or "Body".
function Impacts.Land(part, position, normal, material)
	local body = part:FindFirstAncestorOfClass("Model")
	if body and body:FindFirstChildOfClass("Humanoid") then return "Body" end -- blood is the hit's own business
	local kind = Impacts.KindOf(part, material)
	local spec = LOOK[kind]
	burst(position, normal, spec)
	if spec.Chips then chips(position, normal, spec.Chips) end
	if spec.Hole then hole(part, position, normal, spec.Hole) end
	Sounds.Play(spec.Sound, position, if kind == "Glass" then { Volume = 0.3, Pitch = 1.6 } else nil)
	return kind
end

-- A round that landed at `position` on a surface facing `normal`, with no part named (the Front's "Impact" event):
-- a short ray into the surface finds what it struck. Returns the kind, or nil when nothing is there.
function Impacts.At(position, normal)
	if typeof(position) ~= "Vector3" then return nil end
	local n = if typeof(normal) == "Vector3" and normal.Magnitude > 0.1 then normal.Unit else Vector3.yAxis
	local ignore = { fx() }
	if workspace.CurrentCamera then table.insert(ignore, workspace.CurrentCamera) end
	rayParams.FilterDescendantsInstances = ignore
	local result = workspace:Raycast(position + n * 0.5, -n * 1.2, rayParams)
	if not result then return nil end
	return Impacts.Land(result.Instance, result.Position, result.Normal, result.Material)
end

function Impacts.Holes() return #holes end

function Impacts.Clear()
	for _, h in holes do h.Part:Destroy() end
	table.clear(holes)
end

-- ===== rain on the street =====
local puddles = nil
Impacts.Puddles = {} -- the city's puddles while the hour rains (client/Weather keeps this list)
local function findPuddles()
	puddles = {}
	for _, d in workspace:GetDescendants() do
		if d:IsA("BasePart") and d:GetAttribute("Puddle") then table.insert(puddles, d) end
	end
end

local function ripple(part)
	local s = part.Size
	local top = part.CFrame * CFrame.new((math.random() - 0.5) * s.X * 0.9, s.Y / 2 + 0.01, (math.random() - 0.5) * s.Z * 0.9)
	local r = Instance.new("Part")
	r.Name = "Ripple"
	r.Shape = Enum.PartType.Cylinder
	r.Anchored, r.CanCollide, r.CanQuery, r.CanTouch, r.CastShadow = true, false, false, false, false
	r.Material = Enum.Material.Glass
	r.Color = Color3.fromRGB(150, 160, 180)
	r.Transparency = 0.55
	r.Size = Vector3.new(0.02, 0.1, 0.1)
	r.CFrame = CFrame.new(top.Position) * CFrame.Angles(0, 0, math.pi / 2)
	r.Parent = fx()
	TweenService:Create(r, TweenInfo.new(0.7, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = Vector3.new(0.02, 1.4, 1.4), Transparency = 1 }):Play()
	Debris:AddItem(r, 0.75)
end

local function splash(position)
	local d = Instance.new("Part")
	d.Name = "Drop"
	d.Anchored, d.CanCollide, d.CanQuery, d.CanTouch, d.CastShadow = true, false, false, false, false
	d.Material = Enum.Material.Glass
	d.Color = Color3.fromRGB(170, 180, 200)
	d.Transparency = 0.4
	d.Size = Vector3.new(0.06, 0.25, 0.06)
	d.CFrame = CFrame.new(position + Vector3.new(0, 0.12, 0))
	d.Parent = fx()
	TweenService:Create(d, TweenInfo.new(0.18), { Size = Vector3.new(0.3, 0.02, 0.3), Transparency = 1 }):Play()
	Debris:AddItem(d, 0.2)
end

local wetParams = RaycastParams.new()
wetParams.FilterType = Enum.RaycastFilterType.Exclude

function Impacts.Wet(dt)
	local cam = workspace.CurrentCamera
	if not cam then return 0 end
	local here = cam.CFrame.Position
	if not puddles then findPuddles() end
	local made = 0
	local near = {}
	for _, list in { puddles, Impacts.Puddles } do
		for _, p in list do
			if p.Parent and (p.Position - here).Magnitude <= W.Radius then table.insert(near, p) end
		end
	end
	if #near > 0 then
		local n = W.Ripples * dt
		n = math.floor(n) + (if math.random() < n % 1 then 1 else 0)
		for _ = 1, n do
			ripple(near[math.random(1, #near)])
			made += 1
		end
	end
	local m = W.Splashes * dt
	m = math.floor(m) + (if math.random() < m % 1 then 1 else 0)
	wetParams.FilterDescendantsInstances = { fx(), cam, player.Character }
	for _ = 1, m do
		local x, z = (math.random() - 0.5) * 40, (math.random() - 0.5) * 40
		local from = here + Vector3.new(x, 20, z)
		local hit = workspace:Raycast(from, Vector3.new(0, -60, 0), wetParams)
		if hit and hit.Normal.Y > 0.7 then
			splash(hit.Position)
			made += 1
		end
	end
	return made
end

-- air: Endeavor's client/Air (the street's rain); the Front passes nothing.
function Impacts.Start(air)
	local ok, Air = air ~= nil, air
	RunService.RenderStepped:Connect(function(dt)
		local now = os.clock()
		while holes[1] and holes[1].Until <= now do
			local old = table.remove(holes, 1)
			old.Part:Destroy()
		end
		if ok and Air.Current and (Air.Current() == "Street" or (Air.RainOn and Air.RainOn())) then Impacts.Wet(math.min(dt, 0.1)) end
	end)
	-- the sentries' radios: a squelch at the one who called
	Remotes.World.OnClientEvent:Connect(function(kind, model)
		if kind == "Radio" and typeof(model) == "Instance" then
			local at = model:FindFirstChild("Head") or model:FindFirstChild("HumanoidRootPart")
			if at then Sounds.Play("RadioSquelch", at) end
		elseif kind == "StreetReset" then
			puddles = nil
		elseif kind == "Dematerialize" then
			Impacts.Clear() -- the hour remakes the city: the walls come back whole
		end
		if kind == "StreetReset" then
			Impacts.Clear()
		end
	end)
end

return Impacts
