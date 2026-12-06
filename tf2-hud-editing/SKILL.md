---
name: tf2-hud-editing
description: Edit or build Team Fortress 2 HUDs, from basic .res layout and scheme edits to advanced tricks such as \#base log state, in-game customization menus, VMT proxy maths and screenspace shaders.
---

# TF2 HUD editing

A TF2 HUD is a folder in `tf/custom/<hud>/` that overrides the game's `resource/`, `scripts/`, `materials/` and `cfg/` files. Everything is KeyValues text (`.res`, `.txt`, `.vmt`) plus console scripts (`.cfg`, `.txt` - txt scripts need to include the file extension with the file name when executing, eg `exec config.txt`). There's no build step. The game reads the files, and some changes need a reload command or a restart (see "Reloading" below).

## Before you edit

1. Find the HUD root: the folder with `info.vdf`. Paths below are relative to it unless they start with `tf/`.
2. Find the HUD's **command prefix**. Every alias, logged file and localization token the HUD adds should start with one short, consistent string (for example `mh_`) so it never clashes with game commands or another mod. Reuse the existing prefix. For a new HUD, pick one and keep it.
   **Alias names have a 32-character limit.** A longer name is rejected with `Alias name is too long` and the alias isn't created. The SDK's copy of the check (`tier1/commandbuffer.cpp`, `MAX_ALIAS_NAME 32`) rejects 32 or more, so keep names to 31 characters, prefix included.
3. Read the file you're about to change _and the files it `#base`s_. A key may be set somewhere else in the chain.
4. Check which mechanism a feature uses before you add to it. A setting can live in a static `.res`, a `#base`d file in `tf/cfg/<hud>/`, `scripts/hudlayout.res`, an animation, or a VMT.

## Which reference to read

| Task                                                                                           | Read                                                   |
| ---------------------------------------------------------------------------------------------- | ------------------------------------------------------ |
| Folder layout, file types, schemes, hudlayout, sizes and positions, fonts, colors, strings     | `references/hud-basics.md`                             |
| Which `ControlName` to use and what it's for                                                   | `references/elements.md`                               |
| Which keys a control accepts                                                                   | `references/properties.md`                             |
| `#base` rules, writing files from the console with `con_logfile`, clearing them with `sixense` | `references/base-log.md`                               |
| Checkboxes, radio groups, stepped sliders, dropdowns, popovers, confirm dialogs, multi-page menus, saved state  | `references/custom-controls.md` (copy-paste templates) |
| Swapping VMT textures and variables, material proxy maths                                      | `references/vmt.md`                                    |
| Where custom textures go, `sv_pure`                                                            | `references/hud-basics.md` ("Images")                  |
| Speedos: speed maths, digit textures and layouts (0-9, 0-99, 0-3500), colors by range          | `references/speedos.md`                                |
| `hudanimations`, input display, `kb_act.lst`, startup scripts, shaders, mirror world           | `references/animations-and-scripts.md`                 |
| Adding a whole option or an options window tab, moving textures, debugging a `#base` that won't apply | `references/recipes.md`                                |
| Full working examples of controls, menus, saved state and an options window tab | `references/examples.md` (links to an example HUD) |
| Checking your edits in the running game yourself (optional live preview: reload, screenshot, crop, diff) | `references/live-preview.md` |

Load only the reference you need. `properties.md` is a lookup table, so search it for the control or key instead of reading all of it.

## Rules that apply everywhere

- **`#base` priority:** the file's own keys come first, then each `#base` line from top to bottom. The first value found wins. So a file with options is a _wrapper_ holding only `#base` lines: logged files first, the real `_base.res` content last.
- A missing or empty `#base` file is skipped silently, so design every option so that _an empty file means the default_.
- **`#base` paths are relative to the folder of the file that holds the `#base` line.** Count `../` up to `tf/` (for example `resource/ui/x.res` → `../../../../cfg/<hud>/x.txt`). VMTs differ; see `vmt.md`. Keep folder and file names short: nested `#base` paths get joined together, and long ones break silently.
- **Root names in a `#base`d file are ignored.** Only the keys inside the root block merge.
- **Console limits when writing files:** quotes can't nest inside an alias, so values can't contain spaces. `;` ends a command and `//` starts a comment. `echo` may write words out of order, so echo one word per `echo` when writing to a file. **Each brace is its own word, even without spaces:** write `echo X; echo {; echo Panel; echo {`, not `echo X{Panel{`. Only closing braces can share an `echo` (`echo }}`). Each `echo` is also its own line. `#base` files don't mind, but `exec` runs each line as a separate command, so **a file that will be `exec`d can only contain one-word commands** (log the name of an alias; see `base-log.md`). Use named scheme colors and localization tokens (`#mh_some_text` in `resource/chat_english.txt`) wherever you'd otherwise need a space.
- **`sixense_clear_bindings; sixense_write_bindings <path>` empties a file, but only under `tf/cfg/`.** All logged state files go in `tf/cfg/<hud>/`.
- **Save textures as DXT5 if they have alpha, or DXT1 if they don't**, unless the user asks for another format. See `hud-basics.md`, "Images".
- **Put custom textures (`.vtf`) in the HUD's own subfolder** of `materials/vgui/replay/thumbnails/` or `materials/vgui/logos/` (for example `vgui/logos/mh/`). Other mods can use these folders too, and sprays go in `logos/`. If the user asks to move textures straight into one of them, suggest a subfolder before moving anything. Don't reorganise an existing HUD's textures unless asked. See `hud-basics.md`, "Images".
- Positions and sizes are in a 480-tall proportional space, scaled by screen height and truncated. Panels are positioned against their parent, or against the screen unless `proportionaltoparent` is set.
- Prefer the Source SDK 2013 code (`ValveSoftware/source-sdk-2013`, `src/vgui2/vgui_controls/`, `src/game/client/`) over forum lore when you're unsure what a key does. Say so when the game's behaviour is uncertain, and ask the user to test it in-game.

