-- TEST ONLY
local R = game:GetService("RunService")
local list = {}
local fake = { Heartbeat = R.Heartbeat, RenderStepped = R.Heartbeat, PreRender = R.Heartbeat, Stepped = R.Stepped, PreSimulation = R.PreSimulation, PostSimulation = R.PostSimulation }
function fake:BindToRenderStep(name, prio, fn) table.insert(list, { name = name, prio = prio, fn = fn }) table.sort(list, function(a, b) return a.prio < b.prio end) end
function fake:UnbindFromRenderStep(name) for i = #list, 1, -1 do if list[i].name == name then table.remove(list, i) end end end
function fake:IsStudio() return true end
function fake:IsClient() return true end
function fake:IsServer() return false end
function fake:IsRunning() return true end
R.Heartbeat:Connect(function(dt) for _, e in table.clone(list) do local ok, err = pcall(e.fn, dt) if not ok then warn("STEP " .. e.name .. " " .. tostring(err)) end end end)
_G.FakeRun = fake
task.spawn(function()
	local p = game:GetService("Players").LocalPlayer
	local Shot = require(script.Parent:WaitForChild("Shot"))
	p:GetAttributeChangedSignal("TestFire"):Connect(function() if Shot.trigger then Shot.trigger() end end)
	p:GetAttributeChangedSignal("TestSkill"):Connect(function() if Shot.skill then Shot.skill() end end)
	p:GetAttributeChangedSignal("TestSmoke"):Connect(function() if Shot.smoke then Shot.smoke() end end)
	p:GetAttributeChangedSignal("TestBoom"):Connect(function()
		local at = p:GetAttribute("TestBoom")
		require(script.Parent:WaitForChild("Boom")).explosion(at, 2, { ground = Vector3.yAxis })
	end)
end)
return fake
