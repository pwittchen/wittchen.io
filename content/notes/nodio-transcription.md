---
title: "Local meeting transcription in nodio"
date: 2026-12-11T19:00:00+01:00
tags:
- rust
- tauri
- macos
- whisper
- mlx
- transcription
- notes
- open-source
---

A few days ago I wrote about [nodio](/notes/nodio/), my note-taking app for macOS with Markdown notes and tables that compute. Now it got a new feature: it can record a meeting and turn it into a note with a timed transcript. It records the microphone and the sound the Mac plays, so it works with Zoom, Google Meet in a browser or any other app, and the speech is recognized locally by Whisper running on the GPU. The audio never leaves the Mac and is never saved to disk. Only the text ends up in the note.

The feature is on master now and will be part of the next release.

## How it works for the user

Transcription is off by default. To turn it on, you go to Settings → Transcription and download the speech model, which is about 1.6 GB. While the feature is off, nothing records and there's no microphone button in the title bar. Removing the model turns the feature off again.

Once it's on, recording starts with the microphone button in the title bar or with **Start Transcription** in the command palette. The title bar then shows a pulsing red dot, the elapsed time and a stop button. When you switch to the meeting app, a small floating recorder stays on top in the upper right corner of the screen, on every Space, with the same dot, time and stop button. It never takes focus, and clicking the time brings nodio back.

