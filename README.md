# tf2-hud-skill

A Claude skill for editing Team Fortress 2 HUDs, from `.res` basics to advanced `#base` log techniques (logged state files cleared with `sixense`, custom checkboxes, dropdowns, popovers and multi-page menus, VMT texture/variable swaps, material proxy maths, screenspace shaders).

## Install

- **claude.ai:** zip the `tf2-hud-editing/` folder and upload it under Settings > Capabilities > Skills.
- **Claude Code:** copy `tf2-hud-editing/` into `~/.claude/skills/` (or a project's `.claude/skills/`).

## Layout

```
tf2-hud-editing/
  SKILL.md                       entry point: rules, reload table, which reference to read
  references/
    hud-basics.md                folders, KeyValues, positioning, schemes, hudlayout, strings, images
    elements.md                  ControlName catalogue
    properties.md                keys per control (lookup table)
    base-log.md                  #base merge rules, paths, con_logfile + sixense technique
    custom-controls.md           templates: pages, popovers, checkboxes, radios, stepped sliders, dropdowns, first run
    vmt.md                       VMT #base, texture/variable swaps, proxy reference and techniques
    speedos.md                   Speedo speed maths, digit textures and layouts, colors
    animations-and-scripts.md    hudanimations, input display, kb_act.lst, startup, shaders, mirror world
    recipes.md                   end-to-end tasks and debugging checklists
    examples.md                  links to working examples in tf2-hud-element-reference
    live-preview.md              optional: reload, screenshot and crop the running game over RCON
  scripts/
    hud_preview.py               the live-preview helper (Python 3.8+, Pillow)
```

Sources: Source SDK 2013 (`ValveSoftware/source-sdk-2013`), jumphud, [tf2-hud-element-reference](https://github.com/itsmmarc/tf2-hud-element-reference), and in-game testing.
