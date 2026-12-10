-- Gunners: sentries who fight with the gun in their hands once the alarm is up (the lift street, server/Street.lua;
-- docs/prompts/endeavor-street-mission.md step 5: "cover, bursts that get more accurate, flanks, reloads behind
-- cover"). Ideas only; nothing copied.
--
-- Gunners.Arm(model, opts) gives back the fight a guard's NPC loop hands the tick to (NPCs.Spawn opts.Fight, passed
-- through Stealth.SpawnGuard). Each tick with a target:
--   * reloading: stay on a spot the target cannot see, then the magazine is full again
--   * a spot: cover points (opts.Covers, Vector3 on the ground) near him from which a peeking eye has a line to the
--     target; a few gunners (Config.Street.Gunner.Flank) pick the spot that sits widest of the others (a flank).
--     A fresh spot every CoverEvery seconds, or when the line has been lost for LosLost.
--   * at the spot, with a line: bursts (Burst rounds, Interval apart, then a Pause). The spread starts wide and
--     closes the longer he has had you (Spread.Settle), and opens again while you run.
--   * at the spot, the line just lost (Suppress.Seconds): bursts into where you were last seen, wider and slower,
--     to keep your head down behind the car.
--   * hit: he ducks to a spot you cannot see for Flinch.Seconds, and his aim opens up again by Flinch.Reopen.
--   * a radio squelch (World "Radio") when he reloads, goes wide or is hit, at most every RadioEvery seconds.
-- A round is a raycast from the gun: "Bolt" for every client (tracer, flash, impact), Combat.Shot (lights go out,
-- the street hears it), and Combat.Damage on a body with a WoundKind "Bullet" at the point it struck. The struck
-- player's screen is told where it came from (World "Struck").
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage.Shared
local Config = require(Shared.Config)
local Remotes = require(Shared.Remotes)
local Weapons = require(Shared.Weapons)
local Combat = require(script.Parent.Combat)

local G = Config.Street.Gunner
local Gunners = {}

local claimed = {} -- cover point (Vector3) -> model holding it
local all = {} -- model -> state

local rayParams = RaycastParams.new()
rayParams.FilterType = Enum.RaycastFilterType.Exclude

local function ignoreList(model, extra)
	local list = { model }
	for m in all do
		if m ~= model then
			table.insert(list, m) -- his own side does not block his line (they fire past each other)
		end
	end
	if extra then table.insert(list, extra) end
	return list
end

local function lineClear(model, from, to, target)
	rayParams.FilterDescendantsInstances = ignoreList(model, target)
	return workspace:Raycast(from, to - from, rayParams) == nil
end

local function chest(target)
	local troot = target:FindFirstChild("HumanoidRootPart")
	if not troot then return nil end
	local low = target:GetAttribute("Crouched") == true
	return troot.Position + Vector3.new(0, if target:GetAttribute("Stance") == "Prone" then -1.6 elseif low then -0.2 else 0.6, 0)
end

local function release(model)
	for point, who in claimed do
		if who == model then claimed[point] = nil end
	end
end

local function rnd(range) return range[1] + math.random() * (range[2] - range[1]) end

-- The spot he should hold now: a line from it to the target (or, reloading, none), near him, free.
local function pickCover(g, target, wantHidden)
	local root = g.root
	local aim = chest(target)
	if not aim then return nil end
	-- where the rest of them are, to go wide of it on a flank
	local mates, n = Vector3.zero, 0
	for m, other in all do
		if m ~= g.model and other.cover then
			mates += other.cover
			n += 1
		end
	end
	local mean = if n > 0 then mates / n else nil
	local best, bestScore = nil, -math.huge
	for _, point in g.covers do
		local fromMe = (point - root.Position).Magnitude
		local toTarget = (point - aim) * Vector3.new(1, 0, 1)
		local free = claimed[point] == nil or claimed[point] == g.model
		if free and fromMe <= G.CoverRadius and toTarget.Magnitude >= 12 and toTarget.Magnitude <= g.gun.Range * 0.9 then
			local eye = point + Vector3.new(0, if wantHidden then G.Low else G.Peek, 0)
			local sees = lineClear(g.model, eye, aim, target)
			if sees ~= wantHidden then
				local score = -fromMe - math.abs(toTarget.Magnitude - 55) * 0.3
				if g.flanker and mean then
					local a = (mean - aim) * Vector3.new(1, 0, 1)
					if a.Magnitude > 1 and toTarget.Magnitude > 1 then
						score += (1 - a.Unit:Dot(toTarget.Unit)) * 60 -- widest of the others
					end
				end
				if score > bestScore then
					best, bestScore = point, score
				end
			end
		end
	end
	return best
