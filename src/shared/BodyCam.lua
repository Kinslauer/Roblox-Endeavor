-- The first-person camera's image, in both places (owner, 2026-12-22: "something similar for our first person and for
-- the front", of a bodycam shooter prompt; picks: the eye stays in the head, subtle, a terse timestamp, first person
-- only in Endeavor). Tuning: Config.BodyCam.
--
-- While `opts.Active()` is true:
--   * grain: a tiled noise image (Assets.BodyCam.Grain) re-placed at random Grain.Fps times a second;
--   * the lens's dark edges (Assets.BodyCam.Vignette) and a light grade (ColorCorrectionEffect "BodyCamGrade");
--   * the camera itself sways: a slow handheld drift, and a roll, dip and drop with each step (less while aiming).
--     The sway is put on after Roblox's camera (priority 202) and taken off again before it (199), because Roblox's
--     camera reads its next look from the last frame's: a sway left on would add up into a drift;
--   * eyes that adapt: `BodyCam.Light(position)` reads the light around the camera (open sky by rays, the hour, lamps
--     within Exposure.Radius), and the exposure follows it slowly into the dark and quickly into light, so stepping
--     out of a dark room is bright for a moment. Its share of Lighting.ExposureCompensation is kept apart: another
--     writer (LowLight, the server's sky) sets the base, this adds to it; Lighting attribute "BodyCamExposure" = the
--     share added now (LowLight saves the base without it);
--   * the corner line: "> STACK . REC . 23:41:07" (opts.Label; the hour from Lighting.ClockTime).
-- The overlay sits under every other screen (DisplayOrder -5) and takes no input.

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("Config"))
local Assets = require(Shared:WaitForChild("Assets"))

local C = Config.BodyCam
local BodyCam = {}

type Opts = { Active: (() -> boolean)?, Aiming: (() -> boolean)?, Label: string? }
local opts: Opts = {}
local gui, grainImage, vignette, stamp, grade
local started = false
local active = false
local exposure = 0 -- the share this module adds to Lighting.ExposureCompensation now
local target = 0
local written = nil -- the value last written, to tell another writer's change
local base = nil
local lightAt, lightRead = 0.6, -1
local sway = CFrame.new() -- the sway on the camera this frame
local phase, walk = 0, 0
local grainAt = 0

local rayParams = RaycastParams.new()
rayParams.FilterType = Enum.RaycastFilterType.Exclude
local overlap = OverlapParams.new()
overlap.FilterType = Enum.RaycastFilterType.Exclude

local function make(class, props, parent)
	local o = Instance.new(class)
	for k, v in pairs(props) do
		o[k] = v
	end
	o.Parent = parent
	return o
end

local function luminance(c)
	if not c then return 0 end
	return 0.2126 * c.R + 0.7152 * c.G + 0.0722 * c.B
end

-- How much light reaches the eye at `position` (about 0 in a black tunnel, 1 under a lamp or a grey sky, 2+ in sun).
function BodyCam.Light(position, ignore)
	rayParams.FilterDescendantsInstances = ignore or {}
	overlap.FilterDescendantsInstances = ignore or {}
	local E = C.Exposure
	-- open sky: rays up and out at five slants, and one toward the sun
	local okSun, sun = pcall(function() return Lighting:GetSunDirection() end)
	if not okSun or not sun then sun = Vector3.new(0, -1, 0) end
	local dirs = {
		Vector3.yAxis,
		Vector3.new(0.6, 0.8, 0),
		Vector3.new(-0.6, 0.8, 0),
		Vector3.new(0, 0.8, 0.6),
		Vector3.new(0, 0.8, -0.6),
	}
	local open = 0
	for _, d in ipairs(dirs) do
		if not workspace:Raycast(position, d * E.Rays, rayParams) then
			open += 1
		end
	end
	open /= #dirs
	local day = math.clamp(sun.Y * 3, 0, 1)
	local sunlit = if day > 0 and not workspace:Raycast(position, sun * E.Rays, rayParams) then 1 else 0
	local sky = open * (0.15 + 0.85 * day) * math.clamp((tonumber(Lighting.Brightness) or 2) / 2, 0.2, 1.5) + sunlit * day * 0.8
	local ambient = luminance(Lighting.Ambient) + open * luminance(Lighting.OutdoorAmbient)
	-- lamps near: every enabled light on a part within Radius, by its brightness and how close it is
	local lamps = 0
	local ok, parts = pcall(function() return workspace:GetPartBoundsInRadius(position, E.Radius, overlap) end)
	if ok and parts then
		for _, part in ipairs(parts) do
			for _, child in ipairs(part:GetChildren()) do
				local light = if child:IsA("Light") then child elseif child:IsA("Attachment") then child:FindFirstChildWhichIsA("Light") else nil
				if light and light.Enabled then
					local d = (part.Position - position).Magnitude
					if d < light.Range then
						local f = 1 - d / light.Range
						lamps += math.clamp(light.Brightness, 0, 4) * 0.8 * f * f
					end
				end
			end
			if part.Material == Enum.Material.Neon and part.Transparency < 0.5 then
				local d = (part.Position - position).Magnitude
				lamps += 0.15 * math.max(0, 1 - d / 14)
			end
		end
	end
	return sky + ambient + math.min(lamps, 4)
