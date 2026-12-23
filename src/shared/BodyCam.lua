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
-- The eye (owner, 2026-12-23, of a first-person film path traced in Blender: "this kind of fidelity"; only its methods
-- carry over to a live game; picks: the eye first, rare quick blinks, only the far background soft):
--   * the head: the view rolls into a turn, and after a fast look it carries on a touch and settles (`BodyCam.Head`);
--   * blinks: soft lids from above and below, every Blink.Min..Max seconds, never while aiming, attacking (left mouse
--     held), within Blink.Busy seconds of a wound, or while `opts.Busy()` (`BodyCam.Lids(t)` = how closed at t);
--   * glare: the sun with nothing in the way, and lamps on screen, get a soft glow with faint rays
--     (Assets.BodyCam.Glare); the sun near the middle of the view also lifts and flattens the grade (veiling glare);
--   * the far background goes soft (a DepthOfFieldEffect; Lighting's own, e.g. the city's "CityDepth", is borrowed
--     and put back).
-- The overlay sits under every other screen (DisplayOrder -5) and takes no input.

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local Lighting = game:GetService("Lighting")
local UserInputService = game:GetService("UserInputService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("Config"))
local Assets = require(Shared:WaitForChild("Assets"))

local C = Config.BodyCam
local BodyCam = {}

type Opts = { Active: (() -> boolean)?, Aiming: (() -> boolean)?, Busy: (() -> boolean)?, Label: string? }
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
-- the eye
local lastYaw = nil
local turnRate = 0 -- degrees a second, smoothed (+ = turning left)
local headLag, headVel = 0, 0 -- the spring that trails the turn rate
local lids = {} -- Top, Bottom frames
local blinkAt, nextBlink = -math.huge, 0
local hurtAt, lastHealth = -math.huge, nil
local glares = {} -- [1] = the sun, [2..] = lamps
local lamps = {} -- lamps found by the last light read: { Part, Light, Position, Strength }
local sunClear, sunRead = false, -1
local depth, depthSaved = nil, nil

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
	local lampSum = 0
	local found = {}
	local ok, parts = pcall(function() return workspace:GetPartBoundsInRadius(position, E.Radius, overlap) end)
	if ok and parts then
		for _, part in ipairs(parts) do
			for _, child in ipairs(part:GetChildren()) do
				local light = if child:IsA("Light") then child elseif child:IsA("Attachment") then child:FindFirstChildWhichIsA("Light") else nil
				if light and light.Enabled then
					local d = (part.Position - position).Magnitude
					if d < light.Range then
						local f = 1 - d / light.Range
						lampSum += math.clamp(light.Brightness, 0, 4) * 0.8 * f * f
					end
					if light.Brightness >= C.Glare.MinBrightness then
						local at = if child:IsA("Attachment") then child.WorldPosition else part.Position
						table.insert(found, { Part = part, Light = light, Position = at, Strength = math.clamp(light.Brightness / 3, 0.2, 1) })
					end
				end
			end
			if part.Material == Enum.Material.Neon and part.Transparency < 0.5 then
				local d = (part.Position - position).Magnitude
				lampSum += 0.15 * math.max(0, 1 - d / 14)
			end
		end
	end
	lamps = found
	return sky + ambient + math.min(lampSum, 4)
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
	for i = 1, 1 + C.Glare.Lamps do
		glares[i] = make("ImageLabel", {
			Name = if i == 1 then "SunGlare" else "LampGlare",
			AnchorPoint = Vector2.new(0.5, 0.5),
			Size = UDim2.fromOffset(100, 100),
			BackgroundTransparency = 1,
			Image = "rbxassetid://" .. Assets.BodyCam.Glare,
			ImageTransparency = 1,
			Visible = false,
			Active = false,
		}, gui)
	end
	local B = C.Blink
	for _, side in ipairs({ "Top", "Bottom" }) do
		local lid = make("Frame", {
			Name = "Lid" .. side,
			AnchorPoint = if side == "Top" then Vector2.new(0, 1) else Vector2.new(0, 0),
			Position = UDim2.fromScale(0, if side == "Top" then 0 else 1),
			Size = UDim2.fromScale(1, 1),
			BackgroundColor3 = B.Dark,
			BorderSizePixel = 0,
			Visible = false,
			ZIndex = 5,
			Active = false,
		}, gui)
		make("UIGradient", {
			Rotation = 90,
			Transparency = if side == "Top"
				then NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(1 - B.Soft, 0), NumberSequenceKeypoint.new(1, 1) })
				else NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(B.Soft, 0), NumberSequenceKeypoint.new(1, 0) }),
		}, lid)
		lids[side] = lid
	end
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

