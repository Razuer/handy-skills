# Motion, gestures and haptics

Values are for Compose: `spring(damping, stiffness)`. With a mass of 1 the same spring in SwiftUI is
`.spring(response: 2π / √stiffness, dampingFraction: damping)`, so stiffness 420 is a response of 0.31 s and 700 is
0.24 s. Keep them as named values in one shared file.

## Springs that worked

| What moves | Spring | Why |
| --- | --- | --- |
| Panel unfolding from what was touched | `0.74, 420` | Lands with a small swing |
| The same panel folding back | `1, 620` | Leaving is quicker and never swings |
| Room opening below a row | `0.82, 420`, closing `1, 620` | The rows below move with it |
| Card growing into its page and back | `1, 420` | With a swing it would be smaller than its content for a moment and cut it |
| View that follows fingers | `1, 1800` | Close to the finger, without its jitter |
| View torn off by a pinch | `0.78, 300` | The one place for a visible bounce |
| View let go too early | `0.5, 420` | Swings back like something magnetic |
| Something pressed, to 97 % | `0.55, 900` | Gives way under the finger |
| Mark or icon that changes | `0.5, 500`, from 30 % size | Small things may swing a lot |
| Chevron that turns | `0.7, 500` | |
| Page following the keyboard | `1, 700` | |

Text and content that scales never swings past its size: it is hard to read. A fade is quicker than the move it goes
with, and leaving is quicker than coming.

## Page turns

- One page deeper: the new one slides in by a fifth of the width with a fade, the old one out by as much, in 320 ms with
  `FastOutSlowIn`. Back is the mirror image. A whole width is slow and heavy.
- Main tabs are a pager: a whole width that follows the finger, and a tap on a tab moves the same way. Smaller tabs
  inside a page slide by a sixth with a fade, toward the side of the tab.
- Something else in the same place: fade in 200 ms, out 120 ms.
- A card that opens a page becomes that page (shared element). Going back leads to the very card it came from, by a
  stable id: two cards with one key fly to one place.
- Items in a list follow each other by 30 to 50 ms, for the first eight at most.

## Why a transition looked wrong

| What was seen | Cause and fix |
| --- | --- |
| Old text appears above and slides down | A container animates its size while its content changes, and content that does not fit yet is centered. Turn off the size animation of page turns, and clip |
| Title bar vanishes, then comes back | The bar was hidden until the panel was fully gone. Keep the origin drawn below, and let the panel take over within half a pixel of it |
| Jump at the very end | The spring stops within 1 % of a long way. Use a visibility threshold of 0.0005 for a value from 0 to 1 |
| Panel stops, then moves up again | Keyboard and panel move one after the other. Compute the end with the keyboard's height first and use one spring |
| Blank or cut cards on the way back | New data and the page turn changed the list together. Hold news back until pages stand still, then animate it |
| Rows run around after coming back | A list that was away finishes its old moves. Keep only its scroll position |
| A row vanishes only after its box has shrunk | It was left out of the animation. Fade and shrink it along |
| A header jumps between tabs | One tab has a line that another lacks. Reserve its place, or animate it like the rest |
| A glow is cut off | A layer clips to its bounds. Modulate the alpha instead of using an offscreen layer |
| Content arrives empty, then pops in | The page asked for data after opening. Ask when the finger goes down or before |

An animation that something interrupts starts from where it is, with the speed it has. Never snap to the start first.

## Gestures

- **Direction.** Decide between scrolling and swiping sideways early, but let a free canvas pan in every direction in one
  drag. A page swipe needs more way and a clear direction, or slow drags turn pages.
- **Nesting.** What scrolls sideways inside a page takes the drag from the page.
- **Magnets.** Between two places the view gives a little (about 40 % of the pull), then lets go halfway with a haptic. A
  change that the person did not mean is worse than one more centimeter.
- **Pulling.** Something that unfolds on a tap can also be pulled out. The point where letting go would open it is felt.
  The release speed counts, and pulling past the end follows at a fifth.
- **Under the finger.** What a thumb covers needs a copy above it: a magnifier for picking text, a large picture of a
  small joystick. Keep it close. Too far away is as bad as covered.
- **Edges.** Holding a drag at the edge scrolls on, faster the longer it stays.
- **Touch and mouse.** Tap to click, hold and then move to drag, two fingers to zoom. Always send the release of a button.
- **Targets.** 48 dp on Android and 44 pt on iOS, even if the picture is smaller. Buttons that throw something away are
  not beside the ones used blindly.

## Haptics

Name them by meaning (`Open`, `Close`, `Step`, `Notch`, `Catch`, `Snap`, `Hold`, `On`, `Off`, `Done`, `Refuse`, `End`) and
let the platform decide how each is made. **Menus and navigation are felt too.** An app whose menu is silent feels
broken to this user. Every touch that changes what is on the screen has an effect:

| Touch | Feel |
| --- | --- |
| Menu, panel, card or page opens, also from a plain button or a list row | `Open` |
| It closes, also with Back or by swiping | `Close` |
| Tab, filter, menu choice, picker or radio button | `Step` |
| Switch, checkbox | `On`, `Off` |
| Key of an on-screen keyboard, or a suggestion that fills a field | `Key` |
| Stepper, slider or drag passes a value | `Notch` |
| Drag passes the point where letting go does something | `Catch` |
| Long press takes hold | `Hold` |
| Saved, sent, copied, unlocked | `Done` |
| Failed or not possible | `Refuse` |
| Deleted, stopped, signed out | `End` |

Silent: scrolling, typing on the phone's own keyboard, tapping what is already chosen, a disabled button, and what
the app does by itself.

- **Put them in the shared parts**: the page switch, the menu, the tab bar, the switch, the unfolding panel. Then no screen
  can forget one. Compose, SwiftUI, React Native and Flutter buttons have none by themselves.

- One gesture, one effect, at the moment it takes effect: when the point is passed, not when the finger leaves.
- The more often, the lighter. A step in a drag is barely there. Ending something for good is the strongest.
- If opening something was caused by another gesture within about 120 ms, only the cause is felt.
- Done rises (weak, then strong). Refused is two equal beats. A snap is a click and a faint echo, like the spring.
- **Android:** many phones play the same tick for most system constants. Use `VibrationEffect` primitives where
  `areAllPrimitivesSupported`, else short waveforms with amplitudes, else the constants. Beats of 10 to 20 ms are
  crisp, long ones buzz. Send them with `USAGE_TOUCH`, so the person's own setting decides.
- **iOS:** `UISelectionFeedbackGenerator` for steps, `UIImpactFeedbackGenerator` by weight, and
  `UINotificationFeedbackGenerator` for done and refused. Core Haptics only for something special.
- **Android needs `android.permission.VIBRATE`** in the manifest for the `Vibrator`. `performHapticFeedback` works without it.
- **Check every control before you report.** `scripts/phone feel tap Settings` prints what the app vibrated for that touch,
  or that nothing was felt. Go through each menu item, tab, switch, Back and gesture. It works on an emulator.
- Only a real phone tells how it feels. Ask the user which ones feel weak or too much, and tune from there.

## Motion that goes on

A spinner or glow runs in steps of 45 to 90 ms, not on every frame. All of them step at the same moments, so ten cost as
much as one. Give a glow rests. They stop with the screen, and stand still when animations are off
(`ANIMATOR_DURATION_SCALE` of 0, Reduce Motion on iOS). Then moves become short fades, and nothing loses its meaning.
