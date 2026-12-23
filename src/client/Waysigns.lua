-- Line 9 way signs, lit for this conduit only (owner, 2026-12-23, card pick "Both"). The server stands dead posts
-- at the street corners (server/Waysigns, tag "Line9Post") and says where this conduit's next step is (player
-- attribute `PathTarget`, server/Path). Here the nearest few posts light an amber arrow that points along the
-- street grid toward it. Posts near the step stay dark, and all go dark on arrival: the last stretch is found by eye.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Config"))

local Waysigns = {}
local C = Config.Path.Signs
local player = Players.LocalPlayer
local lit = {} -- post model -> { Arrow = Model, Dir = Vector3 }
Waysigns.Lit = lit

local function bar(parent, size, cf)
	local p = Instance.new("Part")
	p.Name = "ArrowBar"
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	p.Material = Enum.Material.Neon
	p.Color = C.Lit
	p.Size = size
	p.CFrame = cf
	p.Parent = parent
	return p
end

-- The way an arrow points: along the street grid, down the longer leg of what is left (a diagonal arrow would
-- point through buildings).
function Waysigns.Direction(from, target)
	local dx, dz = target.X - from.X, target.Z - from.Z
	if math.abs(dx) >= math.abs(dz) then
		return Vector3.new(dx >= 0 and 1 or -1, 0, 0)
	end
	return Vector3.new(0, 0, dz >= 0 and 1 or -1)
end

local function unlight(post)
	local entry = lit[post]
	if entry then
		lit[post] = nil
		entry.Arrow:Destroy()
	end
end

local function light(post, head, dir)
	local entry = lit[post]
	if entry and entry.Dir == dir then
		return
	end
	unlight(post)
	local arrow = Instance.new("Model")
	arrow.Name = "Line9Arrow"
	local at = head.Position + Vector3.new(0, 0.55, 0)
	local cf = CFrame.lookAt(at, at + dir)
	local shaft = bar(arrow, Vector3.new(0.3, 0.3, 2.6), cf)
	bar(arrow, Vector3.new(0.3, 0.3, 1.3), cf * CFrame.new(0.4, 0, -0.95) * CFrame.Angles(0, math.rad(40), 0))
	bar(arrow, Vector3.new(0.3, 0.3, 1.3), cf * CFrame.new(-0.4, 0, -0.95) * CFrame.Angles(0, math.rad(-40), 0))
	local glow = Instance.new("PointLight")
	glow.Color = C.Lit
	glow.Range = C.LightRange
	glow.Brightness = C.LightBrightness
	glow.Enabled = true
	glow.Parent = shaft
	arrow.Parent = post
	lit[post] = { Arrow = arrow, Dir = dir }
end

-- One look: which posts are lit for a conduit standing at `from` whose step is at `target` (nil = none).
function Waysigns.Look(from, target)
	local want = {}
	if from and target and (Vector3.new(target.X, from.Y, target.Z) - from).Magnitude > C.Arrive then
		local near = {}
		for _, post in CollectionService:GetTagged("Line9Post") do
			local head = post:FindFirstChild("Head")
			if head then
				local p = head.Position
				local flat = Vector3.new(p.X - from.X, 0, p.Z - from.Z).Magnitude
				local left = Vector3.new(target.X - p.X, 0, target.Z - p.Z).Magnitude
				if flat <= C.Range and left > C.Arrive then
					table.insert(near, { Post = post, Head = head, Distance = flat })
				end
			end
		end
		table.sort(near, function(a, b)
			return a.Distance < b.Distance
		end)
		for i = 1, math.min(C.Max, #near) do
			local n = near[i]
			want[n.Post] = true
			light(n.Post, n.Head, Waysigns.Direction(n.Head.Position, target))
		end
	end
	for post in lit do
		if not want[post] or post.Parent == nil then
			unlight(post)
		end
	end
end

function Waysigns.Start()
	task.spawn(function()
		while true do
			task.wait(C.Every)
			local char = player.Character
			local root = char and char:FindFirstChild("HumanoidRootPart")
			local target = player:GetAttribute("PathTarget")
			local ok, err = pcall(Waysigns.Look, root and root.Position, if typeof(target) == "Vector3" then target else nil)
			if not ok then
				warn("[Waysigns]", err)
			end
		end
	end)
end

return Waysigns
