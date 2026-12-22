-- Cold War era firearms for the Front (war world). Every gun is simulated as parts with their
-- own condition, and as a mechanical state: a chamber, a magazine, a bolt, a safety and a
-- selector. Nothing fires unless the mechanism says it can. Numbers are tuned for a TTK of
-- 2-4 torso hits at rifle range; everything here is a starting point for playtesting.
local Firearms = {}

-- Parts every gun has. Condition 0-100 on each; what wearing out does is per part:
--   Barrel    -> accuracy (spread) and velocity        Bolt   -> malfunction chance
--   Receiver  -> malfunction chance                     Magazine -> feed failures
--   Stock     -> recoil control                         Optic   -> sight picture (attachment)
Firearms.Parts = { "Receiver", "Barrel", "Bolt", "Magazine", "Stock" }

-- Ammo: velocity (studs/s), damage at the muzzle, falloff to this fraction at Range, armor penetration.
Firearms.Ammo = {
	["7.62x39"] = { Velocity = 715 * 3.3, Damage = 48, Range = 400, Falloff = 0.65, Pen = 0.55, Mass = 8 },
	["5.45x39"] = { Velocity = 900 * 3.3, Damage = 36, Range = 430, Falloff = 0.6, Pen = 0.5, Mass = 3.4 },
	["5.56x45"] = { Velocity = 960 * 3.3, Damage = 38, Range = 450, Falloff = 0.6, Pen = 0.5, Mass = 4 },
	["9x18"] = { Velocity = 315 * 3.3, Damage = 26, Range = 60, Falloff = 0.5, Pen = 0.2, Mass = 6 },
	-- Suppressed: what is left of the report again once a suppressor is on. The .45 leaves the barrel slower than sound:
	-- no crack for the suppressor to miss (Andy, 2026-12-22: "the .45 platforms are quieter when suppressed")
	[".45ACP"] = { Velocity = 260 * 3.3, Damage = 34, Range = 60, Falloff = 0.5, Pen = 0.2, Mass = 15, Suppressed = 0.55 },
	["7.62x51"] = { Velocity = 840 * 3.3, Damage = 62, Range = 600, Falloff = 0.7, Pen = 0.7, Mass = 10 },
	["9x19"] = { Velocity = 375 * 3.3, Damage = 28, Range = 70, Falloff = 0.5, Pen = 0.25, Mass = 8 },
	[".38"] = { Velocity = 260 * 3.3, Damage = 27, Range = 50, Falloff = 0.5, Pen = 0.15, Mass = 10 },
	["7.62x54R"] = { Velocity = 830 * 3.3, Damage = 70, Range = 800, Falloff = 0.75, Pen = 0.75, Mass = 10 },
}

