# Dota 2 Game Filters

Launch `~/.local/bin/dota-colors` or choose **Кольори Dota 2** in the launcher.
Close an older instance before launching the updated application.

Independent screen-space shader effects inspired by Freestyle workflows. These
are not NVIDIA's implementations; identical slider numbers will not reproduce
an NVIDIA preset exactly. RTX HDR, RTX Dynamic Vibrance and depth-based effects
are unavailable through this compositor plugin. HDR Toning is an SDR approximation.

Choose one of three styles, add effects, and adjust sliders or numeric values.
Effects are applied from top to bottom; arrows change their order. Each card has
an enable switch, reset and remove. The global switch bypasses all processing
without losing settings. An empty style displays the original image.

Available: Color, Brightness/Contrast, Details, Sharpen, Black & White, Sepia,
Vignette, Film Grain, Night Mode, Letterbox, Duotone, Posterize, Halftone,
Special FX (inversion, hue rotation, pixelation), and approximate color-vision
correction. Film grain is static. Color-vision correction is a visual adjustment,
not a calibrated accessibility aid. Details and Sharpen sample neighbouring
pixels; combining them can cost more GPU time than colour-only effects.

Changes save automatically to `~/.config/hypr/dota-filters.json` and generate
`~/.config/hypr/shaders/dota-warm.frag`. The existing HyprWindowShade rule keeps
the processing limited to Dota 2, including fullscreen. The app explicitly
reloads the shader after each edit, so rapid slider changes take effect too; the
shader persists after the control window closes.

The previous app, settings and shader are backed up in this directory as
`dota-colors-v1.py`, `settings-v1.json`, and `before-freestyle.frag`. Initial
migration approximates the old controls; the old shader is retained until the
first edit in the new interface.
