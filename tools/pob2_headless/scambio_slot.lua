-- Per un supporto montato: DPS (ed EHP del servitore) con ogni altro supporto dello STESSO attributo al suo posto,
-- gradi 1..MAXT (default 4), esclusi gradi 0 (lignaggio), quelli già nel gruppo e Controlled Destruction su servitori e Spark.
-- Uso (da PathOfBuilding-PoE2/src): ATTO=4 luajit scambio_slot.lua build.xml "gemma" "supporto montato" → righe ALT\tnome\tgrado\tdps\tehp
local f=io.open(arg[1]) local xml=f:read("*a") f:close()
dofile("HeadlessWrapper.lua") loadBuildFromXML(xml,"e")
build.configTab.varControls["resistancePenalty"]:SetSel(tonumber(os.getenv("ATTO") or "4")) runCallback("OnFrame")
local MAXT=tonumber(os.getenv("MAXT") or "4")
local gi,grp for i,g in ipairs(build.skillsTab.socketGroupList) do for _,x in ipairs(g.gemList) do if x.nameSpec==arg[2] then gi=i grp=g end end end
local function misura() build.mainSocketGroup=gi build.buildFlag=true runCallback("OnFrame") build.calcsTab:BuildOutput()
 local o=build.calcsTab.mainOutput local m=o.Minion
 if m then return m.CombinedDPS or 0, m.TotalEHP or 0 end
 local d=o.TotalDPS or 0 if d==0 then d=o.TotalDotDPS or 0 end return d, 0 end
local j0,old for j,x in ipairs(grp.gemList) do if x.nameSpec==arg[3] then j0=j old=x end end
local od=old.gemData
local function attr(g) if (g.reqStr or 0)>0 then return "S" elseif (g.reqDex or 0)>0 then return "D" elseif (g.reqInt or 0)>0 then return "I" end return "-" end
local d0,e0=misura() print("BASE",arg[3],string.format("%.1f\t%.0f",d0,e0))
local ha={} for _,x in ipairs(grp.gemList) do ha[x.nameSpec]=true end
local minion=grp.gemList[1].gemData and grp.gemList[1].gemData.tags and grp.gemList[1].gemData.tags.minion
for id,gd in pairs(build.data.gems) do
 local t=tonumber(gd.Tier) or 0
 if gd.grantedEffect and gd.grantedEffect.support and t>=1 and t<=MAXT and attr(gd)==attr(od) and not ha[gd.name]
   and not (gd.name=="Controlled Destruction" and (minion or arg[2]=="Spark")) then
  grp.gemList[j0]={nameSpec=gd.name,level=1,quality=0,enabled=true,enableGlobal1=true,enableGlobal2=true,count=1,gemId=id,skillId=gd.grantedEffectId,variantId=gd.variantId}
  build.skillsTab:ProcessSocketGroup(grp)
  local d,e=misura() print("ALT",gd.name,t,string.format("%.1f\t%.0f",d,e))
 end
end
