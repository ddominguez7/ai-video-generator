# AI Video Generator

An automated short-form vertical video generator for TikTok, Reels, and YouTube Shorts built with OpenAI, Whisper, FFmpeg, and Docker.

This app takes a technical topic, generates a short retention-focused script, turns it into narration, creates animated subtitles, renders the final video on top of a vertical template, and exports a `metadata.txt` file ready for publishing.

It is designed around a simple operating flow:

1. define the topic
2. run the pipeline
3. receive the finished video plus ready-to-use publishing copy

> Created by **David Dominguez**.
>
> Public-facing branding suggestion: **Vibe coding by David Dominguez**.

---

## What this app does

For each topic listed in `data/topics.txt`, the system automatically generates:

- `script.txt` — the generated video script
- `speech.mp3` — AI narration audio
- `subtitles.srt` — standard subtitles
- `subtitles.ass` — animated short-form subtitles
- `final_video.mp4` — the rendered final video
- `metadata.txt` — ready-to-publish titles, descriptions, tags, and hashtags

The current workflow is optimized for:

- vertical videos of about **20 seconds**
- a base template of about **20 seconds**
- a strong hook in the first **2 seconds**
- short, informative, easy-to-consume language
- an ending designed to feel natural in a loop

---

## Current stack

### Infrastructure and runtime

- **Docker** for reproducible execution
- **Docker Compose** for simple pipeline execution
- **Python 3.11** as the main runtime

### Services and libraries used

- **OpenAI Responses API** for script generation
- **OpenAI TTS** for narration generation
- **OpenAI Whisper** for transcription and word-level timestamps
- **FFmpeg** for final video rendering
- **python-dotenv** for environment variable loading

### Content format

- vertical `1080x1920` output
- animated ASS subtitles with per-word emphasis
- automatic metadata for YouTube and TikTok

---

## Pipeline architecture

The project is modularized by stage.

### `scripts/pipeline.py`

Main orchestrator. It is responsible for:

- reading `data/topics.txt`
- validating environment variables and template availability
- executing each module in order
- creating one output folder per topic
- saving generated artifacts

### `scripts/script_generator.py`

Generates the script with OpenAI.

The prompt is currently optimized for this timing structure:

- `0–2s` → Hook
- `3–10s` → Main value
- `11–16s` → Strong insight / tip
- `17–20s` → Loop trigger

It also enforces:

- approximately `18–20s` duration
- around `40 to 55 words`
- short sentences
- high information density
- an ending connected to the opening

### `scripts/tts_generator.py`

Converts the script into MP3 narration using OpenAI TTS.

### `scripts/subtitle_generator.py`

Transcribes the audio using Whisper and produces:

- `.srt`
- `.ass`

The `.ass` subtitles currently use:

- larger text
- centered captions
- stronger outline for readability
- per-word animation for a short-form social style

### `scripts/video_renderer.py`

Renders the final video with FFmpeg by combining:

- `template/template.mp4`
- `speech.mp3`
- `subtitles.ass`

The template runs in **loop** using `-stream_loop -1`, and FFmpeg cuts the video when the audio ends using `-shortest`.

That means:

- if the audio is shorter than the template, the video ends with the audio
- if the audio is longer, the template loops automatically

### `scripts/metadata_generator.py`

Generates `metadata.txt` for each video with:

- primary YouTube title
- alternative title options
- recommended description
- SEO tags
- primary TikTok caption
- suggested hashtags
- hook ideas
- publishing notes

### `scripts/utils.py`

Utility functions for:

- topic slug generation
- directory creation
- topic file reading

---

## Project structure

```text
ai-video-generator/
├── docker-compose.yml
├── Dockerfile
├── README.md
├── requirements.txt
├── data/
│   └── topics.txt
├── output/
├── scripts/
│   ├── metadata_generator.py
│   ├── pipeline.py
│   ├── script_generator.py
│   ├── subtitle_generator.py
│   ├── tts_generator.py
│   ├── utils.py
│   └── video_renderer.py
└── template/
    └── template.mp4
```

---

## How to run locally

### Requirements

You need:

- Docker
- Docker Compose
- a valid OpenAI API key
- a vertical template video at `template/template.mp4`

### Minimal configuration

You can either export variables in your shell or create a `.env` file in the project root.

Example:

```bash
OPENAI_API_KEY=your_api_key
OPENAI_MODEL=gpt-4o-mini
SCRIPT_LANGUAGE=en
OPENAI_TTS_MODEL=gpt-4o-mini-tts
OPENAI_TTS_VOICE=alloy
WHISPER_MODEL=base
SUBTITLE_FONT_SIZE=56
```

### Define the topic

