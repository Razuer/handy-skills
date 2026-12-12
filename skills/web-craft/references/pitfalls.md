# Browser traps that cost time

Each of these produced a visible bug that looked like something else.

## Layering and blending

- **`mix-blend-mode` on a child of a positioned element with a `z-index` blends with nothing.**
  That parent is a stacking context, so the child blends only with its transparent backdrop and
  draws as a plain rectangle. Put the blend mode on the element that is the stacking context.
- **`color-dodge` with a channel near 255 lights up black.** Any blend colour with a full channel
  pushes every pixel's channel to full. Use opaque, muted colours starting from black (which
  dodges nothing). It also amplifies faint backgrounds (a soft bloom becomes a visible box): fade
  the effect out at its edges with a mask.
- **Glows and shadows draw boxes.** A blurred or gradient overlay over a dark page shows its
  rectangle where content has rounded corners. Blur the overlay itself and mask its edges, or
  clip with `clip-path` so the picture is its own shape.
- **Specificity beats intent.** `.x .bar { position: relative }` outranks `.bar-copy { position:
  absolute }`; the "overlay" then sits in the flow and pushes the page down by its height. The
  shift audit catches this; raise the overlay's specificity.
- **A frame's filled gradient shows through transparent children.** A "1px ring" made as a filled
  gradient behind opaque children turns into a solid slab when a child goes transparent (for
  example, a copy of a title bar picking up a frameless state). Keep such copies' backgrounds
  explicit.

## Measuring

- **`getBoundingClientRect` includes transforms.** Measure an element mid-animation and you get
  its scaled, rotated box. Use `offsetWidth`/`offsetHeight` for layout size; the centre of a
  centre-origin transform is still valid.
- **Prerendered pages** run detection (OS, architecture, `matchMedia`) in `onMounted` only, and
  keep a sensible default for the first paint.
- **Reactive proxies are not the raw objects.** `list.indexOf(proxyItem)` returns -1 in Vue; use
  `findIndex` by id.
- **CDP screenshot `clip` is in page coordinates**: add `scrollY` to a viewport rect, or the shot
  comes back blank.

## Animation

- **Web Animations override CSS animations on the same property**, and removing an inline
  `animation: none` restarts the CSS animation. Don't fight a CSS entrance animation from script;
  remove it.
- **A negative WAAPI `delay` starts every element at once.** To stagger, use real timeouts and
  set `currentTime` to skip ahead.
- **Two pending typewriter timers interleave.** Give each line a token; a newer line cancels any
  older one still waiting or typing.
- **A bright overlay that fades on a 0.2 s transition flashes** when its element reappears. Reset
  it while the element is out of sight.
- **An opacity dip inside a looping glitch reads as a seam.** Keep glitches to transforms and
  colour splits.

## Processes

- **Headless browsers inherit the system wrapper's flags** (Wayland, extensions), so they look like
  the user's own browser in `ps`. Kill them by their `--user-data-dir`, never by a broad name
  pattern, and never `pkill chromium`.
- `pkill -f`/`pgrep -f` with a plain pattern matches its own shell; bracket one character
  (`"prof[1]"`).
- **A fixed header in the middle of a screenshot is the capture, not the page.** CDP's
  `captureBeyondViewport` lays the page out again in a stretched viewport, so fixed and sticky
  elements land wherever that viewport begins. `cdp.mjs` only uses it when the clip does not fit
  on screen; for an element taller than the screen, expect it and check with a viewport shot.
