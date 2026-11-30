# Element types (`ControlName`)

Every panel block has a `ControlName` that picks the C++ class. In a file that a HUD element or dialog loads, panels that the code creates itself (by `fieldName`) already exist. Their `ControlName` in the file is informational, and changing it does nothing. Panels the code doesn't know about are created from `ControlName`, which is how HUDs add their own labels, images and buttons.

Prefer the `CEx*` versions in TF2 client files (HUD, main menu, TF2 dialogs). They add `fgcolor`, `allcaps`, TF2 borders and localization handling. Engine dialogs (options, server browser, console; GameUI) can only create the plain `vgui_controls` classes, so `CExLabel` and `CExButton` don't appear there.

## Containers

| ControlName                 | Use                                                                                                           |
| --------------------------- | ------------------------------------------------------------------------------------------------------------- |
| `EditablePanel`             | The general container. Holds children, can paint a background and border. Use it for groups, pages, popovers. |
| `Panel`                     | A bare rectangle: backgrounds, separators, dividers. No children from a file.                                 |
| `ScrollableEditablePanel`   | Scrolls one child panel; has a `Scrollbar` sub-block.                                                         |
| `CExScrollingEditablePanel` | TF2 scrolling container: children scroll, mouse wheel works (`allow_mouse_wheel_to_scroll`).                  |
| `CScrollableList`           | A TF2 vertical list of child panels.                                                                          |
| `PropertySheet`             | Tabs. `tabskv` sets the tabs. Mostly in dialogs.                                                              |
| `Frame`                     | A draggable window with a title bar. Dialogs only.                                                            |
| `CExpandablePanel`          | Animates between collapsed and expanded heights.                                                              |

## Text

| ControlName               | Use                                                                                                   |
| ------------------------- | ----------------------------------------------------------------------------------------------------- |
| `CExLabel`                | Text in TF2 files: `labelText`, `font`, `fgcolor`, `textAlignment`, `allcaps`, `wrap`. The workhorse. |
| `Label`                   | Engine version of the above. In TF2 files prefer `CExLabel`.                                          |
| `CExRichText`, `RichText` | Multi-line scrolling text, can load `textfile`.                                                       |
| `CAutoFittingLabel`       | A label that shrinks its font to fit.                                                                 |
| `URLLabel`                | Clickable link (`URLText`).                                                                           |
| `TextEntry`               | An editable text field. It can't feed a HUD's logged state (see `custom-controls.md`).                |

## Buttons and inputs

| ControlName                                  | Use                                                                                                                                                    |
| -------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `CExButton`                                  | TF2 button: `command`, `border_default`/`_armed`/`_selected`/`_disabled`, colors per state, sounds. Can be the visible control itself or an invisible click area over other panels. |
| `CExImageButton`                             | `CExButton` with an image (`image_default`, `image_armed`, `image_selected`, `SubImage` block).                                                        |
| `Button`                                     | Engine button.                                                                                                                                         |
| `ImageButton`                                | Old TF2 image button (`activeimage`, `inactiveimage`). Prefer `CExImageButton`.                                                                        |
| `CheckButton`, `CExCheckButton`              | A checkbox. Not saved anywhere by itself.                                                                                                              |
| `CvarToggleCheckButton`                      | A checkbox bound to a cvar (`cvar_name`, optional `cvar_value`).                                                                                       |
| `RadioButton`                                | Radio buttons, grouped by `SubTabPosition`.                                                                                                            |
| `ComboBox`                                   | Engine dropdown. Items come from code, so HUDs build their own dropdowns (`custom-controls.md`).                                                       |
| `Slider`, `CCvarSlider`                      | Slider; the `CCvar` one binds to a cvar (`cvar_name`, `minvalue`, `maxvalue`).                                                                         |
| `MenuButton`, `ToggleButton`, `ExpandButton` | Specialized buttons; rarely needed in a HUD.                                                                                                           |

## Images and graphics

| ControlName                                             | Use                                                                                                             |
| ------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------- |
| `ImagePanel`                                            | Draws a material (`image`, relative to `materials/vgui/`). `scaleImage`, `tileImage`, `drawcolor`, `fillcolor`. |
| `CTFImagePanel`                                         | `ImagePanel` that swaps image by team (`teambg_1`, `teambg_2` red, `teambg_3` blue).                            |
| `ScalableImagePanel`                                    | Nine-slice image (`src_corner_*`, `draw_corner_*`). Good for rounded boxes at any size.                         |
| `CIconPanel`                                            | Draws an icon from `scripts/mod_textures.txt` (`icon`).                                                         |
| `CircularProgressBar`, `RotatingProgressBar`            | Images driven by a value from code.                                                                             |
| `ContinuousProgressBar`, `ProgressBar`, `AnalogBar`     | Bars; the value comes from code (`progress` sets a static value).                                               |
| `CTFParticlePanel`                                      | Plays particle effects in a panel (`ParticleEffects` sub-block).                                                |
| `CModelPanel`, `CBaseModelPanel`, `CTFPlayerModelPanel` | 3D models (`model` sub-block, `fov`, `angles_*`, `origin_*`).                                                   |
| `CItemModelPanel`                                       | Item icon and name (`itemmodelpanel` sub-block).                                                                |
| `CAvatarImagePanel`                                     | Steam avatar (`scaleImage`); the player comes from code.                                                        |
| `CTFLogoPanel`                                          | TF2 logo with animation.                                                                                        |
| `CExplanationPopup`                                     | Tutorial-style callout (`explanation_title`, `explanation_body`, `next_explanation`).                           |

## HUD elements and code panels

HUD elements (`HudPlayerHealth`, `HudWeaponAmmo`, `CHudAccountPanel`, `HudKillStreak`, ...) are placed in `scripts/hudlayout.res`. Their contents come from their own `resource/ui/*.res`. Labels inside elements often show `%variables%` the element fills in (`%Health%`, `%Ammo%`). Only the names that element's code sets work. Search the stock file or the SDK (`src/game/client/tf/`) for them.

The SDK's full factory list (`DECLARE_BUILD_FACTORY` in `src/game/client/` and `src/vgui2/vgui_controls/`) has about 160 names. If a file in the game uses a `ControlName` that isn't listed here, search the SDK for its class before assuming what it accepts.
