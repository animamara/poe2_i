-- Quanto un debuff sul nemico alza le abilità di Giuseppe. Uso: ATTO=2 luajit debuff_effetto.lua build.xml
local f = io.open(arg[1]) local xml = f:read("*a") f:close()
dofile("HeadlessWrapper.lua")
loadBuildFromXML(xml, "eliha")
build.configTab.varControls["resistancePenalty"]:SetSel(tonumber(os.getenv("ATTO") or "2"))
runCallback("OnFrame")
local ab = { "Spark", "Fireball", "Flame Wall", "Spectre: Plague Harvester", "Spectre: Adorned Scarab" }
local function dps()
  local r = {}
  for _, n in ipairs(ab) do
    for i, g in ipairs(build.skillsTab.socketGroupList) do for _, x in ipairs(g.gemList) do if x.nameSpec == n then
      build.mainSocketGroup = i build.buildFlag = true runCallback("OnFrame") build.calcsTab:BuildOutput()
      local o = build.calcsTab.mainOutput
      r[n] = o.Minion and o.Minion.CombinedDPS or o.TotalDPS or o.CombinedDPS or 0
    end end end
  end
  return r
end
local b = dps()
local function riga(n, r) local t = {} for _, k in ipairs(ab) do t[#t+1] = string.format("%s=%.1f(%+.0f%%)", k, r[k] or 0, ((r[k] or 0) / b[k] - 1) * 100) end print("ROW\t" .. n .. "\t" .. table.concat(t, "\t")) end
riga("base", b)
for _, c in ipairs({ "conditionEnemyShocked", "conditionEnemyIntimidated", "conditionEnemyIgnited", "conditionEnemyMaimed" }) do
  build.configTab.input[c] = true build.configTab:BuildModList() riga(c, dps())
  build.configTab.input[c] = nil build.configTab:BuildModList()
end
-- Elemental Weakness e Frost Bomb aggiunti come gemme (livello 7)
for _, n in ipairs({ "Elemental Weakness", "Frost Bomb", "Vulnerability" }) do
  for id, gd in pairs(build.data.gems) do if gd.name == n then
    local grp = { label = "", enabled = true, includeInFullDPS = false, gemList = { { nameSpec = n, level = 7, quality = 0, enabled = true, enableGlobal1 = true, enableGlobal2 = true, count = 1, gemId = id, skillId = gd.grantedEffectId, variantId = gd.variantId } } }
    table.insert(build.skillsTab.socketGroupList, grp) build.skillsTab:ProcessSocketGroup(grp)
    if n == "Frost Bomb" then for _, e in ipairs({ "Fire", "Lightning" }) do build.configTab.input["conditionEnemy" .. e .. "Exposure"] = true end build.configTab:BuildModList() end
    riga(n .. " liv.7", dps())
    for _, e in ipairs({ "Fire", "Lightning" }) do build.configTab.input["conditionEnemy" .. e .. "Exposure"] = nil end build.configTab:BuildModList()
    table.remove(build.skillsTab.socketGroupList)
    break
  end end
end