After you stop, a new note named `Recording YYYY-MM-DD HH:MM` appears in the `Recordings` folder (it's configurable) and opens. It looks like this:

```markdown
# Recording 2026-12-10 14:30

Recorded 14:30–15:12 · 43 min · microphone and system audio

**00:00** Good morning everyone. Let's start.

**00:09** First, the release.

**01:15** Questions?
```

Each paragraph starts with its offset in the recording. A new paragraph begins after a pause longer than 2 seconds or after a minute of continuous speech, so a long monologue doesn't become a wall of text. It's a regular Markdown note like any other, so you can edit it, search it, commit it to git or let an AI agent read it through nodio's MCP server and make a summary.

## Whisper on MLX, in Rust

The model is [Whisper large-v3-turbo](https://huggingface.co/mlx-community/whisper-large-v3-turbo) in the `mlx-community` conversion with fp16 weights. The turbo variant keeps the big encoder of large-v3 but has only 4 decoder layers instead of 32, which makes it much faster with a small loss of quality. It's multilingual, so it handles Polish as well as English. The language is detected for every window, or it can be fixed in Settings.

I didn't want to bundle Python or call an external binary, so the whole pipeline lives in a new crate, `nodio-whisper`, built on [mlx-rs](https://github.com/oxideai/mlx-rs), the Rust bindings for Apple's MLX. It contains:

- the audio front end in plain Rust: STFT frames, the mel filterbank Whisper was trained with and a streaming windowed-sinc resampler from the device's rate to 16 kHz mono
- the encoder and the decoder with a key-value cache
- the tiktoken tokenizer
- decoding, following OpenAI's reference implementation

The last point took the most care. Whisper is not just "run the model and read the text". The reference `decoding.py` and `transcribe.py` have many rules which make the output usable, and I ported them: which tokens may follow which (timestamps come in pairs, they never go back, a window starts with a timestamp within its first second), temperature fallback, and passing the previous text as a prompt for the next window, so sentences continue across window borders.

Whisper is also known for hallucinating. Given silence, it likes to produce "Thank you." or the same phrase repeated over and over. There are a few guards against that:

- a window quieter than about −66 dBFS is treated as silence and isn't decoded at all
- a window is skipped when the model's no-speech probability is high and the average log-probability of the decoded text is low
- when the text compresses too well (a sign of repetition) or its log-probability is too low, the window is decoded again with a higher temperature, from 0.0 up to 1.0
- text decoded at a high temperature isn't used as the prompt for the next window, so one bad window doesn't poison the following ones

## Transcribing while recording

Whisper works on 30-second windows. Instead of recording everything and transcribing at the end, nodio transcribes every complete window while the recording is still running. The API of the crate is a small `Session`:

```rust
let whisper = Whisper::load(&model_dir)?;
let mut session = Session::new(None); // None = detect the language

// while recording
session.push(&samples); // 16 kHz mono
while session.ready(false) {
    segments.extend(session.step(&whisper, false)?);
}

// after Stop
while session.ready(true) {
    segments.extend(session.step(&whisper, true)?);
}
```

Thanks to that, an hour-long meeting is mostly transcribed by the time you press stop. Only the tail is left, the indicator shows "Transcribing…" for a moment and the note is ready. The next window starts where the last complete segment of the previous one ended, not at a fixed 30 s step, so a sentence cut by the window border is decoded again in whole.

## Capturing the microphone and system audio

Recording is done with [cpal](https://github.com/RustAudio/cpal). The microphone is the default input device. System audio is the interesting part: it's captured from the default output with a Core Audio process tap, available since macOS 14.4. There's no virtual audio device to install and no screen recording involved.

Both sources are resampled to 16 kHz mono and mixed into one stream, delivered to the transcriber about every 100 ms. Mixing two independent devices has one catch: they don't deliver samples at the same pace. A tap delivers nothing while nothing plays. So the mixer emits the part which all sources already have, and when one of them lags by more than half a second, the late one is padded with silence instead of holding back the other.

## Permissions

This part was more annoying than the model. macOS needs two separate permissions, for the microphone and for system audio, and it lists an app under Privacy & Security only after the app has asked. That's why Settings → Transcription asks up front instead of surprising you during the first meeting.

The microphone has a readable status (allowed, not allowed, not asked yet) through `AVAudioApplication`. System audio has none. The only way to make macOS ask is to actually record, so the **Ask Now…** button records system audio for 1.5 seconds and throws it away. There are also links to the right panes in System Settings for the case when access was declined.

One more trap for developers: a bare binary started from a terminal, like with `tauri dev`, can't be granted access. macOS attributes the request to the app which started it, the terminal, and refuses silently when that app may not record. You just get digital silence. nodio detects that it runs outside of an app bundle and says so in Settings.

## The model download

The model isn't bundled with the app, because 1.6 GB is too much for something most users may not need. It's downloaded on request into `~/.nodio/models/whisper-large-v3-turbo/`. The URLs are pinned to fixed revisions, each file is streamed to a `.part` file, checked against a known SHA-256 and only then renamed. The download shows its progress and can be cancelled. Files which are already in place are kept, so an interrupted download doesn't start from zero.

Besides the update check and remote images in notes, this is the only moment when nodio touches the network, and it happens only when you click the button.

## Build surprises

Adding MLX to a Tauri app had a few consequences:

- MLX needs its Metal shader library at runtime. The build puts `mlx.metallib` in a fixed place in `target/` and the app bundle ships it as a resource.
- CI and release workflows have to install the Metal Toolchain (`xcodebuild -downloadComponent MetalToolchain`).
- MLX's C++ code guards newer Metal APIs with `@available`. Once the deployment target is older than the SDK, as in the bundled app, that becomes a call to `__isPlatformVersionAtLeast` from clang's runtime, which `rustc` doesn't link by default. A small `build.rs` finds `libclang_rt.osx.a` via `xcrun` and links it. Everything worked in dev builds and failed only in the bundled app, which is always fun.

## Testing

The parts which don't need a GPU or a real model are covered by unit tests: token filtering rules, splitting a decoded window into timed segments, the resampler, the mixer and the Markdown of the transcript note. There's a test with the real model too, gated by environment variables pointing to the model and an audio file, so it doesn't run on CI. The UI flow is covered by Playwright end-to-end tests against a mock backend, including the floating recorder window.

## Summary

I like that this feature fits nodio's rules. The result is a plain Markdown file in your folder, nothing is sent to any server, and the app state, including the model, lives in `~/.nodio/` and can be deleted at any time. A few years ago local transcription of this quality on a laptop would be hard to imagine. Today it's a 1.6 GB download and a few thousand lines of Rust.

Details of the behaviour are described in section 4.9 of [SPEC.md](https://github.com/pwittchen/nodio/blob/master/SPEC.md), and the usage is in the [docs](https://getnodio.app/docs/#transcription).

## Links

- website: [getnodio.app](https://getnodio.app)
- source code: [github.com/pwittchen/nodio](https://github.com/pwittchen/nodio)
- the Whisper crate: [crates/nodio-whisper](https://github.com/pwittchen/nodio/tree/master/crates/nodio-whisper)
- model: [mlx-community/whisper-large-v3-turbo](https://huggingface.co/mlx-community/whisper-large-v3-turbo)