-- Modes: which selector positions exist. RPM, Recoil (vertical, horizontal per shot), Spread
-- (base cone in degrees, hip), ADS multiplier, Reload stages in seconds, Faction (shop side).
Firearms.Defs = {
	AKM = { Family = "AK", Name = "AKM", Class = "Rifle", Ammo = "7.62x39", MagSize = 30, Modes = { "Safe", "Auto", "Semi" }, RPM = 600,
		Recoil = { 1.9, 0.9 }, Spread = 2.4, AdsSpread = 0.45, Ergonomics = 0.55, Weight = 3.5, Faction = "Pact", Price = 900,
		Reload = { EjectMag = 0.6, InsertMag = 0.9, Rack = 0.5 }, Slots = { "Optic", "Muzzle", "Grip", "Barrel" } },
	AK47 = { Family = "AK", Name = "AK-47", Class = "Rifle", Ammo = "7.62x39", MagSize = 30, Modes = { "Safe", "Auto", "Semi" }, RPM = 600,
		Recoil = { 1.8, 0.9 }, Spread = 2.5, AdsSpread = 0.48, Ergonomics = 0.5, Weight = 3.9, Faction = "Pact", Price = 820,
		Reload = { EjectMag = 0.6, InsertMag = 0.9, Rack = 0.5 }, Slots = { "Optic", "Muzzle", "Grip", "Barrel" } },
	-- the small-bore AK: flatter and softer to shoot than the AKM; AK barrels and muzzle devices fit it
	AK74 = { Family = "AK", Name = "AK-74", Class = "Rifle", Ammo = "5.45x39", MagSize = 30, Modes = { "Safe", "Auto", "Semi" }, RPM = 650,
		Recoil = { 1.3, 0.65 }, Spread = 2.1, AdsSpread = 0.4, Ergonomics = 0.58, Weight = 3.3, Faction = "Pact", Price = 1000,
		Reload = { EjectMag = 0.6, InsertMag = 0.9, Rack = 0.5 }, Slots = { "Optic", "Muzzle", "Grip", "Barrel" } },
	-- the carbine of the AR family: flat top, collapsing stock, 30 rounds
	M4A1 = { Family = "AR", Name = "M4A1", Class = "Carbine", Ammo = "5.56x45", MagSize = 30, Modes = { "Safe", "Semi", "Auto" }, RPM = 800,
		Recoil = { 1.3, 0.65 }, Spread = 2.1, AdsSpread = 0.38, Ergonomics = 0.75, Weight = 2.9, Faction = "Union", Price = 1100,
		Reload = { EjectMag = 0.5, InsertMag = 0.8, Rack = 0.45 }, Slots = { "Optic", "Muzzle", "Grip", "Barrel" } },
	-- the M14's action, semi-automatic, in a black synthetic stock
	M1A = { Family = "Garand", Name = "M1A", Class = "Battle Rifle", Ammo = "7.62x51", MagSize = 20, Modes = { "Safe", "Semi" }, RPM = 500,
		Recoil = { 2.4, 1.0 }, Spread = 1.4, AdsSpread = 0.22, Ergonomics = 0.55, Weight = 4.0, Faction = "Union", Price = 1050,
		Reload = { EjectMag = 0.6, InsertMag = 0.9, Rack = 0.5 }, Slots = { "Optic", "Muzzle", "Barrel" } },
	M16A1 = { Family = "AR", Name = "M16A1", Class = "Rifle", Ammo = "5.56x45", MagSize = 20, Modes = { "Safe", "Semi" }, RPM = 750,
		Recoil = { 1.2, 0.6 }, Spread = 1.9, AdsSpread = 0.35, Ergonomics = 0.65, Weight = 3.0, Faction = "Union", Price = 950,
		Reload = { EjectMag = 0.5, InsertMag = 0.8, Rack = 0.45 }, Slots = { "Optic", "Muzzle", "Grip", "Barrel" } },
	SKS = { Name = "SKS", Class = "Carbine", Ammo = "7.62x39", MagSize = 10, Modes = { "Safe", "Semi" }, RPM = 400,
		Recoil = { 1.6, 0.7 }, Spread = 1.8, AdsSpread = 0.3, Ergonomics = 0.6, Weight = 3.8, Faction = "Pact", Price = 500,
		Reload = { EjectMag = 0.4, InsertMag = 1.4, Rack = 0.5 }, Slots = { "Optic" } },
	M14 = { Family = "Garand", Name = "M14", Class = "Battle Rifle", Ammo = "7.62x51", MagSize = 20, Modes = { "Safe", "Semi", "Auto" }, RPM = 700,
		Recoil = { 2.6, 1.1 }, Spread = 1.7, AdsSpread = 0.3, Ergonomics = 0.5, Weight = 4.1, Faction = "Union", Price = 1200,
		Reload = { EjectMag = 0.6, InsertMag = 0.9, Rack = 0.5 }, Slots = { "Optic", "Muzzle", "Barrel" } },
	-- eight rounds on an en-bloc clip: the whole clip goes in from the top
	M1Garand = { Family = "Garand", Name = "M1 Garand", Class = "Battle Rifle", Ammo = "7.62x51", MagSize = 8, Modes = { "Safe", "Semi" }, RPM = 350,
		Recoil = { 2.8, 1.0 }, Spread = 1.5, AdsSpread = 0.25, Ergonomics = 0.5, Weight = 4.3, Faction = "Union", Price = 800,
		Reload = { EjectMag = 0.2, InsertMag = 1.1, Rack = 0.3 }, Slots = { "Optic", "Muzzle", "Barrel" } },
	Mosin = { Name = "Mosin-Nagant", Class = "Bolt Action", Ammo = "7.62x54R", MagSize = 5, Modes = { "Safe", "Single" }, RPM = 40, BoltAction = true,
		Recoil = { 4.5, 1.5 }, Spread = 1.2, AdsSpread = 0.15, Ergonomics = 0.45, Weight = 4.0, Faction = "Pact", Price = 700,
		Reload = { EjectMag = 0, InsertMag = 2.4, Rack = 0.8 }, Slots = { "Optic" } },
	Makarov = { Name = "Makarov PM", Class = "Pistol", Ammo = "9x18", MagSize = 8, Modes = { "Safe", "Semi" }, RPM = 350,
		Recoil = { 1.1, 0.5 }, Spread = 2.8, AdsSpread = 0.6, Ergonomics = 0.85, Weight = 0.7, Faction = "Pact", Price = 250,
		Reload = { EjectMag = 0.4, InsertMag = 0.6, Rack = 0.35 }, Slots = {} },
	M1911 = { Name = "M1911A1", Class = "Pistol", Ammo = ".45ACP", MagSize = 7, Modes = { "Safe", "Semi" }, RPM = 350,
		Recoil = { 1.5, 0.6 }, Spread = 2.6, AdsSpread = 0.55, Ergonomics = 0.85, Weight = 1.1, Faction = "Union", Price = 300,
		Reload = { EjectMag = 0.4, InsertMag = 0.6, Rack = 0.35 }, Slots = { "Muzzle" } },
	-- arrived by shipment, like everything on the Front; either side can order them
	Glock17 = { Name = "G17", Class = "Pistol", Ammo = "9x19", MagSize = 17, Modes = { "Safe", "Semi" }, RPM = 400,
		Recoil = { 1.0, 0.5 }, Spread = 2.6, AdsSpread = 0.55, Ergonomics = 0.9, Weight = 0.7, Price = 450,
		Reload = { EjectMag = 0.35, InsertMag = 0.55, Rack = 0.3 }, Slots = { "Muzzle" } },
	-- the 1911 pattern's later sisters (Andy, 2026-12-22), shipped in like the G17. The M45A1: tan, railed, one round
	-- more than the M1911A1 and steadier. The 2011: a double-stack 9mm, the most rounds of any sidearm and the flattest
	-- to shoot, at the price of a rifle
	M45A1 = { Name = "M45A1", Class = "Pistol", Ammo = ".45ACP", MagSize = 8, Modes = { "Safe", "Semi" }, RPM = 360,
		Recoil = { 1.35, 0.5 }, Spread = 2.4, AdsSpread = 0.48, Ergonomics = 0.85, Weight = 1.15, Faction = "Union", Price = 480,
		Reload = { EjectMag = 0.4, InsertMag = 0.6, Rack = 0.35 }, Slots = { "Muzzle" } },
	M2011 = { Name = "2011", Class = "Pistol", Ammo = "9x19", MagSize = 20, Modes = { "Safe", "Semi" }, RPM = 420,
		Recoil = { 0.85, 0.4 }, Spread = 2.3, AdsSpread = 0.42, Ergonomics = 0.88, Weight = 1.2, Price = 700,
		Reload = { EjectMag = 0.35, InsertMag = 0.5, Rack = 0.3 }, Slots = { "Muzzle" } },
	Revolver = { Name = "Service revolver", Class = "Pistol", Ammo = ".38", MagSize = 6, Modes = { "Semi" }, RPM = 180,
		Recoil = { 1.3, 0.5 }, Spread = 2.4, AdsSpread = 0.5, Ergonomics = 0.85, Weight = 0.9, Price = 200,
		Reload = { EjectMag = 0.9, InsertMag = 1.8, Rack = 0.05 }, Slots = {} },
}

