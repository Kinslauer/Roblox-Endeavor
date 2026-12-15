--!nocheck
-- The shoulder camera never sits inside a body (owner, 2026-12-15, of the "darkness arc" clip, where the camera ended
-- inside the armoured sentry: "both": the camera pushes out or up so it never enters a body, and if there is no room
-- the body it is in fades see-through). Roblox's own wall check, and Intro.GuardCamera after it, both let the camera
-- through characters on purpose, so a body that stands behind you swallowed the view.
--
-- Each render step (after the camera scripts, the shake, the lock-on and the wall guard) every body near the camera is
-- a capsule round its root (Swings.ScaleOf sizes it). When the camera is inside one it is lifted over it, else pulled in
-- toward the head along its own line; it keeps looking at the point it looked at, so the reticle stays on its target.
-- Only when neither fits does the body fade (LocalTransparencyModifier, put back when the camera leaves).
--
-- The same step keeps the own melee weapon out of the way (owner: "a swing path that passes beside the target, not in
-- front of the camera"): while it crosses the line from the camera to what the camera looks at, it is drawn faint.
-- Tuning: Config.CameraClear.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("Config"))
local Swings = require(Shared:WaitForChild("Swings"))
local Weapons = require(Shared:WaitForChild("Weapons"))

local player = Players.LocalPlayer
local CameraClear = {}

local function C()
	return Config.CameraClear
		or { Radius = 1.25, Margin = 0.55, Top = 2.5, MaxLift = 4, MinPull = 1.2, Rate = 22, Fade = 0.75, Range = 16, WeaponClear = 0.7, WeaponFade = 0.7 }
end

local faded = {} -- part -> the LocalTransparencyModifier it had before
local weaponFaded = {}
local offset = Vector3.zero
local wallParams = RaycastParams.new()
wallParams.FilterType = Enum.RaycastFilterType.Exclude

-- a body's capsule: the axis from the feet to the top of the head, and its radius
function CameraClear.Capsule(char)
	local root = char:FindFirstChild("HumanoidRootPart")
	local hum = char:FindFirstChildOfClass("Humanoid")
	if not (root and hum) or hum.Health <= 0 then return nil end
	local c = C()
	local scale = Swings.ScaleOf(char)
	local up = Vector3.yAxis
	local bottom = root.Position - up * (hum.HipHeight + root.Size.Y / 2 - c.Radius * scale)
	local top = root.Position + up * (c.Top * scale)
	return bottom, top, c.Radius * scale
end

local function axisPoint(p, a, b)
	local ab = b - a
	local t = math.clamp((p - a):Dot(ab) / math.max(ab:Dot(ab), 1e-6), 0, 1)
	return a + ab * t
end

