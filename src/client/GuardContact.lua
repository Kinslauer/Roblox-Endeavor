-- The paired clips drive the feet, torso and fall. Fit the palms to the moving collar
-- after animation so a shorter guard or a turning player doesn't break the hold.
local RunService = game:GetService("RunService")
local ArmIK = require(script.Parent:WaitForChild("ArmIK"))
local GunFeel = require(script.Parent:WaitForChild("GunFeel"))

local Contact = {}
local pairsByActor = {}

local function ease(x)
	x = math.clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end

local function reach(char, root, side, at, pole, weight)
	ArmIK.Hold(char, side, root.CFrame:PointToObjectSpace(at), nil, { Bare = true, Pole = pole, Weight = weight })
end

local function fit(state, elapsed)
	local char, guard = state.actor, state.guard
	local root, other = char:FindFirstChild("HumanoidRootPart"), guard:FindFirstChild("HumanoidRootPart")
	local chest = guard:FindFirstChild("UpperTorso")
	if not (root and other and chest) then return end
	local head = guard:FindFirstChild("Head")
	local neck = head and head:FindFirstChild("Neck")
	local collar = chest.CFrame * (if neck and neck:IsA("Motor6D") then neck.C0 else CFrame.new(0, chest.Size.Y * 0.5, 0))
	local size = math.clamp(chest.Size.X / 2, 0.75, 1.25)
	local depth = chest.Size.Z * 0.5
	local grab = if state.fromHold then 1 else ease(elapsed / 0.24)
	local brace = if state.fromHold then 1 else ease((elapsed - 0.07) / 0.23)
	local drop = if state.seconds then ease((elapsed / state.seconds - 0.54) / 0.22) else 0
	local weight = 1 - drop
	-- Sweep around the outside of the left shoulder before closing across the collar.
	-- The other palm braces the far shoulder, then lets go as the knees fold.
	local function point(x, y, z) return collar:PointToWorldSpace(Vector3.new(x * size, y * size, z)) end
	local left = point(-0.88 + 1.22 * grab, 0.06 - 0.16 * grab, -depth - 0.12 + drop * 0.25)
	local right = point(0.82 - 0.37 * brace, -0.32 + 0.29 * brace, depth * 0.58)
	reach(char, root, "Left", left, Vector3.new(-1, -0.22, -1.2), weight)
	reach(char, root, "Right", right, Vector3.new(1, -0.7, -0.3), weight * brace)
	-- His hands catch the sleeve a beat late, then fall away ahead of the release.
	local resist = brace * weight * weight
	reach(guard, other, "Left", point(-0.42, -0.16, -depth - 0.3), Vector3.new(-0.6, -1, 0), resist)
	reach(guard, other, "Right", point(0.17, -0.09, -depth - 0.31), Vector3.new(0.6, -1, 0), resist)
end

function Contact.Stop(char)
	local state = pairsByActor[char]
	if not state then return end
	for part, owner in state.hidden do
		if part.Parent and not GunFeel.Hides(owner, part) then part.LocalTransparencyModifier = 0 end
	end
	pairsByActor[char] = nil
end

function Contact.Start(char, guard, kind, seconds, fromHold)
	Contact.Stop(char)
	local state = { actor = char, guard = guard, kind = kind, seconds = seconds, fromHold = fromHold, start = os.clock(), hidden = {} }
	pairsByActor[char] = state
	for _, body in { char, guard } do
		local weapon = body:FindFirstChild("HeldWeapon")
		if weapon then
			for _, part in weapon:GetDescendants() do
				if part:IsA("BasePart") then state.hidden[part] = body end
			end
		end
	end
end

RunService:BindToRenderStep("GuardContact", 2010, function()
	for char, state in pairsByActor do
		local elapsed = os.clock() - state.start
		if not char.Parent or not state.guard.Parent or elapsed >= (state.seconds or 30) then
			Contact.Stop(char)
		else
			for part in state.hidden do
				if part.Parent then part.LocalTransparencyModifier = 1 end
			end
			if state.kind == "Rear" then fit(state, elapsed) end
		end
	end
end)

return Contact
