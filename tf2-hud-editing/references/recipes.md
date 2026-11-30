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
4. **Menu display.** Add a radio group or dropdown (`custom-controls.md`) with its own logged display file, listed in `mh_state.res`, which loads before the menu file. Each option button runs `engine mh_pt_pos_center; mh_rpt_center; hud_reloadscheme`.
5. **Presets and reset.** Add the new `_off` alias to the HUD's "reset everything" alias and to any preset alias.
6. **Test in-game** (or ask the user to): pick each value, `hud_reloadscheme`, restart the game, and confirm the choice and the menu display both survived. Then delete `tf/cfg/<hud>/` and confirm the default comes back.

## Add a menu page

1. Add a hidden `EditablePanel` page next to the others in the menu file (with `"visible" "0"`).
2. Add a nav button and a `mh_go_<page>` alias that writes the page file (`custom-controls.md`, "Multi-page layout").
3. If a page has tabs or sub-pages, give them their own logged file so switching tabs doesn't close the page.

## Add a tab to the options window

TF2 has an unused options page for haptic devices. A HUD can turn it into its own tab (user-tested). For a working example, see "Options window tab" in `examples.md`.

1. **Show the tab.** Run `hap_HasDevice 1` from a startup script. The default is `0` and the cvar isn't archived, so set it on every launch, before the options window is first opened. It's `FCVAR_USERINFO`, so it's sent to servers. In the SDK, gameplay code checks for a real device instead of this cvar.
2. **Replace the page** with `resource/optionssubhaptics.res`. Keep new panels inside the stock area (about 490 x 310).
3. **Hide the stock controls.** Code creates these 29, so keep a block for each with `visible 0`, `enabled 0` and an off-screen position. If one is missing, it can appear on the page: `ForceMasterPreLabel`, `ForceMasterSlider`, `ForceRecoilPreLabel`, `ForceRecoilSlider`, `ForceDamagePreLabel`, `ForceDamageSlider`, `ForceMovementPreLabel`, `ForceMovementSlider`, `PlayerBoxPreLabel`, `PlayerScalePreLabel`, `PlayerBoxScaleSlider`, `PlayerBoxVisual`, `PlayerStiffnessPreLabel`, `PlayerStiffnessSlider`, `PlayerTurnPreLabel`, `PlayerTurnSlider`, `PlayerAimPreLabel`, `PlayerAimSlider`, `VehicleBoxPreLabel`, `VehicleScalePreLabel`, `VehicleBoxScaleSlider`, `VehicleBoxVisual`, `VehicleStiffnessPreLabel`, `VehicleStiffnessSlider`, `VehicleTurnPreLabel`, `VehicleTurnSlider`, `VehicleAimPreLabel`, `VehicleAimSlider`, `Defaults`.
4. **Only use plain vgui controls.** `GameUI.dll` creates the page, so `CEx*` and other `client.dll` controls can't be used. See `elements.md`. The page uses `SourceScheme`, so check that it has any fonts, colors or borders you use.
5. **Don't rely on console commands.** The right `actionsignallevel` isn't known, and one that's too high crashes the game. `url https://...` is safe in the SDK because `Button` handles it itself. `CvarToggleCheckButton` (with `"command" "ApplyChanges"`) and `CCvarSlider` change cvars without console commands.
6. **Load saved state with `#base`.** This works after a restart (user-tested). Make `optionssubhaptics.res` a wrapper with only `#base "../../../cfg/<hud>/<file>.txt"`, then the `_base.res`. Write the file from a main menu button, because this page can't safely run aliases.
7. **Rename the tab.** Set `GameUI_Haptics_TabTitle` (stock: "Falcon") in `resource/chat_english.txt` (`hud-basics.md`, "Strings").
8. **Restart the game to see changes.** `GameUI.dll` has its own `.res` cache, which `hud_reloadscheme` doesn't clear. Updating the page without a restart hasn't been tested.

## A #base or logged option doesn't apply

Check in this order:

