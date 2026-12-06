# Custom controls with #base log

VGUI has no data binding, so HUD menus fake it. Each control is a set of static panels whose visibility is decided by small logged files (see `base-log.md`). A click runs `engine <alias>; hud_reloadscheme`. The alias rewrites a file, and the reload redraws the menu from it.

The templates use prefix `mh_`, HUD folder `myhud`, and a menu at `MainMenuOverride > MH_Menu`. Rename all three. Copy panel names exactly, including case: `#base` merges blocks by exact name.

To see these techniques in a full HUD, use the links in `examples.md`.

## The skeleton

Menus live on the main menu (`MainMenuOverride`). Two files supply its settings, at different times:

- **When the menu is created** (at startup or after `toggle mat_aaquality`), it reads `mainmenuoverride.res`.
- **On `hud_reloadscheme`**, the existing menu gets hudlayout's `MainMenuOverride` block. `mainmenuoverride.res` isn't reread.

So load the saved state and the **complete** menu from both files. Put the menu's panels inside the `MainMenuOverride` block so both files can use the same menu and state files.

```
// resource/ui/mainmenuoverride.res: #base lines only
"#base" "custom/menu/mh_state.res"
"#base" "custom/menu/mh_menu.res"
"#base" "mainmenuoverride_base.res"         // the stock main menu
```

```
// scripts/hudlayout.res: #base lines only
"#base" "../resource/ui/custom/menu/mh_state.res"
"#base" "../resource/ui/custom/menu/mh_menu.res"
"#base" "hudlayout_base.res"                // the stock hudlayout
```

```
// resource/ui/custom/menu/mh_state.res: every logged file, listed once
"#base" "../../../../../../cfg/myhud/mh_page.txt"     // which page is open
"#base" "../../../../../../cfg/myhud/mh_popup.txt"    // which popover is open (transient)
"#base" "../../../../../../cfg/myhud/mh_chk_a.txt"    // one file per checkbox/radio/dropdown display
```

```
// resource/ui/custom/menu/mh_menu.res: complete panels, with their default values
"x"
{
    "MainMenuOverride"
    {
        "fieldName" "MainMenuOverride"  "visible" "1"  "xpos" "0"  "ypos" "0"  "wide" "f0"  "tall" "480"
        "MH_Menu"
        {
            "ControlName" "EditablePanel"  "fieldName" "MH_Menu"  "visible" "1" ...
            "Page_Home"     { "ControlName" "EditablePanel" "visible" "1" ... }
            "Page_Colors"   { "ControlName" "EditablePanel" "visible" "0" ... }
            "Popup_Confirm" { "ControlName" "EditablePanel" "visible" "0" ... }
        }
    }
}
```

**Don't load partial panel blocks through hudlayout** (a "defaults" file with only `visible` keys, for example). Logged files can be partial because they merge with the complete blocks first. A block that's still incomplete after merging resets some of the panel's settings (SDK `ApplySettings`):

| Missing key | What happens |
| --- | --- |
| `visible` | The panel is shown, even if it was hidden. This includes the parent blocks around the key you wanted to change. |
| `pin_to_sibling` | The panel is unpinned. |
| `font` (labels) | If the panel had a `font`, its text changes to `Default`. |
| `scaleImage` (`ImagePanel`) | The image stops scaling. |
| `fgcolor` (`CExLabel`, `CExButton`) | The text changes to its scheme's default color. |

- Logged files load first, so they also change the order panels are created in. **Give overlapping siblings different `zpos` values.**
- Controls that keep their own state (`CheckButton`, scrolling panels and so on) can reset when their settings are reapplied. Put them in a separate file that only `mainmenuoverride.res` loads.
- **Give every `CExButton` or `CExImageButton` with text an `fgcolor` that matches its `defaultFgColor_override`.** Reapplying settings sets the text to `fgcolor`. The override's color only comes back when the button updates its layout, such as on hover (user-tested).

```
// cfg/mh_menu.cfg (exec'd from the HUD's startup script)
alias mh_unlog "con_logfile console.log"
alias mh_page_clear "sixense_clear_bindings; sixense_write_bindings myhud/mh_page.txt"
alias mh_page_log   "con_logfile cfg/myhud/mh_page.txt"
alias mh_popup_clear "sixense_clear_bindings; sixense_write_bindings myhud/mh_popup.txt"
alias mh_popup_log   "con_logfile cfg/myhud/mh_popup.txt"
mh_popup_clear      // popovers never survive a restart
```

