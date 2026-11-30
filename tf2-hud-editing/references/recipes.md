# Recipes

## Add a new menu option end to end

Example: "pipe timer position: off / center / left", default off.

1. **Variants.** Create one HUD file per non-default value with only the keys that change:
   `resource/ui/custom/pipetimer/center.res`, `.../left.res`.
2. **Hook.** If the target file still holds content, move it to `<name>_base.res` and turn the original into a wrapper of `#base` lines only. Add `#base "../../../../cfg/<hud>/<prefix>pt_pos.txt"` above the `_base.res` line (count `../` from that file's folder up to `tf/`).
3. **Aliases** (in the option group's cfg, exec'd at startup):
      ```
      alias mh_pt_pos_clear  "sixense_clear_bindings; sixense_write_bindings myhud/mh_pt_pos.txt"
      alias mh_pt_pos_log    "con_logfile cfg/myhud/mh_pt_pos.txt"
      alias mh_pt_pos_off    "mh_pt_pos_clear"
      alias mh_pt_pos_center "mh_pt_pos_clear; mh_pt_pos_log; echo #base; echo ../../custom/myhud/resource/ui/custom/pipetimer/center.res; mh_unlog"
      ```
4. **Menu display.** Add a radio group or dropdown (`custom-controls.md`) with its own logged display file `#base`d into `scripts/hudlayout.res`, before the defaults file. Each option button runs `engine mh_pt_pos_center; mh_rpt_center; hud_reloadscheme`.
5. **Presets and reset.** Add the new `_off` alias to the HUD's "reset everything" alias and to any preset alias.
6. **Test in-game** (or ask the user to): pick each value, `hud_reloadscheme`, restart the game, and confirm the choice and the menu display both survived. Then delete `tf/cfg/<hud>/` and confirm the default comes back.

## Add a menu page

1. Add a hidden `EditablePanel` page next to the others in the menu file (`"visible" "0"` in the defaults file).
2. Add a nav button and a `mh_go_<page>` alias that writes the page file (`custom-controls.md`, "Multi-page layout").
3. If a page has tabs or sub-pages, give them their own logged file so switching tabs doesn't close the page.

## A #base or logged option doesn't apply

Check in this order:

1. **Was it written?** Open `tf/cfg/<hud>/<file>.txt`. It's empty → the alias didn't log (check `con_logfile` path starts with `cfg/`, that `tf/cfg/<hud>/` exists, and that nothing ran `mh_unlog` early). Extra lines → something printed while logging; move reloads and other commands after the unlog. Words out of order → split into one `echo` per word.
2. **Is the path right?** Count `../` from the folder of the file with the `#base` line up to `tf/`. In a logged file, count from `tf/cfg/<hud>/` (`../../custom/<hud>/...`). VMT depth differs (`vmt.md`). Check the HUD folder name matches the one in the path.
3. **Is it too long?** Long install paths and deep chains can exceed the path limit. Shorten names or flatten the chain.
4. **Is it outranked?** The file's own keys and earlier `#base` lines beat it. A logged file must come before the defaults it overrides.
5. **Do names match exactly?** Every block name in the logged file must match the target's case exactly (`SafeMode` ≠ `safemode`), and the nesting must match the real hierarchy.
6. **Was it reloaded?** `hud_reloadscheme`; menus may need `toggle mat_aaquality`; VMTs `mat_reloadmaterial`; schemes a restart.
7. `developer 1` shows `KeyValues::ParseIncludedKeys: Couldn't load included keyvalue file <path>` for a base that wasn't found, with the joined path.

## A button does nothing

1. `actionsignallevel` doesn't reach a panel that runs `engine` commands. Count parents up to `MainMenuOverride` (or the dialog) and set it exactly. Never raise it "to be safe": a value that's too high crashes the game.
2. A label or image above it has `mouseinputenabled` on. Set it to `0`.
3. It's behind another panel (`zpos`), outside its parent's bounds (children are clipped), or `enabled 0`.
4. The alias doesn't exist: run it in the console. Aliases must be defined at startup.

## Change a stock HUD element

1. Copy the stock file from the game's VPK (`tf2_misc_dir.vpk`, `resource/ui/...`) or a reference HUD into the same path in the HUD.
2. Keep every `fieldName` the code expects. Panels the code creates can be moved, recolored or hidden, but not removed or renamed.
3. Place the element itself in `scripts/hudlayout.res`. Its internals go in its own `.res`.

## Add a font

1. Add the file under `resource/fonts/` (or wherever the HUD keeps them) and list it in `CustomFontFiles`.
2. Add a `Fonts` entry using the font's _family name_ (open the file to check it), with `yres "1 10000"` and a `tall`.
3. Restart the game. Scheme changes don't reload.
4. For a font menu option, `#base` a logged file into `clientscheme.res` that points at a font-definition variant, and tell the user it applies after a restart.

## Add a color option

1. Give the element a named color (`fgcolor_override "mh_PipeColor"`).
2. Define the default in the scheme. Set `fgcolor_override` in the `_base.res` file, not in the wrapper (see `base-log.md`). Each choice is a variant file setting that panel's color to another existing scheme color name, so no restart is needed: `X{Panel{fgcolor_override; echo mh_Red}}`.
3. For materials, use a VMT variant with `$color` (`vmt.md`).
