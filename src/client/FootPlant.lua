-- Feet that stand on the ground they are over (2026-12-25, Andy's card "All three"; tuning Config.Weather.Feet).
-- A body standing or walking slowly over a kerb, a step or a slope has one foot hanging in the air and the other
-- sunk into the ground, because the humanoid floats at one height over the middle. Here, after the animation step
-- (Stepped), each nearby body is laid out by forward kinematics from its joints' Transforms (never from last frame's
-- parts, which already carry last frame's answer), the hips are lowered until the lower foot reaches its ground,
-- and the higher leg bends at the knee to put its sole on its own ground, the foot kept level. It fades out as the
-- body speeds up (the walk cycle owns the feet then), in the air, sitting, prone, knocked and in any cutscene.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Config"))

local FootPlant = {}
local F = Config.Weather.Feet

local SKIP = { "Cutscene", "Takedown", "Knocked", "Juggled", "Hidden", "NeckHold", "Downed" }

local function c0(j) return if j:IsA("Motor6D") then j.C0 else j.Attachment0.CFrame end
local function c1(j) return if j:IsA("Motor6D") then j.C1 else j.Attachment1.CFrame end
local function isJoint(j) return j ~= nil and (j:IsA("Motor6D") or (j:IsA("AnimationConstraint") and j.Attachment0 ~= nil and j.Attachment1 ~= nil)) end

local rigs = setmetatable({}, { __mode = "k" }) -- char -> rig or false

local function rigOf(char)
	local r = rigs[char]
	if r ~= nil then return r or nil end
	local function find(part, name)
		local p = char:FindFirstChild(part)
		local j = p and p:FindFirstChild(name)
		return if isJoint(j) then j else nil
	end
	local rig = {
		root = find("LowerTorso", "Root"),
		legs = {},
		last = {},
	}
	for _, side in { "Left", "Right" } do
		local hip, knee, ankle = find(side .. "UpperLeg", side .. "Hip"), find(side .. "LowerLeg", side .. "Knee"), find(side .. "Foot", side .. "Ankle")
		local foot = char:FindFirstChild(side .. "Foot")
		if hip and knee and ankle and foot then table.insert(rig.legs, { hip = hip, knee = knee, ankle = ankle, foot = foot }) end
	end
	if not rig.root or #rig.legs < 2 then
		rigs[char] = false
		task.delay(2, function()
			if rigs[char] == false then rigs[char] = nil end
		end) -- a body still loading
		return nil
	end
	rig.weight = 0
	rigs[char] = rig
	return rig
end

-- The joint's animation pose this frame: a Transform we wrote last frame and nobody rewrote is ours, not theirs.
local function base(rig, j)
	local t = j.Transform
	local last = rig.last[j]
	if last and t == last then return CFrame.identity end
	return t
end

local function write(rig, j, t)
	j.Transform = t
	rig.last[j] = t
end

local function between(u, v)
	u, v = u.Unit, v.Unit
	local axis = u:Cross(v)
	local s = axis.Magnitude
	if s < 1e-5 then return CFrame.identity end
	return CFrame.fromAxisAngle(axis / s, math.atan2(s, u:Dot(v)))
end

-- Two bones from H of lengths a, b to reach G, bending toward pole: the knee point.
local function knee(H, G, a, b, pole)
	local to = G - H
	local d = math.clamp(to.Magnitude, math.abs(a - b) + 0.02, (a + b) * 0.995)
	local dir = to.Unit
	local cosA = math.clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1)
	local side = pole - dir * pole:Dot(dir)
	if side.Magnitude < 1e-3 then return nil end
	return H + dir * (a * cosA) + side.Unit * (a * math.sqrt(1 - cosA * cosA))
end

FootPlant.Knee = knee -- tests

local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Exclude
params.IgnoreWater = true

local function skipped(char, hum)
	if hum.Sit or hum.Health <= 0 or hum.PlatformStand then return true end
	for _, name in SKIP do
		if char:GetAttribute(name) then return true end
	end
	return char:GetAttribute("Stance") == "Prone"
end

