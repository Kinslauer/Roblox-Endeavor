-- One character per player, persisted with ProfileStore (session-locked, auto-saved).
-- Permadeath = the profile's data is reset in place; the account keeps nothing but a new character.
--
-- Saves (2026-11-24): ProfileStore replaced ProfileService on the SAME DataStore ("ConduitCharacter_v2"). ProfileStore
-- reads and writes the ProfileService layout ({ Data, MetaData, GlobalUpdates }), so every old save loads as it is and
-- a server still running the old code shares the session lock with a new one. Never rename the store: that needs
-- Andy's yes (CLAUDE.md Approvals), because it would start every player from nothing.
-- Anti-dupe: one server owns a profile at a time (the session lock; a second server asks the first to save and let go,
-- through MessagingService, within seconds). Moves of value between two profiles (a stripped vault, an exchange sale)
-- and a permadeath wipe are saved at once with PlayerData.Save, so a crash cannot keep both halves or undo a death.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local ProfileStore = require(script.Parent.ProfileStore)

-- NOTE: Profile:Reconcile() re-adds any missing key from this template, so anything a
-- player can legitimately remove (inventory items, armor slots, skill slots) must NOT have
-- defaults here. Starting gear is granted once by newCharacter() instead.
local TEMPLATE = {
	Created = false,
	Stats = {},
	FreePoints = Config.Stats.StartingPoints,
	Level = 1,
	Xp = 0,
	Kills = 0,
	BornAt = 0,
	Awakened = false,
	TutorialDone = false,
	Equipped = "Fists",
	Armor = {}, -- [slot] = itemId
	Cyber = {}, -- [slot] = itemId
	SkillSlots = {}, -- ["1"] = skillId (string keys so the table stays a dictionary)
	Inventory = {}, -- [itemId] = count: a cache recomputed from Grid (every system reads this)
	Grid = { Items = {} }, -- the real thing: { Id, X, Y, Rot, Count } placed in the pack's grid
	Pack = "", -- worn pack item id ("" = pockets only)
	Condition = {}, -- [itemId] = 0-100 for the stack you own (weapons, armor, cybers); missing = 100
	Upgrades = {}, -- [itemId] = 0-3
	-- The hideout is the conduit's claim on the city: it outlives the character (a crew keeps it),
	-- but a raid can strip it. Plot 0 = none.
	Hideout = { Plot = 0, Tier = 1, Modules = {}, Vault = {}, VaultGrid = { Items = {} }, VaultCondition = {}, VaultUpgrades = {}, Members = {}, Name = "" },
	-- What the crew knows of the world north of the wall: the route's checkpoints reached, the sites
	-- found, whether the Reach was ever seen. Survives permadeath (the hideout remembers the way).
	Frontier = { Route = 0, Found = {}, Reached = false },
	-- The hideout computer's knowledge: contacts met, contracts held, fragments read. Once the consciousness
	-- stack is uploaded through the computer (Uploaded), permadeath is a reboot: this survives. Before that it
	-- dies with the body.
	Knowledge = { Uploaded = false, Contacts = {}, Contracts = {}, Completed = 0, Fragments = {} },
	-- The arrival (server/Tutorial.lua): the train is ridden once per account, not once per life.
	Intro = { Done = false, Kit = false, Intel = false },
	-- The war world (a separate place, same universe) reads and writes this part of the profile.
	-- A conduit is not reset by the recruit dying; the recruit's gear is.
	War = {
		Faction = "", -- "Union" | "Pact", chosen on first deployment
		Credits = 0, -- faction money; income scales with the faction's share of the scales
		Locker = {}, -- [itemId] = { count = n, condition = 0-100 } gear owned for recruits
		Loadout = {}, -- the next recruit's order: { Primary, Sidearm, Armor, Cyber, Attachments = {} }
		Deployments = 0,
		RecruitKills = 0,
		RecruitDeaths = 0,
	},
}
for _, name in Config.Stats.Names do
	TEMPLATE.Stats[name] = 0
end

local STORE_NAME = "ConduitCharacter_v2" -- the same DataStore ProfileService wrote: do not change (see the top)
local store = ProfileStore.New(STORE_NAME, TEMPLATE)
local profiles = {}

if ProfileStore.OnError then
	ProfileStore.OnError:Connect(
		function(message, storeName, key) warn(("[PlayerData] save error (%s %s): %s"):format(tostring(storeName), tostring(key), tostring(message))) end
	)
	ProfileStore.OnCriticalToggle:Connect(function(critical) warn("[PlayerData] DataStore critical state:", critical) end)
end

local PlayerData = {}

local function deepCopy(value)
	if type(value) ~= "table" then return value end
	local copy = {}
	for k, v in value do
		copy[k] = deepCopy(v)
	end
	return copy
