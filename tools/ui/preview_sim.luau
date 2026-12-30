-- Runs the real HUD code without Studio and writes all GUI objects to JSON
local fs, luau, serde, task, process, rb = require("@lune/fs"), require("@lune/luau"), require("@lune/serde"), require("@lune/task"), require("@lune/process"), require("@lune/roblox")
local SRC = "/root/w/src/"
local scene = process.args[1] or "lobby"
local anyEnum anyEnum = setmetatable({}, { __index = function() return anyEnum end })
local Enum = setmetatable({}, { __index = function(_, k) local ok, v = pcall(function() return rb.Enum[k] end) return if ok then v else anyEnum end })
local function signal()
	local s = { list = {} }
	function s:Connect(f) table.insert(s.list, f) return { Disconnect = function() local i = table.find(s.list, f) if i then table.remove(s.list, i) end end } end
	s.Once = s.Connect
	function s:Wait() task.wait(0.01) return 0.016 end
	function s:Fire(...) for _, f in table.clone(s.list) do task.spawn(f, ...) end end
	return s
end
local GUI = { Frame = 1, TextLabel = 1, TextButton = 1, ImageLabel = 1, ImageButton = 1, ScrollingFrame = 1, CanvasGroup = 1 }
local meta = {}
local M = {}
local serial = 0
local function new(class, name)
	serial += 1
	local d = { ClassName = class, Name = name or class, kids = {}, attr = {}, sig = {}, serial = serial }
	if GUI[class] then
		d.Size, d.Position, d.AnchorPoint, d.Visible, d.ZIndex, d.LayoutOrder, d.Rotation = rb.UDim2.new(), rb.UDim2.new(), rb.Vector2.new(), true, 1, 0, 0
		d.BackgroundTransparency, d.BackgroundColor3, d.ImageTransparency, d.ImageColor3 = 0, rb.Color3.fromRGB(163, 162, 165), 0, rb.Color3.new(1, 1, 1)
		d.TextTruncate, d.TextSize, d.TextTransparency = Enum.TextTruncate.None, 14, 0
		d.ClipsDescendants, d.Text = class == "ScrollingFrame", ""
		d.AbsoluteSize, d.AbsolutePosition = rb.Vector2.new(100, 100), rb.Vector2.new()
	elseif class == "ScreenGui" then
		d.AbsoluteSize, d.Enabled = rb.Vector2.new(1280, 690), true
	elseif class == "UIScale" then d.Scale = 1
	elseif class == "UIGradient" then d.Rotation, d.Offset, d.Transparency = 0, rb.Vector2.new(), nil
	elseif class == "UIStroke" then d.Transparency = 0 end
	return setmetatable({ _d = d }, meta)
end
meta.__index = function(self, k)
	local d = rawget(self, "_d")
	if M[k] then return M[k] end
	if k == "Parent" then return d.parent end
	local v = d[k]
	if v ~= nil then return v end
	for _, c in d.kids do if c._d.Name == k then return c end end
	if k == "Activated" or string.find(k, "^Mouse") or string.find(k, "^Input") or k == "Changed" or k == "Event" or k == "OnClientEvent" or k == "PlayerAdded" or k == "PlayerRemoving" or k == "TouchMoved" then
		d[k] = signal() return d[k]
	end
	return nil
end
meta.__newindex = function(self, k, v)
	local d = self._d
	if k == "Parent" then
		if d.parent then local i = table.find(d.parent._d.kids, self) if i then table.remove(d.parent._d.kids, i) end end
		d.parent = v
		if v then table.insert(v._d.kids, self) end
		return
	end
	local changed = d[k] ~= v
	d[k] = v
	if changed and d.sig[k] then d.sig[k]:Fire() end