end

-- The exposure change for a light level: brighter scenes are turned down, dark ones up a little.
function BodyCam.TargetFor(light)
	local E = C.Exposure
	return math.clamp(-E.Gain * math.log(math.max(light, 0.02) / E.Ref, 2), E.Min, E.Max)
end

local function writeExposure(value)
	local now = tonumber(Lighting.ExposureCompensation) or 0
	if written == nil or math.abs(now - written) > 1e-3 then
		base = now -- another writer set it (or this is the first write): that is the new base
	end
	exposure = value
	written = (base or 0) + exposure
	Lighting.ExposureCompensation = written
	Lighting:SetAttribute("BodyCamExposure", exposure)
end

local function clearExposure()
	if written ~= nil and math.abs((tonumber(Lighting.ExposureCompensation) or 0) - written) <= 1e-3 and base then Lighting.ExposureCompensation = base end
	written, base, exposure = nil, nil, 0
	Lighting:SetAttribute("BodyCamExposure", 0)
end

local function build(parent)
	gui = make("ScreenGui", { Name = "BodyCam", IgnoreGuiInset = true, ResetOnSpawn = false, DisplayOrder = -5, Enabled = false }, parent)
	grainImage = make("ImageLabel", {
		Name = "Grain",
		Size = UDim2.new(1, C.Grain.Tile * 2, 1, C.Grain.Tile * 2),
		Position = UDim2.fromOffset(-C.Grain.Tile, -C.Grain.Tile),
		BackgroundTransparency = 1,
		Image = "rbxassetid://" .. Assets.BodyCam.Grain,
		ImageTransparency = C.Grain.Transparency,
		ScaleType = Enum.ScaleType.Tile,
		TileSize = UDim2.fromOffset(C.Grain.Tile, C.Grain.Tile),
		Active = false,
	}, gui)
	vignette = make("ImageLabel", {
		Name = "Edges",
		Size = UDim2.fromScale(1, 1),
		BackgroundTransparency = 1,
		Image = "rbxassetid://" .. Assets.BodyCam.Vignette,
		ImageTransparency = C.Vignette,
		ScaleType = Enum.ScaleType.Stretch,
		Active = false,
	}, gui)
	stamp = make("TextLabel", {
		Name = "Stamp",
		Size = UDim2.fromOffset(320, 18),
		Position = UDim2.fromOffset(16, 12),
		BackgroundTransparency = 1,
		Font = Enum.Font.RobotoMono,
		TextSize = C.Stamp.Size,
		TextColor3 = C.Stamp.Color,
		TextTransparency = C.Stamp.Transparency,
		TextXAlignment = Enum.TextXAlignment.Left,
		Text = "",
	}, gui)
end

local function ensureGrade()
	if grade and grade.Parent then return grade end
	grade = Lighting:FindFirstChild("BodyCamGrade") or make("ColorCorrectionEffect", { Name = "BodyCamGrade", Enabled = false }, Lighting)
	grade.Contrast, grade.Saturation, grade.TintColor = C.Grade.Contrast, C.Grade.Saturation, C.Grade.Tint
	return grade
end

function BodyCam.StampText(now)
	local clock = (Lighting.ClockTime or 0) % 24
	local h = math.floor(clock)
	local m = math.floor((clock - h) * 60)
	local s = math.floor(os.time() % 60)
	local rec = if math.floor(now or os.clock()) % 2 == 0 then "REC" else "   "
	return string.format("> %s . %s . %02d:%02d:%02d", opts.Label or "STACK", rec, h, m, s)
