-- Neural Net terminals: the door to the Front. Using one runs the uplink sequence on the
-- client and then teleports the conduit to the war place with their profile already shared.
-- The recruit app (shop / locker / order) is reachable from the same terminal.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TeleportService = game:GetService("TeleportService")

local Shared = ReplicatedStorage.Shared
local Config = require(Shared.Config)
local Remotes = require(Shared.Remotes)
local Assets = require(Shared.Assets)
local ModelAssets = require(script.Parent.Common.ModelAssets)
local Landmarks = require(script.Parent.Landmarks)
local Net = require(script.Parent.Common.Net)
local PlayerData = require(script.Parent.Common.PlayerData)
local Recruit = require(script.Parent.Common.Recruit)
local Combat = require(script.Parent.Combat)
local City = require(script.Parent.City)
local WorldPhase = require(script.Parent.WorldPhase)

local W = Config.War
local NeuralNet = {}
local uplinking = {}
local pendingTeleport = setmetatable({}, { __mode = "k" })
local terminals = {} -- [label] = where a conduit stands when the link drops them back here
local lastTerminal = {} -- player -> label of the terminal they last used

local function warOf(player)
	local data = PlayerData.Get(player)
	return data and Recruit.Init(data.War)
end

local function push(player)
	local war = warOf(player)
	if war then
		Remotes.RecruitApp:FireClient(player, Recruit.Snapshot(war))
	end
end

local function pickFaction(war)
	if war.Faction == "" then
		-- first deployment: balance the two sides across this server's conduits
		local counts = { Union = 0, Pact = 0 }
		for _, other in Players:GetPlayers() do
			local w = warOf(other)
			if w and counts[w.Faction] then
				counts[w.Faction] += 1
			end
		end
		war.Faction = if counts.Union <= counts.Pact then "Union" else "Pact"
	end
	return war.Faction
end

local function uplink(player)
	local char = player.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	local war = warOf(player)
	if not (hum and hum.Health > 0 and war) or uplinking[player] or not WorldPhase.IsOpen() then
		return
	end
	if Combat.InCombat(player) then
		Remotes.Announce:FireClient(player, "You can't tap in while someone is trying to kill you.", "Info")
		return
	end
	pickFaction(war)
	uplinking[player] = true
	-- what the conduit held when it tapped in: the way back reads the difference (NeuralNet.Returned)
	war.Tap = { At = lastTerminal[player], Credits = war.Credits, Deaths = war.RecruitDeaths, Kills = war.RecruitKills, Deployments = war.Deployments }
	Combat.Stun(char, W.UplinkSeconds + 1)
	Combat.GrantIFrames(char, W.UplinkSeconds + 2)
	Remotes.Uplink:FireClient(player, "Begin", W.UplinkSeconds, war.Faction)
	require(script.Parent.Quests).Progress(player, "deploy", "Front", 1)
	task.delay(W.UplinkSeconds, function()
		uplinking[player] = nil
		if not player.Parent then
			return
		end
		if W.PlaceId == 0 then
			Remotes.Uplink:FireClient(player, "NoPlace")
			Remotes.Announce:FireClient(player, "The Front isn't published yet (Config.War.PlaceId). Uplink aborted.", "Info")
			Combat.Stun(char, 0.1)
			return
		end
		local ok, err = pcall(function()
			local options = Instance.new("TeleportOptions")
			options:SetTeleportData({ Faction = war.Faction, From = "Conduit" })
			TeleportService:TeleportAsync(W.PlaceId, { player }, options)
		end)
		if not ok then
			warn("[NeuralNet] teleport failed:", err)
			Remotes.Uplink:FireClient(player, "Failed")
			Combat.Stun(char, 0.1)
		else
			pendingTeleport[player] = true -- TeleportInitFailed (Init) clears the screen if Roblox gives up later
		end
	end)
end

-- A teleport Roblox accepted can still fail on the way (full server, a dropped join): the player is still here,
-- behind the uplink screen. Give the screen back.
local function teleportFailed(player, result)
	if not pendingTeleport[player] then
		return
	end
	pendingTeleport[player] = nil
	warn("[NeuralNet] teleport did not start:", tostring(result))
	Remotes.Uplink:FireClient(player, "Failed")
end

