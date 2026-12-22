-- The gun in the first-person view (owner, 2026-12-10: "The player first person doesnt work, and i'd like the weapon
-- and firstperson models to look like the ones from the gif"; his reference is a night street shooter clip: a big,
-- detailed carbine low in the right of the frame, gloved hands with knit sleeves, a box holographic sight brought up to
-- the eye; ideas only, nothing copied).
--
-- In first person with a gun out, the body (and the gun in its hand) is hidden for its owner and a local copy of the
-- gun is flown in front of the camera instead, with two gloved hands of jointed fingers (the same pieces and finger
-- rules as client/Hands.lua) and sleeves running back out of the frame:
--   * at the hip the gun sits low and to the right; aimed (RMB) it comes up until the sight is on the eye line;
--   * it trails a turn a little, bobs with the step, kicks on a spring on every shot and settles;
--   * every piece of the copy follows the hidden gun in the hand, so the slide, the carrier and the magazine that
--     client/GunFeel moves move here too;
--   * on a reload it dips and rolls toward the off hand.
-- Everything here is local to the owner. Other players see the body and the gun in its hand.
local ViewModel = {}

local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local C -- Config.ViewModel
local FT -- Config.WarMovement.Fingers
local camera, player, opts
local Fingers, Hands, GunFeel, Weapons, GunParts, Assets
local view -- the copy: see build()
local active = false
local aimBlend, reloadBlend, sprintBlend = 0, 0, 0
local bobPhase = 0
local lastLook
local lag, kickRot, kickPos

-- a pistol is authored barrel +Y, top +Z: this turns it to the rifles' frame (+X the gun's left, +Y up, +Z the muzzle)
local PISTOL_TURN = CFrame.fromMatrix(Vector3.zero, Vector3.new(-1, 0, 0), Vector3.new(0, 0, 1), Vector3.new(0, 1, 0))
local TURN = CFrame.Angles(0, math.pi, 0) -- the gun's +Z (muzzle) onto the camera's -Z (ahead)

-- ===== springs =====
local function spring(frequency, damping) return { p = Vector3.zero, v = Vector3.zero, f = frequency, d = damping } end
local function stepSpring(s, target, dt)
	local w = 2 * math.pi * s.f
	local steps = math.max(1, math.ceil(dt * 120))
	local h = dt / steps
	for _ = 1, steps do
		s.v += ((target - s.p) * (w * w) - s.v * (2 * s.d * w)) * h
		s.p += s.v * h
	end
end
local function resetSprings()
	lag = spring(C.Lag.Frequency, C.Lag.Damping)
	kickRot = spring(C.Kick.Frequency, C.Kick.Damping)
	kickPos = spring(C.Kick.Frequency, C.Kick.Damping)
	lastLook = nil
end

-- ===== the copy =====
local function gripWeld(held)
	local primary = held.PrimaryPart
	local w = primary and primary:FindFirstChild("Grip")
	return if w and w:IsA("Weld") and w.Part0 then w else nil
end

-- the gun's own frame in the world, from the hand it is welded to (GunFeel moves the gun by its weld's C1, so this
-- frame stays with the hand and every move of the gun shows up in the parts' places within it)
local function realFrame(held)
	local w = gripWeld(held)
	if not w then return nil end
	-- the weld puts the primary at hand * C0 * C1^-1 and C1 is the primary in the model's own frame, so the model's
	-- frame is hand * C0 * C1^-2 (with C1 as built: GunFeel moves the whole gun by rewriting it)
	local c1 = held:GetAttribute("GripC1")
	if typeof(c1) ~= "CFrame" then c1 = w.C1 end
	local f = w.Part0.CFrame * w.C0 * c1:Inverse() * c1:Inverse()
	return if held:GetAttribute("BarrelY") then f * PISTOL_TURN else f
end

local function clear()
	if view then
		view.Model:Destroy()
		view = nil
	end
end

