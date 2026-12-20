# Quality Report — "Milliarderlarning qiyomat bunkerlari" (bunker documentary)

All figures below come from running the checks on the delivered `Final_YouTube_Video_16x9.mp4`. Nothing here is estimated.

## 1. Technical format (ffprobe)
| Check | Required | Measured | Result |
|---|---|---|---|
| Resolution | 1920×1080, 16:9 | 1920×1080 | ✅ |
| Video codec | H.264 | h264, High profile, yuv420p | ✅ |
| Frame rate | — | 30 fps, 17 829 frames | ✅ |
| Audio codec | AAC | AAC 48 kHz, 192 kb/s | ✅ |
| Duration | = voiceover (9:54) | 594.30 s (voice 594.27 s) | ✅ |
| File size | small (crf 25, maxrate 3M) | 136 MB, ≈1.8 Mb/s | ✅ |
| Fast start | for YouTube upload | `+faststart` | ✅ |

## 2. Audio
- **Voice**: the original voice only, with no words cut, added or regenerated. The voice chain is restoration only: `highpass 70 Hz → afftdn (noise reduction) → de-esser → +2 dB presence at 3 kHz → compressor 3:1 → loudnorm`.
- **Music**: an original synthesized ambient bed (`tools/synth_audio.py`), no licensed tracks. Ducked to 0.11 under the voice, 0.22 in the opening and swelling to 0.3 at the outro.
- **SFX**: original synthesized whooshes, impact, riser and tick, placed on cuts and graphics.
- **Loudness (EBU R128, whole file)**: Integrated **−15.1 LUFS**, LRA 2.2 LU, true peak **−2.2 dBFS**. YouTube normalizes to about −14 LUFS, so nothing gets turned down noticeably and nothing clips.
- **No source audio** from any YouTube video is used.

## 3. Picture / editorial QC
- **Contact sheet** of the whole film, one frame every 10 s, reviewed by eye.
- **First frame of every one of the 147 cut clips** inspected individually after cutting.
  - Shots that did not show what the narration describes were replaced before rendering, for example:
    - a CNBC interviewee where empty shelves were needed
    - a flood shot where food supplies were needed
    - a TV-show logo
    - blurred frames
    - a rafting shot where New Zealand landscape was needed
    - a Motherboard shot with burned-in captions
- **Black / empty-frame scan** (`blackdetect d=0.5 pix_th=0.08`):
  - The first full render had empty stretches at 315.1–317.7 s (dark backdrop before the first card) and 515.4–519.9 s (split screen hidden until the first label). Both were fixed and re-rendered.
  - What remains is 10.50–11.03 s and 315.1–315.6 s, both ≈0.5 s card-entrance fades on the dark graphic background. This is intended, not a black hole.
- **Authenticity**:
  - Every clip shows a place, organisation or event named in the narration: Vivos xPoint, Vivos Indiana, Vivos Europa One, Survival Condo (Kansas), Atlas Survival Shelters, New Zealand / Queenstown, Svalbard Global Seed Vault.
  - No unrelated stock footage and no stand-in people.
  - No billionaire is named in the audio, so no billionaire's face is shown.
- **Hypothetical passages** use original motion graphics, not footage presented as if it were the event: societal collapse, weeks in a bunker, money vs. survival.
- **Archive shots are labelled as archive**, for example "Arxiv: 2020-yil, AQSh" (2020 empty shelves) and "Arxiv: birja inqirozi".
- **Map**: original globe animation from Natural Earth (public domain), credited on screen.

## 4. Attribution
- Every shot carries an on-screen "Manba: <channel> / YouTube" label for its whole duration. Consecutive shots from the same source share one label.
- End credits "VIDEO MANBALARI" list all 14 sources.
- `YouTube_Description_Sources.txt` gives ready-to-paste links with timestamps.
- `YouTube_Footage_Sources.csv` and `Authentic_Media_Sources.csv` give every shot's URL and its original and final timestamps.

## 5. Subtitles
- `Subtitles.srt`: 144 cues, manually corrected Uzbek Latin script, timed to the voice.
- Delivered as a **separate file and not burned in**, per the channel's standing style rule (no burned-in subtitles). Upload it to YouTube as a caption track.

## 6. Production issues met (honest log)
- **First render**: a single-pass full render was killed by the system at frame 13 869 (compositor out of memory). The film was re-rendered in 4 chunks plus a separate audio pass (`tools/render_chunks.sh`) and joined without re-encoding before the final compression.
- **Downloads**: 5 snapyt.app downloads failed and were not replaced by any other download method. See `YouTube_Download_Report.md`.
- **Transcription**: Whisper large-v3 output was hand-corrected. Proper names (Vivos, Rothenstein, Svalbard, Queenstown) were checked against the sources.

## 7. Known limitations / risks
- **Fair use is an assessment, not legal advice.** All sources are under the Standard YouTube License. The largest share taken from one video is the Crop Trust / ABC Australia Seed Vault report: 67.7 s out of 2.7 min (41 %), which is the highest risk item. Details are in `Fair_Use_Assessment.md`.
- **Vivos Europa One interiors** exist publicly only as Vivos concept renders. Where used, they come from the official Vivos promo. See `Missing_Authentic_Footage.md`.
- **Content ID**: CNN, Inside Edition, Business Insider and Travel Channel material may still trigger automated claims even with short, transformed, attributed clips.
- **No burned-in titles** beyond source labels, factual lower-thirds and infographics, per the standing style rule.
