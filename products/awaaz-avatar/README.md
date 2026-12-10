# Awaaz Avatar

An embodied multilingual assistant prototype with two original stylized animated human characters, a conversation panel and a local action workspace.

## Try locally

From this directory, run `python -m http.server 8000` and open http://localhost:8000. No package installation or account is required for command mode. An HTTPS static host is recommended for microphone access and WebGPU. Select English, Urdu or Hindi, choose a character, and try the visible examples.

## What this preview actually supports

- Two selectable vector avatars with procedural blinking, gaze and speaking-state mouth motion. These are not photorealistic models and the mouth animation is not phoneme-accurate lip-sync.
- Browser text-to-speech and opt-in speech recognition, with typed fallback. Availability and language quality vary by browser, OS and installed voices. Microphone audio may go to the browser's speech provider; transcripts are reviewed before submission. Avatar gender does not guarantee a particular voice.
- Bounded direct commands in English, Urdu and Hindi: two-number arithmetic, session notes, timers, local time and three vector shapes. Some Roman Urdu prefixes are accepted. No arbitrary code or computer control. Notes stay in the tab unless exported.
- Optional experimental local WebLLM chat with Qwen2.5-1.5B-Instruct-q4f32_1-MLC. Explicit opt-in downloads third-party runtime and model files (large download and compatible WebGPU required). No paid API is configured. General AI replies do not execute tools. Urdu/Hindi answer quality and model loading are not yet validated in this preview.

## Verification

Run `node --test core.test.cjs`. The 13 parser cases cover multilingual digits and commands, division by zero, timer bounds and unsupported actions. These cases were exercised in JavaScript when authoring the parser. Browser, GPU, microphone and voice tests on real devices are still required before release.

## Roadmap

1. Validate the browser UI and device-language speech support, interruptions, privacy and model downloads.
2. Replace stylized characters with properly licensed realistic VRM humanoids and time-aligned visemes, gaze, head poses and expressions.
3. Add a validated action interface for useful user-requested tasks with visible results and explicit confirmation for sensitive external actions.
4. Prepare public HTTPS demo and a tested downloadable version with license, checksums, release notes and installation instructions.

## Dependencies and attribution

The original interface and command engine require no external dependencies. Optional AI mode uses the WebLLM project (https://github.com/mlc-ai/web-llm) and Qwen2.5-1.5B-Instruct (https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct; Apache-2.0 model). Pin and bundle the runtime and check all third-party notices before a distributable release. No third-party avatar or real-person likeness is used.

Status: development preview; no published release or verified live deployment yet.
