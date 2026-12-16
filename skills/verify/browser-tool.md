# /verify — Step 2: which browser tool, evidence images, native popups, local login

> Loaded by SKILL.md before the first FE check or Part A run.

### Browser tool — Playwright first, claude-in-chrome only when it must be the user's Chrome
- **Default: Playwright MCP in its isolated, headless mode** (`browser_*`, server run as `npx @playwright/mcp@latest
  --isolated --headless` — tools named `mcp__playwright__browser_*`; a script of your own launches with `headless: true`). It is its own browser with its own empty, in-memory
  profile and never touches the user's tabs or sessions. Use it for every FE check on a local/dev/staging app with
  a test account: read the DOM (`browser_evaluate`, e.g. list a select's options), `browser_take_screenshot`, drive
  the flow. **Not every Playwright MCP is isolated:** one started with `--extension` (the `ecc` plugin's
  `mcp__plugin_ecc_playwright__*` is) attaches to the user's real Chrome — same risks as claude-in-chrome below.
  Prefer the isolated server; if only the `--extension` one is connected, say so and get the user's yes first. Not
  installed → `claude mcp add --scope user playwright -- npx @playwright/mcp@latest --isolated --headless`, then a new session. A connected server that opens a visible window is
  not headless: say so, and use it only with the user's yes.
- **Behaviour checks are taken at desktop width 1280** (viewport 1280×900) unless the claim is about a narrow layout; the responsive row of Part A is the one that uses 768 and 375. `browser_resize` before the shot, never rely on the tool's default size.
- **claude-in-chrome only when the user's real Chrome is required:** the page opens only for a logged-in user
  (an auth-walled design link in `/design-recon`, SSO, an extension) or needs the user's own session or cookies.
  Say these risks to the user first: the window also holds their other tabs and bookmarks (private data can leak
  into a read or a screenshot); Chrome autofills their real accounts into login forms; the agent's tab runs in the
  background, not the one on screen; it cannot type a password except a test account the user typed in chat or
  one you seeded for a localhost app. **Tell the user before bringing Chrome to the foreground** — it takes over
  their screen.
- **Evidence images are captured at scale 1.** The extension's `computer` action `screenshot` / `zoom` with `scale: 1` and
  `save_to_disk: true`, never a smaller `scale`; Playwright's `browser_take_screenshot` has no scale and its file is never
  shrunk afterwards. See `${CLAUDE_PLUGIN_ROOT}/references/screenshot-scale.md`.
- **Evidence images come only from the browser tool** (`browser_take_screenshot` or the extension's screenshot).
  Never a full-screen `screencapture`, or `-R` on any region that isn't a window you opened yourself, nor any
  other image the browser tool did not produce: it captures whatever sits on top of the screen, other windows and
  personal documents included. The one exception is the script below. Playwright MCP writes
  relative to the repo root, so pass `filename` as `.shipkit/evidence/<TICKET>/<id>-<slug>-after.png`, or the
  image (and a `.playwright-mcp/` log folder) lands in the repo — never commit that folder. Open every image (Read)
  before it is attached; one showing anything outside the app is deleted, not attached.
- **A state the browser tool can't capture** (anything the browser draws outside the page: a native `<select>`
  popup, a date picker — headless has no window, and an extension click doesn't open it). Always put what the
  page's own state says (e.g. a select's options, read from the DOM) in the evidence `.txt`. For an image on
  macOS run `node "${CLAUDE_PLUGIN_ROOT}/scripts/capture-native-popup.js" --fe <FE dir with node_modules/playwright>
  --setup <login+goto module> --click <css> --out <png>`: a visible Chromium whose Playwright click opens the
  popup; it captures that window by id and the popup by `-R` on its own layer-101 rectangle (the only `-R`
  allowed), and composites them. Header of the script has the details; it needs Screen Recording permission and
  the window on the visible display, so tell the user a Chromium window will appear. Where that can't run, render
  the same content where the tool can capture it (e.g. `browser_evaluate` setting `select.size = <option count>`)
  and caption it as altered ("list shown expanded"). Don't try any other capture.
- **Local login: seed a dedicated test user** rather than using an account from a Jira comment — only in the
  local DB, no question asked; a new user, not a changed password on an existing account. Insert the user + membership rows with `psql -tAq` (with `RETURNING`, take
  the first line: it also prints `INSERT 0 1`); password random from Python `secrets`, hash
  `htpasswd -bnBC 10 x <pw> | cut -d: -f2` with the `$2y$` prefix changed to `$2a$` (the BE's bcrypt accepts it);
  keep the password in a `0600` file in the scratchpad and never print it in chat. The Playwright MCP tools cannot read that file, and typing
  the password through `browser_type` / `browser_fill_form` puts it in the transcript: log in with a Playwright script of your own (next
  bullet) that reads the file with `fs.readFileSync` — never one that takes the password as an argument or prints it.
- **A Playwright script of your own** (Node, instead of the MCP tools) follows the *Browser rules* of
  `${CLAUDE_PLUGIN_ROOT}/references/browser-agents.md`: foreground, with a timeout, one at a time, no loop or chain script, `browser.close()` in a
  `finally`, a labelled scratch directory, and `bash "${CLAUDE_PLUGIN_ROOT}/scripts/cleanup-browsers.sh" <that directory>` before you finish.
