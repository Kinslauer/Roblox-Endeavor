-- The low-light eye and the lift street's screen (docs/prompts/endeavor-street-mission.md steps 2, 4 and 6).
--   * U with a Low-Light Optic in the Eyes slot (character attribute Cyber_Eyes, shared/Cybernetics "LowLight"):
--     the dark comes up grainy in the eye's own cold cyan (Andy, 2026-12-10, "Cyber implant tint": a machine view,
--     not goggles): scan lines, a band of the image that slips now and then, a terse gain readout in the corner; any
--     light still on blows out. U again, or losing the optic, ends it.
--     Purely what this screen sees: the guards' sight does not change.
--   * World "Struck"(from): a short red arrow at the screen's edge toward where the round came from.
--   * World "StreetKill": a small quiet mark on the crosshair for a sentry you dropped.
--   * World "Shatter"(position, size) / "Splash"(position): glass falling, a puddle thrown up.
-- Start(gui) from Main. LowLight.On() / LowLight.Toggle() for tests.
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Debris = game:GetService("Debris")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Remotes = require(Shared:WaitForChild("Remotes"))
local Cybernetics = require(Shared:WaitForChild("Cybernetics"))
local Sounds = require(Shared:WaitForChild("Sounds"))

local player = Players.LocalPlayer
local LowLight = {}
LowLight.Key = Enum.KeyCode.U

local on = false
local saved -- Lighting values to put back
local grade, bloom, grain, vignette, slip, readout
local slipAt, slipUntil = 0, 0 -- the next glitch band, and when the showing one ends
local lines = {}
local layer
local bootAt = -math.huge -- when the eye last switched on: it flares and settles over BOOT seconds
local BOOT = 0.45

local LOOK = {
	Ambient = Color3.fromRGB(58, 90, 104),
	Outdoor = Color3.fromRGB(66, 102, 118),
	Exposure = 1.4,
	Tint = Color3.fromRGB(140, 232, 255),
	Saturation = -0.9,
	Contrast = 0.36,
	Brightness = 0.06,
	Bloom = { Intensity = 2.4, Size = 40, Threshold = 0.55 },
	Line = Color3.fromRGB(170, 240, 255), -- the grain and scan lines
	Scan = 90, -- fixed scan lines down the screen
	Slip = { Every = { 1.6, 4.2 }, Seconds = { 0.05, 0.12 }, Height = { 0.015, 0.07 } }, -- a band that glitches
}
LowLight.Look = LOOK

local function fitted()
	local char = player.Character
	local id = char and char:GetAttribute("Cyber_Eyes")
	local piece = id and Cybernetics.Pieces[id]
	return piece ~= nil and piece.LowLight == true
end

local function ensure(gui)
	if grade then return end
	grade = Instance.new("ColorCorrectionEffect")
	grade.Name = "LowLightGrade"
	grade.Enabled = false
	grade.Parent = Lighting
	bloom = Instance.new("BloomEffect")
	bloom.Name = "LowLightBloom"
	bloom.Enabled = false
	bloom.Parent = Lighting
	layer = Instance.new("ScreenGui")
	layer.Name, layer.ResetOnSpawn, layer.IgnoreGuiInset = "LowLight", false, true
	layer.DisplayOrder = 5
	layer.Parent = gui and gui.Parent or player:WaitForChild("PlayerGui")
	grain = Instance.new("Frame")
	grain.Name = "Grain"
	grain.Size = UDim2.fromScale(1, 1)
	grain.BackgroundTransparency = 1
	grain.Visible = false
	grain.Parent = layer
	for i = 1, 34 do
		local l = Instance.new("Frame")
		l.Name = "Line" .. i
		l.BorderSizePixel = 0
		l.BackgroundColor3 = LOOK.Line
		l.Size = UDim2.new(1, 0, 0, 1)
		l.BackgroundTransparency = 0.9
		l.Parent = grain
		table.insert(lines, l)
	end
	-- the eye's raster: fixed faint lines, a band that slips, the gain readout
	for i = 1, LOOK.Scan do
		local l = Instance.new("Frame")
		l.Name = "Scan" .. i
		l.BorderSizePixel = 0
		l.BackgroundColor3 = Color3.new(0, 0, 0)
		l.BackgroundTransparency = 0.82
		l.Size = UDim2.new(1, 0, 0, 1)
		l.Position = UDim2.fromScale(0, (i - 0.5) / LOOK.Scan)
		l.Parent = grain
	end
	slip = Instance.new("Frame")
	slip.Name = "Slip"
	slip.BorderSizePixel = 0
	slip.BackgroundColor3 = LOOK.Line
	slip.BackgroundTransparency = 1
	slip.Size = UDim2.fromScale(1, 0.03)
	slip.Parent = grain
	readout = Instance.new("TextLabel")
	readout.Name = "Readout"
	readout.BackgroundTransparency = 1
	readout.Font = Enum.Font.RobotoMono
	readout.TextSize = 13
	readout.TextColor3 = LOOK.Line
	readout.TextTransparency = 0.25
	readout.TextXAlignment = Enum.TextXAlignment.Left
	readout.Size = UDim2.new(0, 260, 0, 18)
	readout.Position = UDim2.new(0, 22, 1, -40)
	readout.Text = ""
	readout.Parent = grain
	vignette = Instance.new("Frame")
	vignette.Name = "Vignette"
	vignette.Size = UDim2.fromScale(1, 1)
	vignette.BackgroundColor3 = Color3.new(0, 0, 0)
	vignette.BackgroundTransparency = 0
	vignette.BorderSizePixel = 0
	vignette.Parent = grain
	local g = Instance.new("UIGradient")
	g.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.2),
		NumberSequenceKeypoint.new(0.22, 1),
		NumberSequenceKeypoint.new(0.78, 1),
		NumberSequenceKeypoint.new(1, 0.2),
	})
	g.Parent = vignette
