-- Line 9 way signs (owner, 2026-12-23, card pick "Both": a terse machine line and lit Line 9 signs that lead to the
-- job). Old freight way posts stand at the street corners of the whole core: a post, a dark plate "LINE 9". They
-- are dead for everyone. A conduit's own client lights the few nearest ones and turns an arrow on each toward that
-- conduit's next step (client/Waysigns reads the player attribute `PathTarget`, set by server/Path). Nothing shows
-- through walls and nothing floats: the way is read off street furniture, as the owner's "no markers" rule asks.
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)

local Waysigns = {}
local C = Config.Path.Signs
local posts = {} -- { Model, Position }
local folder

local function part(props)
	local p = Instance.new("Part")
	p.Anchored = true
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	for k, v in props do
		p[k] = v
	end
	return p
end

local function plateText(p, face)
	local gui = Instance.new("SurfaceGui")
	gui.Face = face
	gui.PixelsPerStud = 40
	gui.LightInfluence = 1
	gui.Parent = p
	local t = Instance.new("TextLabel")
	t.Size = UDim2.fromScale(1, 1)
	t.BackgroundTransparency = 1
	t.Text = "LINE 9"
	t.Font = Enum.Font.Michroma
	t.TextScaled = true
	t.TextColor3 = C.TextColor
	t.Parent = gui
end

-- Open ground for a post at or near (x, z): nothing but the ground in a slim box there.
local function clearAt(x, z)
	for ring = 0, C.Search do
		local n = ring == 0 and 1 or 8
		for k = 0, n - 1 do
			local a = k / n * math.pi * 2 + ring * 0.7
			local r = ring * C.SearchStep
			local px, pz = x + math.cos(a) * r, z + math.sin(a) * r
			local ok, found = pcall(function()
				return workspace:GetPartBoundsInBox(CFrame.new(px, C.Ground + C.Height / 2 + 0.6, pz), Vector3.new(3, C.Height, 3))
			end)
			if ok and found and #found == 0 then
				return px, pz
			end
		end
	end
	return nil
end

local function build(x, z, yaw)
	local model = Instance.new("Model")
	model.Name = "Line9Post"
	local base = CFrame.new(x, C.Ground, z) * CFrame.Angles(0, yaw, 0)
	local post = part({ Name = "Post", Size = Vector3.new(0.5, C.Height, 0.5), CFrame = base * CFrame.new(0, C.Height / 2, 0), Material = Enum.Material.Metal, Color = C.PostColor })
	post.Parent = model
	part({ Name = "Foot", Size = Vector3.new(1.4, 0.4, 1.4), CFrame = base * CFrame.new(0, 0.2, 0), Material = Enum.Material.Concrete, Color = Color3.fromRGB(70, 70, 74) }).Parent = model
	local plate = part({ Name = "Plate", Size = Vector3.new(3.2, 1, 0.25), CFrame = base * CFrame.new(0, C.Height - 1.1, 0), Material = Enum.Material.Metal, Color = C.PlateColor, CanCollide = false })
	plate.Parent = model
	plateText(plate, Enum.NormalId.Front)
	plateText(plate, Enum.NormalId.Back)
	-- where the client's arrow sits
	local head = part({ Name = "Head", Size = Vector3.new(0.7, 0.3, 0.7), CFrame = base * CFrame.new(0, C.Height + 0.15, 0), Material = Enum.Material.Metal, Color = C.PostColor, CanCollide = false })
	head.Parent = model
	model.PrimaryPart = post
	model.Parent = folder
	CollectionService:AddTag(model, "Line9Post")
	table.insert(posts, { Model = model, Position = Vector3.new(x, C.Ground + C.Height, z) })
end

function Waysigns.Posts()
	return posts
end

function Waysigns.Init()
	if folder then
		return posts
	end
	folder = Instance.new("Folder")
	folder.Name = "Line9Posts"
	folder.Parent = workspace
	local rng = Random.new(C.Seed)
	local n = math.floor(C.Bounds / C.Step)
	for ix = -n, n do
		for iz = -n, n do
			-- a street corner near the grid node, a little off it so the posts do not stand in a drawn line
			local x = ix * C.Step + rng:NextNumber(-C.Jitter, C.Jitter)
			local z = iz * C.Step + rng:NextNumber(-C.Jitter, C.Jitter)
			local yaw = rng:NextInteger(0, 3) * math.pi / 2 + rng:NextNumber(-0.12, 0.12)
			local px, pz = clearAt(x, z)
			if px then
				build(px, pz, yaw)
			end
		end
	end
	return posts
end

return Waysigns