## Reloading

| Change                                                                            | Apply with                                                                                                   |
| --------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| Most `.res`, `hudlayout.res`, animations, `#base`d state files                    | `hud_reloadscheme`                                                                                           |
| Menus that don't fully refresh (main menu, dialogs)                               | `hud_reloadscheme; toggle mat_aaquality` (a full reload, as if the resolution changed)                       |
| A button on the in-game pause menu that changes the menu itself                   | `gameui_preventescape; hud_reloadscheme; wait 10; gameui_allowescape`, so the pause menu stays open (see below) |
| A VMT                                                                             | `mat_reloadmaterial <path under materials/, no extension>` (needs `sv_cheats 1`; see `vmt.md`). `hud_reloadscheme` restarts proxies, so changed variable starting values apply. |
| A changed `.vtf` that's already loaded                                            | Restart the game, or `mat_reloadmaterial` on its VMT (needs `sv_cheats 1`). `hud_reloadscheme` keeps the loaded texture (tested in-game). |
| A plain `CExButton`'s `border_default`                                            | `hud_reloadscheme; toggle mat_aaquality`. `hud_reloadscheme` alone doesn't reapply it, though an image button's `image_default` does update (tested in-game). |
| `clientscheme.res`, `sourcescheme.res`, `chatscheme.res` (fonts, colors, borders) | Restart the game                                                                                             |
| Options pages (`resource/optionssub*.res`) and their `#base`d files, `chat_english.txt` | Restart the game |
| `info.vdf`, new files in a HUD that was already loaded, `valve.rc`                | Restart the game                                                                                             |

**What the two reloads do** (`game/client/clientmode_shared.cpp`, `game_controls/baseviewport.cpp`, `tf/vgui/tf_viewport.cpp`):

- `hud_reloadscheme` clears the KeyValues and `.res` caches, then rereads `scripts/hudlayout.res`, the animation manifest and `mod_textures.txt`, and makes existing panels reapply most of their settings (not all: a plain `CExButton`'s changed `border_default` and an already-loaded texture stay as they were). It doesn't recreate panels, so panels that read their `.res` only when they're created (much of the main menu, team and class menus) can keep old values.
- `mat_aaquality` is the MSAA quality level (`m_nAAQuality` in the material system config, passed to the video device). Changing it resets the video mode, which vgui handles like a resolution change: `CBaseViewport::OnScreenSizeChanged` runs the same reload *and* deletes and recreates the viewport panels, including `MainMenuOverride`, the team and class menus, the map info and round info panels. That's why `toggle mat_aaquality` refreshes menus that `hud_reloadscheme` can't. The screen flickers while the device resets.
- `toggle mat_aaquality` really changes the user's setting (it flips between 0 and 1). The quality level only matters with MSAA on, so the change is usually invisible, but mention it in the HUD's notes.

**Keeping the pause menu open.** A plain `hud_reloadscheme` from a pause menu button can close the menu. Wrap the reload so Esc can't close it while it runs, then allow Esc again a few frames later:

```
alias mh_reload_keepmenu "gameui_preventescape; hud_reloadscheme; wait 10; gameui_allowescape"
```

Use it in the button's command: `"command" "engine mh_pick_slot_3; mh_reload_keepmenu"`. Save slot buttons and a popover dropdown built on it worked in-game (user-tested): opening it, picking an option and closing it all left the pause menu open. Servers can turn off `wait` (`sv_allow_wait_command 0`), which would run `gameui_allowescape` straight away. Whether the menu then closes hasn't been tested.
## Previewing your edits (optional)

`scripts/hud_preview.py` reloads the HUD in the running game over RCON, captures a cropped screenshot and saves a PNG you can open, so you can check your work without asking the user for screenshots. It only works if the user has set it up. At the start of visual work, run `python <skill dir>/scripts/hud_preview.py --check` once:

- `connected`: after each round of edits, preview with the right reload and compare the result with what you meant to build. Read `references/live-preview.md` before the first preview.
- Anything else: carry on without it, as before. Don't push the user to set it up. Mention it once, if they ask how to share previews or say they're tired of sending screenshots.

## Writing style for HUD files

- Keep the HUD's existing indentation and key casing. KeyValues keys are case-insensitive, but consistency makes `grep` work.
- Comment non-obvious values (`// pinned to X because ...`).
- Give every panel a unique `fieldName` among its siblings. A `#base` or hudlayout override finds panels by that name and by nesting.
- Don't edit the game's own files. Override them by copying them into the HUD at the same path.