end
meta.__tostring = function(self) return self._d.Name end
function M:IsA(c) local n = self._d.ClassName return n == c or c == "Instance" or c == "GuiObject" and GUI[n] ~= nil or c == "GuiButton" and (n == "TextButton" or n == "ImageButton") end
function M:FindFirstChild(n, deep) for _, c in self._d.kids do if c._d.Name == n then return c end end if deep then for _, c in self:GetDescendants() do if c._d.Name == n then return c end end end return nil end
function M:WaitForChild(n) local c = self:FindFirstChild(n) while not c do task.wait() c = self:FindFirstChild(n) end return c end
function M:GetChildren() return table.clone(self._d.kids) end
function M:GetDescendants() local l = {} local function go(x) for _, c in x._d.kids do table.insert(l, c) go(c) end end go(self) return l end
function M:FindFirstChildOfClass(n) for _, c in self._d.kids do if c._d.ClassName == n then return c end end return nil end
function M:FindFirstChildWhichIsA(n, deep) for _, c in (if deep then self:GetDescendants() else self._d.kids) do if c:IsA(n) then return c end end return nil end
function M:FindFirstAncestorWhichIsA(n) local p = self._d.parent while p do if p:IsA(n) then return p end p = p._d.parent end return nil end
function M:GetAttribute(n) return self._d.attr[n] end
function M:SetAttribute(n, v) local d = self._d if d.attr[n] ~= v then d.attr[n] = v if d.sig["@" .. n] then d.sig["@" .. n]:Fire() end end end
function M:GetAttributeChangedSignal(n) local d = self._d d.sig["@" .. n] = d.sig["@" .. n] or signal() return d.sig["@" .. n] end
function M:GetPropertyChangedSignal(n) local d = self._d d.sig[n] = d.sig[n] or signal() return d.sig[n] end
function M:Destroy() self.Parent = nil end
function M:ClearAllChildren() for _, c in self:GetChildren() do c.Parent = nil end end
function M:FireServer() end
function M:Fire(...) self.Event:Fire(...) end
function M:Clone() return self end

local game = new("DataModel", "game")
local services = {}
local function service(n, t) services[n] = t return t end
local RS = service("ReplicatedStorage", new("Folder", "ReplicatedStorage")); RS.Parent = game
local Players = service("Players", new("Players", "Players"))
local player = new("Player", "Kyrylo") player.DisplayName, player.UserId = "Kyrylo", 1
local pgui = new("Folder", "PlayerGui") pgui.Parent = player
Players.LocalPlayer = player
local extra = {}
function Players:GetPlayers() return extra end
rawset(Players, "GetPlayers", function() return extra end)
table.insert(extra, player)
local steps, stepped = {}, signal()
service("RunService", { RenderStepped = stepped, Heartbeat = signal(), PreRender = signal(), IsStudio = function() return true end, IsServer = function() return false end, IsClient = function() return true end, BindToRenderStep = function(_, n, p, f) steps[n] = f end, UnbindFromRenderStep = function() end })
service("TweenService", { Create = function(_, o, i, goal) return { Play = function() for k, v in goal do o[k] = v end end, Completed = signal(), Cancel = function() end } end })
service("UserInputService", { TouchEnabled = process.args[2] == "touch", KeyboardEnabled = process.args[2] ~= "touch", InputBegan = signal(), InputEnded = signal(), TouchMoved = signal(), GetFocusedTextBox = function() end })
service("GuiService", {}) service("StarterGui", { SetCoreGuiEnabled = function() end })
service("EncodingService", { Base64Decode = function(_, b) return b end, DecompressBuffer = function(_, b) return b end })
local shot = 0
service("AssetService", { CreateEditableImage = function(_, o)
	shot += 1
	local pic = { file = "img" .. shot, Destroy = function() end }
	function pic.WritePixelsBuffer(_, _, size, b) fs.writeFile("/root/hud/sim/" .. pic.file .. ".raw", b) fs.writeFile("/root/hud/sim/" .. pic.file .. ".txt", size.X .. " " .. size.Y) end
	return pic
end })
rawset(game, "GetService", function(_, n) return services[n] or (function() local x = new("Service", n) x.PromptGamePassPurchaseFinished = signal() x.PromptProductPurchaseFinished = signal() services[n] = x return x end)() end)
local workspace = new("Workspace", "workspace") workspace.CurrentCamera = { CFrame = rb.CFrame.new(), ViewportSize = rb.Vector2.new(1280, 690) }
rawset(workspace, "GetServerTimeNow", function() return os.clock() + 1000 end)

local function module(path, name, parent, class) local m = new(class or "ModuleScript", name) m.file = path m.Parent = parent return m end
local cache = {}
local env
local function run(m)
	local code = fs.readFile(m.file)
	local e = table.clone(env) e.script = m
	return luau.load(luau.compile(code), { debugName = m._d.Name, environment = e })()
end
local function req(m)
	if m.value ~= nil then return m.value end
	if cache[m] == nil then cache[m] = run(m) end
	return cache[m]
