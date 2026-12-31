-- Cambia un supporto nel gruppo di arg[2] (arg[3] → ciascuno di arg[4], separati da virgola) e misura i gruppi elencati in MISURA (virgola).
-- Uso (da src/): ATTO=4 MISURA="Spark,Fireball,Flame Wall" luajit scambio_effetti.lua build.xml "Flame Wall" "Magnified Area I" "A,B" → righe EFF
local f=io.open(arg[1]) local xml=f:read("*a") f:close()
dofile("HeadlessWrapper.lua") loadBuildFromXML(xml,"e")
build.configTab.varControls["resistancePenalty"]:SetSel(tonumber(os.getenv("ATTO") or "4")) runCallback("OnFrame")
local function idx(n) for i,g in ipairs(build.skillsTab.socketGroupList) do for _,x in ipairs(g.gemList) do if x.nameSpec==n then return i,g end end end end
local gi,grp=idx(arg[2]) local j0 for j,x in ipairs(grp.gemList) do if x.nameSpec==arg[3] then j0=j end end
local function mis(tag) local t={} for n in (os.getenv("MISURA") or arg[2]):gmatch("[^,]+") do
  build.mainSocketGroup=idx(n) build.buildFlag=true runCallback("OnFrame") build.calcsTab:BuildOutput()
  local o=build.calcsTab.mainOutput local d=(o.Minion and o.Minion.CombinedDPS) or o.TotalDPS or 0 if d==0 then d=o.TotalDotDPS or 0 end
  t[#t+1]=string.format("%s=%.1f(mana/s %.1f, area %.2f, durata %.2f)",n,d,o.ManaPerSecondCost or 0,o.AreaOfEffectMod or 0,o.Duration or 0) end
 print("EFF",tag,table.concat(t," | ")) end
mis(arg[3])
for nome in arg[4]:gmatch("[^,]+") do for id,gd in pairs(build.data.gems) do if gd.name==nome then
 grp.gemList[j0]={nameSpec=nome,level=1,quality=0,enabled=true,enableGlobal1=true,enableGlobal2=true,count=1,gemId=id,skillId=gd.grantedEffectId,variantId=gd.variantId} end end
 build.skillsTab:ProcessSocketGroup(grp) mis(nome) end