end

local function apply()
	Lighting.Ambient, Lighting.OutdoorAmbient = LOOK.Ambient, LOOK.Outdoor
	Lighting.ExposureCompensation = LOOK.Exposure
end

function LowLight.Set(want)
	if want and not fitted() then want = false end
	if want == on then return on end
	ensure(nil)
	on = want
	if on then
		saved = { Ambient = Lighting.Ambient, Outdoor = Lighting.OutdoorAmbient, Exposure = Lighting.ExposureCompensation - (Lighting:GetAttribute("BodyCamExposure") or 0) } -- without the eyes' own share (shared/BodyCam)
		grade.TintColor, grade.Saturation, grade.Contrast, grade.Brightness = LOOK.Tint, LOOK.Saturation, LOOK.Contrast, LOOK.Brightness
		bloom.Intensity, bloom.Size, bloom.Threshold = LOOK.Bloom.Intensity, LOOK.Bloom.Size, LOOK.Bloom.Threshold
		apply()
		bootAt = os.clock()
	else
		if saved then
			Lighting.ExposureCompensation = saved.Exposure
			Lighting.Ambient, Lighting.OutdoorAmbient = saved.Ambient, saved.Outdoor
		end
		-- the air puts its own sky back (client/Air)
		pcall(function()
			local Air = require(script.Parent:WaitForChild("Air"))
			if Air.Current() then Air.HoldSky(Air.Current()) end
		end)
	end
	grade.Enabled, bloom.Enabled, grain.Visible = on, on, on
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	if root then Sounds.Play(if on then "OpticOn" else "OpticOff", root) end
	return on
end

function LowLight.Toggle() return LowLight.Set(not on) end

function LowLight.On() return on end

-- ===== the street's marks =====
local arrow, killMark
local function marks(gui)
	local parent = layer or gui
	arrow = Instance.new("Frame")
	arrow.Name = "StruckArrow"
	arrow.AnchorPoint = Vector2.new(0.5, 0.5)
	arrow.Size = UDim2.fromOffset(46, 6)
	arrow.BackgroundColor3 = Color3.fromRGB(220, 40, 30)
	arrow.BorderSizePixel = 0
	arrow.BackgroundTransparency = 1
	arrow.Parent = parent
	killMark = Instance.new("TextLabel")
	killMark.Name = "KillMark"
	killMark.AnchorPoint = Vector2.new(0.5, 0.5)
	killMark.Position = UDim2.fromScale(0.5, 0.5)
	killMark.Size = UDim2.fromOffset(40, 40)
	killMark.BackgroundTransparency = 1
	killMark.Text = "x"
	killMark.Font = Enum.Font.GothamBold
	killMark.TextSize = 30
	killMark.TextColor3 = Color3.fromRGB(235, 235, 235)
	killMark.TextTransparency = 1
	killMark.Parent = parent
end

local struckFrom, struckUntil = nil, 0
local function onStruck(from)
	struckFrom, struckUntil = from, os.clock() + 1.1
end

