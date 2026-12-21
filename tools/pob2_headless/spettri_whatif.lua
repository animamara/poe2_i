-- uso: luajit spettri_whatif.lua build.xml lista_id.txt  (da PathOfBuilding-PoE2/src)
local f = io.open(arg[1]) local xml = f:read("*a") f:close()
dofile("HeadlessWrapper.lua")
loadBuildFromXML(xml, "eliha")
build.configTab.varControls["resistancePenalty"]:SetSel(tonumber(os.getenv("ATTO") or "2"))
build.configTab.varControls["enemyIsBoss"]:SetSel(1)
runCallback("OnFrame")
local gi, gem
for i, grp in ipairs(build.skillsTab.socketGroupList) do
  for _, g in ipairs(grp.gemList) do if g.skillId == "SummonSpectrePlayer" then gi, gem = i, g end end
end
local function num(v) return v and string.format("%.4f", v) or "null" end
local function run()
  build.buildFlag = true
  runCallback("OnFrame")
  build.mainSocketGroup = gi
  build.calcsTab:BuildOutput()
  return build.calcsTab.mainOutput
end
local function calc(id)
  local found = false
  for _, s in ipairs(build.spectreList) do if s == id then found = true end end
  if not found then table.insert(build.spectreList, id) end
  gem.skillMinion = id; gem.skillMinionCalcs = id
  gem.skillMinionSkill = 1; gem.skillMinionSkillCalcs = 1
  local o = run()
  local act = build.calcsTab.mainEnv and build.calcsTab.mainEnv.player.mainSkill
  local n = (act and act.minion and act.minion.activeSkillList and #act.minion.activeSkillList) or 1
  local life, free = o.Minion and o.Minion.Life, o.SpiritUnreserved
  local skills = {}
  for k = 1, n do
    gem.skillMinionSkill = k; gem.skillMinionSkillCalcs = k
    local ok, oo = pcall(run)
    if ok then
      local ms = build.calcsTab.mainEnv.player.mainSkill
      local sk = ms.minion and ms.minion.mainSkill
      local nm = sk and sk.activeEffect and sk.activeEffect.grantedEffect and (sk.activeEffect.grantedEffect.name or sk.activeEffect.grantedEffect.id) or "?"
      local m = oo.Minion or {}
      table.insert(skills, string.format('%s=%s', nm:gsub("[\t=;]", " "), num(m.CombinedDPS)))
    end
  end
  print(string.format('ROW\t%s\t%s\t%s\t%s', id, num(life), num(free), table.concat(skills, ";")))
end
for line in io.lines(arg[2]) do if line ~= "" then local ok, err = pcall(calc, line) if not ok then print("ERR\t"..line.."\t"..tostring(err)) end end end
