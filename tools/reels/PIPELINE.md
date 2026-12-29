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
   end_card(title, sub): narration ends "Full brief: link on our channel page." Hindi: "पूरी ब्रीफ का link हमारे channel page पर है।" Nothing after it. NEVER say or show "link in description": links in Shorts descriptions and comments are not clickable.
5. Different look every day: the builder picks one of 5 looks from the date (EN and HI differ). Do not set look=. Vary the hook wording, and do not open with the same company or index two days running when another story is as big.
6. Voice: trim silence before the first word, before align.py:
   ffmpeg -y -i narr_raw.wav -af "silenceremove=start_periods=1:start_threshold=-40dB:start_silence=0.05" narr.wav
7. Title and thumbnail lead with the same fact as the hook. On channel pages YouTube crops the thumbnail to about 2:3, cutting 150 px from the top and bottom: keep all thumbnail text between y=190 and y=1730.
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
Add --comment "<text>" to post the first comment as the channel (pinning is not needed). If it fails, do not retry; put the text in the final message.

## Metadata (replaces README titles/descriptions/comments; revised 29 Dec 2026 from channel data and YouTube autocomplete)
Facts only from the public edition JSON. No buy/sell/hold, targets, tips, predictions, share prices, index levels or broker names (GIFT Nifty points change is allowed). Never use "live", "prediction" or "kaisa rahega" to catch searches: the videos do not offer that.

### Title
Most views come from the Shorts feed, so the news comes FIRST and one real search phrase second. Aim for 60 characters, max 70; news readable in the first 40. No hashtags, no emoji, no all-caps. Must match the spoken hook.
- India EN: "<news with company/number> | Share Market News Today"
- US EN:    "<news with company/number> | Stock Market Today"
- India HI: "<Hindi hook> | Share Market News Today" (every other day end with "Aaj Ka Share Market")
- US HI:    "<Hindi hook> | US Market News Today"
Example: "10-Year Yield Tops 5% | Stock Market Today". Add ", <D Mon>" only if the title stays within 60 characters.
Hindi: hook in Devanagari with company, index and finance terms in English; बाजार without the dot; no mixed scripts inside one word.

### Description (about 60-120 words, natural sentences, no keyword lists)
1. One sentence: search phrase + full date + the hook fact. EN India: "Share market news today, 30 December 2026: ...". EN US: "Stock market today, 30 December 2026: ...". Hindi: Devanagari sentence that contains "share market news today" or "US market news today".
2. One or two sentences naming the other stories and companies in this video only.
3. "Full brief and sources: thebelljournal.pages.dev (tap our channel name for the link)". Hindi: "पूरी ब्रीफ और सोर्स: thebelljournal.pages.dev (link के लिए channel name पर tap करें)".
4. EN: "Hindi channel: @TheBellJournalHindi". HI: "English channel: @TheBellJournal".
5. Disclaimer. EN India: "News only. Not investment advice. Not a recommendation to buy or sell any security. Consult a SEBI-registered investment adviser before making any investment decision." US EN: "licensed financial adviser" instead. HI: "सिर्फ खबर। निवेश सलाह नहीं। निवेश से पहले SEBI-रजिस्टर्ड निवेश सलाहकार से सलाह लें।"
6. Last line, exactly 3 hashtags (YouTube shows at most 3 by the title), the company or topic of the hook first:
   India EN "#<Company> #ShareMarket #Nifty50"; US EN "#<Company> #StockMarket #WallStreet"; India HI "#<Company> #ShareMarket #शेयरबाजार"; US HI "#<Company> #USMarket #शेयरबाजार". If the hook has no company use its topic (#TreasuryYield, #GiftNifty). Do not add #Shorts.
US EN is for an international audience: ET first, no India-only wording.

### Tags (minor effect; 8-12, under 300 characters, only what the video is about)
- India EN: share market news today, share market today, stock market news today, nifty 50, the bell journal + companies (add gift nifty today only if it is in the video)
- US EN: stock market today, stock market news today, us stock market today, wall street, the bell journal + companies
- India HI: share market news today, aaj ka share market, stock market news hindi, शेयर बाजार, the bell journal hindi + companies
- US HI: us market news today, us market today, us stock market hindi, अमेरिकी शेयर बाजार, the bell journal hindi + companies

### First comment
One specific, neutral question about today's hook that a viewer can answer in a few words, in the video's language, then "News only, not investment advice." No URL (not clickable, looks like spam), no "comment below", and never ask whether to buy or sell or where a price will go. Different wording each day.
