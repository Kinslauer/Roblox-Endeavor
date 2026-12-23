-- The field kit screen (owner, 2026-12-10: "i want the inventory/ UI and menus reworked next"; his card answers:
-- everything, the pack first; one screen with tabs; the pack full screen with the gear on the body, the pack and
-- the container; a darker military look; crafting on its own tab; 3D pictures of the real models; a right-click
-- menu plus drag; the world dimmed and blurred behind; the HUD kept minimal).
--
-- One full-screen layer with a tab strip: PACK (worn gear | pack grid | container, ground or vault, and the item
-- card), CRAFT (every recipe with what it needs and what you have) and BODY (attributes and the loadout). Main keeps
-- the grids and their drag and drop (drawGridInto, endDrag); this module owns the layout, the worn slots, the item
-- card, the right-click menu, the crafting list and the item pictures. Main hands its old panels in with Host.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Cybernetics = require(Shared:WaitForChild("Cybernetics"))
local Items = require(Shared:WaitForChild("Items"))
local Remotes = require(Shared:WaitForChild("Remotes"))
local Kit = require(script.Parent:WaitForChild("UI"))

local UI = Kit.Theme
local make, label = Kit.make, Kit.label
local player = Players.LocalPlayer

local Screen = {}
Screen.Tabs = { "Pack", "Craft", "Body" }
Screen.Keys = { Pack = "TAB", Craft = "", Body = "J / L" }
Screen.Tab = "Pack"
Screen.Shown = nil :: ((tab: string) -> ())? -- Main: told each time a tab is shown
Screen.Elements = {} :: { [string]: any } -- for tests
Screen.Root = nil :: any -- the full-screen layer
Screen.PackColumn = nil :: any -- where the pack grid goes
Screen.VaultPage = nil :: any -- the vault grid's page beside the pack
Screen.Ground = nil :: any -- drop here to drop
Screen.SideShown = "Nearby"

local deps -- { describe(item), cameraDirection(), state() -> { Inventory, Equipped, Armor, Cyber, Grid, Condition, Upgrades } }
local root, pages, tabButtons = nil, {}, {}
local addTabButton, page -- (below, with the tabs)
local slotFrames = {} -- [slotKey] = frame
local card -- the item card: { view holder, name, body }
local menu -- the open right-click menu frame
local slotDrag -- { slot, ghost }
local ground: any, sideTabs: { [string]: any }, sidePages: { [string]: any } = nil, {}, {}
local craftList

-- ===== pictures of the real models =====
-- The item's model (ReplicatedStorage.Icons, filled by server/IconLibrary: guns assembled from their parts, worn
-- gear and weapons from their own uploads) seen side on: the longest side across the picture, the next one up,
-- the camera along the thinnest, turned a little so it reads as an object, lit from above and in front.
function Screen.Icon(parent, itemId, _count, opts)
	local folder = ReplicatedStorage:FindFirstChild("Icons")
	local template = folder and folder:FindFirstChild(itemId)
	if not template then return nil end
	opts = opts or {}
	local view = make("ViewportFrame", {
		Name = "Picture",
		Size = UDim2.fromScale(1, 1),
		BackgroundTransparency = 1,
		Ambient = Color3.fromRGB(96, 94, 86),
		LightColor = Color3.fromRGB(255, 244, 226),
		LightDirection = Vector3.new(-0.5, -1, -0.7),
	}, parent)
	local world = Instance.new("WorldModel")
	world.Parent = view
	local model = template:Clone()
	local ok, cf, size = pcall(function() return model:GetBoundingBox() end)
	if not ok or typeof(cf) ~= "CFrame" or typeof(size) ~= "Vector3" then
		model.Parent = world
		return view
	end
	pcall(function()
		model:PivotTo(cf:Inverse() * model:GetPivot()) -- the box's own axes become the world's, its middle the origin
	end)
	model.Parent = world
	local axes = {
		{ n = size.X, v = Vector3.xAxis },
		{ n = size.Y, v = Vector3.yAxis },
		{ n = size.Z, v = Vector3.zAxis },
	}
	table.sort(axes, function(a, b) return a.n > b.n end)
	local long, mid, thin = axes[1], axes[2], axes[3]
	local right, up = long.v, mid.v
	local back = right:Cross(up)
	local aspect = 1
	local abs = parent.AbsoluteSize
	if typeof(abs) == "Vector2" and abs.Y > 0 then aspect = abs.X / abs.Y end
	local fov = 30
	local t = math.tan(math.rad(fov) / 2)
	local fill = opts.Fill or 0.82
	local dist = math.max(long.n / 2 / (aspect * t * fill), mid.n / 2 / (t * fill)) + thin.n / 2
	local base = CFrame.fromMatrix(back * dist, right, up)
	local turn = CFrame.fromAxisAngle(up, math.rad(opts.Yaw or 18)) * CFrame.fromAxisAngle(right, math.rad(opts.Pitch or -14))
	local camera = Instance.new("Camera")
	camera.FieldOfView = fov
	camera.CFrame = turn * base
	camera.Parent = view
	view.CurrentCamera = camera
	return view
