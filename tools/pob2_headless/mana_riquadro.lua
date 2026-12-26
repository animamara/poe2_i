-- Mana degli incantesimi per il riquadro Mana dell'app: costo, lanci al secondo, consumo al secondo, durata; mana massimo e rigenerazione.
-- Uso (da PathOfBuilding-PoE2/src): ATTO=3 luajit mana_riquadro.lua build.xml ["id,id" passivi da prendere] ["mod personalizzata"]  → riga MANA {json}
local f = io.open(arg[1]) local xml = f:read("*a") f:close()
dofile("HeadlessWrapper.lua")
loadBuildFromXML(xml, "eliha")
local ct = build.configTab
ct.varControls["resistancePenalty"]:SetSel(tonumber(os.getenv("ATTO") or "1"))
ct.varControls["enemyIsBoss"]:SetSel(1)
if arg[3] and arg[3] ~= "" then
  local m = ct.input.customMods
  ct.input.customMods = (m and m .. "\n" or "") .. arg[3]
  ct:BuildModList()
end
runCallback("OnFrame")
for id in string.gmatch(arg[2] or "", "%d+") do
  local node = build.spec.nodes[tonumber(id)]
  if not node then error("nodo mancante " .. id) end
  if not node.alloc then build.spec:AllocNode(node) end
end
build.spec:BuildAllDependsAndPaths()
local function num(v) return v and string.format("%.4f", v) or "null" end
local res, o = {}
for i, grp in ipairs(build.skillsTab.socketGroupList) do
  build.mainSocketGroup = i
  build.buildFlag = true
  runCallback("OnFrame")
  build.calcsTab:BuildOutput()
  o = build.calcsTab.mainOutput
  -- solo le abilità che PoB2 dice di pagare in mana quando si lanciano
  if o.ManaHasCost and (o.ManaCost or 0) > 0 then
    res[#res + 1] = string.format('{"nome":"%s","costo":%s,"lanci_s":%s,"consumo_s":%s,"durata":%s}',
      grp.gemList[1].nameSpec, num(o.ManaCost), num(o.Speed), num(o.ManaPerSecondCost), num(o.Duration))
  end
end
print(string.format('MANA {"mana_max":%s,"regen_s":%s,"incantesimi":[%s]}', num(o.ManaUnreserved), num(o.ManaRegenRecovery), table.concat(res, ",")))
