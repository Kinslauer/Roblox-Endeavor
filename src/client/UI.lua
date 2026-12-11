-- The interface kit: one look for every screen, shared by the client's modules (Main, Stealth, Intro).
-- Flat near-black plates with a hairline edge and corner ticks, wide caps for titles, a condensed face for
-- text, mono for machine text and numbers. One accent (brass; the darker military look, 2026-12-11), amber for warnings, red for harm.
-- Nothing here explains anything: it only draws.
local TweenService = game:GetService("TweenService")

local Kit = {}

-- The darker military look (owner, 2026-12-11, on the UI card: "Darker military"): olive-black plates, a worn
-- stencil face for titles, bone text, one brass accent; amber warns, oxide red harms. LowLight keeps its own cyan.
Kit.Theme = {
	Panel = Color3.fromRGB(14, 15, 12), PanelAlt = Color3.fromRGB(27, 29, 23), Line = Color3.fromRGB(62, 66, 52),
	Text = Color3.fromRGB(218, 212, 192), Dim = Color3.fromRGB(140, 136, 116), Faint = Color3.fromRGB(86, 86, 72),
	Accent = Color3.fromRGB(198, 164, 88), Warn = Color3.fromRGB(222, 150, 52), Harm = Color3.fromRGB(190, 64, 48), Good = Color3.fromRGB(124, 162, 92),
	Button = Color3.fromRGB(34, 36, 29),
	Title = Enum.Font.Oswald, Body = Enum.Font.TitilliumWeb, Mono = Enum.Font.RobotoMono, Bold = Enum.Font.GothamBold,
	PanelAlpha = 0.1, Radius = 1,
}
local UI = Kit.Theme

local root -- the ScreenGui things parent to by default

-- Set by Main: takes one of its old scrolling panels into the field kit screen (client/Screen) without its chrome.
Kit.Embed = nil :: ((frame: any, parent: any) -> ())?

-- One scale for the whole screen (owner, 2026-11-12: "either low resolution or too small to read"). Everything is
-- drawn for a screen Kit.DesignHeight pixels tall and a UIScale grows it to the real one, so text is the same share
-- of the screen on a laptop and on a 4K monitor, and is drawn at the real resolution. Code that turns real pixels
-- (the mouse, AbsolutePosition) into offsets inside a scaled layer divides by Kit.Scale().
Kit.DesignHeight, Kit.DesignWidth, Kit.MaxScale = 680, 1150, 2.6
local scale = 1
local scaled = {} -- UIScale instances that follow the screen

local function measure()
	local cam = workspace.CurrentCamera
	local size = cam and cam.ViewportSize
	if typeof(size) ~= "Vector2" or size.Y <= 0 then
		return 1
	end
	return math.clamp(math.min(size.Y / Kit.DesignHeight, size.X / Kit.DesignWidth), 1, Kit.MaxScale)
end

function Kit.Scale()
	return scale
end

-- Puts a screen layer (a ScreenGui) on the shared scale.
function Kit.Attach(layer)
	local u = Instance.new("UIScale")
	u.Name = "KitScale"
	u.Scale = scale
	u.Parent = layer
	table.insert(scaled, u)
	return u
end

-- A BillboardGui is its own layer and is sized in pixels: grow it and everything in it once, after it is built.
function Kit.Board(board)
	local k = scale
	if k == 1 then
		return board
	end
	local function grow(u)
		return UDim2.new(u.X.Scale, u.X.Offset * k, u.Y.Scale, u.Y.Offset * k)
	end
	board.Size = grow(board.Size)
	for _, d in board:GetDescendants() do
		if d:IsA("GuiObject") then
			d.Size, d.Position = grow(d.Size), grow(d.Position)
			if (d:IsA("TextLabel") or d:IsA("TextButton")) and not d.TextScaled then
				d.TextSize = math.floor(d.TextSize * k + 0.5)
			end
		elseif d:IsA("UIStroke") then
			d.Thickness *= k
		end
	end
	return board
end

function Kit.Init(gui)
	root = gui
	scale = measure()
	Kit.Attach(gui)
	local function refresh()
		scale = measure()
		for _, u in scaled do
			u.Scale = scale
		end
	end
	local cam = workspace.CurrentCamera
	if cam then
		pcall(function()
			cam:GetPropertyChangedSignal("ViewportSize"):Connect(refresh)
		end)
	end
	task.delay(1, refresh) -- the viewport is often not its final size on the first frame
end

function Kit.corner(inst, r)
	if not inst:FindFirstChildOfClass("UICorner") then
		local c = Instance.new("UICorner")
		c.CornerRadius = UDim.new(0, r or UI.Radius)
		c.Parent = inst
	end
