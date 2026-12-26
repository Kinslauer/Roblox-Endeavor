-- The shoulder camera trails a fast turn a little (2026-12-25, Andy's card "All three"; Config.Weather.Trail).
-- A real camera operator lags a whip pan by a beat and catches up. Each frame, after Roblox's camera (200), the
-- clean camera's turn rate gives a small offset the other way, followed on a spring, and the camera is swung by it
-- round the focus; before the next camera step (198) it comes off again, because Roblox's camera reads its next look
-- from this frame's (the same rule BodyCam's sway keeps; this nests inside it: on at 201, off at 198). Off in first
-- person, while aiming, and in any held or scripted camera, so the reticle is never pulled off the target.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Config"))

local CameraTrail = {}
local T = Config.Weather.Trail
local player = Players.LocalPlayer

local applied = CFrame.identity
local lastYaw, lastPitch
local offYaw, offPitch = 0, 0

local HELD = { "Aiming", "Cutscene", "Takedown", "NeckHold", "Knocked", "Hidden" }

local function wanted(cam)
	local char = player.Character
	if not char then return false end
	for _, name in HELD do
		if char:GetAttribute(name) then return false end
	end
	if cam.CameraType ~= Enum.CameraType.Custom then return false end
	-- third person only: the camera well back from what it looks at
	return (cam.Focus.Position - cam.CFrame.Position).Magnitude > 3
end

local function wrap(a) return (a + math.pi) % (2 * math.pi) - math.pi end

function CameraTrail.Undo()
	local cam = workspace.CurrentCamera
	if cam and applied ~= CFrame.identity then cam.CFrame = applied:Inverse() * cam.CFrame end
	applied = CFrame.identity
end

-- One frame (tests call it): returns the yaw and pitch offsets in degrees.
function CameraTrail.Step(dt)
	local cam = workspace.CurrentCamera
	if not cam or dt <= 0 then return 0, 0 end
	local look = cam.CFrame.LookVector
	local yaw = math.atan2(-look.X, -look.Z)
	local pitch = math.asin(math.clamp(look.Y, -1, 1))
	local on = wanted(cam)
	local ty, tp = 0, 0
	if on and lastYaw then
		ty = math.clamp(-wrap(yaw - lastYaw) / dt * T.Lag, -math.rad(T.MaxYaw), math.rad(T.MaxYaw))
		tp = math.clamp(-(pitch - lastPitch) / dt * T.Lag, -math.rad(T.MaxPitch), math.rad(T.MaxPitch))
	end
	lastYaw, lastPitch = yaw, pitch
	local k = math.min(1, dt * T.Rate)
	offYaw += (ty - offYaw) * k
	offPitch += (tp - offPitch) * k
	if math.abs(offYaw) + math.abs(offPitch) < 1e-4 then
		offYaw, offPitch = 0, 0
		return 0, 0
	end
	local focus = cam.Focus.Position
	local right = cam.CFrame.RightVector
	local turn = CFrame.fromAxisAngle(Vector3.yAxis, offYaw) * CFrame.fromAxisAngle(right, offPitch)
	applied = CFrame.new(focus) * turn * CFrame.new(-focus)
	cam.CFrame = applied * cam.CFrame
	return math.deg(offYaw), math.deg(offPitch)
end

local started = false
function CameraTrail.Start()
	if started or not (Config.Weather and Config.Weather.Enabled) then return end
	started = true
	RunService:BindToRenderStep("CameraTrailUndo", 198, CameraTrail.Undo) -- before BodyCam's (199) and the camera (200)
	RunService:BindToRenderStep("CameraTrail", 201, function(dt) -- after the camera, before BodyCam's sway (202)
		CameraTrail.Step(math.min(dt, 0.1))
	end)
end

return CameraTrail
