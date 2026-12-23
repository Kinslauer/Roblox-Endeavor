-- Flashlight (Endeavor client; server/Flashlight owns the light). The key:
--   * F (the default) with a gun out switches the light (a gun's rail light, else the chest one); with a blade or
--     fists F stays block and parry. With the pack screen open F switches the chest light.
--   * Rebound (Rows: the loadout panel, L) to another key, that key switches the light at any time.
--   Began(key, packOpen) -> true when the key was the light's
--   Rows(panel, addRow)  the light key, the cell left, Unclip
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("Config"))
local Remotes = require(Shared:WaitForChild("Remotes"))
local Weapons = require(Shared:WaitForChild("Weapons"))

local L = Config.Light
local player = Players.LocalPlayer
local Flashlight = {}

function Flashlight.KeyName()
	local name = player:GetAttribute("LightKey")
	return if type(name) == "string" and Enum.KeyCode[name] then name else L.Key
end

local function gunOut()
	local char = player.Character
	local def = char and Weapons.Defs[char:GetAttribute("Weapon") or ""]
	return Weapons.IsGun(def)
end

function Flashlight.Began(key, packOpen)
	local name = Flashlight.KeyName()
	if key ~= Enum.KeyCode[name] then return false end
	if name ~= "F" then
		Remotes.Light:FireServer()
		return true
	end
	if packOpen then
		Remotes.Light:FireServer("Chest")
		return true
	end
	if gunOut() then
		Remotes.Light:FireServer()
		return true
	end
	return false -- F with a blade: block and parry
end

local NICE = { Four = "4", Five = "5", Six = "6", Comma = ",", Period = ".", CapsLock = "CAPS" }

function Flashlight.Rows(panel, addRow)
	local name = Flashlight.KeyName()
	local char = player.Character
	local charge = char and char:GetAttribute("LightCharge")
	local label = ("LIGHT KEY . %s%s"):format(NICE[name] or name, if name == "F" then " (with a gun out)" else "")
	if charge then
		label ..= ("   CELL %d%%"):format(math.floor(charge * 100 + 0.5))
	end
	local buttons = {
		{
			text = "Change",
			color = Color3.fromRGB(70, 74, 56),
			fn = function()
				local at = table.find(L.Keys, name) or 0
				local nextName = L.Keys[at % #L.Keys + 1]
				player:SetAttribute("LightKey", nextName) -- shown at once; the server keeps it
				Remotes.Setting:FireServer("LightKey", nextName)
			end,
		},
	}
	if char and char:FindFirstChild("ChestTorch") then
		table.insert(buttons, {
			text = "Unclip",
			color = Color3.fromRGB(90, 60, 40),
			fn = function()
				Remotes.Light:FireServer("Unclip") -- back in the pack
			end,
		})
	end
	addRow(panel, label, buttons, nil)
	return 1
end

return Flashlight
