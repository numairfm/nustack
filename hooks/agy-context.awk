# Emit Antigravity SessionStart JSON envelope from plain text on stdin/file.
# Run under LC_ALL=C for byte-safe escaping.
function esc(s,    out, i, c) {
  if (!esc_ready) {
    for (i = 1; i < 32; i++) esc_ctl[sprintf("%c", i)] = 1
    esc_ctl[sprintf("%c", 127)] = 1
    delete esc_ctl["\t"]
    delete esc_ctl["\r"]
    esc_ready = 1
  }
  out = ""
  for (i = 1; i <= length(s); i++) {
    c = substr(s, i, 1)
    if (c == "\\") out = out "\\\\"
    else if (c == "\"") out = out "\\\""
    else if (c == "\t") out = out "\\t"
    else if (c == "\r") out = out "\\r"
    else if (!(c in esc_ctl)) out = out c
  }
  return out
}

{ lines[++n] = $0 }

END {
  out = ""
  for (i = 1; i <= n; i++) out = out (i > 1 ? "\\n" : "") esc(lines[i])
  print "{\"injectSteps\":[{\"systemMessage\":{\"systemMessage\":\"" out "\"}}]}"
}
