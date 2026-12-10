# Awaaz Avatar v0.1.0 — Development Preview

A multilingual, embodied assistant prototype with original stylized male and female avatars, a conversation interface and visible local actions. This is a working early prototype, not a photorealistic human simulation or a production release.

## Run

Download and open `awaaz-avatar.html` in Chrome or Edge for basic local commands. For voice recognition and optional WebGPU inference, prefer HTTPS or a local server: run `python -m http.server 8000` in this directory and open http://localhost:8000.

Select Zayn or Ayla, the conversation language (English, Urdu/Roman Urdu, Hindi), and a matching installed device voice. Microphone input requires explicit permission and may be processed by the browser's speech provider; review the transcript before sending. No paid API is configured. Reset session clears in-memory data, not downloaded files or browser model caches.

## Features

- Original animated SVG characters, blinking, gaze, speaking-state mouth animation and word-boundary cues where supported. Mouth motion is approximate and not phoneme-accurate.
- Local commands: calculations, notes, timers, shapes, flowcharts, bar charts, device time, JSON session export and reset.
- Example commands: `calculate 25 * 8`, `note: Plan a project`, `timer 10 seconds`, `draw triangle`, `diagram: Input > Model > Output`, `chart: 12, 25, 18, 35`, `time`.
- Optional local AI: opt in to download WebLLM 0.2.89 and Qwen2.5-1.5B-Instruct-q4f32_1-MLC. Requires compatible WebGPU, a substantial model download and GPU memory. The model may propose an allowlisted local action; explicit user confirmation is required to run it. No arbitrary code execution, device control or external account access.

## Build and verification

Run `node --test core.test.cjs` (26 parser tests passed in the authoring environment). Run `python build.py` to generate the standalone HTML. 24 inline headless Chromium UI checks passed, including mocked speech and microphone callbacks. Local file and localhost browser navigation were blocked by the authoring environment, so these are inline UI checks, not deployed-site tests. Physical audio, microphone, GPU inference, multilingual answer quality and cross-browser support remain unverified.

## Deployment and next steps

Publish index.html, core.js and app.js together to a dedicated static site, or use the standalone HTML as index.html. Enable GitHub Pages in the dedicated repository's Settings > Pages when available; do not overwrite an existing site. Verify HTTPS access, actual downloads, speech permissions and model loading before announcing a release. No official GitHub Release or live URL is verified for this preview.

Next: original or properly licensed realistic 3D characters, phoneme/viseme timing, more natural expressions, hands-free interruption and real-device multilingual QA.

Original interface and command code are in this project. Optional external dependencies: [WebLLM](https://github.com/mlc-ai/web-llm) and [Qwen2.5-1.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct), Apache-2.0 projects. Their runtime/model files are not bundled. Review notices before redistributing them.
