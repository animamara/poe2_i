-- Ogni nodo non preso raggiungibile in al massimo N punti (default 6), valutato da solo con il suo cammino.
-- Uso (da PathOfBuilding-PoE2/src): ATTO=3 GRP=<gruppo principale> PUNTI=6 luajit passivi_cammini.lua build.xml > out.json
local f = io.open(arg[1]) local xml = f:read("*a") f:close()
dofile("HeadlessWrapper.lua")
loadBuildFromXML(xml, "eliha")
build.configTab.varControls["resistancePenalty"]:SetSel(tonumber(os.getenv("ATTO") or "1"))
build.mainSocketGroup = tonumber(os.getenv("GRP") or "1")
build.buildFlag = true runCallback("OnFrame") build.calcsTab:BuildOutput()
local calc, base = build.calcsTab:GetMiscCalculator()
local spec = build.spec
local N = tonumber(os.getenv("PUNTI") or "6")
local K = {"Life","EnergyShield","Mana","ManaRegenRecovery","FireResist","ColdResist","LightningResist","Str","Int","Dex","Spirit","CombinedDPS","Armour"}
local function row(o) local t = {} for _, k in ipairs(K) do table.insert(t, string.format('"%s":%.2f', k, o[k] or 0)) end
  local m = o.Minion and (o.Minion.CombinedDPS or o.Minion.TotalDPS) or 0
  table.insert(t, string.format('"MinionDPS":%.2f', m)) return "{" .. table.concat(t, ",") .. "}" end
local function esc(s) return (tostring(s or ""):gsub('\\','\\\\'):gsub('"','\\"'):gsub('\n',' ')) end
local out = {}
for id, node in pairs(spec.nodes) do
  if not node.alloc and node.path and #node.path >= 1 and #node.path <= N and not node.ascendancyName
     and node.type ~= "ClassStart" and node.type ~= "AscendClassStart" and node.type ~= "Mastery" and not tostring(node.icon or ""):find("bonusicons") then
    local add, nm = {}, {}
    for _, p in ipairs(node.path) do add[p] = true table.insert(nm, '{"id":' .. p.id .. ',"nome":"' .. esc(p.dn) .. '","stats":"' .. esc(table.concat(p.sd or {}, " · ")) .. '"}') end
    local o = calc({ addNodes = add })
    table.insert(out, '{"id":' .. id .. ',"notable":' .. tostring(node.type == "Notable") .. ',"punti":' .. #node.path .. ',"nodi":[' .. table.concat(nm, ",") .. '],"v":' .. row(o) .. '}')
  end
end
print('{"base":' .. row(base) .. ',"cammini":[' .. table.concat(out, ",") .. ']}')
