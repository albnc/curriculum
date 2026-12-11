-- 1) [Nome]{.underline} -> sublinhado (compatível com pandoc 2.9+)
-- 2) {{chave}} -> valor de data/numbers.yaml (passado com --metadata-file)

local numbers = {}

local function fill(s)
  return (s:gsub('{{([%w_]+)}}', function(k)
    if numbers[k] == nil then
      io.stderr:write('[aviso] número não definido: ' .. k .. '\n')
      return '{{' .. k .. '}}'
    end
    return numbers[k]
  end))
end

local function Meta(m)
  for k, v in pairs(m) do numbers[k] = pandoc.utils.stringify(v) end
end

local function Str(el)
  if el.text:find('{{') then el.text = fill(el.text) end
  return el
end

local function Span(el)
  if el.classes:includes('underline') and FORMAT:match('latex') then
    local out = {pandoc.RawInline('latex', '\\underline{')}
    for _, x in ipairs(el.content) do table.insert(out, x) end
    table.insert(out, pandoc.RawInline('latex', '}'))
    return out
  end
end

return {{Meta = Meta}, {Str = Str, Span = Span}}