local function buildTerminal(position, label)
	local model = Instance.new("Model")
	model.Name = "NeuralNetTerminal"
	local body = Instance.new("Part")
	body.Size, body.Anchored = Vector3.new(5, 7, 2.5), true
	body.Position = position + Vector3.new(0, 3.5, 0)
	body.Color, body.Material = Color3.fromRGB(18, 20, 30), Enum.Material.Metal
	body.Parent = model
	if ModelAssets.Spawn(Assets.Loot.Terminal, CFrame.new(position), "Shell", model) then
		body.Transparency = 1
	end
	Landmarks.Register("Terminal_" .. label, position + Vector3.new(0, 8, 0), "Neural Net", Color3.fromRGB(170, 90, 255))
	local screen = Instance.new("Part")
	screen.Size, screen.Anchored, screen.CanCollide = Vector3.new(4, 3, 0.3), true, false
	screen.Position = position + Vector3.new(0, 4.2, 1.3)
	screen.Material, screen.Color = Enum.Material.Neon, Color3.fromRGB(140, 60, 255)
	screen.Parent = model
	local light = Instance.new("PointLight")
	light.Color, light.Range, light.Brightness = screen.Color, 30, 2
	light.Parent = screen
	local gui = Instance.new("SurfaceGui")
	gui.Face = Enum.NormalId.Front
	gui.Parent = screen
	local text = Instance.new("TextLabel")
	text.Size, text.BackgroundTransparency, text.Text = UDim2.fromScale(1, 1), 1, "NEURAL NET\n" .. label
	text.TextColor3, text.Font, text.TextScaled = Color3.new(0, 0, 0), Enum.Font.Code, true
	text.Parent = gui

	local tap = Instance.new("ProximityPrompt")
	tap.ObjectText, tap.ActionText, tap.HoldDuration = "Neural Net", "Tap in", 1.5
	tap.MaxActivationDistance, tap.RequiresLineOfSight, tap.KeyboardKeyCode = 10, false, Enum.KeyCode.X
	tap.Parent = body
	terminals[label] = CFrame.lookAt(position + Vector3.new(0, 3, 7), position + Vector3.new(0, 3, 0))
	tap.Triggered:Connect(function(player)
		lastTerminal[player] = label
		uplink(player)
	end)

	local app = Instance.new("ProximityPrompt")
	app.ObjectText, app.ActionText, app.HoldDuration = "Neural Net", "Recruit app", 0.3
	app.MaxActivationDistance, app.RequiresLineOfSight, app.KeyboardKeyCode = 10, false, Enum.KeyCode.M
	app.UIOffset = Vector2.new(0, 60)
	app.Parent = body
	app.Triggered:Connect(function(player)
		local war = warOf(player)
		if war then
			pickFaction(war)
			push(player)
			Remotes.RecruitApp:FireClient(player, Recruit.Snapshot(war), true)
		end
	end)
	model.Parent = workspace
	return model
end

-- Back from the Front: in front of the terminal this conduit tapped in from (any terminal if that one is gone).
function NeuralNet.ReturnCFrame(player)
	local war = warOf(player)
	local at = war and war.Tap and war.Tap.At
	if at and terminals[at] then
		return terminals[at]
	end
	for _, cf in terminals do
		return cf
	end
	return nil
end

-- The link closes: what the recruits cost and earned since the tap-in, in the machine's words. Returns the line.
function NeuralNet.Returned(player)
	local war = warOf(player)
	local tap = war and war.Tap
	if not tap then
		return nil
	end
	war.Tap = nil
	local lost = (war.RecruitDeaths or 0) - (tap.Deaths or 0)
	local kills = (war.RecruitKills or 0) - (tap.Kills or 0)
	local gained = (war.Credits or 0) - (tap.Credits or 0)
	local line = ("> LINK CLOSED . . . RECRUITS LOST %d . . . KILLS %d . . . CREDIT %s%d"):format(lost, kills, if gained >= 0 then "+" else "-", math.abs(gained))
	Remotes.Announce:FireClient(player, line, "Emergence")
	return line
end

function NeuralNet.Init()
	TeleportService.TeleportInitFailed:Connect(teleportFailed)
	-- one terminal per district plaza, plus one by the test armory
	for _, district in City.Districts do
		buildTerminal(district.Center + Vector3.new(0, 2, 30), district.Name)
	end
	if Config.Dev.Enabled then
		buildTerminal(Vector3.new(-50, 2, 132), "THE PIT")
	end

	-- N opens the recruit app anywhere: it asks for the conduit's war record (the terminal's M prompt pushes it too)
	Net.On("RecruitAsk", { rate = 2, burst = 4 }, function(player)
		local war = warOf(player)
		if war then
			pickFaction(war)
			push(player)
		end
	end)
	Net.On("WarBuy", { rate = 4, burst = 6, args = { "string" } }, function(player, id)
		local war = warOf(player)
		if war then
			local ok, reason = Recruit.Buy(war, id)
			if not ok then
				Remotes.Announce:FireClient(player, "Shop: " .. reason, "Info")
			end
			push(player)
		end
	end)
	Net.On("WarRepair", { rate = 4, burst = 6, args = { "string" } }, function(player, id)
		local war = warOf(player)
		if war then
			local ok, reason = Recruit.Repair(war, id)
			if not ok then
				Remotes.Announce:FireClient(player, "Repair: " .. reason, "Info")
			end
			push(player)
		end
	end)
	Net.On("WarOrder", { rate = 4, burst = 6, args = { "table" } }, function(player, loadout)
		local war = warOf(player)
		if war then
			if not Recruit.Order(war, loadout) then
				Remotes.Announce:FireClient(player, "Order rejected: only locker items can be ordered.", "Info")
			end
			push(player)
		end
	end)
	Players.PlayerRemoving:Connect(function(player)
		uplinking[player] = nil
		lastTerminal[player] = nil
	end)
end

return NeuralNet