-- Attachments change the numbers; they are parts too (condition applies).
Firearms.Attachments = {
	IronSights = { Name = "Iron sights", Slot = "Optic", Zoom = 1, Price = 0 },
	PSO = { Name = "PSO-1 4x", Slot = "Optic", Zoom = 4, AdsTime = 0.15, Faction = "Pact", Price = 400 },
	Colt3x = { Name = "3x scope", Slot = "Optic", Zoom = 3, AdsTime = 0.12, Faction = "Union", Price = 380 },
	Suppressor = { Name = "Suppressor", Slot = "Muzzle", Sidearm = true, Loudness = 0.35, Velocity = 0.95, Recoil = 0.9, Price = 450 },
	Compensator = { Name = "Compensator", Slot = "Muzzle", Recoil = 0.8, Loudness = 1.2, Price = 220 },
	-- barrels: a different length is a different gun to shoot (shared/GunParts has the models)
	BarrelShort = { Name = "Short barrel", Slot = "Barrel", Velocity = 0.9, Spread = 1.3, Recoil = 1.1, Loudness = 1.15, Ergonomics = 0.1, Price = 260 },
	BarrelLong = { Name = "Long barrel", Slot = "Barrel", Velocity = 1.08, Spread = 0.75, Recoil = 0.92, Ergonomics = -0.1, Price = 340 },
	Foregrip = { Name = "Foregrip", Slot = "Grip", Recoil = 0.85, Ergonomics = 0.1, Price = 180 },
}

