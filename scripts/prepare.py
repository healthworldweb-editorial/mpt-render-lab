#!/usr/bin/env python3
"""Write mpt/config.toml for one render-lab run, then assert the safety gates.

Inputs come from the workflow environment, never from a committed file:
  LAB_VIDEO_SOURCE   local | pixabay
  PIXABAY_API_KEY    required when the source is pixabay
  GEMINI_API_KEY     required only when the run asks for a generated script/terms
  LAB_NEEDS_LLM      "1" when script or terms must be generated

Exit codes: 0 ok, 2 a gate failed (the run must not render).
"""
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "config" / "render.toml"
MPT_DIR = pathlib.Path(os.environ.get("LAB_MPT_DIR", "mpt"))
TARGET = MPT_DIR / "config.toml"              # written inside the MPT checkout


def fail(msg):
    print("GATE FAIL: " + msg, flush=True)
    sys.exit(2)


def main():
    source = os.environ.get("LAB_VIDEO_SOURCE", "pixabay").strip().lower()
    if source not in ("local", "pixabay"):
        fail("video source %r is not allowed in this lab (local or pixabay only)" % source)

    pixabay = os.environ.get("PIXABAY_API_KEY", "").strip()
    gemini = os.environ.get("GEMINI_API_KEY", "").strip()
    needs_llm = os.environ.get("LAB_NEEDS_LLM", "") == "1"

    if source == "pixabay" and not pixabay:
        fail("pixabay source needs PIXABAY_API_KEY in this repo's secrets - "
             "refusing to render with irrelevant or empty footage")
    if needs_llm and not gemini:
        fail("this run asked for a generated script or terms but GEMINI_API_KEY is not set")

    text = TEMPLATE.read_text(encoding="utf-8")
    text = (text.replace("__VIDEO_SOURCE__", source)
                .replace("__PIXABAY_API_KEY__", pixabay)
                .replace("__GEMINI_API_KEY__", gemini))
    TARGET.write_text(text, encoding="utf-8")

    # Read the file back and prove the publishing gate is closed, rather than
    # trusting the template.
    import tomllib  # stdlib on 3.11+: no dependency on the MPT venv here
    cfg = tomllib.loads(TARGET.read_text(encoding="utf-8"))
    app = cfg.get("app", {})
    if app.get("upload_post_enabled") is not False:
        fail("upload_post_enabled is not false in the generated config")
    if app.get("upload_post_auto_upload") is not False:
        fail("upload_post_auto_upload is not false in the generated config")
    if app.get("upload_post_platforms"):
        fail("upload_post_platforms is not empty in the generated config")

    print("config written: %s (video_source=%s llm_provider=%s publishing=off)"
          % (TARGET.resolve(), app.get("video_source"), app.get("llm_provider")), flush=True)


if __name__ == "__main__":
    main()
