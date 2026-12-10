-- Handling: how a conduit with a gun moves (owner, 2026-11-11: "the game should control like Metal gear 4 ... and
-- incorporate the modern gunplay and mechanics of MGSV"). Ideas only; everything here is ours.
--   * stances: C tap = crouch, hold C = prone, sprint + C = dive, Space = up one, Shift from low = up and run.
--     The server owns the stance (the `Stance` attribute; this never predicts it), Stats owns the speed,
--     character/Animate plays the body, and this drops the camera and does the dive and the prone roll (Q).
--   * the gun (a Sidearm out): hold RMB = aim over the shoulder (closer, narrower, slower); V while aiming = down
--     the sights (first person) and back; R = change the magazine; LMB fires as before.
--   * the wall (Q with a gun out, a wall within reach): back to it; walk along it; hold RMB at its end to step
--     out and aim, let go to come back; Q again, or pushing away from it, leaves.
--   * the arms: one looping pose at a time for what the hands are doing (ready, aim, wall, neck hold, carry).
-- CQC (X) is in client/Stealth.lua with the guards it is done to.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("Config"))
local Remotes = require(Shared:WaitForChild("Remotes"))
local Weapons = require(Shared:WaitForChild("Weapons"))
local Sounds = require(Shared:WaitForChild("Sounds"))
local Anims = require(Shared:WaitForChild("Anims"))

local S = Config.Stealth
local ST, AIM, COVER = S.Stance, S.Aim, S.Cover
local player = Players.LocalPlayer

local Handling = {}
-- the gun worked piece by piece in every hand and the fingers on every body (the Front's work, client/GunFeel.lua and
-- client/Hands.lua); started from Handling.Init, reached by the main script through these fields
Handling.GunFeel = require(script.Parent:WaitForChild("GunFeel"))
Handling.Hands = require(script.Parent:WaitForChild("Hands"))
Handling.ViewModel = require(script.Parent:WaitForChild("ViewModel"))
Handling.Changed = nil -- set by the main script: called with "Stance" | "Aim" | "Cover" when the camera should be re-placed