-- Does an attachment fit a gun? Its slot must be there, and a pistol's muzzle only takes what is made for one
-- (Sidearm: the suppressor; the compensator is a rifle's).
function Firearms.Fits(def, id)
	local att = Firearms.Attachments[id]
	return def ~= nil and att ~= nil and table.find(def.Slots, att.Slot) ~= nil and (def.Class ~= "Pistol" or att.Sidearm == true)
end

-- The three kinds of action (owner, 2026-11-12). Single: one round per working of the action; the shooter racks
-- it by hand after every shot (BoltAction; selector word "Single"). Semi: the gun loads the next round itself, one
-- shot per pull of the trigger. Auto: rounds keep leaving while the trigger is held (a selector with "Auto").
function Firearms.ActionOf(def)
	if def.BoltAction then
		return "Single"
	end
	return if table.find(def.Modes, "Auto") then "Auto" else "Semi"
end
Firearms.ActionNames = { Single = "single shot", Semi = "semi-auto", Auto = "automatic" }

-- Families: guns of one pattern take each other's parts. Each has its own quirk for what a soldier can change
-- away from the barracks (Field): small attachments everywhere they screw or clamp on, a barrel only where the
-- pattern has a quick change. At the barracks every slot can be changed.
Firearms.Families = {
	AK = { Name = "AK pattern", Field = { "Optic", "Muzzle" } }, -- side-rail scope and threaded muzzle; the barrel is pressed in
	AR = { Name = "AR pattern", Field = { "Optic", "Muzzle", "Grip", "Barrel" } }, -- two pins: the whole upper comes off
	Garand = { Name = "Garand pattern", Field = { "Muzzle" } }, -- a scope needs a fitted mount, the barrel an armourer
	Other = { Name = "", Field = { "Optic", "Muzzle", "Grip" } },
}
Firearms.FieldSeconds = { Optic = 2.5, Muzzle = 3, Grip = 2, Barrel = 7 } -- hands busy for this long in the field
Firearms.BarracksSeconds = 1
Firearms.MaxSpares = 4 -- loose parts a recruit carries for the primary

function Firearms.FamilyOf(def)
	return Firearms.Families[def and def.Family or "Other"] or Firearms.Families.Other
end

function Firearms.CanField(def, slot)
	return def ~= nil and table.find(def.Slots, slot) ~= nil and table.find(Firearms.FamilyOf(def).Field, slot) ~= nil
end

-- Body armor for recruits: plates stop a share of bullet damage, pen eats into that.
Firearms.Armor = {
	FlakVest = { Name = "Flak vest", Protection = 0.25, Durability = 60, Weight = 2, Price = 300 },
	SteelPlate = { Name = "Steel plate carrier", Protection = 0.5, Durability = 100, Weight = 7, Price = 900 },
	Helmet = { Name = "Steel helmet", Protection = 0.3, Durability = 40, Weight = 1.5, Price = 250, Head = true },
}

-- Cybernetic limbs a conduit ships to its recruits (owner, 2026-11-12: "Cybernetics come shipped from conduits").
-- One per limb. Group = the piece group of the body's CyberLimbs layer. An arm steadies the weapon (Spread), every
-- limb takes some of the hurt out of limb hits (Limb). Numbers are first guesses.
Firearms.Cyber = {
	CyberArmL = { Name = "Cybernetic arm (left)", Group = "CyArmL", Price = 650, Spread = 0.92, Limb = 0.88 },
	CyberArmR = { Name = "Cybernetic arm (right)", Group = "CyArmR", Price = 650, Spread = 0.92, Limb = 0.88 },
	CyberLegL = { Name = "Cybernetic leg (left)", Group = "CyLegL", Price = 550, Limb = 0.85 },
	CyberLegR = { Name = "Cybernetic leg (right)", Group = "CyLegR", Price = 550, Limb = 0.85 },
}
Firearms.CyberOrder = { "CyberArmL", "CyberArmR", "CyberLegL", "CyberLegR" }

-- The combined effect of the limbs a recruit has: fitted = { [id] = { Condition } }. A wrecked limb (0%) gives nothing.
function Firearms.CyberEffect(fitted)
	local spread, limb = 1, 1
	for id, piece in fitted or {} do
		local def = Firearms.Cyber[id]
		if def and (piece.Condition or 100) > 0 then
			spread *= def.Spread or 1
			limb *= def.Limb or 1
		end
	end
	return { Spread = spread, Limb = limb }
end

-- Hit zone damage multipliers.
Firearms.Zones = { Head = 2.5, Torso = 1.0, Limb = 0.6 }

-- Condition -> effect helpers (all pure; the client uses them for the inspect screen too).
function Firearms.MalfunctionChance(parts)
	local worst = math.min(parts.Receiver or 100, parts.Bolt or 100)
	local mag = parts.Magazine or 100
	-- a mint gun jams ~0.2% of shots; at 30% condition about 6%; a wrecked magazine misfeeds often
	return 0.002 + (1 - worst / 100) ^ 2 * 0.12 + (1 - mag / 100) ^ 2 * 0.1
end

function Firearms.SpreadMult(parts)
	return 1 + (1 - (parts.Barrel or 100) / 100) * 1.5
end

function Firearms.RecoilMult(parts)
	return 1 + (1 - (parts.Stock or 100) / 100) * 0.6
end

function Firearms.RepairCost(def, parts)
	local missing = 0
	for _, name in Firearms.Parts do
		missing += 100 - (parts[name] or 100)
	end
	return math.ceil(def.Price * 0.004 * missing)
end

-- Round types (round 3 of docs/Reference-Picks-Plan.md): the recruit's magazines carry one load, chosen in the
-- order; each is its own locker unit (three magazines' worth). Pen adds to the cartridge's, Damage scales it.
Firearms.Loads = {
	Ammo = { Name = "Ball", Pen = 0, Damage = 1 },
	AmmoAP = { Name = "AP", Pen = 0.25, Damage = 0.85, Price = 110 },
	AmmoHP = { Name = "Soft point", Pen = -0.15, Damage = 1.3, Price = 80 },
}
function Firearms.LoadOf(id)
	return Firearms.Loads[id or "Ammo"] or Firearms.Loads.Ammo
end

-- Jams come in kinds: a stovepipe (the case caught in the port: a rack clears it), a failure to feed (clear the
-- action), a double feed (two rounds fighting for the chamber: the magazine has to come out).
Firearms.JamKinds = { { "Stovepipe", 0.4 }, { "Feed", 0.45 }, { "DoubleFeed", 0.15 } }
Firearms.JamSeconds = { Stovepipe = 0.7, Feed = 1.2, DoubleFeed = 2.4 }

return Firearms
