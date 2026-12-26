-- Asset registry for models built in Blender (tools/models) and uploaded through Open Cloud.
-- Props come in conditions: A intact, B worn, C wrecked. A spawn (and every rematerialization)
-- picks one at random, so the city never comes back quite the same. 0 / missing = not uploaded:
-- the game falls back to generated geometry.
local Assets = {}

Assets.Props = {
	Barrel = { A = 116716396124755, B = 90125393441244, C = 81512551084369 },
	-- real size since 2026-12-11 (props.py CAR_SCALE): a sedan is 15.4 long, 6 wide, 5.4 high
	CarWreck = { A = 108904315122322, B = 112528217538276, C = 123663036906726, D = 112037026770310, E = 109704927172325, F = 99310322935699 },
	Crate = { A = 79916786113726, B = 109697419484454, C = 94864642562633 },
	FencePanel = { A = 90490382040996, B = 138786965600392, C = 98436694094690 },
	Slab = { A = 126947028030511, B = 123818755049393, C = 103279814240228 },
	StreetSign = { A = 112191432430012, B = 85503522670424, C = 127802831076752 },
	Streetlight = { A = 83567159156190 },
	Terminal = { A = 76935943053379, B = 128410963893817, C = 136396735607212 },
	VendingMachine = { A = 125980166317328, B = 128511172637489, C = 70755486494862 },
	WindowPane = { A = 107339497705692, B = 74637584515669, C = 91830952989489 },
}

-- Street clutter (tools/models/clutter.py; server/Clutter.lua places it). 0 = not uploaded.
Assets.Clutter = {
	Banner_1 = 135475574526912,
	Banner_2 = 121685575519694,
	Banner_3 = 119336870779271,
	Banner_4 = 84278813603687,
	Barrier_1 = 106541378540106,
	Barrier_2 = 93533822377420,
	Blade_1 = 92601643328578,
	Blade_2 = 119415544874849,
	Blade_3 = 84479884642413,
	Blade_4 = 88486718970736,
	CableDrum = 119955278514254,
	Dumpster_1 = 125972287169100,
	Dumpster_2 = 79951132528507,
	Graffiti_1 = 138949152891475,
	Graffiti_2 = 116052865647570,
	MeterBox = 132015109392247,
	Pallets = 109861823878421,
	Posters_1 = 139137435133529,
	Posters_2 = 137115437952042,
	Posters_3 = 101745384998225,
	Trash_1 = 122181147858131,
	Trash_2 = 84861794254284,
	Trash_3 = 126353195517295,
}

Assets.Chunks = {
	LampHead = 102315743005097,
	PipeLong = 97783263877959,
	PipeShort = 136810514088811,
}

-- Buildings per district style: [style] = { { Id, Height, Collapsed } ... }. City.tower picks one whose
-- height class fits the district and rolls Collapsed by the district's Collapse chance.
Assets.Buildings = {
	Transit = {
		{ Id = 134620076372147, Height = 16, Collapsed = false },
		{ Id = 103893231398535, Height = 28, Collapsed = false },
		{ Id = 136164682607908, Height = 40, Collapsed = false },
		{ Id = 74533083653739, Height = 16, Collapsed = true },
		{ Id = 121866603009654, Height = 28, Collapsed = true },
		{ Id = 129808153944236, Height = 40, Collapsed = true },
	},
	Corp = {
		{ Id = 114988821071844, Height = 44, Collapsed = false },
		{ Id = 97303190867318, Height = 76, Collapsed = false },
		{ Id = 137782390131711, Height = 108, Collapsed = false },
		{ Id = 102206722743194, Height = 44, Collapsed = true },
		{ Id = 125254956710490, Height = 76, Collapsed = true },
		{ Id = 97677721782608, Height = 108, Collapsed = true },
	},
	Sprawl = {
		{ Id = 104266885282337, Height = 9, Collapsed = false },
		{ Id = 126679733402524, Height = 15, Collapsed = false },
		{ Id = 119851563971460, Height = 22, Collapsed = false },
		{ Id = 96264618840464, Height = 9, Collapsed = true },
		{ Id = 97681428470908, Height = 15, Collapsed = true },
		{ Id = 115249349856937, Height = 22, Collapsed = true },
	},
	Blackout = {
		{ Id = 127905960559831, Height = 22, Collapsed = false },
		{ Id = 103434737901305, Height = 46, Collapsed = false },
		{ Id = 94917951086723, Height = 70, Collapsed = false },
		{ Id = 130117780037896, Height = 22, Collapsed = true },
		{ Id = 86193819620773, Height = 46, Collapsed = true },
		{ Id = 124880243089033, Height = 70, Collapsed = true },
	},
	Outskirts = {
		{ Id = 104934349324000, Height = 7, Collapsed = false },
		{ Id = 83640962909035, Height = 11, Collapsed = false },
		{ Id = 121477257767060, Height = 16, Collapsed = false },
		{ Id = 132641159517296, Height = 7, Collapsed = true },
		{ Id = 117105511241293, Height = 11, Collapsed = true },
		{ Id = 125780577242445, Height = 16, Collapsed = true },
	},
}

-- Animations (tools/anims/anims.py: keyframes written in code, uploaded as Animation assets): played by
-- shared/Anims. Swing_<shape> moves the body under the traced right arm; Hit_*, Stagger, Recoil, Block, Parry;
-- Idle/Walk/Run are the Conduit's everyday set (character/Animate).
Assets.Anims = {
	Swing_SlashR = 87988422379268,
	Swing_SlashL = 116400829772092,
	Swing_Overhead = 140530040319858,
	Swing_Diagonal = 129935267102506,
	Swing_Uppercut = 79461305100128,
	Swing_Thrust = 123051057657394,
	Swing_Jab = 92426484751343,
	Swing_Cross = 84597849068689,
	Swing_SnapKick = 84669252436050,
	Swing_Breaker = 83308255016513,
	Swing_DrawCut = 76046410323905,
	Swing_Splitter = 110745510667445,
	Swing_ClubCrash = 107419961821294,
	Swing_ReverseArc = 85817563948499,
	Swing_Quake = 99800720791624,
	Swing_SpearDrive = 85848203042943,
	Swing_Lunge = 97125169268680,
	Swing_Rising = 74246268632735,
	Swing_RollDrive = 100132645403597,
	Swing_SkyHook = 76615542670410,
	Swing_AirCross = 78057993406150,
	Swing_Breakaway = 134575973234399,
	Swing_Starfall = 75541500596324,
	Hit_Front = 122579126667254,
	Hit_Left = 118351776617847,
	Hit_Right = 103567354485994,
	Hit_High = 140492060345571,
	Stagger = 140483288537415,
	Recoil = 120336715080347,
	Block = 81381465553440,
	Parry = 108022873654671,
	Idle = 125468575618189,
	Walk = 123498215962492,
	Run = 75379811720186,
	Jog = 112955697386038, -- the everyday pace (2026-11-13: the walk, jog and run were remade on the one-piece body)
	-- 2026-11-13: dragging a body by the collar; a limb coming off
	Drag = 108126490555620,
	Lose_ArmR = 102682246657043,
	Lose_ArmL = 85916411335818,
	Lose_LegR = 82730260507541,
	Lose_LegL = 126482039098094,
	Hit_Heavy = 84055358382990,
	Block_Hit = 120346734727672,
	Step_Left = 135515038003880,
	Step_Right = 116259253404942,
	Step_Back = 105953688996479,
	-- stealth and the train (2026-11-10)
	Crouch_Idle = 102584955158389,
	Crouch_Walk = 96050468754379,
	Downed = 111743961368604,
	Takedown_Rear = 100208122176591,
	Takedown_RearVictim = 90119187057374,
	Takedown_Drop = 101715306821033,
	Takedown_DropVictim = 106251039326651,
	Takedown_Slam = 82457300416009,
	Takedown_SlamVictim = 102440986971544,
	Intro_Seated = 104569615886615,
	Intro_Stand = 124836718930474,
	Intro_CloakToss = 130150410671633,
	Intro_Draw = 125438221633314, -- from the hip holster (2026-12-10, intro round 4)
	Intro_Rack = 104303564446122,
	-- Metal Gear handling (2026-11-11): prone, the pistol, hands up, CQC, the wall
	Prone_Idle = 99254683617405,
	Prone_Crawl = 93255193883909,
	Prone_RollL = 126125091482574,
	Prone_RollR = 104668146435989,
	Rifle_Ready = 73218657444853,
	Aim_Rifle = 123778705669365,
	Reload_Rifle = 124676858383066,
	Pistol_Ready = 86762919139050,
	Aim_Pistol = 89194078829770,
	Reload_Pistol = 140353059622291,
	HandsUp = 107954558883133,
	Takedown_Throw = 137070777628766,
	Takedown_ThrowVictim = 113920668067731,
	Takedown_Shove = 127654576653763,
	Takedown_ShoveVictim = 76277529951374,
	Hold = 96501380522226,
	Held = 112742222259734,
	Carry = 75410357814439,
	Cover_Idle = 91326331770227,
}