## A clickable area (used by every control)

A control's click area can be any button:

- **A visible `CExButton` or `CExImageButton`** when the button itself is the visual: give it `labelText`, `font`, the per-state colors (`defaultFgColor_override`, `armedBgColor_override`, ...) and borders, or `image_default`/`image_armed` for an image button. Simplest when the control is one block of text or one icon.
- **An invisible `CExButton` on top of labels and images** (below) when the visuals are several panels that the button can't draw itself, like a checkbox with a tick and a label, or a dropdown row.

```
"Click"
{
    "ControlName"           "CExButton"
    "fieldName"             "Click"
    "xpos" "0"  "ypos" "0"  "zpos" "10"
    "wide" "f0" "tall" "f0"
    "proportionaltoparent"  "1"
    "labelText"             ""
    "font"                  ""
    "paintbackground"       "0"
    "paintborder"           "1"
    "border_default"        "NoBorder"
    "border_armed"          "mh_HoverBorder"     // hover outline from clientscheme Borders
    "command"               "engine mh_example; hud_reloadscheme"
    "actionsignallevel"     "4"                   // exact number of parents up to MainMenuOverride; too high crashes
    "sound_depressed"       "UI/buttonclick.wav"
}
```

- `actionsignallevel` sends the command up that many parents, to a panel that runs `engine` commands. **It must be exact: count the button's parent panels up to `MainMenuOverride`.** Too low and the click does nothing. Too high crashes the game. Recount whenever you move a button into or out of a container.
- Set `"mouseinputenabled" "0"` on labels and images above the button, so they don't swallow its clicks.
- For a full reload where `hud_reloadscheme` isn't enough, use `engine mh_example; hud_reloadscheme; toggle mat_aaquality`. It recreates the main menu and other viewport panels (see SKILL.md, "Reloading").

### One popover shared by several settings

A big popover (a 20-colour picker is about 250 panels) can be shared by every setting that uses it. Opening it for a
setting has to point its options at that setting and show that setting's value as picked:

1. Each option's button runs a placeholder alias (`engine mh_pick_red; hud_reloadscheme`). The setting's open alias
   redefines them first: `alias mh_sky_bind "alias mh_pick_red mh_sky_red; alias mh_pick_blue mh_sky_blue; ..."`
   (an unquoted one-word value is allowed inside a quoted alias).
2. The open alias logs the popover's position and visibility to the popup file, as usual.
3. The picked marker can't be in each setting's own file, since every setting's file would write the same shared
   panels and the first `#base` wins. Keep it in one shared file, written at open time from a **script** file: picking
   a value also writes the name of an alias to `mh_sky_cur.txt` (`echo mh_picker_sel_red`), and the button that opens
   the popover runs `engine mh_sky_bind; mh_open_sky; mh_picker_sel_blue; exec myhud/mh_sky_cur.txt; hud_reloadscheme`.
   The default's alias runs first, so an empty file (never picked) shows the default; the exec'd line runs before
   the reload (tested in-game). Clear `mh_sky_cur.txt` in the reset.


One file holds the open page. Each page is an `EditablePanel` hidden by default. A nav button hides the home page and shows its own.

```
alias mh_go_home   "mh_page_clear"     // empty file = defaults = home page
alias mh_go_colors "mh_page_clear; mh_page_log; echo X; echo {; echo MainMenuOverride; echo {; echo MH_Menu; echo {; echo Page_Home; echo {; echo visible; echo 0; echo }; echo Page_Colors; echo {; echo visible; echo 1; echo }}}}; mh_unlog"
```

Nav button: `"command" "engine mh_go_colors; mh_popup_clear; hud_reloadscheme"`. Closing popovers on page change keeps state clean. Highlight the current tab the same way: add `echo Tab_Colors_Active; echo {; echo visible; echo 1; echo };` just before `echo Page_Colors`.

Because the page file isn't cleared at startup, the menu reopens on the last page. Clear it at startup if you'd rather it didn't.

## Popover, info panel, confirm dialog

A popover is a hidden panel with a high `zpos`, opened through the shared popup file. Opening any popover replaces whichever was open.