local function vmin(a, b) return Vector3.new(math.min(a.X, b.X), math.min(a.Y, b.Y), math.min(a.Z, b.Z)) end
local function vmax(a, b) return Vector3.new(math.max(a.X, b.X), math.max(a.Y, b.Y), math.max(a.Z, b.Z)) end

local function keyOf(held) return tostring(held:GetAttribute("WeaponId")) .. "|" .. tostring(held:GetAttribute("Build") or "") end

local function cylinder(name, color, material)
	local p = Instance.new("Part")
	p.Name = name
	p.Shape = Enum.PartType.Cylinder
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Color, p.Material = color, material
	return p
end
local function ball(name, color, material)
	local p = cylinder(name, color, material)
	p.Shape = Enum.PartType.Ball
	return p
end
-- a cylinder from a to b of diameter d
local function span(part, a, b, d)
	local len = (b - a).Magnitude
	if len < 1e-3 then return end
	part.Size = Vector3.new(len, d, d)
	part.CFrame = CFrame.lookAt((a + b) / 2, b) * CFrame.Angles(0, math.pi / 2, 0)
end

local function buildHand(model, source)
	local parts = {}
	for _, p in source:GetChildren() do
		local piece, mat = string.match(p.Name, "^(%w+)_(%w+)$")
		if mat == C.GloveMaterial and p:IsA("BasePart") then
			local c = p:Clone()
			c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch, c.CastShadow = true, false, false, false, false
			Assets.Tint(c, C.Glove)
			c.Parent = model
			parts[piece] = c
		end
	end
	return if parts.Palm then parts else nil
end

