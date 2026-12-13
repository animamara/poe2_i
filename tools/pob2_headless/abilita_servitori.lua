-- Elenca le abilità di ogni servitore (anche quelle aggiunte da supporti, es. Minion Instability) con colpo medio e DPS.
-- Uso: luajit abilita_servitori.lua build.xml
local f = io.open(arg[1]) local xml = f:read("*a") f:close()
dofile("HeadlessWrapper.lua")
loadBuildFromXML(xml, "eliha")
build.configTab.varControls["resistancePenalty"]:SetSel(1)
build.configTab.varControls["enemyIsBoss"]:SetSel(1)
runCallback("OnFrame")
for i, grp in ipairs(build.skillsTab.socketGroupList) do
  local gem = grp.gemList[1]
  for s = 1, 4 do
    gem.skillMinionSkill = s
    build.mainSocketGroup = i
    build.calcsTab:BuildOutput()
    local o = build.calcsTab.mainOutput
    local env = build.calcsTab.mainEnv
    local m = env and env.minion
    if not m then break end
    if (gem.skillMinionSkill or 1) ~= s then break end
    local sk = m.mainSkill
    print(string.format('RESULT {"gruppo":"%s","abilita":"%s","colpo_medio":%.2f,"dps":%.2f,"vita_servitore":%.1f}',
      gem.nameSpec, sk and sk.activeEffect.grantedEffect.name or "?", o.Minion.AverageHit or 0, o.Minion.CombinedDPS or 0, o.Minion.Life or 0))
    if s >= #m.activeSkillList then break end
  end
  gem.skillMinionSkill = nil
end
