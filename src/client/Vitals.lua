-- The quiet HUD (owner, 2026-12-11: "Only a thin health line stays on screen when nothing is happening. Everything
-- else comes and goes."). Bottom centre: one thin health line, always there. Stamina, posture and the flicker charge
-- are thinner lines that slide in above it, stacked in that order, while they move, and slide away Lines.Hold
-- seconds after they stop. No words or numbers on any of them. The R/Y/V skill slots sit above the lines inside a
-- group that shows in a fight or while a skill cools down and fades Skills.Hold seconds after. The quest line (top
-- right) and the level line show for Notes.Hold seconds when their text changes, then fade.
-- Main builds the hotbar plates into Vitals.Skills and calls Vitals.Fight() whenever its own body is in a blow.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Config"))
local Kit = require(script.Parent:WaitForChild("UI"))
local UI = Kit.Theme

local Vitals = {}
Vitals.Fill = {} -- name -> the fill frame (Main sizes them: UDim2.fromScale(share, 1))
Vitals.Line = {} -- name -> the line's group (CanvasGroup)
Vitals.Shown = {} -- name -> shown now (lines, "Skills", "Quest", "Level", "Gem")
Vitals.Skills = nil :: CanvasGroup? -- the R/Y/V plates' group (built in Init)
Vitals.Stack = {} :: { string } -- the lines shown above health, bottom up (tests read it)
Vitals.LevelSeen = false -- Main: the level line's first value is set quietly
local gemLit: number? -- the light on you when the gem last counted a change

local H = Config.Hud
local L = H.Lines
local ORDER = { "Stamina", "Posture", "Charge" } -- bottom up, above health
local COLORS = {
	Health = UI.Harm,
	Stamina = Color3.fromRGB(206, 212, 222),
	Posture = UI.Warn,
	Charge = UI.Accent,
}

local moved = {} -- name -> os.clock() of the last change
local seen = {} -- name -> the fill share Step last saw
local lastFight = -math.huge
local notes = {} -- name -> { label, stroke, at, text }
local gem -- the stealth light gem's frame (client/Stealth), faded like the rest

local function line(name, height, parent)
	local group = Kit.make("CanvasGroup", {
		Name = name .. "Line",
		Size = UDim2.fromOffset(L.Width, height),
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.5, 0, 1, -L.Bottom),
		BackgroundTransparency = 1,
		BorderSizePixel = 0,
		GroupTransparency = if name == "Health" then 0 else 1,
	}, parent)
	-- the track is barely there; the fill is the colour; a drop leaves a pale trail that catches up
	Kit.make(
		"Frame",
		{ Name = "Track", Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(0, 0, 0), BackgroundTransparency = L.Track, BorderSizePixel = 0 },
		group
	)
	local trail = Kit.make(
		"Frame",
		{ Name = "Trail", Size = UDim2.fromScale(1, 1), BackgroundColor3 = UI.Text, BackgroundTransparency = 0.55, BorderSizePixel = 0 },
		group
	)
	local fill = Kit.make("Frame", { Name = "Fill", Size = UDim2.fromScale(1, 1), BackgroundColor3 = COLORS[name], BorderSizePixel = 0 }, group)
	local shown, token = 1, 0
	fill:GetPropertyChangedSignal("Size"):Connect(function()
		local now = fill.Size.X.Scale
		token += 1
		local mine = token
		if now >= shown then
			trail.Size = UDim2.fromScale(now, 1)
		else
			task.delay(0.3, function()
				if mine == token then Kit.tween(trail, 0.35, { Size = UDim2.fromScale(now, 1) }) end
			end)
		end
		shown = now
	end)
	Vitals.Fill[name], Vitals.Line[name] = fill, group
	Vitals.Shown[name] = name == "Health"
	return fill
end

local function note(name, props)
	local lbl = Kit.label(props)
	lbl.Name = name
	lbl.TextTransparency = 1
	local stroke = Kit.make("UIStroke", { Color = Color3.new(0, 0, 0), Transparency = 1, Thickness = 1 }, lbl)
	notes[name] = { label = lbl, stroke = stroke, at = -math.huge, text = "" }
	Vitals.Shown[name] = false
	return lbl
end

-- Text for a note: shows it for Notes.Hold seconds when it differs from what was there. `quiet` sets it without
-- showing (the level line's first value after joining).
function Vitals.Note(name, text, quiet)
	local n = notes[name]
	if not n then return end
	text = text or ""
	if text == n.text then return end
	n.text = text
	if text ~= "" then
		n.label.Text = text
		if not quiet then n.at = os.clock() end
	else
		n.at = -math.huge
	end
end

-- Something hit me, I hit something, I guarded: the skill slots come up.
function Vitals.Fight(now) lastFight = now or os.clock() end
function Vitals.InFight(now, seconds) return (now or os.clock()) - lastFight < (seconds or 4) end

function Vitals.Gem(frame) gem = frame end

-- The death screen's middle line (owner, 2026-12-15: it showed "00:00 ALIVE"; the lift street's reboot sent 0).
-- The time alive (hours when there are any), level, kills, then the killer. No time when the server sent none.
function Vitals.DeathLine(summary)
	local parts = {}
	local lived = tonumber(summary.Survived)
	if lived and lived > 0 then
		lived = math.floor(lived)
		local h, m, s = lived // 3600, (lived // 60) % 60, lived % 60
		table.insert(parts, if h > 0 then ("%d:%02d:%02d ALIVE"):format(h, m, s) else ("%02d:%02d ALIVE"):format(m, s))
	end
	table.insert(parts, ("LV %d"):format(tonumber(summary.Level) or 1))
	table.insert(parts, ("%d KILLS"):format(tonumber(summary.Kills) or 0))
	local line = table.concat(parts, "     ")
	if summary.Killer then
		line ..= "\n\n" .. string.upper(tostring(summary.Killer))
	end
	return line