Edit `data/topics.txt` and leave one topic per line.

Example:

```text
What is Kubernetes?
```

### Run the pipeline

```bash
docker compose up --build
```

### Expected output

The output is written to `output/`.

Example:

```text
output/
└── 01_what_is_kubernetes/
    ├── final_video.mp4
    ├── metadata.txt
    ├── script.txt
    ├── speech.mp3
    ├── subtitles.ass
    └── subtitles.srt
```

---

## Recommended daily workflow

To operate this app manually day to day:

1. change the topic in `data/topics.txt`
2. run `docker compose up --build`
3. review `output/<topic>/final_video.mp4`
4. open `output/<topic>/metadata.txt`
5. publish it

For a clean and controlled flow, keep **one topic per run**.

---

## Available configuration

These are the environment variables currently supported by the project.

### `OPENAI_API_KEY`

Required API key for script and voice generation.

### `OPENAI_MODEL`

Model used for script generation.

Current default:

```text
gpt-4o-mini
```

### `SCRIPT_LANGUAGE`

Output language for the script.

Expected values:

- `en`
- `es`

### `OPENAI_TTS_MODEL`

Text-to-speech model.

Current default:

```text
gpt-4o-mini-tts
```

### `OPENAI_TTS_VOICE`

Voice used for narration.

Current default:

```text
alloy
```

### `WHISPER_MODEL`

Whisper model used for transcription.

Current default:

```text
base
```

### `SUBTITLE_FONT_SIZE`

Base font size for animated captions.

Current default:

```text
56
```

---

## What you can tune easily

### 1. Script style

File:

- `scripts/script_generator.py`

You can tune:

- hook aggressiveness
- technical vs simple tone
- total length
- narrative structure
- final CTA
- curiosity / virality level

### 2. Voice

Configurable through:

- `OPENAI_TTS_VOICE`
- `OPENAI_TTS_MODEL`

### 3. Subtitle look and feel

File:

- `scripts/subtitle_generator.py`

You can tune:

- font size
- vertical placement
- alignment
- outline and shadow
- per-word pop scale
- words per chunk

### 4. Video compression / quality

File:

- `scripts/video_renderer.py`

You can tune:

- `crf`
- `preset`
- audio bitrate
- resolution
- fps

### 5. Publishing metadata

File:

- `scripts/metadata_generator.py`

You can tune:

- title style
- caption tone
- niche-specific hashtags
- SEO description
- platform-specific CTA

---

## How looping works

The app already supports visual looping because `FFmpeg` uses:

```text
-stream_loop -1
```

And the render ends based on audio duration using:

```text
-shortest
```

The key part of a natural loop is not only FFmpeg, but also the writing itself.

That is why the script generator now tries to end with a line that connects back to the opening.

If you want even stronger looping behavior, keep improving:

- the final line so it completes the opening hook
- a 3- or 4-sentence structure max
- semantic continuity between the first and last line

---

## How to take it to automated production

Today the project is already suitable for **basic automation**, although it does not yet have its own API or orchestrator.

### Level 1 — Simple command-based automation

You can run it on a server or VPS with Docker and trigger runs on demand by changing `data/topics.txt` and starting the container.

Example automated flow:

1. receive a topic
2. write the topic into `data/topics.txt`
3. run `docker compose up --build`
4. collect `output/<topic>/final_video.mp4`
5. optionally upload it to a folder or object storage

### Level 2 — Internal API or job runner

If you want to simply say: **“create a video about this topic”**, the natural next step is to add a thin layer on top of the current pipeline.

Two recommended options:

#### Option A: Small API

Create a FastAPI service exposing something like:

- `POST /generate-video`

Payload:

```json
{
  "topic": "What is Terraform?",
  "language": "en"
}
```

The API could:

1. create a temporary folder or job folder
2. invoke the pipeline with that topic
3. wait for completion
4. return the output path or a result URL

#### Option B: Job queue

More robust for production.

Recommended stack:

- FastAPI or a webhook entrypoint
- Redis
- worker system such as Celery / RQ / Dramatiq
- S3-compatible storage
- a database for job history

Flow:

1. send a topic
2. enqueue a job
3. a worker runs the pipeline
4. upload results to storage
5. return the video link plus metadata

### Level 3 — Fully automated production system

If you want to run this as a continuous content system, the recommended setup is:

- **API** to create jobs
- **worker** to render videos
- **storage** for output artifacts
- **database** for audit and tracking
- **scheduler** for planned generation
- **simple dashboard** to trigger and review jobs

---

## Recommended production architecture

A simple and realistic architecture would look like this:

```text
User / Admin
   ↓
FastAPI / Webhook
   ↓
Redis Queue
   ↓
Video Worker (Docker)
   ↓
Artifacts: S3 / local shared storage
   ↓
Optional publish step / dashboard
```

