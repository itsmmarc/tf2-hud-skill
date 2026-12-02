# HUD basics

## Folder layout

```
tf/custom/<hud>/
  info.vdf                     "<hud>" { "ui_version" "3" }   (marks the folder as a HUD)
  resource/
    clientscheme.res           colors, fonts, borders for the in-game HUD and TF2 menus (restart to apply)
    sourcescheme.res           same for engine dialogs: options, server browser, console (restart to apply)
    chatscheme.res             chat box scheme (restart to apply)
    chat_english.txt           localization overrides and new tokens (UTF-16LE with BOM)
    gamemenu.res               main menu buttons (old-style, still read)
    ui/*.res                   one file per panel: hudplayerhealth.res, mainmenuoverride.res, ...
    ui/econ/*.res              store, loadout, item panels
    optionssub*.res            GameUI options tabs
  scripts/
    hudlayout.res              placement of every HUD element; also overrides other elements by name
    hudanimations_manifest.txt list of animation files (first definition of an event wins)
    hudanimations_*.txt        animation events
    mod_textures.txt           sprite icons for the HUD
    kb_act.lst                 the Options > Keyboard action list
  materials/
    vgui/...                   images for ImagePanel ("image" is relative to materials/vgui/)
    vgui/replay/thumbnails/<hud>/... or vgui/logos/<hud>/...   custom HUD textures (see "Images")
  cfg/                         HUD scripts, run with exec; valve.rc here runs at startup
  shaders/fxc/                 compiled screenspace shaders (.vcs)
  sound/, particles/           optional overrides
```

The game merges every `tf/custom/*` folder over `tf/`. When two custom folders provide the same file, the one first in alphabetical order wins.

Files a HUD writes at runtime go in `tf/cfg/<hud>/`, not in the HUD folder. That's the only place `sixense_write_bindings` can empty a file (see `base-log.md`).

## KeyValues syntax

```
#base "other.res"              // must sit outside every block, normally at the top
"RootName"                      // ignored when the file is #base'd
{
    "PanelName"
    {
        "ControlName"   "CExLabel"
        "fieldName"     "PanelName"
        "xpos"          "c-50"
        "visible"       "1"   [$WIN32]   // conditional: $WIN32 $WINDOWS $OSX $LINUX $POSIX $X360
        "visible"       "0"   [!$WIN32]
    }
}
```

- Quotes are optional around a token with no spaces or special characters. `{` and `}` end a token, so `a{b{c 1}}` parses.
- Keys are case-insensitive.
- `//` starts a comment.
- When a key is repeated in one block, the first value counts (conditional lines that fail are skipped).
- `#base` merges another file in (see `base-log.md` for priority and paths).

## Sizes, positions and scaling

All values are in a 480-tall proportional space unless they use a prefix: `px = floor(value * screenHeight / 480)`. Width scales by the same factor, so wider screens just have more proportional units across (`f0` handles that).

`xpos`/`ypos`:

