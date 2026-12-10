# Awaaz Avatar v0.2.0 — Development Preview

An interactive multilingual virtual assistant with original CPU-rendered 3D male/female robots and an illustrated human fallback. The 3D renderer uses ray/ellipsoid intersection, depth and lighting with no external avatar assets or dedicated GPU requirement. Gaze, blink, head pose and approximate speaking-state mouth movements are implemented. Stylized, not photorealistic; no phoneme-accurate lip-sync.

## Try locally

Download and open awaaz-avatar.html in Chrome or Edge. For voice and optional AI, use a secure HTTPS page or run `python -m http.server 8000` in this directory and visit http://localhost:8000. Basic commands work offline, without an account. Select Zayn/Ayla, language, 3D or illustrated style and an available voice. Microphone access is opt-in; the browser may transmit audio to its speech provider. Review the transcript before sending. Browser speech synthesis may also use remote voices.

## Local actions and AI

English, Urdu, Hindi and selected Roman Urdu commands cover calculations, notes, timers, drawings, flowcharts, charts and local time. Example: `25 aur 8 jama karo`, `mujhe circle bana ke dikhao`, `diagram: Input > Model > Output`. Optional model-proposed actions must be explicitly confirmed; Stop, a new message or language change invalidates proposals. No external computer/account access, arbitrary execution or paid API.

- WebLLM 0.2.89 with Qwen2.5-1.5B-Instruct-q4f32_1-MLC (Apache-2.0 base model; model repository about 880 MB before overhead, approximately 1.9 GB estimated VRAM; compatible WebGPU required). General conversation and Urdu/Hindi quality are unverified.
- Chrome Prompt API is an experimental no-key, on-device alternative for English only in this app. Chrome documents 22 GB free storage and compatible CPU/GPU hardware. The API may trigger a model download after opt-in. Each prompt clones a session and cancellation uses AbortController. See https://developer.chrome.com/docs/ai/prompt-api. Unsupported browsers/languages fall back to local commands or WebLLM.

## Verification

Authoring build: 40 Node parser tests, 24 inline Chromium UI checks, 10 proposal lifecycle checks and 14 advanced checks passed. The CPU 3D renderer was exercised in Chromium; Chrome AI and speech/microphone checks used mocked callbacks, not actual model inference or physical hardware. Real GPU, language conversation quality and HTTPS deployment remain unverified. Run `python build.py`, `node --test core.test.cjs` and `python browser_test.py`. Additional UI regression scripts are in the local ZIP preview; no official GitHub release exists yet.

## Deployment

Use a dedicated free GitHub Pages site; do not replace an existing portfolio site. To deploy this static build, create a separate public repository if authorized, copy index.html, core.js, app.js, avatar3d.js, native-ai.js (or rename the standalone HTML to index.html), enable Settings > Pages > Deploy from a branch, select main/root and save. Verify the published HTTPS URL and test microphone/model support before sharing. No public demo URL is verified.

## Uninstall and license

Delete the files and clear site data/model caches through browser settings if desired. The original source is MIT licensed. Optional model/runtime assets are not bundled; see the WebLLM and Qwen project licenses. No paid service or external account was used. 