end

-- ===== small builders =====
local function hex(c) return ("%02X%02X%02X"):format(math.floor(c.R * 255 + 0.5), math.floor(c.G * 255 + 0.5), math.floor(c.B * 255 + 0.5)) end

local function box(props, parent)
	props.BackgroundColor3 = props.BackgroundColor3 or UI.Panel
	props.BackgroundTransparency = props.BackgroundTransparency or 0.08
	props.BorderSizePixel = 0
	local f = make("Frame", props, parent)
	Kit.stroke(f, UI.Line, 0.25)
	return f
end

local function heading(parent, text, y)
	local h = label({
		Name = "Heading",
		Size = UDim2.new(1, -16, 0, 20),
		Position = UDim2.fromOffset(8, y or 4),
		Text = string.upper(text),
		Font = UI.Title,
		TextSize = 13,
		TextColor3 = UI.Dim,
		TextXAlignment = Enum.TextXAlignment.Left,
		Parent = parent,
	})
	make("Frame", { Size = UDim2.new(1, -16, 0, 1), Position = UDim2.fromOffset(8, (y or 4) + 21), BackgroundColor3 = UI.Line, BorderSizePixel = 0 }, parent)
	make("Frame", { Size = UDim2.fromOffset(16, 1), Position = UDim2.fromOffset(8, (y or 4) + 21), BackgroundColor3 = UI.Accent, BorderSizePixel = 0 }, parent)
	return h
end

local function button(parent, text, props, fn)
	props.Text = string.upper(text)
	props.BackgroundColor3 = props.BackgroundColor3 or UI.Button
	props.TextColor3 = props.TextColor3 or UI.Text
	props.Font = props.Font or UI.Bold
	props.TextSize = props.TextSize or 12
	props.BorderSizePixel = 0
	props.AutoButtonColor = false
	local b = make("TextButton", props, parent)
	Kit.stroke(b, UI.Line, 0.1)
	if fn then b.Activated:Connect(fn) end
	return b
end

local function inside(frame, pos)
	if not (frame and frame.Parent and frame.Visible) then return false end
	local at, ext = frame.AbsolutePosition, frame.AbsoluteSize
	if typeof(at) ~= "Vector2" or typeof(ext) ~= "Vector2" then return false end
	return pos.X >= at.X and pos.Y >= at.Y and pos.X <= at.X + ext.X and pos.Y <= at.Y + ext.Y
end

local function state() return deps and deps.state() or {} end

-- ===== the right-click menu =====
function Screen.CloseMenu()
	if menu then
		menu:Destroy()
		menu = nil
	end
end

