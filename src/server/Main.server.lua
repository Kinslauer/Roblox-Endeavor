-- Endeavor (the conduit city): entry point. Everything runs inside one guard so a startup
-- failure is a single loud line in Output instead of a silent sky.
local Server = script.Parent

local ok, err = pcall(function()
	local Arena = require(Server.Arena)
	local City = require(Server.City)
	local Raids = require(Server.Raids)
	local Destruction = require(Server.Destruction)
	local Gore = require(Server.Gore)
	local NeuralNet = require(Server.NeuralNet)
	local Hideouts = require(Server.Hideouts)
	local Gear = require(Server.Gear)
	local Net = require(Server.Common.Net)
	local WorldPhase = require(Server.WorldPhase)
	local Stats = require(Server.Stats)
	local Inventory = require(Server.Inventory)
	local Quests = require(Server.Quests)
	local Combat = require(Server.Combat)
	local SkillRunner = require(Server.SkillRunner)
	local Events = require(Server.Events)
	local Tutorial = require(Server.Tutorial)
	local Lifecycle = require(Server.Lifecycle)
	local Landmarks = require(Server.Landmarks)
	local Population = require(Server.Population)
	local DevTools = require(Server.DevTools)
	local IconLibrary = require(Server.IconLibrary)
	local Autonet = require(Server.Autonet)
	local Frontier = require(Server.Frontier)
	local Terminal = require(Server.Terminal)
	local Contacts = require(Server.Contacts)
	local CluesServer = require(Server.CluesServer)
	local Cycle = require(Server.Cycle)
	local ImplantLibrary = require(Server.ImplantLibrary)

	workspace.Gravity = require(game:GetService("ReplicatedStorage").Shared.Config).Movement.Gravity -- the template's weight (client/Movement.lua)
	-- before anything spawns models, the player's body included: Assets.Dress puts the library surfaces on them
	-- (the body was built first until 2026-12-10, so the player wore plain Roblox materials, not its textures)
	require(Server.Common.SurfaceLibrary).Init()
	-- the Conduit body: players spawn as it (before anyone loads a character)
	local bodyOk, bodyErr = pcall(require(Server.Body).Init)
	if not bodyOk then
		warn("[Body] failed:", bodyErr)
	end
	Gore.Init()
	Destruction.Init() -- before City, which places props and breach points
	City.Init()
	-- Must run before WorldPhase.Init so its CitySpawn pads are found. A bug in the test arena
	-- must never stop the game from starting, so it is isolated.
	local arenaOk, arenaErr = pcall(Arena.Init)
	if not arenaOk then
		warn("[Arena] failed to build:", arenaErr)
	end
	WorldPhase.Init()
	Net.Init()
	Gear.Init()
	Stats.Init()
	Inventory.Init()
	require(Server.Loot).Init()
	Quests.Init()
	Combat.Init()
	SkillRunner.Init()
	Events.Init()
	require(Server.Stealth).Init()
	Tutorial.Init()
	Raids.Init()
	NeuralNet.Init()
	Hideouts.Init()
	Lifecycle.Init()
	Landmarks.Init()
	-- the open ground filled: ruins, wrecks, raider camps (after everything that stands in the core, before the packs
	-- settle: a district's first pack takes its camp). Isolated: dressing must never stop the city.
	local lotsOk, lotsErr = pcall(require(Server.Lots).Init)
	if not lotsOk then
		warn("[Lots] failed:", lotsErr)
	end
	do -- Line 9 way posts at the street corners (after the lots, so they stand on what is still open ground)
		local okSigns, errSigns = pcall(require(Server.Waysigns).Init)
		if not okSigns then
			warn("[Waysigns] failed:", errSigns)
		end
	end
	task.spawn(function() -- soot, rust, damp and moss on the city (in the background: it must never hold the start)
		local okGrime, errGrime = pcall(require(Server.Grime).Init)
		if not okGrime then
			warn("[Grime] failed:", errGrime)
		end
	end)
	Population.Init()
	-- the way down: the Sumps shaft and the barrens hall (isolated: the underground must not stop the city)
	local barrensOk, barrensErr = pcall(require(Server.Barrens).Init)
	if not barrensOk then
		warn("[Barrens] failed to build:", barrensErr)
	end
	-- the lift street (docs/prompts/endeavor-street-mission.md): its own level, isolated the same way
	local streetOk, streetErr = pcall(require(Server.Street).Init)
	if not streetOk then
		warn("[Street] failed to build:", streetErr)
	end
	-- the world north of the wall: terrain, the route, the Reach and the ring sites. Isolated like
	-- the arena: a bad voxel write must not keep the city from starting.
	local frontierOk, frontierErr = pcall(Frontier.Init)
	if not frontierOk then
		warn("[Frontier] failed to build:", frontierErr)
	end
	Terminal.Init()
	Terminal.BuildBoard() -- from the frontier layout
	do -- the loop's goal line (server/Path): on its own, so a fault in it cannot stop the start
		local okPath, errPath = pcall(function()
			require(Server.Path).Init()
		end)
		if not okPath then
			warn("[Path] init failed:", errPath)
		end
	end
	local contactsOk, contactsErr = pcall(Contacts.Init)
	if not contactsOk then
		warn("[Contacts] failed:", contactsErr)
	end
	CluesServer.Init()
	Cycle.Init()
	DevTools.Init()
	IconLibrary.Init()
	-- the jointed hands every body wears on this place's clients (client/Hands.lua): the Front's pieces, loaded in
	-- the background so the start does not wait for them
	task.spawn(function()
		local Assets = require(game:GetService("ReplicatedStorage").Shared.Assets)
		local ok, hands = pcall(require(Server.Common.ModelAssets).Template, Assets.FrontBodies.Hands)
		if not (ok and hands) then
			warn("[Hands] the jointed hands did not load; bodies keep their own")
			return
		end
		local folder = Instance.new("Folder")
		folder.Name = "ViewHands"
		for _, p in hands:GetDescendants() do
			if p:IsA("MeshPart") then
				local c = p:Clone()
				c.Anchored, c.CanCollide, c.CanTouch = true, false, false
				c.Parent = folder
			end
		end
		Assets.Dress(folder)
		folder.Parent = game:GetService("ReplicatedStorage")
	end)
	require(Server.IntroKit).Init()
	Autonet.Init()
	ImplantLibrary.Init()
	require(Server.Kit).Init() -- two weapons, the rig and belt, quick dressings
	require(Server.Knock).Init() -- knocked down, not dead
	-- builds (round 5): chips, actives, the stack slot, practice, carried earnings, the Rootwork basin
	local buildsOk, buildsErr = pcall(require(Server.Builds).Init)
	if not buildsOk then
		warn("[Builds] failed:", buildsErr)
	end
	-- world and money (round 6): parties, keys and locked rooms, party runs below the Sumps, the bay economy
	for _, name in { "Sky", "Party", "Keys", "Runs", "Economy", "Arms", "Thralls", "Companions", "Proxy" } do
		local okW, errW = pcall(function()
			require(Server[name]).Init()
		end)
		if not okW then
			warn("[" .. name .. "] failed:", errW)
		end
	end
	-- wounds on every player body (isolated: a fault here must not stop the city)
	-- the flashlight on the chest or the gun's rail (isolated like the rest of the late systems)
	local lightOk, lightErr = pcall(require(Server.Flashlight).Init)
	if not lightOk then
		warn("[Flashlight] failed:", lightErr)
	end
	local medOk, medErr = pcall(require(Server.Medicine).Init)
	if not medOk then
		warn("[Medicine] failed:", medErr)
	end
	-- limbs that break and come off (after Medicine: it wraps the wounds' events)
	local limbOk, limbErr = pcall(function()
		local Dismember = require(Server.Dismember)
		Dismember.Init()
		require(Server.Combat).LimbHit = Dismember.Hit
	end)
	if not limbOk then
		warn("[Dismember] failed:", limbErr)
	end
end)
if not ok then
	warn(("=============================\nENDEAVOR STARTUP FAILED: %s\n============================="):format(tostring(err)))
end
