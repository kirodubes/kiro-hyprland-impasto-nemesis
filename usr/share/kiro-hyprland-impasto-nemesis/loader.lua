-- kiro-layered-loader
-- Kiro Hyprland Impasto: this file only loads Kiro's defaults, then your own changes.
--
-- Kiro's config (hyprland.lua + modules/) is read from the package's read-only copy below,
-- so a package update reaches this session without copying anything into this folder.
-- Your changes go into custom/<module>.lua in this folder: each one runs right after the Kiro
-- module of the same name (custom/look.lua after look.lua). To change a key, hl.unbind it first.
-- KiroTux Hyprland Premium writes appearance.lua here. The modules/ folder here is no longer
-- read; your hyprland.lua from before the switch is kept in .kiro-before-layered-*/.

local defaults = "/usr/share/kiro/kiro-hyprland-impasto/kiro-hyprland-impasto"

-- The package's folder first, so modules.* come from it; custom/, appearance.lua and
-- kirotux_apps.lua are not in it and still come from this folder.
package.path = defaults .. "/?.lua;" .. package.path
dofile(defaults .. "/hyprland.lua")

-- Kiro: KiroTux Hyprland Premium writes the look you change there to appearance.lua in
-- this folder. Keep these lines last. pcall: a missing or broken file never breaks the session.
local ok, err = pcall(require, "appearance")
if not ok and not tostring(err):find("module 'appearance' not found", 1, true) then
    print("appearance.lua: " .. tostring(err))
end
