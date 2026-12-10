-- Sound effects, synthesized by tools/sounds/synth.py and uploaded as Audio assets (ids are the
-- creator's own uploads, so they only play inside this experience). Sounds.Play(name, at, opts)
-- is the one client-side entry point: `at` is a BasePart (the sound follows it) or a Vector3.
local Sounds = {}

Sounds.Ids = {
	SwingLight = 82793406791053,
	SwingHeavy = 104887032501831,
	HitFlesh = 98460656959601,
	HitClang = 76343375577671,
	BlockThud = 74944156125100,
	GuardBreak = 99481053920716,
	BlackFlash = 130240353924169,
	FlickerTick = 82676627232898,
	Catch = 99877140397113,
	Devour = 127978669996985,
	BreakWood = 139279934336139,
	BreakMetal = 90931696296918,
	BreakGlass = 114576758412795,
	Explosion = 76066004503438,
	Collapse = 75705535584130,
	ShotRifle = 115269046285915,
	ShotPistol = 111241814570194,
	ShotMg = 76577017634785,
	ShotDistant = 85850996684972,
	DryClick = 98510338111928,
	Rack = 95321194320562,
	ImpactDirt = 87807811707604,
	ImpactFlesh = 118429901746744,
	Dig = 88314587694249,
	BarkBruteAlert = 134730735902817,
	BarkBruteAttack = 92154416120798,
	BarkBruteDeath = 70735786727490,
	BarkRaiderAlert = 122999547340125,
	BarkRaiderAttack = 138580720276962,
	BarkRaiderDeath = 76910294428436,
	BarkShockerAlert = 74171648662033,
	BarkShockerAttack = 81283778150386,
	BarkShockerDeath = 105694337815108,
	BarkWardenAlert = 88221723988525,
	BarkWardenAttack = 93798106234175,
	BarkWardenDeath = 140388798599411,
	AmbCity = 75239004859369,
	AmbWind = 78591666343512,
	AmbFront = 102348000683973,
	ArtilleryWhistle = 121714797919348,
	-- the Front's first link (tools/sounds/synth_intro.py): stasis tank, chute, simulation
	TankGasp = 78117829368290,
	Heartbeat = 128580928098668,
	SyncRise = 120557665494587,
	SyncSettle = 77583170549197,
	TankDrain = 85675099613236,
	Unlatch = 98230563155733,
	ChuteDrop = 112576648044429,
	SimLink = 76104342995531,
	SimClear = 121021663980350,
	SimBreak = 106391119448085,
	SimBreakSoft = 138898839681875,
	Mantle = 119697430319826,
	-- the arrival and stealth (tools/sounds/station.py)
	TrainLoop = 96784170333785,
	TrainBrake = 135660155432337,
	CloakWhoosh = 115565519675894,
	Takedown = 106720746823569,
	Sparks = 128265196389380,
	Whistle = 105846441055127,
	ShotQuiet = 70881608271855,
	-- the gun in the hand (tools/sounds/gunfeel.py; client/GunFeel.lua)
	BrassTink = 136349132125049,
	MagOut = 112040217370332,
	MagIn = 128718996346743,
	SlideBack = 137939227861369,
	SlideHome = 80633487520252,
	ActionCycle = 119088797314767,
	MagDrop = 78583750656351,
	ShotTail = 109974518335465,
	-- the lift street (tools/sounds/street.py): a round's impact per surface, near misses, radios, the low-light eye
	ImpactConcrete = 94754745294472,
	ImpactMetal = 119418522132847,
	ImpactWood = 71591406522790,
	ImpactWater = 120270873096946,
	BulletCrack = 139323087330309,
	RadioSquelch = 75037539897664,
	OpticOn = 137213183713964,
	OpticOff = 95931614912966,
	-- a suppressed rifle in layers (tools/sounds/suppressed.py): the can's cough, the action, the street's answer
	ShotSuppressed = 112699805341574,
	ShotMechanism = 81140439950384,
	ShotSuppressedTail = 110090956283278,
	BulletWhiz = 99851885719619, -- a subsonic round going past: no crack
}

-- Per-sound defaults: Volume, Range (RollOffMaxDistance), Pitch jitter
Sounds.Defaults = {
	SwingLight = { Volume = 0.5, Range = 40, Jitter = 0.15 },
	SwingHeavy = { Volume = 0.7, Range = 50, Jitter = 0.1 },
	HitFlesh = { Volume = 0.8, Range = 60, Jitter = 0.15 },
	HitClang = { Volume = 0.9, Range = 80, Jitter = 0.1 },
	BlockThud = { Volume = 0.7, Range = 50, Jitter = 0.1 },
	GuardBreak = { Volume = 1, Range = 80 },
	BlackFlash = { Volume = 1, Range = 160 },
	FlickerTick = { Volume = 0.4, Range = 20, Jitter = 0.05 },
	Catch = { Volume = 0.8, Range = 50 },
	Devour = { Volume = 0.9, Range = 60 },
	BreakWood = { Volume = 0.8, Range = 90, Jitter = 0.1 },
	BreakMetal = { Volume = 0.8, Range = 110, Jitter = 0.1 },
	BreakGlass = { Volume = 0.7, Range = 90, Jitter = 0.1 },
	Explosion = { Volume = 1, Range = 300 },
	Collapse = { Volume = 1, Range = 250 },
	ShotRifle = { Volume = 1, Range = 400, Jitter = 0.05 },
	ShotPistol = { Volume = 0.9, Range = 250, Jitter = 0.05 },
	ShotMg = { Volume = 1, Range = 450, Jitter = 0.04 },
	ShotDistant = { Volume = 0.6, Range = 1200 },
	DryClick = { Volume = 0.6, Range = 15 },
	Rack = { Volume = 0.7, Range = 25 },
	ImpactDirt = { Volume = 0.6, Range = 60, Jitter = 0.2 },
	ImpactFlesh = { Volume = 0.8, Range = 60, Jitter = 0.15 },
	Dig = { Volume = 0.7, Range = 40, Jitter = 0.1 },
	ArtilleryWhistle = { Volume = 1, Range = 500 },
	SimBreak = { Volume = 0.8, Range = 120, Jitter = 0.15 },
	SimBreakSoft = { Volume = 0.4, Range = 80, Jitter = 0.2 },
	Mantle = { Volume = 0.5, Range = 20, Jitter = 0.1 },
	Takedown = { Volume = 0.7, Range = 30, Jitter = 0.1 },
	Sparks = { Volume = 0.9, Range = 70, Jitter = 0.08 },
	Whistle = { Volume = 0.7, Range = 60, Jitter = 0.04 },
	ShotQuiet = { Volume = 0.55, Range = 28, Jitter = 0.06 },
	BrassTink = { Volume = 0.45, Range = 30, Jitter = 0.15 },
	MagOut = { Volume = 0.6, Range = 30, Jitter = 0.05 },
	MagIn = { Volume = 0.75, Range = 35, Jitter = 0.05 },
	SlideBack = { Volume = 0.6, Range = 35, Jitter = 0.05 },
	SlideHome = { Volume = 0.7, Range = 40, Jitter = 0.05 },
	ActionCycle = { Volume = 0.35, Range = 25, Jitter = 0.08 },
	MagDrop = { Volume = 0.7, Range = 35, Jitter = 0.1 },
	ShotTail = { Volume = 0.55, Range = 600, Jitter = 0.1 },
	ImpactConcrete = { Volume = 0.55, Range = 70, Jitter = 0.15 },
	ImpactMetal = { Volume = 0.6, Range = 80, Jitter = 0.12 },
	ImpactWood = { Volume = 0.55, Range = 60, Jitter = 0.15 },
	ImpactWater = { Volume = 0.5, Range = 50, Jitter = 0.15 },
	BulletCrack = { Volume = 0.75, Range = 40, Jitter = 0.1 },
	RadioSquelch = { Volume = 0.45, Range = 45, Jitter = 0.05 },
	OpticOn = { Volume = 0.35, Range = 10 },
	OpticOff = { Volume = 0.3, Range = 10 },
	ShotSuppressed = { Volume = 0.8, Range = 90, Jitter = 0.06 },
	ShotMechanism = { Volume = 0.6, Range = 22, Jitter = 0.08 },
	ShotSuppressedTail = { Volume = 0.45, Range = 260, Jitter = 0.1 },
	BulletWhiz = { Volume = 0.5, Range = 25, Jitter = 0.12 },
	BarkBruteAlert = { Volume = 0.9, Range = 90, Jitter = 0.08 },
	BarkBruteAttack = { Volume = 0.9, Range = 90, Jitter = 0.08 },
	BarkBruteDeath = { Volume = 0.9, Range = 90, Jitter = 0.08 },
	BarkRaiderAlert = { Volume = 0.7, Range = 90, Jitter = 0.08 },
	BarkRaiderAttack = { Volume = 0.7, Range = 90, Jitter = 0.08 },
	BarkRaiderDeath = { Volume = 0.7, Range = 90, Jitter = 0.08 },
	BarkShockerAlert = { Volume = 0.7, Range = 90, Jitter = 0.08 },
	BarkShockerAttack = { Volume = 0.7, Range = 90, Jitter = 0.08 },
	BarkShockerDeath = { Volume = 0.7, Range = 90, Jitter = 0.08 },
	BarkWardenAlert = { Volume = 0.9, Range = 160, Jitter = 0.08 },
	BarkWardenAttack = { Volume = 0.9, Range = 160, Jitter = 0.08 },
	BarkWardenDeath = { Volume = 0.9, Range = 160, Jitter = 0.08 },
}

local Debris = game:GetService("Debris")
local SoundService = game:GetService("SoundService")

-- Plays a one-shot. opts: Volume, Pitch, Range override. Returns the Sound or nil.
function Sounds.Play(name, at, opts)
	local id = Sounds.Ids[name]
	if not id then
		return nil
	end
	opts = opts or {}
	local d = Sounds.Defaults[name] or {}
	local sound = Instance.new("Sound")
	sound.SoundId = "rbxassetid://" .. id
	sound.Volume = opts.Volume or d.Volume or 0.7
	sound.RollOffMaxDistance = opts.Range or d.Range or 80
	sound.RollOffMode = Enum.RollOffMode.InverseTapered
	local jitter = d.Jitter or 0
	sound.PlaybackSpeed = (opts.Pitch or 1) * (1 + (math.random() * 2 - 1) * jitter)
	if typeof(at) == "Instance" then
		sound.Parent = at
	elseif typeof(at) == "Vector3" then
		local anchor = Instance.new("Attachment")
		anchor.WorldPosition = at
		anchor.Parent = workspace.Terrain
		sound.Parent = anchor
		Debris:AddItem(anchor, 6)
	else
		sound.Parent = SoundService -- non-positional (UI, own-character feedback)
	end
	sound:Play()
	Debris:AddItem(sound, 6)
	return sound
end

-- Starts (or returns) a looping ambient bed in SoundService; one per name.
local loops = {}
function Sounds.Loop(name, volume)
	local id = Sounds.Ids[name]
	if not id then
		return nil
	end
	if loops[name] then
		loops[name].Volume = volume or loops[name].Volume
		return loops[name]
	end
	local sound = Instance.new("Sound")
	sound.Name = "Ambient_" .. name
	sound.SoundId = "rbxassetid://" .. id
	sound.Looped, sound.Volume = true, volume or 0.3
	sound.Parent = SoundService
	sound:Play()
	loops[name] = sound
	return sound
end

return Sounds
