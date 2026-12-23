-- The loop, said in one machine line (owner, 2026-12-23: "No clear loop to play"). A conduit's next step is read
-- from what it has, never stored: sign for a bay, log in, take freight work, do it, carry the pay home. The line
-- goes to the client's quiet goal note (Remotes.QuestChanged with no count) only when it changes. A conduit
-- with no computer in its bay falls back to the old random task (server/Quests).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Remotes = require(ReplicatedStorage.Shared.Remotes)
local PlayerData = require(script.Parent.Common.PlayerData)

local Path = {}
local last = setmetatable({}, { __mode = "k" }) -- player -> the line it was last sent

local function lazy(name)
	return require(script.Parent[name])
end

-- The step this conduit is on and its line; nil when the loop has nothing to say (the station, no computer).
function Path.Step(player)
	local data = PlayerData.Get(player)
	if not data or lazy("Tutorial").Active(player) then
		return nil
	end
	local h = data.Hideout
	local site = lazy("Hideouts").SiteOf(player)
	if not (h and h.Plot ~= 0 and site) then
		if lazy("Inventory").Count(player, "Manifest") > 0 then
			return "Sign", "> LINE 9 . MANIFEST . UNSIGNED"
		end
		return nil
	end
	if not (h.Modules and h.Modules.Computer) then
		return nil
	end
	local bay = ("BAY %02d"):format(site.Index)
	local k = data.Knowledge
	if not (k and k.Uploaded) then
		return "Login", ("> %s . TERMINAL . NO STACK"):format(bay)
	end
	local board = lazy("Terminal").Board()
	local held
	for id, state in k.Contracts or {} do
		local def = board[id]
		if def and (not held or id < held.Id) then
			held = { Id = id, Def = def, Done = state.Done or 0 }
		end
	end
	if held then
		return "Work", ("> %s . %d/%d"):format(held.Def.Line or string.upper(held.Def.Title), held.Done, held.Def.Need)
	end
	local carried = data.Carried
	if carried and (carried.Credits or 0) > 0 then
		return "Home", ("> PAY HELD . %d CR . %s"):format(carried.Credits, bay)
	end
	local open = 0
	for _, def in board do
		if def.Kind == "Freight" then
			open += 1
		end
	end
	if open == 0 then
		return nil
	end
	return "Board", ("> %s . FREIGHT . %d OPEN"):format(bay, open)
end

-- Sends the line if it changed (force: always, for a new body's screen). Returns true when the loop has a line.
function Path.Push(player, force)
	local ok, step, line = pcall(Path.Step, player)
	if not ok then
		warn("[Path]", step)
		return false
	end
	if not step then
		if last[player] then
			last[player] = nil
			lazy("Quests").Push(player) -- back to the random task's line
		end
		return false
	end
	if force or last[player] ~= line then
		last[player] = line
		Remotes.QuestChanged:FireClient(player, line)
	end
	return true
end

function Path.Init()
	task.spawn(function()
		while true do
			task.wait(1)
			for _, player in Players:GetPlayers() do
				Path.Push(player)
			end
		end
	end)
end

return Path
