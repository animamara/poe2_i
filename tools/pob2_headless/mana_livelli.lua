-- Costo in mana degli incantesimi e rigenerazione, con nodi aggiunti. Uso: ATTO=2 luajit mana_livelli.lua build.xml "id,id;id,..."
local f = io.open(arg[1]) local xml = f:read("*a") f:close()
dofile("HeadlessWrapper.lua")
loadBuildFromXML(xml, "eliha")
build.configTab.varControls["resistancePenalty"]:SetSel(tonumber(os.getenv("ATTO") or "1"))
local spec = build.spec
local opts = {""} for s in string.gmatch(arg[2] or "", "[^;]+") do table.insert(opts, s) end
for gi, grp in ipairs(build.skillsTab.socketGroupList) do
  local nm = grp.gemList[1] and grp.gemList[1].nameSpec or "?"
  if nm == "Spark" or nm == "Fireball" or nm == "Flame Wall" or nm == "Unearth" or nm == "Raging Spirits" then
    build.mainSocketGroup = gi build.buildFlag = true runCallback("OnFrame") build.calcsTab:BuildOutput()
    local calc, base = build.calcsTab:GetMiscCalculator()
    for _, o in ipairs(opts) do
      local add = {}
      for id in string.gmatch(o, "%d+") do local n = spec.nodes[tonumber(id)] if n then add[n] = true end end
      local r = calc({ addNodes = add })
      print(string.format("ROW\t%s\t%s\t%.2f\t%.2f\t%.2f\t%.3f\t%.1f\t%.1f", nm, o == "" and "-" or o, r.ManaRegenRecovery or 0, r.ManaCost or 0, r.ManaPerSecondCost or 0, r.Speed or 0, r.CombinedDPS or 0, r.Mana or 0))
    end
  end
end
