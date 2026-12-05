# Element types (`ControlName`)

Every panel block has a `ControlName` that picks the C++ class. In a file that a HUD element or dialog loads, panels that the code creates itself (by `fieldName`) already exist. Their `ControlName` in the file is informational, and changing it does nothing. Panels the code doesn't know about are created from `ControlName`, which is how HUDs add their own labels, images and buttons.

Prefer the `CEx*` versions in TF2 client files (HUD, main menu, TF2 dialogs). They add `fgcolor`, `allcaps`, TF2 borders and localization handling. Engine dialogs (options, server browser, console; GameUI) can only create the plain `vgui_controls` classes, so `CExLabel` and `CExButton` don't appear there.

**Check that a control exists in the live game and can be created from a file.** Being in the SDK isn't enough:

- **It needs a factory** (`DECLARE_BUILD_FACTORY`). Classes without one can only be created by code. Use the exact registered name: the macro's first argument, or the second for `DECLARE_BUILD_FACTORY_CUSTOM_ALIAS`. In `DECLARE_BUILD_FACTORY_DEFAULT_TEXT`, the second argument is only default text, so it's `CBitmapImagePanel`, not `BitmapImagePanel`. Don't copy names from stock files: if code creates the panel, its `ControlName` there can be wrong, like `ImageButton`.
- **It must be in the right DLL.** Some SDK controls aren't in the live game. Search for the name anywhere in the DLL, including inside longer strings. Use `tf/bin/x64/client.dll` for TF2 client files and `bin/x64/GameUI.dll` for the options dialog. A missing name means the control isn't there. Finding the name doesn't prove that a file can create it. Each DLL has its own list of factories, so what matters is which DLL creates the panel, not how it looks. If that DLL can't create a control, the SDK also asks the parent panels. Don't rely on a parent from another DLL.
- **It must be safe without setup from code.** `MenuItem` treats its parent as a `Menu`, so putting it anywhere else can crash the game (SDK `MenuItem::GetParentMenu`).

For working examples of many of these controls, see `examples.md`.

## Containers

| ControlName                 | Use                                                                                                           |
| --------------------------- | ------------------------------------------------------------------------------------------------------------- |
| `EditablePanel`             | The general container. Holds children, can paint a background and border. Use it for groups, pages, popovers. |
| `Panel`                     | A bare rectangle: backgrounds, separators, dividers. No children from a file.                                 |
| `ScrollableEditablePanel`   | Scrolls one child panel; has a `Scrollbar` sub-block. No factory, so code has to create it. |
| `CExScrollingEditablePanel` | TF2 scrolling container: children scroll, mouse wheel works (`allow_mouse_wheel_to_scroll`).                  |
| `CScrollableList`           | `CExScrollingEditablePanel` plus rows that code adds and stacks. Rows from a file aren't stacked, so HUDs can use `CExScrollingEditablePanel`. |
| `PropertySheet`             | Tabs. `tabskv` sets the tabs. No factory, so code has to create it. |
| `Frame`                     | A draggable window with a title bar. No factory, so code has to create it. |
| `CExpandablePanel`          | Animates between collapsed and expanded heights. No factory: use `CMatchHistoryEntryPanel`. |
| `CMatchHistoryEntryPanel`   | A `CExpandablePanel` that a file can create, for animated accordions. Set `collapsed_height`, `expanded_height` and `resize_time`. A button directly inside it runs `toggle_collapse`. Set `ignorescheme 1`, and hide its built-in `Container` and `BottomStats` with `visible 0`. Starts closed each time it's created. See jumphud's `SavelocContainer`. |
| `Divider`                   | A line drawn with `ButtonDepressedBorder`. That border is empty in TF2's default `clientscheme.res`, so on the main menu use a thin `Panel` with a background color. It does draw in the options window (user-tested). |

## Text

| ControlName               | Use                                                                                                   |
| ------------------------- | ----------------------------------------------------------------------------------------------------- |
| `CExLabel`                | Text in TF2 files: `labelText`, `font`, `fgcolor`, `textAlignment`, `allcaps`, `wrap`. The workhorse. |
| `Label`                   | Engine version of the above. In TF2 files prefer `CExLabel`.                                          |
| `CExRichText`, `RichText` | Multi-line scrolling text, can load `textfile`. On the main menu use `CExRichText`: `RichText` broke after `toggle mat_aaquality` (user-tested). |
| `CAutoFittingLabel`       | A label that shrinks its font to fit.                                                                 |
| `URLLabel`                | Clickable link (`URLText`).                                                                           |
| `TextEntry`               | An editable text field. It can't feed a HUD's logged state (see `custom-controls.md`), and one on the main menu couldn't be typed in (user-tested; cause unknown). |

## Buttons and inputs

