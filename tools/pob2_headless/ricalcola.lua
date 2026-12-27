local f = io.open(arg[1]) local xml = f:read("*a") f:close()
dofile("HeadlessWrapper.lua")
loadBuildFromXML(xml, "eliha")
build.configTab.varControls["resistancePenalty"]:SetSel(tonumber(os.getenv("ATTO") or "1"))
build.configTab.varControls["enemyIsBoss"]:SetSel(1) -- nemico normale senza resistenze, come il DPS mostrato in gioco
runCallback("OnFrame")
-- arg[2] facoltativo: id dei passivi da prendere (separati da virgola), con il percorso più corto
if arg[2] then
  for id in string.gmatch(arg[2], "%d+") do
    local node = build.spec.nodes[tonumber(id)]
    if node and not node.alloc then build.spec:AllocNode(node) end
  end
  build.spec:BuildAllDependsAndPaths()
  build.buildFlag = true
  runCallback("OnFrame")
end
local function num(v) return v and string.format("%.4f", v) or "null" end
local res = {}
for i, grp in ipairs(build.skillsTab.socketGroupList) do
  build.mainSocketGroup = i
  build.calcsTab:BuildOutput()
  local o = build.calcsTab.mainOutput
  local nm = grp.gemList[1] and grp.gemList[1].nameSpec or "?"
  local d = o.CombinedDPS
  if (not d or d == 0) and o.TotalDotDPS and o.TotalDotDPS > 0 then d = o.TotalDotDPS end -- Incinerate: PoB2 0.28 dà CombinedDPS 0 e solo il danno nel tempo
  table.insert(res, string.format('{"nome":"%s","dps":%s,"dot":%s,"minion_dps":%s}', nm, num(d), num(o.TotalDotDPS), num(o.Minion and o.Minion.CombinedDPS)))
  if i == #build.skillsTab.socketGroupList then
    print(string.format('RESULT {"nodi":%d,', (function() local n=0 for _,nd in pairs(build.spec.allocNodes) do n=n+1 end return n end)()) .. string.format('"gruppi":[%s],"vita":%s,"es":%s,"spirito":%s,"spirito_libero":%s,"res_fuoco":%s,"res_freddo":%s,"res_fulmine":%s,"res_caos":%s,"armatura":%s,"rid_fisica":%s}',
      table.concat(res, ","), num(o.Life), num(o.EnergyShield), num(o.Spirit), num(o.SpiritUnreserved), num(o.FireResist), num(o.ColdResist), num(o.LightningResist), num(o.ChaosResist), num(o.Armour), num(o.PhysicalDamageReduction)))
  end
end
