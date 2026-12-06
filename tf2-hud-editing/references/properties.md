# Properties reference

Keys each control reads in `ApplySettings` (Source SDK 2013: `src/vgui2/vgui_controls/*.cpp`, `src/game/client/econ/econ_controls.cpp`, `src/game/client/tf/vgui/`). Keys are case-insensitive. A class also reads every key of the classes it inherits from (inheritance in brackets). Search this file for a key or class; don't read it top to bottom.

`0/1` = boolean. _Color_ = a scheme color name or `"R G B A"`. _Border_ = a scheme border name. _Font_ = a scheme font name. _Image_ = path under `materials/vgui/` without extension.

## Panel (every control)

| Key                                                                               | Value                                                                                                                                                     | Notes                                                                             |
| --------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------- |
| `ControlName`                                                                     | class                                                                                                                                                     | see `elements.md`                                                                 |
| `fieldName`                                                                       | name                                                                                                                                                      | not read when a file is loaded: a block is matched to its panel, and a new panel is named, by the block's name (`BuildGroup::ApplySettings`, `NewControl`). Harmless to keep; big generated files can leave it out (tested in-game) |
| `xpos`, `ypos`                                                                    | position                                                                                                                                                  | `r`, `c`, `s`, `p` prefixes and `+`/`-`; see `hud-basics.md`. **Missing, the panel keeps its current position** (`ComputePos` gets no value) instead of going to 0 |
| `wide`, `tall`                                                                    | size                                                                                                                                                      | `f`, `p`, `o`, `s` prefixes                                                       |
| `zpos`                                                                            | int                                                                                                                                                       | draw order among siblings; missing, the panel keeps its current one |
| `visible`                                                                         | 0/1                                                                                                                                                       | default 1                                                                         |
| `enabled`                                                                         | 0/1                                                                                                                                                       | default 1; disabled buttons ignore clicks and use disabled colors                 |
| `proportionaltoparent`                                                            | 0/1                                                                                                                                                       | sizes/positions relative to the parent instead of the screen                      |
| `paintbackground`                                                                 | 0/1                                                                                                                                                       |                                                                                   |
| `paintbackgroundtype`                                                             | 0/1/2                                                                                                                                                     | 0 rectangle, 1 single texture, 2 rounded corners                                  |
| `paintborder`                                                                     | 0/1                                                                                                                                                       |                                                                                   |
| `bgcolor_override`, `fgcolor_override`                                            | _Color_                                                                                                                                                   |                                                                                   |
| `border`                                                                          | _Border_                                                                                                                                                  |                                                                                   |
| `RoundedCorners`                                                                  | bitmask                                                                                                                                                   | which corners round when `paintbackgroundtype` 2 (1 TL, 2 TR, 4 BL, 8 BR; 15 all) |
| `alpha`                                                                           | 0–255                                                                                                                                                     | whole-panel alpha (animatable)                                                    |
| `mouseinputenabled`                                                               | 0/1                                                                                                                                                       | default 1; 0 lets clicks pass through to panels below |
| `keyboardinputenabled`                                                            | 0/1                                                                                                                                                       |                                                                                   |
| `actionsignallevel`                                                               | int                                                                                                                                                       | exact number of parents up a click's command is sent; too high crashes the game |
| `pin_to_sibling`                                                                  | sibling name                                                                                                                                              |                                                                                   |
| `pin_corner_to_sibling`, `pin_to_sibling_corner`                                  | `PIN_TOPLEFT`, `PIN_TOPRIGHT`, `PIN_BOTTOMLEFT`, `PIN_BOTTOMRIGHT`, `PIN_CENTER_TOP`, `PIN_CENTER_RIGHT`, `PIN_CENTER_BOTTOM`, `PIN_CENTER_LEFT` (or 0–8) |                                                                                   |
| `AutoResize`                                                                      | 0–3                                                                                                                                                       | 0 none, 1 right, 2 down, 3 both: grows with the parent (dialogs)                  |
| `PinCorner`, `UnpinnedCornerOffsetX/Y`, `PinnedCornerOffsetX/Y`                   |                                                                                                                                                           | used with `AutoResize`                                                            |
| `tooltiptext`                                                                     | string                                                                                                                                                    |                                                                                   |
| `tabPosition`                                                                     | int                                                                                                                                                       | keyboard focus order                                                              |
| `usetitlesafe`                                                                    | 0/1                                                                                                                                                       | console title-safe area                                                           |
| `IgnoreScheme`                                                                    | 0/1                                                                                                                                                       | skip scheme settings                                                              |
| `skip_autoresize`                                                                 | 0/1                                                                                                                                                       | (EditablePanel)                                                                   |
| `navUp`, `navDown`, `navLeft`, `navRight`, `navActivate`, `navBack`, `navToRelay` | panel name                                                                                                                                                | controller navigation                                                             |
| `<key>_minmode`                                                                   |                                                                                                                                                           | read instead of `<key>` when `cl_hud_minmode 1`                                   |

