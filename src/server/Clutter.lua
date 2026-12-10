-- Street clutter (detail pass, 2026-12-10; Andy: "Add lots": posters, graffiti, readable signs, trash, cables).
-- City's tower() hands every standing kit building here: its faces get pasted posters, graffiti, blade signs,
-- shop banners and meter boxes, its foot gets bin bags, skips, pallets and cable drums, the street in front of it
-- a few jersey barriers; City.buildDistrict then strings sagging cables between neighbouring buildings.
-- Models: tools/models/clutter.py -> Assets.Clutter. Wall pieces face their LookVector (back on the wall).
-- Everything is cosmetic: it is not salvage, the cycle does not reset it, and only skips, barriers,
-- pallets and drums collide (cover).
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Config = require(Shared.Config)
local Assets = require(Shared.Assets)
local ModelAssets = require(script.Parent.Common.ModelAssets)

local Clutter = {}

local C = Config.Clutter
local SOLID = { Dumpster = true, Barrier = true, Pallets = true, CableDrum = true }

local function pick(list, rng)
	local ids = {}
	for _, name in list do
		local id = Assets.Clutter[name]
		if id and id ~= 0 then table.insert(ids, { name, id }) end
	end
	if #ids == 0 then return nil end
	local e = ids[rng:NextInteger(1, #ids)]
	return e[1], e[2]
end

-- Places one clutter model: bottom centre on `at`, facing `normal` (out of the wall), the back on the wall.
local function place(name, id, at, normal, parent, back)
	local cf = CFrame.lookAt(at, at + normal)
	local model, size = ModelAssets.Spawn(id, cf, "Clutter", parent)
	if not model then return nil end
	if back then model:PivotTo(cf + normal * (size.Z / 2 + 0.02)) end
	local kind = string.match(name, "^(%a+)")
	model:SetAttribute("Clutter", kind)
	local solid = SOLID[kind] == true
	for _, p in model:GetDescendants() do
		if p:IsA("BasePart") then
			p.CanCollide = solid
			p.CanTouch = false
			if not solid then p.CastShadow = p.Size.Magnitude > 2 end
		end
	end
	return model, size
end

-- A neon tube on a sign lights the wall under it (a share of signs, Config.Clutter.LightShare).
local function glow(model, rng)
	if rng:NextNumber() > C.LightShare then return end
	for _, p in model:GetDescendants() do
		if p:IsA("BasePart") and p.Material == Enum.Material.Neon then
			local light = Instance.new("PointLight")
			light.Color = p.Color
			light.Range, light.Brightness, light.Shadows = C.LightRange, C.LightBrightness, false
			light.Parent = p
			return
		end
	end
end

-- Where the wall really is: the nearest of a few rays at the given heights, cast from out in the street at the
-- building only; falls back to the bounding box face.
local function wallAt(model, facePoint, normal, heights)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { model }
	local best
	for _, h in heights do
		local from = facePoint + normal * 6 + Vector3.new(0, h, 0)
		local hit = workspace:Raycast(from, -normal * 14, params)
		if hit and (not best or hit.Distance < best) then best = hit.Distance end
	end
	if best then return facePoint + normal * (6 - best) end
	return facePoint
end

-- The four street faces of a building: { point on the ground at the face's middle, normal, width }.
local function faces(model)
	local cf, size = model:GetBoundingBox()
	local out = {}
	for _, axis in { Vector3.xAxis, -Vector3.xAxis, Vector3.zAxis, -Vector3.zAxis } do
		local n = cf:VectorToWorldSpace(axis)
		n = Vector3.new(math.round(n.X), 0, math.round(n.Z))
		local half = if math.abs(axis.X) > 0 then size.X / 2 else size.Z / 2
		local width = if math.abs(axis.X) > 0 then size.Z else size.X
		local mid = cf.Position + n * half
		table.insert(out, { Point = Vector3.new(mid.X, cf.Position.Y - size.Y / 2, mid.Z), Normal = n, Width = width })
	end
	return out
end

Clutter.Built = {}
-- its own stream, so the city's fixed-seed layout and prop picks do not move when clutter changes
Clutter.Rng = Random.new(4242)

-- Dresses one standing kit building. Returns how many pieces were placed.
function Clutter.Dress(model, rng, parent)
	if not (C and C.Enabled) or not Assets.Clutter then return 0 end
	local count = 0
	local along = function(face, share)
		local side = face.Normal:Cross(Vector3.yAxis)
		return face.Point + side * ((rng:NextNumber() - 0.5) * face.Width * share)
	end
	for _, face in faces(model) do
		if face.Width < 8 then continue end
		-- wall pieces: one per WallEvery studs of face, at most WallMax
		local n = math.min(C.WallMax, math.floor(face.Width / C.WallEvery + rng:NextNumber()))
		for _ = 1, n do
			local roll = rng:NextNumber()
			local list, heights = C.Wall.Paper, { 2, 3.5, 5 }
			if roll < C.Wall.SignShare then
				list, heights = C.Wall.Signs, { 9, 12, 15 }
			elseif roll < C.Wall.SignShare + C.Wall.BannerShare then
				list, heights = C.Wall.Banners, { 6.6, 7.6, 8.6 }
			end
			local name, id = pick(list, rng)
			if name then
				local at = wallAt(model, along(face, 0.8), face.Normal, heights)
				local m = place(name, id, at, face.Normal, parent, true)
				if m then
					count += 1
					if list ~= C.Wall.Paper then glow(m, rng) end
				end
			end
		end
		-- the foot of the wall
		if rng:NextNumber() < C.Ground.Share then
			local name, id = pick(C.Ground.Wall, rng)
			if name then
				local at = wallAt(model, along(face, 0.7), face.Normal, { 0.8, 2 })
				if place(name, id, at, face.Normal, parent, true) then
					count += 1
				end
			end
		end
		-- out in the street
		if rng:NextNumber() < C.Ground.StreetShare then
			local name, id = pick(C.Ground.Street, rng)
			if name then
				local at = along(face, 0.6) + face.Normal * rng:NextNumber(C.Ground.StreetOut[1], C.Ground.StreetOut[2])
				local yaw = face.Normal:Cross(Vector3.yAxis) * (if rng:NextNumber() < 0.5 then 1 else -1)
				local dir = (yaw + face.Normal * rng:NextNumber(-0.3, 0.3)).Unit
				if place(name, id, at, dir, parent, false) then
					count += 1
				end
			end
		end
	end
	table.insert(Clutter.Built, model)
	return count
end

-- Sags `count` dark cables between two points (Beams between attachments on the terrain).
local function cable(a, b, droop, parent)
	local holder = workspace.Terrain
	local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
	-- each attachment's X axis points down, so both curve handles hang below the line
	local down = CFrame.fromMatrix(Vector3.zero, Vector3.new(0, -1, 0), Vector3.new(1, 0, 0))
	a0.CFrame = CFrame.new(a) * down
	a1.CFrame = CFrame.new(b) * down
	a0.Name, a1.Name = "ClutterCable", "ClutterCable"
	a0.Parent, a1.Parent = holder, holder
	local beam = Instance.new("Beam")
	beam.Attachment0, beam.Attachment1 = a0, a1
	beam.CurveSize0, beam.CurveSize1 = droop * 1.33, -droop * 1.33
	beam.Width0, beam.Width1 = C.Cables.Width, C.Cables.Width
	beam.Color = ColorSequence.new(C.Cables.Color)
	beam.FaceCamera = true
	beam.Segments = 12
	beam.LightInfluence = 1
	beam.Name = "ClutterCable"
	beam.Parent = parent
	return beam
end

-- Strings cables across the streets between neighbouring buildings dressed since the last call.
function Clutter.Wires(rng, parent)
	if not (C and C.Enabled) then
		Clutter.Built = {}
		return 0
	end
	local list, made = Clutter.Built, 0
	Clutter.Built = {}
	for i, ma in list do
		local ca, sa = ma:GetBoundingBox()
		for j = i + 1, #list do
			local mb = list[j]
			local cb, sb = mb:GetBoundingBox()
			local d = cb.Position - ca.Position
			local flat = Vector3.new(d.X, 0, d.Z)
			-- only the next building along a row or a column, across one street
			local square = math.min(math.abs(flat.X), math.abs(flat.Z)) < C.Cables.Square
			if not square or flat.Magnitude > C.Cables.Reach or rng:NextNumber() > C.Cables.Share then continue end
			-- below the lower roof, measured from the ground
			local ground = math.min(ca.Position.Y - sa.Y / 2, cb.Position.Y - sb.Y / 2)
			local hi = math.min(C.Cables.Height[2], math.min(sa.Y, sb.Y) - 2)
			if hi < C.Cables.Height[1] then continue end
			local dir = flat.Unit
			for _ = 1, rng:NextInteger(1, C.Cables.PerPair) do
				local h = ground + rng:NextNumber(C.Cables.Height[1], hi)
				local side = dir:Cross(Vector3.yAxis) * rng:NextNumber(-6, 6)
				local mid = Vector3.new(ca.Position.X, 0, ca.Position.Z):Lerp(Vector3.new(cb.Position.X, 0, cb.Position.Z), 0.5) + side
				local params = RaycastParams.new()
				params.FilterType = Enum.RaycastFilterType.Include
				params.FilterDescendantsInstances = { ma, mb }
				local y = Vector3.new(0, h, 0)
				local ha = workspace:Raycast(mid + y, -dir * flat.Magnitude, params)
				local hb = workspace:Raycast(mid + y, dir * flat.Magnitude, params)
				if ha and hb and (hb.Position - ha.Position).Magnitude > 6 then
					local span = (hb.Position - ha.Position).Magnitude
					cable(ha.Position + ha.Normal * 0.1, hb.Position + hb.Normal * 0.1, span * rng:NextNumber(C.Cables.Droop[1], C.Cables.Droop[2]), parent)
					made += 1
				end
			end
		end
	end
	return made
end

return Clutter
