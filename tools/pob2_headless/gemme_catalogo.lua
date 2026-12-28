-- Catalogo delle gemme incidibili (tier > 0) provate sul build: DPS da sole e senza supporti per livello, effetto sulle abilità già montate.
-- uso (da PathOfBuilding-PoE2/src): ATTO=2 LIVELLI=7-14 QUOTA=1/4 luajit gemme_catalogo.lua build.xml  → righe «ROW <json>»
local json = require("dkjson")
local f = io.open(arg[1]) local xml = f:read("*a") f:close()
dofile("HeadlessWrapper.lua")
loadBuildFromXML(xml, "eliha")
build.configTab.varControls["resistancePenalty"]:SetSel(tonumber(os.getenv("ATTO") or "2"))
build.configTab.varControls["enemyIsBoss"]:SetSel(1)
runCallback("OnFrame")
local l1, l2 = (os.getenv("LIVELLI") or "7-14"):match("(%d+)-(%d+)")
local q, qn = (os.getenv("QUOTA") or "1/1"):match("(%d+)/(%d+)")
l1, l2, q, qn = tonumber(l1), tonumber(l2), tonumber(q), tonumber(qn)
local tab = build.skillsTab
local BERS_SUP = { "Spark", "Fireball", "Flame Wall", "Raging Spirits", "Spectre: Plague Harvester", "Spectre: Adorned Miscreation", "Spectre: Vaal Guard" }
local BERS_ATT = { "Spark", "Fireball", "Spectre: Plague Harvester" }
local gruppo = {}
for i, g in ipairs(tab.socketGroupList) do local n = g.gemList[1] and g.gemList[1].nameSpec if n then gruppo[n] = i end end
local function dps(i)
  build.mainSocketGroup = i
  build.buildFlag = true
  runCallback("OnFrame")
  local o = build.calcsTab.mainOutput
  local v = o.Minion and o.Minion.CombinedDPS or o.CombinedDPS
  return v and v > 0 and v < math.huge and math.floor(v * 10 + 0.5) / 10 or nil, o.Minion ~= nil
end
local base = {}
for _, n in ipairs(BERS_SUP) do base[n] = assert(dps(assert(gruppo[n], n))) end
local function gemma(id, lv) return { gemId = id, level = lv, quality = 0, count = 1, enabled = true, enableGlobal1 = true, enableGlobal2 = true, corrupted = false } end
local function prova(id, g, lista)
  local r = {}
  for _, n in ipairs(lista) do
    local v = dps(gruppo[n])
    if v and math.abs(v - base[n]) >= 0.1 then r[n:gsub("^Spectre: ", "")] = v end
  end
  return next(r) and r or nil
end
local ids = {}
for id, g in pairs(build.data.gems) do if (g.Tier or 0) > 0 and g.grantedEffect and not g.name:match("{0}") then ids[#ids + 1] = id end end
table.sort(ids)
if q == 1 then print("BASE " .. json.encode(base)) end
local function calc(id)
  local g = build.data.gems[id] local e = g.grantedEffect
  local sup = e.support and true or false
  local r = { id = g.variantId, nome = g.name, sup = sup, tier = g.Tier, tipo = g.gemType, tag = g.tagString, desc = e.description,
    attr = (g.reqStr or 0) > 0 and "For" or nil, req = { g.reqStr or 0, g.reqDex or 0, g.reqInt or 0 } }
  if e.weaponTypes then r.armi = {} for w in pairs(e.weaponTypes) do table.insert(r.armi, w) end table.sort(r.armi) end
  r.attr = nil
  if sup then
    r.eff = {}
    for _, n in ipairs(BERS_SUP) do
      local grp = tab.socketGroupList[gruppo[n]]
      table.insert(grp.gemList, gemma(id, 1)) tab:ProcessSocketGroup(grp)
      local ok, v = pcall(dps, gruppo[n])
      table.remove(grp.gemList) tab:ProcessSocketGroup(grp)
      if ok and v and math.abs(v - base[n]) >= 0.1 then r.eff[(n:gsub("^Spectre: ", ""))] = v end
    end
    if not next(r.eff) then r.eff = nil end
  else
    r.richiede, r.mana = {}, {}
    for lv = l1, l2 do local L = e.levels[lv] or {} table.insert(r.richiede, L.levelRequirement or 0) table.insert(r.mana, L.cost and L.cost.Mana or 0) end
    local grp = { label = "", enabled = true, gemList = { gemma(id, l1) } }
    table.insert(tab.socketGroupList, grp) tab:ProcessSocketGroup(grp)
    local i = #tab.socketGroupList
    local ok, v, min = pcall(dps, i)
    if ok and v then
      r.dps, r.servitore = { v }, min or nil
      for lv = l1 + 1, l2 do grp.gemList[1].level = lv tab:ProcessSocketGroup(grp) local ok2, x = pcall(dps, i) table.insert(r.dps, ok2 and x or 0) end
      grp.gemList[1].level = l1 tab:ProcessSocketGroup(grp)
    end
    local ok3, x = pcall(prova, id, g, BERS_ATT)
    if ok3 then r.eff = x end
    table.remove(tab.socketGroupList)
  end
  print("ROW " .. json.encode(r)) io.flush()
end
for i, id in ipairs(ids) do if (i - 1) % qn == q - 1 and (not os.getenv("SOLO") or build.data.gems[id].name:match(os.getenv("SOLO"))) then
  local ok, err = pcall(calc, id) if not ok then print("ERR " .. id .. " " .. tostring(err)) end end end
for _, n in ipairs(BERS_SUP) do assert(math.abs(dps(gruppo[n]) - base[n]) < 0.11, "base cambiata: " .. n) end
print("FINE " .. #ids)