end

local function radio(g, now)
	if now - (g.radioAt or -math.huge) < G.RadioEvery then return end
	g.radioAt = now
	Remotes.World:FireAllClients("Radio", g.model)
end

local function face(g, position)
	local flat = Vector3.new(position.X, g.root.Position.Y, position.Z)
	if (flat - g.root.Position).Magnitude > 0.5 then g.model:PivotTo(CFrame.lookAt(g.root.Position, flat)) end
end

-- One round from the gun toward `aim` with `spread` degrees of scatter. Returns the instance it struck.
function Gunners.Fire(model, aim, spread, gunName)
	local g = all[model]
	local gun = (g and g.gun) or G.Guns[gunName or "Carbine"]
	local root = model:FindFirstChild("HumanoidRootPart")
	if not (root and gun) then return nil end
	local origin = root.Position + Vector3.new(0, 1.5, 0) + root.CFrame.LookVector * 1.2
	local dir = aim - origin
	if dir.Magnitude < 0.1 then return nil end
	local r = math.rad(spread or 0)
	dir = (CFrame.lookAt(Vector3.zero, dir.Unit) * CFrame.Angles((math.random() * 2 - 1) * r, (math.random() * 2 - 1) * r, 0)).LookVector
	rayParams.FilterDescendantsInstances = ignoreList(model)
	local result = workspace:Raycast(origin, dir * gun.Range, rayParams)
	local hitAt = if result then result.Position else origin + dir * gun.Range
	Remotes.CombatEvent:FireAllClients("Bolt", model, hitAt, gun.Noise)
	local weapon = Weapons.Defs[(g and g.weaponId) or gunName or "Carbine"]
	Combat.Shot:Fire(model, result and result.Instance, hitAt, weapon)
	local victim = result and result.Instance:FindFirstAncestorOfClass("Model")
	while victim and not victim:FindFirstChildOfClass("Humanoid") and victim.Parent and victim.Parent:IsA("Model") do
		victim = victim.Parent
	end
	local hum = victim and victim:FindFirstChildOfClass("Humanoid")
	if hum and hum.Health > 0 and not all[victim] then
		local player = Players:GetPlayerFromCharacter(victim)
		local damage = gun.Damage
		local head = victim:FindFirstChild("Head")
		if head and result.Instance == head then
			damage *= G.HeadMult
		end
		Combat.Damage(model, victim, damage, {
			Type = "Physical",
			Knockback = 3,
			Stun = 0.12,
			Posture = 4,
			WoundKind = "Bullet",
			HitAt = hitAt,
			ContactPoint = hitAt,
			ContactDir = dir,
		})
		if player then Remotes.World:FireClient(player, "Struck", origin) end
	end
	return result and result.Instance
end