-- Character rigs (see server/Rigs.lua): [npcType] = assetId. Since 2026-11-12 these are the plain, invisible limbs
-- made by tools/models/figure.py (joints, hitboxes, what a violent death scatters); the body people see is the skin
-- below. The old blocky bodies (conduit.py, raider.py, enemies.py, station.py) were 128592453586650 (Conduit),
-- 106712459976546 (Raider), 89905917757019 (Brute), 117184966040084 (Shocker), 80181254073544 (Warden),
-- 96318406423907 (Sentry).
Assets.Rigs = {
	Soldier = 136167091483135, -- the Front's recruits, both sides (war/server/Bodies.lua makes it the StarterCharacter)
	Rival = 78681752690687, -- the raider in other colours (NPCs.Types.Rival)
	Conduit = 115965815211389, -- the player's body (server/Body.lua makes it the StarterCharacter)
	Raider = 78681752690687,
	Brute = 135898125228151,
	Shocker = 74684713775243,
	Warden = 70570830309045,
	Sentry = 70378884781864, -- transit security in the arrival station
}

-- One-piece skinned bodies (tools/models/figure.py + figures.py): [rig kind] = { Id, Tints, Mats }. Tints = the
-- colour each piece should be (Assets.Tint works out the multiplier for the neutral textures); the lists are printed
-- by figure.py ("LUA <Name> Tints = ..."). Mats renames a piece's material for code that recolours by it
-- (server/Body.lua paints ConduitJacket per life).
Assets.Skins = {
	Conduit = { Id = 79017704555813, Mats = { Coat_Techcloth = "ConduitJacket" }, Tints = { Trousers_Twill = Color3.fromRGB(33, 33, 37), Boots_HideLeather = Color3.fromRGB(158, 148, 140), Coat_Techcloth = Color3.fromRGB(43, 46, 54), LowerArms_Twill = Color3.fromRGB(26, 26, 29), Hands_HideLeather = Color3.fromRGB(158, 148, 140), Head_Twill = Color3.fromRGB(33, 33, 36), Hood_Techcloth = Color3.fromRGB(26, 26, 29), Plates_PlateSteel = Color3.fromRGB(76, 79, 87), Straps_HideLeather = Color3.fromRGB(158, 148, 140), LowerArmPlates_PlateSteel = Color3.fromRGB(76, 79, 87), Pouches_HideLeather = Color3.fromRGB(158, 148, 140) } },
	Raider = { Id = 119416262777595, Tints = { Trousers_Twill = Color3.fromRGB(51, 48, 46), Boots_HideLeather = Color3.fromRGB(158, 148, 140), Coat_Techcloth = Color3.fromRGB(64, 51, 41), Head_Twill = Color3.fromRGB(33, 33, 36), Hood_Techcloth = Color3.fromRGB(41, 38, 43), Wrap_Gauze = Color3.fromRGB(128, 117, 97), Scrap_PlateSteel = Color3.fromRGB(107, 61, 38), Straps_HideLeather = Color3.fromRGB(153, 140, 128), Pouches_HideLeather = Color3.fromRGB(153, 140, 128) } },
	Rival = { Id = 119416262777595, Tints = { Trousers_Twill = Color3.fromRGB(51, 48, 46), Boots_HideLeather = Color3.fromRGB(158, 148, 140), Coat_Techcloth = Color3.fromRGB(34, 40, 62), Head_Twill = Color3.fromRGB(33, 33, 36), Hood_Techcloth = Color3.fromRGB(41, 38, 43), Wrap_Gauze = Color3.fromRGB(128, 117, 97), Scrap_PlateSteel = Color3.fromRGB(107, 61, 38), Straps_HideLeather = Color3.fromRGB(153, 140, 128), Pouches_HideLeather = Color3.fromRGB(153, 140, 128) } },
	Brute = { Id = 80033554546720, Tints = { Trousers_Twill = Color3.fromRGB(51, 48, 46), Boots_HideLeather = Color3.fromRGB(158, 148, 140), Coat_Techcloth = Color3.fromRGB(61, 51, 43), Head_Twill = Color3.fromRGB(33, 33, 36), Helmet_PlateSteel = Color3.fromRGB(76, 79, 84), Collar_PlateSteel = Color3.fromRGB(102, 59, 36), Plates_PlateSteel = Color3.fromRGB(76, 79, 84), Scrap_PlateSteel = Color3.fromRGB(102, 59, 36), Straps_HideLeather = Color3.fromRGB(140, 128, 117), Pipes_PlateSteel = Color3.fromRGB(102, 59, 36) } },
	Shocker = { Id = 133546659412647, Tints = { Trousers_Twill = Color3.fromRGB(26, 26, 28), Boots_HideLeather = Color3.fromRGB(158, 148, 140), Coat_Techcloth = Color3.fromRGB(33, 31, 41), Head_Twill = Color3.fromRGB(33, 33, 36), Hood_Techcloth = Color3.fromRGB(20, 20, 26), Straps_HideLeather = Color3.fromRGB(128, 128, 128), Pack_PlateSteel = Color3.fromRGB(66, 69, 76) } },
	Warden = { Id = 73387687343821, Tints = { Trousers_Twill = Color3.fromRGB(128, 18, 31), Boots_PlateSteel = Color3.fromRGB(128, 133, 143), Coat_Techcloth = Color3.fromRGB(128, 18, 31), LowerArms_Twill = Color3.fromRGB(51, 51, 56), Hands_PlateSteel = Color3.fromRGB(51, 51, 56), Head_Twill = Color3.fromRGB(33, 33, 36), Helmet_PlateSteel = Color3.fromRGB(128, 133, 143), Plates_PlateSteel = Color3.fromRGB(128, 133, 143), Tasset_PlateSteel = Color3.fromRGB(51, 51, 56), LowerArmPlates_PlateSteel = Color3.fromRGB(128, 133, 143), Straps_HideLeather = Color3.fromRGB(51, 51, 56), Cape_Techcloth = Color3.fromRGB(128, 18, 31) } },
	-- the Front's recruits, in layers (figures.py; server/Bodies.lua; Rigs.Dress):
	--   Groups = pieces that show only while their group is on; Covers = what a showing piece hides in any layer;
	--   Factions = the cloth tints of each side on the shared body.
	Recruit = { Id = 70370783631616, Tints = { Head_Flesh = Color3.fromRGB(168, 153, 145), Torso_Flesh = Color3.fromRGB(168, 153, 145), ArmL_Flesh = Color3.fromRGB(168, 153, 145), ArmR_Flesh = Color3.fromRGB(168, 153, 145), HandL_Flesh = Color3.fromRGB(168, 153, 145), HandR_Flesh = Color3.fromRGB(168, 153, 145), LegL_Flesh = Color3.fromRGB(168, 153, 145), LegR_Flesh = Color3.fromRGB(168, 153, 145), FootL_Flesh = Color3.fromRGB(168, 153, 145), FootR_Flesh = Color3.fromRGB(168, 153, 145), Under_Gauze = Color3.fromRGB(133, 128, 112), Singlet_Twill = Color3.fromRGB(51, 57, 37), TrouserL_Twill = Color3.fromRGB(64, 71, 46), TrouserR_Twill = Color3.fromRGB(64, 71, 46), Trousers_Twill = Color3.fromRGB(64, 71, 46), BootR_HideLeather = Color3.fromRGB(51, 48, 46), BootL_HideLeather = Color3.fromRGB(51, 48, 46), Armband_Twill = Color3.fromRGB(51, 92, 184) },
		Factions = {
			Union = { Singlet_Twill = Color3.fromRGB(51, 57, 37), Trousers_Twill = Color3.fromRGB(64, 71, 46), TrouserL_Twill = Color3.fromRGB(64, 71, 46), TrouserR_Twill = Color3.fromRGB(64, 71, 46),
				BootL_HideLeather = Color3.fromRGB(51, 48, 46), BootR_HideLeather = Color3.fromRGB(51, 48, 46), Armband_Twill = Color3.fromRGB(51, 92, 184) },
			Pact = { Singlet_Twill = Color3.fromRGB(61, 55, 45), Trousers_Twill = Color3.fromRGB(76, 69, 56), TrouserL_Twill = Color3.fromRGB(76, 69, 56), TrouserR_Twill = Color3.fromRGB(76, 69, 56),
				BootL_HideLeather = Color3.fromRGB(38, 36, 36), BootR_HideLeather = Color3.fromRGB(38, 36, 36), Armband_Twill = Color3.fromRGB(178, 41, 36) },
		},
		Groups = { Under = { "Under" }, Attire = { "Singlet", "Trousers", "TrouserL", "TrouserR", "BootL", "BootR", "SoleL", "SoleR", "Armband" } },
		Covers = { Singlet = { "Torso" }, Trousers = { "Under" }, TrouserL = { "LegL" }, TrouserR = { "LegR" }, BootL = { "FootL" }, BootR = { "FootR" } } },
	UnionKit = { Id = 115052496414460, Tints = { Coat_Twill = Color3.fromRGB(64, 71, 46), LowerArmL_Twill = Color3.fromRGB(64, 71, 46), LowerArmR_Twill = Color3.fromRGB(64, 71, 46), GloveL_HideLeather = Color3.fromRGB(51, 48, 46), GloveR_HideLeather = Color3.fromRGB(51, 48, 46), Wrap_Gauze = Color3.fromRGB(117, 112, 87), Webbing_Twill = Color3.fromRGB(128, 117, 84), Canteen_Twill = Color3.fromRGB(41, 46, 33), Helmet_PlateSteel = Color3.fromRGB(59, 66, 43), Vest_Twill = Color3.fromRGB(41, 46, 33), Plates_PlateSteel = Color3.fromRGB(76, 79, 76) },
		Groups = { Kit = { "Coat", "LowerArmL", "LowerArmR", "GloveL", "GloveR", "Wrap", "GoggleRims", "Goggles", "GoggleStrap", "Webbing", "Fittings", "Canteen" },
			Helmet = { "Helmet" }, Vest = { "Vest" }, Plates = { "Plates" } },
		Covers = { Coat = { "Torso", "Singlet", "ArmL", "ArmR" }, GloveL = { "HandL" }, GloveR = { "HandR" } } },
	PactKit = { Id = 98623970736820, Tints = { Coat_Twill = Color3.fromRGB(112, 97, 71), LowerArmL_Twill = Color3.fromRGB(112, 97, 71), LowerArmR_Twill = Color3.fromRGB(112, 97, 71), GloveL_HideLeather = Color3.fromRGB(87, 61, 43), GloveR_HideLeather = Color3.fromRGB(87, 61, 43), Straps_HideLeather = Color3.fromRGB(87, 61, 43), Pouches_HideLeather = Color3.fromRGB(87, 61, 43), Bedroll_Twill = Color3.fromRGB(76, 79, 66), Helmet_PlateSteel = Color3.fromRGB(66, 64, 56), Vest_Twill = Color3.fromRGB(61, 56, 48), Plates_PlateSteel = Color3.fromRGB(69, 69, 71) },
		Groups = { Kit = { "Coat", "LowerArmL", "LowerArmR", "GloveL", "GloveR", "Mask", "MaskFittings", "Visor", "Straps", "Pouches", "Fittings", "Bedroll" },
			Helmet = { "Helmet" }, Vest = { "Vest" }, Plates = { "Plates" } },
		Covers = { Coat = { "Torso", "Singlet", "ArmL", "ArmR" }, GloveL = { "HandL" }, GloveR = { "HandR" } } },
	-- limbs that take the place of the flesh ones (one group a limb), and a large armour set over the whole body
	CyberLimbs = { Id = 109467808291946, Tints = { CyArmL_PlateSteel = Color3.fromRGB(56, 59, 64), CyArmLHand_PlateSteel = Color3.fromRGB(56, 59, 64), CyLegL_PlateSteel = Color3.fromRGB(56, 59, 64), CyLegLFoot_PlateSteel = Color3.fromRGB(56, 59, 64), CyArmR_PlateSteel = Color3.fromRGB(56, 59, 64), CyArmRHand_PlateSteel = Color3.fromRGB(56, 59, 64), CyLegR_PlateSteel = Color3.fromRGB(56, 59, 64), CyLegRFoot_PlateSteel = Color3.fromRGB(56, 59, 64) },
		Groups = { CyArmL = { "CyArmL", "CyArmJointsL", "CyArmLHand" }, CyArmR = { "CyArmR", "CyArmJointsR", "CyArmRHand" },
			CyLegL = { "CyLegL", "CyLegJointsL", "CyLegLFoot" }, CyLegR = { "CyLegR", "CyLegJointsR", "CyLegRFoot" } },
		Covers = { CyArmL = { "ArmL", "HandL", "GloveL", "LowerArmL" }, CyArmR = { "ArmR", "HandR", "GloveR", "LowerArmR" },
			CyLegL = { "LegL", "FootL", "TrouserL", "BootL", "SoleL" }, CyLegR = { "LegR", "FootR", "TrouserR", "BootR", "SoleR" } } },
	HeavyArmor = { Id = 97944675171702, Tints = { Heavy_PlateSteel = Color3.fromRGB(61, 66, 56), HeavySkirt_PlateSteel = Color3.fromRGB(33, 36, 33), HeavyHelm_PlateSteel = Color3.fromRGB(61, 66, 56) },
		Groups = { Heavy = { "Heavy", "HeavySkirt", "HeavyHelm", "HeavyVisor" } },
		Covers = { Heavy = { "Vest", "Plates" }, HeavyHelm = { "Helmet" } } },
	Sentry = { Id = 127654718083846, Tints = { Trousers_Twill = Color3.fromRGB(51, 48, 46), Boots_HideLeather = Color3.fromRGB(76, 76, 76), Coat_Techcloth = Color3.fromRGB(33, 31, 38), LowerArms_Twill = Color3.fromRGB(33, 31, 38), Hands_HideLeather = Color3.fromRGB(76, 76, 76), Head_Twill = Color3.fromRGB(33, 33, 36), Helmet_PlateSteel = Color3.fromRGB(36, 36, 41), Plates_PlateSteel = Color3.fromRGB(71, 76, 84), Straps_HideLeather = Color3.fromRGB(76, 76, 76), Pouches_HideLeather = Color3.fromRGB(76, 76, 76), LowerArmPlates_PlateSteel = Color3.fromRGB(71, 76, 84) } },
}

