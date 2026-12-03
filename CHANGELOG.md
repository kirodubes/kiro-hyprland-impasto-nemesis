# Changelog

## 2026.12.03

### What Changed
- **A user made before the edition was installed can now log in.** Such a user has no
  `~/.config/kiro-hyprland-impasto`, and Hyprland 0.57 refuses a `--config` path that does not exist: the login fell
  straight back to the greeter (found on picard, where Impasto was added to a Niri install). At login the folder is now
  created from skel (the loader), with impasto's profile folder and the edition's wallpapers when missing.
- **Changed Kiro defaults in impasto's own settings now reach existing users** (layered defaults, step 1 "profile
  layer"). impasto saves every setting, so a new default key or idle time in Kiro's profile only reached fresh
  installs. A migration table now lists each change; at login a value that still equals the old Kiro default is
  updated, once per user. A setting the user chose is never touched, also not later. The table ships empty: the first
  real entry comes with the next default change.
- **Layered defaults now also reach users installed from the ISO.** The installer strips the live-only Calamares
  lines from `modules/autostart.lua`, so on every ISO install that file matched no shipped version and the whole
  config counted as "edited": the loader was never swapped in. Found on riker (KiroTux Impasto ISO install) in the
  break test of 26.12-02; picard's earlier test started from a package install, so it never had the stripped file.
- **Fixes to the edition's scripts and wallpapers now reach existing users** (layered defaults, step 2). `scripts/`
  (gsettings import, Alacritty colours) and `bg/` stayed per-user copies, because `autostart.lua` and Kiro's profile
  use them by path. Once a user has the loader, an unedited older copy is now replaced at login; edited files and links
  are kept; a missing script is put back, a deleted wallpaper is not.
- Synced with production (bar per screen, first-session settings watch, mako drop-in fix).

### Technical Details
- `first_login()` now hands the copying to `kiro-seed-config` (kiro-system-files, guarded), the helper every
  Kiro tiling-WM launcher shares: still only when the config folder is missing, still with the profile folder and
  the wallpapers in that first login. It writes to `~/.local/share` (as ATT does), so a custom `XDG_DATA_HOME` is no
  longer followed for those two.
- `usr/share/kiro-hyprland-impasto-nemesis/migrate-profile.py`, run by the session wrapper with `python3 -I` before
  `exec` (`|| true`). Reads `profile-migrations.json` (`id`, `key`, optional `binding` inside the `keys` map, `old`,
  `new`; `null` = absent). Targets: `settings.json`, the non-active profiles in `profiles.json` (the active one's copy
  there is refreshed from `settings.json` on a switch, so it is left alone) and the user's `1-kiro.json` (what a reset
  state folder or Import reads). Strict comparison via `json.dumps` (`True == 1` in Python). All files are parsed and
  changed in memory first, then written via temp + `os.replace`, with a backup of the changed ones; a parse error
  exits non-zero with nothing written. Skips when `settings.json` is missing (fresh install: the profile already has
  the new values) or when `qs` runs; the guard matches `qs` itself only, since impasto's helpers (`clipboard.py`,
  `stats.py`) keep `quickshell/impasto` in their command line and outlive it (found on riker).
- Recipe: `shipped-hashes.txt` also holds every committed version with `kiro_final`'s
  `sed '/Live ISO only/,/calamares_polkit/d'` applied (38 hashes); riker's installed `autostart.lua` is in the list.