```
"Popup_Confirm"
{
    "ControlName" "EditablePanel"  "fieldName" "Popup_Confirm"
    "xpos" "0" "ypos" "0" "zpos" "100" "wide" "f0" "tall" "f0"
    "proportionaltoparent" "1"  "visible" "0"
    "paintbackground" "1"  "bgcolor_override" "mh_Dim"        // dims the page behind it
    "Catch"   { ...Click template, full size, zpos 0,  "command" "engine mh_popup_clear; hud_reloadscheme" }   // click outside closes
    "Box"     { "ControlName" "EditablePanel" "xpos" "cs-0.5" "ypos" "cs-0.5" "wide" "200" "tall" "90" "zpos" "1" ... }
    "Message" { "ControlName" "CExLabel" "labelText" "" "zpos" "2" "wrap" "1" ... }
    "Confirm_Reset"   { ...Click template, "visible" "0", "command" "engine mh_reset_all; mh_popup_clear; hud_reloadscheme" }
    "Confirm_Restart" { ...Click template, "visible" "0", "command" "engine mh_popup_clear; gameui_allowescape; mat_queue_mode -1; gamemenucommand RestartWithNewLanguage"   // restarts the game }
    "Cancel"  { ...Click template, "command" "engine mh_popup_clear; hud_reloadscheme" }
}
```

One dialog serves every confirmation. The alias that opens it picks the message (a localization token, since there are spaces) and which confirm button shows:

```
// resource/chat_english.txt Tokens: "mh_msg_reset" "All your HUD settings will be lost!"
alias mh_ask_reset "mh_popup_clear; mh_popup_log; echo X; echo {; echo MainMenuOverride; echo {; echo MH_Menu; echo {; echo Popup_Confirm; echo {; echo visible; echo 1; echo Message; echo {; echo labelText; echo #mh_msg_reset; echo }; echo Confirm_Reset; echo {; echo visible; echo 1; echo }}}}}; mh_unlog"
```

An info panel ("?" button) is the same thing without confirm buttons.

## Checkbox

A checkbox needs three things: the setting itself, the tick's visibility, and (for toggles that call aliases) saved state.

If the setting is a cvar, use the built-in control and skip the rest:

```
"Check" { "ControlName" "CvarToggleCheckButton" "fieldName" "Check" "cvar_name" "r_drawviewmodel"
          "labelText" "" "wide" "22" "tall" "22" "command" "ApplyChanges" }
```

In the SDK, the checkbox receives its own `ApplyChanges` command, which sets the cvar to 0 or 1. This works in the options window without pressing **Apply** (user-tested). It should also work on the main menu, but that hasn't been tested. The parent gets the command too, so a stock page may apply its own settings. The checkbox also follows the cvar if something else changes it.

To make the whole row clickable on the main menu, remove `command`, add `"mouseinputenabled" "0"`, and put a Click button over the row with `"command" "engine toggle r_drawviewmodel"`. Use this if clicking also needs to run other commands or aliases.

### A styled cvar toggle (always shows the real state)

A logged toggle can drift from its cvar when something else changes the cvar (the console, a config, a server resetting cheat cvars). A `CvarToggleCheckButton` can't drift: in the SDK, its `Paint()` reads the cvar (`GetBool()`) every frame and updates `selected`. So stack several with `"mouseinputenabled" "0"` as displays, and put one click button on top (user-tested on the pause menu, locally and on a Valve server).

`CheckButton` never paints a background or border (see `properties.md`), so **every layer is text**, colored per state with `defaultFgColor_override` (off) and `selectedFgColor_override` (on):

- **Fill:** Marlett `g` is a filled square, 0.75 em wide. At font size 44 it's 33 square, enough to cover a 30-square tile. Make the font in the scheme (`"name" "Marlett"`, `"symbol" "1"`, `"range" "0x0000 0x007F"`).
- **Edges:** more filled squares, shifted so only a strip shows: a full-tile square under the body for a top edge, and one pushed down so only its top 1-2 units show for a bottom edge or lamp.
- **Shadow:** the same square in a scheme font with `"blur"` (12 worked at size 56), raised so only its soft bottom edge falls inside the tile. Blank off, black with some alpha on.
- **Icon:** the icon glyph, dim off and colored on.