-- The arrival (tools/models/station.py): the rider's cloak (origin = UpperTorso centre) and the train car shell.
-- the poncho as one skinned mesh with a grid of bones that client/Cloth.lua simulates (tools/models/train.py build_cloak)
Assets.Intro = { Cloak = 114138415245049, Holster = 87308639872362 } -- long hooded cloak, open down the front (2026-12-11); was 85056141806844
-- The gun parts library (tools/models/gunparts.py + gun_<platform>.py): every part of a hammer-fired pistol, a
-- striker-fired pistol, a revolver and an AR-pattern rifle, combined into these guns. Each model is one MeshPart per
-- moving group and material: Slide/Barrel/Frame/Hammer/Trigger/Grips/Magazine (+ Suppressor, Light, LightLens) for
-- handguns (Pistol grip), Upper/Lower/Barrel/Charging/Carrier/Stock/Magazine/Muzzle for rifles (Rifle grip).
Assets.GunKit = { -- ids written by tools/models/gun_ids.py from the uploads
	Whisper = 78230735458240, -- the arrival's pistol: compact open slide, stainless barrel, wood grips, suppressor, light
	WhisperMkIV = 92946022537189, -- the long .22: tubular fixed upper, bolt at the back (its Slide), target grips
	DutyPistol = 100250980071163, -- striker-fired, compact: station security's 9mm
	ArcPistol = 82715760783337, -- the arc cell pistol
	Hammer1911 = 74376170395826, -- M1911A1
	HammerM45A1 = 110409192558410, -- M45A1: tan, railed, layered grips
	Hammer2011 = 98968948011080, -- 2011: double stack, flared magwell
	Striker17 = 117941377511355, -- G17
	Makarov = 114710757847820, -- authored barrel along +Z like the rifles
	Revolver4 = 75258145371689, -- the service revolver, 4 in barrel
	SKS = 77582778059352,
	Mosin = 82133377850364,
	AKM = 121127415675760, -- the assembled rifles: pack icons, and the stand-in when a component does not load
	AK47 = 79599578851860,
	AK74 = 98939743464450,
	M4A1 = 130073472126075,
	CarbineSD = 80135551051028, -- short barrel, suppressor, holo sight
	M16A1 = 133227622246685,
	M1A = 112122083327489,
	M14 = 81628196287575,
	M1Garand = 79381684348338,
	HammerCommander = 106002210444707, -- not in a game yet, from here down
	HammerRail = 86192499840191,
	Striker19 = 108098637155344,
	StrikerWhisper = 79028338865485,
	Revolver2 = 133638607341511,
	Revolver6 = 84100994000965,
	Rifle16 = 115261512611849,
	Rifle10 = 73975637569254,
	Rifle20 = 70474257772945,
}
Assets.Subway = { Car = 111234592172091, Door = 71136245040287 } -- tools/models/train.py (2026-11-11, the realistic pass)
-- The station's dressing (tools/models/station_kit.py; server/SubwayDress.lua places it). 0 = not uploaded.
Assets.Station = {
	Trough = 120623940631636,
	Cage = 89282444071406,
	Bench = 74515342549820,
	Bin = 124385213093474,
	Turnstile = 119426004583549,
	Track = 76608491236425,
	ThirdRail = 75151617845351,
	Booth = 105630418496568,
	Pipes = 70502781486870,
	Tray = 118285737721901,
	Notice = 100902143844859,
	Stain_1 = 93546462316149,
	Stain_2 = 119129206327934,
	Stain_3 = 71536389371077,
}

