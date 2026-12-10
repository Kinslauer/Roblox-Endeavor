--!nocheck
-- The blade's smear (2026-12-10, gameplay upgrade "melee feel"; Andy earlier: "the combat swinging needs more
-- weight", and the old trail was one thin neon line at the tip). A Roblox Trail between two Attachments on the held
-- weapon itself, from the inner third of the blade to its tip, so the whole swept surface shows as a fading ribbon
-- that follows the real arc (ArmIK puts the hand on the traced grip, so the weapon is where the server's blade is).
-- Heavy blows leave a wider, warmer, longer smear. Fists and guns get no trail (Main keeps its tip line for fists).
local Config = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Config"))

local SwingTrail = {}

local function C()
	return Config.SwingTrail
		or {
			Base = 0.32,
			Light = { Life = 0.13, Color = Color3.fromRGB(225, 235, 255), Transparency = 0.35, Light = 0.6 },
			Heavy = { Life = 0.2, Color = Color3.fromRGB(255, 196, 120), Transparency = 0.2, Light = 0.85 },
		}
end

-- the part that carries the attachments, and the blade's ends in world space: the far end is the weapon's point
-- farthest from the hand, the near end Base of the way from the hand toward it
local function ends(held, hand)
	local primary = held.PrimaryPart or held:FindFirstChildWhichIsA("BasePart")
	if not primary then
		return nil
	end
	local h = hand.Position
	local far, best = nil, -1
	for _, p in held:GetDescendants() do
		if p:IsA("BasePart") and (p.Transparency or 0) < 1 then
			local s = p.Size / 2
			for _, c in { Vector3.new(1, 1, 1), Vector3.new(-1, 1, 1), Vector3.new(1, -1, 1), Vector3.new(1, 1, -1),
				Vector3.new(-1, -1, 1), Vector3.new(-1, 1, -1), Vector3.new(1, -1, -1), Vector3.new(-1, -1, -1) } do
				local w = p.CFrame:PointToWorldSpace(s * c)
				local d = (w - h).Magnitude
				if d > best then
					best, far = d, w
				end
			end
		end
	end
	if not far or best < 1 then
		return nil -- a knife-sized thing or nothing: no ribbon
	end
	return primary, h:Lerp(far, C().Base), far
end

-- the Trail for this weapon model (made once, kept on the model); nil for guns, fists and tiny blades
function SwingTrail.For(char)
	local held = char:FindFirstChild("HeldWeapon")
	local hand = char:FindFirstChild("RightHand")
	if not held or not hand or held:GetAttribute("BarrelY") ~= nil or held:FindFirstChild("Magazine_Gunmetal", true) then
		return nil
	end
	local t = held:FindFirstChild("SwingTrail", true)
	if t then
		return t
	end
	local part, near, far = ends(held, hand)
	if not part then
		return nil
	end
	local a0 = Instance.new("Attachment")
	a0.Name = "TrailNear"
	a0.WorldPosition = near
	a0.Parent = part
	local a1 = Instance.new("Attachment")
	a1.Name = "TrailFar"
	a1.WorldPosition = far
	a1.Parent = part
	t = Instance.new("Trail")
	t.Name = "SwingTrail"
	t.Attachment0, t.Attachment1 = a0, a1
	t.FaceCamera = false
	t.MinLength = 0.05
	t.Enabled = false
	t.Parent = part
	return t
end

function SwingTrail.Start(char, heavy)
	local t = SwingTrail.For(char)
	if not t then
		return nil
	end
	local s = if heavy then C().Heavy else C().Light
	t.Lifetime = s.Life
	t.Color = ColorSequence.new(s.Color)
	t.LightEmission = s.Light
	t.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, s.Transparency), NumberSequenceKeypoint.new(1, 1) })
	t.WidthScale = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(1, 0.35) })
	t.Enabled = true
	return t
end

function SwingTrail.Stop(char)
	local held = char and char:FindFirstChild("HeldWeapon")
	local t = held and held:FindFirstChild("SwingTrail", true)
	if t then
		t.Enabled = false
	end
end

return SwingTrail
