local f = io.open(arg[1]) local xml = f:read("*a") f:close()
dofile("HeadlessWrapper.lua")
loadBuildFromXML(xml, "eliha")
build.configTab.varControls["resistancePenalty"]:SetSel(1)
build.configTab.varControls["enemyIsBoss"]:SetSel(1) -- nemico normale senza resistenze, come il DPS mostrato in gioco
runCallback("OnFrame")
local function num(v) return v and string.format("%.4f", v) or "null" end
local res = {}
for i, grp in ipairs(build.skillsTab.socketGroupList) do
  build.mainSocketGroup = i
  build.calcsTab:BuildOutput()
  local o = build.calcsTab.mainOutput
  local nm = grp.gemList[1] and grp.gemList[1].nameSpec or "?"
  table.insert(res, string.format('{"nome":"%s","dps":%s,"dot":%s,"minion_dps":%s}', nm, num(o.CombinedDPS), num(o.TotalDotDPS), num(o.Minion and o.Minion.CombinedDPS)))
  if i == #build.skillsTab.socketGroupList then
    print(string.format('RESULT {"gruppi":[%s],"vita":%s,"es":%s,"spirito":%s,"spirito_libero":%s,"res_fuoco":%s,"res_freddo":%s,"res_fulmine":%s,"res_caos":%s,"armatura":%s,"rid_fisica":%s}',
      table.concat(res, ","), num(o.Life), num(o.EnergyShield), num(o.Spirit), num(o.SpiritUnreserved), num(o.FireResist), num(o.ColdResist), num(o.LightningResist), num(o.ChaosResist), num(o.Armour), num(o.PhysicalDamageReduction)))
  end
end
