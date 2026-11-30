# VMTs: #base log, texture swaps and proxy maths

A `.vmt` is a KeyValues file, so `#base` works in it exactly as in `.res` files: the file's own keys win, then bases top to bottom (see `base-log.md`). A HUD can override any game material by placing a VMT at the same path under `materials/`, and can make that material configurable by `#base`ing a logged file.

## The configurable-material pattern

```
// materials/effects/stickytrail_red.vmt (overrides the game's material)
// Linux fallback: uncomment one line if the menu option doesn't work for you
// #base t/red.vmt
#base ../../../cfg/myhud/mh_trail.txt      // logged pointer: empty = default
#base stickytrail_red_def.vmt              // the full default material (a copy of the original)

"UnlitGeneric"
{}
```

- Keep the overriding file to `#base` lines plus an empty shader block. The shader name in that block is the one used, and the base files' root names are ignored.
- The `_def.vmt` holds every key the material needs. Variant files only hold what changes:

```
// materials/effects/t/red.vmt
"UnlitGeneric" { "$color" "{ 255 0 0 }" }
```

```
alias mh_trail_clear "sixense_clear_bindings; sixense_write_bindings myhud/mh_trail.txt"
alias mh_trail_log   "con_logfile cfg/myhud/mh_trail.txt"
alias mh_trail_red   "mh_trail_clear; mh_trail_log; echo #base; echo ../../custom/myhud/materials/effects/t/red.vmt; mh_unlog"
alias mh_trail_default "mh_trail_clear"
```

- Swap a **texture** the same way: the variant sets `$basetexture`.
- Set a **scalar variable** inline, without a variant file: `echo x{; echo $enableRainbow; echo 1; echo }` writes a block whose `$enableRainbow` beats the default.
- Set a **vector variable** (`"[1 0 0]"`, `"{255 0 0}"`) through a variant file and a pointer, since a logged value can't contain spaces.

### Path depth in VMTs

VMT `#base` paths don't count the same way as `.res` paths. Working VMTs in a tested HUD (jumphud) use `../` × (folders between `materials/` and the file + 2) to reach `tf/`:

| VMT                                           | To reach `tf/cfg/myhud/x.txt`    |
| --------------------------------------------- | -------------------------------- |
| `materials/effects/x.vmt`                     | `../../../cfg/myhud/x.txt`       |
| `materials/speedo/colors/x.vmt`               | `../../../../cfg/myhud/x.txt`    |
| `materials/models/weapons/w_stickybomb/x.vmt` | `../../../../../cfg/myhud/x.txt` |

In that HUD, speedo `main.vmt` files, which are themselves `#base`d by another VMT, use one more `../` for some paths and still work. **When adding a VMT, copy the depth from a working VMT at the same depth in the HUD, then confirm in-game.** If a VMT option doesn't apply, try one `../` more or fewer before suspecting anything else.

Paths in VMT chains grow with nesting just like `.res` chains. Keep names short and keep proxy logic in a shallow folder (for example `materials/speedo/`) rather than deep beside the textures.

### Applying material changes

- `mat_reloadmaterial <path under materials/ without .vmt>` reloads one material, and `mat_reloadallmaterials` reloads all of them. **Both need `sv_cheats 1`.**
  - On the main menu there's no server, so the button can turn cheats on first: `"command" "engine sv_cheats 1; exec mh_reloadmats"`.
  - In-game they only work on servers with `sv_cheats 1` (jump servers usually are). Elsewhere, options that need a full material reload apply on the next game launch, so tell the user that.
  - Keep a script listing every configurable material (`cfg/mh_reloadmats.cfg`, one `mat_reloadmaterial` per line) and run it after any material option.
- `hud_reloadscheme` restarts a material's proxies, so a changed starting value of a variable declared at the top of the VMT (`"$width" "33"`) applies after it (tested in-game). Values set by a `#base`d logged file should apply the same way (a font-width file, for example), which lets a menu change proxy settings without `sv_cheats`; confirm it in-game. Other edits inside a VMT, such as `$basetexture` or the proxy blocks, may still need `mat_reloadmaterial` or a restart; test them.
- World and model materials:
     - A map that packs its own copy of a texture overrides the HUD's version (check with `mat_texture_list 1`). After such a map, the HUD's material may need reloading again.
     - Overridden tool textures (`tools/toolstrigger`, `toolsblack`) can break map compiles in Hammer for the user. Document this.
     - Some world/model material options fail on Linux, cause unknown. Ship the commented-out `#base` lines shown above so Linux users can pick an option by hand.

## Material proxies

Proxies run code each frame the material is drawn and write the results into material variables. A HUD can use them to do arithmetic with player data and drive textures from it, such as speedometers.