end

-- The sway for this frame (pure: time, walking share 0..1, aiming).
function BodyCam.Sway(now, walkShare, aiming, step)
	local S = C.Sway
	local keep = if aiming then S.AimKeep else 1
	local t = now * S.IdleRate
	local pitch = math.noise(t, 3.1, 0) * S.Idle * 2 + math.abs(math.cos(step)) * S.Pitch * walkShare
	local yaw = math.noise(t, 7.7, 0) * S.Idle * 2
	local roll = math.sin(step) * S.Roll * walkShare
	local drop = -math.abs(math.cos(step)) * S.Drop * walkShare
	return CFrame.new(0, drop * keep, 0) * CFrame.Angles(math.rad(-pitch * keep), math.rad(yaw * keep), math.rad(roll * keep))
end

-- One frame. `now` = os.clock(); called after the camera.
function BodyCam.Step(dt, now)
	local want = C.Enabled and (opts.Active == nil or opts.Active() == true)
	if want ~= active then
		active = want
		if gui then gui.Enabled = want end
		ensureGrade().Enabled = want
		if not want then
			clearExposure()
			sway = CFrame.new()
		end
	end
	if not active then return end
	local cam = workspace.CurrentCamera
	local char = Players.LocalPlayer and Players.LocalPlayer.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	-- grain: a new place for the tile Fps times a second
	if grainImage and now - grainAt >= 1 / C.Grain.Fps then
		grainAt = now
		local tile = C.Grain.Tile
		grainImage.Position = UDim2.fromOffset(-math.random(0, tile - 1), -math.random(0, tile - 1))
	end
	if stamp then
		local vh = cam and cam.ViewportSize and cam.ViewportSize.Y or 680
		stamp.TextSize = math.floor(C.Stamp.Size * math.clamp(vh / 680, 1, 2.6))
		stamp.Text = BodyCam.StampText(now)
	end
	-- the light around the eye, read a few times a second; the exposure follows it
	if cam and now - lightRead >= C.Exposure.Every then
		lightRead = now
		lightAt = BodyCam.Light(cam.CFrame.Position, { char, workspace:FindFirstChild("RoundMarks") })
		target = BodyCam.TargetFor(lightAt)
	end
	local seconds = if target < exposure then C.Exposure.Bright else C.Exposure.Dark
	writeExposure(exposure + (target - exposure) * (1 - math.exp(-dt / seconds)))
	-- the sway, on the camera (taken off again before the camera next frame)
	local speed = 0
	if root then
		local v = root.AssemblyLinearVelocity
		speed = Vector3.new(v.X, 0, v.Z).Magnitude
	end
	local grounded = true
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if hum and hum.FloorMaterial == Enum.Material.Air then grounded = false end
	walk += ((if grounded then math.min(1, speed / C.Sway.Walk) else 0) - walk) * math.min(1, dt * 6)
	phase += dt * speed * C.Sway.Rate
	if cam and cam.CameraType ~= Enum.CameraType.Scriptable then
		sway = BodyCam.Sway(now, walk, opts.Aiming and opts.Aiming() == true, phase)
		cam.CFrame = cam.CFrame * sway
	else
		sway = CFrame.new()
	end
end

-- Before the camera: the last frame's sway comes off, so Roblox's camera reads a clean look.
function BodyCam.Unsway()
	local cam = workspace.CurrentCamera
	if cam and sway ~= CFrame.new() then cam.CFrame = cam.CFrame * sway:Inverse() end
	sway = CFrame.new()
end

-- opts: Active() -> bool (first person), Aiming() -> bool, Label = "STACK" | "LINK"
function BodyCam.Start(o)
	if started then return end
	started = true
	opts = o or {}
	local player = Players.LocalPlayer
	local playerGui = player and player:WaitForChild("PlayerGui", 10)
	if playerGui then build(playerGui) end
	RunService:BindToRenderStep("BodyCamUnsway", 199, BodyCam.Unsway) -- just before the camera (200)
	RunService:BindToRenderStep("BodyCam", 202, function(dt) -- after the camera, its shake and the first-person pass
		BodyCam.Step(math.min(dt, 0.1), os.clock())
	end)
end

function BodyCam.Elements()
	return { Gui = gui, Grain = grainImage, Edges = vignette, Stamp = stamp, Grade = grade, Active = active, Exposure = exposure, Light = lightAt }
end

return BodyCam