end

local function newCharacter(data)
	data.Created = true
	data.BornAt = os.time()
	data.Inventory = { PipeClub = 1, Scrap = 3, Ration = 1 }
	data.Equipped = "PipeClub"
end

-- Permadeath wipes the conduit; the war-world account (faction, credits, locker) survives it,
-- because a recruit is a thing the conduit owns, not the conduit itself.
local function wipe(data)
	local war, hideout, frontier, knowledge, intro = data.War, data.Hideout, data.Frontier, data.Knowledge, data.Intro
	local settings = data.Settings -- the player's own key choices (server/Flashlight), not the body's
	for key in data do
		data[key] = nil
	end
	for key, value in TEMPLATE do
		data[key] = deepCopy(value)
	end
	data.War = war or deepCopy(TEMPLATE.War)
	data.Hideout = hideout or deepCopy(TEMPLATE.Hideout)
	data.Frontier = frontier or deepCopy(TEMPLATE.Frontier)
	data.Intro = intro or deepCopy(TEMPLATE.Intro)
	data.Settings = settings
	-- the stack: what was uploaded survives the reboot; a conduit who never uploaded starts from nothing
	data.Knowledge = if knowledge and knowledge.Uploaded then knowledge else deepCopy(TEMPLATE.Knowledge)
	newCharacter(data)
end

-- Yields. Returns the profile data table, or nil if the player was kicked / left.
function PlayerData.Load(player)
	-- Waits for another server (the other place after a teleport, or a server that has not noticed the player left)
	-- to save and let go; gives up when the player leaves while waiting.
	local profile = store:StartSessionAsync("Char_" .. player.UserId, {
		Cancel = function() return player.Parent ~= Players end,
	})
	if not profile then
		if player.Parent == Players then player:Kick("Could not load your character. Please rejoin.") end
		return nil
	end
	profile:AddUserId(player.UserId) -- GDPR: ties the save to the account so a removal request can find it
	profile:Reconcile()
	-- saves from before the full body: Optic -> Eyes, Arm -> RightArm (shared/Cybernetics.Renamed)
	do
		local Cybernetics = require(ReplicatedStorage.Shared.Cybernetics)
		for old, new in Cybernetics.Renamed do
			if profile.Data.Cyber[old] ~= nil then
				profile.Data.Cyber[new] = profile.Data.Cyber[new] or profile.Data.Cyber[old]
				profile.Data.Cyber[old] = nil
			end
		end
	end
	-- saves from before calibres (2026-11-12): the Whisper's "Subsonic" rounds are .22 now. Counts and grid stacks
	-- alike, wherever they are kept (pack, vault).
	do
		local RENAMED = { Subsonic = "Round22" }
		local function walk(t, depth)
			if depth > 6 then return end
			for old, new in RENAMED do
				if type(t[old]) == "number" then
					t[new] = (type(t[new]) == "number" and t[new] or 0) + t[old]
					t[old] = nil
				end
				if t.Id == old then t.Id = new end
			end
			for _, v in t do
				if type(v) == "table" then walk(v, depth + 1) end
			end
		end
		walk(profile.Data, 0)
	end
	profile.OnSessionEnd:Connect(function()
		-- Release() takes the player off the list first, so only a session ended from elsewhere (another server took
		-- the profile) gets here with the player still listed: then this server must not touch the data any more.
		if profiles[player] == profile then
			profiles[player] = nil
			if player.Parent == Players then player:Kick("Your character was loaded in another session.") end
		end
	end)
	if not player:IsDescendantOf(Players) then
		profile:EndSession()
		return nil
	end
	profiles[player] = profile
	if not profile.Data.Created then newCharacter(profile.Data) end
	return profile.Data
end

function PlayerData.Get(player)
	local profile = profiles[player]
	return profile and profile.Data
end

-- Writes the player's profile now instead of at the next auto-save (does not yield). For anything that moves value
-- between profiles or must not be undone by a crash. Takes one player or a list.
function PlayerData.Save(players)
	for _, player in (if typeof(players) == "Instance" then { players } else players) do
		local profile = profiles[player]
		if profile and profile:IsActive() then profile:Save() end
	end
end

-- Permadeath: same table, fresh character, saved at once (a crash must not bring the dead character back).
function PlayerData.Reset(player)
	local profile = profiles[player]
	if profile then
		wipe(profile.Data)
		if profile:IsActive() then profile:Save() end
		return profile.Data
	end
	return nil
end

function PlayerData.Release(player)
	local profile = profiles[player]
	profiles[player] = nil
	if profile then
		profile:EndSession() -- the last save, then the lock is let go
	end
end

return PlayerData
