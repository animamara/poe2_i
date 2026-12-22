-- DPS di ogni spettro per livello della gemma, con i supporti di uno dei due spettri montati.
-- uso (da PathOfBuilding-PoE2/src): ATTO=2 GRUPPO="Plague Harvester" LIVELLI=7-14 QUOTA=1/4 luajit spettri_livelli.lua build.xml lista_id.txt
-- Al primo livello prova ogni abilità del mostro; agli altri ricalcola solo la più forte.
local f = io.open(arg[1]) local xml = f:read("*a") f:close()
dofile("HeadlessWrapper.lua")
loadBuildFromXML(xml, "eliha")
build.configTab.varControls["resistancePenalty"]:SetSel(tonumber(os.getenv("ATTO") or "2"))
build.configTab.varControls["enemyIsBoss"]:SetSel(1)
runCallback("OnFrame")
local nome = "Spectre: "..(os.getenv("GRUPPO") or "Plague Harvester")
local l1, l2 = (os.getenv("LIVELLI") or "7-14"):match("(%d+)-(%d+)")
local q, qn = (os.getenv("QUOTA") or "1/1"):match("(%d+)/(%d+)")
l1, l2, q, qn = tonumber(l1), tonumber(l2), tonumber(q), tonumber(qn)
local gi, gem
for i, grp in ipairs(build.skillsTab.socketGroupList) do
  for _, g in ipairs(grp.gemList) do if g.skillId == "SummonSpectrePlayer" and g.nameSpec == nome then gi, gem = i, g end end
end
assert(gem, "gruppo non trovato: "..nome)
local function num(v) return v and string.format("%.4f", v) or "null" end
local function run()
  build.mainSocketGroup = gi
  build.buildFlag = true
  runCallback("OnFrame") -- ricalcola da solo quando buildFlag è attivo
  return build.calcsTab.mainOutput
end
local function skill(k) gem.skillMinionSkill = k; gem.skillMinionSkillCalcs = k end
local function calc(id)
  local found = false
  for _, s in ipairs(build.spectreList) do if s == id then found = true end end
  if not found then table.insert(build.spectreList, id) end
  gem.skillMinion = id; gem.skillMinionCalcs = id
  gem.level = l1; skill(1)
  local o = run()
  local act = build.calcsTab.mainEnv and build.calcsTab.mainEnv.player.mainSkill
  local n = (act and act.minion and act.minion.activeSkillList and #act.minion.activeSkillList) or 1
  local vita, skills, best, bk = { num(o.Minion and o.Minion.Life) }, {}, 0, nil
  for k = 1, n do
    skill(k)
    local ok, oo = pcall(run)
    if ok then
      local ms = build.calcsTab.mainEnv.player.mainSkill
      local sk = ms.minion and ms.minion.mainSkill
      local nm = sk and sk.activeEffect and sk.activeEffect.grantedEffect and (sk.activeEffect.grantedEffect.name or sk.activeEffect.grantedEffect.id) or "?"
      local d = (oo.Minion or {}).CombinedDPS
      if d and d > best then best, bk = d, k end
      table.insert(skills, (nm:gsub("[\t=;]", " ")).."="..num(d))
    end
  end
  local dps = { num(best) }
  if bk then
    skill(bk)
    for lv = l1 + 1, l2 do
      gem.level = lv
      local ok, oo = pcall(run)
      local m = ok and oo.Minion or {}
      dps[#dps + 1] = num(m.CombinedDPS); vita[#vita + 1] = num(m.Life)
    end
  end
  print(table.concat({ "ROW", id, table.concat(dps, ","), table.concat(vita, ","), table.concat(skills, ";") }, "\t"))
  io.flush()
end
local i = 0
for line in io.lines(arg[2]) do if line ~= "" then i = i + 1
  if (i - 1) % qn == q - 1 then local ok, err = pcall(calc, line) if not ok then print("ERR\t"..line.."\t"..tostring(err)) end end
end end
