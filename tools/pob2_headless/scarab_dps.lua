-- DPS di ogni abilità dello spettro nel gruppo «Scarab». Uso: ATTO=2 luajit scarab_dps.lua build.xml
local f = io.open(arg[1]) local xml = f:read("*a") f:close()
dofile("HeadlessWrapper.lua")
loadBuildFromXML(xml, "eliha")
build.configTab.varControls["resistancePenalty"]:SetSel(tonumber(os.getenv("ATTO") or "2"))
runCallback("OnFrame")
local gi, gem
for i, grp in ipairs(build.skillsTab.socketGroupList) do if grp.label == "Scarab" then gi = i gem = grp.gemList[1] end end
local function run() build.buildFlag = true runCallback("OnFrame") build.mainSocketGroup = gi build.calcsTab:BuildOutput() return build.calcsTab.mainOutput end
local o = run()
local ms = build.calcsTab.mainEnv.player.mainSkill
local n = (ms.minion and ms.minion.activeSkillList and #ms.minion.activeSkillList) or 1
local out = {}
for k = 1, n do
  gem.skillMinionSkill = k gem.skillMinionSkillCalcs = k
  local ok, oo = pcall(run)
  if ok then local sk = build.calcsTab.mainEnv.player.mainSkill.minion.mainSkill
    table.insert(out, string.format("%s=%.1f", sk.activeEffect.grantedEffect.name or "?", (oo.Minion or {}).CombinedDPS or 0)) end
end
print(string.format("ROW\t%.0f\t%.0f\t%s", (o.Minion or {}).Life or 0, o.SpiritUnreserved or 0, table.concat(out, ";")))