- Break test of 26.12-02 on riker (installed wrapper run with a fake `uwsm` against throwaway homes): 35 PASS, 2 FAIL.
  Fixed after it: the stripped-autostart case above; a symlinked `settings.json` was replaced by a file (now written
  through to the link's target); and, from reading the guard again, another user's running shell blocked this
  user's migrations (`pgrep -u` the current user now).
- Break test of 26.12-03 on riker: 42 PASS, 0 FAIL, plus another user's running shell (no block), two logins at once
  (10 of 10 correct, no temp files left) and a write failing halfway (nothing recorded, the next login completes it).
  One more fix: a table entry whose `new` has another JSON type than `old` is skipped (`_shape()`), since impasto
  drops such a value and falls back to upstream's default.
- **26.12-04 installed on riker and broken-tested: 53 PASS, 0 FAIL** (all cases above plus the wrong-type entries,
  int to float allowed). Real logout + login on riker's ISO install: loader swapped in with a backup, no "edited"
  note, Hyprland + `qs` up, 201 binds, no config errors, `qs` owns notifications, no user-journal warnings.
- `first_login()` in the session wrapper, before `layer_defaults`: only when the config folder is absent and not a
  link, `cp -r` the skel folder, then `$XDG_DATA_HOME/impasto` and each skel wallpaper when missing. Only in that
  branch, so a profile folder or wallpaper the user deletes later stays deleted. `kirotux-break-test.sh` now checks
  that the config file exists after a no-folder login: every production Hyprland and niri edition fails that check.
- `refresh_files()` in the session wrapper, after `layer_defaults`, only when `hyprland.lua` is the loader: for each
  golden `scripts/*.sh` and `bg/*`, skip a link or an identical file, replace a file whose hash is in the list
  (`cp -p` to `.new` + `mv`, `.new` removed on failure), put a missing script back, never re-add a missing wallpaper.
  Same pattern as kiro-niri-dms-nemesis `refresh_scripts()`; skel stays identical to production. The recipe now
  hashes every committed version of `scripts/` and `bg/` too (43 hashes). Tested on the main dev machine with the
  wrapper pointed at a scratch golden copy: older script updated with its exec bit, edited and linked kept, missing
  script back, deleted wallpaper stays gone, changed wallpaper kept, read-only folder leaves no `.new`, swap + refresh
  in one login, second login changes nothing.
- **26.12-06 installed on riker and break-tested: 46 PASS, 0 FAIL, 0 SKIP**, the 7 new refresh cases included.
  riker's real `scripts/` and `bg/` already match the package, so its next login has nothing to refresh.
- Also installed on picard (next to kiro-niri-dms-nemesis, a box that never ran an Impasto session): break test
  69 PASS, 0 FAIL for both twins; the one SKIP is the notification check, which needs a running Impasto session.
- **26.12-07 on picard, real logins through a temporary SDDM autologin (restored afterwards):** a user without the
  folder logs in (folder, loader, profile and wallpapers created; Kiro desktop on screen, 201 binds, no config
  errors, `qs` owns notifications); an edited pre-layered config is left alone with `LAYERED-DEFAULTS.txt` naming
  `modules/look.lua` and the session runs on it (201 binds); with the golden copy moved aside for one login, the
  "Kiro defaults missing" notification shows on screen and the user's own `modules/` load (201 binds). This closes
  step 3 (U13 and the real-login edited case). Switching from a niri session needed `systemctl --user stop
  niri.service` first: uwsm refuses while another compositor's graphical-session target is active.
- Why a migration and no QML patch: audit of v0.6.3 `SettingsService` (a `JsonAdapter` writing the whole store) and
  `ProfileService.offerShipped()` (each shipped profile read once, recorded in `offered`). No patch to re-apply at
  every impasto bump, no wait on upstream.
- Tested offline on copies of riker's files (unedited user, user-chosen values, rerun, second profile, fresh, broken
  JSON, bool vs number, formatting kept) and live on riker (Impasto 26.12-03): shell stopped, migration run with a
  test table, shell restarted: `idleScreen` 20, `keys.tsv` regenerated with the changed, added and dropped
  bindings. Original files restored byte-identical afterwards.

### Files Modified
- `usr/share/kiro-hyprland-impasto-nemesis/migrate-profile.py` (new), `profile-migrations.json` (new)
- `usr/bin/kiro-hyprland-impasto-session`
- `CLAUDE.md`, `CHANGELOG.md`
- Recipe: `~/KIRO-PKG-BUILD-APPS/kiro-hyprland-impasto-nemesis/PKGBUILD` (installs both files)

## 2026.12.02

### What Changed
- **mako works again in the other editions on a machine with Impasto (nemesis) installed.** The `mako.service` drop-in
  that keeps mako out of this edition used `pgrep -f` with a plain pattern, and that pattern also matched the
  drop-in's own `sh -c` line. The condition was therefore always true: mako was refused in every session of that user,
  including the waybar editions that need it.

### Technical Details
- `pgrep -f "[k]iro-hyprland-impasto/hyprland[.]lua"`: the brackets keep the regex from matching its own text. No
  backslash, since systemd parses escapes in Exec lines. Proven from a script file (plain pattern: exit 1 without
  Hyprland; bracket pattern: 0 without, 1 with a process carrying the config path) and on riker in Hyprland DMS + Niri
  DMS sessions with the same pattern for kiro-hyprland-dms.

### Files Modified
- `usr/lib/systemd/user/mako.service.d/kiro-hyprland-impasto.conf`

## 2026.12.01