### Suggested components

- **API Layer**: FastAPI
- **Queue**: Redis
- **Workers**: Docker containers
- **Storage**: S3, MinIO, or shared persistent disk
- **Observability**: structured logs plus basic metrics
- **Secrets**: environment variables or a secret manager

---

## What is still missing for a “one-click” production workflow

The core already generates the video. What is still missing for a true “make a video about X” workflow without touching files manually is:

- an endpoint or CLI that accepts the topic directly
- removing manual dependence on `data/topics.txt`
- job IDs for each execution
- output storage
- better concurrency handling
- retry handling
- explicit job states such as `queued`, `running`, `done`, and `failed`

This can be added without changing the heart of the pipeline.

---

## Recommended deployment path

### Simple option

A server with Docker and a persistent volume.

Good for:

- personal use
- early validation
- a small number of videos per day

### Semi-production option

A VM or cloud instance with:

- Docker
- Redis
- a dedicated worker
- persistent storage

Good for:

- daily automation
- multiple videos per day
- remote execution

### More robust option

Separate containers for:

- API
- worker
- queue
- storage

Good for:

- scaling runs
- separating responsibilities
- real observability

---

## Security and operations

### Secrets

Never hardcode:

- `OPENAI_API_KEY`

Use:

- local `.env` in development
- environment variables in servers
- a secret manager in cloud deployments

### Logs

The pipeline already prints stage-by-stage progress.

In production, you should also add:

- logs per job
- timings per stage
- minimal topic payload logging
- module-level error tracking

### Persistence

Locally, `output/` is mounted as a volume.

In production, it is better to move artifacts to:

- S3
- MinIO
- cloud object storage
- shared persistent disk

---

## Troubleshooting

### 1. Missing `OPENAI_API_KEY`

Symptoms:

- authentication error or early exit

Fix:

- export the variable
- validate `.env`

### 2. Missing `template/template.mp4`

Symptoms:

- render failure

Fix:

- add a valid readable template file

### 3. Slow subtitle generation

Symptoms:

- first run takes longer than expected

Reason:

- Whisper downloads / initializes assets on the first execution

### 4. The video does not feel like a true loop

Reason:

- the issue is usually the script, not FFmpeg

Fix:

- strengthen the loop trigger in `scripts/script_generator.py`

### 5. Subtitle text is too large or too small

Fix:

- adjust `SUBTITLE_FONT_SIZE`
- tweak styles in `scripts/subtitle_generator.py`

---

## Recommended roadmap

High-impact next steps:

1. add a CLI to pass a topic without editing a file
2. add an HTTP API to generate videos by request
3. add a job queue
4. upload results automatically to storage
5. add automatic publishing per platform
6. store execution history
7. support multiple templates
8. add background music and overlays

---

## Example daily operation

Simple case:

1. edit `data/topics.txt`
2. set `What is Terraform?`
3. run:

```bash
docker compose up --build
```

4. review:

- `output/01_what_is_terraform/final_video.mp4`
- `output/01_what_is_terraform/metadata.txt`

5. publish to TikTok / Reels / Shorts

---

## Current project status

The project currently supports:

- Docker-based execution
- short scripts optimized for 20 seconds
- loop-friendly template rendering
- automatically generated voice
- large centered animated subtitles
- automatic metadata per video
- output ready for publishing

It does not yet directly support:

- an API that receives topics by request
- a job queue
- automatic upload to storage
- automatic social publishing
- an admin panel

---

## Suggested next step

If you want to turn this into a tool where you simply say:

**“create a video about this topic”**

my recommendation is that the next actual deliverable should be one of these:

### Option 1

Add a **CLI** like:

```bash
python scripts/pipeline.py --topic "What is Terraform?"
```

### Option 2

Add an **API** like:

```http
POST /generate-video
```

The CLI is the fastest path.
The API is the most scalable path.

If you want, I can implement the next step directly on top of this project.

---

## License & ownership

This repository is published under the MIT License. See the `LICENSE` file in the project root for the full license text.

Author and attribution:

- Created by **David Dominguez**
- Public-facing branding suggestion: **Vibe coding by David Dominguez**

When publishing or redistributing derived works, please keep the attribution above and leave the `LICENSE` file in the repository.

Security reminder
-----------------

Do not commit API keys, secrets, or other credentials to this repository. If you find a secret in the git history, rotate the affected credentials immediately and consider removing them from the history using a tool such as `git-filter-repo` or `bfg`.

If you want, I can prepare a short script and step-by-step commands to safely scrub secrets from the git history and force-push the rewritten history to the remote.

