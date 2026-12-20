# YouTube research & download report

## Method
1. **Search** — YouTube searched (via yt-dlp *search only*, no downloading) in English, German and Russian-transliterated keyword sets for every entity in the narration: Vivos / Vivos xPoint / Vivos Indiana / Robert Vicino / Vivos Europa One / Rothenstein; luxury doomsday bunkers (Survival Condo, Larry Hall); billionaire bunkers New Zealand; Svalbard Global Seed Vault / Crop Trust / Longyearbyen; official Tourism New Zealand; disaster-prep industry news.
2. **Authenticity check** — every candidate was downloaded and inspected as a frame contact sheet; each used shot's first frame was checked again after cutting (147 shots). Shots that turned out to show the wrong thing (an interviewee instead of shelves, a flood instead of supplies, etc.) were replaced before rendering.
3. **Download** — every video was downloaded **through https://www.snapyt.app** exactly as requested: a headless browser opens snapyt.app, pastes the YouTube link, picks the best H.264 MP4 (1080p when offered and < 70 MB, else 720p/480p), and clicks *Download Video*. When the in-page download stalled, the snapyt.app "force download" link from the same page was tried. The video-only stream was taken because the original sound is not used. Script: `tools/snapyt_download.js`.
4. **Short clips** — `tools/build.py` cuts each shot with FFmpeg (frame-accurate, 1920×1080, muted) and records URL, channel, original and final timestamps.

## Downloaded via snapyt.app and USED
| # | YouTube URL | Channel | Quality |
|---|---|---|---|
| 1 | https://www.youtube.com/watch?v=FAlER88vKcY | Vivos Shelters | 1080p |
| 2 | https://www.youtube.com/watch?v=po2F5tWIaOY | Vivos Shelters (Travel Channel segment) | 1080p |
| 3 | https://www.youtube.com/watch?v=vOQuwOwuJwQ | Rapid City Journal | 1080p |
| 4 | https://www.youtube.com/watch?v=EL9YHcPF6O4 | Sachsen-Anhalt AKTUELL | 1080p |
| 5 | https://www.youtube.com/watch?v=LYNb6FMsFnc | CNN | 720p |
| 6 | https://www.youtube.com/watch?v=-Zp059cOMuk | Inside Edition | 720p |
| 7 | https://www.youtube.com/watch?v=hG1GEGi1e9U | Business Insider | 720p |
| 8 | https://www.youtube.com/watch?v=MMZ2oTl3JKc | Forbes | 720p |
| 9 | https://www.youtube.com/watch?v=xBUe86JeRFQ | CNBC Make It | 720p |
| 10 | https://www.youtube.com/watch?v=Dh1JZVjKUAo | VICE | 480p (only size < 70 MB) |
| 11 | https://www.youtube.com/watch?v=21owHjmGEnk | Crop Trust (ABC Australia report) | 1080p |
| 12 | https://www.youtube.com/watch?v=Atf_Af1q_5w | 100% Pure New Zealand | 1080p |
| 13 | https://www.youtube.com/watch?v=Y6doBVxZVAs | Business Insider | 720p |
| 14 | https://www.youtube.com/watch?v=oBgTlYR1BsE | Crop Trust | 1080p |

## Downloaded via snapyt.app but NOT used
| URL | Channel | Reason |
|---|---|---|
| https://www.youtube.com/watch?v=E6bEzs0aaK0 | 100% Pure New Zealand | pillar-boxed, other NZ footage sufficient |
| https://www.youtube.com/watch?v=B95Pem9XW7k | Motherboard | its usable Seed Vault shots carry burned-in captions; replaced by #11/#14 |

## snapyt.app download FAILED (2 attempts each, UI + force link)
| URL | Channel | What happened |
|---|---|---|
| https://www.youtube.com/watch?v=fWMrSWNwjP8 | NewsNation | 108 MB file; browser download cancelled, force link aborted |
| https://www.youtube.com/watch?v=QHw4AxJX5Wo | CNN (Seed Vault) | download never started within 150–240 s |
| https://www.youtube.com/watch?v=wGxpN4A63jM | Crop Trust | download cancelled |
| https://www.youtube.com/watch?v=vA10av4hOFs | AJ+ | download never started |
| https://www.youtube.com/watch?v=j0FJhLyyopA | JakeStanleyTravel | download never started |

No platform protection was bypassed; YouTube itself was not downloaded from directly.

## Rights
All used videos carry the Standard YouTube License. Downloading is outside YouTube's Terms of Service unless the owner allows it; use rests on fair use (see Fair_Use_Assessment.md). Attribution is shown on screen for every shot, in the end credits and in YouTube_Description_Sources.txt.