end

function Kit.stroke(inst, color, transparency, thickness)
	if not inst:FindFirstChildOfClass("UIStroke") then
		local st = Instance.new("UIStroke")
		st.Color, st.Transparency, st.Thickness = color or UI.Line, transparency or 0, thickness or 1
		st.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
		st.Parent = inst
	end
end

function Kit.make(class, props, parent)
	local inst = Instance.new(class)
	for k, v in props do
		inst[k] = v
	end
	inst.Parent = parent or root
	return inst
end

function Kit.label(props)
	props.BackgroundTransparency = props.BackgroundTransparency or 1
	props.TextColor3 = props.TextColor3 or UI.Text
	props.Font = props.Font or UI.Body
	props.TextSize = props.TextSize or 16
	local parent = props.Parent
	props.Parent = nil
	return Kit.make("TextLabel", props, parent)
end

-- Four small corner ticks on a plate (the kit's signature).
function Kit.ticks(frame, color, length)
	length = length or 10
	color = color or UI.Accent
	local z = (frame.ZIndex or 1) + 1
	for _, c in { { 0, 0 }, { 1, 0 }, { 0, 1 }, { 1, 1 } } do
		local ax, ay = c[1], c[2]
		Kit.make("Frame", { Name = "Tick", Size = UDim2.fromOffset(length, 1), AnchorPoint = Vector2.new(ax, ay), Position = UDim2.new(ax, 0, ay, 0), BackgroundColor3 = color, BorderSizePixel = 0, ZIndex = z }, frame)
		Kit.make("Frame", { Name = "Tick", Size = UDim2.fromOffset(1, length), AnchorPoint = Vector2.new(ax, ay), Position = UDim2.new(ax, 0, ay, 0), BackgroundColor3 = color, BorderSizePixel = 0, ZIndex = z }, frame)
	end
end

-- A flat plate: dark, hairline edge, corner ticks.
function Kit.plate(props, parent)
	props.BackgroundColor3 = props.BackgroundColor3 or UI.Panel
	props.BackgroundTransparency = props.BackgroundTransparency or UI.PanelAlpha
	props.BorderSizePixel = 0
	local frame = Kit.make("Frame", props, parent)
	Kit.stroke(frame, UI.Line, 0.35)
	Kit.ticks(frame)
	return frame
end

-- A thin gauge: returns the fill (size it with Kit.fill).
function Kit.gauge(parent, position, size, color, back)
	local track = Kit.make("Frame", { Size = size, Position = position, BackgroundColor3 = back or Color3.new(0, 0, 0), BackgroundTransparency = 0.45, BorderSizePixel = 0, ClipsDescendants = true }, parent)
	local fill = Kit.make("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = color, BorderSizePixel = 0 }, track)
	return fill, track
end

function Kit.tween(inst, seconds, props, style, direction)
	local t = TweenService:Create(inst, TweenInfo.new(seconds, style or Enum.EasingStyle.Quad, direction or Enum.EasingDirection.Out), props)
	t:Play()
	return t
end

-- Wide-spaced capitals ("E N D E A V O R"): the kit's way of saying a name.
function Kit.spaced(text, gap)
	local out = {}
	for ch in string.gmatch(string.upper(text), ".") do
		table.insert(out, ch)
	end
	return table.concat(out, string.rep(" ", gap or 1))
end

-- A key cap with a word beside it ("[X] TAKEDOWN" without the brackets).
function Kit.keyHint(parent, key, word, position)
	local holder = Kit.make("Frame", { Size = UDim2.fromOffset(200, 26), Position = position or UDim2.new(), BackgroundTransparency = 1 }, parent)
	local cap = Kit.make("TextLabel", { Size = UDim2.fromOffset(24, 24), BackgroundColor3 = UI.Panel, BackgroundTransparency = 0.1, Text = key, Font = UI.Bold, TextSize = 14, TextColor3 = UI.Text, BorderSizePixel = 0 }, holder)
	Kit.corner(cap, 3)
	Kit.stroke(cap, UI.Accent, 0.2)
	local text = Kit.label({ Size = UDim2.new(1, -32, 1, 0), Position = UDim2.fromOffset(32, 0), Text = word, Font = UI.Title, TextSize = 12, TextXAlignment = Enum.TextXAlignment.Left, Parent = holder })
	Kit.make("UIStroke", { Color = Color3.new(0, 0, 0), Transparency = 0.4, Thickness = 1 }, text)
	return holder, cap, text
end

return Kit