-- how far p is inside the capsule (> 0 = inside, counting the camera's margin)
function CameraClear.Depth(p, bottom, top, radius) return radius + C().Margin - (p - axisPoint(p, bottom, top)).Magnitude end

-- the bodies the camera could be in: other players and every NPC within Range
function CameraClear.Bodies(pos)
	local list = {}
	local range = C().Range
	local function consider(model)
		if model and model ~= player.Character and model.Parent then
			local root = model:FindFirstChild("HumanoidRootPart")
			if root and (root.Position - pos).Magnitude <= range then
				local bottom, top, radius = CameraClear.Capsule(model)
				if bottom then table.insert(list, { model = model, bottom = bottom, top = top, radius = radius }) end
			end
		end
	end
	for _, other in Players:GetPlayers() do
		consider(other.Character)
	end
	for _, model in CollectionService:GetTagged("NPC") do
		if typeof(model) == "Instance" and model:IsA("Model") then consider(model) end
	end
	return list
end

local function clearOf(p, bodies)
	for _, b in bodies do
		if CameraClear.Depth(p, b.bottom, b.top, b.radius) > 0 then return false, b end
	end
	return true
end

local function wallBetween(a, b)
	local d = b - a
	if d.Magnitude < 1e-3 then return false end
	wallParams.FilterDescendantsInstances = { player.Character, workspace.CurrentCamera }
	local hit = workspace:Raycast(a, d, wallParams)
	return hit ~= nil and hit.Instance.CanCollide
end

-- Where the camera should be instead of p (nil = it is clear, false = no room: fade the body instead).
-- head = the own head (the pull-in line ends there); bodies from CameraClear.Bodies.
function CameraClear.Solve(p, head, bodies)
	local ok, inside = clearOf(p, bodies)
	if ok then return nil end
	local c = C()
	-- over it: the least lift that clears every body here, if the space above is open
	local lifted = p
	for _ = 1, 4 do
		local fine, b = clearOf(lifted, bodies)
		if fine then break end
		local flat = (lifted - axisPoint(lifted, b.bottom, b.top)) * Vector3.new(1, 0, 1)
		local room = b.radius + c.Margin
		local over = b.top.Y + math.sqrt(math.max(room * room - flat.Magnitude * flat.Magnitude, 0)) + 0.05
		lifted = Vector3.new(lifted.X, math.max(over, lifted.Y + 0.05), lifted.Z)
	end
	if clearOf(lifted, bodies) and lifted.Y - p.Y <= c.MaxLift and not wallBetween(p, lifted) then return lifted end
	-- in toward the head along the camera's own line
	local span = p - head
	local dist = span.Magnitude
	if dist > c.MinPull then
		local step = 0.25
		local d = dist - step
		while d >= c.MinPull do
			local q = head + span.Unit * d
			if clearOf(q, bodies) then return q end
			d -= step
		end
	end
	return false, inside
end

local function fade(model, amount)
	for _, part in model:GetDescendants() do
		if (part:IsA("BasePart") or part:IsA("Decal")) and faded[part] == nil then
			faded[part] = part.LocalTransparencyModifier
			part.LocalTransparencyModifier = math.max(part.LocalTransparencyModifier, amount)
		end
	end
end

local function restore(keep)
	for part, was in faded do
		if not (keep and part:IsDescendantOf(keep)) then
			if part.Parent then part.LocalTransparencyModifier = was end
			faded[part] = nil
		end
	end
end

local function weaponRestore()
	for part, was in weaponFaded do
		if part.Parent then part.LocalTransparencyModifier = was end
		weaponFaded[part] = nil
	end
end

-- the own melee weapon as a segment: from the hand to its farthest part
function CameraClear.WeaponSegment(char)
	local held = char:FindFirstChild("HeldWeapon")
	local hand = char:FindFirstChild("RightHand")
	if not (held and hand) then return nil end
	local def = Weapons.Defs[char:GetAttribute("Weapon") or ""]
	if def and Weapons.IsGun(def) then
		return nil -- a gun is aimed past the camera, never across it
	end
	local far, best = nil, -1
	for _, p in held:GetDescendants() do
		if p:IsA("BasePart") then
			local out = p.Position - hand.Position
			local d = out.Magnitude + p.Size.Magnitude * 0.5
			if d > best and out.Magnitude > 1e-3 then
				best, far = d, p.Position + out.Unit * (p.Size.Magnitude * 0.5)
			end
		end
	end
	if not far then return nil end
	return hand.Position, far, held
end

function CameraClear.Step(dt)
	local cam = workspace.CurrentCamera
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	local head = char and char:FindFirstChild("Head")
	if not (cam and root) or cam.CameraType ~= Enum.CameraType.Custom or char:GetAttribute("Cutscene") then
		restore()
		weaponRestore()
		offset = Vector3.zero
		return
	end
	local c = C()
	local p = cam.CFrame.Position
	local eye = if head then head.Position else root.Position + Vector3.new(0, 1.5, 0)
	if (p - eye).Magnitude < 1 then -- first person: nothing to clear
		restore()
		weaponRestore()
		offset = Vector3.zero
		return
	end
	local look = cam.CFrame.LookVector
	-- what the camera looks at: the point the reticle sits on, kept when the camera moves
	local aimDist = math.max((eye - p):Dot(look), 0) + 12
	local aimPoint = p + look * aimDist
	local bodies = CameraClear.Bodies(p)
	local want, inside = CameraClear.Solve(p, eye, bodies)
	local target = if want then want - p else Vector3.zero
	offset = offset:Lerp(target, 1 - math.exp(-dt * c.Rate))
	if not want and target.Magnitude < 1e-3 then
		-- easing back out after a push: never ease back into a body
		if not clearOf(p + offset, bodies) then offset = Vector3.zero end
	end
	if want then
		-- ease toward the clear spot, but never show a frame from inside the body
		local eased = p + offset
		if not clearOf(eased, bodies) then offset = target end
	end
	if offset.Magnitude > 1e-3 then
		local at = p + offset
		cam.CFrame = CFrame.lookAt(at, aimPoint)
	end
	if want == false and inside then
		restore(inside.model)
		fade(inside.model, c.Fade)
	else
		restore()
	end
	-- the own weapon across the view: faint while it lies on the line to what the camera looks at
	local a, b, held = CameraClear.WeaponSegment(char)
	local across = false
	if a then
		local from = cam.CFrame.Position
		local dist, onWeapon = Swings.SegmentDistance(a, b, from, from + cam.CFrame.LookVector * aimDist)
		across = dist < c.WeaponClear and (onWeapon - from):Dot(cam.CFrame.LookVector) > 0
	end
	if across then
		for _, part in held:GetDescendants() do
			if part:IsA("BasePart") and weaponFaded[part] == nil then
				weaponFaded[part] = part.LocalTransparencyModifier
				part.LocalTransparencyModifier = math.max(part.LocalTransparencyModifier, c.WeaponFade)
			end
		end
	else
		weaponRestore()
	end
end

function CameraClear.Start()
	-- after the camera scripts (200), the shake and lock-on (201), the aim (202) and the wall guard (203)
	RunService:BindToRenderStep("CameraClear", 204, function(dt)
		local ok, err = pcall(CameraClear.Step, dt)
		if not ok then
			warn("CameraClear: " .. tostring(err))
			RunService:UnbindFromRenderStep("CameraClear")
		end
	end)
	return CameraClear
end

return CameraClear