```
"UnlitGeneric"
{
    "$basetexture" "vgui/replay/thumbnails/mh/digits"
    "$translucent" "1"
    "$v"     "0"          // declare every variable you use
    "$10"   "10"         // srcVar* can't take literals, so constants are variables
    "$translate" "[0 0]"
    "Proxies"
    {
        "PlayerSpeed" { "scale" "1"  "resultVar" "$v" }
        "Divide"      { "srcVar1" "$v" "srcVar2" "$10" "resultVar" "$tmp" }
        "TextureTransform" { "translateVar" "$translate" "resultVar" "$basetexturetransform" }
    }
}
```

- Proxies run top to bottom, every frame the material renders. Variables keep their values between frames, so you can store previous values (`$prev_x`) and timers.
- **Literals work in some keys and not others** (`game/client/functionproxy.cpp`, `mathproxy.cpp`):
  - `srcVar1`, `srcVar2`, `resultVar`, `lessEqualVar`, `greaterVar` and the `TextureTransform`/`MatrixRotate` `*Var` keys are always looked up as variable names (`FindVar`). A literal like `"srcVar2" "10"` looks for a variable called `10`, finds none, and `Init` fails. **The whole proxy is then skipped** (at most a console warning), so its `resultVar` never changes. That's the "sometimes it doesn't work" case.
  - Keys read through `CFloatInput` accept either a number or a variable: `Clamp` `min`/`max`, `WrapMinMax`/`UniformNoise`/`Exponential` `minVal`/`maxVal`, `Exponential` `scale`/`offset`, `Sine` `sineMin`/`sineMax`/`sinePeriod`/`timeOffset`, `LinearRamp` `rate`/`initialValue`, `MatrixRotate` `angle`. If the text parses as a number (`sscanf %f`), it's used as a constant.
  - `scale` on `PlayerSpeed`/`PlayerPosition` and similar is a plain number.
  - For the variable-only keys, declare constants (`"$0" "0"`, `"$1" "1"`, `"$10" "10"`) in a shared constants file and `#base` it.
- Index vector components with `$pos[0]`.
- Each loaded VMT runs its own copy of the proxies with its own variables. To draw variations of the same logic (each digit position, left and right copies), give each one a small VMT that sets a flag and `#base`s the shared logic file. The logic reads the flag to change what it does:

  ```
  // materials/speedo/h/d_l.vmt: the left digit
  "#base" "main.vmt"          // shared variables, proxies and the $isLeft-driven branches
  "UnlitGeneric" { "$isLeft" "1" }
  ```

  `main.vmt` declares `"$isLeft" "0"` and uses it in its maths (for example multiplying the left-digit result by `$isLeft`). `d_l.vmt` beats that default because a file's own keys outrank its bases.

### Proxy reference (from `game/client/mathproxy.cpp`, `proxyplayer.cpp`, `matrixproxy.cpp`)

