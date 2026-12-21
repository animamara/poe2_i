-- Per ogni passivo raggiungibile in 1-3 punti: effetto su mana (rigenerazione, massimo), attributi e difese.
-- Uso (da PathOfBuilding-PoE2/src): ATTO=2 SPARK_GRP=4 luajit debolezze.lua build.xml > debolezze.json
local f = io.open(arg[1]) local xml = f:read("*a") f:close()
dofile("HeadlessWrapper.lua")
loadBuildFromXML(xml, "eliha")
build.configTab.varControls["resistancePenalty"]:SetSel(tonumber(os.getenv("ATTO") or "1"))
build.mainSocketGroup = tonumber(os.getenv("SPARK_GRP") or "1")
build.buildFlag = true
runCallback("OnFrame")
build.calcsTab:BuildOutput()
local calc, base = build.calcsTab:GetMiscCalculator()
local spec = build.spec
local function esc(s) return (tostring(s or ""):gsub('\\','\\\\'):gsub('"','\\"'):gsub('\n',' ')) end
local K = {"ReqStr","ReqInt","ReqDex","ManaRegenRecovery","Mana","ManaPerSecondCost","Str","Int","Dex","Life","EnergyShield","FireResist","ColdResist","LightningResist","ChaosResist","Spirit","CombinedDPS","Armour"}
local function row(o)
  local t = {} for _, k in ipairs(K) do table.insert(t, string.format('"%s":%.3f', k, o[k] or 0)) end
  return "{" .. table.concat(t, ",") .. "}"
end
local out = {}
for id, node in pairs(spec.nodes) do
  if not node.alloc and node.path and #node.path >= 1 and #node.path <= 3 and not node.ascendancyName
     and node.type ~= "ClassStart" and node.type ~= "AscendClassStart" and node.type ~= "Mastery" and not tostring(node.icon or ""):find("bonusicons") then
    local add, pids = {}, {}
    for _, p in ipairs(node.path) do add[p] = true table.insert(pids, tostring(p.id)) end
    local o = calc({ addNodes = add })
    table.insert(out, string.format('{"id":%d,"path":[%s],"nome":"%s","stats":"%s","v":%s}', id, table.concat(pids, ","), esc(node.dn), esc(table.concat(node.sd or {}, " · ")), row(o)))
  end
end
print('{"base":' .. row(base) .. ',"candidati":[' .. table.concat(out, ",") .. ']}')