local function build(char, held, def)
	clear()
	local A = realFrame(held)
	if not A then return nil end
	local long = def ~= nil and def.Family == "Rifle"
	local model = Instance.new("Model")
	model.Name = "ViewGun"
	local inv = A:Inverse()
	local map, list = {}, {}
	local lo, hi = Vector3.new(math.huge, math.huge, math.huge), Vector3.new(-math.huge, -math.huge, -math.huge)
	local optLo, optHi, trigLo, trigHi
	local endZ, topY = -math.huge, -math.huge -- of the suppressor on a pistol: it is left out of the pistol's own shape
	for _, d in held:GetDescendants() do
		if d:IsA("BasePart") then
			local c = d:Clone()
			for _, k in c:GetChildren() do
				if not (k:IsA("SurfaceAppearance") or k:IsA("DataModelMesh") or k:IsA("Decal")) then k:Destroy() end
			end
			c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch, c.CastShadow = true, false, false, false, false
			c.LocalTransparencyModifier = 0
			if string.split(c.Name, "_")[1] == "AccLens" then
				c.Transparency = C.LensTransparency -- clear enough to see through when the sight is at the eye
			end
			c.Parent = model
			map[d] = c
			table.insert(list, d)
			local cf = inv * d.CFrame
			local h = d.Size / 2
			local ext = Vector3.new(
				math.abs(cf.RightVector.X) * h.X + math.abs(cf.UpVector.X) * h.Y + math.abs(cf.LookVector.X) * h.Z,
				math.abs(cf.RightVector.Y) * h.X + math.abs(cf.UpVector.Y) * h.Y + math.abs(cf.LookVector.Y) * h.Z,
				math.abs(cf.RightVector.Z) * h.X + math.abs(cf.UpVector.Z) * h.Y + math.abs(cf.LookVector.Z) * h.Z
			)
			local at = cf.Position
			if not long and d:GetAttribute("Component") == "Muzzle" then
				endZ, topY = math.max(endZ, at.Z + ext.Z), math.max(topY, at.Y + ext.Y)
			elseif d.Transparency < 0.95 then
				lo, hi = vmin(lo, at - ext), vmax(hi, at + ext)
			end
			if d:GetAttribute("Component") == "Optic" then
				optLo, optHi = vmin(optLo or at - ext, at - ext), vmax(optHi or at + ext, at + ext)
			elseif string.split(d.Name, "_")[1] == "Trigger" then
				trigLo, trigHi = vmin(trigLo or at - ext, at - ext), vmax(trigHi or at + ext, at + ext)
			end
		end
	end
	if #list == 0 then
		model:Destroy()
		return nil
	end
	local height, length = hi.Y - lo.Y, hi.Z - lo.Z
	local pose = if long then C.Rifle else C.Pistol
	-- the line of sight: the window of a sight on the rail, else along the top of the gun
	local sightY = if optLo then optLo.Y + (optHi.Y - optLo.Y) * C.OpticEye else math.max(hi.Y, topY) + C.IronAbove
	-- the bore and its end
	local scale = (def and def.Model and def.Model.Scale) or 1
	local spec = def and def.Model and GunParts.Guns[def.Model.Gun or ""]
	local barrel = spec and GunParts.Barrel(def.Model.Gun, def.Model.Attachments)
	local boreY = if barrel then barrel.End.Y * scale else hi.Y - height * 0.25
	local muzzle = Vector3.new(0, boreY, math.max(hi.Z, endZ))
	-- the firing hand: the middle of its palm from the trigger's face, the forearm back and down
	local kind = if long then FT.Right.Rifle else FT.Right.Pistol
	local triggerAt, palmAt
	if trigLo then
		triggerAt = Vector3.new(0, trigLo.Y + (trigHi.Y - trigLo.Y) * 0.3, trigHi.Z)
		palmAt = Vector3.new(-kind.Out, triggerAt.Y + kind.FromTrigger.Y, triggerAt.Z + kind.FromTrigger.Z)
	elseif long then
		palmAt = Vector3.new(-kind.Out, boreY - height * 0.45, lo.Z + length * 0.3)
	else
		palmAt = Vector3.new(-kind.Out, hi.Y - height * 0.62, lo.Z + length * 0.22)
	end
	local back = math.rad(kind.Wrist)
	local rightWrist = Fingers.WristAt(1, palmAt, Vector3.new(1, 0, 0), Vector3.new(0, -math.cos(back), -math.sin(back)))
	-- the off hand: under a rifle's handguard, or cupped round the firing hand on a pistol
	local leftAt, mode
	if long then
		mode = FT.Left.Support
		local under = if barrel then barrel.Under * scale else Vector3.new(0, boreY - height * 0.2, palmAt.Z + C.Reach)
		leftAt = Vector3.new(0, under.Y, math.min(under.Z, palmAt.Z + C.Reach))
	else
		mode = FT.Left.Cup
		leftAt = palmAt + FT.Left.Cup.Offset
	end
	local leftWrist = Fingers.WristAt(-1, leftAt, mode.Normal, mode.Wrist)
	-- the eye, in the gun's frame, when it is aimed: on the sight line, the firing hand Grip ahead of it
	local eye = Vector3.new(0, sightY, palmAt.Z - pose.Grip)
	-- hands, sleeves and a red dot in the sight's window
	local source = ReplicatedStorage:FindFirstChild("ViewHands")
	local hands = {}
	if source then
		hands.Right = buildHand(model, source)
		hands.Left = buildHand(model, source)
	end
	local sleeves = {}
	for _, side in { "Right", "Left" } do
		local s = {
			Cuff = cylinder("Cuff" .. side, C.Glove, Enum.Material.Leather),
			Fore = cylinder("Fore" .. side, C.Sleeve, Enum.Material.Fabric),
			Elbow = ball("Elbow" .. side, C.Sleeve, Enum.Material.Fabric),
			Upper = cylinder("Upper" .. side, C.Sleeve, Enum.Material.Fabric),
		}
		for _, p in s do
			p.Parent = model
		end
		sleeves[side] = s
	end
	local dot
	if optLo then
		dot = ball("Reticle", C.Reticle, Enum.Material.Neon)
		dot.Size = Vector3.new(C.ReticleSize, C.ReticleSize, C.ReticleSize)
		dot.Parent = model
	end
	model.Parent = camera
	view = {
		Model = model,
		Key = keyOf(held),
		Held = held,
		Char = char,
		Map = map,
		List = list,
		Long = long,
		Pose = pose,
		Eye = eye,
		Muzzle = muzzle,
		RightWrist = rightWrist,
		LeftWrist = leftWrist,
		Hands = hands,
		Sleeves = sleeves,
		Dot = dot,
		DotAt = if optLo then Vector3.new(0, sightY, (optLo.Z + optHi.Z) / 2) else nil,
		Trigger = triggerAt,
		Radius = held:GetAttribute("GripRadius"),
		Frame = nil,
	}
	return view