| Proxy                                            | Keys                                                                                                | Result                                                                                                      |
| ------------------------------------------------ | --------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| `Add`, `Subtract`, `Multiply`, `Divide`          | `srcVar1`, `srcVar2`, `resultVar`                                                                   | arithmetic                                                                                                  |
| `Equals`                                         | `srcVar1`, `resultVar`                                                                              | copy                                                                                                        |
| `Abs`, `Frac`, `Int`                             | `srcVar1`, `resultVar`                                                                              | abs, fractional part, truncation                                                                            |
| `Clamp`                                          | `srcVar1`, `min`, `max`, `resultVar`                                                                | clamp (min/max may be variables)                                                                            |
| `LessOrEqual`                                    | `srcVar1`, `srcVar2`, `lessEqualVar`, `greaterVar`, `resultVar`                                     | if src1 ≤ src2 then lessEqualVar else greaterVar: the only branch                                           |
| `SelectFirstIfNonZero`                           | `srcVar1`, `srcVar2`, `resultVar`                                                                   | src1 if non-zero else src2                                                                                  |
| `WrapMinMax`                                     | `srcVar1`, `minVal`, `maxVal`, `resultVar`                                                          | wrap into a range (use for modulo)                                                                          |
| `Exponential`                                    | `srcVar1`, `minVal`, `maxVal`, `scale`, `offset`, `resultVar`                                       | `scale * exp(src + offset)`, clamped                                                                        |
| `Sine`                                           | `sineMin`, `sineMax`, `sinePeriod`, `timeOffset`, `resultVar`                                       | oscillation over time                                                                                       |
| `LinearRamp`                                     | `rate`, `initialValue`, `resultVar`                                                                 | grows with time                                                                                             |
| `UniformNoise`                                   | `minVal`, `maxVal`, `resultVar`                                                                     | random each frame                                                                                           |
| `GaussianNoise`                                  | `mean`, `halfwidth`, `minVal`, `maxVal`, `resultVar`                                                | random each frame                                                                                           |
| `CurrentTime`                                    | `resultVar`                                                                                         | seconds since the map started                                                                               |
| `PlayerSpeed`                                    | `scale`, `resultVar`                                                                                | local player's speed (u/s)                                                                                  |
| `PlayerPosition`                                 | `scale`, `resultVar`                                                                                | local player's position (vector)                                                                            |
| `PlayerView`, `PlayerProximity`                  | `scale`, `resultVar`                                                                                | how much the player faces / how far the player is from the entity drawing the material: models only, not UI |
| `EntitySpeed`, `EntityRandom`, `PlayerTeamMatch` | `resultVar`                                                                                         | entity-bound; models only                                                                                   |
| `TextureTransform`                               | `centerVar`, `scaleVar`, `rotateVar`, `translateVar`, `resultVar` (usually `$basetexturetransform`) | moves the texture                                                                                           |
| `MatrixRotate`                                   | `axisVar`, `angle`, `resultVar`                                                                     | rotation matrix                                                                                             |
| `TextureScroll`                                  | `textureScrollVar`, `textureScrollRate`, `textureScrollAngle`                                       | scroll over time                                                                                            |
| `AnimatedTexture`                                | `animatedTextureVar`, `animatedTextureFrameNumVar`, `animatedTextureFrameRate`                      | play `.vtf` frames                                                                                          |
| `ToggleTexture`                                  | `toggleTextureVar`, `toggleTextureFrameNumVar`, `toggleShouldWrap`                                  | set the frame from a variable                                                                               |

### Techniques

- **if/else:** compute a 0/1 flag with `LessOrEqual` (`lessEqualVar "$1"`, `greaterVar "$0"`), then `Multiply` values by the flag and `Add` them up.
- **Throttle updates:** proxies run every rendered frame, so a value that's recomputed each frame flickers. Pick a fixed update rate instead: `$framerate` is a constant the HUD author declares (for example `"$framerate" "24"` in a `const/framerate.vmt` that the logic `#base`s), not the game's FPS. Each frame:
  1. `Divide` `$1` by `$framerate` → `$interval` (seconds between updates).
  2. `CurrentTime` → `$time`. `Subtract` `$oldtime` → `$elapsed`.
  3. `LessOrEqual` `$interval` vs `$elapsed` → a 0/1 `$update` flag.
  4. Only when `$update` is 1, copy the new value into the shown value and set `$oldtime` to `$time` (multiply by the flag, or `SelectFirstIfNonZero`).
  5. Reset `$oldtime` to 0 when it's greater than `$time` (a new map restarts `CurrentTime`).

  Making `$framerate` its own `#base`d file lets a menu option change the update rate with a logged pointer.
- **Speed from position:** differentiate `PlayerPosition` over the `CurrentTime` delta, using `$pos[0]`, `$pos[1]`, `$pos[2]`. Horizontal speed is `sqrt(dx² + dy²) / dt`. Approximate the square root iteratively or use `Exponential` with a log identity.
- **Digits:** put the glyphs 0–9 side by side in one strip texture. For each digit, take `Int(value / 10^n)`, then `WrapMinMax` 0–10, then multiply by the glyph width ÷ the texture width, and feed that to `TextureTransform`'s `translateVar`. A "blank" glyph position hides leading zeros. One material per digit position.
- **Colors by range:** compute flags for each range and blend `$color` from `$colorMain`/`$colorGood`/... variables. Ranges and colors can be separate `#base`d files, so the menu can log each one independently.
- **Precision:** `CurrentTime` keeps growing while a map runs, and float precision drops as it grows. Proxy timers get noisier on long-running maps, which shows up as flicker in proxy-driven displays.

### Showing proxy materials in the HUD

- Display them with an `ImagePanel` (`"image" "../speedo/h_sol/d_l"`, relative to `materials/vgui/`) in a HUD element or in hudlayout.
- Proxy materials only start working once loaded. Preload them from the main menu with offscreen image panels so the first frame in-game is right:

```
"MH_Preload"
{
    "ControlName" "EditablePanel" "wide" "0" "tall" "0" "visible" "1"
    "p1" { "ControlName" "ImagePanel" "xpos" "9999" "visible" "1" "image" "../speedo/h_sol/d_l" }
}
```

- `$ignorez 1`, `$translucent 1`, `$vertexcolor 1` and `$no_fullbright 1` are the usual flags for UI materials.