local function drawArrow()
	if not arrow then return end
	local left = struckUntil - os.clock()
	local cam = workspace.CurrentCamera
	if left <= 0 or not struckFrom or not cam then
		arrow.BackgroundTransparency = 1
		return
	end
	local flat = (struckFrom - cam.CFrame.Position) * Vector3.new(1, 0, 1)
	local look = cam.CFrame.LookVector * Vector3.new(1, 0, 1)
	if flat.Magnitude < 0.1 or look.Magnitude < 0.1 then return end
	-- the angle from straight ahead, clockwise on the screen
	local a = math.atan2(flat.Unit:Cross(look.Unit).Y, flat.Unit:Dot(look.Unit))
	local r = 0.36
	arrow.Position = UDim2.fromScale(0.5 + math.sin(a) * r * 0.62, 0.5 - math.cos(a) * r)
	arrow.Rotation = 90 - math.deg(a)
	arrow.BackgroundTransparency = 1 - math.clamp(left / 1.1, 0, 1) * 0.85
end

local function onKill()
	if not killMark then return end
	killMark.TextTransparency = 0.1
	local t0 = os.clock()
	task.spawn(function()
		while os.clock() - t0 < 0.5 do
			killMark.TextTransparency = 0.1 + (os.clock() - t0) / 0.5 * 0.9
			RunService.RenderStepped:Wait()
		end
		killMark.TextTransparency = 1
	end)
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	if root then Sounds.Play("HitClang", root, { Pitch = 2.4, Volume = 0.25 }) end
end

local function bits(position, count, color, speed, size, life, material)
	for _ = 1, count do
		local p = Instance.new("Part")
		p.Size = Vector3.new(size, size, size * 0.3)
		p.CFrame = CFrame.new(position) * CFrame.Angles(math.random() * 6, math.random() * 6, math.random() * 6)
		p.Color, p.Material = color, material or Enum.Material.Glass
		p.Transparency = 0.3
		p.CanCollide, p.CanQuery, p.CanTouch = false, false, false
		p.AssemblyLinearVelocity = Vector3.new(math.random() * 2 - 1, math.random() * 1.2, math.random() * 2 - 1) * speed
		p.Parent = workspace
		Debris:AddItem(p, life)
	end
end

function LowLight.Start(gui)
	ensure(gui)
	marks(gui)
	UserInputService.InputBegan:Connect(function(input, processed)
		if processed or input.KeyCode ~= LowLight.Key then return end
		LowLight.Toggle()
	end)
	local acc = 0
	RunService.RenderStepped:Connect(function(dt)
		drawArrow()
		if not on then return end
		if not fitted() then
			LowLight.Set(false) -- the optic came out (or the body is gone)
			return
		end
		apply() -- the air blends Lighting too: the eye holds its own over it
		-- switching on: the gain overshoots white and settles, the noise is heavy until it does
		local boot = math.clamp((os.clock() - bootAt) / BOOT, 0, 1)
		local flare = (1 - boot) ^ 2
		grade.Brightness = LOOK.Brightness + flare * 0.55
		grade.Contrast = LOOK.Contrast - flare * 0.25
		-- a band of the image slips: often while it boots, now and then after
		local now = os.clock()
		if now >= slipAt then
			local S = LOOK.Slip
			slipUntil = now + S.Seconds[1] + math.random() * (S.Seconds[2] - S.Seconds[1])
			slipAt = now + (if boot < 1 then 0.12 else S.Every[1] + math.random() * (S.Every[2] - S.Every[1]))
			slip.Size = UDim2.fromScale(1, S.Height[1] + math.random() * (S.Height[2] - S.Height[1]))
			slip.Position = UDim2.fromScale(0, math.random() * 0.95)
		end
		slip.BackgroundTransparency = if now < slipUntil then 0.78 + math.random() * 0.12 else 1
		readout.Text = if boot < 1 then "> LOWLIGHT . INIT" else string.format("> LOWLIGHT . GAIN %.1f", 4 + math.random() * 0.3)
		acc += dt
		if acc >= 0.045 then
			acc = 0
			for _, l in lines do
				l.Position = UDim2.new(0, 0, math.random(), 0)
				l.BackgroundTransparency = 0.72 + math.random() * 0.26 - flare * 0.5
			end
		end
	end)
	Remotes.World.OnClientEvent:Connect(function(kind, a, b)
		if kind == "Struck" and typeof(a) == "Vector3" then
			onStruck(a)
		elseif kind == "StreetKill" then
			onKill()
		elseif kind == "Shatter" and typeof(a) == "Vector3" then
			bits(a, math.clamp(math.floor((tonumber(b) or 4) * 1.5), 6, 18), Color3.fromRGB(170, 190, 200), 14, 0.35, 1.6)
			Sounds.Play("BreakGlass", a, { Volume = 0.7 })
		elseif kind == "Splash" and typeof(a) == "Vector3" then
			bits(a, 6, Color3.fromRGB(60, 70, 80), 9, 0.2, 0.6, Enum.Material.Glass)
		end
	end)
	player.CharacterAdded:Connect(function() LowLight.Set(false) end)
end

return LowLight
