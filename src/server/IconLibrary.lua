-- Clones every inventory icon model into ReplicatedStorage.Icons so the client can show items in
-- ViewportFrames. Runs in the background after startup; the grid falls back to labels until then.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Assets = require(ReplicatedStorage.Shared.Assets)
local GunParts = require(ReplicatedStorage.Shared.GunParts)
local Items = require(ReplicatedStorage.Shared.Items)
local Weapons = require(ReplicatedStorage.Shared.Weapons)
local HeldWeapons = require(script.Parent.Common.HeldWeapons)
local ModelAssets = require(script.Parent.Common.ModelAssets)

local IconLibrary = {}

function IconLibrary.Init()
	local folder = Instance.new("Folder")
	folder.Name = "Icons"
	folder.Parent = ReplicatedStorage
	task.spawn(function()
		for itemId in Items.Defs do
			-- the field kit screen shows the real thing (owner, 2026-12-11: "3D renders of the real models"): a gun
			-- is the one held in the hand, assembled from its parts with its sight and muzzle; else its whole model
			local model
			local gun, attachments = nil, nil
			if Weapons.Defs[itemId] then
				gun, attachments = Weapons.Held(itemId)
			end
			if gun and GunParts.Guns[gun] then
				local ok, built = pcall(HeldWeapons.Assemble, gun, attachments)
				model = ok and built or nil
			end
			if not model then
				local assetId = (gun and Assets.Weapons[gun] and Assets.Weapons[gun].Id) or Assets.IconFor(itemId)
				local template = assetId and ModelAssets.Template(assetId)
				model = template and template:Clone()
			end
			if model then
				if model:IsA("BasePart") then
					local holder = Instance.new("Model")
					model.Parent = holder
					model = holder
				end
				local device = gun and not GunParts.Guns[gun] and HeldWeapons.Device(gun, attachments, model:GetPivot())
				if device then
					device.Parent = model -- the suppressor on a one-piece pistol
				end
				Assets.Dress(model)
				for _, p in model:GetDescendants() do
					if p:IsA("BasePart") then
						p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
					elseif p:IsA("PointLight") then
						p:Destroy()
					end
				end
				model.Name = itemId
				model.Parent = folder
			end
			task.wait() -- spread the loads over frames
		end
	end)
end

return IconLibrary
