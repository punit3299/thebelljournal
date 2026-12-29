# Current daily pipeline (from 29 Dec 2026). Where README.md differs, THIS FILE WINS.
README sections 2 (ElevenLabs), 5, 6 publish step (Uplika) and 7 (posting comments) are replaced. No ElevenLabs, no Porter, no Uplika.

## Where things run
- Cloud sandbox: script, timing, render, thumbnails (as README sections 1, 3, 4).
- User's Mac, folder /Users/punitraj/free-voice, via mcp__remote-devices__ tools: voice (voice.py) and YouTube upload (yt_upload.py). In device_bash the folder is $HOME/mnt/free-voice.
- Never read, print, copy or stage key.txt, yt_client.json or yt_token.json. Never delete anything on the Mac or on YouTube.

## First step of every run
Call get_device_info. If the Mac or the folder is unreachable, stop: "No reels today: Mac unreachable".

## Format rules (from 30 Dec 2026; these override README's length, greeting, scene sequence and end line)
The old format lost about two thirds of viewers early. Every Short, India and US, English and Hindi:
1. Length 25-35 s (hard max 40). Script about 65-80 words English, 65-85 words Hindi. If the voice comes back over 40 s, cut a story and redo that voice ONCE; if still over, publish anyway and report it.
2. NO greeting. The first spoken words are the day's biggest news fact, with its number or company name in the first sentence (builder stops on Hello / Good morning / Namaste). State it plainly: no hype, no question that the video does not answer, no prediction.
   The Hindi script covers the same stories but is written fresh in natural spoken Hindi with its own opening line, not translated line by line.
3. Only 2-3 stories in total, including the opening one. Pick the most widely known company or the largest figure; skip money-flow tables, bulk deals and overnight rows unless one of them IS the biggest story. The rest stays on the website.
4. Scenes: (a) hook, (b) 1-2 card(...) scenes, counters "1 / 2" style, (c) end_card(...), 2-4 s.
   hook(kick, title, value, sub, d): value = the number that is spoken first, d = 'up' | 'dn' | 'nu'; everything in this scene is visible on frame 1. Title at most 3 short words per line, 2 lines; sub at most 2 lines. For an index-futures number, sub must say "an indicator, not a forecast".
   end_card(title, sub): narration ends "Full brief: link in description." Hindi: "पूरी ब्रीफ का link description में है।" Nothing after it.
5. Different look every day: the builder picks one of 5 looks from the date (EN and HI differ). Do not set look=. Vary the hook wording, and do not open with the same company or index two days running when another story is as big.
6. Voice: trim silence before the first word, before align.py:
   ffmpeg -y -i narr_raw.wav -af "silenceremove=start_periods=1:start_threshold=-40dB:start_silence=0.05" narr.wav
7. Title and thumbnail lead with the same fact as the hook.
Check frame 0 of each finished video (ffmpeg -ss 0 -frames:v 1): the headline and number must be readable and not cut off.

## Narration (replaces README section 2)
1. Write narr_<market>_<en|hi>.txt (content per the Format rules above). Write figures in the spoken script the way they should be said.
2. Put it under /mnt/user-data/outputs/, device_commit_files it to the Mac folder, then in device_bash:
   cd $HOME/mnt/free-voice && python3 voice.py --file narr_in_en.txt --voice Charon --style "Energetic, clear news presenter" --out narr_in_en.wav
   One call per language (free tier: about 10 per model per day). Do not retry in a loop.
3. device_stage_files the wav back, copy it into /tmp/rw/<lang>/, convert to mp3 with ffmpeg for build/assemble.
4. Make pairs.json = [[spoken, shown], ...] in short phrases covering the whole script, then:
   python3 /tmp/rm/tools/reels/scripts/align.py narr.wav pairs.json words.json
   Scene "at" and "@{word}" markers must match words in the SHOWN text.

## Check before publishing
ffprobe (1080x1920, has audio, under 170 s); look at a contact sheet of stills: captions match the scenes, nothing cut off.

## Publish (replaces README sections 5-6)
Put mp4, thumbnail jpg and desc_<lang>.txt under /mnt/user-data/outputs/, device_commit_files them to the Mac folder, then one call per video with timeout_ms 180000:
   python3 yt_upload.py --channel <en|hi> --file F.mp4 --title "..." --description-file desc_en.txt --tags "a,b" --thumbnail T.jpg --privacy public --key <YYYY-MM-DD>_<in|us>_<EN|HI>
Two channels (from 30 Dec 2026): English videos ALWAYS --channel en (The Bell Journal, @TheBellJournal); Hindi videos ALWAYS --channel hi (The Bell Journal Hindi, @TheBellJournalHindi). Never upload a language to the other channel, not even as a fallback. The script checks the channel and stops on a mismatch.
Before making the videos run: python3 yt_upload.py --channel en --check ; python3 yt_upload.py --channel hi --check
If one channel fails the check, make and publish only the other language and say so first in the final message.
--key blocks a second upload of the same video. If an upload fails or times out, do NOT re-run it unless you have confirmed it did not reach YouTube; report the exact error. "privacy=private" in the output must be reported.
Comments are not posted: list both comment texts in the final message.

## Metadata (replaces README titles/descriptions/comments)
Facts only from the public edition JSON. No buy/sell/hold, targets, tips, share prices, index levels or broker names (GIFT Nifty points change is allowed). Check title, description, tags and comment for these.
Titles: aim <=70 chars (max 100), date "<D Mon>" last, a news fact or question.
- India EN "Nifty & Sensex Today: <news> | <D Mon>"; India HI "Share Market Today: <Hindi hook> | Nifty, Sensex | <D Mon>"
- US EN "US Stock Market Today: <news> | <D Mon>"; US HI "US Stock Market Today: <Hindi hook> | Nasdaq, S&P 500 | <D Mon>"
Hindi: English search phrase first, then Devanagari; company/index/finance terms in English; spell बाजार without the dot; no mixed scripts inside a word.
Description: line 1 = keyword sentence with date and top headline; blank; "Full brief and sources: https://thebelljournal.pages.dev/#india" (or #us); blank; schedule line (India 8:30 AM IST | US 9:00 AM ET, give IST too via zoneinfo) and, in English videos, "Subscribe for daily stock market news. Hindi channel: https://www.youtube.com/@TheBellJournalHindi"; in Hindi videos, "रोज की शेयर बाजार खबरों के लिए सब्सक्राइब करें। English channel: https://www.youtube.com/@TheBellJournal"; blank; "News only. Not investment advice. Not a recommendation to buy or sell any security. Consult a SEBI-registered investment adviser before making any investment decision." (US EN: "licensed financial adviser"); blank; hashtags: #Shorts plus #Nifty #Sensex #IndianStockMarket #ShareMarketToday (India) or #USStockMarket #Nasdaq #SP500 #WallStreet (US). Hindi descriptions are in Devanagari, add one Roman Hinglish line and #शेयरबाजार.
US EN is for an international audience: ET first, no India-only wording.
Tags: <=500 chars: market keywords (EN or Hindi as fits), "the bell journal", company names.
Comment text: full-brief link + "News only, not investment advice" + "Which headline matters most to you today?" in the video's language.
