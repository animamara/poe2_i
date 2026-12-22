-- Prova ogni supporto (tier<=2) come 3° supporto su un gruppo. Uso: ATTO=2 luajit terzo_supporto.lua build.xml "Spark"
local f = io.open(arg[1]) local xml = f:read("*a") f:close()
dofile("HeadlessWrapper.lua")
loadBuildFromXML(xml, "eliha")
build.configTab.varControls["resistancePenalty"]:SetSel(tonumber(os.getenv("ATTO") or "2"))
runCallback("OnFrame")
local gi, grp
for i, g in ipairs(build.skillsTab.socketGroupList) do for _, x in ipairs(g.gemList) do if x.nameSpec == arg[2] then gi = i grp = g end end end
local function val()
  build.mainSocketGroup = gi build.buildFlag = true runCallback("OnFrame") build.calcsTab:BuildOutput()
  local o = build.calcsTab.mainOutput
  if o.Minion then return o.Minion.CombinedDPS or 0, o.Minion.TotalEHP or 0 end
  return o.TotalDPS or o.CombinedDPS or 0, 0
end
local d0, e0 = val()
print(string.format("BASE\t%.1f\t%.0f", d0, e0))
local have = {} for _, x in ipairs(grp.gemList) do have[x.nameSpec] = true end
for id, gd in pairs(build.data.gems) do
  if gd.grantedEffect and gd.grantedEffect.support and (gd.Tier or 9) <= 2 and (gd.Tier or 0) >= 1 and not have[gd.name] and not (gd.tags and gd.tags.lineage) and not gd.name:find("'") then
    local gem = { nameSpec = gd.name, level = 1, quality = 0, enabled = true, enableGlobal1 = true, enableGlobal2 = true, count = 1, gemId = id, skillId = gd.grantedEffectId, variantId = gd.variantId }
    table.insert(grp.gemList, gem)
    build.skillsTab:ProcessSocketGroup(grp)
    local ok, d, e = pcall(val)
    if ok and (math.abs(d - d0) > 0.05 or math.abs(e - e0) > 1) then
      print(string.format("ROW\t%s\t%d/%d/%d\t%.1f\t%.0f", gd.name, gd.reqStr or 0, gd.reqDex or 0, gd.reqInt or 0, d, e))
    end
    table.remove(grp.gemList)
    build.skillsTab:ProcessSocketGroup(grp)
  end
end