-- Weapons held in the right hand (see server/HeldWeapons.lua): [weaponId] = { Id, Grip }
-- Grip "Melee" (default): business end along Roblox +Z from the grip; "Pistol": grip along -Z, barrel along +Y.
Assets.Weapons = {
	PipeClub = { Id = 132893923937125 },
	RebarBlade = { Id = 74469518248552 },
	ShockBaton = { Id = 114931871778789 },
	ScrapSpear = { Id = 121990089383432 },
	Sledge = { Id = 121408154271034 },
	-- every gun is a GunKit model. "Pistol" = authored barrel +Y (Endeavor's are laid in the palm by HandgunGrip);
	-- "Rifle" = grip at the origin, barrel along Roblox +Z. The part named Slide moves when a gun is racked
	ArcPistol = { Id = Assets.GunKit.ArcPistol, Grip = "Pistol" },
	DutyPistol = { Id = Assets.GunKit.DutyPistol, Grip = "Pistol" },
	Whisper = { Id = Assets.GunKit.Whisper, Grip = "Pistol" },
	WhisperMkIV = { Id = Assets.GunKit.WhisperMkIV, Grip = "Pistol" },
	-- Muzzle = the end of the bore from the gun's origin (barrel +Y): a suppressor screws on there (HeldWeapons.Device)
	M1911 = { Id = Assets.GunKit.Hammer1911, Grip = "Pistol", Muzzle = Vector3.new(0, 1.14, 0.305) },
	M45A1 = { Id = Assets.GunKit.HammerM45A1, Grip = "Pistol", Muzzle = Vector3.new(0, 1.14, 0.305) },
	M2011 = { Id = Assets.GunKit.Hammer2011, Grip = "Pistol", Muzzle = Vector3.new(0, 1.02, 0.305) },
	Glock17 = { Id = Assets.GunKit.Striker17, Grip = "Pistol", Muzzle = Vector3.new(0, 1.015, 0.308) },
	Revolver = { Id = Assets.GunKit.Revolver4, Grip = "Pistol" },
	Makarov = { Id = Assets.GunKit.Makarov, Grip = "Rifle" },
	SKS = { Id = Assets.GunKit.SKS, Grip = "Rifle" },
	Mosin = { Id = Assets.GunKit.Mosin, Grip = "Rifle" },
	-- the rest are put together from components (shared/GunParts); these whole models only stand in for one that
	-- fails to load
	AKM = { Id = Assets.GunKit.AKM, Grip = "Rifle" },
	AK47 = { Id = Assets.GunKit.AK47, Grip = "Rifle" },
	AK74 = { Id = Assets.GunKit.AK74, Grip = "Rifle" },
	M4A1 = { Id = Assets.GunKit.M4A1, Grip = "Rifle" },
	M16A1 = { Id = Assets.GunKit.M16A1, Grip = "Rifle" },
	M1A = { Id = Assets.GunKit.M1A, Grip = "Rifle" },
	M14 = { Id = Assets.GunKit.M14, Grip = "Rifle" },
	M1Garand = { Id = Assets.GunKit.M1Garand, Grip = "Rifle" },
}

-- The Front's battlefield props (see war/server/Battlefield.lua and Soldiers.lua), tools/models/front.py.
-- Sandbags/Truck have condition variants A (fresh) / B (torn, gutted); the rest are single models.
Assets.Front = {
	Sandbags = { A = 124518664540067, B = 112811333345776 },
	LowSandbags = 97384943012878,
	Truck = { A = 124107477233901, B = 124345797436214 },
	Hedgehog = 82884895667846,
	AmmoCrate = 120483188051925,
}

-- The Front's open world (tools/models/front_world.py, war/server/Battlefield.lua): calcified clone bodies,
-- the barrows they fuse into, wire, a ruined chimney and an intact smokestack (skyline, scaled up), the
-- dugout entrances recruits deploy from, an abandoned field gun, blasted stumps and a broken pylon.
-- The Front's dead: a fallen recruit of each side, lying face down (figures.py statics; pieces named and tinted like the
-- living body, Assets.Skins[side].Tints).
Assets.FrontBodies = {
	Fallen = { Union = 111897218046292, Pact = 94176620670545 },
	-- the first-person hand in separate pieces (tools/models/hands.py; joints in shared/HandParts.lua)
	Hands = 116546820790887,
}

