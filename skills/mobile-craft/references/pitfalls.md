# Traps that cost hours

Behavior of keyboards, vendors and libraries changes. Check it on the current version before you rely on it.

## Keyboard

- **The page moves twice** when the keyboard leaves and something else comes (a picker, another field, a panel). Hold its
  room while it is away for a moment, and let go once it is back or does not come within a second.
- **A field that turns read-only while sending closes the keyboard** and opens it again. Empty it and keep it writable. A
  failed message comes back in front of what was written since.
- **Closing a panel with a field** closes the keyboard only after the animation, if you wait for the field to go.
  Close it as the panel begins to.
- **Keep it as it was.** Opening a page never opens the keyboard. Turning between two ways to write leaves it open or
  closed. Someone who closed it wants to read.
- **Do not lay out heavy content for the keyboard.** Compute its size without it, and move it up only as far as the caret
  needs.
- **Keyboards correct even where they are asked not to.** Gboard leaves fields of the type address (URI) alone, and
  still offers dictation and swiping there. A password type loses both. Asking for incognito removes Gboard's microphone.
- **Images from the keyboard** need `contentReceiver` or commit-content support in the field, also in one of your own.

## Lists and state (Compose)

- **Item animations and page transitions at once** put things somewhere in between. Allow the first only while pages stand
  still.
- **`collectAsState` on a mapped flow keeps the old value** when the mapping changes its key. Derive from the original
  state instead.
- **A Compose spring stops within its visibility threshold**, 0.01 by default. On a long way that is a visible jump.
- Debug builds of Compose are slow. Judge smoothness in a release build only.
- State changes on the main thread. Callbacks from native code arrive on others.

## Background and battery

- **Android sleeps between your timers.** Coroutine delays stop with it. Leave one question open at the server and let the
  answer's packet wake the phone. Use an inexact alarm to notice dead connections, ten minutes or more apart.
- **A wake lock lasts as long as the work**, never "20 seconds to be safe". A server that is off must not count as news on
  every retry.
- **Back off, and stop.** Try a server that is off once, then on a new network, when the person returns or taps Retry, and
  rarely otherwise. Leave it out of regular checks.
- **A foreground service** needs a visible notification. Make it silent, truthful and short, offer **Stop** in it, and
  post it again only if its text changed.
- **iOS suspends an app soon after it leaves the screen.** A connection does not stay open. News needs push through APNs,
  and `BGTaskScheduler` runs when the system likes. Plan a server that sends the push before promising alerts there.
- **Output that floods** is drawn at about 30 frames a second at most. Ask for a frame only when something changed.
- **Native callbacks through JNA** create a Java thread each time unless the native thread stays attached.
- Measure before and after on the same steps. Processor time per thread finds more than reading code.

## Notifications

- Tell each piece of news once, also after a restart, an update or a lost connection. Remember on the phone what was told.
- Take it back when it is dealt with, wherever that was.
- What was known before the app started is not news. An update must not announce everything again.
- Someone who sits at the computer with the app open there does not need the phone to ring. Judge by what they do **after**
  the event, because a person who just left looks the same until then.
- Answering from a notification needs the phone unlocked, and has to check that the question is still the same one.
- A channel's importance cannot be raised later by the app. Choose it well at the first release.

## Release builds

- **The shrinker removes what is only reached by reflection** (ML Kit, serializers, JNA). The feature then never starts, and
  only in release. Try each feature in the release build and keep rules narrow.
- Regular expressions differ between the JVM of unit tests and Android (ICU). Test unusual ones on a device.
- Android installs an update only with the same signing key and a build number that is not lower. Count commits for it, and
  back the key up outside the repository. Losing it means a new app for everyone.
- App icons of one app are fixed at build time. Several themes mean several `activity-alias` entries, turned on as the app
  leaves the screen. Some home screens move the icon then.
- Google Play wants a current target API, a reason for a foreground service and for ignoring battery optimization, and tests
  with real people for a new personal account. Read the current rules early.

## Emulator and real phone

- **Pass the serial to `adb` in every command.** The person's own phone may be connected as well. Install there only when
  they expect it, and type nothing into it.
- Wireless debugging also works over a VPN such as Tailscale. The port changes after a restart, and pairing uses another
  port than connecting.
- `uiautomator dump` fails while something moves all the time. That also shows an animation that never rests.
- An emulator does not sleep like a phone, cannot let you feel a haptic (`scripts/phone feel` shows that it plays), has no real keyboard habits, and lacks on-device models.
- Use disposable servers and demo data. Replace names, addresses and keys before a capture or fixture is shared.
