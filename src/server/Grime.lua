-- Grime and moss on the ruined city (2026-12-25, Andy's card "Near pockets and drains only"; Config.Grime).
-- The city's ground is walked in a grid every Step studs at street level. Where the sky is open, a share of the
-- points get a stain on the ground (grime, oil on the road); a share look sideways for a standing wall and paint
-- it: soot running down from a sill, rust under metal, a tide mark, damp at the foot. Moss grows only within
-- MossBand of a green pocket's edge or a sludge bank (docs/LORE.md: green survives only in sparse pockets), on the
-- ground and at the foot of the walls there. Each stain is a Decal on a thin invisible part; nothing collides,
-- nothing is hit by rounds or rays (CanQuery false), and the cycle leaves it (grime outlives the hour).
-- Pictures: tools/textures/weather.py -> Assets.Weather.
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared.Config)
local Assets = require(Shared.Assets)
local Megacity = require(Shared.Megacity)

local Grime = {}
local G = Config.Grime

Grime.Counts = { Ground = 0, Wall = 0, Moss = 0 }

local folder
local function holder()
	if not folder or not folder.Parent then
		folder = Instance.new("Folder")
		folder.Name = "Grime"
		folder.Parent = workspace
	end
	return folder
end

local function texture(name)
	local id = Assets.Weather and Assets.Weather[name]
	return if id and id ~= 0 then "rbxassetid://" .. id else nil
end

-- How mossy a point is: 1 at a pocket's edge or a sludge bank, 0 past MossBand.
function Grime.Moss(position)
	local best = 0
	for _, p in Megacity.Pockets do
		local d = Vector3.new(position.X - p.Center.X, 0, position.Z - p.Center.Z).Magnitude
		local out = d - p.Radius * 0.85
		if out < G.MossBand then best = math.max(best, 1 - math.max(out, 0) / G.MossBand) end
	end
	for _, s in Megacity.Sludge do
		if math.abs(position.Y - s.Center.Y) > 12 then continue end
		local dx, dz = position.X - s.Center.X, position.Z - s.Center.Z
		local out
		if s.Radius then
			out = math.abs(math.sqrt(dx * dx + dz * dz) - s.Radius)
		else
			local ox, oz = math.max(math.abs(dx) - s.Half.X, 0), math.max(math.abs(dz) - s.Half.Z, 0)
			out = if ox == 0 and oz == 0 then 0 else math.sqrt(ox * ox + oz * oz)
		end
		local band = G.MossBand * 0.5
		if out < band then best = math.max(best, 1 - out / band) end
	end
	return best
end

local function stain(name, cf, size, face, transparency)
	local id = texture(name)
	if not id then return nil end
	local p = Instance.new("Part")
	p.Name = "Grime_" .. name
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Transparency = 1
	p.Size = size
	p.CFrame = cf
	local d = Instance.new("Decal")
	d.Texture = id
	d.Face = face
	d.Transparency = transparency
	d.Parent = p
	p.Parent = holder()
	return p
end

local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Exclude
params.IgnoreWater = true

local function solid(inst)
	if not inst:IsA("BasePart") or not inst.Anchored or not inst.CanCollide then return false end
	local model = inst:FindFirstAncestorOfClass("Model")
	if model and (model:FindFirstChildOfClass("Humanoid") or CollectionService:HasTag(model, "Destructible") or model:GetAttribute("Clutter")) then
		return false
	end
	return true
end

local GROUND = {
	[Enum.Material.Asphalt] = true,
	[Enum.Material.Concrete] = true,
	[Enum.Material.Pavement] = true,
	[Enum.Material.Cobblestone] = true,
	[Enum.Material.Slate] = true,
	[Enum.Material.Ground] = true,
	[Enum.Material.Mud] = true,
	[Enum.Material.Rock] = true,
	[Enum.Material.Grass] = true,
}
local METAL = { [Enum.Material.Metal] = true, [Enum.Material.CorrodedMetal] = true, [Enum.Material.DiamondPlate] = true }

local DIRS = { Vector3.xAxis, -Vector3.xAxis, Vector3.zAxis, -Vector3.zAxis }