end

local function gunOut(char)
	local held = char:FindFirstChild("HeldWeapon")
	if not (held and held:IsA("Model")) then return nil end
	-- the weapon's id is the character's "Weapon"; the model's WeaponId is the gun model's (the Carbine is an "M4A1")
	local id = char:GetAttribute("Weapon")
	if not id or held:GetAttribute("WeaponId") ~= Weapons.Held(id) then return nil end
	local def = Weapons.Defs[id]
	if def and Weapons.IsGun(def) then return held, def end
	return nil
end

-- ===== every frame =====
local function place(hand, wrist, side, pose)
	if not hand then return end
	for piece, cf in Fingers.Pieces(wrist, side, pose) do
		local p = hand[piece]
		if p then p.CFrame = cf end
	end
end

-- A sleeve from the glove to a shoulder below the screen: the cuff along the back of the hand, then a two-bone arm
-- (forearm, upper arm) whose elbow bends toward `pole` (down and out); too far apart, the arm runs straight.
local function arm(s, wrist, shoulder, pole)
	local up = wrist.UpVector -- the forearm leaves the wrist along the hand's +Y
	local cuffEnd = wrist.Position + up * C.CuffLength
	span(s.Cuff, wrist.Position + up * 0.01, cuffEnd, C.CuffWidth)
	local d = shoulder - cuffEnd
	local dist = d.Magnitude
	if dist < 1e-3 then return end
	local dir = d / dist
	local lf, lu = C.Forearm, C.UpperArm
	local elbow
	if dist >= lf + lu then
		elbow = cuffEnd + dir * (dist * lf / (lf + lu))
	else
		local x = (lf * lf - lu * lu + dist * dist) / (2 * dist)
		local h = math.sqrt(math.max(0, lf * lf - x * x))
		local side = pole - dir * pole:Dot(dir)
		if side.Magnitude < 1e-4 then side = Vector3.new(0, -1, 0) end
		elbow = cuffEnd + dir * x + side.Unit * h
	end
	span(s.Fore, cuffEnd - up * 0.02, elbow, C.SleeveWidth)
	s.Elbow.Size = Vector3.new(1, 1, 1) * C.SleeveWidth * 1.05
	s.Elbow.CFrame = CFrame.new(elbow)
	span(s.Upper, elbow, shoulder, C.SleeveWidth * 1.1)
end