-- One body: returns the hip drop used (tests).
function FootPlant.Body(char, dt)
	local rig = rigOf(char)
	local hum = char:FindFirstChildOfClass("Humanoid")
	local root = char:FindFirstChild("HumanoidRootPart")
	if not rig or not hum or not root then return 0 end
	params.FilterDescendantsInstances = { char, workspace.CurrentCamera }
	local v = root.AssemblyLinearVelocity
	local speed = Vector3.new(v.X, 0, v.Z).Magnitude
	local want = math.clamp((F.Moving - speed) / (F.Moving - F.Still), 0, 1)
	if skipped(char, hum) or math.abs(v.Y) > 6 then want = 0 end
	-- on the ground at all
	local reach = hum.HipHeight + root.Size.Y / 2 + 1.2
	if want > 0 and not workspace:Raycast(root.Position, Vector3.new(0, -reach, 0), params) then want = 0 end
	rig.weight += (want - rig.weight) * math.min(1, dt * F.Rate)
	if rig.weight < 0.01 then
		rig.weight = 0
		return 0
	end
	local w = rig.weight
	local rj = rig.root
	local rootT = base(rig, rj)
	local rootFrame = root.CFrame * c0(rj)
	local lower = rootFrame * rootT * c1(rj):Inverse()
	-- each leg as the animation has it, and its ground
	local legs = {}
	local drop = 0
	for _, leg in rig.legs do
		local th, tk, ta = base(rig, leg.hip), base(rig, leg.knee), base(rig, leg.ankle)
		local ph = lower * c0(leg.hip)
		local upper = ph * th * c1(leg.hip):Inverse()
		local pk = upper * c0(leg.knee)
		local shin = pk * tk * c1(leg.knee):Inverse()
		local pa = shin * c0(leg.ankle)
		local footCF = pa * ta * c1(leg.ankle):Inverse()
		local sole = footCF.Position.Y - leg.foot.Size.Y / 2
		local A = (pa * ta).Position
		local hit = workspace:Raycast(Vector3.new(footCF.Position.X, A.Y + 1.5, footCF.Position.Z), Vector3.new(0, -(3 + F.Drop), 0), params)
		local delta = if hit and hit.Normal.Y > 0.6 then hit.Position.Y - sole else nil -- + = sunk in, - = hanging
		table.insert(legs, { leg = leg, th = th, tk = tk, ta = ta, ph = ph, pk = pk, pa = pa, delta = delta })
		if delta then drop = math.max(drop, -delta) end
	end
	drop = math.clamp(drop, 0, F.Drop)
	-- the hips down, in the root joint's own frame
	local down = rootFrame.Rotation:Inverse() * Vector3.new(0, -drop * w, 0)
	write(rig, rj, CFrame.new(down) * rootT)
	local move = Vector3.new(0, -drop * w, 0)
	for _, L in legs do
		local leg = L.leg
		local raise = if L.delta then math.clamp(L.delta + drop, 0, F.Reach) * w else 0
		local H = (L.ph * L.th).Position + move
		local K = (L.pk * L.tk).Position + move
		local A = (L.pa * L.ta).Position + move
		local Rh, Rk = CFrame.identity, CFrame.identity
		if raise > 0.01 then
			local a, b = (K - H).Magnitude, (A - K).Magnitude
			local G = A + Vector3.new(0, raise, 0)
			local pole = (K - (H + A) / 2)
			if pole.Magnitude < 0.05 then pole = root.CFrame.LookVector end
			local K2 = knee(H, G, a, b, pole)
			if K2 then
				Rh = between(K - H, K2 - H)
				Rk = between(Rh * (A - K), G - K2)
			end
		end
		local PH = L.ph.Rotation
		write(rig, leg.hip, (PH:Inverse() * Rh * PH) * L.th)
		local PK = Rh * L.pk.Rotation
		write(rig, leg.knee, (PK:Inverse() * Rk * PK) * L.tk)
		local PA = Rk * Rh * L.pa.Rotation
		local Ra = (Rk * Rh):Inverse() -- the foot keeps its own angle
		write(rig, leg.ankle, (PA:Inverse() * Ra * PA) * L.ta)
	end
	return drop * w
end

local function bodies(here)
	local list = {}
	local function add(char)
		local root = char and char:FindFirstChild("HumanoidRootPart")
		if root then
			local d = (root.Position - here).Magnitude
			if d <= F.Range then table.insert(list, { char, d }) end
		end
	end
	for _, p in Players:GetPlayers() do
		add(p.Character)
	end
	for _, m in CollectionService:GetTagged("NPC") do
		if m:IsA("Model") then add(m) end
	end
	table.sort(list, function(a, b) return a[2] < b[2] end)
	return list
end

function FootPlant.Step(dt)
	local cam = workspace.CurrentCamera
	if not cam then return end
	local here = cam.CFrame.Position
	for i, e in bodies(here) do
		if i > F.Max then break end
		FootPlant.Body(e[1], dt)
	end
end

local started = false
function FootPlant.Start()
	if started or not (Config.Weather and Config.Weather.Enabled) then return end
	started = true
	local warned = false
	RunService.Stepped:Connect(function(_, dt)
		local ok, err = pcall(FootPlant.Step, math.min(dt, 0.1))
		if not ok and not warned then
			warned = true
			warn("[FootPlant] " .. tostring(err))
		end
	end)
end

return FootPlant