```
"Tile"   // clips its children, which hides each checkbox's box
{
    "ControlName" "EditablePanel"  "wide" "30" "tall" "30"
    "Fill"  { "ControlName" "CvarToggleCheckButton" "cvar_name" "cl_hud_minmode" "mouseinputenabled" "0" "zpos" "1"
              "xpos" "-36" "ypos" "0" "wide" "66" "tall" "30"           // the text starts 29 right, so the square starts near -7
              "font" "mh_Fill" "labelText" "g"
              "fgcolor" "65 66 55 255" "defaultFgColor_override" "65 66 55 255" "selectedFgColor_override" "28 29 24 255" }
    "Click" { ...Click template, "zpos" "10", "command" "engine toggle cl_hud_minmode",
              "font" "<the icon's font>" "labelText" "<the icon>" "textAlignment" "center",
              "defaultFgColor_override" "0 0 0 0" "armedFgColor_override" "White"   // invisible until hovered
              "paintborder" "1" "border_default" "NoBorder" "border_armed" "mh_HoverBorder" "border_selected" "mh_PressBorder" }
}
```

- **Hiding the box:** checkboxes force west alignment and draw their box before the text, so shift each one left by where its text starts (29 units at 2560x1440 with the scheme's `Marlett` at tall 20) and let the tile clip the box. Part of that is an unscaled 6 px, so the text can be a unit or two off at other resolutions. For the icon, use a clipping panel the icon's width, centered, so the box is clipped and the icon lines up with the click button's centered glyph.
- **Hover and press come from the click button.** With mouse input off, the checkboxes never become armed or held. Give the click button the same glyph, invisible until hovered (`armedFgColor_override`), a hover border, and `border_selected` (shown while held). The hover glyph covers the icon whatever its state, so a toggle that's on also shows the hover color.
- **Cvars that reload the HUD** (`cl_hud_minmode`) close the pause menu. Wrap them: `"engine gameui_preventescape; toggle cl_hud_minmode; wait 10; gameui_allowescape"` (user-tested).
- `toggle <cvar> 0 2` keeps a non-1 value (`r_drawclipbrushes`), and `GetBool()` still counts it as on.
- A logged toggle can use the same layers, with its logged file setting the colors, so both kinds look the same.

For a HUD option, draw the tick yourself and log it:

```
// panels: Row_Trails > Box (empty square), Tick (label or image, visible 1 by default), Label, Click
// mh_menu.res: Row_Trails > Tick visible 1   (on by default; an empty mh_chk_trails.txt means "on")

alias mh_trails_clear "sixense_clear_bindings; sixense_write_bindings myhud/mh_trails.txt"
alias mh_trails_log   "con_logfile cfg/myhud/mh_trails.txt"
alias mh_chk_trails_clear "sixense_clear_bindings; sixense_write_bindings myhud/mh_chk_trails.txt"
alias mh_chk_trails_log   "con_logfile cfg/myhud/mh_chk_trails.txt"
alias mh_st_trails_clear  "sixense_clear_bindings; sixense_write_bindings myhud/mh_st_trails.txt"
alias mh_st_trails_log    "con_logfile cfg/myhud/mh_st_trails.txt"

alias mh_chk_trails_off "mh_chk_trails_clear; mh_chk_trails_log; echo X; echo {; echo MainMenuOverride; echo {; echo MH_Menu; echo {; echo Page_Visuals; echo {; echo Row_Trails; echo {; echo Tick; echo {; echo visible; echo 0; echo }}}}}}; mh_unlog"   // hides the tick

// what the next click does. The state script stores one of these names (one word, so it's safe to exec)
alias mh_trails_set_on  "alias mh_trails_toggle mh_trails_off"    // it's on, so the next click turns it off
alias mh_trails_set_off "alias mh_trails_toggle mh_trails_on"

alias mh_trails_on  "mh_trails_clear; mh_chk_trails_clear; mh_st_trails_clear; mh_st_trails_log; echo mh_trails_set_on; mh_unlog; mh_trails_set_on"
alias mh_trails_off "mh_trails_clear; mh_trails_log; echo #base; echo ../../custom/myhud/materials/effects/t/off.vmt; mh_unlog; mh_chk_trails_off; mh_st_trails_clear; mh_st_trails_log; echo mh_trails_set_off; mh_unlog; mh_trails_set_off"

mh_trails_set_on                                  // default state is on
exec myhud/mh_st_trails.txt                         // at startup: restores the saved toggle direction
```

You can avoid the state script completely by using two click areas instead of a toggle: one visible while the option is on, which runs `mh_trails_off`, and one visible while it's off, which runs `mh_trails_on`. Log their `visible` values along with the tick's.

Click: `"command" "engine mh_trails_toggle; mh_reload_mats; hud_reloadscheme"`.

Keep each `_clear`, `_log`, `echo ...`, `mh_unlog` run together. Never start a second log before the first is unlogged.

## Radio group

Several options, one chosen. One file shows the selected marker, a second applies the value.

```
// panels: Row_Size > Opt_Small { Marker visible 0, Click }, Opt_Medium { Marker, Click }, Opt_Large { Marker, Click }
// defaults: Opt_Medium > Marker visible 1   (medium is the default, so the empty file means medium)
alias mh_size_small  "mh_size_clear; mh_size_log; echo #base; echo ../../custom/myhud/resource/ui/custom/size/small.res; mh_unlog; mh_rsize_small"
alias mh_rsize_small "mh_rsize_clear; mh_rsize_log; echo X; echo {; echo MainMenuOverride; echo {; echo MH_Menu; echo {; echo Page_General; echo {; echo Row_Size; echo {; echo Opt_Medium; echo {; echo Marker; echo {; echo visible; echo 0; echo }}; echo Opt_Small; echo {; echo Marker; echo {; echo visible; echo 1; echo }}}}}}}; mh_unlog"
alias mh_size_medium "mh_size_clear; mh_rsize_clear"
```

The default option's marker is visible in `mh_menu.res`. Choosing another option has to hide the default's marker as well as show its own.

## Stepped slider

This looks like `<input type="range" min="0" max="5" step="1">`, but it's really a radio group with different styling. It can't be dragged. Each step has an invisible button, and clicking one moves the thumb. Use it for a short range of fixed values. For a cvar, use `CCvarSlider`, which can be dragged.

This example has steps 0 to 5 and starts at 3. Steps are 44 apart, and step 0 is centered at x = 22:

```
"Row_Level"                            // on Page_General
{
    "ControlName" "EditablePanel"  "fieldName" "Row_Level"  "visible" "1"  "wide" "264" "tall" "46" ...
    // Track, Fill and Thumb: "ControlName" "Panel", "visible" "1", "proportionaltoparent" "1", "paintbackground" "1", "mouseinputenabled" "0", and their own bgcolor_override
    "Track"   { ... "xpos" "22"  "ypos" "10" "zpos" "1" "wide" "220" "tall" "4" }      // 44 * 5 gaps
    "Fill"    { ... "xpos" "22"  "ypos" "10" "zpos" "2" "wide" "132" "tall" "4" }      // wide = 44 * step
    "Thumb"   { ... "xpos" "147" "ypos" "5"  "zpos" "3" "wide" "14"  "tall" "14" "PaintBackgroundType" "2" }   // xpos = 15 + 44 * step
    "Num_0"   { "ControlName" "CExLabel" "labelText" "0" "xpos" "0"  "ypos" "29" "zpos" "1" "wide" "44" "tall" "14" "textAlignment" "center" "mouseinputenabled" "0" ... }
    "Num_1"   { ... "labelText" "1" "xpos" "44" }                                      // and so on, up to Num_5
    "Click_0" { ...Click template, "fieldName" "Click_0", "xpos" "0",  "wide" "44", "border_armed" "NoBorder", "command" "engine mh_level_0; hud_reloadscheme" }
    "Click_1" { ...Click template, "fieldName" "Click_1", "xpos" "44", "wide" "44", "border_armed" "NoBorder", "command" "engine mh_level_1; hud_reloadscheme" }   // and so on, up to Click_5
}
```

```
// list mh_level.txt in mh_state.res
alias mh_level_clear "sixense_clear_bindings; sixense_write_bindings myhud/mh_level.txt"
alias mh_level_log   "con_logfile cfg/myhud/mh_level.txt"
alias mh_level_0 "mh_level_clear; mh_level_log; echo X; echo {; echo MainMenuOverride; echo {; echo MH_Menu; echo {; echo Page_General; echo {; echo Row_Level; echo {; echo Fill; echo {; echo wide; echo 0; echo }; echo Thumb; echo {; echo xpos; echo 15; echo }}}}}}; mh_unlog"
alias mh_level_1 "mh_level_clear; mh_level_log; echo X; echo {; echo MainMenuOverride; echo {; echo MH_Menu; echo {; echo Page_General; echo {; echo Row_Level; echo {; echo Fill; echo {; echo wide; echo 44; echo }; echo Thumb; echo {; echo xpos; echo 59; echo }}}}}}; mh_unlog"
alias mh_level_3 "mh_level_clear"      // the default, so it only clears the file
// mh_level_2, mh_level_4 and mh_level_5 follow the same pattern
```

- **Position:** with a spacing of `S`, button `n` is at `S * n` and is `S` wide, so its center is at `S / 2 + S * n`. The thumb's `xpos` is that center minus half its width. The track starts at `S / 2` and is `S * (steps - 1)` wide. If you change the spacing, the thumb's size or the number of steps, update the panels and aliases together.
- **Click areas:** make the buttons as wide as the spacing so there are no gaps, and tall enough to cover the numbers. Keep their `zpos` above the thumb's. Put them directly in the row so they all have the same `actionsignallevel`, which is `4` here.
- **One panel for each moving part:** each alias sets the thumb's `xpos` and the fill's `wide`. Unlike the radio group's markers, there's no default to hide. `Fill` is optional.
- **Rounding:** sizes and positions are scaled and truncated separately, so the thumb can be a pixel off-center at some resolutions.
- **Applying the value:** these aliases only move the slider. Also apply the setting in every alias, including the default, as in the radio group. If it changes a panel in the same menu, such as a preview, its keys can go in the same file. Use helper aliases if a command would go over 510 characters.

## Dropdown

A dropdown is a radio group whose options sit in a popover.

```
"Dd_Font"
{
    "ControlName" "EditablePanel" ... "wide" "120" "tall" "20"
    "Cur_Default"  { "ControlName" "CExLabel" "labelText" "Default"  "visible" "1" ... "mouseinputenabled" "0" }
    "Cur_Mono"     { "ControlName" "CExLabel" "labelText" "Mono"     "visible" "0" ... }
    "Arrow"        { "ControlName" "CExLabel" "labelText" "v" ... }
    "Click"        { ...Click template, "command" "engine mh_open_dd_font; hud_reloadscheme" }
}
"Dd_Font_List"                         // a sibling with high zpos so it draws over later rows
{
    "ControlName" "EditablePanel" "visible" "0" "zpos" "50"
    "pin_to_sibling" "Dd_Font" "pin_corner_to_sibling" "PIN_TOPLEFT" "pin_to_sibling_corner" "PIN_BOTTOMLEFT"
    "Bg"        { "ControlName" "Panel" "wide" "f0" "tall" "f0" "paintbackground" "1" "bgcolor_override" "mh_Black" }
    "Opt_Default" { "ControlName" "CExLabel" "labelText" "Default" "ypos" "0"  "tall" "20" "mouseinputenabled" "0" ... }
    "Opt_Default_Click" { ...Click template, "ypos" "0", "tall" "20", "command" "engine mh_font_default; mh_popup_clear; hud_reloadscheme" }
    "Opt_Mono"    { ... "ypos" "20" }
    "Opt_Mono_Click" { ... "ypos" "20", "command" "engine mh_font_mono; mh_popup_clear; hud_reloadscheme" }
}
```

```
alias mh_open_dd_font "mh_popup_clear; mh_popup_log; echo X; echo {; echo MainMenuOverride; echo {; echo MH_Menu; echo {; echo Page_Fonts; echo {; echo Dd_Font_List; echo {; echo visible; echo 1; echo }}}}}; mh_unlog"
alias mh_font_mono    "mh_fontsel_clear; mh_fontsel_log; echo X; echo {; echo MainMenuOverride; echo {; echo MH_Menu; echo {; echo Page_Fonts; echo {; echo Dd_Font; echo {; echo Cur_Default; echo {; echo visible; echo 0; echo }; echo Cur_Mono; echo {; echo visible; echo 1; echo }}}}}}; mh_unlog; ...apply the font..."
```

- The open list goes through the popup file, so opening any other popover closes it, and so does a restart.
- Add a full-page Catch button behind the list (lower `zpos` than the list, higher than the page) to close it on an outside click. The list's "current value" row can also close it.
- The selected option can be its own button above the list, whose click only closes it, so clicking it doesn't re-run the setting.
- Draw options as pinned chains (`pin_to_sibling` the previous option, `PIN_TOPLEFT` → `PIN_BOTTOMLEFT`) so adding one doesn't mean renumbering every `ypos`.

## A scrolling list

`CExScrollingEditablePanel` scrolls its children: the scroll range is the lowest child's bottom (hidden children count),
measured when it lays out (`tf_controls.cpp`). Put **every row in one child box with no `ypos`**:

```
"List"
{
    "ControlName" "CExScrollingEditablePanel" "xpos" "0" "ypos" "36" "wide" "304" "tall" "396" "restrict_width" "0"
    "ScrollBar" { "xpos" "rs1" "ypos" "0" "wide" "4" "tall" "f0" "zpos" "1000" "proportionaltoparent" "1" "nobuttons" "1"
                  "Slider" { "PaintBackgroundType" "0" "fgcolor_override" "mh_Line" } }   // no ControlName: the panel makes its own
    "Content"                                   // no ypos, on purpose
    {
        "ControlName" "EditablePanel" "xpos" "0" "wide" "304" "tall" "620"
        "Row_1" { ... }
        "Pop_Font" { ... }                      // popovers in here scroll with their row
    }
}
```

- **Why no `ypos`:** scrolling moves the children, and `hud_reloadscheme` (every click in a `#base` log menu) puts each
  child back at its `.res` position while the scroll bar keeps its value. The content jumps to the top with the bar
  still scrolled, and scrolling afterwards goes past the top or stops short (tested in-game). A block with no `ypos`
  keeps its panel where it is (`Panel::ApplySettings`), so one `Content` box without it stays scrolled.
- `restrict_width` `0`, or every child is made narrower by the scroll bar's width even when the bar is hidden.
- **Keep `Content`'s height fixed.** Logging a taller one while a popover was open and back afterwards left the old,
  bigger scroll range (tested in-game). Make it at least the list's height (a short list then doesn't scroll and has
  room for popovers below its rows), and open a popover upwards when it would pass the end.