-- Far background soft: borrow Lighting's depth of field (the city's) or make one; put it back when the eye closes.
local function setDepth(on)
	local D = C.Depth
	if on then
		if not (depth and depth.Parent) then
			depth = nil
			for _, child in ipairs(Lighting:GetChildren()) do
				if child:IsA("DepthOfFieldEffect") then
					depth = child
					break
				end
			end
			if depth then
				depthSaved =
					{ Far = depth.FarIntensity, Near = depth.NearIntensity, Focus = depth.FocusDistance, Radius = depth.InFocusRadius, Enabled = depth.Enabled }
			else
				depth = make("DepthOfFieldEffect", { Name = "BodyCamDepth", Enabled = false }, Lighting)
				depthSaved = nil
			end
		end
		depth.FarIntensity, depth.NearIntensity, depth.FocusDistance, depth.InFocusRadius = D.FarIntensity, 0, D.FocusDistance, D.InFocusRadius
		depth.Enabled = true
	elseif depth and depth.Parent then
		if depthSaved then
			depth.FarIntensity, depth.NearIntensity, depth.FocusDistance, depth.InFocusRadius, depth.Enabled =
				depthSaved.Far, depthSaved.Near, depthSaved.Focus, depthSaved.Radius, depthSaved.Enabled
		else
			depth.Enabled = false
		end
		depth = nil
	end
end

-- How closed the lids are `t` seconds into a blink (0 open, 1 shut): a quick close, a moment shut, a slower open.
function BodyCam.Lids(t)
	local B = C.Blink
	if t < 0 then return 0 end
	if t < B.Close then
		local u = t / B.Close
		return u * u
	end
	t -= B.Close
	if t < B.Hold then return 1 end
	t -= B.Hold
	if t < B.Open then
		local u = 1 - t / B.Open
		return u * u * (3 - 2 * u)
	end
	return 0
end

-- The head on the turn (pure): rate = degrees a second (+ left), lag = the trailing spring's value. Returns the roll
-- into the turn and the yaw left over when a fast look stops (both degrees).
function BodyCam.Head(rate, lag)
	local H = C.Head
	local roll = math.clamp(rate * H.Lean, -H.MaxLean, H.MaxLean)
	local over = math.clamp((lag - rate) * H.Gain, -H.Max, H.Max)
	return roll, over
end