1. **Was it written?** Open `tf/cfg/<hud>/<file>.txt`. It's empty → the alias didn't log (check `con_logfile` path starts with `cfg/`, that `tf/cfg/<hud>/` exists, and that nothing ran `mh_unlog` early). Extra lines → something printed while logging; move reloads and other commands after the unlog. Words or braces out of order → use one `echo` per word and opening brace (`echo X{Panel{` is four words; see `base-log.md`).
2. **Is the path right?** Count `../` from the folder of the file with the `#base` line up to `tf/`. In a logged file, count from `tf/cfg/<hud>/` (`../../custom/<hud>/...`). VMT depth differs (`vmt.md`). Check the HUD folder name matches the one in the path.
3. **Is it too long?** Long install paths and deep chains can exceed the path limit. Shorten names or flatten the chain.
4. **Is it outranked?** The file's own keys and earlier `#base` lines beat it. A logged file must come before the defaults it overrides.
5. **Do names match exactly?** Every block name in the logged file must match the target's case exactly (`SafeMode` ≠ `safemode`), and the nesting must match the real hierarchy.
6. **Was it reloaded?** `hud_reloadscheme`; menus may need `toggle mat_aaquality`; VMTs `mat_reloadmaterial`; schemes and options pages a restart.
7. `developer 1` shows `KeyValues::ParseIncludedKeys: Couldn't load included keyvalue file <path>` for a base that wasn't found, with the joined path.

## A button does nothing

1. `actionsignallevel` doesn't reach a panel that runs `engine` commands. Count parents up to `MainMenuOverride` (or the dialog) and set it exactly. Never raise it "to be safe": a value that's too high crashes the game.
2. A label or image above it has `mouseinputenabled` on. Set it to `0`.
3. It's behind another panel (`zpos`), outside its parent's bounds (children are clipped), or `enabled 0`.
4. The alias doesn't exist: run it in the console. Aliases must be defined at startup.
5. It's a `RadioButton`, which never runs its `command`. Put a `CExButton` over it.

## Change a stock HUD element

1. Copy the stock file from the game's VPK (`tf2_misc_dir.vpk`, `resource/ui/...`) or a reference HUD into the same path in the HUD.
2. Keep every `fieldName` the code expects. Panels the code creates can be moved, recolored or hidden, but not removed or renamed.
3. Place the element itself in `scripts/hudlayout.res`. Its internals go in its own `.res`.

## Move textures to another folder

1. **Choose the destination.** Use the HUD's own subfolder in a folder that's exempt from `sv_pure` (`hud-basics.md`, "Images"), and keep the folder structure below it. If the user only names the shared folder (such as `vgui/logos/`), suggest a HUD subfolder before moving anything. Check that the new paths aren't already used in the HUD, loose in `tf/materials/`, in other `tf/custom/` folders, or in VPKs (including the game's).
2. **Find every reference first.** Search all the HUD's VMTs, not just the ones next to the textures, plus any files that log or `#base` texture paths. Ignore case, and match both `/` and `\`, with or without `.vtf`. Check every texture key (`$basetexture`, `$detail`, `$normalmap`, ...), including those in fallback blocks. Check scripts that generate textures for output paths too.
3. **Move only the `.vtf` files**, unless the user wants the VMTs moved too. Moving a VMT can break `image` paths in `.res` files, `mod_textures.txt`, `mat_reloadmaterial` lines, logged paths, and relative `#base` paths both in that VMT and pointing to it.
4. **Keep stock overrides working.** A `.vtf` that overrides a stock texture only does so at its original path. If you move it, also override the stock VMTs that use it so they point to the new path (`animations-and-scripts.md`, "Custom textures and sv_pure").
5. **Update the texture paths**, and leave paths that point to VMTs alone.
6. **Check the result.** Every updated path should match a `.vtf` that exists, and the only references left to the old folder should be to files that are still there.
7. **Restart the game** and test (or ask the user to), including on a `sv_pure` server if the HUD needs to work there.

## Add a font

1. Add the file under `resource/fonts/` (or wherever the HUD keeps them) and list it in `CustomFontFiles`.
2. Add a `Fonts` entry using the font's _family name_ (open the file to check it), with `yres "1 10000"` and a `tall`.
3. Restart the game. Scheme changes don't reload.
4. For a font menu option, `#base` a logged file into `clientscheme.res` that points at a font-definition variant, and tell the user it applies after a restart.

## Add a color option

1. Give the element a named color (`fgcolor_override "mh_PipeColor"`).
2. Define the default in the scheme. Set `fgcolor_override` in the `_base.res` file, not in the wrapper (see `base-log.md`). Each choice is a variant file setting that panel's color to another existing scheme color name, so no restart is needed: `X { Panel { fgcolor_override mh_Red } }`.
3. For materials, use a VMT variant with `$color` (`vmt.md`).