function ViewModel.Step(dt)
	local char = player.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	local root = char and char:FindFirstChild("HumanoidRootPart")
	local held, heldDef
	if char then
		held, heldDef = gunOut(char)
	end
	local want = C.Enabled
		and opts.FirstPerson()
		and hum ~= nil
		and root ~= nil
		and hum.Health > 0
		and held ~= nil
		and not (char:GetAttribute("NeckHold") or char:GetAttribute("Carrying"))
		and not (char:GetAttribute("Cutscene") or char:GetAttribute("Takedown") or char:GetAttribute("Hidden") or char:GetAttribute("Knocked"))
	if not want then
		if active then
			active = false
			clear()
		end
		return
	end
	if not view or view.Held ~= held or view.Key ~= keyOf(held) or not view.Model.Parent then
		if not build(char, held, heldDef) then
			active = false
			return
		end
		resetSprings()
		aimBlend = if opts.Aiming() then 1 else 0
	end
	active = true
	local A = realFrame(held)
	if not A then return end
	-- the hands that are not there yet (the pieces come from the server)
	if not view.Hands.Right then
		local source = ReplicatedStorage:FindFirstChild("ViewHands")
		if source then
			view.Hands.Right = buildHand(view.Model, source)
			view.Hands.Left = buildHand(view.Model, source)
		end
	end

	local aiming = opts.Aiming()
	aimBlend += ((if aiming then 1 else 0) - aimBlend) * math.min(1, dt * C.AimRate)
	local reloading = char:GetAttribute("Reloading") == true
	reloadBlend += ((if reloading then 1 else 0) - reloadBlend) * math.min(1, dt * C.ReloadRate)
	local flat = root.AssemblyLinearVelocity * Vector3.new(1, 0, 1)
	local speed = flat.Magnitude
	local sprinting = speed > C.SprintSpeed and not aiming
	sprintBlend += ((if sprinting then 1 else 0) - sprintBlend) * math.min(1, dt * C.SprintRate)

	-- the gun trails a turn of the view and comes back on a spring
	camera = workspace.CurrentCamera or camera -- the camera can be replaced (cutscenes)
	if view.Model.Parent ~= camera then view.Model.Parent = camera end
	local cam = camera.CFrame
	local look = cam.LookVector
	if lastLook then
		local yaw = math.deg(math.atan2(-look.X, -look.Z) - math.atan2(-lastLook.X, -lastLook.Z))
		yaw = (yaw + 180) % 360 - 180
		local pitch = math.deg(math.asin(math.clamp(look.Y, -1, 1)) - math.asin(math.clamp(lastLook.Y, -1, 1)))
		local most = C.Lag.Hip + (C.Lag.Aim - C.Lag.Hip) * aimBlend
		local p = lag.p + Vector3.new(-pitch, -yaw, 0) * C.Lag.Gain
		lag.p = Vector3.new(math.clamp(p.X, -most, most), math.clamp(p.Y, -most, most), 0)
	end
	lastLook = look
	stepSpring(lag, Vector3.zero, dt)
	stepSpring(kickRot, Vector3.zero, dt)
	stepSpring(kickPos, Vector3.zero, dt)

	-- the step: a figure of eight that fades when aimed
	bobPhase += dt * speed * C.Bob.Rate
	local bobShare = math.min(1, speed / 16) * (1 - aimBlend * C.Bob.AimKeep)
	local bob = Vector3.new(math.sin(bobPhase) * C.Bob.Side, -math.abs(math.cos(bobPhase)) * C.Bob.Up, 0) * bobShare
	-- breathing
	local t = os.clock()
	local breath = Vector3.new(math.sin(t * 1.1) * C.Breath, math.sin(t * 2.2) * C.Breath * 0.6, 0) * (1 - aimBlend * 0.7)

	local pose = view.Pose
	local hip = pose.Hip * (1 - aimBlend)
	local low = C.Sprint.Offset * sprintBlend + C.Reload.Offset * reloadBlend
	local hipShare = 1 - aimBlend
	local base = cam
		* CFrame.new(hip + low + bob + breath + kickPos.p)
		* CFrame.Angles(
			math.rad(lag.p.X + kickRot.p.X + (pose.HipPitch or 0) * hipShare + C.Sprint.Pitch * sprintBlend + C.Reload.Pitch * reloadBlend),
			math.rad(lag.p.Y + kickRot.p.Y + (pose.HipYaw or 0) * hipShare + C.Sprint.Yaw * sprintBlend),
			math.rad(kickRot.p.Z + pose.HipRoll * hipShare + C.Reload.Roll * reloadBlend)
		)
	local V = base * TURN * CFrame.new(-view.Eye)
	view.Frame = V

	-- every piece where the hidden gun has it
	local rel = V * A:Inverse()
	local parts, cframes = {}, {}
	for _, d in view.List do
		local c = view.Map[d]
		if d.Parent then
			table.insert(parts, c)
			table.insert(cframes, rel * d.CFrame)
			c.LocalTransparencyModifier = if GunFeel.Hides(char, d) then 1 else 0
		end
	end
	workspace:BulkMoveTo(parts, cframes, Enum.BulkMoveMode.FireCFrameChanged)
	if view.Dot then
		view.Dot.CFrame = V * CFrame.new(view.DotAt)
		view.Dot.Transparency = 1 - math.clamp(aimBlend * 2 - 1, 0, 1)
	end

	-- the hands: the firing hand round the grip, its first finger on the trigger when aimed; the off hand on the
	-- handguard (or cupping the firing hand)
	local rightWrist = V * view.RightWrist
	local leftWrist = V * view.LeftWrist
	if reloadBlend > 0.01 then
		-- the off hand leaves the gun for the magazine and comes back
		local away = cam * CFrame.new(C.Reload.Hand)
		leftWrist = leftWrist:Lerp(CFrame.new(away.Position) * leftWrist.Rotation, math.sin(math.min(1, reloadBlend) * math.pi / 2) * 0.85)
	end
	local okR, right = pcall(Hands.Hold, if view.Long then "Rifle" else "Pistol", 1, aiming, view.Radius)
	local okL, left = pcall(Hands.Hold, if view.Long then "Support" else "Cup", -1, false, nil)
	if okR and okL then
		place(view.Hands.Right, rightWrist, 1, right)
		place(view.Hands.Left, leftWrist, -1, left)
	end
	arm(view.Sleeves.Right, rightWrist, (cam * CFrame.new(C.Shoulder.Right)).Position, cam:VectorToWorldSpace(C.Pole.Right))
	arm(view.Sleeves.Left, leftWrist, (cam * CFrame.new(C.Shoulder.Left)).Position, cam:VectorToWorldSpace(C.Pole.Left))
