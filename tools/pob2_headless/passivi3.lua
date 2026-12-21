-- Combinazioni di passivi che costano al massimo N punti (default 3): ogni cammino 1-3 punti e le coppie/terne di cammini.
-- Uso (da PathOfBuilding-PoE2/src): ATTO=2 SPARK_GRP=4 PUNTI=3 luajit passivi3.lua build.xml > out.json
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
local N = tonumber(os.getenv("PUNTI") or "3")
local K = {"Str","Int","Dex","ReqStr","ReqInt","ManaRegenRecovery","Mana","Life","EnergyShield","FireResist","ColdResist","LightningResist","ChaosResist","Spirit","CombinedDPS","Armour","Evasion"}
local function row(o) local t = {} for _, k in ipairs(K) do table.insert(t, string.format('"%s":%.3f', k, o[k] or 0)) end return "{" .. table.concat(t, ",") .. "}" end
local function esc(s) return (tostring(s or ""):gsub('\\','\\\\'):gsub('"','\\"'):gsub('\n',' ')) end
local C = {}
for id, node in pairs(spec.nodes) do
  if not node.alloc and node.path and #node.path >= 1 and #node.path <= N and not node.ascendancyName
     and node.type ~= "ClassStart" and node.type ~= "AscendClassStart" and node.type ~= "Mastery" and not tostring(node.icon or ""):find("bonusicons") then
    local set = {} for _, p in ipairs(node.path) do set[p.id] = p end
    table.insert(C, {id = id, set = set, n = #node.path})
  end
end
local seen, out = {}, {}
local function eval(sets)
  local u, ids = {}, {}
  for _, s in ipairs(sets) do for pid, p in pairs(s) do if not u[pid] then u[pid] = p table.insert(ids, pid) end end end
  if #ids > N then return end
  table.sort(ids) local key = table.concat(ids, ",")
  if seen[key] then return end seen[key] = true
  local add = {} for _, p in pairs(u) do add[p] = true end
  local o = calc({ addNodes = add })
  local nm = {} for _, pid in ipairs(ids) do local nd = spec.nodes[pid] table.insert(nm, '{"id":' .. pid .. ',"nome":"' .. esc(nd.dn) .. '","stats":"' .. esc(table.concat(nd.sd or {}, " · ")) .. '"}') end
  table.insert(out, '{"nodi":[' .. table.concat(nm, ",") .. '],"punti":' .. #ids .. ',"v":' .. row(o) .. '}')
end
-- nota: la coppia/terna vale solo se i cammini restano collegati; un cammino di 2 punti include già il primo nodo
for i = 1, #C do
  eval({C[i].set})
  for j = i + 1, #C do
    if C[i].n + C[j].n <= N + 1 then
      eval({C[i].set, C[j].set})
      if N >= 3 then for k = j + 1, #C do if C[i].n + C[j].n + C[k].n <= N + 2 then eval({C[i].set, C[j].set, C[k].set}) end end end
    end
  end
end
print('{"base":' .. row(base) .. ',"combinazioni":[' .. table.concat(out, ",") .. ']}')