- A list whose content changes with a logged file (accordion sections) works best as one scroll panel per state, each
  with fixed content, shown by the view file. Each keeps its own scroll position; there's no key to set one.
- TF2 has no way to scroll a list from a command, so a popover can't be outside the list: it wouldn't follow its row.

## Sliders and text

- `CCvarSlider` (`"cvar_name"`, `"minvalue"`, `"maxvalue"`) binds a slider to a cvar. Its range captions come from the min and max values. On the main menu, it sets the cvar when the slider is released (SDK). For a setting that isn't a cvar, see "Stepped slider".
- Text input to the HUD isn't possible with `#base` log, since a user can't type into a logged file. Offer fixed choices.

## Saved state at startup

The HUD's startup script (see `animations-and-scripts.md`) should:

1. Create `tf/cfg/<hud>/` if it's missing (`base-log.md`).
2. Define every alias.
3. `exec` each saved state script (`exec myhud/mh_st_trails.txt`) so toggles start in the right direction.
4. Clear transient files (popovers, open dropdowns).
5. Run `hud_reloadscheme`.

Logged `#base` files need nothing at startup. They're still on disk and get read when the HUD loads.

## First run

Run something once, ever, by checking whether a file exists:

```
alias mh_firstrun "exec mh_first_run"          // default: run the first-run script
alias mh_skip_firstrun "alias mh_firstrun mh_popup_clear"    // point it at a harmless command
exec myhud/mh_firstrun_done.txt                // if it exists, it contains "mh_skip_firstrun"
mh_firstrun
```

At the end of `mh_first_run.cfg`: `sixense_clear_bindings; sixense_write_bindings myhud/mh_firstrun_done.txt; con_logfile cfg/myhud/mh_firstrun_done.txt; echo mh_skip_firstrun; mh_unlog`.

**Log only that one word.** `echo alias; echo mh_firstrun` writes two lines, so `exec` runs `mh_firstrun` instead of turning it off. It then runs on every launch, and each run adds another copy to the file (7 copies seen in-game). If a HUD shipped with that bug, use a new file name so the old file is ignored. With the one-word version, later launches skip the first-run script: after several restarts, the files it writes still had their original timestamps.

To show something again after an update, version the file name (`mh_welcome_270_done.txt`).

## Folder-name warning

Many logged pointers use `../../custom/myhud/...`, which only resolves if the HUD folder has exactly that name. Warn the user when it doesn't:

```
// resource/ui/mainmenuoverride.res
"#base" "../../../../custom/myhud/resource/ui/mh_folder_ok.res"    // hides the warning; found only if the folder name is right
"#base" "mh_folder_warning.res"                                     // shows a full-screen warning panel
```

`mh_folder_ok.res` sets the warning panel's `visible`, `wide` and `tall` to `0`. It's listed first, so it wins when it loads.
