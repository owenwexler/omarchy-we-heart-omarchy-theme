-- We ❤️ Omarchy: aether.nvim fed the theme palette, with red, crimson and
-- pink syntax. Current Omarchy regenerates neovim.lua from colors.toml when
-- the theme is installed from git; this file serves hand-installed copies.
return {
  {
    "omacom/aether.nvim",
    branch = "v3",
    name = "aether",
    priority = 1000,
    opts = {
      -- Valentine's syntax: blush strings, bright red keywords, hot pink
      -- functions, crimson types, white identifiers on true black.
      on_highlights = function(hl, c)
        local red, crimson = "#ff1f4b", "#dc143c"
        local pink, blush = "#ff5fa2", "#ffc2d6"
        hl.String = { fg = blush }
        hl.Character = { fg = blush }
        hl.Keyword = { fg = red, bold = true, italic = true }
        hl.Conditional = { fg = red }
        hl.Repeat = { fg = red }
        hl.Exception = { fg = red }
        hl.Define = { fg = red }
        hl.Function = { fg = pink, bold = true }
        hl.Statement = { fg = red, bold = true }
        hl.Include = { fg = red }
        hl.Type = { fg = crimson, bold = true }
        hl.StorageClass = { fg = crimson }
        hl.Structure = { fg = crimson }
        hl.Typedef = { fg = crimson }
        hl.Identifier = { fg = "#ffffff" }
        hl.Constant = { fg = "#ff9ec7" }
        hl.Number = { fg = "#ff6a55" }
        hl.Title = { fg = red, bold = true }
        hl.CursorLineNr = { fg = red, bold = true }
        hl.FloatBorder = { fg = red, bg = c.bg_float }
        hl.WinSeparator = { fg = "#4a0d1f" }
      end,
      colors = {
        bg = "#000000",
        dark_bg = "#0a0507",
        darker_bg = "#050203",
        lighter_bg = "#1f0a12",

        fg = "#ffffff",
        dark_fg = "#b39aa3",
        light_fg = "#ffd6e6",
        bright_fg = "#ffffff",
        muted = "#9a7a85",

        red = "#ff1f4b",
        yellow = "#ff9a8a",
        orange = "#ff6a55",
        green = "#ffc2d6",
        cyan = "#ff9ec7",
        blue = "#ff5fa2",
        magenta = "#dc143c",
        brown = "#b5294a",

        bright_red = "#ff667f",
        bright_yellow = "#ffbdb0",
        bright_green = "#ffe3ee",
        bright_cyan = "#ffc2dc",
        bright_blue = "#ff8cc0",
        bright_magenta = "#f0446a",

        accent = "#ff1f4b",
        cursor = "#ffffff",
        foreground = "#ffffff",
        background = "#000000",
        selection = "#4a0d1f",
        selection_foreground = "#ffffff",
        selection_background = "#4a0d1f",
      },
    },
  },
  {
    "LazyVim/LazyVim",
    opts = {
      colorscheme = "aether",
    },
  },
}
