-- Run with tools/realserver/run_luau.py in Endeavor. Check the actual uploaded
-- meshes against the same palm, scale and first swing used by players and NPCs.
local shared = game:GetService("ReplicatedStorage").Shared
local Assets = require(shared.Assets)
local Weapons = require(shared.Weapons)
local Held = require(game:GetService("ServerScriptService").Server.Common.HeldWeapons)
local rig = Instance.new("Model")
local hand = Instance.new("Part")
hand.Name = "RightHand"
hand.Size = Vector3.new(0.2867, 0.564, 0.29)
hand.Anchored = true
hand.Parent = rig
rig.Parent = workspace
local checked = 0
for id, def in Weapons.Defs do
	if def.Model and not def.Model.Grip and not def.Attacks[1].Ranged then
		local model = assert(Held.Attach(rig, Weapons.Held(id)), id)
		local weld = model.PrimaryPart:FindFirstChild("Grip")
		local toHand = weld.C0 * weld.C1:Inverse() * model.PrimaryPart.CFrame:Inverse()
		local parts, grips, reach = 0, 0, 0
		for _, p in model:GetDescendants() do
			if p:IsA("MeshPart") then
				parts += 1
				local mat = p.Name:match("_(%w+)$")
				assert(Assets.Materials[mat] or Assets.Surfaces[mat], p.Name)
				local cf = toHand * p.CFrame
				if p.Name:match("^Grip_") then
					grips += 1
					assert((cf.Position - weld.C0.Position).Magnitude < 0.025, id .. " palm offset " .. tostring(cf.Position))
				end
				local half = p.Size / 2
				reach = math.max(reach, -cf.Z + math.abs(cf.RightVector.Z)*half.X
					+ math.abs(cf.UpVector.Z)*half.Y + math.abs(cf.LookVector.Z)*half.Z)
			end
		end
		local radius = model:GetAttribute("GripRadius")
		print(id, Assets.Weapons[id].Id, parts, "meshes", radius, "grip radius", reach, "reach")
		assert(grips == 1 and radius > 0.07 and radius < 0.12 and parts >= 7, id)
		assert(math.abs(reach+2.1-def.Attacks[1].Range) < 0.15, id .. " reach")
		assert(Assets.IconFor(id) == Assets.Weapons[id].Id, id .. " icon")
		checked += 1
	end
end
rig:Destroy()
assert(checked == 5, checked)
print("PASS melee", checked, "PlaceVersion", game.PlaceVersion)
return true
