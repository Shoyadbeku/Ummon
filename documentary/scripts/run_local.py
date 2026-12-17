"""Runs the full pipeline from the command line (no web server).

    python3 -m scripts.run_local voice.mp3 [--script matn.txt] [--aspect 9:16] [--model large-v3]
"""

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app import pipeline  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio")
    ap.add_argument("--script", help="text file with the narration script (optional)")
    ap.add_argument("--aspect", default="9:16", choices=["9:16", "16:9"])
    ap.add_argument("--model", default=os.environ.get("WHISPER_MODEL", "large-v3"))
    ap.add_argument("--words", help="reuse word timings from a JSON file (skips Whisper)")
    a = ap.parse_args()
    opts = {"aspect": a.aspect, "whisper_model": a.model,
            "script": open(a.script).read() if a.script else ""}
    job = pipeline.Job.create(a.audio, os.path.basename(a.audio), opts)
    if a.words:
        words = json.load(open(a.words))
        job.set(words=words, transcript=" ".join(w["w"] for w in words))
    job.run()
    print(json.dumps({"job": job.id, "status": job.state["status"], "outputs": job.state.get("outputs"),
                      "dir": job.dir}, indent=1))


if __name__ == "__main__":
    main()