Assets.FrontWorld = {
	Calcified = { 83180720241659, 85986141286573 }, -- the soldier body, crawling and kneeling (figures.py statics)
	Barrow = { 138069370564335, 103130517740718 },
	Wire = 100383991163535,
	Chimney = 75330583569383,
	Smokestack = 104691136360535,
	Dugout = 102488440485151,
	FieldGun = 91140892663063,
	Stump = { 88163542347765, 121325097631518 },
	Pylon = 131531971032507,
}

-- The Front's staged buildings (tools/models/front_buildings.py): Stages[1..4] = intact, damaged,
-- ruined, rubble. Battlefield picks the kit nearest the footprint it wanted.
Assets.FrontBuildings = {
	Farmhouse = { Width = 18, Depth = 16, Height = 9, Stages = { 80385439518953, 99200325369504, 87651748392430, 120711089339111 } },
	Hall = { Width = 24, Depth = 20, Height = 12, Stages = { 75053967658037, 104044137115041, 99259362262607, 125613163075442 } },
}

-- Hideout modules (tools/models/hideout.py, server/Hideouts.lua): the mesh rides inside the module's
-- collider part, which turns invisible. Bench[tier] follows the hideout tier.
Assets.Hideout = {
	Bench = { 140723333057608, 135369336239018, 118435799275123 },
	Vault = 107045505912971,
	Bunks = 115362059988614,
	Generator = 113085249605430,
	Turret = 86819026064821,
	Forge = 131126679515325,
	Medbay = 82529460677832,
	Autonet = 88456848122761, -- the surgical table (tools/models/autonet.py)
}

-- Compound pieces (tools/models/compound.py): hideout wall panels tile along the generated wall parts,
-- a gate frame stands over the breach panel, and the raid arena's walls, pillars and gate get shells.
Assets.Compound = {
	WallPanel = 90340909566537, -- 10 wide, 9 tall
	GateFrame = 77590307627537,
	ArenaWall = 133068520008602, -- 22 wide, 28 tall
	ArenaPillar = 119840636382667,
	RaidGate = 113137125539955,
	PodWall = 80397059980222, -- 10 wide, 24 tall: the prologue room
}

-- The Front's faction bases (tools/models/base.py): bunker shell (hollow, door toward the grid), flagpole
-- (the Cloth_Flag part is recoloured per faction) and the locker terminal that opens the recruit app.
Assets.Base = {
	Bunker = 136798841516301,
	Flag = 107773178165946,
	Locker = 134349168785650,
}

-- Worn gear (tools/models/worn.py, common/WornGear.lua): armor and cybernetics welded onto limbs, keyed
-- by item id. Limb "UpperLeg" goes on both legs.
Assets.Worn = {
	ScavHelm = { Id = 91709410827611, Limb = "Head" },
	PlatedHelm = { Id = 92859674573572, Limb = "Head" },
	ArcHood = { Id = 94718008402702, Limb = "Head" },
	Helmet = { Id = 73112723341170, Limb = "Head" },
	ScrapVest = { Id = 77827178367213, Limb = "UpperTorso" },
	RiotPlate = { Id = 101619565204054, Limb = "UpperTorso" },
	ConduitHarness = { Id = 96609756104129, Limb = "UpperTorso" },
	FlakVest = { Id = 91405959496523, Limb = "UpperTorso" },
	SteelPlate = { Id = 88180546853294, Limb = "UpperTorso" },
	ScrapGreaves = { Id = 78063481367635, Limb = "UpperLeg" },
	ServoGreaves = { Id = 127667007495817, Limb = "UpperLeg" },
	PlatedGreaves = { Id = 114276638981555, Limb = "UpperLeg" },
	ReflexOptic = { Id = 131871131352328, Limb = "Head" },
	TargetingLens = { Id = 134076533137550, Limb = "Head" },
	ServoArm = { Id = 99881854714921, Limb = "LeftLowerArm" },
	ArcGauntlet = { Id = 110756870292079, Limb = "LeftLowerArm" },
	NeuralCore = { Id = 114038010201506, Limb = "UpperTorso" },
	OverclockCore = { Id = 128521678913563, Limb = "UpperTorso" },
}

-- Loot containers and the Neural Net terminal shell (tools/models/loot.py): meshes ride inside the lootable
-- part / terminal body, which turn invisible. Loot.Spawn picks by label unless opts.Mesh names one.
-- The frontier kit (tools/models/frontier.py -> server/Frontier.lua chunk builders). Scaled in place
-- with Model:ScaleTo; every one falls back to generated parts when it fails to load.
Assets.Frontier = {
	Pines = { 86931525679075, 102181580722002 },
	Broad = { 118149284913287, 119659381534889 },
	Dead = 119621361762950,
	Rocks = { 111265177841833, 140444535345632, 134157307263818 },
	Tent = 104315577608755,
	Dome = 96122589720724,
	Tower = 113544321911035,
}

-- The megacity's industrial kit (tools/models/industry.py; server/Megacity.lua scales each to its size and
-- falls back to parts): reference sizes stack 120 tall, tank r 12, cooling tower 100, pylon 60, furnace 70,
-- junk pile 50 across, giant tree ~80.
Assets.Industry = {
	Smokestack = 91996696462457,
	Tank = 94737113348664,
	CoolingTower = 120574514699824,
	Pylon = 103018100926114,
	BlastFurnace = 139847981405246,
	JunkPile = 134638718630153,
	GiantTree = 73270702440116,
}

Assets.Loot = {
	CrateA = 78934395572516, -- supply / cache crate
	CrateB = 113006907986222, -- vault cache, glowing lock
	Stash = 89614557187725, -- remains, spoils, salvage
	Terminal = 89747249693777,
}

