-- We ❤️ Omarchy: bright-red-to-hot-pink active border.
-- Current Omarchy regenerates this from colors.toml (hyprland_active_border).
local active_border_color = { colors = { "rgba(ff1f4bff)", "rgba(ff5fa2ff)" }, angle = 45 }
local inactive_border_color = "rgba(1f0a12aa)"

hl.config({
  general = {
    col = {
      active_border = active_border_color,
      inactive_border = inactive_border_color,
    },
  },

  group = {
    col = {
      border_active = active_border_color,
      border_inactive = inactive_border_color,
    },
  },
})
