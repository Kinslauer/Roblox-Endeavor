-- The arrival, as the player sees it (server/Tutorial.lua seats the character and waits for "Done").
-- A title on black; the inside of a train car in a tunnel; a hooded figure on the bench. The train brakes into
-- a dead station. The figure stands, throws the cloak off (a pistol on the thigh, a weapon across the back),
-- draws and racks the slide, steps into the aisle. The camera comes round behind to where the game is played
-- from, then pushes in to first person, and the doors open.
--
-- Everything here is local: the cloak, the hip holster and the weapon on the back are client-side copies from
-- ReplicatedStorage.IntroKit (server/IntroKit.lua); the pistol in the holster is a copy of the body's own HeldWeapon,
-- placed where the hand will be when it takes it (the hand's place comes from tools/anims/pistol_ik/holster.py), so
-- at the grab the copy goes and the real gun is in the same place. The tunnel outside the windows is a few moving
-- lights and two long walls whose end runs past the windows as the train stops, so the platform slides into view.
-- Hold Space to skip.
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("Config"))
local Remotes = require(Shared:WaitForChild("Remotes"))
local Sounds = require(Shared:WaitForChild("Sounds"))
local Anims = require(Shared:WaitForChild("Anims"))
local Megacity = require(Shared:WaitForChild("Megacity"))
local Kit = require(script.Parent:WaitForChild("UI"))
local Cloth = require(script.Parent:WaitForChild("Cloth"))
local GunFeel = require(script.Parent:WaitForChild("GunFeel"))
local Flipbook = require(script.Parent:WaitForChild("Flipbook"))

local UI = Kit.Theme
local player = Players.LocalPlayer

local Intro = {}

local hud, setFirstPerson
local screen, cover, title, rule, barTop, barBottom, skipLine
local active = false
local token = 0

function Intro.Active()
	return active
end

-- True while this player stands in the arrival station (shared/Megacity AirAt "Station").
function Intro.Sealed()
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
	return root ~= nil and Megacity.AirAt(root.Position) == "Station"
end

-- The timeline (seconds). Shots are cut on these; the body's animations start on them.
local T = {
	TitleIn = 0.6, TitleOut = 3.2, Open = 3.6,
	Aisle = 3.6, Close = 9.0, Brake = 13.2, Stand = 15.6, Cloak = 17.4, CloakLet = 17.95, Draw = 19.3, Rack = 20.3, RackClick = 20.85,
	Step = 22.2, Behind = 23.6, Push = 26.4, End = 26.8,
}
Intro.Timeline = T

-- The draw (anims.py INTRO_DRAW): the right hand's frame at the grab, in the LowerTorso's frame, and when in the
-- animation it is there (0.30-0.40; the swap is in the middle). The right thigh in the LowerTorso's frame while
-- standing (the hip joint, Intro_Stand's leg angle (-2, 0, 5), the knee half), for the seated part of the ride.
local DRAW = {
	Grab = CFrame.new(1.016, -0.681, 0.062),
	GrabAt = 0.35,
	Thigh = CFrame.new(0.3408, -0.3267, 0) * CFrame.Angles(math.rad(-2), 0, math.rad(5)) * CFrame.new(0, -0.6237, 0),
	Rack = 0.97, -- seconds of GunFeel's rack: the slide is back at 0.62 of it, home at 0.72 (Intro_Rack lets go at 0.66)
}

local function ease(u)
	u = math.clamp(u, 0, 1)
	return u * u * (3 - 2 * u)
end
local function span(t, a, b)
	return math.clamp((t - a) / (b - a), 0, 1)
end

local function buildScreen()
	screen = Instance.new("ScreenGui")
	screen.Name, screen.ResetOnSpawn, screen.IgnoreGuiInset, screen.DisplayOrder = "Intro", false, true, 50
	screen.Parent = player:WaitForChild("PlayerGui")
	Kit.Attach(screen)
	cover = Kit.make("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(0, 0, 0), BorderSizePixel = 0, ZIndex = 5 }, screen)
	title = Kit.label({ Size = UDim2.new(1, 0, 0, 60), Position = UDim2.new(0, 0, 0.5, -44), Text = Kit.spaced("Endeavor", 2), Font = UI.Title, TextSize = 44, TextTransparency = 1, ZIndex = 6, Parent = screen })
	rule = Kit.make("Frame", { Size = UDim2.fromOffset(0, 1), AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0.5, 24), BackgroundColor3 = UI.Accent, BorderSizePixel = 0, ZIndex = 6 }, screen)
	barTop = Kit.make("Frame", { Size = UDim2.new(1, 0, 0, 0), BackgroundColor3 = Color3.new(0, 0, 0), BorderSizePixel = 0, ZIndex = 4 }, screen)
	barBottom = Kit.make("Frame", { Size = UDim2.new(1, 0, 0, 0), AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1), BackgroundColor3 = Color3.new(0, 0, 0), BorderSizePixel = 0, ZIndex = 4 }, screen)
	skipLine = Kit.make("Frame", { Size = UDim2.fromOffset(0, 2), AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -24), BackgroundColor3 = UI.Text, BorderSizePixel = 0, ZIndex = 7 }, screen)
