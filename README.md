# Meagerfinding's ErgoDox Layout

<!-- TOC depthFrom:2 depthTo:6 withLinks:1 updateOnSave:1 orderedList:0 -->

- [Overview](#overview)
- [Credit where credit is due](#credit-where-credit-is-due)
- [Features](#features)
	- [Tap/Hold Macro Keys](#taphold-macro-keys)
	- [TapDance Keys](#tapdance-keys)
- [Base Layer](#base-layer)
- [Symbols Layer](#symbols-layer)
- [Mouse & Media Keys Layer](#mouse-media-keys-layer)
- [Markdown Layer](#markdown-layer)
- [Arrow/Movements Layer](#arrowmovements-layer)
- [Numpad Layer](#numpad-layer)
- [Regenerating Layout Images](#regenerating-layout-images)

<!-- /TOC -->

## Overview

The overall goals of this layout are to:
1. Use the Ergodox thumb clusters to eliminate pinky reach.
2. Place as many useful keys under the home rows as possible.

I first decided to build an ErgoDox as I wanted to use my thumbs for more with the added ergonomic benefits of a split board and ortholinear layout. I knew my hands were hurting from the weird contortions of copying and pasting constantly on my Mac, but I had no idea how strained I really was until I started moving as many modifier keys to the thumb clusters.

## Credit where credit is due

The initial layout used created on the [ErgoDox EZ Configurator](https://ergodox-ez.com/pages/graphical-configurator). I went through 26+ iterations within the configurator prior to beginning my journey with QMK itself. Much of the dual function/layer keys are influenced by and adapted from the EZ Configurator.

Many features in this layout are either directly inspired by or are adaptations of [Algernon's incredible ErgoDox layout](https://github.com/algernon/ergodox-layout). Specifically: TapDance and its usage, and the brilliant idea of using TapDance to pair down the four keys for parens, brackets, and curly braces into just 2 keys.

## Features

### Tap/Hold Macro Keys
* `Paste/Paste Special` key sends Paste on tap and Paste Special when held.
* `Screen UI` (`MD_LINK`) opens the macOS screenshot UI (`Shift + Cmd + 5`) on tap. Holding it for more than 150 ms inserts `[](clipboard URL)` and moves the cursor into the display-text brackets.
* `Screen clip` (`SCRNSHOT_CLIP`) sends `Ctrl + Shift + Cmd + 4` on the Symbols and Markdown layers for a selection screenshot to the clipboard.


### TapDance Keys
* `Copy/Cut` key copies on tap, cut's on two taps.
* Tapping the `[{(`/`)}]` keys once yields `[` or `{` when the shift key is engaged, tapping them twice yields `(`.

## Base Layer

![Base layer keyboard layout](images/base-layer.svg)

The base layer uses QWERTY with F1–F12 across the top. Smaller legends show hold actions; `2 taps` marks tap-dance actions. Hyper means Ctrl + Option + Cmd + Shift, and one-shot modifiers apply to the next key when tapped.

Both bottom-row `MEDIA` keys toggle the mouse/media layer. Holding `J` or the left Ctrl thumb key also activates it temporarily. The other layer holds are shown on F, Delete, Backspace, Enter, and Space.

In the other layer images, muted `▽` keys are transparent: they fall through to the next active lower layer. Dark `Disabled` keys do nothing. These images show each layer's own bindings, not a flattened combination of active layers.

## Symbols Layer

![Symbols layer keyboard layout](images/symbol-layer.svg)

Holding down the `enter` key with your right thumb activates the symbol layer until released.

I've placed my most used symbols under the homerow. Granted, right now I mainly right emails/support ticket responses, so this home row may need to change as I transition to software engineering.

## Mouse & Media Keys Layer

![Mouse and media layer keyboard layout](images/mouse-layer.svg)

Hold `J` or the left Ctrl thumb key, or tap either bottom-row `MEDIA` toggle. Your left hand controls the mouse directions using familiar ESDF-like movement.

The right hand has media controls under the homerow for quick muting/volume control/play.

* `XKCD #1319` Key that ironically partially-automates accessing the link to [XKCD #1319](https://xkcd.com/1319/).

## Markdown Layer

![Markdown layer keyboard layout](images/markdown-layer.svg)

This layer places most common markdown symbols under the right hand. You can reach this layer by holding down `F` or the Delete thumb key on your left hand. `**|**` marks the bold macro, with `|` showing the final cursor position rather than a typed character.

## Arrow/Movements Layer

![Arrows and navigation layer keyboard layout](images/arrows-layer.svg)

Toggled by holding down the space key with the right thumb. This isn't vim like movement, nope, it's `WASD` but over one column. So I guess it's actually `ESDF` on the left hand and `IJKL` on the right hand to better line up with the columns offset/staggered columns on the Dox.

## Numpad Layer

![Numpad layer keyboard layout](images/numpad-layer.svg)

My right hand is pretty comfortable with tenkey number input so this is easily accessible by holding down backspace with the left thumb.

On the left hand, the `D` position copies on one tap and cuts on two taps. The `F` position pastes on tap and sends Paste Special when held. `KP` labels distinguish keypad keycodes from the ordinary number-row and punctuation keys.

## Regenerating Layout Images

The original images were made with [Keyboard Layout Editor](http://www.keyboard-layout-editor.com/#/gists/58a85096e0ad0f343b57ea005121b261), then later linked from an external website. The local renders reuse that layout's stagger, key sizes, rotated thumb clusters, and blue keycap style. Retired layers are omitted.

Run from this repository with [uv](https://docs.astral.sh/uv/) and Python 3.10 or later:

```sh
uv run scripts/render-keymaps.py
uv run scripts/render-keymaps.py --check
```

The script reads all six `LAYOUT_ergodox` definitions directly from `keymap.c` and writes SVG and PNG versions into `images/`. The README uses scalable SVGs; PNGs are available for sharing. No QMK checkout is required. CairoSVG is pinned in the script; its system dependencies include Cairo and fonts (these renders use DejaVu Sans).

Key positions update automatically when the C layout changes. If a custom macro's behavior changes, update its human-readable label in `scripts/render-keymaps.py` too. Unknown keycodes and unexpected layer/key counts stop generation; `--check` detects stale images. PNG byte comparisons require the same Cairo/font environment.