end

-- ===== what the rest of the client asks =====
function ViewModel.Active() return active and view ~= nil end
function ViewModel.Shows(char) return active and view ~= nil and view.Char == char end
-- where the own round leaves, in the view (the tracer and the flash start here)
function ViewModel.Muzzle() return if active and view and view.Frame then view.Frame * view.Muzzle else nil end
-- a shot: the gun jumps on its springs and settles
function ViewModel.Kick(loud)
	if not (active and view) then return end
	local K = if view.Long then C.Kick.Rifle else C.Kick.Pistol
	local share = 1 - aimBlend * C.Kick.AimShare
	local side = (math.random() - 0.5) * 2
	kickRot.v += Vector3.new(K.Rise, side * K.Twist, side * K.Roll) * share * (if loud then 1 else 0.7)
	kickPos.v += Vector3.new(0, K.Hop, K.Back) * share
end
function ViewModel.State() -- for tests
	local sleeves = 0
	for _ in (view and view.Sleeves or {}) do
		sleeves += 1
	end
	return { Active = active, View = view, Aim = aimBlend, Sleeves = sleeves, Dot = view and view.Dot }
end

-- opts: { Camera, Player, Config = Config.ViewModel, Fingers = Config.WarMovement.Fingers, FingersModule, Hands,
-- GunFeel, Weapons, GunParts, Assets, FirstPerson = function, Aiming = function }
function ViewModel.Init(options)
	opts = options
	C, FT, camera, player = opts.Config, opts.Fingers, opts.Camera, opts.Player
	Fingers, Hands, GunFeel, Weapons, GunParts, Assets = opts.FingersModule, opts.Hands, opts.GunFeel, opts.Weapons, opts.GunParts, opts.Assets
	if not (C and FT) then return end
	resetSprings()
	RunService:BindToRenderStep("ViewModel", 203, function(dt)
		local ok, err = pcall(ViewModel.Step, dt)
		if not ok then
			active = false
			clear()
			warn("ViewModel: " .. tostring(err))
		end
	end)
end

return ViewModel