-- Inventory icons (tools/models/icons.py) for items without a world mesh; weapons and worn gear use their
-- own models. Assets.IconFor(itemId) picks the right one. The server clones them into ReplicatedStorage.Icons.
Assets.Icons = {
	ArcCell = 120885267934580,
	Battery = 115726961795602,
	BreachingCharge = 78652282720972,
	Cloth = 71682467205868,
	FramePack = 72903198857313,
	Glass = 88875630377470,
	Medkit = 130060699441477,
	Pipe = 116871910672691,
	PipeGrenade = 78385289938011,
	Powder = 114655843816962,
	Ration = 95737291663305,
	Rucksack = 131663879854883,
	Satchel = 133696132290653,
	Scrap = 94763134290357,
	SheetMetal = 136803820316386,
	SignPlating = 89360434017768,
	Wire = 125102654490358,
	-- skill chips and the data shard (round 5's builds)
	ArcChip = 96512009169159,
	BreathChip = 136294879286078,
	DataShard = 134178248095851,
	FocusChip = 113756703815108,
	HookChip = 88075906839763,
	MirrorChip = 77929234287906,
	TrailChip = 75352436383240,
}
-- Endeavor's long guns are built from components in the hand; in the pack they show a whole model
Assets.Icons.Carbine = Assets.GunKit.M4A1
Assets.Icons.CarbineSD = Assets.GunKit.CarbineSD
Assets.Icons.AK47 = Assets.GunKit.AK47
Assets.Icons.M1Garand = Assets.GunKit.M1Garand

function Assets.IconFor(itemId)
	if Assets.Icons[itemId] then
		return Assets.Icons[itemId]
	end
	if Assets.Weapons[itemId] then
		return Assets.Weapons[itemId].Id
	end
	if Assets.Worn[itemId] then
		return Assets.Worn[itemId].Id
	end
	return nil
end

-- Roblox drops Blender material colours on import, so every part is named "<Part>_<Material>"
-- and the material is applied from this table when the model is loaded.
Assets.Materials = {
	Steel = { Color = Color3.fromRGB(80, 82, 88), Material = Enum.Material.Metal },
	Coyote = { Color = Color3.fromRGB(166, 138, 106), Material = Enum.Material.Metal },
	G10 = { Color = Color3.fromRGB(197, 184, 162), Material = Enum.Material.SmoothPlastic },
	DarkMetal = { Color = Color3.fromRGB(42, 42, 46), Material = Enum.Material.Metal },
	-- plain Metal: Roblox's CorrodedMetal texture is a coarse orange camouflage that read as blotches on worn plates
	Rust = { Color = Color3.fromRGB(84, 52, 36), Material = Enum.Material.Metal },
	Housing = { Color = Color3.fromRGB(46, 46, 50), Material = Enum.Material.Metal },
	Lens = { Color = Color3.fromRGB(255, 220, 140), Material = Enum.Material.Neon, Light = Color3.fromRGB(255, 220, 150) },
	Wood = { Color = Color3.fromRGB(110, 78, 44), Material = Enum.Material.WoodPlanks },
	OldWood = { Color = Color3.fromRGB(78, 62, 42), Material = Enum.Material.WoodPlanks },
	Paint = { Color = Color3.fromRGB(140, 42, 36), Material = Enum.Material.Metal },
	SignGreen = { Color = Color3.fromRGB(26, 108, 56), Material = Enum.Material.Metal },
	SignWhite = { Color = Color3.fromRGB(218, 218, 205), Material = Enum.Material.SmoothPlastic },
	Glass = { Color = Color3.fromRGB(120, 170, 205), Material = Enum.Material.Glass, Transparency = 0.45 },
	Neon = { Color = Color3.fromRGB(0, 200, 245), Material = Enum.Material.Neon, Light = Color3.fromRGB(0, 200, 255) },
	NeonPink = { Color = Color3.fromRGB(245, 50, 155), Material = Enum.Material.Neon, Light = Color3.fromRGB(255, 60, 160) },
	Concrete = { Color = Color3.fromRGB(102, 102, 108), Material = Enum.Material.Concrete },
	Tyre = { Color = Color3.fromRGB(22, 22, 22), Material = Enum.Material.Rubber },
	Chainlink = { Color = Color3.fromRGB(102, 108, 115), Material = Enum.Material.DiamondPlate, Transparency = 0.35 },
	Burnt = { Color = Color3.fromRGB(32, 26, 24), Material = Enum.Material.Slate },
	Screen = { Color = Color3.fromRGB(14, 80, 115), Material = Enum.Material.Neon, Light = Color3.fromRGB(30, 150, 230) },
	-- characters
	Hood = { Color = Color3.fromRGB(41, 38, 43), Material = Enum.Material.Fabric },
	Jacket = { Color = Color3.fromRGB(61, 51, 43), Material = Enum.Material.Fabric },
	Cloth = { Color = Color3.fromRGB(51, 48, 46), Material = Enum.Material.Fabric },
	Grip = { Color = Color3.fromRGB(32, 30, 28), Material = Enum.Material.Rubber },
	Bandage = { Color = Color3.fromRGB(168, 153, 128), Material = Enum.Material.Fabric },
	Skin = { Color = Color3.fromRGB(158, 122, 97), Material = Enum.Material.SmoothPlastic },
	Boot = { Color = Color3.fromRGB(26, 23, 23), Material = Enum.Material.Leather },
	Goggle = { Color = Color3.fromRGB(255, 115, 38), Material = Enum.Material.Neon, Light = Color3.fromRGB(255, 120, 40) },
	Strap = { Color = Color3.fromRGB(31, 28, 26), Material = Enum.Material.Leather },
	Plate = { Color = Color3.fromRGB(71, 76, 84), Material = Enum.Material.DiamondPlate },
	ArcCoil = { Color = Color3.fromRGB(25, 204, 255), Material = Enum.Material.Neon, Light = Color3.fromRGB(40, 200, 255) },
	Chrome = { Color = Color3.fromRGB(140, 145, 158), Material = Enum.Material.Metal },
	WardenRed = { Color = Color3.fromRGB(140, 20, 36), Material = Enum.Material.Fabric },
	Visor = { Color = Color3.fromRGB(255, 25, 25), Material = Enum.Material.Neon, Light = Color3.fromRGB(255, 40, 40) },
	Coat = { Color = Color3.fromRGB(33, 31, 38), Material = Enum.Material.Fabric },
	Sandbag = { Color = Color3.fromRGB(150, 132, 92), Material = Enum.Material.Fabric },
	-- the frontier kit
	Bark = { Color = Color3.fromRGB(78, 56, 38), Material = Enum.Material.Wood },
	DeadBark = { Color = Color3.fromRGB(70, 62, 56), Material = Enum.Material.Wood },
	Needle = { Color = Color3.fromRGB(42, 88, 46), Material = Enum.Material.Grass },
	Leaf = { Color = Color3.fromRGB(72, 124, 56), Material = Enum.Material.Grass },
	LeafDark = { Color = Color3.fromRGB(46, 92, 66), Material = Enum.Material.Grass },
	Stone = { Color = Color3.fromRGB(102, 100, 104), Material = Enum.Material.Slate },
	StoneDark = { Color = Color3.fromRGB(70, 68, 76), Material = Enum.Material.Slate },
	Frame = { Color = Color3.fromRGB(218, 212, 198), Material = Enum.Material.Metal },
	DomeGlass = { Color = Color3.fromRGB(180, 230, 220), Material = Enum.Material.Glass, Transparency = 0.5 },
	SolarGlass = { Color = Color3.fromRGB(26, 46, 90), Material = Enum.Material.Glass },
	SandbagDark = { Color = Color3.fromRGB(112, 96, 62), Material = Enum.Material.Fabric },
	Char = { Color = Color3.fromRGB(28, 26, 25), Material = Enum.Material.CorrodedMetal },
	Olive = { Color = Color3.fromRGB(70, 78, 46), Material = Enum.Material.Metal },
	Rubber = { Color = Color3.fromRGB(23, 23, 26), Material = Enum.Material.Rubber },
	-- the industrial kit (NoCollide: lattices, canopies and roots never become a solid hull)
	TankPaint = { Color = Color3.fromRGB(158, 153, 140), Material = Enum.Material.CorrodedMetal },
	Cooling = { Color = Color3.fromRGB(150, 146, 138), Material = Enum.Material.Concrete },
	Lattice = { Color = Color3.fromRGB(86, 88, 96), Material = Enum.Material.Metal, NoCollide = true },
	Insulator = { Color = Color3.fromRGB(128, 76, 52), Material = Enum.Material.Glass, NoCollide = true },
	Canopy = { Color = Color3.fromRGB(66, 128, 56), Material = Enum.Material.Grass, NoCollide = true },
	RootBark = { Color = Color3.fromRGB(70, 52, 36), Material = Enum.Material.Wood, NoCollide = true },
	Moss = { Color = Color3.fromRGB(70, 110, 52), Material = Enum.Material.Grass },
	-- the Conduit body (server/Body.lua recolours these per life)
	Proxy = { Color = Color3.fromRGB(34, 33, 36), Material = Enum.Material.Fabric }, -- the plain limbs under a skinned body
	ConduitJacket = { Color = Color3.fromRGB(44, 46, 54), Material = Enum.Material.Fabric },
	ConduitTrim = { Color = Color3.fromRGB(0, 215, 255), Material = Enum.Material.Neon },
	ConduitVisor = { Color = Color3.fromRGB(0, 215, 255), Material = Enum.Material.Neon, Light = Color3.fromRGB(0, 215, 255) },
	-- buildings
	DarkConcrete = { Color = Color3.fromRGB(44, 44, 51), Material = Enum.Material.Concrete },
	Panel = { Color = Color3.fromRGB(66, 69, 84), Material = Enum.Material.Metal },
	Brick = { Color = Color3.fromRGB(97, 61, 43), Material = Enum.Material.Brick },
	GlassDark = { Color = Color3.fromRGB(20, 26, 36), Material = Enum.Material.Glass, Transparency = 0.15 },
	GlassCorp = { Color = Color3.fromRGB(26, 46, 66), Material = Enum.Material.Glass, Transparency = 0.2 },
	GlassLit = { Color = Color3.fromRGB(217, 191, 115), Material = Enum.Material.Neon },
	NeonAmber = { Color = Color3.fromRGB(255, 158, 38), Material = Enum.Material.Neon, Light = Color3.fromRGB(255, 170, 60) },
	NeonRed = { Color = Color3.fromRGB(255, 30, 30), Material = Enum.Material.Neon, Light = Color3.fromRGB(255, 50, 50) },
	SootBrick = { Color = Color3.fromRGB(58, 42, 36), Material = Enum.Material.Brick },
	Plaster = { Color = Color3.fromRGB(158, 148, 128), Material = Enum.Material.Concrete },
	RoofTile = { Color = Color3.fromRGB(120, 64, 48), Material = Enum.Material.Slate },
	Canvas = { Color = Color3.fromRGB(92, 97, 76), Material = Enum.Material.Fabric },
	Mattress = { Color = Color3.fromRGB(140, 128, 108), Material = Enum.Material.Fabric },
	Yellow = { Color = Color3.fromRGB(178, 152, 38), Material = Enum.Material.Metal },
	White = { Color = Color3.fromRGB(216, 222, 224), Material = Enum.Material.SmoothPlastic },
	Ember = { Color = Color3.fromRGB(255, 115, 25), Material = Enum.Material.Neon, Light = Color3.fromRGB(255, 120, 30) },
	Red = { Color = Color3.fromRGB(178, 30, 30), Material = Enum.Material.SmoothPlastic },
	Hazard = { Color = Color3.fromRGB(216, 166, 26), Material = Enum.Material.Metal },
	Flag = { Color = Color3.fromRGB(220, 220, 220), Material = Enum.Material.Fabric },
	Copper = { Color = Color3.fromRGB(184, 108, 50), Material = Enum.Material.Metal },
	-- chip and shard icons: circuit board, die, contacts, and each chip's lit band
	Board = { Color = Color3.fromRGB(13, 41, 26), Material = Enum.Material.SmoothPlastic },
	Die = { Color = Color3.fromRGB(15, 15, 18), Material = Enum.Material.SmoothPlastic },
	Gold = { Color = Color3.fromRGB(199, 153, 56), Material = Enum.Material.Metal },
	ChipFocus = { Color = Color3.fromRGB(242, 217, 51), Material = Enum.Material.Neon },
	ChipHook = { Color = Color3.fromRGB(217, 77, 26), Material = Enum.Material.Neon },
	ChipTrail = { Color = Color3.fromRGB(153, 51, 230), Material = Enum.Material.Neon },
	ChipBreath = { Color = Color3.fromRGB(77, 217, 128), Material = Enum.Material.Neon },
	ChipMirror = { Color = Color3.fromRGB(204, 217, 230), Material = Enum.Material.Neon },
	ChipArc = { Color = Color3.fromRGB(25, 204, 255), Material = Enum.Material.Neon },
	Powder = { Color = Color3.fromRGB(52, 52, 58), Material = Enum.Material.Fabric },
	Rubble = { Color = Color3.fromRGB(84, 82, 79), Material = Enum.Material.Concrete },
	-- round 11 buildings: half-drawn blinds in dark windows, tar roofs
	Blind = { Color = Color3.fromRGB(140, 133, 115), Material = Enum.Material.Fabric },
	Roof = { Color = Color3.fromRGB(56, 56, 59), Material = Enum.Material.Asphalt },
	-- the street pass (props.py v2, clutter.py): car paints gone dull, dead lamps, bin bags, cardboard
	CarBlue = { Color = Color3.fromRGB(46, 66, 92), Material = Enum.Material.Metal },
	CarCream = { Color = Color3.fromRGB(168, 158, 132), Material = Enum.Material.Metal },
	CarGrey = { Color = Color3.fromRGB(82, 84, 86), Material = Enum.Material.Metal },
	Primer = { Color = Color3.fromRGB(96, 96, 92), Material = Enum.Material.Metal },
	LensDead = { Color = Color3.fromRGB(150, 140, 120), Material = Enum.Material.Glass, Transparency = 0.2 },
	Bag = { Color = Color3.fromRGB(22, 22, 25), Material = Enum.Material.SmoothPlastic },
	Cardboard = { Color = Color3.fromRGB(140, 108, 72), Material = Enum.Material.Cardboard },
	-- the Front's calcified clone bodies (tools/models/front_world.py): pale mineral, darker in the folds
	Calcified = { Color = Color3.fromRGB(184, 176, 160), Material = Enum.Material.Limestone },
	CalcifiedDark = { Color = Color3.fromRGB(122, 116, 106), Material = Enum.Material.Limestone },
	BrickDark = { Color = Color3.fromRGB(70, 44, 36), Material = Enum.Material.Brick },
}

-- The material library (tools/textures, 2026-11-11; cloth, leather, plate, flesh and the car panels calmed on 2026-12-10): tileable PBR surfaces uploaded as swatch models. A MeshPart
-- named "<Part>_<Name>" gets a clone of that SurfaceAppearance (common/SurfaceLibrary.lua sets Assets.SurfaceFor
-- on the server). Tile = studs per repeat; tools/models/lib.py TILE uses the same numbers for the models' UVs.
-- Material/Color below only matter for footsteps, physics and the distant flat look.
Assets.Surfaces = {
	CarBody = { Id = 75702910031173, Tile = 8, Material = Enum.Material.Metal, Color = Color3.fromRGB(150, 152, 150) },
	CarLivery = { Id = 116620802787548, Tile = 8, Material = Enum.Material.Metal, Color = Color3.fromRGB(150, 40, 30) },
	CarPanel = { Id = 121399130546874, Tile = 6, Material = Enum.Material.SmoothPlastic, Color = Color3.fromRGB(175, 178, 170) },
	CarFloor = { Id = 88553596592079, Tile = 4, Material = Enum.Material.Rubber, Color = Color3.fromRGB(50, 52, 55) },
	Moquette = { Id = 109459531229513, Tile = 2.5, Material = Enum.Material.Fabric, Color = Color3.fromRGB(30, 40, 70) },
	SeatShell = { Id = 130611573346001, Tile = 4, Material = Enum.Material.Plastic, Color = Color3.fromRGB(55, 62, 70) },
	Stainless = { Id = 126723016442124, Tile = 3, Material = Enum.Material.Metal, Color = Color3.fromRGB(190, 192, 195) },
	Underframe = { Id = 104170739046483, Tile = 6, Material = Enum.Material.CorrodedMetal, Color = Color3.fromRGB(40, 38, 36) },
	Gunmetal = { Id = 133151523706642, Tile = 1.5, Material = Enum.Material.Metal, Color = Color3.fromRGB(45, 46, 48) },
	Polymer = { Id = 87067715821488, Tile = 1, Material = Enum.Material.Plastic, Color = Color3.fromRGB(30, 30, 32) },
	Waxcloth = { Id = 73801931702571, Tile = 2.5, Material = Enum.Material.Fabric, Color = Color3.fromRGB(45, 47, 40) },
	HideLeather = { Id = 112453876881112, Tile = 1.5, Material = Enum.Material.Leather, Color = Color3.fromRGB(50, 36, 28) },
	CarTrim = { Id = 103176090278211, Tile = 4, Material = Enum.Material.Metal, Color = Color3.fromRGB(30, 32, 34) },
	-- characters (tools/models/figure.py). Base = the texture's mean brightness (linear): these are pale, neutral
	-- textures made to be tinted per character (Assets.Tint), so one cloth dresses everybody.
	Techcloth = { Id = 84831289466326, Tile = 2, Material = Enum.Material.Fabric, Color = Color3.fromRGB(120, 120, 120), Base = 0.42 },
	Twill = { Id = 120638649748300, Tile = 1.5, Material = Enum.Material.Fabric, Color = Color3.fromRGB(110, 110, 112), Base = 0.36 },
	Gauze = { Id = 127201213170627, Tile = 1.2, Material = Enum.Material.Fabric, Color = Color3.fromRGB(150, 140, 120), Base = 0.45 },
	PlateSteel = { Id = 71369950904371, Tile = 2, Material = Enum.Material.Metal, Color = Color3.fromRGB(120, 120, 122), Base = 0.40 },
	-- printed matter (tools/textures/streetbill.py): posters, shop and street signs, graffiti. One atlas; meshes carry
	-- UVs on a single cell, so it is never box-mapped (no Tile).
	Streetbill = { Id = 96913435295840, Material = Enum.Material.SmoothPlastic, Color = Color3.fromRGB(255, 255, 255) },
	Flesh = { Id = 82690410050469, Tile = 2, Material = Enum.Material.SmoothPlastic, Color = Color3.fromRGB(168, 153, 145), Base = 0.485 }, -- the clone body (tinted)
}
-- The first-person camera's image (shared/BodyCam.lua; tools/textures/bodycam.py): tiled grain and the lens's dark edges
-- pre-rendered shots played as pictures (tools/models/render_flipbook.py, tools/textures/flipbook_upload.py)
Assets.Flipbook = { Opening = { 122068498345274, 125285803890830, 133498272608824, 89065510390582, 123484672968363, 104896002762030, 84884353898544, 83588108438455, 135138540494735, 131176919287974, 70846635284913, 124894330413889, 124291716552964, 111362619252757, 100802010387772, 95297152872782, 75286003796092, 96189321546033, 82196510152697, 131343051126487, 118183940296953, 96007631356822, 117944544882066, 102849784148692, 115304752325064, 113865919067939, 121424359434102, 138711110119103, 118240926412429, 118180890603346, 121388957686459, 115278483541118, 115923363547794, 85379707448118, 131440229293982, 138299747820384, 100530362213540, 79120164580782, 72689831827614, 125395537539573, 115396165463298, 120853877106463, 108388113591891, 140395557574547, 75332006140499, 115143389426324, 87879660294817, 120549947914174 } }
Assets.BodyCam = { Grain = 94676677624728, Vignette = 92891686091655, Glare = 129784199598033 }
-- The ruined city's weather and grime pictures (tools/textures/weather.py -> tools/textures/weather.json): wall and
-- ground stains, moss, a lit sign's streak on wet ground, paper for the wind.
Assets.Weather = { Damp = 119744095152295, Grime = 77080939218843, Litter = 118393268278404, MossGround = 135155512915541, MossWall = 121552622636627, Oil = 129293514407556, Rust = 95540497420542, Soot = 81488471082284, Streak = 77706546375478, Water = 115273781916915 }
Assets.SurfaceFor = nil -- function(name) -> SurfaceAppearance template; set by common/SurfaceLibrary on the server

-- Colours a part that wears a library texture. `color` is the look wanted; a neutral texture (Surfaces[name].Base)
-- is multiplied up or down to reach it, any other texture is simply tinted by it.
function Assets.Tint(part, color)
	local name = part.Name:match("_(%w+)$")
	local spec = name and Assets.Surfaces[name]
	part.Color = color
	local surface = part:FindFirstChildOfClass("SurfaceAppearance")
	if not surface then
		return
	end
	local tint = color
	if spec and spec.Base then
		local function lin(c)
			return if c <= 0.04045 then c / 12.92 else ((c + 0.055) / 1.055) ^ 2.4
		end
		local function srgb(c)
			c = math.clamp(c, 0, 1)
			return if c <= 0.0031308 then c * 12.92 else 1.055 * c ^ (1 / 2.4) - 0.055
		end
		tint = Color3.new(srgb(lin(color.R) / spec.Base), srgb(lin(color.G) / spec.Base), srgb(lin(color.B) / spec.Base))
	end
	pcall(function()
		surface.Color = tint
	end)
end

-- Applies the named material to every part of a loaded model.
function Assets.Dress(model)
	for _, part in model:GetDescendants() do
		if part:IsA("BasePart") then
			local matName = part.Name:match("_(%w+)$")
			local spec = matName and (Assets.Materials[matName] or Assets.Surfaces[matName])
			local surface = matName and Assets.Surfaces[matName] and Assets.SurfaceFor and part:IsA("MeshPart") and Assets.SurfaceFor(matName)
			if surface and not part:FindFirstChildOfClass("SurfaceAppearance") then
				surface:Clone().Parent = part
			end
			if spec then
				part.Color = spec.Color
				part.Material = spec.Material
				part.Transparency = spec.Transparency or 0
				if spec.NoCollide then
					part.CanCollide = false
				end
				if spec.Light and not part:FindFirstChildOfClass("PointLight") then
					local light = Instance.new("PointLight")
					light.Color, light.Range, light.Brightness = spec.Light, 16, 1
					light.Parent = part
				end
			end
		end
	end
end

-- Picks a building for a district style whose height is within [minH, maxH]; collapsed ones
-- are chosen with probability `collapseChance`. Returns the entry or nil.
function Assets.PickBuilding(style, minH, maxH, collapseChance, rng)
	local kit = Assets.Buildings[style]
	if not kit then
		return nil
	end
	local wantCollapsed = (rng and rng:NextNumber() or math.random()) < collapseChance
	local pool, fallback = {}, {}
	for _, entry in kit do
		if entry.Id ~= 0 then
			if entry.Collapsed == wantCollapsed then
				if entry.Height >= minH * 0.7 and entry.Height <= maxH * 1.3 then
					table.insert(pool, entry)
				end
				table.insert(fallback, entry)
			end
		end
	end
	if #pool == 0 then
		pool = fallback
	end
	if #pool == 0 then
		return nil
	end
	return pool[(rng and rng:NextInteger(1, #pool)) or math.random(#pool)]
end

-- Picks a random condition's asset id for a prop, or nil.
function Assets.PickProp(propId, rng)
	local set = Assets.Props[propId]
	if not set then
		return nil
	end
	local ids = {}
	for _, cond in { "A", "B", "C", "D", "E", "F" } do
		if set[cond] and set[cond] ~= 0 then
			table.insert(ids, set[cond])
		end
	end
	if #ids == 0 then
		return nil
	end
	return ids[(rng and rng:NextInteger(1, #ids)) or math.random(#ids)]
end

return Assets