local opts = {}
local aiming = false
local sights = false -- first person only because V asked for it (P's own first person is left alone)
local cover -- { normal, at (CFrame), side, out (0..1), wantOut }
local cHeld -- { at, done }
local lastRoll = 0
local push -- { velocity, until, from } a short shove (dive, prone roll)
local arms -- the looping arm pose playing now
local leaveSince

local function parts()
	local char = player.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	local root = char and char:FindFirstChild("HumanoidRootPart")
	if hum and root and hum.Health > 0 then
		return char, hum, root
	end
	return nil
end

local function changed(what)
	if Handling.Changed then
		Handling.Changed(what)
	end
end

function Handling.Stance()
	local char = player.Character
	return char and char:GetAttribute("Stance") or "Stand"
end

function Handling.GunOut()
	local char = player.Character
	local def = char and Weapons.Defs[char:GetAttribute("Weapon") or ""]
	return Weapons.IsGun(def), def
end

function Handling.Aiming()
	return aiming
end

function Handling.Sights()
	return sights
end

function Handling.InCover()
	return cover ~= nil
end

-- The body is placed by the wall, not by the camera, until you lean out of it.
function Handling.HoldsFacing()
	return cover ~= nil and not (aiming and cover.out > 0.5)
end

-- The over-the-shoulder camera while aiming (nil = the weapon's own preset).
function Handling.AimPreset()
	return if aiming and not sights then AIM else nil
end

-- How far the camera comes down for the stance.
function Handling.Drop()
	local stance = Handling.Stance()
	return Vector3.new(0, ST.CameraDrop[stance] or 0, 0)
end

local function busyHands(char)
	return char:GetAttribute("Takedown") or char:GetAttribute("NeckHold") or char:GetAttribute("Carrying") or char:GetAttribute("Cutscene")
end

-- ===== stances =====
local function setStance(stance)
	local char = parts()
	if char and Handling.Stance() ~= stance and not busyHands(char) then
		Remotes.Stance:FireServer(stance)
	end
end
Handling.SetStance = setStance

local function shove(root, velocity, seconds)
	push = { velocity = velocity, from = os.clock(), ends = os.clock() + seconds, root = root }
end

local function dive()
	local char, hum, root = parts()
	if not char then
		return
	end
	local dir = hum.MoveDirection
	dir = if dir.Magnitude > 0.1 then dir.Unit else root.CFrame.LookVector
	setStance("Prone")
	shove(root, dir * ST.Dive.Speed, ST.Dive.Seconds)
end

local function proneRoll()
	local char, hum, root = parts()
	if not char or os.clock() - lastRoll < ST.RollCooldown then
		return
	end
	lastRoll = os.clock()
	local right = root.CFrame.RightVector
	local side = if hum.MoveDirection.Magnitude > 0.1 and hum.MoveDirection:Dot(right) > 0.3 then 1 else -1
	Anims.Play(char, if side > 0 then "Prone_RollR" else "Prone_RollL", { fade = 0.05 })
	shove(root, right * side * ST.RollSpeed, ST.RollSeconds)
end

-- ===== the gun =====
local function setAim(on)
	local char = parts()
	on = on and char ~= nil and Handling.GunOut() and not busyHands(char)
	if aiming == on then
		return
	end
	aiming = on
	Remotes.Aim:FireServer(on)
	if cover then
		cover.wantOut = on
	end
	if not on and sights then
		sights = false
		if opts.SetFirstPerson then
			opts.SetFirstPerson(false)
		end
	end
	changed("Aim")
end

local function toggleSights()
	if not aiming or not opts.SetFirstPerson then
		return
	end
	if sights then
		sights = false
		opts.SetFirstPerson(false)
	elseif not (opts.FirstPerson and opts.FirstPerson()) then
		sights = true
		opts.SetFirstPerson(true)
	end
	changed("Aim")
end

-- ===== the wall =====
local rayParams = RaycastParams.new()
rayParams.FilterType = Enum.RaycastFilterType.Exclude

local function wallRay(from, dir, length)
	rayParams.FilterDescendantsInstances = { player.Character }
	local hit = workspace:Raycast(from, dir * length, rayParams)
	if not hit or math.abs(hit.Normal.Y) >= 0.3 or not hit.Instance.CanCollide then
		return nil
	end
	local model = hit.Instance:FindFirstAncestorOfClass("Model")
	if model and model:FindFirstChildOfClass("Humanoid") then
		return nil -- a guard or a body is not a wall
	end
	return hit
end

local function flat(v)
	local f = Vector3.new(v.X, 0, v.Z)
	return if f.Magnitude > 0.01 then f.Unit else Vector3.new(0, 0, -1)
end

local function leaveCover()
	if not cover then
		return
	end
	cover = nil
	changed("Cover") -- the main script's stance turns the body again
end

local function enterCover()
	local char, hum, root = parts()
	if not char or busyHands(char) or Handling.Stance() == "Prone" then
		return false
	end
	local best
	for i = 0, 7 do
		local a = i * math.pi / 4
		local dir = (root.CFrame * CFrame.Angles(0, a, 0)).LookVector
		local hit = wallRay(root.Position, flat(dir), COVER.Reach)
		if hit and (not best or hit.Distance < best.Distance) then
			best = hit
		end
	end
	if not best then
		return false
	end
	local normal = flat(best.Normal)
	local at = Vector3.new(best.Position.X, root.Position.Y, best.Position.Z) + normal * COVER.Stand
	cover = { normal = normal, at = CFrame.lookAt(at, at + normal), out = 0, wantOut = aiming, side = 1 }
	hum.AutoRotate = false
	root.CFrame = cover.at
	leaveSince = nil
	changed("Cover")
	return true
end

-- Which end of the wall is open within reach of where you stand (1 = your left as you face out, -1 = right, nil).
local function openSide(c)
	local tangent = c.normal:Cross(Vector3.yAxis)
	local cam = workspace.CurrentCamera
	local prefer = if cam and cam.CFrame.RightVector:Dot(tangent) >= 0 then 1 else -1
	for _, side in { prefer, -prefer } do
		local from = c.at.Position + tangent * side * COVER.EdgeProbe
		if not wallRay(from, -c.normal, COVER.Stand + 1.4) and not wallRay(c.at.Position, tangent * side, COVER.EdgeProbe) then
			return side
		end
	end
	return nil
end

local function stepCover(dt)
	local char, hum, root = parts()
	if not char or busyHands(char) or Handling.Stance() == "Prone" or not Handling.GunOut() then
		leaveCover()
		return
	end
	local c = cover
	local tangent = c.normal:Cross(Vector3.yAxis)
	-- leaning out to aim and coming back
	local goal = if c.wantOut then 1 else 0
	if goal == 1 and c.out == 0 then
		c.side = openSide(c) or 0
	end
	if c.out ~= goal then
		c.out = math.clamp(c.out + (if goal > c.out then 1 else -1) * dt / 0.16, 0, 1)
		local pos = c.at.Position + tangent * c.side * COVER.Step * c.out + c.normal * 0.25 * c.out
		pos = Vector3.new(pos.X, root.Position.Y, pos.Z)
		if c.out < 0.5 then
			root.CFrame = CFrame.lookAt(pos, pos + c.normal)
		else
			root.CFrame = CFrame.new(pos) * root.CFrame.Rotation
		end
		root.AssemblyLinearVelocity = Vector3.new(0, root.AssemblyLinearVelocity.Y, 0)
		if c.out == 0 or c.out == 1 then
			changed("Cover")
		end
		return
	end
	if c.out == 1 then
		-- out and aiming: held at the corner
		local pos = c.at.Position + tangent * c.side * COVER.Step + c.normal * 0.25
		root.CFrame = CFrame.new(pos.X, root.Position.Y, pos.Z) * root.CFrame.Rotation
		root.AssemblyLinearVelocity = Vector3.new(0, root.AssemblyLinearVelocity.Y, 0)
		return
	end
	-- on the wall: slide along it, stop at its end, leave by pushing away from it
	local move = hum.MoveDirection
	if move.Magnitude > 0.1 and move:Dot(c.normal) > 0.75 then
		leaveSince = leaveSince or os.clock()
		if os.clock() - leaveSince > 0.25 then
			leaveCover()
			return
		end
	else
		leaveSince = nil
	end
	local hit = wallRay(root.Position, -c.normal, COVER.Stand + 1.4)
	if hit then
		local normal = flat(hit.Normal)
		local at = Vector3.new(hit.Position.X, root.Position.Y, hit.Position.Z) + normal * COVER.Stand
		c.normal = normal
		c.at = CFrame.lookAt(at, at + normal)
		root.CFrame = c.at
	else
		-- past the end: back to the last place the wall was behind you
		root.CFrame = CFrame.lookAt(Vector3.new(c.at.Position.X, root.Position.Y, c.at.Position.Z), Vector3.new(c.at.Position.X, root.Position.Y, c.at.Position.Z) + c.normal)
		root.AssemblyLinearVelocity = Vector3.new(0, root.AssemblyLinearVelocity.Y, 0)
	end
end

-- ===== the arms =====
local function wantArms(char)
	if char:GetAttribute("Takedown") or char:GetAttribute("Cutscene") or char:GetAttribute("Reloading") then
		return nil
	elseif char:GetAttribute("Carrying") then
		return if Anims.Has("Drag") then "Drag" else "Carry"
	elseif char:GetAttribute("NeckHold") then
		return "Hold"
	elseif Handling.Stance() == "Prone" or not Handling.GunOut() then
		return nil
	elseif cover and cover.out < 0.5 then
		return "Cover_Idle"
	end
	local _, def = Handling.GunOut()
	local long = def.Family == "Rifle" -- two hands on it
	-- in first person the gun is always up: the low ready pose is below the bottom of the view
	if aiming or (opts.FirstPerson and opts.FirstPerson()) then
		return if long then "Aim_Rifle" else "Aim_Pistol"
	end
	return if long then "Rifle_Ready" else "Pistol_Ready"
end

local function driveArms()
	local char = parts()
	local want = char and wantArms(char) or nil
	if want ~= arms then
		local was = arms
		arms = want
		if was and player.Character then
			Anims.Stop(player.Character, was, 0.18)
		end
		if want and char then
			Anims.Play(char, want, { fade = 0.15 })
		end
	end
end

-- The trigger (LMB went down and the first round is away): a gun with Auto keeps firing while it is held.
local trigger = 0
function Handling.Trigger(fire)
	trigger += 1
	local mine = trigger
	local gun, def = Handling.GunOut()
	if not (gun and def.Action == "Auto") then
		return
	end
	local every = math.max(0.08, (def.Attacks[1].End or 0.15) + (def.ComboCooldown or 0) + 0.02)
	task.spawn(function()
		while true do
			task.wait(every)
			local still, now = Handling.GunOut()
			if mine ~= trigger or not still or now ~= def or not UserInputService:IsMouseButtonPressed(Enum.UserInputType.MouseButton1) then
				return
			end
			fire()
		end
	end)
end

-- ===== keys (the main script forwards them; true = used) =====
function Handling.Began(input, key)
	local char, hum = parts()
	if not char then
		return false
	end
	local gun = Handling.GunOut()
	if input.UserInputType == Enum.UserInputType.MouseButton2 then
		if gun and not busyHands(char) then
			setAim(true)
			return true -- with a gun out the right button aims; the heavy attack is a melee thing
		end
		return false
	elseif key == Enum.KeyCode.T then
		if gun and not busyHands(char) then
			Remotes.Rack:FireServer() -- a hand-racked gun: the next round
			return true
		end
		return false
	elseif key == Enum.KeyCode.C then
		if busyHands(char) then
			return true
		end
		local running = char:GetAttribute("Sprinting") == true and hum.MoveDirection.Magnitude > 0.1
		if running and Handling.Stance() ~= "Prone" then
			leaveCover()
			dive()
		else
			cHeld = { at = os.clock(), was = Handling.Stance() }
		end
		return true
	elseif key == Enum.KeyCode.Space then
		local stance = Handling.Stance()
		if stance ~= "Stand" then
			setStance(if stance == "Prone" then "Crouch" else "Stand")
			return true
		end
		return false
	elseif key == Enum.KeyCode.LeftShift then
		if Handling.Stance() ~= "Stand" then
			setStance("Stand") -- ...and the main script starts the sprint
		end
		leaveCover()
		return false
	elseif key == Enum.KeyCode.R and gun then
		Remotes.Reload:FireServer()
		return true
	elseif key == Enum.KeyCode.V and gun then
		toggleSights()
		return true
	elseif key == Enum.KeyCode.Q then
		if Handling.Stance() == "Prone" then
			proneRoll()
			return true
		elseif cover then
			leaveCover()
			return true
		elseif gun and enterCover() then
			return true
		end
		return false
	end
	return false
end

function Handling.Ended(input, key)
	if input.UserInputType == Enum.UserInputType.MouseButton2 then
		if aiming then
			setAim(false)
			return true
		end
	elseif key == Enum.KeyCode.C and cHeld then
		local held = cHeld
		cHeld = nil
		if not held.done then
			-- a tap: stand <-> crouch; from prone, up to a crouch
			setStance(if held.was == "Stand" then "Crouch" elseif held.was == "Crouch" then "Stand" else "Crouch")
		end
		return true
	end
	return false
end

function Handling.Init(options)
	opts = options or {}
	local camera = workspace.CurrentCamera
	local okFeel, errFeel = pcall(function()
		Handling.GunFeel.Init({ GunMotion = require(Shared:WaitForChild("GunMotion")), Weapons = Weapons, Sounds = Sounds,
			GunParts = require(Shared:WaitForChild("GunParts")), Config = Config.GunFeel, Motion = Config.WarMovement.GunMotion, Camera = camera })
		Handling.Hands.Init({ Camera = camera, Config = Config.Hands, Fingers = Config.WarMovement.Fingers, FingersModule = require(Shared:WaitForChild("Fingers")),
			HandParts = require(Shared:WaitForChild("HandParts")), Weapons = Weapons, GunFeel = Handling.GunFeel,
			Find = function()
				return ReplicatedStorage:FindFirstChild("ViewHands")
			end })
	end)
	if not okFeel then
		warn("Handling: gun feel / hands did not start: " .. tostring(errFeel))
	end
	local okView, errView = pcall(function()
		local VM = Handling.ViewModel
		VM.Init({ Camera = camera, Player = player, Config = Config.ViewModel, Fingers = Config.WarMovement.Fingers,
			FingersModule = require(Shared:WaitForChild("Fingers")), Hands = Handling.Hands, GunFeel = Handling.GunFeel,
			Weapons = Weapons, GunParts = require(Shared:WaitForChild("GunParts")), Assets = require(Shared:WaitForChild("Assets")),
			FirstPerson = function()
				local fp = (opts :: any).FirstPerson
				return fp ~= nil and fp() == true
			end,
			Aiming = function()
				return aiming
			end })
		Handling.GunFeel.InView = VM.Shows
		Handling.Hands.Skip = VM.Shows
	end)
	if not okView then
		warn("Handling: the first-person gun did not start: " .. tostring(errView))
	end
	RunService.Heartbeat:Connect(function(dt)
		-- C held: prone
		if cHeld and not cHeld.done and os.clock() - cHeld.at >= ST.ProneHold then
			cHeld.done = true
			if cHeld.was ~= "Prone" then
				leaveCover()
				setStance("Prone")
			end
		end
		-- a shove dies away over its time
		if push then
			local now = os.clock()
			local root = push.root
			if now >= push.ends or not root.Parent then
				push = nil
			else
				local k = 1 - (now - push.from) / (push.ends - push.from)
				local v = push.velocity * (0.35 + 0.65 * k)
				root.AssemblyLinearVelocity = Vector3.new(v.X, root.AssemblyLinearVelocity.Y, v.Z)
			end
		end
		local char = parts()
		if aiming and (not char or not Handling.GunOut() or busyHands(char)) then
			setAim(false)
		end
		if cover then
			stepCover(dt)
		end
		driveArms()
	end)
	-- The gun points where the reticle is (Andy, 2026-11-14: the Whisper's shots "did NOT go to the crosshair ... it
	-- was drawn incorrectly"). The aim poses hold the bore level and straight ahead, so looking up or down left the
	-- gun level while the round went to the reticle: the tracer left the muzzle at an angle to the barrel. While a
	-- gun is aimed the upper body now bends at the waist to the pitch from the gun to what the reticle is on (the
	-- own body from the camera; other bodies from the pitch the server last took from their shots, attribute
	-- AimPitch), written into the Waist joint after the animation step, like the movement lean.
	local PITCH = AIM.Pitch
	local bent = setmetatable({}, { __mode = "k" })
	local function ownPitch(char, root)
		local cam = workspace.CurrentCamera
		if not cam then
			return 0
		end
		local look = cam.CFrame.LookVector
		local params = RaycastParams.new()
		params.FilterType = Enum.RaycastFilterType.Exclude
		params.FilterDescendantsInstances = { char, cam }
		local hit = workspace:Raycast(cam.CFrame.Position, look * 400, params)
		local point = if hit then hit.Position else cam.CFrame.Position + look * 400
		local dir = point - (root.Position + Vector3.new(0, PITCH.GunHeight, 0))
		if dir.Magnitude < 3 then
			dir = look
		end
		return math.asin(math.clamp(dir.Unit.Y, -1, 1))
	end
	RunService.Stepped:Connect(function(_, dt)
		for _, p in Players:GetPlayers() do
			local char = p.Character
			local root = char and char:FindFirstChild("HumanoidRootPart")
			local upper = char and char:FindFirstChild("UpperTorso")
			local waist = upper and upper:FindFirstChild("Waist")
			if root and waist and (waist:IsA("Motor6D") or waist:IsA("AnimationConstraint")) then
				local want = 0
				local def = Weapons.Defs[char:GetAttribute("Weapon") or ""]
				if Weapons.IsGun(def) and not char:GetAttribute("Takedown") and not char:GetAttribute("Cutscene") then
					if p == player then
						if aiming and not Handling.HoldsFacing() then
							want = ownPitch(char, root)
						end
					elseif char:GetAttribute("Aiming") then
						want = math.rad(tonumber(char:GetAttribute("AimPitch")) or 0)
					end
				end
				local max = math.rad(PITCH.Max)
				want = math.clamp(want, -max, max)
				local b = bent[char]
				if not b then
					b = { cur = 0 }
					bent[char] = b
				end
				-- the animation writes the joint each step; where nothing animates it, take our own last bend off first
				local base = waist.Transform
				if b.wrote and base == b.wrote then
					base = b.turn:Inverse() * base
				end
				b.cur += (want - b.cur) * math.min(1, dt * PITCH.Rate)
				if math.abs(b.cur) > 1e-3 or b.wrote then
					-- about the body's own left-right line (the hips may be turned into a sideways step under it)
					local lower = waist.Part0 or (waist:IsA("AnimationConstraint") and waist.Attachment0 and waist.Attachment0.Parent)
					local c0 = if waist:IsA("Motor6D") then waist.C0 else (waist.Attachment0 and waist.Attachment0.CFrame or CFrame.identity)
					local axis = Vector3.new(1, 0, 0)
					if lower and lower:IsA("BasePart") then
						axis = (lower.CFrame * c0):VectorToObjectSpace(root.CFrame.RightVector)
					end
					b.turn = CFrame.fromAxisAngle(axis, b.cur)
					waist.Transform = b.turn * base
					b.wrote = if math.abs(b.cur) > 1e-3 then waist.Transform else nil
				end
			end
		end
	end)
	local lastStance = "Stand"
	local function bind(char)
		aiming, sights, cover, cHeld, push, arms = false, false, nil, nil, nil, nil
		lastStance = "Stand"
		char:GetAttributeChangedSignal("Stance"):Connect(function()
			local stance = Handling.Stance()
			if stance ~= lastStance then
				lastStance = stance
				changed("Stance")
			end
		end)
		char:GetAttributeChangedSignal("Weapon"):Connect(function()
			if not Handling.GunOut() then
				setAim(false)
				leaveCover()
			end
		end)
	end
	player.CharacterAdded:Connect(bind)
	if player.Character then
		bind(player.Character)
	end
	-- the magazine change and the empty click, on anyone
	Remotes.CombatEvent.OnClientEvent:Connect(function(kind, char, seconds)
		if typeof(char) ~= "Instance" then
			return
		end
		local root = char:FindFirstChild("HumanoidRootPart")
		local feel = Handling.GunFeel
		if kind == "Reload" then
			seconds = if type(seconds) == "number" and seconds > 0.1 then seconds else 1.5
			local def = Weapons.Defs[char:GetAttribute("Weapon") or ""]
			if def and def.Family == "Rifle" then
				Anims.Play(char, "Reload_Rifle", { fade = 0.1, speed = 2.2 / seconds })
			else
				Anims.Play(char, "Reload_Pistol", { fade = 0.1, speed = 1.5 / seconds })
			end
			-- the gun's own pieces and the off hand do the change (their sounds go with each step); if this gun is
			-- not followed here, the old two sounds
			local ok, shown = pcall(feel.Reload, char, seconds)
			if not (ok and shown) then
				Sounds.Play("DryClick", root, { Volume = 0.5, Pitch = 0.8 })
				task.delay(seconds * 0.66, function()
					if root and root.Parent then
						Sounds.Play("Rack", root, { Volume = 0.7 })
					end
				end)
			end
		elseif kind == "Rack" then
			local rackSeconds = if type(seconds) == "number" and seconds > 0.1 then seconds else 0.55
			Anims.Play(char, "Intro_Rack", { fade = 0.05, speed = 1.3 / rackSeconds })
			local ok, shown = pcall(feel.Rack, char, rackSeconds)
			if not (ok and shown) then
				task.delay(0.2, function()
					if root and root.Parent then
						Sounds.Play("Rack", root, { Volume = 0.45 })
					end
				end)
			end
		elseif kind == "DryFire" then
			Sounds.Play("DryClick", root)
			pcall(feel.Click, char)
		end
	end)
	_ = UserInputService
end

return Handling
