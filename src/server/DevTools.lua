-- Dev tools (Config.Dev.Enabled only): the F2 panel's server side. Teleports to landmarks, districts and
-- hideout sites, spawns hostiles, fires director events, heals, hands out materials, opens the world.
-- Every action is refused when Dev is off, so a release build cannot be driven from here.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage.Shared
local Config = require(Shared.Config)
local Remotes = require(Shared.Remotes)
local Net = require(script.Parent.Common.Net)
local City = require(script.Parent.City)
local Events = require(script.Parent.Events)
local Hideouts = require(script.Parent.Hideouts)
local Inventory = require(script.Parent.Inventory)
local Landmarks = require(script.Parent.Landmarks)
local NPCs = require(script.Parent.NPCs)
local WorldPhase = require(script.Parent.WorldPhase)

local DevTools = {}

local function root(player)
	return player.Character and player.Character:FindFirstChild("HumanoidRootPart")
end

local function teleport(player, position)
	local r = root(player)
	if r then
		player.Character:PivotTo(CFrame.new(position + Vector3.new(0, 4, 0)))
		Remotes.Announce:FireClient(player, "Teleported.", "Info")
	end
end

local actions = {}

-- "Armory", "RaidGate", "Terminal_<name>", "District_<name>", "Site_<n>"
function actions.Teleport(player, arg)
	arg = tostring(arg)
	for _, l in Landmarks.List() do
		if l.key == arg then
			return teleport(player, l.position - Vector3.new(0, 6, 0))
		end
	end
	local district = arg:match("^District_(.+)$")
	if district then
		local d = City.GetDistrict(district)
		if d then
			return teleport(player, d.Center + Vector3.new(0, 4, 30))
		end
	end
	local fkey = arg:match("^Frontier_(.+)$")
	if fkey then
		local Frontier = require(ReplicatedStorage.Shared.Frontier)
		local s = Frontier.Site(fkey)
		if s then
			return teleport(player, Vector3.new(s.Position.X, Frontier.Height(s.Position.X, s.Position.Z) + 4, s.Position.Z))
		end
		for _, cp in Frontier.Route do
			if cp.Key == fkey then
				local y = if cp.Position.Z > Frontier.CityEdge then Frontier.Height(cp.Position.X, cp.Position.Z) else Frontier.CityTop
				return teleport(player, Vector3.new(cp.Position.X, y + 4, cp.Position.Z))
			end
		end
	end
	if arg == "SumpShaft" then
		return teleport(player, Config.Barrens.Head + Vector3.new(0, 0, -8))
	end
	local site = tonumber(arg:match("^Site_(%d+)$"))
	if site and Hideouts.Sites[site] then
		return teleport(player, Hideouts.Sites[site].Position + Vector3.new(0, 4, 0))
	end
end

function actions.Spawn(player, arg)
	local r = root(player)
	if r and NPCs.Types[tostring(arg)] then
		local angle = math.random() * math.pi * 2
		NPCs.Spawn(tostring(arg), r.Position + Vector3.new(math.cos(angle) * 18, 3, math.sin(angle) * 18))
	end
end

-- F3 on the client: a rig report (what the client sees of nearby rigs), kept in a DataStore so it can
-- be read from an Open Cloud Luau session (the developer cannot see this client's screen or logs).
function actions.Report(player, arg)
	local ok, err = pcall(function()
		local store = game:GetService("DataStoreService"):GetDataStore("DevReports")
		store:SetAsync("latest", { Who = player.Name, At = os.time(), Text = tostring(arg):sub(1, 60000) })
	end)
	Remotes.Announce:FireClient(player, if ok then "> REPORT SENT" else "> REPORT FAILED: " .. tostring(err), "Info")
end

function actions.Cycle(player)
	local result = require(script.Parent.Cycle).Trigger()
	Remotes.Announce:FireClient(player, if result then ("Cycle %d ran."):format(result.Index) else "A cycle is already running.", "Info")
end

-- set the hour's weather now (the ruined city round: wet streets, mist, wind), keeping the time of day
function actions.Weather(player, arg)
	if arg ~= "Clear" and arg ~= "Rain" and arg ~= "Fog" then return end
	local Sky = require(script.Parent.Sky)
	Sky.Apply(workspace:GetAttribute("TimeOfDay") or "Night", arg)
	Remotes.Announce:FireClient(player, "> WEATHER: " .. string.upper(arg), "Info")
end

-- ride the train again / leave the station now
function actions.Intro(player, arg)
	local Tutorial = require(script.Parent.Tutorial)
	if arg == "Skip" then
		Tutorial.Finish(player)
	else
		task.spawn(Tutorial.Replay, player)
	end
end

function actions.Event(player, arg)
	local fire = Events.Fire[tostring(arg)]
	if fire then
		task.spawn(fire)
	end
end

function actions.Heal(player)
	local char = player.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if hum then
		hum.Health = hum.MaxHealth
		char:SetAttribute("Stamina", char:GetAttribute("MaxStamina"))
		char:SetAttribute("Posture", 0)
		char:SetAttribute("Charge", char:GetAttribute("MaxCharge") or 100)
	end
end

function actions.Materials(player)
	Inventory.AddAll(player, { Scrap = 30, Wire = 15, Cloth = 15, SheetMetal = 6, Pipe = 3, Battery = 4, Powder = 6, Glass = 4 })
end

function actions.Open(player)
	if not WorldPhase.IsOpen() then
		task.spawn(WorldPhase.Emerge)
	end
end

-- the lift street: into it at the gap, with the contract, its kit and the low-light optic fitted
function actions.Street(player)
	local Street = require(script.Parent.Street)
	if not Street.Level() then
		return
	end
	local PlayerData = require(script.Parent.Common.PlayerData)
	local data = PlayerData.Get(player)
	if data then
		data.Knowledge.Contracts = data.Knowledge.Contracts or {}
		data.Knowledge.Contracts.Street = data.Knowledge.Contracts.Street or { Done = 0 }
		data.Knowledge.Contacts = data.Knowledge.Contacts or {}
		data.Knowledge.Contacts.Broker = true
		if (data.Inventory.LowLightOptic or 0) <= 0 then
			Inventory.Add(player, "LowLightOptic", 1)
		end
		require(script.Parent.Gear).EquipGear(player, "LowLightOptic", "Eyes")
		require(script.Parent.Stats).Apply(player)
	end
	task.spawn(Street.Enter, player, true)
end

function actions.Kill(player)
	local hum = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
	if hum then
		hum.Health = 0
	end
end

function DevTools.Init()
	Net.On("Dev", { rate = 3, burst = 6, args = { "string", "text?" } }, function(player, action, arg)
		if not Config.Dev.Enabled then
			return
		end
		local fn = actions[action]
		if fn then
			fn(player, arg)
		end
	end)
end

return DevTools