end

local function showTitle(seconds)
	Kit.tween(title, 1.2, { TextTransparency = 0 })
	Kit.tween(rule, 1.6, { Size = UDim2.fromOffset(280, 1) })
	task.delay(seconds, function()
		Kit.tween(title, 0.8, { TextTransparency = 1 })
		Kit.tween(rule, 0.8, { Size = UDim2.fromOffset(0, 1) })
	end)
end

local function fade(to, seconds)
	Kit.tween(cover, seconds, { BackgroundTransparency = to }, Enum.EasingStyle.Sine)
end

local function letterbox(on)
	local h = if on then 70 else 0
	Kit.tween(barTop, 0.8, { Size = UDim2.new(1, 0, 0, h) })
	Kit.tween(barBottom, 0.8, { Size = UDim2.new(1, 0, 0, h) })
end

-- ===== props =====
local function kitPiece(name)
	local folder = ReplicatedStorage:FindFirstChild("IntroKit")
	local template = folder and folder:FindFirstChild(name)
	return template and template:Clone()
end

local function weldTo(model, part, offset)
	local parts = {}
	for _, p in model:GetDescendants() do
		if p:IsA("BasePart") then
			p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.Massless = false, false, false, false, true
			table.insert(parts, p)
		end
	end
	if #parts == 0 then
		return nil
	end
	local primary = parts[1]
	local pivot = model:GetPivot()
	for i = 2, #parts do
		local w = Instance.new("Weld")
		w.Part0, w.Part1 = primary, parts[i]
		w.C0 = primary.CFrame:ToObjectSpace(parts[i].CFrame)
		w.Parent = parts[i]
	end
	local hold = Instance.new("Weld")
	hold.Name = "Hold"
	hold.Part0, hold.Part1 = part, primary
	hold.C0 = offset
	hold.C1 = primary.CFrame:ToObjectSpace(pivot)
	hold.Parent = primary
	model.Parent = part.Parent
	return hold, primary
end

local function ridePistol(char)
	local held = char:FindFirstChild("HeldWeapon")
	if held and held:GetAttribute("WeaponId") == Config.Tutorial.KitWeapon and held.PrimaryPart and held:GetAttribute("BarrelY") then
		return held
	end
	return nil
end

local function setHeldVisible(char, visible)
	local held = ridePistol(char)
	if held then
		for _, p in held:GetDescendants() do
			if p:IsA("BasePart") then
				p.LocalTransparencyModifier = if visible then 0 else 1
			end
		end
	end
end

