-- Smoke check the published swing clips in a Roblox execution server.
local assets = require(game:GetService("ReplicatedStorage").Shared.Assets)
local names = { "SkyHook", "AirCross", "Breakaway", "Starfall",
	"Cross", "SnapKick", "Breaker", "DrawCut", "Splitter", "ClubCrash",
	"ReverseArc", "Quake", "SpearDrive", "Lunge", "Rising", "RollDrive" }
local rig = Instance.new("Model")
local root = Instance.new("Part")
root.Name = "HumanoidRootPart"
root.Anchored = true
root.Parent = rig
rig.PrimaryPart = root
local hum = Instance.new("Humanoid")
hum.Parent = rig
local animator = Instance.new("Animator")
animator.Parent = hum
rig.Parent = workspace
local tracks = {}
for _, name in names do
	local a = Instance.new("Animation")
	a.AnimationId = "rbxassetid://" .. tostring(assert(assets.Anims["Swing_" .. name], name))
	tracks[name] = animator:LoadAnimation(a)
end
local deadline = os.clock() + 20
for _, name in names do
	local track = tracks[name]
	while track.Length == 0 and os.clock() < deadline do
		task.wait(0.1)
	end
	print(name, track.Length, track.Priority.Name, track.Looped)
	assert(math.abs(track.Length - 1) < 0.01 and not track.Looped and track.Priority == Enum.AnimationPriority.Action, name)
end
rig:Destroy()
print("PASS", #names, "swing tracks", game.PlaceVersion)
return true
