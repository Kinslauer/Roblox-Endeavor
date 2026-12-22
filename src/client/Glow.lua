-- Neon at a bearable brightness (Andy, 2026-12-22, of a clip of the arena and the city at night: "all the neon is too
-- bright"). Under Future lighting a Neon part glows by its colour, and at full colour every lit window, sign, pad and
-- strip blew out into the bloom. Every Neon part in the world is shown here at Config.Glow.Scale of the colour the
-- server gave it; when the server changes that colour (a lamp shot out, a gate lit) the new colour is scaled again,
-- and a part that stops being Neon gets its own colour back. Client only: nothing about the part changes for anyone
-- else, or for the server's light checks.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Config"))

local Glow = {}

local shown = setmetatable({}, { __mode = "k" }) -- part -> { own = Color3, set = Color3 }

local function scaled(c)
	local k = Config.Glow.Scale
	return Color3.new(c.R * k, c.G * k, c.B * k)
end

local function apply(part)
	local entry = shown[part]
	if part.Material == Enum.Material.Neon then
		if entry and part.Color == entry.set then return end
		local own = part.Color
		local set = scaled(own)
		shown[part] = { own = own, set = set }
		part.Color = set
	elseif entry then
		shown[part] = nil
		if part.Color == entry.set then part.Color = entry.own end
	end
end

local function watch(inst)
	if not inst:IsA("BasePart") or inst:GetAttribute("GlowFull") then return end
	if inst.Material == Enum.Material.Neon then apply(inst) end
	inst:GetPropertyChangedSignal("Color"):Connect(function() apply(inst) end)
	inst:GetPropertyChangedSignal("Material"):Connect(function() apply(inst) end)
end

function Glow.Scaled(c) return scaled(c) end

function Glow.Start()
	if not (Config.Glow and Config.Glow.Scale and Config.Glow.Scale < 1) then return end
	task.defer(function()
		for _, d in workspace:GetDescendants() do
			watch(d)
		end
	end)
	workspace.DescendantAdded:Connect(watch)
end

return Glow