local function wall(rng, hit, moss)
	local at = hit.Position
	local n = Vector3.new(hit.Normal.X, 0, hit.Normal.Z)
	if n.Magnitude < 0.9 then return false end
	n = n.Unit
	-- a tall face: the same wall answers a ray 12 studs up
	local high = workspace:Raycast(at + n * 3 + Vector3.new(0, 12, 0), -n * 6, params)
	local tall = high ~= nil and math.abs(high.Distance - 3) < 1.5
	local ground = at.Y - 3
	local name, w, h, bottom
	if moss > 0 and rng:NextNumber() < 0.35 + 0.6 * moss then
		name, w, h, bottom = "MossWall", rng:NextNumber(6, 14), rng:NextNumber(2.5, 5) * (0.6 + moss * 0.6), ground
	else
		local roll = rng:NextNumber()
		if tall and roll < 0.42 then
			name, w, h = "Soot", rng:NextNumber(6, 14), rng:NextNumber(12, 26)
			bottom = ground + rng:NextNumber(1, 5)
		elseif tall and roll < 0.62 then
			name, w, h = "Water", rng:NextNumber(6, 12), rng:NextNumber(8, 16)
			bottom = ground + rng:NextNumber(0, 3)
		elseif roll < 0.78 and (METAL[hit.Material] or rng:NextNumber() < 0.3) then
			name, w, h = "Rust", rng:NextNumber(1.5, 3.5), rng:NextNumber(6, 14)
			bottom = ground + rng:NextNumber(0.5, 4)
		else
			name, w, h, bottom = "Damp", rng:NextNumber(8, 16), rng:NextNumber(2.5, 5), ground
		end
	end
	local center = Vector3.new(at.X, bottom + h / 2, at.Z) + n * 0.04
	local cf = CFrame.lookAt(center, center + n)
	if stain(name, cf, Vector3.new(w, h, 0.05), Enum.NormalId.Front, rng:NextNumber(0.05, 0.35)) then
		Grime.Counts.Wall += 1
		if name == "MossWall" then
			Grime.Counts.Moss += 1
		end
		return true
	end
	return false
end

local function groundStain(rng, hit, moss)
	local name, size
	if moss > 0 and rng:NextNumber() < 0.3 + 0.6 * moss then
		name, size = "MossGround", rng:NextNumber(4, 10) * (0.6 + moss * 0.6)
	elseif hit.Material == Enum.Material.Asphalt and rng:NextNumber() < 0.4 then
		name, size = "Oil", rng:NextNumber(3, 7)
	else
		name, size = "Grime", rng:NextNumber(5, 13)
	end
	if not GROUND[hit.Material] and name ~= "MossGround" then return false end
	local cf = CFrame.new(hit.Position + Vector3.new(0, 0.03, 0)) * CFrame.Angles(0, rng:NextNumber(0, math.pi * 2), 0)
	if stain(name, cf, Vector3.new(size, 0.05, size), Enum.NormalId.Top, rng:NextNumber(0.1, 0.4)) then
		Grime.Counts.Ground += 1
		if name == "MossGround" then
			Grime.Counts.Moss += 1
		end
		return true
	end
	return false
end

Grime.Ground, Grime.Wall = groundStain, wall -- tests: one stain from a hit

-- Walks the city's ground. Returns how many stains were placed.
function Grime.Init()
	if not (G and G.Enabled) or not Assets.Weather then return 0 end
	local t0 = os.clock()
	local rng = Random.new(G.Seed)
	local b = Megacity.Bounds
	local top = Megacity.Top
	params.FilterDescendantsInstances = { holder() }
	local placed = 0
	local x = b.X0 + G.Step / 2
	while x < b.X1 and placed < G.Max do
		local z = b.Z0 + G.Step / 2
		while z < b.Z1 and placed < G.Max do
			local px, pz = x + rng:NextNumber(-0.4, 0.4) * G.Step, z + rng:NextNumber(-0.4, 0.4) * G.Step
			local rollGround, rollWall = rng:NextNumber(), rng:NextNumber()
			local hit = workspace:Raycast(Vector3.new(px, top + 7, pz), Vector3.new(0, -20, 0), params)
			if
				hit
				and hit.Normal.Y > 0.9
				and solid(hit.Instance)
				and not workspace:Raycast(hit.Position + Vector3.new(0, 1, 0), Vector3.new(0, 300, 0), params)
			then
				local moss = Grime.Moss(hit.Position)
				if rollGround < G.Ground + moss * 0.4 and groundStain(rng, hit, moss) then
					placed += 1
				end
				if rollWall < G.WallShare then
					local from = hit.Position + Vector3.new(0, 3, 0)
					local best
					for _, d in DIRS do
						local w = workspace:Raycast(from, d * G.Wall, params)
						if w and math.abs(w.Normal.Y) < 0.2 and solid(w.Instance) and (not best or w.Distance < best.Distance) then best = w end
					end
					if best and wall(rng, best, moss) then
						placed += 1
					end
				end
			end
			z += G.Step
		end
		x += G.Step
		if math.floor((x - b.X0) / G.Step) % 12 == 0 then task.wait() end
	end
	print(("[Grime] %d ground, %d walls, %d moss in %.1fs"):format(Grime.Counts.Ground, Grime.Counts.Wall, Grime.Counts.Moss, os.clock() - t0))
	return placed
end

return Grime
