# mpt-render-lab — MoneyPrinterTurbo as a helper renderer

An isolated place to run [MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo)
for two jobs only:

1. **captions-short** — a caption-forward Short: word-by-word, pop-spring subtitles with a
   rounded background, for clips where our own fixed subtitle style is too flat.
2. **fallback-render** — a plain sentence-subtitle render, used when our own `make_video`
   path fails and we need the footage edited and voiced anyway.

It is a renderer, not a machine. It never chooses a product or a topic, never touches our
saved affiliate links, never posts a comment, and never uploads a video anywhere. There is
no schedule: every run is a manual dispatch, and the run is given the script (or the subject)
and the footage terms by us.

## What is pinned

- MoneyPrinterTurbo at commit `981eb45ad52f296f5ef04fdd34080eba1f539980` (release v1.3.14),
  checked out by the workflow itself — this repo holds no copy of their code.
- Its own `uv.lock` via `uv sync --frozen`, so the dependency set is the release's, not a
  drifting one.
- Python 3.11, ffmpeg, and Noto fonts for subtitles.

## Publishing is off by construction

`config/render.toml` sets `upload_post_enabled = false`, `upload_post_auto_upload = false`
and an empty `upload_post_platforms`. `scripts/prepare.py` writes the effective
`config.toml` at run time, reads it back, and exits with a gate failure if any of those
three is not what it should be. The workflow only has `contents: read`, so it cannot push
either.

## Inputs (workflow dispatch)

| input | meaning |
| --- | --- |
| `job` | `captions-short` (default) or `fallback-render` |
| `script` | full narration script — preferred, and needs no LLM |
| `subject` | topic to generate the script from — needs `GEMINI_API_KEY` |
| `terms` | footage search terms, comma separated — skips LLM term generation |
| `materials` | optional repo-relative media paths; forces the `local` source |
| `aspect` | `9:16` (default), `16:9`, `1:1` |
| `voice` | Edge TTS voice, default `en-US-EmmaNeural-Female` |
| `clip_seconds` | seconds per footage clip, default 5 |

Give a `script` **and** `terms` and the run needs no LLM key at all: Edge TTS is free, and
footage comes from Pixabay.

## Secrets

- `PIXABAY_API_KEY` — required for the Pixabay footage source (our own key). Without it the
  run stops at the gate instead of rendering with empty or irrelevant footage.
- `GEMINI_API_KEY` — only needed when a run asks for a generated script or generated terms.

## Output

One artifact per run (`mpt-render-<run id>`): `video.mp4`, `subtitle.srt`, `audio.mp3`,
`sha256.txt`, `ffprobe.txt`, the render log, and `run.txt` recording the inputs. Nothing
leaves the runner.

## What this lab must never grow

- No publishing keys, no upload step, no cross-post config.
- No product or topic selection: the caller decides what the video is about.
- No links in the video or its description. Our links live in comments posted by our own
  machines, in our own order.
- No schedule. If a lane needs video on a clock, it belongs in that lane's own machine.
