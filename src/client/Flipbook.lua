-- A pre-rendered shot played as a flipbook of uploaded pictures (owner, 2026-12-23: after a first-person film path
-- traced in Blender, "both actually", then "No, use a free picture flipbook" instead of a 2,000 Robux video upload).
-- The frames are rendered by tools/models/render_flipbook.py and uploaded as Image assets (Assets.Flipbook[name] = the
-- ids in order). `Flipbook.Play(parent, name)` preloads them, shows them full screen at Config.Flipbook.Fps with a
-- fade in and out, and returns when they end (true) or when it cannot play them (false). Space skips.

local ContentProvider = game:GetService("ContentProvider")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("Config"))
local Assets = require(Shared:WaitForChild("Assets"))

local C = Config.Flipbook
local Flipbook = {}

function Flipbook.Frames(name: string): { number }
	local books = (Assets :: any).Flipbook
	return books and books[name] or {}
end

-- Which frame shows `t` seconds in (1-based), or nil once the book has ended.
function Flipbook.FrameAt(t: number, count: number): number?
	if t < 0 then return 1 end
	local i = math.floor(t * C.Fps) + 1
	if i > count then return nil end
	return i
end

-- How see-through the picture is `t` seconds into a book `length` seconds long (fade in, hold, fade out).
function Flipbook.Fade(t: number, length: number): number
	local f = C.Fade
	if t < f then return 1 - t / f end
	if t > length - f then return math.clamp((t - (length - f)) / f, 0, 1) end
	return 0
end

function Flipbook.Play(parent: Instance, name: string): boolean
	local frames = Flipbook.Frames(name)
	if not C.Enabled or #frames == 0 or not parent then return false end
	local urls = {}
	for i, id in ipairs(frames) do
		urls[i] = "rbxassetid://" .. id
	end
	-- preload every frame, but never wait longer than Preload seconds
	local loaded = false
	task.spawn(function()
		pcall(function() ContentProvider:PreloadAsync(urls) end)
		loaded = true
	end)
	local waitUntil = os.clock() + C.Preload
	while not loaded and os.clock() < waitUntil do
		task.wait(0.05)
	end
	if not loaded then return false end
	local image = Instance.new("ImageLabel")
	image.Name = "Flipbook"
	image.Size = UDim2.fromScale(1, 1)
	image.BackgroundColor3 = Color3.new(0, 0, 0)
	image.BackgroundTransparency = 0
	image.ScaleType = Enum.ScaleType.Crop
	image.ZIndex = 50
	image.Image = urls[1]
	image.ImageTransparency = 1
	image.Parent = parent
	local skip = false
	local conn = UserInputService.InputBegan:Connect(function(input)
		if input.KeyCode == Enum.KeyCode.Space then skip = true end
	end)
	local length = #urls / C.Fps
	local t0 = os.clock()
	local shown = 1
	while not skip do
		local t = os.clock() - t0
		local i = Flipbook.FrameAt(t, #urls)
		if not i then break end
		if i ~= shown then
			shown = i
			image.Image = urls[i]
		end
		image.ImageTransparency = Flipbook.Fade(t, length)
		task.wait()
	end
	conn:Disconnect()
	image:Destroy()
	return true
end

return Flipbook
