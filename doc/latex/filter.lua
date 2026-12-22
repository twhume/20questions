-- Two things plain LaTeX does badly with our Markdown: long lines in code blocks (our prompts) run off the page,
-- and long file names and checksums in code spans cannot break across lines.

local special = {
  ["\\"] = "\\textbackslash{}", ["{"] = "\\{", ["}"] = "\\}", ["%"] = "\\%", ["$"] = "\\$", ["&"] = "\\&",
  ["#"] = "\\#", ["_"] = "\\_", ["^"] = "\\^{}", ["~"] = "\\textasciitilde{}",
}

local function escape(s)
  return (s:gsub("[\\{}%%$&#_^~]", special))
end

-- A code block becomes wrapped typewriter text, keeping its line breaks and blank lines.
function CodeBlock(el)
  local out, previous_blank = {}, true
  for line in (el.text .. "\n"):gmatch("(.-)\n") do
    if line == "" then
      out[#out + 1] = "\n\n"
      previous_blank = true
    else
      out[#out + 1] = (previous_blank and "" or "\\\\\n") .. escape(line)
      previous_blank = false
    end
  end
  return pandoc.RawBlock("latex", "\\begin{quote}\\ttfamily\\small\\raggedright\n" .. table.concat(out)
    .. "\n\\end{quote}")
end

-- A long code span may break after a slash, dot, hyphen or underscore, and every eight characters of a checksum.
function Code(el)
  if #el.text < 25 then
    return nil
  end
  local s = el.text:gsub("(%x%x%x%x%x%x%x%x)", "%1\1")
  s = escape(s):gsub("([/%.%-])", "%1\1"):gsub("\\_", "\\_\1"):gsub("\1+", "\\allowbreak{}")
  return pandoc.RawInline("latex", "\\texttt{" .. s .. "}")
end

-- A link whose text is a bare address may break after a slash or a dot.
function Link(el)
  local text = pandoc.utils.stringify(el.content)
  if #el.content == 1 and el.content[1].t == "Str" and #text > 20 and text:find("/") then
    local s = escape(text):gsub("([/%.])", "%1\\allowbreak{}")
    return pandoc.RawInline("latex", "\\href{" .. el.target:gsub("([%%#])", "\\%1") .. "}{" .. s .. "}")
  end
end