| ControlName                                  | Use                                                                                                                                                    |
| -------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `CExButton`                                  | TF2 button: `command`, `border_default`/`_armed`/`_selected`/`_disabled`, colors per state, sounds. Can be the visible control itself or an invisible click area over other panels. |
| `CExImageButton`                             | `CExButton` with an image (`image_default`, `image_armed`, `image_selected`, `SubImage` block).                                                        |
| `Button`                                     | Engine button.                                                                                                                                         |
| `CImageButton`                               | Old TF2 image button (`activeimage`, `inactiveimage`). Stock files call it `ImageButton`, but the factory name is `CImageButton`. **Use `CExImageButton` for new buttons.** In the SDK, setting `inactiveimage` without `activeimage` can crash the game, `inactivedrawcolor` colors the active image, and another panel using the same image can change its size. Its few extras, such as text drawn over the image, rarely matter. Keep it where code expects it. Only `client.dll` registers either control, so don't use them in engine dialogs. There, put a transparent `Button` over an `ImagePanel`. |
| `CheckButton`, `CExCheckButton`              | A checkbox. Not saved anywhere by itself, but a file can set `selected`. Runs the same `command` when checked and unchecked. `CExCheckButton` adds nothing a file can use and ignores `fgcolor` (use `defaultFgColor_override`). Engine dialogs can't create it. |
| `CvarToggleCheckButton`                      | A checkbox for a cvar (`cvar_name`). **Add `"command" "ApplyChanges"` so that clicking it sets the cvar to 0 or 1 right away** (user-tested in the options window). Without it, a click doesn't change the cvar unless code applies it. It can't run aliases. Only archived cvars are saved across restarts. The text only changes color on hover while it's off (user-tested), because `Button` ignores the hover while selected. With mouse input off, it still follows the cvar every frame, so it can be a display under a click button (user-tested on the pause menu). See `custom-controls.md`. |
| `RadioButton`                                | Grouped by parent and `tabPosition` (`SubTabPosition` is the arrow-key order). **Never runs its `command`.** Use it as a display: log `selected` and put a `CExButton` over it. |
| `ComboBox`                                   | Engine dropdown. Items come from code, so HUDs build their own dropdowns (`custom-controls.md`).                                                       |
| `Slider`, `CCvarSlider`                      | Only code can read a `Slider`'s value, so HUDs need `CCvarSlider`, which sets a cvar when released (`cvar_name`, `minvalue`, `maxvalue`). For other settings, fake a stepped slider (`custom-controls.md`). |
| `ToggleButton`, `ExpandButton`               | `ToggleButton` stays on, and `ExpandButton` is an arrow that points right or down. A file can set `selected`, so use them as displays with a `CExButton` on top. |
| `MenuButton`                                 | Opens a menu that has to come from code. |

## Images and graphics

| ControlName                                             | Use                                                                                                             |
| ------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------- |
| `ImagePanel`                                            | Draws a material (`image`, relative to `materials/vgui/`). `scaleImage`, `tileImage`, `drawcolor`, `fillcolor`. |
| `CTFImagePanel`                                         | `ImagePanel` that swaps image by team (`teambg_1`, `teambg_2` red, `teambg_3` blue).                            |
| `ScalableImagePanel`                                    | Nine-slice image (`src_corner_*`, `draw_corner_*`). Good for rounded boxes at any size.                         |
| `CIconPanel`                                            | Draws an icon from `scripts/mod_textures.txt` (`icon`).                                                         |
| `CircularProgressBar`                                   | A circular image filled up to `progress`. A file can set a fixed value. |
| `RotatingProgressBar`                                   | An image that turns from `start_degrees` towards `end_degrees` at `approach_speed` degrees per second when its settings are applied. `progress` sets how far it goes. It turns even while hidden, so a short turn can finish before anyone sees it. For a spinner, use `progress 1` and a very large `end_degrees`. The `rotating_*` values are in real pixels. |
| `ContinuousProgressBar`, `ProgressBar`                  | Bars. A file can set a fixed `progress` (0 to 1). To move a bar, code sets `progress` or the dialog variable named by `variable` (a whole number from 0 to 100, not a cvar). `AnalogBar` and `ContinuousAnalogBar` are in the SDK but not in the live game. |
| `AnimatingImagePanel`                                   | Shows a numbered set of images, but only code can start the animation. Use an `ImagePanel` with an animated VMT instead. |
| `CBitmapImagePanel`                                     | Works with this exact name (user-tested in the options window). Its one real extra is `preserveAspectRatio`, which fits an image without stretching it, plus `imageAlignment`. Otherwise use `ImagePanel` with `scaleImage 1` and a panel that matches the image's shape (such as `wide "o1"` for a square). |
| `CTFParticlePanel`                                      | Plays particle effects in a panel (`ParticleEffects` sub-block).                                                |
| `CModelPanel`, `CBaseModelPanel`, `CTFPlayerModelPanel` | 3D models (`model` sub-block, `fov`, `angles_*`, `origin_*`).                                                   |
| `CItemModelPanel`                                       | Item icon and name (`itemmodelpanel` sub-block).                                                                |
| `CAvatarImagePanel`                                     | Steam avatar (`scaleImage`); the player comes from code.                                                        |
| `CTFLogoPanel`                                          | TF2 logo with animation.                                                                                        |
| `CExplanationPopup`                                     | Tutorial-style callout (`explanation_title`, `explanation_body`, `next_explanation`).                           |

## HUD elements and code panels

HUD elements (`HudPlayerHealth`, `HudWeaponAmmo`, `CHudAccountPanel`, `HudKillStreak`, ...) are placed in `scripts/hudlayout.res`. Their contents come from their own `resource/ui/*.res`. Labels inside elements often show `%variables%` the element fills in (`%Health%`, `%Ammo%`). Only the names that element's code sets work. Search the stock file or the SDK (`src/game/client/tf/`) for them.

The SDK's full factory list (`DECLARE_BUILD_FACTORY` in `src/game/client/` and `src/vgui2/vgui_controls/`) has about 160 names. If a file in the game uses a `ControlName` that isn't listed here, search the SDK for its class before assuming what it accepts.