end
local function b64(s) return s end
env = {}
for k, v in { Content = { fromObject = function(o) return o end }, game = game, workspace = workspace, require = req, task = task, warn = warn, print = print, Enum = Enum, Color3 = rb.Color3, UDim2 = rb.UDim2, UDim = rb.UDim, Vector2 = rb.Vector2, Vector3 = rb.Vector3, CFrame = rb.CFrame, Rect = rb.Rect, ColorSequence = { new = function(a, b) if typeof(a) == "Color3" then return rb.ColorSequence.new({ rb.ColorSequenceKeypoint.new(0, a), rb.ColorSequenceKeypoint.new(1, b or a) }) end return rb.ColorSequence.new(a) end }, ColorSequenceKeypoint = rb.ColorSequenceKeypoint, NumberSequence = { new = function(a, b) if type(a) == "number" then return rb.NumberSequence.new({ rb.NumberSequenceKeypoint.new(0, a), rb.NumberSequenceKeypoint.new(1, if b == nil then a else b) }) end return rb.NumberSequence.new(a) end }, NumberSequenceKeypoint = rb.NumberSequenceKeypoint, NumberRange = rb.NumberRange, Font = rb.Font, Region3 = rb.Region3, Instance = { new = function(c, p) local i = new(c) if p then i.Parent = p end return i end }, TweenInfo = { new = function(...) return { ... } end }, Random = { new = function() return { NextNumber = function(_, a, b) return a or 0 end, NextInteger = function(_, a) return a end } end } } do env[k] = v end
for _, n in { "math", "string", "table", "os", "buffer", "bit32", "coroutine", "utf8", "pairs", "ipairs", "next", "select", "type", "tostring", "tonumber", "pcall", "xpcall", "error", "assert", "setmetatable", "getmetatable", "rawget", "rawset", "rawequal", "rawlen", "unpack" } do
	env[n] = ({ math = math, string = string, table = table, os = os, buffer = buffer, bit32 = bit32, coroutine = coroutine, utf8 = utf8, pairs = pairs, ipairs = ipairs, next = next, select = select, type = type, tostring = tostring, tonumber = tonumber, pcall = pcall, xpcall = xpcall, error = error, assert = assert, setmetatable = setmetatable, getmetatable = getmetatable, rawget = rawget, rawset = rawset, rawequal = rawequal, rawlen = rawlen, unpack = unpack })[n]
end
env.typeof = function(v) local t = rb.Instance and typeof(v) or type(v) return if type(v) == "table" and getmetatable(v) == meta then "Instance" else t end

-- the tree of scripts
local client = new("Folder", "Client") client.Parent = game
local UI = new("Folder", "UI") UI.Parent = client
for _, f in fs.readDir(SRC .. "client/UI") do module(SRC .. "client/UI/" .. f, (string.gsub(f, "%.luau$", "")), UI) end
for _, f in { "Shot", "Hud.client", "Minimap.client", "Match.client", "Avatar", "Sounds" } do module(SRC .. "client/" .. f .. ".luau", (string.gsub(f, "%.client$", "")), client) end
local Shared = new("Folder", "Shared") Shared.Parent = RS
local function tree(path, parent)
	for _, f in fs.readDir(path) do
		if fs.isDir(path .. "/" .. f) then local d = new("Folder", f) d.Parent = parent tree(path .. "/" .. f, d) else module(path .. "/" .. f, (string.gsub(f, "%.luau$", "")), parent) end
	end
end
tree(SRC .. "shared", Shared)
for _, n in { "Data", "MapRadar" } do local d = new("Folder", n) d.Parent = if n == "Data" then Shared.Maps else Shared tree("/root/hud/xsrc/" .. n, d) end
local function stub(parent, name, v) parent:FindFirstChild(name).value = v end
stub(UI, "Art", { load = function() return true end, icon = function(i, n) i:SetAttribute("Pic", "i:" .. n) end, texture = function(i, n) i:SetAttribute("Pic", "t:" .. n) end, map = function(i, n) i:SetAttribute("Pic", "m:" .. n) end })
stub(UI, "Models", { of = function() end, show = function() return nil, function() end end, aura = function() end })
stub(client, "Avatar", { load = function() end })
stub(client, "Sounds", { play = function() end })
local data = req(Shared.Maps.MapData)
stub(Shared.Maps, "MapBuilder", { Data = data, origin = function() return rb.Vector3.new() end, area = function() return if scene == "long" then "Fuel Station Workshop" else "Spillway" end })
for _, m in Shared.MapRadar:GetChildren() do -- unpacked by python before
	local p = "/root/hud/sim/radar/" .. m._d.Name
	if fs.isFile(p .. ".raw") then local t = string.split(fs.readFile(p .. ".txt"), " ") m.value = { Width = tonumber(t[1]), Height = tonumber(t[2]), Data = fs.readFile(p .. ".raw") } end
end
local matches = new("Folder", "Matches") matches.Parent = RS
for _, n in { "Feed", "Loaded" } do new("RemoteEvent", n).Parent = matches end
local combat = new("Folder", "Combat") combat.Parent = RS new("RemoteEvent", "Pick").Parent = combat
local state = new("Folder", "LobbyState") state.Parent = RS
for _, n in { "Join", "Explore", "Leave" } do new("RemoteEvent", n).Parent = state end

