-- Difese del servitore di un gruppo (cercato per nome gemma). Uso: ATTO=2 luajit servitore_difesa.lua build.xml "Skeletal Warrior"
local f = io.open(arg[1]) local xml = f:read("*a") f:close()
dofile("HeadlessWrapper.lua")
loadBuildFromXML(xml, "eliha")
build.configTab.varControls["resistancePenalty"]:SetSel(tonumber(os.getenv("ATTO") or "2"))
runCallback("OnFrame")
local gi
for i, grp in ipairs(build.skillsTab.socketGroupList) do for _, g in ipairs(grp.gemList) do if g.nameSpec == arg[2] then gi = i end end end
build.mainSocketGroup = gi build.buildFlag = true runCallback("OnFrame") build.calcsTab:BuildOutput()
local m = build.calcsTab.mainOutput.Minion or {}
print(string.format("ROW\tvita=%.0f\tES=%.0f\tarmatura=%.0f\tres=%d/%d/%d/%d\tEHP=%.0f\tDPS=%.1f", m.Life or 0, m.EnergyShield or 0, m.Armour or 0, m.FireResist or 0, m.ColdResist or 0, m.LightningResist or 0, m.ChaosResist or 0, m.TotalEHP or 0, m.CombinedDPS or 0))