local function rackSlide(char)
	local held = ridePistol(char)
	if not held then
		return
	end
	for _, p in held:GetDescendants() do
		if p:IsA("BasePart") and p.Name:match("^Slide") then
			local weld = p:FindFirstChildOfClass("Weld")
			if weld and weld.Name ~= "Grip" then
				local home = weld.C0
				local back = home * CFrame.new(0, -0.3, 0) -- the barrel runs along the model's +Y
				Kit.tween(weld, 0.09, { C0 = back }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
				task.delay(0.16, function()
					Kit.tween(weld, 0.06, { C0 = home })
				end)
			end
		end
	end
end

-- The tunnel outside the windows: dark walls close to the glass and lamps going by.
-- The walls end where the station begins. That end is placed from the distance the train still has to travel, so it
-- stops StopZ behind the car (z -28..28) the moment the train does, and the real platform fills the windows.
local TUNNEL = { StopZ = -31, Far = 400 }
function TUNNEL.Remaining(t, speed)
	-- distance still to travel at time t: speed until the brakes, then speed * (1 - ease(brake)) down to zero
	local d, steps = 0, 48
	local a = math.max(t, T.Brake)
	if a < T.Stand then
		local h = (T.Stand - a) / steps
		for i = 0, steps - 1 do
			local b = span(a + (i + 0.5) * h, T.Brake, T.Stand)
			d += speed * (1 - ease(b)) * h
		end
	end
	if t < T.Brake then
		d += speed * (T.Brake - t)
	end
	return d
end
local function buildTunnel(carCF)
	local folder = Instance.new("Folder")
	folder.Name = "IntroTunnel"
	folder.Parent = workspace
	local walls, streaks = {}, {}
	for _, side in { -1, 1 } do
		local wall = Instance.new("Part")
		wall.Anchored, wall.CanCollide, wall.CanQuery = true, false, false
		wall.Size = Vector3.new(0.4, 16, 110)
		wall.CFrame = carCF * CFrame.new(side * 7.2, 4, 0) -- clear of the car's sides (12.6 wide)
		wall.Color, wall.Material = Color3.fromRGB(8, 8, 10), Enum.Material.SmoothPlastic
		wall:SetAttribute("Side", side)
		wall.Parent = folder
		table.insert(walls, wall)
		for i = 1, 4 do
			local s = Instance.new("Part")
			s.Anchored, s.CanCollide, s.CanQuery = true, false, false
			s.Size = Vector3.new(0.2, 0.5, 5)
			s.Material, s.Color = Enum.Material.Neon, Color3.fromRGB(255, 214, 150)
			s.Parent = folder
			local l = Instance.new("PointLight")
			l.Range, l.Brightness, l.Color = 22, 2.2, s.Color
			l.Parent = s
			table.insert(streaks, { part = s, side = side, z = -60 + i * 34 + (if side > 0 then 17 else 0) })
		end
	end
	return folder, walls, streaks
end

local function carLights(car, on)
	for _, d in car:GetDescendants() do
		if d:IsA("PointLight") and d.Parent.Name == "CarLight" then
			d.Enabled = on
			d.Parent.Material = if on then Enum.Material.Neon else Enum.Material.Glass
		end
	end
end

-- ===== the ride =====
local recover, ride
local function finish(char, standCF, fast)
	local cam = workspace.CurrentCamera
	local root = char and char:FindFirstChild("HumanoidRootPart")
	if root and standCF then
		root.CFrame = standCF
	end
	if cam then
		if root then
			-- handed to the player's own camera where the scene left it: behind the right shoulder, looking down the car
			local aim = Config.Aim.Ranged
			local shoulder = root.CFrame * CFrame.new(aim.ShoulderOffset + Vector3.new(0, 1.5, 0))
			cam.CFrame = CFrame.lookAt((shoulder * CFrame.new(0, 0, aim.Distance)).Position, shoulder.Position + root.CFrame.LookVector * 30)
		end
		cam.CameraType = Enum.CameraType.Custom
		cam.FieldOfView = 70
	end
	if setFirstPerson then
		setFirstPerson(false)
	end
	if hud then
		hud.Enabled = true
	end
	letterbox(false)
	if fast then
		fade(1, 0.8)
	end
	active = false
	Remotes.Intro:FireServer("Done")
end

local function play(car, seatCF, carCF)
	token += 1
	local mine = token
	active = true
	local char = player.Character or player.CharacterAdded:Wait()
	local root = char:WaitForChild("HumanoidRootPart", 10)
	local hum = char:WaitForChild("Humanoid", 10)
	if not (root and hum and typeof(seatCF) == "CFrame" and typeof(carCF) == "CFrame") then
		active = false
		Remotes.Intro:FireServer("Done")
		return
	end
	local cam = workspace.CurrentCamera
	if setFirstPerson then
		setFirstPerson(false) -- the ride is seen from outside the body
	end
	if hud then
		hud.Enabled = false
	end
	cover.BackgroundTransparency = 0
	letterbox(true)
	-- the pre-rendered opening (a flipbook test of Blender frames; it plays before the timeline starts)
	pcall(Flipbook.Play, screen, "Opening")
	if mine ~= token then
		return
	end
	showTitle(T.TitleOut - T.TitleIn)

	-- where the figure ends up: in the aisle, facing down the car toward the doors
	local standCF = carCF * CFrame.new(0, seatCF.Y - carCF.Y, 9) * CFrame.Angles(0, 0, 0) -- faces -Z (the doors are at z 0)
	local function L(x, y, z) -- a point in the car
		return carCF:PointToWorldSpace(Vector3.new(x, y, z))
	end
	local seatLocal = carCF:PointToObjectSpace(seatCF.Position)
	local sx, sz = seatLocal.X, seatLocal.Z
	local headSeated = Vector3.new(sx - 1.2, 3.9, sz)
	local chest = Vector3.new(sx, 3.6, sz)

	-- props. The server loads them a moment after it starts, and in a Studio test the ride starts at the same time
	-- (Andy, 2026-12-10: "the character has no cloak"), so wait for them under the title card.
	local deadline = os.clock() + 8
	local kitFolder = ReplicatedStorage:WaitForChild("IntroKit", 8)
	while kitFolder and os.clock() < deadline do
		if kitFolder:FindFirstChild("Cloak") and kitFolder:FindFirstChild("Holster") and kitFolder:FindFirstChild("Back")
			and ridePistol(char) then
			break
		end
		task.wait(0.1)
	end
	if mine ~= token then
		return
	end
	local cloak = kitPiece("Cloak")
	local torso = char:FindFirstChild("UpperTorso")
	local cloakHold
	if cloak and torso then
		cloakHold = weldTo(cloak, torso, CFrame.new())
	end
	-- what the cloak covers stays unseen until it leaves the shoulders (local copies, so plain Transparency)
	local hidden = {}
	local function conceal(model)
		if not cloakHold then
			return -- no cloak: the holstered pistol shows from the start
		end
		for _, p in model:GetDescendants() do
			if p:IsA("BasePart") then
				hidden[p] = p.Transparency
				p.Transparency = 1
			end
		end
	end
	local function reveal()
		for p, was in hidden do
			p.Transparency = was
		end
		table.clear(hidden)
	end
	-- the weapon across the back: the body's own stowed weapon when it has one, else the kit's
	local back = if char:FindFirstChild("StowedWeapon") then nil else kitPiece("Back")
	if back and torso then
		conceal(back)
		weldTo(back, torso, CFrame.new(0, 0.1, 0.62) * CFrame.Angles(0, 0, math.rad(-28)) * CFrame.Angles(math.rad(90), 0, 0))
	end
	-- the hip holster with a copy of the real pistol in it (see DRAW). While seated it rides the thigh; once up it
	-- hangs from the hips, where the hand finds it.
	local holster = kitPiece("Holster")
	local gunCopy
	local held, hand, lower = ridePistol(char), char:FindFirstChild("RightHand"), char:FindFirstChild("LowerTorso")
	local thigh = char:FindFirstChild("RightUpperLeg")
	local gunAt -- the pistol's own origin (the grip it is modelled round) in the LowerTorso's frame while holstered
	if held and hand and lower and thigh then
		-- by the gun's origin, not its pivot: the pivot follows whichever part loads first, so it moves with the model
		local c1 = held:GetAttribute("GripC1")
		local origin = if held.PrimaryPart and typeof(c1) == "CFrame" then held.PrimaryPart.CFrame * c1:Inverse() else held:GetPivot()
		gunAt = DRAW.Grab * hand.CFrame:ToObjectSpace(origin)
		gunCopy = held:Clone()
		gunCopy.Name = "IntroHolstered" -- not "HeldWeapon": GunFeel, Hands and first person look for that name
		for _, d in gunCopy:GetDescendants() do
			if d:IsA("JointInstance") or d:IsA("WeldConstraint") or d:IsA("Script") or d:IsA("LocalScript") then
				d:Destroy()
			end
		end
		gunCopy.PrimaryPart = nil
		gunCopy.WorldPivot = origin
		gunCopy.Parent = char
		conceal(gunCopy)
		weldTo(gunCopy, thigh, DRAW.Thigh:Inverse() * gunAt)
		if holster then
			local ref = holster:FindFirstChild("Ref_Gunmetal", true)
			if ref then
				holster.PrimaryPart = nil
				holster.WorldPivot = ref.CFrame -- the speck sits on the pistol's origin in the holster's frame
				ref:Destroy()
			end
			conceal(holster)
			weldTo(holster, thigh, DRAW.Thigh:Inverse() * gunAt)
		end
	elseif holster then
		holster:Destroy()
		holster = nil
	end
	local function toHips(model)
		if not (model and model.Parent and lower and gunAt) then
			return
		end
		for _, d in model:GetDescendants() do
			if d:IsA("Weld") and d.Name == "Hold" then
				d.Part0, d.C0 = lower, gunAt
			end
		end
	end
	-- Until the draw the pistol in the hand is not seen, and the real kit (vest, belt, stowed weapon, worn gear)
	-- is under the cloak until it goes. Several systems write LocalTransparencyModifier every frame (Roblox's own
	-- camera, GunFeel, first person), so this is written last in each frame while the ride runs.
	local keep = { Held = false, Kit = cloakHold == nil, List = {}, At = 0 }
	pcall(function()
		RunService:BindToRenderStep("IntroKeep", 2100, function()
			if not char.Parent then
				return
			end
			local now = os.clock()
			if now - keep.At > 0.5 then
				keep.At = now
				table.clear(keep.List)
				for _, child in char:GetChildren() do
					local name = child.Name
					local kind = if name == "HeldWeapon" then (if child == ridePistol(char) then "Held" else "Hidden")
						elseif name == "StowedWeapon" or name == "KitWorn" or name == "ChestTorch" or name:match("^Worn_") then "Kit"
						elseif child == cloak or child == holster or child == back or child == gunCopy then "Prop"
						else "Body" -- the body itself: always drawn (a first-person view left on from before the ride,
						-- or Roblox's own close-camera fade, hid it: Andy, 2026-12-10, "the model is invisible")
					if kind then
						for _, d in child:GetDescendants() do
							if d:IsA("BasePart") then
								table.insert(keep.List, { d, kind })
							end
						end
					end
				end
			end
			for _, e in keep.List do
				local part, kind = e[1], e[2]
				if part.Parent then
					part.LocalTransparencyModifier = if kind == "Prop" or kind == "Body" or keep[kind] then 0 else 1
				end
			end
		end)
	end)
	-- the cloak is live cloth: it lies over the body, the pistol on the thigh and the weapon on the back, and
	-- trails when it is thrown (it stops when the cloak is destroyed)
	if cloakHold then
		Cloth.Attach(cloak, char, { Extra = { holster, gunCopy, back } })
	end
	setHeldVisible(char, false)
	local tunnel, walls, streaks = buildTunnel(carCF)
	local rumble = Sounds.Loop("TrainLoop", 0)
	Anims.Play(char, "Intro_Seated", { fade = 0 })

	local t0 = os.clock()
	local speed = 150 -- studs/s the tunnel goes by
	local fired = {}
	local function once(key, at, fn)
		if not fired[key] and os.clock() - t0 >= at then
			fired[key] = true
			fn()
		end
	end
	local skipHeld = 0
	local shake = 0.05
	local lastShot, blendFrom
	local BLEND = 0.9
	local function dip()
		cover.BackgroundTransparency = 0.15
		fade(1, 0.45)
	end
	local conn
	local function cleanup()
		if conn then
			conn:Disconnect()
		end
		tunnel:Destroy()
		if rumble then
			rumble.Volume = 0
		end
		carLights(car, true)
		pcall(function()
			RunService:UnbindFromRenderStep("IntroKeep")
		end)
		for _, e in keep.List do
			if e[1].Parent then
				e[1].LocalTransparencyModifier = 0
			end
		end
		for _, name in { "Intro_Seated", "Intro_Stand", "Intro_CloakToss", "Intro_Draw", "Intro_Rack" } do
			Anims.Stop(char, name, 0.2)
		end
		if cloak then
			cloak:Destroy()
		end
		if gunCopy then
			gunCopy:Destroy() -- the holster stays on the hips, empty
			gunCopy = nil
		end
		setHeldVisible(char, true)
		task.delay(6, function()
			if back then
				back:Destroy() -- by now the view is from inside the head
			end
		end)
	end

	conn = RunService.RenderStepped:Connect(function(dt)
		if mine ~= token or not char.Parent then
			cleanup()
			active = false
			return
		end
		local t = os.clock() - t0
		-- skip: hold Space
		if UserInputService:IsKeyDown(Enum.KeyCode.Space) then
			skipHeld += dt
		else
			skipHeld = 0
		end
		skipLine.Size = UDim2.fromOffset(math.clamp(skipHeld, 0, 1) * 160, 2)
		if skipHeld >= 1 or t >= T.End then
			skipLine.Size = UDim2.fromOffset(0, 2)
			cleanup()
			finish(char, standCF, skipHeld >= 1)
			return
		end

		-- the tunnel: slows to a stop with the brakes
		local brake = span(t, T.Brake, T.Stand)
		local v = speed * (1 - ease(brake))
		local tail = TUNNEL.StopZ + TUNNEL.Remaining(t, speed)
		for _, s in streaks do
			s.z -= v * dt
			if s.z < -70 then
				s.z += 140
			end
			s.part.CFrame = carCF * CFrame.new(s.side * 6.85, 5.6, s.z)
			local past = s.z > tail -- beyond the tunnel's end: out in the station
			s.part.Transparency = if past then 1 else 0.6 * brake
			s.part:FindFirstChildOfClass("PointLight").Brightness = if past then 0 else 2.2 * (1 - 0.6 * brake)
		end
		-- the walls' trailing end runs past the windows and stops behind the car: the platform slides in
		for _, w in walls do
			local hi = math.min(tail, TUNNEL.Far)
			w.Transparency = if hi <= -TUNNEL.Far + 1 then 1 else 0
			local len = math.max(hi + TUNNEL.Far, 1)
			w.Size = Vector3.new(0.4, 16, len)
			w.CFrame = carCF * CFrame.new(w:GetAttribute("Side") * 7.2, 4, -TUNNEL.Far + len / 2)
		end
		if rumble then
			rumble.Volume = 0.5 * span(t, 0.5, 3) * (1 - ease(brake))
			rumble.PlaybackSpeed = 1 - 0.35 * ease(brake)
		end
		shake = 0.05 * (1 - ease(brake)) + (if t > T.Brake and t < T.Stand then 0.07 * math.sin(brake * math.pi) else 0)

		once("open", T.Open, function()
			fade(1, 1.6)
		end)
		once("brake", T.Brake, function()
			Sounds.Play("TrainBrake", nil, { Volume = 0.7 })
			-- the car lights stutter as it comes in
			task.spawn(function()
				for _, gap in { 0.08, 0.3, 0.06, 0.5, 0.05 } do
					carLights(car, false)
					task.wait(gap)
					carLights(car, true)
					task.wait(0.12)
				end
			end)
		end)
		once("stand", T.Stand, function()
			Anims.Stop(char, "Intro_Seated", 0.25)
			Anims.Play(char, "Intro_Stand", { fade = 0.2 })
		end)
		once("hips", T.Stand + 1.6, function()
			-- up and still (Intro_Stand's pose): the holster leaves the thigh for the hips, where the hand will find it
			toHips(holster)
			toHips(gunCopy)
		end)
		once("cloak", T.Cloak, function()
			Anims.Play(char, "Intro_CloakToss", { fade = 0.12 })
		end)
		once("let", T.CloakLet, function()
			Sounds.Play("CloakWhoosh", nil, { Volume = 0.6 })
			reveal()
			keep.Kit = true
			if cloakHold and cloak then
				-- it leaves the shoulders: up, back along the car, turning
				local primary = cloakHold.Part1
				cloakHold:Destroy()
				for _, p in cloak:GetDescendants() do
					if p:IsA("BasePart") then
						p.Massless = false
					end
				end
				local away = (carCF * CFrame.new(0, 0, 1)).Position - carCF.Position
				primary.AssemblyLinearVelocity = away * 22 + Vector3.new(0, 16, 0) + carCF.RightVector * -4
				primary.AssemblyAngularVelocity = Vector3.new(3, 5, -4)
				task.delay(0.35, function()
					for _, p in cloak:GetDescendants() do
						if p:IsA("BasePart") then
							p.CanCollide = true
						end
					end
				end)
			end
		end)
		once("draw", T.Draw, function()
			Anims.Stop(char, "Intro_CloakToss", 0.15)
			Anims.Play(char, "Intro_Draw", { fade = 0.1 })
			-- the hand is on the grip: the copy goes and the real pistol, in the same place, comes up with the hand
			task.delay(DRAW.GrabAt, function()
				if gunCopy then
					gunCopy:Destroy()
					gunCopy = nil
				end
				keep.Held = true
				setHeldVisible(char, true)
			end)
		end)
		once("rack", T.Rack, function()
			Anims.Play(char, "Intro_Rack", { fade = 0.1 })
			-- the slide goes back under the hand and slams home with its own sounds (client/GunFeel, the same work
			-- the T key does in play); the old tween and click only when GunFeel does not follow this gun
			local ok, shown = pcall(GunFeel.Rack, char, DRAW.Rack)
			keep.Racked = ok and shown
		end)
		once("click", T.RackClick, function()
			if not keep.Racked then
				Sounds.Play("Rack", nil, { Volume = 0.9 })
				rackSlide(char)
			end
		end)
		once("step", T.Step, function()
			Anims.Stop(char, "Intro_Stand", 0.25)
			local walk = Anims.Play(char, "Walk", { fade = 0.2 }) -- the root is carried, so the legs are ours to move
			task.delay(T.Behind - T.Step - 0.15, function()
				if walk then
					walk:Stop(0.25)
				end
			end)
		end)
		-- the step into the aisle (the root is ours to place: the server holds it anchored until "Done")
		if t >= T.Step then
			local u = ease(span(t, T.Step, T.Behind))
			root.CFrame = seatCF:Lerp(standCF, u)
		else
			root.CFrame = seatCF
		end

		-- the camera: the wide shot cuts through a dip to black to the rider; after that each shot grows out of
		-- the last (BLEND seconds from where the camera was), so the ride reads as one take
		local shot = if t < T.Close then 1 elseif t < T.Stand then 2 elseif t < T.Draw then 3 elseif t < T.Step then 4 else 5
		if shot ~= lastShot then
			if shot == 2 and lastShot == 1 then
				dip()
			elseif lastShot and shot >= 3 then
				blendFrom = { cf = cam.CFrame, fov = cam.FieldOfView, t = t }
			end
			lastShot = shot
		end
		local from, at, fov
		if t < T.Close then
			local u = ease(span(t, T.Aisle, T.Close))
			from = Vector3.new(1.4, 5.4, sz - 34 + u * 9)
			at = Vector3.new(sx + 0.6, 3.4, sz)
			fov = 48
		elseif t < T.Stand then
			local u = span(t, T.Close, T.Stand)
			from = Vector3.new(sx + 4.6 - u * 0.9, 2.9, sz + 3.2 - u * 0.5)
			at = headSeated:Lerp(headSeated + Vector3.new(0.3, 0.25, 0), ease(span(t, T.Brake, T.Stand)))
			fov = 38
		elseif t < T.Draw then
			local u = ease(span(t, T.Stand, T.Draw))
			from = Vector3.new(sx + 5.8, 3.0 + u * 0.5, sz - 3.4 + u * 1.2)
			at = chest + Vector3.new(0, 0.4 + u * 0.3, 0)
			fov = 46
		elseif t < T.Step then
			local u = ease(span(t, T.Draw, T.Step))
			from = Vector3.new(sx + 3.4 - u * 0.6, 4.3, sz - 1.9)
			at = Vector3.new(sx + 0.7, 3.9, sz - 0.2)
			fov = 34
		else
			-- round behind to the shoulder the game is played over, and it stays there
			local aim = Config.Aim.Ranged
			local rootCF = root.CFrame
			local shoulder = rootCF * CFrame.new(aim.ShoulderOffset + Vector3.new(0, 1.5, 0))
			local behind = (shoulder * CFrame.new(0, 0, aim.Distance)).Position
			local front = L(sx + 2.8, 4.3, sz - 1.9)
			local u = ease(span(t, T.Step, T.Push))
			-- swing out through the aisle side so the path does not cut the body
			local mid = (rootCF * CFrame.new(5.5, 3.2, 3)).Position
			local a = front:Lerp(mid, u)
			local b = mid:Lerp(behind, u)
			local pos = a:Lerp(b, u)
			local look = (rootCF.Position + Vector3.new(0, 1.6, 0)):Lerp(shoulder.Position + rootCF.LookVector * 30, u)
			cam.CFrame = CFrame.lookAt(pos, look)
			cam.FieldOfView = 46 + 24 * u
			from = nil
		end
		cam.CameraType = Enum.CameraType.Scriptable
		if from then
			local sway = Vector3.new(math.noise(t * 3.1, 0) * shake, math.noise(0, t * 2.7) * shake, 0)
			cam.CFrame = CFrame.lookAt(L(from.X, from.Y, from.Z) + sway, L(at.X, at.Y, at.Z))
			cam.FieldOfView = fov
		end
		if blendFrom then
			local u = span(t, blendFrom.t, blendFrom.t + BLEND)
			if u >= 1 then
				blendFrom = nil
			else
				local k = ease(u)
				cam.CFrame = blendFrom.cf:Lerp(cam.CFrame, k)
				cam.FieldOfView = blendFrom.fov + (cam.FieldOfView - blendFrom.fov) * k
			end
		end
		if t > T.Step then
			letterbox(false)
		end
	end)
end

-- The over-the-shoulder camera sits beside the head (Humanoid.CameraOffset), so Roblox's own wall check starts
-- outside the body and in a narrow place (the train car, a corridor) the camera went through the wall and showed
-- the far side of it. This pulls the camera in to the first solid thing between the head and where it wants to be.
-- It only moves the camera's position, never its turn, so the player's own camera control is untouched.
local guardParams = RaycastParams.new()
guardParams.FilterType = Enum.RaycastFilterType.Exclude
local function blocks(part)
	if not part.CanCollide then
		return false
	end
	local model = part:FindFirstAncestorOfClass("Model")
	return not (model and model:FindFirstChildOfClass("Humanoid"))
end
function Intro.GuardCamera()
	local cam = workspace.CurrentCamera
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	if active or not (cam and root) or cam.CameraType ~= Enum.CameraType.Custom then
		return
	end
	local head = root.Position + Vector3.new(0, 1.5, 0)
	local want = cam.CFrame.Position
	local span = want - head
	if span.Magnitude < 1 then
		return -- first person
	end
	local ignore = { char, cam }
	guardParams.FilterDescendantsInstances = ignore
	local from = head
	for _ = 1, 6 do
		local hit = workspace:Raycast(from, want - from, guardParams)
		if not hit then
			return
		end
		if blocks(hit.Instance) then
			local back = math.max((hit.Position - head).Magnitude - 0.45, 0.2)
			cam.CFrame = cam.CFrame.Rotation + head + span.Unit * back
			return
		end
		table.insert(ignore, hit.Instance)
		guardParams.FilterDescendantsInstances = ignore
		from = hit.Position
	end
end

-- The ride must always hand the screen back. If building it fails, or it never reaches its end, drop to the
-- standing player: the token change makes a running ride clean itself up on its next frame.
function recover(why)
	warn("[Intro] the ride was cut short:", why)
	token += 1
	pcall(function()
		RunService:UnbindFromRenderStep("IntroKeep")
	end)
	local ok = pcall(finish, player.Character, nil, true)
	if not ok then
		active = false
		cover.BackgroundTransparency = 1
		if hud then
			hud.Enabled = true
		end
		Remotes.Intro:FireServer("Done")
	end
end

function ride(car, seatCF, carCF)
	local ok, err = pcall(play, car, seatCF, carCF)
	if not ok then
		recover(err)
		return
	end
	local mine = token
	task.delay(T.End + 12, function()
		if active and mine == token then
			recover("it did not end")
		end
	end)
end

function Intro.Init(opts)
	hud, setFirstPerson = opts.Hud, opts.SetFirstPerson
	buildScreen()
	-- after the camera (200), its shake (201) and the aim (202)
	RunService:BindToRenderStep("ShoulderGuard", 203, function()
		if not pcall(Intro.GuardCamera) then
			RunService:UnbindFromRenderStep("ShoulderGuard")
		end
	end)
	-- a returning conduit: the name, then the world
	local started = false
	showTitle(2.2)
	task.delay(3.4, function()
		if not started and not active then
			fade(1, 1.2)
		end
	end)
	Remotes.Intro.OnClientEvent:Connect(function(what, car, seatCF, carCF)
		if what == "Play" then
			started = true
			task.spawn(ride, car, seatCF, carCF)
		elseif what == "Timeout" then
			-- the server gave the ride up and freed the body: never leave the screen dark over it
			if active then
				recover("the server ended the ride")
			end
		elseif what == "Resume" then
			started = true
			cover.BackgroundTransparency = 0
			fade(1, 1.2)
		elseif what == "End" then
			-- the lift: dark, then the city
			fade(0, 0.5)
			task.delay(1.4, function()
				if setFirstPerson then
					setFirstPerson(false)
				end
				fade(1, 1.6)
			end)
		end
	end)
	_ = Lighting
end

return Intro
