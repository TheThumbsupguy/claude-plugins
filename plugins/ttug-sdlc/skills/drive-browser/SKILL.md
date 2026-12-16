---
name: drive-browser
description: Drives a real browser page through chrome-devtools-mcp to check a change — your own tab, the cheapest read that answers the question (a page script, then a text snapshot, then a screenshot), held keys for games, and nothing left behind. Use for a build-to-merge "check for real" step that needs a page exercised, when the owner says "open it in Chrome", "check it in the browser" or "drive the page", and before recording a video of a page.
---

# Drive a browser page

For looking at a running page yourself. A case you will want to run again belongs in the repo's own test runner, not here.

## Before the first call

- **The tools are this plugin's `browser` server** (`mcp__plugin_ttug-sdlc_browser__*`, chrome-devtools-mcp). A server that failed to start shows no error; the tools are just missing. Look for them before planning around them, and say so if they are absent.
- **Which browser it drives.** By default the server launches its own headless Chrome: nothing to start, and in a cloud session that is the case (software WebGL at 60 fps; a game's readouts matched a local Chrome's, #38). On an x64 Linux machine with no Chrome, the launcher gets Chromium from the npm registry; it behaves the same here (60 fps, matching readouts, measured 2026-12-16). Its first start downloads about 70 MB (about 5 s measured) and unpacks it: a session whose server timed out on that comes up without the browser tools, and the next start tries again. A machine with a launcher of its own at `~/.claude/bin/ttug-browser-mcp` (under `CLAUDE_CONFIG_DIR` when that is set) attaches to that machine's browser instead: start that browser first with the launcher the settings name (`Browser:`). Never attach to, or close, the owner's everyday browser.
- **One controller per browser.** The MCP server and a Playwright run connected over CDP to the same Chrome hang each other, with no error. Run one, then the other.

## Your own tab

Open a tab with `new_page` (it needs a `url`; `background: true` keeps it from taking the front, which suits reads that don't depend on painting, such as the DOM or a value; see below). It returns a list of every tab in the browser: yours is the line marked `[selected]`. Keep that id and pass it as `pageId` on every call. Other agents may be working in the same browser: do not navigate, select or close a tab you did not open. Ids change whenever the server reconnects or the browser restarts, and the tool says so. After a reconnect find your tab again by its URL in `list_pages`; after a restart it is gone, so open a new one. **Anything that advances per frame needs its tab in front**: the hold script below, a game's readout, a recording. A tab that is not in front (another tab over it, headless or windowed, or its window minimized) is hidden and paints next to nothing (headless: 0 to 0.3 frames a second): the hold still takes samples, but the app does not move and `perSecond` shows why; a recording comes back empty or still. Starting the browser with background throttling off keeps a hidden tab's timers running, not its painting. `select_page` with `bringToFront: true` brings the tab forward and restores a minimized window (measured 2026-12-11 on a windowed Chrome; on a headless one the same day, a tab behind another ran no `requestAnimationFrame` and sent 0 to 0.3 screencast frames a second, and bringing it to the front put both back at 60). Call it right before each such check: another agent's `new_page` or `bringToFront` in the same window hides your tab, and if `perSecond` drops, bring the tab forward and run the check again. A `data:` URL test page needs `encodeURIComponent`: a bare `#` cuts the page off there, and `%` followed by two hex digits decodes as a byte.

## Read the cheapest thing that answers the question

| Order | Tool | Good for | Keep it small |
| :-- | :-- | :-- | :-- |
| 1 | `evaluate_script` | A value: app state, one element's text, a count, a computed style | Return the fields you need, never the DOM. `filePath` sends a large result to a file |
| 2 | `take_snapshot` | What is on the page, and the element ids that `click` and `fill` need | Leave `verbose` off. It goes stale on navigation and when the page re-renders the element: take a new one |
| 3 | `take_screenshot` | How it looks: layout, colour, overlap | `uid` for one element instead of the page; `format: "jpeg"`; `filePath` to save it and read it only if you need to. The tool fixes the extension to match the format (`shot.jpg` is written as `shot.jpeg`): use the path its reply names |
| 4 | A video | How it changes over time | See `ttug-sdlc:video-evidence` |

A script answer is a few hundred characters; a screenshot is an image to read. Most "did it work?" questions are a value.

**On a high-density display, shrink the tab before a screenshot.** A screenshot comes back at the display's pixel ratio: a 932-pixel-wide page on a 2x display is a 1864-pixel image. `emulate` with `viewport: "1280x800x1"` on your own tab gives a 1280x800 image, about 70% fewer pixels, and leaves the window itself alone. `evaluate_script` returning `devicePixelRatio` tells you whether it is needed.

- **Console:** `list_console_messages` with `types: ["error", "warn"]`, not the whole log. Add `"issue"` for CSP and CORS problems and `"assert"` for failed asserts.
- **Network:** `list_network_requests` with `resourceTypes` (say `["xhr", "fetch"]`) and a `pageSize`.
- **An empty console is not always a clean one.** The console list restarts at every navigation, and a client-side route change counts: an error logged before the route changed is gone from the default list. `includePreservedMessages: true` reaches back three navigations. The network list survives a route change; `includePreservedRequests` does the same for it.

## Act

- **Click and fill by `uid`** from the latest snapshot. `includeSnapshot: true` on `click` returns the new one in the same call.
- **Wait for text, not for time:** `wait_for` with `text: ["…"]` (a list) that proves the step finished. It gives up after 5 s unless you pass a `timeout`, and its reply already holds a fresh snapshot. It cannot see text drawn on a canvas: for a game, poll the readout with `evaluate_script`.
- **Hold keys, never tap, for anything polled per frame** (games). `press_key` goes down and up at once, and a press that falls between two frames is never seen. Hold through `evaluate_script`, sampling the app's readout in the same call:

  ```js
  async () => {
    const read = () => window.__app.state();   // the app's own readout
    read();                                    // a wrong name fails here, before any key goes down
    const key = (t, k, c, kc) => (document.activeElement ?? document.body).dispatchEvent(new KeyboardEvent(t, { key: k, code: c, keyCode: kc, which: kc, bubbles: true }));
    const frame = () => new Promise((r) => { requestAnimationFrame(r); setTimeout(r, 100); });
    const hold = async (label, keys, ms) => {
      const s = [read()], end = performance.now() + ms;
      keys.forEach((k) => key("keydown", ...k));
      try { while (performance.now() < end) { await frame(); s.push(read()); } }
      finally { keys.forEach((k) => key("keyup", ...k)); }
      return { label, samples: s.length, perSecond: Math.round((s.length - 1) / (ms / 1000)), dx: Math.round(s.at(-1).x - s[0].x) };
    };
    return [await hold("run right", [["ArrowRight", "ArrowRight", 39]], 1000)];
  }
  ```

  - The events go to the focused element and bubble, so listeners on the element, `document` and `window` all get them; dispatched on `window` they never reach a `document` listener.
  - `finally` sends the key-up even when the readout throws, so a failed call never leaves a key held.
  - `perSecond` near the display's refresh rate means the page was painting. Near 10, or near 1 in a browser that throttles hidden tabs (a call that hangs for up to a minute, too), means it was not, headless or windowed — the timeout was driving the loop — and a `dx` of 0 then says nothing about the app.
  - Replace the whole `window.__app.state()` call with the repo's readout, and `x` with the field it reports.
- **A tool `click` counts as a user gesture; a script click does not.** `click` locked the pointer, headless and windowed, while an `el.click()` in `evaluate_script` was refused with `NotAllowedError` (measured 2026-12-11). Other input tools, and other gesture-gated APIs, are unmeasured. Sound and fullscreen may be tried in any session: judge by the app's own readout before and after (`AudioContext.state`, `document.fullscreenElement`), and no change means hand that flow to the owner.
- **A page may lock the pointer in two browsers only:** a cloud session's (`CLAUDE_CODE_REMOTE` is `true`), or a headless Linux Chrome you started yourself inside WSL with `DISPLAY` and `WAYLAND_DISPLAY` unset. Everywhere else keep the lock off, headless or not: Windows Chrome confined the owner's own mouse to a corner of the screen, headless too, and in one run the confinement outlived the browser (measured 2026-12-11). A session in WSL is not enough: its tools may be attached to Windows Chrome. A windowed Linux Chrome, and a Linux or Mac desktop, are unmeasured.
- **Keeping the lock off,** on any page that may ask for it (a game, a 3D viewer). Open a blank tab, then load the page with `navigate_page` and `initScript: "Element.prototype.requestPointerLock = () => Promise.reject(new Error('pointer lock off'));"`. It runs before the page's own code, so it also stops a reference the page saved at start and an iframe loaded with the page; the same line run later with `evaluate_script` stopped neither (measured 2026-12-11). It lasts for that one load, and a page's own or a dev server's reload brings the real lock back. So before each input of any kind (`click`, `press_key`, `drag`, `fill`), check that `Element.prototype.requestPointerLock.toString()` has no `native code`, and if it does, reload with the `initScript` again. An iframe added after the load is not covered: check that page where a lock is allowed. A `pointer lock off` console error is this switch, not the app. If a lock is taken anyway, tell the owner at once: Windows' `ClipCursor(NULL)` frees the mouse, and closing the browser may not.
- **Checking mouse-look,** where a lock is allowed. Locally, the headless Linux Chrome listens on the port the machine launcher attaches to; the machine's own notes say how to start one. No such notes, or other sessions have tabs in the Chrome it would replace: use a cloud session or the owner. Right before the first `click`, read `navigator.userAgent` and go on only if it says `Linux` and `HeadlessChrome`, since the tools may still be attached to the old browser. Then `click` the game to lock the pointer, `hover` one element, read the app's camera angle, `hover` a second element at another x position, and read it again, waiting a couple of seconds before each read where the turn is smoothed. The turn between the two reads follows the pixels between the two elements, scaled by the app's sensitivity. On a page that is one canvas, add two small fixed buttons with `evaluate_script` and take a new snapshot for their uids. Release with `document.exitPointerLock()`. Measured 2026-12-11 with these tools on a 3D game in WSL: two buttons 400 px apart turned the camera 2 radians, and the Windows mouse stayed free; the same steps gave the same 2 radians in a cloud session, at about 12 frames a second (software rendering).
- **Sign-ins are the owner's.** They type the credentials. A profile that holds a sign-in is no longer throwaway: say so before deleting it.

## Finish

- Close the tabs you opened.
- Stop the browser only if you started it, and only that one, by its profile. A Chrome a launcher shares between sessions is left running for the owner. Killing by image name takes the owner's browser too. The server's own headless Chrome needs nothing: it goes when the session ends.
- Delete a throwaway profile you created. A fresh Chrome profile is over 100 MB.
- Report what you read and how: a value from a script, a snapshot, or a screenshot you looked at.

## Repo and machine settings

Keys from build-to-merge's `settings.md`: `Browser:` (the machine's browser launcher and its port, where `~/.claude/bin/ttug-browser-mcp` attaches to that browser), `Readout:` (the app's debug readout), `Ports:` (fixed ports only: a worktree's dev server is on the port it printed when it started). A readout such as `window.__game.debug()` replaces the whole `window.__app.state()` call in the script above.
