---
name: tbox-mobile
description: "Covers mobile authoring with tx and Appium: phone browsers and hybrid native and webview apps, on local devices and device clouds. Use when connecting a phone or emulator, when running `tx mobile connect`, when switching between a webview and native controls, or when steps on a device cloud are slow."
metadata:
  version: "16"
---

# Mobile authoring with tx

Syntax: `tx help mobile`.
Read [references/engines.md](references/engines.md) (Mobile) for details.

## Mobile browser
- Connect first: `tx mobile connect --appium <url> --platform android --driver mobile --browser chrome`. Use `--browser safari` on iOS.
- Then `tx open <url> --driver mobile`. Scans and steps work as on the web.
- Test code uses the same `tb.web.page()` finders as desktop web.
- Only the session differs: `TBox.session(driver="mobile")` and `tb.mobile.connect(...)`.
- A phone layout can hide or collapse controls. Branch on `tb.driver` when the UI differs.

## Hybrid apps
- A hybrid app is one session. Run `tx mobile connect`, then `tx mobile start`.
- `tx mobile webviews` lists the webviews.
- `tx mobile webview [--name N]` makes the webview the page. Scans and clicks need no root.
- `tx mobile native` goes back to native controls. They need the root `mobile`.
- A control in an iframe or an open shadow root keeps `S:CrossContextSearch=True`.

## Device clouds
- A device cloud name goes in `--cap appium:deviceName=...`. A secret goes in `--cap-env CAPABILITY=VAR`.
- Every webview call takes seconds. Put a form's inputs into one `tb.steps([...])`.
- After a click that changes the screen, wait with `verify(True, prop="Visible", timeout=...)` on a control of the next screen.
- `ok` does not mean the navigation finished.