-- choices: { { text, fn, danger? } }
local function openMenu(title, choices, pos)
	Screen.CloseMenu()
	if #choices == 0 then return end
	local k = Kit.Scale()
	local w = 168
	menu = box({
		Name = "ItemMenu",
		Size = UDim2.fromOffset(w, 26 + #choices * 28),
		Position = UDim2.fromOffset(pos.X / k + 4, pos.Y / k + 4),
		ZIndex = 80,
		BackgroundColor3 = UI.PanelAlt,
		BackgroundTransparency = 0,
	}, root.Parent)
	label({
		Size = UDim2.new(1, -12, 0, 22),
		Position = UDim2.fromOffset(8, 2),
		Text = string.upper(title),
		Font = UI.Title,
		TextSize = 11,
		TextColor3 = UI.Accent,
		TextXAlignment = Enum.TextXAlignment.Left,
		TextTruncate = Enum.TextTruncate.AtEnd,
		ZIndex = 81,
		Parent = menu,
	})
	for i, c in choices do
		button(menu, c.text, {
			Size = UDim2.new(1, -8, 0, 25),
			Position = UDim2.fromOffset(4, 24 + (i - 1) * 28),
			ZIndex = 81,
			TextXAlignment = Enum.TextXAlignment.Left,
			BackgroundColor3 = if c.danger then Color3.fromRGB(58, 30, 24) else UI.Button,
		}, function()
			Screen.CloseMenu()
			c.fn()
		end)
	end
	Screen.Elements.Menu = menu
	return menu
end

-- What a stack can do, by where it is: the pack (use, equip, wear, load, rip in at an Autonet, drop), an open
-- container (take) or the vault (take one, take all).
function Screen.Choices(item, index, source, ctx)
	local s = state()
	local id, def = item.Id, Items.Defs[item.Id]
	local out = {}
	if not def then return out end
	if source == "container" then
		table.insert(out, { text = "Take", fn = function() Remotes.ContainerTake:FireServer(ctx and ctx.key, index) end })
		return out
	elseif source == "vault" then
		table.insert(out, { text = "Take one", fn = function() Remotes.VaultTake:FireServer(id, 1) end })
		if item.Count > 1 then table.insert(out, { text = "Take all", fn = function() Remotes.VaultTake:FireServer(id, item.Count) end }) end
		return out
	end
	local armor, cyber = s.Armor or {}, s.Cyber or {}
	if def.Type == "Consumable" then
		table.insert(out, {
			text = if def.Throwable then "Throw" elseif def.Plantable then "Plant" else "Use",
			fn = function() Remotes.UseItem:FireServer(id, deps and deps.cameraDirection()) end,
		})
	elseif def.Flashlight then
		table.insert(out, { text = "Clip on", fn = function() Remotes.Light:FireServer("Clip") end }) -- worn on the chest (server/Flashlight)
	elseif def.Type == "Ammo" and def.Caliber then
		table.insert(out, { text = "Load next", fn = function() Remotes.UseItem:FireServer(id) end })
	elseif def.Type == "Weapon" then
		local held = s.Equipped == id
		table.insert(out, {
			text = if held then "Put away" else "Equip",
			fn = function()
				if held then
					Remotes.Unequip:FireServer("Weapon")
				else
					Remotes.EquipItem:FireServer(id)
				end
			end,
		})
	elseif def.Type == "Armor" then
		local worn = armor[def.Slot] == id
		table.insert(out, {
			text = if worn then "Take off" else "Wear",
			fn = function()
				if worn then
					Remotes.Unequip:FireServer(def.Slot)
				else
					Remotes.EquipItem:FireServer(id)
				end
			end,
		})
	elseif def.Type == "Pack" then
		local grid = s.Grid or {}
		if grid.Pack == id then
			table.insert(out, { text = "Take off", fn = function() Remotes.Unequip:FireServer("Pack") end })
		else
			table.insert(out, { text = "Wear", fn = function() Remotes.EquipItem:FireServer(id) end })
		end
	elseif def.Type == "Cybernetic" and player:GetAttribute("AtAutonet") then
		local slots = Cybernetics.SlotsFor(Cybernetics.Pieces[id])
		local paired = #slots > 1
		for _, slot in slots do
			local side = if paired then " " .. string.lower(Cybernetics.Label[slot]) else ""
			if cyber[slot] == id then
				table.insert(out, { text = "Rip out" .. side, danger = true, fn = function() Remotes.Autonet:FireServer("Out", slot) end })
			elseif Cybernetics.Fitted(cyber, id) < ((s.Inventory or {})[id] or 0) then
				table.insert(out, { text = "Rip in" .. side, fn = function() Remotes.Autonet:FireServer("In", id, slot) end })
			end
		end
	end
	if ctx and ctx.vault then table.insert(out, { text = "Store", fn = function() Remotes.VaultPut:FireServer(id, item.Count) end }) end
	table.insert(out, { text = "Drop", danger = true, fn = function() Remotes.DropItem:FireServer(index) end })
	if item.Count > 1 then table.insert(out, { text = "Drop one", danger = true, fn = function() Remotes.DropItem:FireServer(index, 1) end }) end
	return out
end

function Screen.Menu(item, index, source, pos, ctx)
	local def = Items.Defs[item.Id]
	return openMenu(def and def.Name or item.Id, Screen.Choices(item, index, source, ctx), pos)
end

-- ===== the item card =====
function Screen.Show(item)
	if not card then return end
	for _, c in card.view:GetChildren() do
		c:Destroy()
	end
	if not item then
		card.name.Text, card.body.Text = "", ""
		card.frame.Visible = false
		return
	end
	card.frame.Visible = true
	local def = Items.Defs[item.Id]
	card.name.Text = string.upper(def and def.Name or item.Id)
	local text = deps and deps.describe(item) or ""
	card.body.Text = text:gsub("^[^\n]*\n?", "", 1) -- the first line repeats the name
	if not Screen.Icon(card.view, item.Id, item.Count, { Fill = 0.9 }) then
		label({ Size = UDim2.fromScale(1, 1), Text = def and def.Name or item.Id, TextColor3 = UI.Faint, Font = UI.Title, TextSize = 14, Parent = card.view })
	end
end

-- ===== worn gear =====
local SLOTS = {
	{ Key = "Weapon", Label = "In hand" },
	{ Key = "Second", Label = "Carried" },
	{ Key = "Head", Label = "Head" },
	{ Key = "Chest", Label = "Chest" },
	{ Key = "Legs", Label = "Legs" },
	{ Key = "Rig", Label = "Rig" },
	{ Key = "Belt", Label = "Belt" },
	{ Key = "Cloak", Label = "Cloak" },
	{ Key = "Pack", Label = "Pack" },
}
Screen.Slots = SLOTS

local function slotItem(key)
	local s = state()
	if key == "Weapon" then
		return if s.Equipped and s.Equipped ~= "Fists" then s.Equipped else nil
	elseif key == "Second" then
		local char = player.Character
		local id = char and char:GetAttribute("Second")
		return if type(id) == "string" and id ~= "" then id else nil
	elseif key == "Pack" then
		local grid = s.Grid or {}
		return if grid.Pack and grid.Pack ~= "" then grid.Pack else nil
	end
	return (s.Armor or {})[key]
end
Screen.SlotItem = slotItem

-- Does an item go in this worn slot? (Weapons fit the hand and the carried mount, armour its own slot, packs the pack.)
function Screen.Fits(key, itemId)
	local def = Items.Defs[itemId]
	if not def then return false end
	if key == "Weapon" or key == "Second" then
		return def.Type == "Weapon"
	elseif key == "Pack" then
		return def.Type == "Pack"
	end
	return def.Type == "Armor" and def.Slot == key
end

local function slotChoices(key)
	local out = {}
	if key == "Weapon" then
		table.insert(out, { text = "Put away", fn = function() Remotes.Unequip:FireServer("Weapon") end })
		if slotItem("Second") then table.insert(out, { text = "Swap (1)", fn = function() Remotes.Swap:FireServer() end }) end
	elseif key == "Second" then
		table.insert(out, { text = "Take in hand (1)", fn = function() Remotes.Swap:FireServer() end })
	elseif key == "Pack" then
		table.insert(out, { text = "Take off", fn = function() Remotes.Unequip:FireServer("Pack") end })
	else
		table.insert(out, { text = "Take off", fn = function() Remotes.Unequip:FireServer(key) end })
	end
	return out
end

local function unequipFromSlot(key)
	if key == "Weapon" then
		Remotes.Unequip:FireServer("Weapon")
	elseif key == "Pack" then
		Remotes.Unequip:FireServer("Pack")
	elseif key ~= "Second" then
		Remotes.Unequip:FireServer(key)
	end
end

local function drawSlots()
	local s = state()
	for _, slot in SLOTS do
		local f = slotFrames[slot.Key]
		if f then
			local id = slotItem(slot.Key)
			local pic = f:FindFirstChild("Pic")
			if f:GetAttribute("Shows") ~= (id or "") then
				f:SetAttribute("Shows", id or "")
				for _, c in pic:GetChildren() do
					c:Destroy()
				end
				if id then
					if not Screen.Icon(pic, id, 1) then
						label({
							Size = UDim2.fromScale(1, 1),
							Text = Items.Defs[id] and Items.Defs[id].Name or id,
							TextColor3 = UI.Text,
							TextWrapped = true,
							TextSize = 12,
							Parent = pic,
						})
					end
				end
			end
			local name = f:FindFirstChild("ItemName")
			local cond = id and (s.Condition or {})[id]
			name.Text = if id
				then string.upper(Items.Defs[id] and Items.Defs[id].Name or id) .. (if cond and cond < 100 then ("  %d%%"):format(cond) else "")
				else "-"
			name.TextColor3 = if id then (if cond and cond <= 25 then UI.Harm else UI.Text) else UI.Faint
		end
	end
	-- the implants (ripped in and out only at an Autonet): a list, not slots you can drag to
	local list = Screen.Elements.Implants
	if list then
		local parts = {}
		for _, slot in Cybernetics.Slots do
			local id = (s.Cyber or {})[slot]
			if id then table.insert(parts, ("%s  %s"):format(string.upper(Cybernetics.Label[slot]), Items.Defs[id] and Items.Defs[id].Name or id)) end
		end
		list.Text = if #parts > 0 then table.concat(parts, "\n") else "FLESH"
	end
end

-- ===== crafting =====
local function drawCraft()
	if not craftList then return end
	for _, c in craftList:GetChildren() do
		if c:IsA("Frame") then c:Destroy() end
	end
	local inv = state().Inventory or {}
	local ids = {}
	for id in Items.Recipes do
		table.insert(ids, id)
	end
	table.sort(ids, function(a, b)
		local ra, rb = Items.Recipes[a], Items.Recipes[b]
		local na, nb = Items.Defs[ra.Output] and Items.Defs[ra.Output].Name or a, Items.Defs[rb.Output] and Items.Defs[rb.Output].Name or b
		return na < nb
	end)
	for order, recipeId in ids do
		local recipe = Items.Recipes[recipeId]
		local out = Items.Defs[recipe.Output]
		local can, parts = true, {}
		for id, n in recipe.Inputs do
			local have = inv[id] or 0
			can = can and have >= n
			table.insert(
				parts,
				('<font color="#%s">%s  %d/%d</font>'):format(
					hex(if have >= n then UI.Text else UI.Harm),
					string.upper(Items.Defs[id] and Items.Defs[id].Name or id),
					have,
					n
				)
			)
		end
		local row = box({ Name = "Recipe", Size = UDim2.new(1, -12, 0, 62), LayoutOrder = order, BackgroundColor3 = UI.PanelAlt }, craftList)
		local pic = make(
			"Frame",
			{ Name = "Pic", Size = UDim2.fromOffset(80, 54), Position = UDim2.fromOffset(4, 4), BackgroundColor3 = UI.Panel, BorderSizePixel = 0 },
			row
		)
		Screen.Icon(pic, recipe.Output, recipe.Count or 1)
		label({
			Size = UDim2.new(1, -220, 0, 22),
			Position = UDim2.fromOffset(94, 4),
			Text = string.upper(out and out.Name or recipe.Output) .. (if (recipe.Count or 1) > 1 then ("  x%d"):format(recipe.Count) else ""),
			Font = UI.Title,
			TextSize = 13,
			TextXAlignment = Enum.TextXAlignment.Left,
			TextColor3 = if can then UI.Text else UI.Dim,
			Parent = row,
		})
		label({
			Size = UDim2.new(1, -220, 0, 30),
			Position = UDim2.fromOffset(94, 26),
			Text = table.concat(parts, "   "),
			RichText = true,
			Font = UI.Mono,
			TextSize = 12,
			TextXAlignment = Enum.TextXAlignment.Left,
			TextYAlignment = Enum.TextYAlignment.Top,
			TextWrapped = true,
			TextColor3 = UI.Dim,
			Parent = row,
		})
		button(row, "Craft", {
			Name = "Craft",
			Size = UDim2.fromOffset(100, 30),
			Position = UDim2.new(1, -110, 0.5, -15),
			BackgroundColor3 = if can then Color3.fromRGB(58, 66, 40) else UI.Button,
			TextColor3 = if can then UI.Text else UI.Faint,
		}, function() Remotes.Craft:FireServer(recipeId) end)
	end
end

-- ===== the frame =====
local function showTab(name)
	Screen.Tab = name
	for tab, page in pages do
		page.Visible = tab == name
	end
	for tab, b in tabButtons do
		local on = tab == name
		b.BackgroundColor3 = if on then UI.PanelAlt else UI.Panel
		b.TextColor3 = if on then UI.Text else UI.Dim
		local bar = b:FindFirstChild("Under")
		if bar then bar.Visible = on end
	end
	Screen.CloseMenu()
	if name == "Craft" then drawCraft() end
	if Screen.Shown then Screen.Shown(name) end
end

function Screen.Open(tab)
	if not root then return end
	showTab(tab or Screen.Tab)
	root.Visible = true
	Screen.Update()
end

function Screen.Close()
	if root then root.Visible = false end
	Screen.CloseMenu()
end

-- The same key again closes the screen; another tab's key moves to it.
function Screen.Toggle(tab)
	if root and root.Visible and (tab == nil or Screen.Tab == tab) then
		Screen.Close()
	else
		Screen.Open(tab)
	end
end

function Screen.IsOpen() return root ~= nil and root.Visible end

function Screen.Update()
	if not root then return end
	local s = state()
	local grid = s.Grid or {}
	local weight, carry = grid.Weight or 0, grid.Carry or 0
	local w = Screen.Elements.Weight
	if w then
		w.Text = ("LOAD  %.1f / %d KG%s"):format(weight, carry, if weight > carry then "  OVERWEIGHT" else "")
		w.TextColor3 = if weight > carry then UI.Harm else UI.Dim
	end
	drawSlots()
	if root.Visible and Screen.Tab == "Craft" then drawCraft() end
end

-- Puts one of Main's old scrolling panels into a place on the screen (Kit.Embed takes its chrome and dimming).
function Screen.Host(frame, where)
	local parent = ({ Pack = Screen.PackColumn, Side = sidePages.Nearby, Attributes = Screen.Elements.BodyLeft, Loadout = Screen.Elements.BodyRight })[where]
	if parent and Kit.Embed then Kit.Embed(frame, parent) end
	if where == "Side" then
		-- with nothing open beside you, the side shows the ground to drop things on
		local function sync() ground.Visible = not frame.Visible end
		frame:GetPropertyChangedSignal("Visible"):Connect(sync)
		sync()
	end
end

function Screen.SlotAt(pos)
	if not Screen.IsOpen() or Screen.Tab ~= "Pack" then return nil end
	for key, f in slotFrames do
		if inside(f, pos) then return key end
	end
	return nil
end

function Screen.GroundAt(pos) return Screen.IsOpen() and Screen.Tab == "Pack" and inside(ground, pos) end

function Screen.PackAt(pos) return Screen.IsOpen() and Screen.Tab == "Pack" and inside(Screen.PackColumn, pos) end

-- the side column's own tabs: what is near (an open container, else the ground) and the vault
function Screen.Side(name)
	for n, p in sidePages do
		p.Visible = n == name
	end
	for n, b in sideTabs do
		b.TextColor3 = if n == name then UI.Text else UI.Dim
		b.BackgroundColor3 = if n == name then UI.PanelAlt else UI.Panel
	end
	Screen.SideShown = name
end

function Screen.VaultReady(on)
	if sideTabs.Vault then
		sideTabs.Vault.Visible = on
		if not on and Screen.SideShown == "Vault" then Screen.Side("Nearby") end
	end
end

-- ===== tabs =====
local tabStrip -- the strip the tab buttons sit in
local hiddenTabs = {} -- tabs that only show while their place is open (the computer, the market)
local TAB_W = 108

local function layoutTabs()
	local x = 6
	for _, tab in Screen.Tabs do
		local b = tabButtons[tab]
		if b then
			b.Visible = not hiddenTabs[tab]
			if b.Visible then
				b.Position = UDim2.fromOffset(x, 4)
				x += TAB_W + 6
			end
		end
	end
end

addTabButton = function(tab)
	local b = button(tabStrip, tab, { Name = "Tab" .. tab, Size = UDim2.fromOffset(TAB_W, 30), Font = UI.Title, TextSize = 14 }, function() showTab(tab) end)
	make(
		"Frame",
		{ Name = "Under", Size = UDim2.new(1, 0, 0, 2), Position = UDim2.new(0, 0, 1, -2), BackgroundColor3 = UI.Accent, BorderSizePixel = 0, Visible = false },
		b
	)
	local key = Screen.Keys[tab] or ""
	if key ~= "" then
		label({
			Size = UDim2.new(1, -8, 0, 12),
			Position = UDim2.fromOffset(4, 0),
			Text = key,
			Font = UI.Mono,
			TextSize = 9,
			TextColor3 = UI.Faint,
			TextXAlignment = Enum.TextXAlignment.Right,
			Parent = b,
		})
	end
	tabButtons[tab] = b
	layoutTabs()
	return b
end

page = function(name)
	local p = make(
		"Frame",
		{ Name = "Page" .. name, Size = UDim2.new(1, -24, 1, -64), Position = UDim2.fromOffset(12, 54), BackgroundTransparency = 1, Visible = false },
		root
	)
	pages[name] = p
	return p
end

-- A tab that holds one of Main's old panels whole (the hideout, the recruit app, the computer, the market). hidden:
-- the tab only shows while ShowTab(name, true) says its place is open.
function Screen.AddTab(name, key, frame, hidden)
	if not root or pages[name] then return end
	table.insert(Screen.Tabs, name)
	Screen.Keys[name] = key or ""
	hiddenTabs[name] = hidden or nil
	local holder = box({ Name = name, Size = UDim2.fromScale(1, 1), BackgroundColor3 = UI.Panel }, page(name))
	addTabButton(name)
	if Kit.Embed then Kit.Embed(frame, holder) end
end

function Screen.ShowTab(name, on)
	hiddenTabs[name] = (not on) or nil
	layoutTabs()
	if not on and Screen.Tab == name then
		if root and root.Visible then Screen.Close() end
		Screen.Tab = "Pack"
	end
end

function Screen.Init(layer, dependencies)
	deps = dependencies
	root = layer
	root.Name = "FieldKit"
	root.BackgroundColor3 = Color3.fromRGB(6, 7, 5)
	root.BackgroundTransparency = 0.18
	pcall(function()
		root.ScrollingEnabled = false
		root.ScrollBarThickness = 0
	end)
	for _, c in root:GetChildren() do
		if c:IsA("UIListLayout") or c:IsA("UIPadding") then c:Destroy() end
	end
	root.ZIndex = 2
	Screen.Root = root

	-- the tab strip
	local strip = box({ Name = "Strip", Size = UDim2.new(1, -24, 0, 38), Position = UDim2.fromOffset(12, 10), BackgroundColor3 = UI.Panel }, root)
	tabStrip = strip
	for _, tab in Screen.Tabs do
		addTabButton(tab)
	end
	Screen.Elements.Weight = label({
		Name = "Weight",
		Size = UDim2.fromOffset(260, 30),
		Position = UDim2.new(1, -400, 0, 4),
		Text = "",
		Font = UI.Mono,
		TextSize = 13,
		TextColor3 = UI.Dim,
		TextXAlignment = Enum.TextXAlignment.Right,
		Parent = strip,
	})
	button(strip, "Close  [Tab]", { Name = "Close", Size = UDim2.fromOffset(120, 30), Position = UDim2.new(1, -126, 0, 4), TextColor3 = UI.Dim }, Screen.Close)

	-- PACK: worn | pack | side + card
	local pack = page("Pack")
	local left = box({ Name = "Worn", Size = UDim2.new(0.25, -8, 1, 0), BackgroundColor3 = UI.Panel }, pack)
	heading(left, "Worn")
	local slotsHolder =
		make("Frame", { Name = "Slots", Size = UDim2.new(1, -16, 1, -150), Position = UDim2.fromOffset(8, 32), BackgroundTransparency = 1 }, left)
	make("UIGridLayout", { CellSize = UDim2.new(0.5, -4, 0, 70), CellPadding = UDim2.fromOffset(8, 6), SortOrder = Enum.SortOrder.LayoutOrder }, slotsHolder)
	for i, slot in SLOTS do
		local f = box({ Name = "Slot" .. slot.Key, LayoutOrder = i, BackgroundColor3 = UI.PanelAlt }, slotsHolder)
		label({
			Size = UDim2.new(1, -8, 0, 14),
			Position = UDim2.fromOffset(5, 2),
			Text = string.upper(slot.Label),
			Font = UI.Mono,
			TextSize = 9,
			TextColor3 = UI.Faint,
			TextXAlignment = Enum.TextXAlignment.Left,
			ZIndex = 3,
			Parent = f,
		})
		make("Frame", { Name = "Pic", Size = UDim2.new(1, -8, 1, -30), Position = UDim2.fromOffset(4, 13), BackgroundTransparency = 1 }, f)
		label({
			Name = "ItemName",
			Size = UDim2.new(1, -8, 0, 14),
			Position = UDim2.new(0, 4, 1, -16),
			Text = "-",
			Font = UI.Body,
			TextSize = 11,
			TextColor3 = UI.Faint,
			TextTruncate = Enum.TextTruncate.AtEnd,
			Parent = f,
		})
		local hit = make("TextButton", { Name = "Hit", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Text = "", ZIndex = 4 }, f)
		hit.MouseEnter:Connect(function()
			local id = slotItem(slot.Key)
			if id and not slotDrag then Screen.Show({ Id = id, Count = 1 }) end
		end)
		hit.InputBegan:Connect(function(input)
			local id = slotItem(slot.Key)
			if not id then return end
			if input.UserInputType == Enum.UserInputType.MouseButton2 then
				openMenu(Items.Defs[id] and Items.Defs[id].Name or id, slotChoices(slot.Key), input.Position)
			elseif input.UserInputType == Enum.UserInputType.MouseButton1 and slot.Key ~= "Second" then
				local k = Kit.Scale()
				local ghost = box({
					Name = "SlotGhost",
					Size = UDim2.fromOffset(90, 40),
					Position = UDim2.fromOffset(input.Position.X / k - 45, input.Position.Y / k - 20),
					ZIndex = 70,
					BackgroundColor3 = UI.PanelAlt,
					BackgroundTransparency = 0.3,
				}, root.Parent)
				label({
					Size = UDim2.fromScale(1, 1),
					Text = string.upper(Items.Defs[id] and Items.Defs[id].Name or id),
					TextSize = 11,
					TextWrapped = true,
					ZIndex = 71,
					Parent = ghost,
				})
				slotDrag = { slot = slot.Key, ghost = ghost }
			end
		end)
		slotFrames[slot.Key] = f
	end
	heading(left, "Implants", nil).Position = UDim2.new(0, 8, 1, -114)
	Screen.Elements.Implants = label({
		Name = "Implants",
		Size = UDim2.new(1, -16, 0, 84),
		Position = UDim2.new(0, 8, 1, -88),
		Text = "",
		Font = UI.Mono,
		TextSize = 11,
		TextColor3 = UI.Dim,
		TextXAlignment = Enum.TextXAlignment.Left,
		TextYAlignment = Enum.TextYAlignment.Top,
		TextWrapped = true,
		Parent = left,
	})

	local mid = box({ Name = "PackColumn", Size = UDim2.new(0.42, -8, 1, 0), Position = UDim2.new(0.25, 0, 0, 0), BackgroundColor3 = UI.Panel }, pack)
	Screen.PackColumn = mid

	local right = make("Frame", { Name = "SideColumn", Size = UDim2.new(0.33, 0, 1, 0), Position = UDim2.new(0.67, 0, 0, 0), BackgroundTransparency = 1 }, pack)
	local side = box({ Name = "Side", Size = UDim2.new(1, 0, 0.58, -6), BackgroundColor3 = UI.Panel }, right)
	for i, name in { "Nearby", "Vault" } do
		sideTabs[name] = button(
			side,
			name,
			{ Name = "Side" .. name, Size = UDim2.fromOffset(110, 24), Position = UDim2.fromOffset(6 + (i - 1) * 116, 6), Font = UI.Title, TextSize = 11 },
			function() Screen.Side(name) end
		)
		sidePages[name] = if name == "Vault"
			then make("ScrollingFrame", {
				Name = name,
				Size = UDim2.new(1, -8, 1, -40),
				Position = UDim2.fromOffset(4, 36),
				BackgroundTransparency = 1,
				BorderSizePixel = 0,
				Visible = false,
				CanvasSize = UDim2.new(),
				AutomaticCanvasSize = Enum.AutomaticSize.XY,
				ScrollBarThickness = 4,
				ScrollBarImageColor3 = UI.Accent,
			}, side)
			else make(
				"Frame",
				{ Name = name, Size = UDim2.new(1, -8, 1, -40), Position = UDim2.fromOffset(4, 36), BackgroundTransparency = 1, Visible = false },
				side
			)
	end
	sideTabs.Vault.Visible = false
	Screen.VaultPage = sidePages.Vault
	ground = box(
		{ Name = "Ground", Size = UDim2.new(1, -8, 1, -8), Position = UDim2.fromOffset(4, 4), BackgroundColor3 = Color3.fromRGB(20, 19, 15) },
		sidePages.Nearby
	)
	label({
		Size = UDim2.new(1, 0, 0, 20),
		Position = UDim2.new(0, 0, 0.5, -24),
		Text = "GROUND",
		Font = UI.Title,
		TextSize = 14,
		TextColor3 = UI.Faint,
		Parent = ground,
	})
	label({
		Size = UDim2.new(1, 0, 0, 20),
		Position = UDim2.new(0, 0, 0.5, 0),
		Text = "drag here to drop",
		Font = UI.Body,
		TextSize = 13,
		TextColor3 = UI.Faint,
		Parent = ground,
	})
	Screen.Ground = ground
	Screen.Side("Nearby")

	local cardFrame = box({ Name = "Card", Size = UDim2.new(1, 0, 0.42, 0), Position = UDim2.new(0, 0, 0.58, 0), BackgroundColor3 = UI.Panel }, right)
	local view = make("Frame", {
		Name = "View",
		Size = UDim2.new(1, -16, 0.5, -10),
		Position = UDim2.fromOffset(8, 8),
		BackgroundColor3 = Color3.fromRGB(18, 19, 15),
		BorderSizePixel = 0,
	}, cardFrame)
	local name = label({
		Name = "Name",
		Size = UDim2.new(1, -16, 0, 22),
		Position = UDim2.new(0, 8, 0.5, 2),
		Text = "",
		Font = UI.Title,
		TextSize = 15,
		TextColor3 = UI.Accent,
		TextXAlignment = Enum.TextXAlignment.Left,
		TextTruncate = Enum.TextTruncate.AtEnd,
		Parent = cardFrame,
	})
	local body = label({
		Name = "Body",
		Size = UDim2.new(1, -16, 0.5, -30),
		Position = UDim2.new(0, 8, 0.5, 26),
		Text = "",
		Font = UI.Mono,
		TextSize = 12,
		TextColor3 = UI.Dim,
		TextXAlignment = Enum.TextXAlignment.Left,
		TextYAlignment = Enum.TextYAlignment.Top,
		TextWrapped = true,
		Parent = cardFrame,
	})
	card = { frame = view, view = view, name = name, body = body }
	Screen.Elements.Card = card
	view.Visible = false

	-- CRAFT
	local craft = page("Craft")
	local craftBox = box({ Name = "Recipes", Size = UDim2.fromScale(1, 1), BackgroundColor3 = UI.Panel }, craft)
	heading(craftBox, "Recipes")
	craftList = make("ScrollingFrame", {
		Name = "List",
		Size = UDim2.new(1, -16, 1, -40),
		Position = UDim2.fromOffset(8, 34),
		BackgroundTransparency = 1,
		BorderSizePixel = 0,
		CanvasSize = UDim2.new(),
		AutomaticCanvasSize = Enum.AutomaticSize.Y,
		ScrollBarThickness = 4,
		ScrollBarImageColor3 = UI.Accent,
	}, craftBox)
	make("UIListLayout", { Padding = UDim.new(0, 6), SortOrder = Enum.SortOrder.LayoutOrder }, craftList)
	Screen.Elements.CraftList = craftList

	-- BODY: attributes | loadout and skills
	local bodyPage = page("Body")
	local bl = box({ Name = "Attributes", Size = UDim2.new(0.34, -8, 1, 0), BackgroundColor3 = UI.Panel }, bodyPage)
	local br = box({ Name = "Loadout", Size = UDim2.new(0.66, 0, 1, 0), Position = UDim2.new(0.34, 0, 0, 0), BackgroundColor3 = UI.Panel }, bodyPage)
	Screen.Elements.BodyLeft, Screen.Elements.BodyRight = bl, br

	-- drags that start on a worn slot end on the pack (take it off) or nowhere (nothing happens)
	UserInputService.InputChanged:Connect(function(input)
		if slotDrag and input.UserInputType == Enum.UserInputType.MouseMovement then
			local k = Kit.Scale()
			slotDrag.ghost.Position = UDim2.fromOffset(input.Position.X / k - 45, input.Position.Y / k - 20)
		end
	end)
	UserInputService.InputEnded:Connect(function(input)
		if slotDrag and input.UserInputType == Enum.UserInputType.MouseButton1 then
			local d = slotDrag
			slotDrag = nil
			d.ghost:Destroy()
			if Screen.PackAt(input.Position) then unequipFromSlot(d.slot) end
		end
	end)
	-- a click anywhere off the menu closes it
	UserInputService.InputBegan:Connect(function(input)
		if
			menu
			and (input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.MouseButton2)
			and not inside(menu, input.Position)
		then
			task.defer(function()
				if menu and not inside(menu, input.Position) then Screen.CloseMenu() end
			end)
		end
	end)
	root:GetPropertyChangedSignal("Visible"):Connect(function()
		if not root.Visible then Screen.CloseMenu() end
	end)
	player:GetAttributeChangedSignal("AtAutonet"):Connect(Screen.Update)
	showTab("Pack")
	root.Visible = false
	return Screen
end

return Screen
