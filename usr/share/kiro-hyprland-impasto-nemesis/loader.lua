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

local entry = io.open(defaults .. "/hyprland.lua")
if entry then
    entry:close()
    -- The package's folder first, so modules.* come from it; custom/, appearance.lua and
    -- kirotux_apps.lua are not in it and still come from this folder.
    package.path = defaults .. "/?.lua;" .. package.path
    dofile(defaults .. "/hyprland.lua")
else
    -- The package's copy is gone (files deleted by hand, a broken disk): load the modules kept
    -- in this folder, in impasto's order, so the session still has its keys, and say so.
    for _, name in ipairs({ "monitors", "autostart", "env", "look", "animations", "input", "keybinds", "windowrules" }) do
        for _, mod in ipairs({ "modules." .. name, "custom." .. name }) do
            if package.searchpath(mod, package.path) then
                local ok, err = pcall(require, mod)
                if not ok then print(mod .. ": " .. tostring(err)) end
            end
        end
    end
    local text = "Kiro: " .. defaults .. " is missing, so this folder's own modules/ were loaded."
        .. " Reinstall kiro-hyprland-impasto to fix it."
    print(text)
    pcall(hl.notification.create, { text = text, timeout = 20000 })
end

-- Kiro: KiroTux Hyprland Premium writes the look you change there to appearance.lua in
-- this folder. Keep these lines last. pcall: a missing or broken file never breaks the session.
local ok, err = pcall(require, "appearance")
if not ok and not tostring(err):find("module 'appearance' not found", 1, true) then
    print("appearance.lua: " .. tostring(err))
end
