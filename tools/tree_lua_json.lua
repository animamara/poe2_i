-- Converte TreeData/<ver>/tree.lua di PoB2 in JSON (solo nodi e ddsCoords) su stdout.
-- Uso: lua5.1 tree_lua_json.lua <percorso tree.lua> > tree_nodes.json
local f = assert(loadfile(arg[1]))
local t = f()
local function esc(s) return '"' .. s:gsub('\\', '\\\\'):gsub('"', '\\"'):gsub('\n', '\\n'):gsub('\r', '') .. '"' end
local function isarr(v) local n = 0 for _ in pairs(v) do n = n + 1 end return n == #v end
local function enc(v, out)
  local ty = type(v)
  if ty == 'table' then
    if isarr(v) and #v > 0 then
      out[#out+1] = '['
      for i, x in ipairs(v) do if i > 1 then out[#out+1] = ',' end enc(x, out) end
      out[#out+1] = ']'
    else
      out[#out+1] = '{'
      local first = true
      for k, x in pairs(v) do
        if type(x) ~= 'function' then
          if not first then out[#out+1] = ',' end
          first = false
          out[#out+1] = esc(tostring(k)) .. ':'
          enc(x, out)
        end
      end
      out[#out+1] = '}'
    end
  elseif ty == 'string' then out[#out+1] = esc(v)
  elseif ty == 'number' then out[#out+1] = string.format('%.10g', v)
  elseif ty == 'boolean' then out[#out+1] = tostring(v)
  else out[#out+1] = 'null' end
end
local out = {}
enc({nodes = t.nodes, ddsCoords = t.ddsCoords}, out)
io.write(table.concat(out))
