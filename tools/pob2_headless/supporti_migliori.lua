-- Migliori supporti per ogni abilità o spettro, provati uno a uno e poi in coppia sul build (sezione Consulta).
-- uso (da PathOfBuilding-PoE2/src): ATTO=2 LIVELLI=7-14 QUOTA=1/4 luajit supporti_migliori.lua build.xml lista.txt  → righe «ROW <json>»
-- lista.txt: una voce per riga, «g:<nome gemma>» oppure «s:<id spettro>».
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
local function r1(v) return v and v == v and v > 0 and v < math.huge and math.floor(v * 10 + 0.5) / 10 or nil end
local attive, sup = {}, {}
for id, g in pairs(build.data.gems) do
  local e = g.grantedEffect
  if e and not g.name:match("{0}") then
    if e.support then
      if (g.Tier or 0) > 0 and not (g.tags and g.tags.lineage) and not g.name:find("'") then sup[#sup + 1] = { id = id, g = g } end
    elseif not attive[g.name] or (g.Tier or 0) > 0 then attive[g.name] = id end
  end
end
table.sort(sup, function(a, b) return a.g.name < b.g.name end)
-- spettri solo da mischia: PoB2 conta anche i supporti per proiettili sul loro attacco base, in gioco non servono
local MISCHIA = {} for id in (os.getenv("MISCHIA") or ""):gmatch("[^,]+") do MISCHIA[id] = true end
local fam = function(n) return (n:gsub(" [IV]+$", "")) end
local function gemma(id, lv, min)
  local g = build.data.gems[id]
  local x = { nameSpec = g.name, gemId = id, skillId = g.grantedEffectId, variantId = g.variantId, level = lv, quality = 0, count = 1, enabled = true, enableGlobal1 = true, enableGlobal2 = true, corrupted = false }
  if min then x.skillMinion = min x.skillMinionCalcs = min end
  return x
end
local spettroId
for _, g in ipairs(tab.socketGroupList) do for _, x in ipairs(g.gemList) do if x.skillId == "SummonSpectrePlayer" then spettroId = x.gemId end end end
local function calc(voce)
  local tipo, chi = voce:match("^(%a):(.+)$")
  local min, id
  if tipo == "s" then
    min, id = chi, spettroId
    local c = false for _, s in ipairs(build.spectreList) do c = c or s == min end
    if not c then table.insert(build.spectreList, min) end
  else id = assert(attive[chi], "gemma non trovata") end
  local G = build.data.gems[id]
  local lv0 = math.max(l1, tipo == "g" and G.Tier or 0)
  -- il gruppo già montato della stessa abilità si spegne: si prova da solo
  local spenti = {}
  for _, g in ipairs(tab.socketGroupList) do local x = g.gemList[1]
    if x and g.enabled and ((tipo == "g" and x.gemId == id) or (tipo == "s" and x.skillMinion == min)) then g.enabled = false spenti[#spenti + 1] = g end end
  local grp = { label = "", enabled = true, gemList = { gemma(id, lv0, min) } }
  table.insert(tab.socketGroupList, grp) tab:ProcessSocketGroup(grp)
  local gi = #tab.socketGroupList
  local function val()
    tab:ProcessSocketGroup(grp)
    build.mainSocketGroup = gi build.buildFlag = true runCallback("OnFrame")
    local o = build.calcsTab.mainOutput
    if o.Minion then return o.Minion.CombinedDPS or 0, o.Minion.TotalEHP or 0, nil, true, o.Minion.Life end
    return o.CombinedDPS or 0, 0, o.ManaPerSecondCost or 0, false, nil
  end
  local function con(L, lv)
    grp.gemList = { gemma(id, lv or lv0, min) }
    if grp.k then grp.gemList[1].skillMinionSkill = grp.k grp.gemList[1].skillMinionSkillCalcs = grp.k end
    for _, s in ipairs(L) do table.insert(grp.gemList, gemma(s.id, 1)) end
    local ok, d, e, m, serv, vita = pcall(val)
    if not ok or d ~= d or d == math.huge then return nil end
    return d, e, m, serv, vita
  end
  local d0, e0, m0, serv, v0 = con({})
  local r = { k = voce, nome = tipo == "g" and G.name or nil, liv = lv0, servitore = serv or nil }
  if serv then -- la più forte tra le abilità del servitore
    local act = build.calcsTab.mainEnv.player.mainSkill
    local n = act and act.minion and act.minion.activeSkillList and #act.minion.activeSkillList or 1
    local bk, bd = nil, -1
    -- gemme servitore: l'attacco normale, non i comandi; spettri: la più forte, come nella sezione Spettri
    for k = 1, math.min(n, 12) do grp.k = k local d = con({}) if d and d > bd then bd, bk = d, k end if tipo == "g" and bd > 0 then break end end
    grp.k = bk d0, e0, m0, serv, v0 = con({})
    local ms = build.calcsTab.mainEnv.player.mainSkill.minion
    local sk = ms and ms.mainSkill
    r.abilita = sk and sk.activeEffect and sk.activeEffect.grantedEffect and sk.activeEffect.grantedEffect.name or nil
  end
  -- incantesimi tuoi: una combinazione vale solo se il mana al secondo non supera la rigenerazione (o quello che spendi già senza supporti)
  local regen = build.calcsTab.mainOutput.ManaRegenRecovery or build.calcsTab.mainOutput.ManaRegen or 0
  local tetto = math.max(regen, m0 or 0) + 0.05
  local function regge(m) return serv or (m or 0) <= tetto end
  r.regen = not serv and r1(regen) or nil
  r.dps0, r.ehp0, r.mana0, r.vita0 = r1(d0), r1(e0), r1(m0), r1(v0)
  local S = {}
  local att = build.calcsTab.mainEnv.player.mainSkill
  local mischia = tipo == "s" and MISCHIA[min]
  for _, s in ipairs(sup) do
    -- salta quelli che PoB2 non può collegare: stesso risultato, molto più veloce (TUTTI=1 per provarli lo stesso)
    if (os.getenv("TUTTI") or calcLib.canGrantedEffectSupportActiveSkill(s.g.grantedEffect, att)) and not (mischia and (s.g.grantedEffect.description or ""):find("[Pp]rojectile")) then
    -- PoB2 applica Controlled Destruction anche ai servitori: è un errore, vale solo per gli incantesimi tuoi
    -- lo stesso per i supporti che valgono solo per ciò che lanci o usi tu («yourself»)
    if not (serv and (s.g.name:find("^Controlled Destruction") or (s.g.grantedEffect.description or ""):find("yourself"))) then
      local d, e, m = con({ s })
      if d and (math.abs(d - (d0 or 0)) >= 0.05 or math.abs(e - (e0 or 0)) >= 1 or math.abs((m or 0) - (m0 or 0)) >= 0.05) then
        S[#S + 1] = { id = s.id, g = s.g, d = d, e = e, m = m }
      end
    end
    end
  end
  r.sup = {}
  for _, s in ipairs(S) do r.sup[#r.sup + 1] = { s.g.variantId, r1(s.d), r1(s.e), r1(s.m) } end
  table.sort(S, function(a, b) return a.d > b.d end)
  local function migliori(cap)
    local T = {} for _, s in ipairs(S) do if s.g.Tier <= cap and s.d > (d0 or 0) + 0.05 and regge(s.m) and #T < 9 then T[#T + 1] = s end end
    local best
    for i = 1, #T do for j = i + 1, #T do if fam(T[i].g.name) ~= fam(T[j].g.name) then
      local d, e, m = con({ T[i], T[j] })
      if d and regge(m) and (not best or d > best.d) then best = { d = d, e = e, m = m, L = { T[i], T[j] } } end
    end end end
    if not best and T[1] and regge(T[1].m) then best = { d = T[1].d, e = T[1].e, m = T[1].m, L = { T[1] } } end
    if not best then return nil end
    local b3
    for _, s in ipairs(T) do local dup = false for _, x in ipairs(best.L) do dup = dup or fam(x.g.name) == fam(s.g.name) end
      if not dup then local L = { best.L[1], best.L[2], s } if #L == 3 then local d, e, m = con(L) if d and regge(m) and d > best.d + 0.05 and (not b3 or d > b3.d) then b3 = { d = d, e = e, m = m, s = s } end end end end
    local o = { sup = {}, dps = r1(best.d), ehp = r1(best.e), mana = r1(best.m) }
    for _, x in ipairs(best.L) do o.sup[#o.sup + 1] = x.g.variantId end
    if b3 then o.terzo = b3.s.g.variantId o.dps3 = r1(b3.d) o.mana3 = r1(b3.m) end
    o.L = best.L
    return o
  end
  if (d0 or 0) > 0 then r.ora = migliori(2) r.poi = migliori(5) end
  r.l = { lv = {}, d0 = {}, d = {}, v = {} }
  for lv = lv0, l2 do
    local a, _, _, _, v = con({}, lv) local b = r.ora and con(r.ora.L, lv) or nil
    table.insert(r.l.lv, lv) table.insert(r.l.d0, r1(a) or 0) table.insert(r.l.d, r1(b) or 0) table.insert(r.l.v, r1(v) or 0)
  end
  if r.ora then r.ora.L = nil end if r.poi then r.poi.L = nil end
  table.remove(tab.socketGroupList)
  for _, g in ipairs(spenti) do g.enabled = true end
  print("ROW " .. json.encode(r)) io.flush()
end
local i = 0
for line in io.lines(arg[2]) do if line ~= "" then i = i + 1
  if (i - 1) % qn == q - 1 then
    local n = #tab.socketGroupList
    local stato = {} for _, g in ipairs(tab.socketGroupList) do stato[g] = g.enabled end
    local ok, err = pcall(calc, line)
    if not ok then print("ERR " .. line .. " " .. tostring(err)) while #tab.socketGroupList > n do table.remove(tab.socketGroupList) end for g, v in pairs(stato) do g.enabled = v end end
  end end end
print("FINE")