local g
if scene ~= "lobby" and scene ~= "vote" and not string.find(scene, "^win:") then
	g = new("Configuration", "2") g.Parent = matches
	for k, v in { Phase = "Fight", Round = 3, Blue = 1, Red = 1, BlueSize = 5, RedSize = 5, BlueLeft = 4, RedLeft = 3, Ends = os.clock() + 1000 + 167, ZoneBegin = os.clock() + 1000 + 42, ZoneEnd = os.clock() + 1160, ZoneFrom = rb.Vector3.new(0, 0, 260), ZoneTo = rb.Vector3.new(30, 40, 125), Winner = "Blue", Mvp = 1 } do g:SetAttribute(k, v) end
	for i, n in { "Zorro", "Mia_2014", "NightOwl", "xXSniperXx" } do local p = new("Player", n) p.DisplayName, p.UserId = n, i + 1 p:SetAttribute("Map", 2) p:SetAttribute("Side", if i % 2 == 0 then "Blue" else "Red") p:SetAttribute("Kills", 4 - i) p.Parent = Players table.insert(extra, p) end
	local ch = new("Model", "Char") local root = new("Part", "HumanoidRootPart") root.Position, root.CFrame = rb.Vector3.new(-40, 4, 70), rb.CFrame.new(-40, 4, 70) root.Parent = ch player.Character = ch
	for k, v in { Map = 2, Side = "Blue", Smokes = 1, Kills = 3, Skill = "blast" } do player:SetAttribute(k, v) end
end
if scene == "fly" then player:SetAttribute("Flying", true) player:SetAttribute("Fuel", 4.2) player:SetAttribute("Tank", 6) player:SetAttribute("SkillLeft", 1) end
if scene == "loading" then player:SetAttribute("Map", nil) player:SetAttribute("Loading", 2) end
if scene == "plan" then g:SetAttribute("Phase", "Plan") g:SetAttribute("Ends", os.clock() + 1004) end
if scene == "results" then g:SetAttribute("Phase", "End") end
local function start(n) task.spawn(function() run(client:FindFirstChild(n)) end) end
start("Hud") task.wait(0.05) start("Minimap") start("Match")
task.wait(0.2)
if scene == "vote" then
	local V = req(UI.Vote) V.build(pgui.Hud) V.show(true) V.set(1, 2, "Hydro Dam", 3) V.set(2, 7, "Frost Valley", 1) V.set(3, 5, "Rail Yard", 0) V.choose(2)
	player:SetAttribute("OnPad", true)
elseif string.find(scene, "^win:") then
	req(UI.Windows).open(string.sub(scene, 5))
end
if scene == "match" or scene == "long" then

	matches.Feed.OnClientEvent:Fire("NightOwl", "Red", "Mia_2014", "Blue", false, false)

end
task.wait(0.5)
services.RunService.Heartbeat:Fire(0.016) stepped:Fire(0.016)
task.wait(if scene == "plan" or scene == "results" then 1 else 0.3)
for n, f in steps do if n ~= "Spectate" then local ok, e = pcall(f, 0.016) if not ok then print(n, e) end end end
stepped:Fire(0.016) task.wait(0.1)

local function val(v)
	local t = typeof(v)
	if t == "Color3" then return { v.R, v.G, v.B } elseif t == "UDim2" then return { v.X.Scale, v.X.Offset, v.Y.Scale, v.Y.Offset } elseif t == "UDim" then return { v.Scale, v.Offset } elseif t == "Vector2" then return { v.X, v.Y }
	elseif t == "Rect" then return { v.Min.X, v.Min.Y, v.Max.X, v.Max.Y } elseif t == "ColorSequence" then local l = {} for _, k in v.Keypoints do table.insert(l, { k.Time, k.Value.R, k.Value.G, k.Value.B }) end return l
	elseif t == "NumberSequence" then local l = {} for _, k in v.Keypoints do table.insert(l, { k.Time, k.Value }) end return l elseif t == "Font" then return v.Family elseif t == "EnumItem" then return v.Name
	elseif t == "number" or t == "string" or t == "boolean" then return v elseif type(v) == "table" and v.file then return "x:" .. v.file end
	return nil
end
local function dump(i)
	local d, o = i._d, { kids = {}, pic = i._d.attr.Pic }
	for k, v in d do if k ~= "kids" and k ~= "attr" and k ~= "sig" and k ~= "parent" and k ~= "Parent" then o[k] = val(v) end end
	for _, c in d.kids do table.insert(o.kids, dump(c)) end
	return o
end
fs.writeFile("/root/hud/sim/" .. string.gsub(scene, ":", "_") .. ".json", serde.encode("json", dump(pgui.Hud)))
print("dumped", scene, #pgui.Hud:GetDescendants())
process.exit(0)