-- The fight function for NPCs.Spawn (opts.Fight). opts: Gun ("Carbine" | "DutyPistol"), Covers ({ Vector3 }),
-- Flank (bool), Guard (Stealth's state table: root, hum).
function Gunners.Arm(model, opts)
	local root = model:WaitForChild("HumanoidRootPart")
	local hum = model:FindFirstChildOfClass("Humanoid")
	local gunName = opts.Gun or "Carbine"
	local g = {
		model = model,
		root = root,
		hum = hum,
		gun = G.Guns[gunName],
		weaponId = gunName,
		covers = opts.Covers or {},
		flanker = opts.Flank == true,
		mag = G.Guns[gunName].Mag,
		reloadUntil = 0,
		cover = nil,
		coverUntil = 0,
		burst = 0,
		nextShot = 0,
		engagedAt = nil,
		lostAt = nil,
		target = nil,
		seenAim = nil, -- where the target was when last seen, and when
		seenAt = nil,
		flinchUntil = 0,
		hit = false,
		health = hum.Health,
	}
	all[model] = g
	model:SetAttribute("Gunner", gunName)
	model.Destroying:Connect(function()
		release(model)
		all[model] = nil
	end)
	hum.Died:Connect(function()
		release(model)
		all[model] = nil
	end)
	hum.HealthChanged:Connect(function(health)
		-- only a wound taken in a fight (his health is set when he is made, and topped up after the hour)
		if g.target and health < g.health - 0.5 and health > 0 then g.hit = true end
		g.health = health
	end)

	return function(target, _dist, now)
		if not all[model] or hum.Health <= 0 then return false end
		local aim = chest(target)
		if not aim then return false end
		if target ~= g.target then
			g.target, g.engagedAt, g.cover, g.coverUntil = target, now, nil, 0
			g.seenAim, g.seenAt = nil, nil
			release(model)
		end
		local eye = root.Position + Vector3.new(0, 1.5, 0)
		local sees = lineClear(model, eye, aim, target)
		if sees then
			g.seenAim, g.seenAt = aim, now
		end
		-- hit: duck out of the line for a moment
		if g.hit then
			g.hit = false
			if g.reloadUntil <= 0 then
				g.flinchUntil = now + G.Flinch.Seconds
				release(model)
				g.cover = pickCover(g, target, true)
				if g.cover then claimed[g.cover] = model end
				g.coverUntil = 0
				local held = now - (g.engagedAt or now)
				g.engagedAt = (g.engagedAt or now) + held * G.Flinch.Reopen
				g.burst = 0
				radio(g, now)
			end
		end
		if now < g.flinchUntil then
			if g.cover and (g.cover - root.Position).Magnitude > 2.5 then
				hum:MoveTo(g.cover)
			else
				hum:MoveTo(root.Position)
			end
			return true
		end
		-- reloading: from where he cannot be seen
		if g.reloadUntil > 0 then
			if now >= g.reloadUntil then
				g.reloadUntil, g.mag = 0, g.gun.Mag
				model:SetAttribute("Reloading", nil)
			elseif g.cover and (g.cover - root.Position).Magnitude > 2.5 then
				hum:MoveTo(g.cover)
			else
				face(g, aim)
			end
			return true
		end
		if g.mag <= 0 then
			g.reloadUntil = now + g.gun.Reload
			model:SetAttribute("Reloading", true)
			radio(g, now)
			release(model)
			g.cover = pickCover(g, target, true)
			if g.cover then
				claimed[g.cover] = model
				hum:MoveTo(g.cover)
			end
			return true
		end
		-- a spot to fight from
		if not sees then
			g.lostAt = g.lostAt or now
		else
			g.lostAt = nil
		end
		if not g.cover or now >= g.coverUntil or (g.lostAt and now - g.lostAt > G.LosLost) then
			release(model)
			g.cover = pickCover(g, target, false)
			g.coverUntil = now + rnd(G.CoverEvery)
			g.lostAt = nil
			if g.cover then
				claimed[g.cover] = model
				if g.flanker then radio(g, now) end
			end
		end
		local moving = false
		if g.cover and (g.cover - root.Position).Magnitude > 2.5 then
			hum:MoveTo(g.cover)
			moving = true
		elseif not g.cover and not sees then
			hum:MoveTo(aim) -- nowhere with a line: close in
			moving = true
		else
			hum:MoveTo(root.Position)
		end
		-- shoot: standing at his spot (or on the move now and then, rarely)
		if sees and now >= g.nextShot and (not moving or math.random() < 0.15) then
			face(g, aim)
			local S = G.Spread
			local held = now - (g.engagedAt or now)
			local spread = S.Min + (S.Start - S.Min) * math.exp(-held / S.Settle)
			local thum = target:FindFirstChildOfClass("Humanoid")
			if thum and thum.MoveDirection.Magnitude > 0.5 then
				spread += S.Moving
			end
			local point = aim
			if math.random() < G.HeadChance then
				local head = target:FindFirstChild("Head")
				point = if head then head.Position else aim
			end
			Gunners.Fire(model, point, spread)
			g.mag -= 1
			if g.burst <= 0 then g.burst = math.floor(rnd(g.gun.Burst) + 0.5) end
			g.burst -= 1
			g.nextShot = now + (if g.burst > 0 then g.gun.Interval else rnd(g.gun.Pause))
		elseif not sees and not moving and g.seenAt and now - g.seenAt <= G.Suppress.Seconds and now >= g.nextShot and g.seenAim then
			-- the line is gone, he is at his spot: keep the head behind that car down
			face(g, g.seenAim)
			local S = G.Spread
			Gunners.Fire(model, g.seenAim, S.Min + G.Suppress.Extra)
			g.mag -= 1
			if g.burst <= 0 then g.burst = math.floor(rnd(g.gun.Burst) + 0.5) end
			g.burst -= 1
			g.nextShot = now + (if g.burst > 0 then g.gun.Interval * 1.4 else rnd(G.Suppress.Pause))
		end
		return true
	end
end

function Gunners.State(model) return all[model] end

return Gunners
