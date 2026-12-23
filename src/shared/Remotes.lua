-- Server creates the RemoteEvents, client waits for them. Same API on both sides.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local NAMES = {
	-- client -> server
	"Attack", "Heavy", "Feint", "Flicker", "Block", "Sprint", "Dodge", "UseSkill", "SetSkill", "Allocate", "UseItem", "EquipItem", "Unequip", "Craft", "TutorialSkip", "Grab", "Throw", "Drop", "WarBuy", "WarRepair", "WarOrder", "RecruitAsk", "HideoutClaim", "HideoutBuild", "HideoutUpgrade", "HideoutRepair", "ItemUpgrade", "VaultPut", "VaultTake", "HideoutInvite", "HideoutKick", "HideoutLeave",
	-- Front (war world) client -> server
	"Dev", "Takedown", "Cqc", "Crouch", "Whistle", "Intro", "MoveItem", "DropItem", "VaultMove", "ContainerTake", "SortItems", "Autonet", "Buy", "Terminal", "Swap", "QuickMed", "Active", "Build", "Party", "Arm", "Companion", "Proxy", "Light", "Setting",
	"Fire", "Reload", "Rack", "SwingLook", "Mode", "Switch", "Unjam", "Aim", "Lean", "Grenade", "Heal", "Artillery", "Deploy", "Entrench", "Unlink", "Stance", "Mark", "FieldMod",
	-- server -> client
	"CombatEvent", "StatsChanged", "InventoryChanged", "LoadoutChanged", "QuestChanged", "Announce", "PhaseChanged", "Died", "Tutorial", "Raid", "World", "Uplink", "RecruitApp", "Hideout", "Scales", "Hill", "Weapon", "Soldier", "Stealth",
}

local folder
if RunService:IsServer() then
	folder = Instance.new("Folder")
	folder.Name = "Remotes"
	for _, name in NAMES do
		local remote = Instance.new("RemoteEvent")
		remote.Name = name
		remote.Parent = folder
	end
	folder.Parent = ReplicatedStorage
else
	folder = ReplicatedStorage:WaitForChild("Remotes")
end

local remotes = {}
for _, name in NAMES do
	remotes[name] = folder:WaitForChild(name)
end
return remotes