-- How much the sun glares (0..1) for a view looking along `look`, with the sun along `sun`, `clear` = nothing between.
function BodyCam.SunGlare(look, sun, clear)
	if not clear or sun.Y < -0.02 then return 0 end
	local day = math.clamp((sun.Y + 0.02) * 6, 0, 1)
	local facing = math.clamp((look:Dot(sun) - C.Glare.Cone) / (1 - C.Glare.Cone), 0, 1)
	return day * facing * facing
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
		setDepth(want)
		if not want then
			clearExposure()
			sway = CFrame.new()
			lastYaw, turnRate, headLag, headVel = nil, 0, 0, 0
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
	local aiming = opts.Aiming ~= nil and opts.Aiming() == true
	-- the head on the turn: the clean camera's yaw rate (the sway is off at this point), smoothed, and a spring
	-- trailing it; the roll leans into the turn, the left-over yaw carries a fast look on and lets it settle
	local roll, over = 0, 0
	if cam and dt > 0 then
		local look = cam.CFrame.LookVector
		local yaw = math.deg(math.atan2(-look.X, -look.Z))
		if lastYaw then
			local d = (yaw - lastYaw + 180) % 360 - 180
			local rate = math.clamp(d / dt, -900, 900)
			turnRate += (rate - turnRate) * math.min(1, dt * 12)
		end
		lastYaw = yaw
		local H = C.Head
		local w = 2 * math.pi * H.Frequency
		headVel += (w * w * (turnRate - headLag) - 2 * H.Damping * w * headVel) * dt
		headLag += headVel * dt
		roll, over = BodyCam.Head(turnRate, headLag)
		if aiming then
			roll *= C.Sway.AimKeep
			over *= C.Sway.AimKeep
		end
	end
	if cam and cam.CameraType ~= Enum.CameraType.Scriptable then
		sway = BodyCam.Sway(now, walk, aiming, phase) * CFrame.Angles(0, math.rad(over), math.rad(roll))
		cam.CFrame = cam.CFrame * sway
	else
		sway = CFrame.new()
	end
	-- blinks: rare and quick, never in a fight or down the sights
	if hum then
		local h = hum.Health
		if lastHealth and h < lastHealth - 0.5 then hurtAt = now end
		lastHealth = h
	end
	local B = C.Blink
	local busy = aiming
		or now - hurtAt < B.Busy
		or (opts.Busy ~= nil and opts.Busy() == true)
		or select(2, pcall(UserInputService.IsMouseButtonPressed, UserInputService, Enum.UserInputType.MouseButton1)) == true
	local closed = BodyCam.Lids(now - blinkAt)
	if closed == 0 and now >= nextBlink then
		if busy then
			nextBlink = now + 1 + math.random() * 2
		else
			blinkAt = now
			nextBlink = now + B.Min + math.random() * (B.Max - B.Min)
			closed = BodyCam.Lids(math.max(dt, 1 / 60)) -- the lids are already moving on the first frame
		end
	end
	if lids.Top then
		local tint = B.Dark:Lerp(B.Lit, math.clamp(lightAt / 2, 0, 1))
		for side, lid in pairs(lids) do
			lid.Visible = closed > 0
			lid.BackgroundColor3 = tint
			if side == "Top" then
				lid.Position = UDim2.fromScale(0, closed * B.Cover)
			else
				lid.Position = UDim2.fromScale(0, 1 - closed * B.Bottom)
			end
		end
	end
	-- glare: the sun and lamps on screen with nothing in the way
	local G = C.Glare
	local vh = cam and cam.ViewportSize and cam.ViewportSize.Y or 680
	local sunShare = 0
	if cam and glares[1] then
		local okSun, sun = pcall(function() return Lighting:GetSunDirection() end)
		local camCF = cam.CFrame
		if okSun and sun then
			if now - sunRead >= 0.1 then
				sunRead = now
				rayParams.FilterDescendantsInstances = { char }
				sunClear = sun.Y > -0.02 and workspace:Raycast(camCF.Position, sun * C.Exposure.Rays * 3, rayParams) == nil
			end
			sunShare = BodyCam.SunGlare(camCF.LookVector, sun, sunClear)
			local okP, point = pcall(function() return cam:WorldToViewportPoint(camCF.Position + sun * 1000) end)
			local g = glares[1]
			if sunShare > 0.01 and okP and point and point.Z > 0 then
				g.Visible = true
				g.Position = UDim2.fromOffset(point.X, point.Y)
				g.Size = UDim2.fromOffset(vh * G.Size, vh * G.Size)
				g.ImageTransparency = 1 - sunShare * G.Sun
			else
				g.Visible = false
			end
		end
		-- lamps: the strongest found by the last light read, on screen and in sight
		local shown = 1
		for _, lamp in ipairs(lamps) do
			if shown > G.Lamps then break end
			local part = lamp.Part
			if part and part.Parent and lamp.Light.Enabled then
				local at = lamp.Position
				local dist = (at - camCF.Position).Magnitude
				if dist <= G.Range and dist > 0.5 then
					local okP, point = pcall(function() return cam:WorldToViewportPoint(at) end)
					if okP and point and point.Z > 0 then
						rayParams.FilterDescendantsInstances = { char, part }
						if workspace:Raycast(camCF.Position, at - camCF.Position, rayParams) == nil then
							shown += 1
							local g = glares[shown]
							local near = math.clamp(10 / dist, 0.35, 1.4)
							g.Visible = true
							g.Position = UDim2.fromOffset(point.X, point.Y)
							g.Size = UDim2.fromOffset(vh * G.LampSize * near, vh * G.LampSize * near)
							g.ImageTransparency = 1 - math.clamp(lamp.Strength * near, 0, 1) * G.Lamp
						end
					end
				end
			end
		end
		for i = shown + 1, #glares do
			glares[i].Visible = false
		end
	end
	-- veiling glare: the sun near the middle lifts and flattens the whole image
	if grade then
		grade.Brightness = G.Veil.Brightness * sunShare
		grade.Contrast = C.Grade.Contrast + G.Veil.Contrast * sunShare
	end
end

-- Before the camera: the last frame's sway comes off, so Roblox's camera reads a clean look.
function BodyCam.Unsway()
	local cam = workspace.CurrentCamera
	if cam and sway ~= CFrame.new() then cam.CFrame = cam.CFrame * sway:Inverse() end
	sway = CFrame.new()
end

-- opts: Active() -> bool (first person), Aiming() -> bool, Busy() -> bool (no blink now), Label = "STACK" | "LINK"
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
	return {
		Gui = gui,
		Grain = grainImage,
		Edges = vignette,
		Stamp = stamp,
		Grade = grade,
		Active = active,
		Exposure = exposure,
		Light = lightAt,
		Lids = lids,
		Glares = glares,
		Depth = depth,
		Lamps = lamps,
	}
end

return BodyCam
