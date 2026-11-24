-- Stands in for ProfileStore in the smoke tests (no DataStores in the mock). Same calls PlayerData makes.
-- Keeps saved data per key across sessions, so a test can end a session and start it again.
local PS = { IsClosing = false, IsCriticalState = false, Saved = {}, Saves = 0 }
local function signal()
	local s = { fns = {} }
	function s:Connect(fn)
		table.insert(self.fns, fn)
		return { Disconnect = function() end }
	end
	function s:Fire(...)
		for _, fn in self.fns do
			fn(...)
		end
	end
	return s
end
PS.OnError, PS.OnCriticalToggle, PS.OnOverwrite = signal(), signal(), signal()
local function deepCopy(v)
	if type(v) ~= "table" then return v end
	local c = {}
	for a, b in v do
		c[a] = deepCopy(b)
	end
	return c
end
local function reconcile(data, template)
	for k, v in template do
		if data[k] == nil then
			data[k] = deepCopy(v) -- like the real ProfileStore: nested tables are never shared
		elseif type(v) == "table" and type(data[k]) == "table" then
			reconcile(data[k], v)
		end
	end
end
function PS.New(name, template)
	local store = { Name = name }
	local open = {}
	function store:StartSessionAsync(key, params)
		assert(type(key) == "string" and #key > 0 and #key <= 50, "bad profile key")
		if open[key] then error("Profile " .. key .. " is already loaded in this session") end
		if params and params.Cancel and params.Cancel() then return nil end
		local saved = PS.Saved[name .. "/" .. key]
		local profile = { Key = key, Data = saved and deepCopy(saved) or deepCopy(template), UserIds = {}, OnSessionEnd = signal(), active = true }
		function profile:Reconcile() reconcile(self.Data, template) end
		function profile:IsActive() return self.active end
		function profile:AddUserId(id) table.insert(self.UserIds, id) end
		function profile:Save()
			PS.Saves += 1
			PS.Saved[name .. "/" .. key] = deepCopy(self.Data)
		end
		function profile:EndSession()
			if self.active then
				self:Save()
				self.active = false
				open[key] = nil
				self.OnSessionEnd:Fire()
			end
		end
		open[key] = profile
		return profile
	end
	return store
end
return PS