## Label [Panel] / CExLabel [Label]

| Key                                            | Value                                                                                              | Notes                                                  |
| ---------------------------------------------- | -------------------------------------------------------------------------------------------------- | ------------------------------------------------------ |
| `labelText`                                    | text or `#token`                                                                                   | `%name%` variables filled by code                      |
| `font`                                         | _Font_                                                                                             |                                                        |
| `textAlignment`                                | `north-west`, `north`, `north-east`, `west`, `center`, `east`, `south-west`, `south`, `south-east` | default `west`                                         |
| `textinsetx`, `textinsety`                     | int                                                                                                | text offset inside the panel. `textinsetx` only moves `west`/`east`-aligned text (added on the left, subtracted on the right); `textinsety` is added for every alignment, so a `center`ed label with `textinsety` 8 sits 8 below the middle (`Label::Paint`; used to put a button's text in its lower part, tested in-game) |
| `use_proportional_insets`                      | 0/1                                                                                                | scale the insets                                       |
| `wrap`, `centerwrap`                           | 0/1                                                                                                | wrap lines; centre each wrapped line                   |
| `allcaps`                                      | 0/1                                                                                                | can truncate text that fits (see note below the table) |
| `auto_wide_tocontents`, `auto_tall_tocontents` | 0/1                                                                                                | size to the text                                       |
| `associate`                                    | panel name                                                                                         | focus that control when the label's hotkey is pressed  |
| `brighttext`, `dulltext`                       | 0/1                                                                                                | scheme bright/dull text color                          |
| `fgcolor`                                      | _Color_                                                                                            | CExLabel: text color (also `fgcolor_override`)         |

**`allcaps` truncation:** `"allcaps" "1"` can cut text off with an ellipsis even when the label has room: `example_string` with `allcaps 1` may draw `EXAMP...`, while `EXAMPLE_STRING` with `allcaps 0` draws in full (user-tested). In the SDK's `Label::ApplySettings`, `labelText` is set before `allcaps` is read. `SetText` sizes the text image from the lowercase string, and `SetAllCaps` doesn't measure it again, so the space set aside is the lowercase width while the uppercase glyphs draw wider. **Write the text in upper case (in the string itself or the `chat_english.txt` token) and leave `allcaps` at 0.** Use `allcaps 1` only for labels where the string cannot be modified another way (typically %variables%).

## Button [Label] / CExButton [Button]

| Key                                                                                                                                                                  | Value      | Notes                                                                                                                                                                        |
| -------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `command`                                                                                                                                                            | string     | `engine <console commands>` runs console commands; other strings go to the parent's `OnCommand`                                                                              |
| `default`                                                                                                                                                            | 0/1        | Enter activates it                                                                                                                                                           |
| `selected`                                                                                                                                                           | 0/1        | starts selected                                                                                                                                                              |
| `button_activation_type`                                                                                                                                             | 0/1/2      | 0 press+release (normal), 1 on press, 2 on release                                                                                                                           |
| `stay_armed_on_click`, `stayselectedonclick`                                                                                                                         | 0/1        |                                                                                                                                                                              |
| `sound_armed`, `sound_depressed`, `sound_released`                                                                                                                   | sound path | `UI/buttonclick.wav`                                                                                                                                                         |
| `defaultFgColor_override`, `armedFgColor_override`, `depressedFgColor_override`, `selectedFgColor_override`, `disabledFgColor_override`, `disabledfgcolor2_override` | _Color_    | text color per state (armed = hover)                                                                                                                                         |
| `defaultBgColor_override`, `armedBgColor_override`, `depressedBgColor_override`, `selectedBgColor_override`, `disabledBgColor_override`                              | _Color_    | background per state                                                                                                                                                         |
| `keyboardFocusColor_override`, `blinkFgColor_override`                                                                                                               | _Color_    |                                                                                                                                                                              |
| `border_default`, `border_armed`, `border_selected`, `border_disabled`                                                                                               | _Border_   | CExButton. Order: disabled → selected → armed → default → engine `ButtonBorder`/`ButtonDepressedBorder`. Pressing selects the button, so `border_selected` shows while held. |
| `fgcolor`                                                                                                                                                            | _Color_    | CExButton text color. Match it to `defaultFgColor_override`, because reapplying settings (`hud_reloadscheme`) sets the text to `fgcolor` until the button updates its layout, such as on hover                                                                                                                                                         |

## CExImageButton [CExButton]

| Key                                                                                                         | Value                                                                                   |
| ----------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------- |
| `image_default`, `image_armed`, `image_selected`                                                            | _Image_                                                                                 |
| `image_drawcolor`, `image_armedcolor`, `image_depressedcolor`, `image_selectedcolor`, `image_disabledcolor` | RGBA only (`255 255 255 255`). In the SDK, scheme color names are ignored. |
| `SubImage`                                                                                                  | block: settings for the image. The button makes this `ImagePanel` itself, so the block only sizes it (`wide`/`tall` `f0`, `scaleImage` 1, `zpos` -1). **The image draws over the button's own text**: a button with text can only use see-through images (a lamp, an outline); paint a flat face with `armedBgColor_override` instead. |

## CheckButton [ToggleButton → Button] / CvarToggleCheckButton

| Key               | Value                                                                                                                                                | Notes                                 |
| ----------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------- |
| `smallcheckimage` | 0/1 | 1 draws the box and check mark with `MarlettSmall` instead of `Marlett`. Stock `SourceScheme` doesn't have `MarlettSmall`, and on an options page with this set to 1, neither appeared (user-tested). Leave it out of engine dialogs; that fix hasn't been tested in-game. |
| `cvar_name`       | cvar                                                                                                                                                 | CvarToggleCheckButton                 |
| `cvar_value`      | 0/1 | CvarToggleCheckButton. In the SDK, it only sets a starting state, which the cvar's real value then replaces. It doesn't choose which value counts as checked. |
| scheme            | `CheckButton.TextColor`, `.BgColor`, `.Border1`, `.Border2`, `.Check`, `.SelectedTextColor`, `.DisabledFgColor`, `.DisabledBgColor`, `.ArmedBgColor` |                                       |
| color overrides   | `defaultFgColor_override`, `selectedFgColor_override`, ... | Work per checkbox, although `ApplySchemeSettings` sets the scheme colors: Button's colors are registered as overridable and reapplied after it (SDK, user-tested). A cvar sets `selected`, not `depressed`, so on uses the selected colors. |

In the SDK, `CheckButton::ApplySchemeSettings` also turns its background off (`SetPaintBackgroundEnabled(false)`), and `GetBorder` returns nothing, so `paintbackground`, the background colors and borders do nothing. It forces west alignment, and draws its box (`Marlett`, or `MarlettSmall`) plus an unscaled 6 px gap before the text. With the scheme's `Marlett` at tall 20, the text started 29 units right of the checkbox's left edge at 2560x1440 (user-tested). See `custom-controls.md`, "A styled cvar toggle".

## RadioButton [ToggleButton]

`SubTabPosition` (group id among siblings), `TabPosition`.

## Slider [Panel] / CCvarSlider

`leftText`, `rightText`, `numTicks` (number of gaps), `rangeMin`, `rangeMax`, `thumbwidth`. CCvarSlider: `cvar_name`, `minvalue`, `maxvalue` (captions show the range).

## TextEntry [Panel]

`font`, `editable`, `maxchars`, `NumericInputOnly`, `textHidden`, `unicode`, `selectallonfirstfocus`, `selectionColor_override`, `selectionTextColor_override`, `defaultSelectionBG2Color_override`.

## ComboBox [TextEntry]

`border_override`, `Button` (sub-block for the arrow button). Items come from code.

## RichText [Panel] / CExRichText

`text`, `textfile` (path to a text file), `maxchars`, `scrollbar` 0/1. CExRichText: `font`, `fgcolor`, `image_up_arrow`, `image_down_arrow`, `image_up_arrow_mouseover`, `image_down_arrow_mouseover`, `image_line`, `image_box`.

## ImagePanel [Panel]

| Key                                               | Value    | Notes                                                            |
| ------------------------------------------------- | -------- | ---------------------------------------------------------------- |
| `image`                                           | _Image_  |                                                                  |
| `scaleImage`                                      | 0/1      | stretch to the panel                                             |
| `scaleAmount`                                     | float    | scale factor when not stretching                                 |
| `scaleProportional`                               | 0/1      |                                                                  |
| `tileImage`, `tileHorizontally`, `tileVertically` | 0/1      |                                                                  |
| `positionImage`                                   | 0/1      | default 1                                                        |
| `drawcolor` / `drawcolor_override`                | _Color_  | tint                                                             |
| `fillcolor` / `fillcolor_override`                | _Color_  | background fill                                                  |
| `rotation`                                        | 0–3      | 0 unrotated; 1–3 are 90°/180° turns (see `ROTATED_*` in the SDK) |
| `border`                                          | _Border_ |                                                                  |

`CTFImagePanel` [ImagePanel]: `teambg_1`, `teambg_2`, `teambg_3` (spectator/red/blue images).

## ScalableImagePanel [Panel]

`image`, `src_corner_width`, `src_corner_height` (texture pixels), `draw_corner_width`, `draw_corner_height` (scaled by screen height ÷ 480), `drawcolor`.

## Other image and graphics panels

| Class                                     | Keys                                                                                                                                                                                                                       |
| ----------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `CBitmapImagePanel`                       | `image`, `imagecolor`, `imageAlignment`, `preserveAspectRatio`, `filtered`                                                                                                                                                 |
| `AnimatingImagePanel`                     | `image` (base name), `frames`, `anim_framerate`, `scaleImage`                                                                                                                                                              |
| `CircularProgressBar`                     | `fg_image`, `bg_image`                                                                                                                                                                                                     |
| `RotatingProgressBar`                     | `image`, `start_degrees`, `end_degrees`, `approach_speed`, `rot_origin_x_percent`, `rot_origin_y_percent`, `rotating_x`, `rotating_y`, `rotating_wide`, `rotating_tall`                                                    |
| `ProgressBar`                             | `progress`, `variable` (dialog variable name)                                                                                                                                                              |
| `CIconPanel`                              | `icon` (from `mod_textures.txt`), `scaleImage`                                                                                                                                                                             |
| `CAvatarImagePanel`                       | `scaleImage`                                                                                                                                                                                                               |
| `CTFParticlePanel`                        | `ParticleEffects` block of numbered entries: `particleName`, `particle_xpos`, `particle_ypos`, `particle_scale`, `angles`, `loop`, `start_activated`                                                                       |
| `CBaseModelPanel` / `CTFPlayerModelPanel` | `fov`, `allow_rot`, `allow_pitch`, `allow_manip`, `render_texture`, `use_particle`, `force_pos`, `model` block: `modelname`, `skin`, `angles_x/y/z`, `origin_x/y/z`, `frame_origin_x/y/z`, `spotlight`, `animation` blocks |
| `CItemModelPanel`                         | `itemmodelpanel` block (`inventory_image_type`, `use_item_rendertarget`, `allow_rot`), plus nested label/image panels                                                                                                      |
| `CExplanationPopup`                       | `explanation_title`, `explanation_body`, `next_explanation`, `callout_inparents_x/y`, `start_x/y/wide/tall`, `end_x/y/wide/tall`                                                                                           |

## Containers

| Class                       | Keys                                                                                                                                                                                                                                                                                                                           |
| --------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `EditablePanel`             | children blocks, `skip_autoresize`                                                                                                                                                                                                                                                                                             |
| `ScrollableEditablePanel`   | `Scrollbar` sub-block; one child is the scrolling content                                                                                                                                                                                                                                                                      |
| `CExScrollingEditablePanel` | `allow_mouse_wheel_to_scroll`, `scroll_step`, `bottom_buffer`, `restrict_width` (default 1: every child is narrowed by the scroll bar's width, shown or not), `Scrollbar` sub-block. See `custom-controls.md`, "A scrolling list"                                                                                                                                                                                                                         |
| `CExpandablePanel`          | `expand_direction`, `collapsed_height`, `expanded_height`, `resize_time`, `invalidate_parent_on_resize`                                                                                                                                                                                                                        |
| `PropertySheet`             | `tabskv`, `tabwidth`, `tabheight`, `tabheight_small`, `tabxfittotext`, `tabxindent`, `tabxdelta`, `yoffset`, `transition_time`, `activeborder_override`, `normalborder_override`                                                                                                                                               |
| `Frame`                     | `title`, `title_font`, `settitlebarvisible`, `setclosebuttonvisible`, `clientinsetx_override`, `titletextinsetX`, `titletextinsetY`, `titlebarbgcolor_override`, `titlebarfgcolor_override`, `titlebardisabledbgcolor_override`, `titlebardisabledfgcolor_override`, `infocus_bgcolor_override`, `outoffocus_bgcolor_override` |
| `SectionedListPanel`        | `linespacing`, `linegap`, `sectiongap`                                                                                                                                                                                                                                                                                         |
| `ListPanel`                 | `show_columns`, `autohide_buttons`, `autohide_scrollbar`                                                                                                                                                                                                                                                                       |
| `MessageDialog`             | `button_margin`, `button_separator`, `footer_tall`, `activity_indent`, `messagecolor`, `titlecolor`, `buttontextcolor`                                                                                                                                                                                                         |

## Keys read from scheme borders on any panel

A border can also carry `paintfirst 1` (paint the border under the background and text) and `backgroundtype` (set on the border, read by the panel). Line border `inset "l t r b"` shrinks the area the text paints in, but not the background.
