local f = io.open(arg[1]) local xml = f:read("*a") f:close()
local FROM, TO = tonumber(arg[2]), tonumber(arg[3])
dofile("HeadlessWrapper.lua")
loadBuildFromXML(xml, "eliha")
build.configTab.varControls["resistancePenalty"]:SetSel(tonumber(os.getenv("ATTO") or "1"))
runCallback("OnFrame")
local spec = build.spec
local function esc(s) return (tostring(s or ""):gsub('\\','\\\\'):gsub('"','\\"'):gsub('\n',' ')) end
local function outFor(group)
  build.mainSocketGroup = group
  build.buildFlag = true
  runCallback("OnFrame")
  build.calcsTab:BuildOutput()
  return build.calcsTab:GetMiscCalculator()
end
local SPARK, WARRIOR = tonumber(os.getenv("SPARK_GRP") or "2"), 1
local function cands()
  local l = {}
  for id, node in pairs(spec.nodes) do
    if not node.alloc and node.path and #node.path >= 1 and #node.path <= 3 and not node.ascendancyName
       and node.type ~= "ClassStart" and node.type ~= "AscendClassStart" and node.type ~= "Mastery" and not tostring(node.icon or ""):find("bonusicons") then
      table.insert(l, node)
    end
  end
  table.sort(l, function(a,b) return a.id < b.id end)
  return l
end
local function val(o, k) return o[k] or 0 end
for lvl = FROM, TO do
  local list = cands()
  local calcS, baseS = outFor(SPARK)
  local resS = {}
  local function addset(n) local t = {} for _, p in ipairs(n.path) do t[p] = true end return t end
  for _, n in ipairs(list) do resS[n.id] = calcS({ addNodes = addset(n) }) end
  local calcW, baseW = outFor(WARRIOR)
  local rows = {}
  for _, n in ipairs(list) do
    local oW = calcW({ addNodes = addset(n) })
    local pids = {} for _, p in ipairs(n.path) do table.insert(pids, tostring(p.id)) end
    local oS = resS[n.id]
    local mW = baseW.Minion and baseW.Minion.CombinedDPS or 0
    local mWn = oW.Minion and oW.Minion.CombinedDPS or 0
    table.insert(rows, string.format('{"id":%d,"path":[%s],"nome":"%s","tipo":"%s","stats":"%s","vita":%.2f,"es":%.2f,"res_fuoco":%.1f,"res_freddo":%.1f,"res_fulmine":%.1f,"res_caos":%.1f,"spirito":%.1f,"spark":%.4f,"flame":0,"minion":%.4f,"armatura":%.1f}',
      n.id, table.concat(pids, ","), esc(n.dn), esc(n.type), esc(table.concat(n.sd or {}, " · ")), val(oS,"Life"), val(oS,"EnergyShield"), val(oS,"FireResist"), val(oS,"ColdResist"), val(oS,"LightningResist"), val(oS,"ChaosResist"), val(oS,"Spirit"), val(oS,"CombinedDPS"), mWn, val(oS,"Armour")))
  end
  print(string.format('LEVEL %d {"base":{"vita":%.2f,"es":%.2f,"res_fuoco":%.1f,"res_freddo":%.1f,"res_fulmine":%.1f,"res_caos":%.1f,"spirito":%.1f,"spark":%.4f,"minion":%.4f,"armatura":%.1f},"candidati":[%s]}',
    lvl, val(baseS,"Life"), val(baseS,"EnergyShield"), val(baseS,"FireResist"), val(baseS,"ColdResist"), val(baseS,"LightningResist"), val(baseS,"ChaosResist"), val(baseS,"Spirit"), val(baseS,"CombinedDPS"), baseW.Minion and baseW.Minion.CombinedDPS or 0, val(baseS,"Armour"), table.concat(rows, ",")))
  io.stdout:flush()
  -- scelta consigliata letta da stdin (id), oppure stop
  local pick = io.read("*l")
  if not pick or pick == "" then break end
  local node = spec.nodes[tonumber(pick)]
  spec:AllocNode(node)
  spec:BuildAllDependsAndPaths()
  build.buildFlag = true
  runCallback("OnFrame")
end