| Form                  | Meaning                                                                    |
| --------------------- | -------------------------------------------------------------------------- |
| `20`                  | 20 units from the parent's left/top                                        |
| `r20`                 | 20 units from the right/bottom edge (the panel's left/top edge sits there) |
| `c-50`                | 50 units left of the centre                                                |
| `cs-0.5`              | centre plus a fraction of the panel's own size: `cs-0.5` centres the panel |
| `rs1`                 | right edge minus 1 × own size: flush right. `rs1-5` adds a 5-unit gap      |
| `s0.5`, `p0.5`        | fraction of own size / parent size                                         |
| `"100-23"`, `"254+5"` | `+`/`-` between terms (current TF2 only)                                   |

`wide`/`tall`:

| Form   | Meaning                                                    |
| ------ | ---------------------------------------------------------- |
| `100`  | 100 proportional units                                     |
| `f0`   | full parent size; `f10` = full minus 10                    |
| `p0.5` | fraction of the parent                                     |
| `o1`   | the other axis times 1 (square: `"tall" "40" "wide" "o1"`) |

- `"proportionaltoparent" "1"` makes `f`, `p`, `r`, `c` use the parent's size instead of the screen. Almost every nested panel wants this.
- **Sizes are truncated to whole pixels, so repeated parts can come out a pixel different.** For example, ten tiles each with a 2-unit strip along the bottom can end up 5 or 6 px thick at 1440p, depending on how each was positioned. To keep them identical, give each repeated part a fixed-size container (`"wide" "30" "tall" "30"`). Inside it, size and place everything relative to the container: `"ypos" "rs1"`, `"wide" "f0"`, `"tall" "p0.0667"`. A child that must fill a strip exactly can be clipped by a strip-sized panel, with an oversized child centered inside (`"ypos" "cs-0.5"`).
- `zpos` sets draw order among siblings (higher on top).
- Pinning: `pin_to_sibling`, `pin_corner_to_sibling` (`PIN_TOPLEFT`, `PIN_TOPRIGHT`, `PIN_BOTTOMLEFT`, `PIN_BOTTOMRIGHT`, `PIN_CENTER_TOP`, `PIN_CENTER_RIGHT`, `PIN_CENTER_BOTTOM`, `PIN_CENTER_LEFT`) and `pin_to_sibling_corner`. Your corner goes on the sibling's corner, then xpos/ypos push the panel _away from the sibling's corner_: positive moves right/down from a right/bottom corner and left/up from a left/top one. A chain of pinned panels is the easiest way to build lists that keep their spacing.
- `cl_hud_minmode 1` makes the game read `<key>_minmode` versions of keys where a file defines them (for example `xpos_minmode`).

## Schemes

`clientscheme.res` (in-game HUD, TF2 menus) and `sourcescheme.res` (engine dialogs) share one layout:

```
Scheme
{
    Colors          { "Name" "255 255 255 255" }
    BaseSettings    { "Button.BgColor" "Name" ... }   // control defaults, by Control.Key
    Fonts           { "FontName" { "1" { "name" "TF2 Build" "tall" "24" "weight" "500" "antialias" "1" "yres" "1 10000" } } }
    Borders         { "BorderName" { ... } }
    CustomFontFiles { "1" { "font" "resource/fonts/x.ttf" "name" "X" } }
}
```

- Colors are `"R G B A"`. Everything else refers to them by name. **Named colors are the way to set a color through a logged file, since a logged value can't contain spaces.**
- Font entries: `name` (the family name inside the font file, not the file name), `tall`, `weight`, `antialias`, `additive`, `outline`, `dropshadow`, `blur`, `scanlines`, `italic`, `underline`, `symbol`, `custom`, `yres "min max"` (picks the entry for the screen height), `range`. `tall` scales with screen height when the font is used proportionally.
- `CustomFontFiles` loads `.ttf`/`.otf` files. On Linux, users may need to install the fonts system-wide.
- **Translucent colors blend in linear light, not in sRGB as browsers do.** A dark overlay at 40% alpha darkens much more in-game than in a web mockup, and a light one barely shows. To match a mockup, precompute the blended color and use it opaque, or tune the alpha in-game.
- **Icon fonts:** a label centers a glyph by its advance width, not by its ink. Icons whose ink is off-center in the font, or a font with broken vertical metrics, can't line up. A copy of the font made with fontTools fixes it: give each icon the same advance, center its ink horizontally and vertically, and set sane ascent and descent. Load it under a new family name.
- Scheme files need a game restart.

### Borders

There are two kinds of border:

- **Line borders:** `Left`/`Right`/`Top`/`Bottom` blocks of `"1" { "color" "Name" "offset" "0 0" }`, with `inset` and `backgroundtype`. Line `"1"` is at the panel's edge, line `"2"` is next to it, and so on. `offset` trims the line's two ends.
- **Image borders:** `bordertype "scalable_image"`, with `image`, `src_corner_width/height`, `draw_corner_width/height` and `color`.

Line borders don't scale with the resolution:

- A 3-line border at 1440p measured about 3 px thick, not 3 units.
- In 1440p screenshots, each 1-line edge measured about 3 px thick, starting at the panel's edge. It covered content next to it: a grid's bottom edge line hid half of a 2-unit strip in the bottom row of tiles.
- Both measured from user screenshots (2026). The exact rule isn't known, so don't count on a line border's thickness.

For an edge with an exact thickness, use a filled panel instead: an `EditablePanel` with `"paintbackground" "1"`, `"bgcolor_override"`, and a size in units (`"tall" "1"`). Keep it out of the area of the content it borders, so it can't cover it.

`scalable_image` borders scale. The image is cut into nine pieces:

- `src_corner_*` is the corner size in the image's pixels.
- `draw_corner_*` is the corner size on screen, in proportional units, so it scales with the resolution.
- The edges stretch the strips between the corners, and the center stretches the middle.
- `color` tints the image. Use `"255 255 255 255"` to keep the image's own colors.

Uses:

- **A band that scales**, such as a hover strip 2 units thick along the bottom. Draw it in the image's bottom row of pieces, and set the band's thickness with `draw_corner_height`. Give it as `border_armed` on a button.
- **Rounded corners.** TF2 can't clip a panel's children to rounded corners, so lay a panel over the content with a `scalable_image` border:
  - Each corner of the image is the background color outside the arc, plus the edge stroke along it. The middle is transparent.
  - If `src_corner` is half the image, the edge pieces sample where the corners meet, so the stroke continues along the sides.
  - Draw the stroke `src_corner / draw_corner` pixels thick for 1 unit. For example, a 64 px corner drawn at 4 units needs a 16 px stroke.
  - Redraw the image whenever `draw_corner` changes.

**Previewing borders:** [tf2-sourcescheme-preview](https://github.com/itsmmarc/tf2-sourcescheme-preview) is a VS Code extension with a border preview. It reads a HUD's `clientscheme.res` or `sourcescheme.res` and the files they `#base`.

- Open it from the square icon in the editor title bar, from the **Preview · Armed · Selected** links above a border definition, or with **TF2: Open Border Preview**.
- Set **Screen Height** to the user's resolution.
- **Size** takes HUD units, and **Button borders** shows a button's default, armed and selected borders.
- It draws `scalable_image` borders the way the game does, using the HUD's own images. Check them there before asking for an in-game test.
- It still draws border lines 1 px thick, so check line borders in-game.
- Its main preview draws mock server-browser, options and console dialogs from `sourcescheme.res`.
- `#base` works in schemes too, so fonts and colors can be chosen by a logged file. They still only apply after a restart.

## hudlayout.res

`scripts/hudlayout.res` places HUD elements (`HudPlayerHealth`, `HudWeaponAmmo`, `CHudAccountPanel`, ...). Its blocks are matched to elements by name, and its keys override the element's own `.res` values, so it also works as a central place to override nested panels. It's reloaded by `hud_reloadscheme`.

`MainMenuOverride` (the main menu) also takes overrides from hudlayout. Advanced HUDs use this to show and hide menu panels from logged files: a file `#base`d into hudlayout containing `X{MainMenuOverride{SomePanel{visible 1}}}` changes the main menu after `hud_reloadscheme`, without rewriting `mainmenuoverride.res`.

## Strings

- `"labelText" "#Token_Name"` looks the token up in the localization files. A HUD overrides or adds tokens in `resource/chat_english.txt` (UTF-16LE with BOM, no `#` in the token names), shaped `"lang" { "Language" "English" "Tokens" { "mh_reset_text" "All your settings will be lost!" } }`.
- Custom tokens are how a logged file sets text containing spaces: write `labelText #mh_reset_text` (no quotes needed).
- **This includes stock text from other files**, such as `tf/resource/tf_english.txt` and `gameui_english.txt`. Some of these files are in `hl2/resource/` instead of `tf/resource/`. For example, `"GameUI_Haptics_TabTitle" "Falcon"` is in `hl2/resource/gameui_english.txt`.
- `GameUI_*`, `PropertyDialog_*`, `Valve_*` and `TF_*` overrides work. TF2 ignores a HUD's `ServerBrowser_*` and `Console_*` (both user-tested; see [tf2-sourcescheme-preview](https://github.com/itsmmarc/tf2-sourcescheme-preview)). The cause isn't known, and it doesn't depend on the source file: `PropertyDialog_*` and `Console_Submit` are both in `vgui_english`. Test other groups in-game.
- **Keep the stock strings from `hl2/resource/chat_english.txt`.** In the SDK, `hud_basechat.cpp` loads `resource/chat_%language%.txt` without the option to include other copies, so the HUD's file replaces it. Each language has its own file (`chat_german.txt`, ...).
- Restart the game after changing this file. For a full example, see `examples.md`.
- `%variable%` in a label is filled by the game's code (`%playername%`, `%ammo%`). Only names the element's code sets work.

## Images

- `ImagePanel` `"image"` is a path under `materials/vgui/` with no extension, to a `.vmt`. `../` reaches other folders: `"image" "../speedo/h_sol/d_l"`.
- A typical UI image VMT:

```
"UnlitGeneric"
{
    "$basetexture" "vgui/replay/thumbnails/mh/logo"
    "$translucent" "1"
    "$vertexcolor" "1"
    "$vertexalpha" "1"
    "$no_fullbright" "1"
    "$ignorez" "1"
}
```

- Put HUD textures (`.vtf`) under `materials/vgui/replay/thumbnails/` or `materials/vgui/logos/` so they still load on `sv_pure` servers (Valve's official casual servers use `sv_pure`):
  - `sv_pure 1` and `2` load `pure_server_full.txt`, which marks all of `materials\...` as `trusted_source`. Textures there must come from Valve's signed VPKs, so a HUD's own `.vtf` files are refused.
  - The engine adds two exceptions of its own that a server whitelist can't take away: `materials/vgui/replay/thumbnails/...` (replay screenshots) and `materials/vgui/logos/...` (sprays). Both patterns are in the engine binary, in the whitelist's `...` syntax (`bin/engine` strings). The public whitelist files don't list them.
  - Only the `.vtf` has to be in an exempt folder. A `.vmt` anywhere under `materials/` works on casual servers as long as its `$basetexture` points into one (user-tested for both folders). A `.vtf` anywhere else draws as the pink-and-black missing texture.
  - `vgui/logos/` is 11 characters shorter, which helps with path limits, but it's also where sprays go. Keep the HUD's files in their own subfolder (`vgui/logos/mh/`).
  - A HUD folder name in the texture path (`replay/thumbnails/<hud>/...`) keeps it from clashing with another mod.
- `tileImage 1` repeats the image at the texture's own pixel size, so it doesn't scale with the resolution. A texture made for 1440p repeats more often in units at lower resolutions. `scaleImage 1` stretches it to the panel instead.
- `.vtf` textures should be power-of-two sized. Compress with alpha (DXT5) or keep BGRA8888 for crisp UI.
