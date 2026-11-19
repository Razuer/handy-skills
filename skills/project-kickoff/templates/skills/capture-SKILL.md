---
name: <project>-capture
description: >-
  Run <project> for real inside rozi to test it by hand, drive flows, take PNG screenshots and record
  videos for pull requests and hand-offs. Use for any manual or visual check of <project>, for
  before/after captures of a visible change, and whenever a terminal must be driven: rozi replaces
  tmux and ad-hoc PTY scripts here. For deterministic headless renders of a component, use
  tui-lipan-visual instead.
---

# <project> capture

Work in a detached rozi session you own, never in the user's workspaces, and against isolated
data, never the developer's live data.

## Contract

Read the contract from the binary you drive and use that same binary throughout:

```bash
rozi skill print
rozi api describe
```

## Set up

1. Build: `cargo build -p <project>` (use `--release` only for performance work).
2. Start any backend the app needs in the same session, on isolated data. Seed neutral demo
   content, so no personal paths, hostnames or repositories appear in captures.
3. Open the app at a fixed size. Check a wide and a narrow layout for any layout change:

```bash
s=<project>-cap-$$
rozi sessions new "$s" --detach --no-resurrect
# backend, if any: rozi --session "$s" split --format json --title backend --argv <command>
app=$(rozi --session "$s" split --format json --size 160x48 --title <project> \
  --argv "$PWD/target/debug/<project>" <connect flags> | jq -r .data.id)
rozi --session "$s" capture-pane --target "$app" --wait-for '<text of the ready screen>' --timeout 30s
```

## Drive and capture

```bash
rozi --session "$s" send-keys --target "$app" C-p --settle 300ms --timeout 10s --capture text
rozi --session "$s" capture-pane --target "$app" --render png --output "$PWD/captures/palette.png"
```

- Wait on recognizable text, not on time. A streaming turn may never settle; wait for its final
  text instead.
- Text capture proves content; only a PNG proves colors, borders, clipping and layering. Look at
  every PNG you hand over.
- Before/after: capture the same flow at the same size on the base commit and on yours.

## Record motion

```bash
rozi --session "$s" record start --target "$app" --output "$PWD/captures/flow.rozirec" --max-fps 60 --duration 30s
# drive the flow
rozi --session "$s" record stop --target "$app"
rozi record export "$PWD/captures/flow.rozirec" --to video-frames "$PWD/captures/frames"
ffmpeg -f concat -safe 0 -i "$PWD/captures/frames/frames.ffconcat" \
  -vf 'pad=ceil(iw/2)*2:ceil(ih/2)*2' -c:v libx264 -bf 0 -pix_fmt yuv420p -fps_mode vfr \
  -movflags +faststart "$PWD/captures/flow.mp4"
```

## Hand over and clean up

- `captures/` is gitignored. Attach the PNGs or MP4 to the PR (before and after for a change) or
  list their absolute paths in the hand-off.
- `rozi sessions kill "$s"` when done. It ends every pane in it. Delete frame
  directories you created.
- To show the user a live preview instead, open the app in their current rozi UI with
  `rozi split --argv ...` and `pane reveal`, and leave it running for them.
