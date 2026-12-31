-- Misure del gruppo della gemma arg[2] nel build arg[1] → riga MIS {json}
local f=io.open(arg[1]) local xml=f:read("*a") f:close()
dofile("HeadlessWrapper.lua") loadBuildFromXML(xml,"e")
build.configTab.varControls["resistancePenalty"]:SetSel(tonumber(os.getenv("ATTO") or "4")) runCallback("OnFrame")
local gi for i,g in ipairs(build.skillsTab.socketGroupList) do for _,x in ipairs(g.gemList) do if x.nameSpec==arg[2] then gi=i end end end
build.mainSocketGroup=gi build.buildFlag=true runCallback("OnFrame") build.calcsTab:BuildOutput()
local o=build.calcsTab.mainOutput local m=o.Minion or {}
local function n(v) return v and string.format("%.3f",v) or "null" end
print('MIS {"dps":'..n(o.TotalDPS)..',"dot":'..n(o.TotalDotDPS)..',"ign":'..n(o.IgniteDPS)..',"min_dps":'..n(m.CombinedDPS)..',"min_ehp":'..n(m.TotalEHP)..',"min_vita":'..n(m.Life)..',"area":'..n(o.AreaOfEffectMod)..',"min_area":'..n(m.AreaOfEffectMod)..',"durata":'..n(o.Duration)..',"costo":'..n(o.ManaCost)..',"mana_sec":'..n(o.ManaPerSecondCost)..',"vel":'..n(o.Speed)..',"min_vel":'..n(m.Speed)..',"pierce":'..n(o.PierceCount)..',"crit":'..n(o.CritChance)..'}')