end

local function show(name, inst, on, prop)
	if Vitals.Shown[name] == on then return false end
	Vitals.Shown[name] = on
	Kit.tween(inst, if on then L.In else L.Out, { [prop] = if on then 0 else 1 })
	return true
end

-- Everything that comes and goes, decided at `now` (tests pass their own clock).
function Vitals.Step(now)
	now = now or os.clock()
	-- the lines: shown ones stack above health in ORDER; a hidden one sinks back down behind it as it fades
	local y = L.Bottom + L.Health + L.Gap
	Vitals.Stack = {}
	for _, name in ORDER do
		local group = Vitals.Line[name]
		local share = Vitals.Fill[name].Size.X.Scale
		if share ~= (seen[name] or 1) then moved[name] = now end
		seen[name] = share
		local on = now - (moved[name] or -math.huge) < L.Hold
		local target = UDim2.new(0.5, 0, 1, -(if on then y else L.Bottom + L.Health - L.Slide))
		if on then
			y += L.Thin + L.Gap
			table.insert(Vitals.Stack, name)
		end
		local changed = show(name, group, on, "GroupTransparency")
		if changed or (on and group.Position ~= target) then Kit.tween(group, if on then L.In else L.Out, { Position = target }) end
	end
	-- low health: the one line that stays reads brighter
	local health = Vitals.Fill.Health
	if health then
		local low = health.Size.X.Scale < (H.VitalsLow or 0.6)
		health.BackgroundColor3 = if low then UI.Harm:Lerp(Color3.new(1, 1, 1), 0.25) else UI.Harm
	end
	show("Skills", Vitals.Skills :: any, now - lastFight < H.Skills.Hold, "GroupTransparency")
	for name, n in notes do
		local on = n.text ~= "" and now - n.at < H.Notes.Hold
		if Vitals.Shown[name] ~= on then
			Vitals.Shown[name] = on
			local t = if on then L.In else H.Notes.Fade
			Kit.tween(n.label, t, { TextTransparency = if on then 0 else 1 })
			Kit.tween(n.stroke, t, { Transparency = if on then 0.45 else 1 })
		end
	end
	if gem then
		-- the light gem shows in a watched place while low, or for a moment after the light on you changes
		local char = Players.LocalPlayer.Character
		local low = char ~= nil and (char:GetAttribute("Crouched") == true or char:GetAttribute("Stance") == "Prone")
		local lit = gem:GetAttribute("Lit")
		if lit and (gemLit == nil or math.abs(lit - gemLit) > 0.08) then
			if gemLit ~= nil then moved.Gem = now end
			gemLit = lit
		end
		show("Gem", gem, low or now - (moved.Gem or -math.huge) < H.Gem.Hold, "GroupTransparency")
	end
end

function Vitals.Init(gui)
	local layer = Kit.make("Frame", { Name = "Vitals", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, BorderSizePixel = 0 }, gui)
	Vitals.Layer = layer
	line("Health", L.Health, layer)
	for _, name in ORDER do
		line(name, L.Thin, layer)
	end
	-- the skill slots' group: Main puts three 110-wide plates in it, 116 apart
	Vitals.Skills = Kit.make("CanvasGroup", {
		Name = "Skills",
		Size = UDim2.fromOffset(H.Skills.Width, 34),
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.5, 0, 1, -H.Skills.Bottom),
		BackgroundTransparency = 1,
		BorderSizePixel = 0,
		GroupTransparency = 1,
	}, layer)
	Vitals.Shown.Skills = false
	Vitals.Quest = note(
		"Quest",
		{
			Size = UDim2.fromOffset(360, 22),
			Position = UDim2.new(1, -380, 0, 20),
			TextXAlignment = Enum.TextXAlignment.Right,
			Text = "",
			TextSize = 13,
			Font = UI.Mono,
			TextColor3 = UI.Text,
			Parent = layer,
		}
	)
	Vitals.Level = note(
		"Level",
		{
			Size = UDim2.fromOffset(240, 18),
			AnchorPoint = Vector2.new(0.5, 1),
			Position = UDim2.new(0.5, 0, 1, -(H.Skills.Bottom + 40)),
			TextSize = 11,
			Font = UI.Mono,
			TextColor3 = UI.Dim,
			Text = "",
			Parent = layer,
		}
	)
	RunService.Heartbeat:Connect(function() Vitals.Step(os.clock()) end)
	return Vitals
end

return Vitals