### What Changed
- **Bar on or off per screen** (Kiro patch 11; Erik: "all kirotux isos have the possibility to either show the bar or
  not on any screen"). A screen whose bar is switched off has no bar and no reserved band (windows reach the top). The
  island (notifications, media, panels) never moves to such a screen: it stays on the first screen that still has a
  bar (Erik's choice A). The setting is a list in impasto's settings file, written by the KiroTux premium app's
  Displays page, and applies at once without a restart.
- Tested on riker (KiroTux Hyprland Impasto, 3 screens) with the patched tree run as `qs -p ~/impasto-test`: the
  unpatched shell ignores the key (all bars, 48 px bands); patched: bar on screen 3 only (bands 0/0/48), on 1 + 3,
  on all three, each by screenshot; with focus on a screen without a bar, `notify-send` showed on screen 3.
- **Built as 26.12-01** and installed on riker with kirotux-hyprland-premium 26.12-02 (`pacman -Qkk` 0 altered):
  the app's real switches give the same results on the installed shell.

- **Fresh installs: the shell now sees outside changes in its first session** (Kiro patch 12). On riker's fresh
  KiroTux Impasto v26.12.01 install, the premium app's bar switches and screen order did nothing until the next login
  (Erik: "when i press keep - it actually sets it back"). Reproduced by starting the shell with no
  `~/.local/state/quickshell`: unpatched, hiding the bar on two screens left all bands at 48 px; patched, 0/0/48 at once.
  **Built as 26.12-02** and installed on riker's KiroTux Impasto install with kirotux-hyprland-premium 26.12-04 (`pacman -Qkk`
  0 altered): in a first start without the state folder, bars off on screens 1 + 2 gave 0/0/48 at once, and Displays
  Apply + Keep kept the desk order, also after another page's reload.
### Technical Details
- `SettingsService.qml`: `rewatch` Timer (500 ms) restarted from `onLoadFailed` (FileNotFound) toggles `watchChanges`
  off and on once the first write has created the file.
- `SettingsService.qml`: Store `property var barHiddenScreens: []` + alias; `barShownOn(name)` tolerates a missing or
  non-list value (hides nothing).
- `shell.qml`: `barScreenName` replaces `liveScreenName` only in the bars' `live` binding; `claimIsland()` returns early
  for a hidden screen, so a hover on the (transparent) hidden surface can't pull the island there. With every bar off
  (only by hand) it falls back to `liveScreenName`.
- `Bar.qml` `painted`, `BarReserve.qml` `exclusiveZone`, `ScreenCorners.qml` `topCovered` check `barShownOn()`.
- `CLAUDE.md`: patch 11 with its anchors.

### Files Modified
- `etc/xdg/quickshell/impasto/services/SettingsService.qml`, `shell.qml`, `bar/Bar.qml`, `bar/BarReserve.qml`,
  `ScreenCorners.qml`
- `CLAUDE.md`, `CHANGELOG.md`

## 2026.11.29

### What Changed
- New testing twin `kiro-hyprland-impasto-nemesis` (opt-in, not on any ISO). It pilots layered defaults: Kiro's
  Hyprland config is read from the package, so a package update reaches users who already have the edition, without
  `skell`. User changes go into `custom/<module>.lua`, and the premium app's `appearance.lua` still loads last.
  Existing configs switch at the next login only when they were never edited; edited ones are left alone with a note.

### Technical Details
- `usr/share/kiro-hyprland-impasto-nemesis/loader.lua` becomes `~/.config/kiro-hyprland-impasto/hyprland.lua`. It
  prepends the golden copy `/usr/share/kiro/kiro-hyprland-impasto/kiro-hyprland-impasto` to `package.path` (so
  `modules.*` come from the package, `custom.*`, `appearance` and `kirotux_apps` from the user's folder), `dofile`s
  its `hyprland.lua`, and keeps the `pcall(require, "appearance")` mark the premium app looks for. `--config` stays on
  the user's file: the premium app derives the edition and its write folder from that path, and the premium hint and
  the mako drop-in match on it. A user who goes back to production keeps a working loader, because production ships
  the same golden copy.
- `usr/bin/kiro-hyprland-impasto-session`: `layer_defaults()` runs before `exec`, as the user. A file that already
  starts with `-- kiro-layered-loader` is a no-op. When `hyprland.lua` and every `modules/*` match
  `shipped-hashes.txt`, `hyprland.lua` is backed up to `.kiro-before-layered-<date>/` and replaced (temp + `mv`).
  Anything else writes `LAYERED-DEFAULTS.txt` once. A `hyprland.lua` that is a symbolic link counts as user-managed
  (a dotfiles setup) and is never replaced: found on picard, where the first version replaced the link with a file. `modules/` stays (never read under the loader; the premium app's
  cursor fallback reads `modules/env.lua`). Called with `|| true`, so a failure never blocks the session.
- Hardened after the picard test run ("try to break it"):
  - The loader falls back to the user's own `modules/` (and `custom/`), in impasto's order, when the package copy
    is missing, with a Hyprland notification saying so. Before, only 3 binds loaded and nothing was shown.
  - The wrapper also brings an older loader up to date, but only one that is unedited (its hash is in the list) and
    not a link. Without this, a loader fix would never reach users who already have the loader, the same problem
    in miniature.
- The recipe generates `shipped-hashes.txt` from git history (every committed version of `hyprland.lua` and
  `modules/*.lua`), which is why the twin is a full-history clone. Checked on the build machine: `Hyprland --verify-config` gives
  "config ok" on the loader; golden module, then custom, then appearance load in that order, a stale user
  `modules/` file never loads; the four wrapper cases (unedited, edited, already loader, read-only folder) behave.
- Tested on picard (real Hyprland session, upgrade from production 26.11-17): the swap at login (backup kept), a
  changed Kiro default reaching the user without `skell` (the control with the old file kept the old value),
  `custom/` over Kiro, `appearance.lua` over `custom/`, broken `custom/` and `appearance.lua` (rest loads), stale
  user `modules/` ignored, `hl.unbind` + rebind, stable `package.path` over reloads, the premium app (edition
  detection, loader check, impasto contract 18/0, live GUI test 49/0), the wrapper against edited, extra-module,
  link, CRLF, missing, read-only, space-in-path and repeated-run homes, and going back to production with the loader
  left in place (201 binds, no errors).

### Files Modified
- `usr/share/kiro-hyprland-impasto-nemesis/loader.lua` (new)
- `usr/bin/kiro-hyprland-impasto-session`
- `CLAUDE.md`, `README.md`, `CHANGELOG.md`

## 2026.11.19

### What Changed
- The terminal no longer shows a red config error when a noctalia edition is used on the same account after this
  one. impasto's starter Alacritty config had its import list on one line; noctalia's Alacritty template then added
  its own import without a comma and broke the file (seen on picard).

### Technical Details
- `scripts/alacritty-colours.sh` writes the `import` list over several lines with a trailing comma, the shape
  noctalia's `apply.sh` (line 67, a sed that puts `"path",` before the closing `]`) expects. Its result is then
  valid TOML; noctalia's import comes last, so its colours win in noctalia sessions. Existing configs are never
  edited, so a file already broken this way needs a hand fix.

### Files Modified
- `etc/skel/.config/kiro-hyprland-impasto/scripts/alacritty-colours.sh`

## 2026.11.18

### What Changed
- Catppuccin Latte (impasto's only light palette) no longer makes the shell unreadable: the island at the top and
  the desktop widgets are black in every palette, but took Latte's dark grey text. They now keep their white text
  on a light palette and only take its accent colours; GTK and Qt apps still turn light. The KiroTux premium app's
  Light choice uses this palette.

### Technical Details
- Kiro patch 10 in `theme/Theme.qml`: `apply()` skips `background`, `surface`, `surfaceHover`, `border`, `text`
  and `textMuted` when the palette's `background` has a luminance above 0.5. `ThemeService.pushTerminal()` sends
  the `Palettes` entry itself to `theme_manager.py`, so the GTK/Qt/terminal push is unchanged.
- Tested in the QEMU VM (installed KiroTux Hyprland Impasto): patched file in place, shell restarted, `theme set
  catppuccin_latte`: island clock/icons and every desktop card white on black, Thunar light.

### Files Modified
- `etc/xdg/quickshell/impasto/theme/Theme.qml`, `CLAUDE.md`

## 2026.11.16

### What Changed
- impasto updated from v0.6.2 to v0.6.3. The dock gets an "Only over windows" choice (Settings -> Dock): with
  autohide on, it stays out on an empty workspace and hides once a window opens there. Off by default, so the Kiro
  dock behaves as before.
- Camera fixes: the camera effects no longer leak a frame on every gesture read, and the virtual camera stays off
  until it is switched on (a call with effects costs a CPU core). This applies to new users; a saved setting stays.

### Technical Details
- Pristine import `b22d25a` on `impasto-upstream` (tag commit `311b808`), merged into `main` (`2c0c4c6`) without
  conflicts: 6 shell files changed upstream, the only Kiro-patched one (`theme/Tr.qml`, patch 2) merged cleanly.
  Upstream profiles unchanged, no new keys, no new packages; `1-kiro.json` needs no new line.
- Tested as an upgrade on picard (real KiroTux Impasto install, Hyprland 0.57.2, quickshell 0.3.2): local build
  `26.11-14.1` over `26.11-14` with `pacman -U` (`pacman -Qkk` 0 altered, nothing in `/usr` or `/etc` owned by the
  user), shell restarted. Contract 18 PASS / 0 FAIL and live premium test 49 PASS / 0 FAIL, both before and after
  (current premium tree via `KHP_APP_DIR`); `~/.config` restored; `qs` owns the notifications; `hyprctl
  configerrors` empty.

### Files Modified
- `UPSTREAM`, `etc/xdg/quickshell/impasto/` (`dock/Dock.qml`, `scripts/camera.py`, `services/DockService.qml`,
  `services/SettingsService.qml`, `settings/DockSection.qml`, `theme/Tr.qml`), `CLAUDE.md`

## 2026.11.14

### What Changed
- impasto updated from v0.6.1 to v0.6.2. New in the shell: an on-screen keyboard, a keyboard-layout piece and a
  devices piece for the bar (with a matching desktop widget), scratchpads you define in Settings -> Scratchpads
  (each with its own key and command), a media panel, more rows in the workspace overview with scratchpad tiles,
  and a notification badge. Four new shell actions (arrange the desktop widgets, open the media panel, open
  Wi-Fi/Bluetooth/Sound, dismiss the notification) and the on-screen keyboard come unbound; set them in
  Settings -> Keys.
- The Kiro keys stay as they were: upstream moved Maximise to `super + shift + F` (Kiro's file manager), focus
  screen to `super + ctrl + arrows` (Kiro's groups) and game mode to `super + shift + G`; the Kiro profile keeps
  ours, and upstream's new "send the window to the screen" stays unbound because its key is taken.
- The on-screen keyboard needs `ydotool` (new optdepend in the recipe).

### Technical Details
- Pristine import `76d2391` on `impasto-upstream` (tag commit `c4753e5`), merged into `main` (`9e0615e`).
  Not imported: upstream's new `~/.local/share/impasto/camera/` sample images (no licence, like the wallpapers).
- Conflicts: `keybinds.lua` keeps Kiro's Maximise/Float keys, the CTRL-follow / SHIFT-send workspace loop and game
  mode on `SUPER + ALT + SHIFT + G`, and adds upstream's unbound osk line; `DynamicIsland.qml` keeps the Kiro
  `screenWidth` / `readableWidth()` patch beside upstream's new overview/dashboard properties. Upstream profiles
  `git rm`-ed again; their four new key lines copied into `1-kiro.json` as unbound.
- v0.6.2's own fix ("leave a new key unbound when a saved one already holds it") is what keeps upstream's changed
  fallbacks from clashing with the profile keys.
- Checked statically: `Hyprland --verify-config` ok (0.57.2); the 34 `Commands.qml` IPC functions are identical;
  Kiro patch anchors 1, 3, 5, 7, 8 present; no new user-visible `./setup` hints in QML; `usr/bin/impasto` ruff
  unchanged. Upstream `packages/pacman.txt` gained only `ydotool`.
- Tested as an upgrade on picard (real KiroTux Impasto install, Hyprland 0.57.2, quickshell 0.3.2): local build
  `26.11-13.1` over `26.11-13` with `pacman -U`, shell restarted. Contract 18 PASS / 0 FAIL and live premium test
  32 PASS / 0 FAIL, both before and after (current premium tree via `KHP_APP_DIR`); the user's
  `~/.config/kiro-hyprland-impasto` untouched; `qs` owns the notifications; `hyprctl configerrors` empty. The shell
  log's two "QVariant cannot be used across IPC" warnings (`task.states`, `panel.names`) were already in v0.6.1.
- Released as `26.11-14` (nemesis_repo). picard took it from the online repo over `26.11-13.1`: contract 18/0, `qs`
  owns the notifications, `hyprctl configerrors` empty.

### Files Modified
- `UPSTREAM`, `etc/xdg/quickshell/impasto/**` (71 files, 12 new), `etc/skel/.config/kiro-hyprland-impasto/hyprland.lua`,
  `modules/*.lua`, `usr/bin/impasto`, `etc/skel/.local/share/impasto/profiles/1-kiro.json`, `CLAUDE.md`
- Recipe: `KIRO-PKG-BUILD-APPS/kiro-hyprland-impasto/PKGBUILD` (optdepend `ydotool`)

## 2026.11.13

### What Changed
- impasto updated from v0.6.0 to v0.6.1. New in the shell: workspace pills with app icons and a scratchpad pill,
  hover cards on bar pieces, a network-speed piece, Caps Lock and the keyboard layout on the lock screen (with an
  eye to show what is typed), launcher fallback rows (open, search or run what you typed), per-app notification
  control (mute, silence, popups only), volume up to 150 %, calendar events from a link or khal, wallpapers by
  folder with favourites, Bluetooth / Wi-Fi / Sound as tabs of one panel, a Song tile, full-colour weather, a
  Keep awake tile, and no HDR switch when an app goes full-screen.
- New keys: `super + alt + shift + H` shows every key in a window. Super tap (launcher) and Super hold (workspace
  numbers) are there but off until turned on in Settings. `super + shift + U` now also takes a window back out of
  the scratchpad.
- `impasto capture screen` and `impasto capture text` work again: they looked for the shell in `~/.config`.

### Technical Details
- New vendor branch `impasto-upstream` (pristine imports only: `103ab24` v0.6.0, `1dec6d5` v0.6.1), merged into
  `main` (`18b93fa`), so git three-way-merges the Kiro patches on every bump. Bump procedure in CLAUDE.md rewritten.
- Conflicts: upstream profiles stay deleted (their new key lines copied into `1-kiro.json`); `applications.py`
  takes upstream's (PR #22 is our `strict=False` fix, patch 6 dropped); `IdleService.qml` keeps the `Variants`
  monitors and adds `!root.keepAwake` to their models, since Quickshell 0.3.2 never re-arms a monitor whose
  `enabled` changes; `hyprland.lua` = plugin loader, upstream's `load()` + `custom/<module>.lua` hook, then
  `appearance.lua`; `keybinds.lua` drops upstream's `SUPER + Z` scratchpad pair (Kiro's is on `SUPER + U`, same
  `special:scratchpad`) and moves the cheatsheet window off `SUPER + SHIFT + H` (Narrower).
- Checked statically: `Hyprland --verify-config` ok (0.57.2); the 54 IPC functions are identical; panel list only
  gained `power` and `record`; status fields, layouts and every Discover key description present; no new `./setup`
  hints; `usr/bin/impasto` ruff 6 -> 5.
- Tested as an upgrade on riker (real KiroTux Impasto install, Hyprland 0.57.2, two screens): local build
  `26.11-12.1` over `26.11-12` with `pacman -U`, shell restarted. Contract 18 PASS / 0 FAIL and live premium test
  32 PASS / 0 FAIL, both before and after (current premium tree via `KHP_APP_DIR`); the user's
  `~/.config/kiro-hyprland-impasto` untouched; `qs` owns the notifications. CLAUDE.md step 4 now says: test the
  upgrade on riker/picard with the edition's SSD.
- Released as `26.11-13` (nemesis_repo). riker took it through a normal `pacman -Syu` from the online repo and
  rebooted: contract 18/0, live premium test 32/0, no Hyprland config errors, `qs` owns the notifications.
- Recipe optdepends (KIRO-PKG-BUILD-APPS): songrec, khal, python-recurring-ical-events, breeze-icons.
- Not imported, as before: wallpapers (v0.6.1 adds GTA VI characters), `system/`, `setup`, printing packages.

### Files Modified
- `etc/xdg/quickshell/impasto/` (v0.6.1 import, `services/IdleService.qml` merge), `usr/bin/impasto`
- `etc/skel/.config/kiro-hyprland-impasto/hyprland.lua`, `modules/*.lua`, `keybindings.txt`
- `etc/skel/.local/share/impasto/profiles/1-kiro.json`, `UPSTREAM`, `CLAUDE.md`, `CHANGELOG.md`
- `~/KIRO-PKG-BUILD-APPS/kiro-hyprland-impasto/PKGBUILD`

## 2026.11.05

### What Changed
- Notifications scale with the screen, so the message is readable: the pop-up on the island and the Notifications
  card (bell in the bar) take 30% of the screen width, never narrower than before (400 / 380 px) and never wider
  than 700 px. On a 1080p screen that is about 576 px.
- A one-time KiroTux Premium note. About two minutes after the first login in this session, one notification says
  that KiroTux Premium exists (a settings app for this desktop plus a tested installer ISO), with a "Have a look"
  button that opens the Ko-fi page. It shows once per user, never on the live ISO, and never when the premium app is
  installed. Applies to existing users too, on the next package update.
- The screen goes black after 15 minutes without input, like on XFCE. Idle screen-off, lock and suspend also work
  now: in impasto they never fired, whatever the Settings > Session sliders said. Existing users keep their own
  value (it was 0, Never); new users get 15 minutes from the Kiro profile. Media that holds the screen awake
  (videos in mpv or a browser) still keeps it on.

### Technical Details
- `usr/bin/kiro-hyprland-impasto-premium-hint` is started by an XDG autostart entry (`OnlyShowIn=Hyprland`), which
  uwsm runs; a skel change would not reach existing users. The script gates on Hyprland running with this
  edition's config (the same pgrep as the mako drop-in), so the DMS and noctalia sessions never see it.
- It waits for `org.freedesktop.Notifications` to have an owner, writes the marker
  `~/.local/state/kiro-hyprland-impasto/premium-hint-shown` before showing (once even if dismissed), then uses
  `notify-send --action --wait`; impasto's notification server supports actions.
- `DynamicIsland.qml` gets a `screenWidth` property (fed `root.width` by `Bar.qml`, the full-screen bar window)
  and `readableWidth(base)` = clamp(30% of it, base, 700). It wraps the notification layer's `toastWidth` and the
  notifications entry of `moduleSize`; the services keep upstream's 400 / `Theme.cardWidth`, so other cards are
  untouched. Replaces the fixed +100 px from earlier today.
- Root cause: Quickshell 0.3.2's `IdleMonitor` never arms when its `timeout`/`enabled` change after creation, and
  impasto's monitors exist before `settings.json` loads (so they start at 0). Shown on a test box: a monitor armed
  2 s late never fired while a control with its final value did. `IdleService.qml` now builds each monitor in a
  `Variants` whose model is `[minutes]` (or `[]` for Never), so it is created with its final value and rebuilt when
  the slider moves; `IdleService.screenIdle` replaces `screenWatch.isIdle` for `ScreenTimeService`. Tested on real
  hardware: installed shell stayed on for 90 s at 1 min; patched shell blanked after 61 s, and after a live change to
  2 min after 120 s.
- `1-kiro.json` gets `"idleScreen": 15` (XFCE's `blank-on-ac`/`blank-on-battery` = 15 min). The `dpms` dispatch
  without a monitor name turns every screen off.

### Files Modified
- `usr/bin/kiro-hyprland-impasto-premium-hint` (new)
- `etc/xdg/autostart/kiro-hyprland-impasto-premium-hint.desktop` (new)
- `etc/xdg/quickshell/impasto/bar/widgets/DynamicIsland.qml`, `etc/xdg/quickshell/impasto/bar/Bar.qml`
- `etc/xdg/quickshell/impasto/services/IdleService.qml`, `etc/xdg/quickshell/impasto/services/ScreenTimeService.qml`
- `etc/skel/.local/share/impasto/profiles/1-kiro.json`
- `README.md`, `CLAUDE.md`, `CHANGELOG.md`

## 2026.11.04

### What Changed
- Screens default to 100% scale. A screen saved in impasto's Settings → Displays without a scale used to fall back
  to Hyprland's automatic scale (300% in a QEMU VM). A scale picked in Settings still wins. Applies to existing
  users too, on the next package update.
- The dock pins Alacritty, Thunar and Firefox. It pinned kitty and Nautilus (upstream's apps), which the edition
  doesn't ship. New installs only: existing users keep their own dock pins.
- No more "dynamic cursors failed to load" banner right after a Hyprland update. Until the plugin package is
  rebuilt for the new Hyprland, the session starts without shake-to-find; it comes back with the rebuild. New
  installs, and existing users after `kiro-skell` (the change is in `hyprland.lua`).
- New default wallpaper `kiro-impasto.jpg`: the Kiro valley repainted as a thick impasto oil painting, to match
  the edition's name. The flat original `kiro.jpg` stays in the wallpapers folder. New installs only: existing
  users keep the wallpaper they have.
- Num Lock is on when the session starts. The login screen turned it on, but Hyprland switched it back off. New
  installs, and existing users after `kiro-skell` (the change is in `modules/input.lua`).
- The launcher no longer hides an app whose menu entry repeats a line. The live ISO's installer was missing from it
  for that reason. Applies to everyone on the next package update.
- Notifications are impasto's again. mako, which comes along with `kiro-wayland-dotfiles`, took over the
  notification service at every login when an app sent a notification before impasto was up; impasto then had no
  history and no do-not-disturb, and pop-ups were plain mako boxes. mako is now kept out of this session only; the
  waybar editions on the same machine keep it. Applies to everyone on the next package update.

### Technical Details
- `scripts/monitors.py` `rule_chunk()` adds `scale = 1` to any lit rule that has no `scale`; `hl.monitor{}` without
  one means `auto`, which overrode `modules/monitors.lua`. Listed as Kiro patch 5 in CLAUDE.md.
- `hyprland.lua` loads dynamic-cursors only when its `.so` contains the running Hyprland commit (the instance
  signature's prefix, with `/usr/include/hyprland/src/version.h` as fallback); otherwise it prints a skip line.
  hyprglass is always loaded: its own load guard accepted 0.57.1 while it was built for 0.57.0. Tested on a test box
  with `hyprctl reload`: no config errors, hyprglass in, dynamic-cursors skipped.
- CLAUDE.md "how to bump" step 4: run the premium app's `run-impasto-contract.sh` and `run-live-hyprland.sh` on the
  QEMU VM after every impasto bump, so a renamed IPC call, panel or key description is caught before release.
- `kiro-impasto.jpg` was made from Kiro's own `kiro.jpg` with ComfyUI on a test box (SDXL base img2img, strength
  0.70, seed 2026, RealESRGAN x4 to 3840x2160, JPEG q90), so it carries no third-party artwork. It sits in `bg/`
  next to `kiro.jpg`, with the same relative symlink in `~/.local/share/wallpapers`, and `1-kiro.json` points to it.
- `scripts/applications.py` reads desktop entries with `strict=False` (Kiro patch 6). Strict `configparser` raised
  `DuplicateOptionError` on `cal-kiro.desktop` (two `Type=Application`) and `read_entry()` dropped it; the last value
  now wins, as in other launchers. Found on a test laptop's live session: the installer was the only rejected entry.
- `modules/input.lua` sets `numlock_by_default = true`, as `kiro-hyprland-dms` does. impasto's Settings never
  writes that key, so nothing overrides it.
- `usr/lib/systemd/user/mako.service.d/kiro-hyprland-impasto.conf`: `ExecCondition` refuses mako while a Hyprland
  of the user runs with `kiro-hyprland-impasto/hyprland.lua`. mako's D-Bus file has `SystemdService=mako.service`,
  so dbus-broker activates it through systemd and the condition applies; quickshell then registers the name (it
  retries whenever the owner leaves). Seen on a test box and a test laptop (`busctl --user status
  org.freedesktop.Notifications` → mako; qs log "Could not register notification server"); with the drop-in, qs
  owns the name and `notify-send` shows in the island.

### Files Modified
- usr/lib/systemd/user/mako.service.d/kiro-hyprland-impasto.conf (new)
- etc/xdg/quickshell/impasto/scripts/monitors.py
- etc/skel/.local/share/impasto/profiles/1-kiro.json
- etc/skel/.config/kiro-hyprland-impasto/hyprland.lua
- etc/skel/.config/kiro-hyprland-impasto/modules/input.lua
- etc/xdg/quickshell/impasto/scripts/applications.py
- etc/skel/.config/kiro-hyprland-impasto/bg/kiro-impasto.jpg (new)
- etc/skel/.local/share/wallpapers/kiro-impasto.jpg (new symlink)
- README.md
- CLAUDE.md

## 2026.11.03

### What Changed
- Initial config package for the Kiro Hyprland Impasto edition: Hyprland with the impasto shell (v0.6.0,
  GPL-3.0), in its own `~/.config/kiro-hyprland-impasto/` folder and its own "Kiro Hyprland Impasto" session.
- Kiro default apps, the Kiro wallpaper and one Kiro profile; no `./setup`, no upstream wallpapers, no `system/`
  layer, no hyprpm.
- GTK apps (Thunar) and Qt apps follow the wallpaper's palette, as upstream does. On the KiroTux ISO this is the
  only desktop (a session gate was tried and reverted: impasto only runs in its own session, and gtk.css stays on
  disk after logout, so a gate protects nothing).
- Keys: the Kiro scheme of the other Hyprland editions, with impasto's panels on Super + Alt. Every key can still be
  changed in impasto's Settings → Keys. `keybindings.txt` lists them for `kiro-keybindings` (Super + Ctrl + S).
- The keyboard layout comes from the installer (fallback us,be). Both Ctrl keys switch layout, Caps is Compose, and
  binds follow the active layout.
- Alacritty follows the wallpaper's colours too. Kiro's terminal opacity rules apply.
- The installer (Calamares) stays tiled, as on the other Kiro Hyprland editions. A float rule was added and taken out
  again the same day: Erik prefers it tiled.

### Technical Details
- The first commit is the pristine v0.6.0 import. Every Kiro change is its own commit on top, so
  `git diff 103ab24..HEAD -- etc/xdg etc/skel usr/bin/impasto` is the patch set to re-apply on an upstream bump.
- The shell lives in `/etc/xdg/quickshell/impasto`, and every `qs` call passes `-p` to it: the autostart, the
  restart-shell bind and the `impasto` command (which Variety uses). `QS_CONFIG_PATH` was tried first and dropped,
  because the session exports its environment to systemd and a later DMS login could inherit it.
- Plugins load with `hl.plugin.load()` from `/usr/lib/hyprland-plugins/` when installed; upstream's
  `hl.plugin.* ~= nil` guards keep the config valid without them.
- `ruff.toml` and `.codespellrc` skip the vendored shell tree; patched upstream files are checked to add no ruff
  findings.
- A fresh install takes the first profile, and its `settings.keys` override `keybinds.lua`. `1-kiro.json` is
  therefore generated from `keybinds.lua`: a Lua harness runs the module against a mocked `hl` and lists every bind
  (197 binds, no duplicate chord or description). `keybindings.txt` comes from the same list.
- `theme_manager.py` also writes the terminal palette as `~/.config/alacritty/impasto-theme.toml`;
  `scripts/alacritty-colours.sh` gives a user without an `alacritty.toml` a one-line import of it.

### Files Modified
- All files (new repo).
