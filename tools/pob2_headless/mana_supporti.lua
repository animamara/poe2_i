-- DPS e mana al secondo di Spark e Fireball con un supporto in più. Uso: luajit mana_supporti.lua build.xml
local f=io.open(arg[1]) local xml=f:read("*a") f:close()
dofile("HeadlessWrapper.lua") loadBuildFromXML(xml,"eliha")
build.configTab.varControls["resistancePenalty"]:SetSel(2) runCallback("OnFrame")
local function go(nome,sup)
 local gi,grp for i,g in ipairs(build.skillsTab.socketGroupList) do for _,x in ipairs(g.gemList) do if x.nameSpec==nome then gi=i grp=g end end end
 local add if sup then for id,gd in pairs(build.data.gems) do if gd.name==sup and gd.grantedEffect and gd.grantedEffect.support then add={nameSpec=sup,level=1,quality=0,enabled=true,enableGlobal1=true,enableGlobal2=true,count=1,gemId=id,skillId=gd.grantedEffectId,variantId=gd.variantId} end end table.insert(grp.gemList,add) build.skillsTab:ProcessSocketGroup(grp) end
 build.mainSocketGroup=gi build.buildFlag=true runCallback("OnFrame") build.calcsTab:BuildOutput()
 local o=build.calcsTab.mainOutput
 print("ROW",nome,sup or "-",string.format("dps=%.1f costo=%.1f al_sec=%.1f regen=%.1f vel=%.2f crit=%.1f",o.TotalDPS or 0,o.ManaCost or 0,o.ManaPerSecondCost or 0,o.ManaRegenRecovery or o.ManaRegen or 0,o.Speed or 0,o.CritChance or 0))
 if add then table.remove(grp.gemList) build.skillsTab:ProcessSocketGroup(grp) end
end
for _,s in ipairs({false,"Unleash","Controlled Destruction","Considered Casting","Ambrosia I"}) do go("Spark",s or nil) end
for _,s in ipairs({false,"Unleash","Considered Casting","Minion Pact I","Rapid Casting I"}) do go("Fireball",s or nil) end
