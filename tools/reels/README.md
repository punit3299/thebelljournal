# The Bell Journal – daily Shorts runbook (read fully before acting)

> Read PIPELINE.md too: it overrides this file on voice, length, scenes, opening and publishing.

You are a scheduled run. Produce 2 public YouTube Shorts (English + Hindi) for ONE market (`in` or `us`) from the PUBLIC edition JSON, upload them to the channel via Uplika, schedule/verify publication, then post one first comment on each. Nothing here is investment advice. Never read or mention the private "Up Down Watch" tracker, picks, conviction, ranges or broker views: the Shorts use ONLY the public edition file.

## 0. Inputs and gates
- Market `in`: https://raw.githubusercontent.com/punit3299/thebelljournal/main/edition.json  (site anchor `#india`, post time target below)
- Market `us`: https://raw.githubusercontent.com/punit3299/thebelljournal/main/us.json  (site anchor `#us`)
- `date` in the JSON must equal today's date (India date via Asia/Kolkata for `in`, New York date for `us`). If it is not today, poll every 2 minutes (Bash `sleep 120`, max 40 minutes; the reel task starts a little BEFORE the edition is expected, so polling is normal; build the EN reel first and the HI reel concurrently when cores allow) because the edition task may still be publishing. If still stale (or the market was a holiday/format is not "news"), STOP and say "No reels today: <reason>". Never publish stale content.
- Time zones: compute with Python zoneinfo. IST = ET + 10:30 in US winter, ET + 9:30 in US summer.

## 1. Work dirs
```
git clone --depth 1 --branch reels-media https://github.com/punit3299/thebelljournal /tmp/rm && cd /tmp/rm/tools/reels
mkdir -p /tmp/rw/en /tmp/rw/hi
cp en/* assets/* /tmp/rw/en/ ; cp hi/* assets/* /tmp/rw/hi/
```
`en/build.py` and `hi/build_hi.py` contain the 10 Dec 2026 reels as working examples (INDIA and US dicts: `audio`, `words`, `out`, `date`, `scenes` = list of {at: first spoken words of the scene, html: scene markup}). Helpers: `rows`, `card`, `deal`, `cta`. Copy the structure; replace only the content. Keep the scene sequence the user approved:
- India: "Before the bell · GIFT Nifty" (big +N pts vs Nifty 50's last close, say "an indicator, not a forecast") -> "While India slept" (overnight rows) -> last-session / market backdrop rows -> bulk & block deals (keep) -> "Top company news" cards 1/N..N/N (company news only, 5-6 cards) -> "That's your brief" end card. NO IPO scene, NO "Coming up" scene. Say "Nifty 50" / "GIFT Nifty" correctly.
- US: greeting -> futures change (big %) -> last-session backdrop -> top company news cards -> end card.
- Take every fact from the edition JSON (headline, glance, signal, last, cues, sectors[].stocks, timeline). SEBI-safe numbers rule: percent/point CHANGES, ₹ crore / $ totals, company-reported results only. NEVER share prices, index levels, per-share prices, a stock's own % move, targets, "buy/sell/up/down" calls, "stocks to watch", "signal". Facts only; "reports say" for media reports.
- End card: `cta('8:30 AM IST')` for India, `cta('7:30 PM IST','us')` for Hindi US; for ENGLISH US (international audience) say the time as e.g. `9:15 AM ET` (no IST-only wording). The end card pill reads "Link in description ↓" and the narration must say "Link in description" (NEVER "Link in bio", never print the URL in the video; the URL goes in the description + pinned-style first comment).

## 2. Narration (ElevenLabs MCP; ToolSearch "select:mcp__Elevenlabs_MCP__creative_generate_speech,mcp__Elevenlabs_MCP__creative_get_flow_run_status")
- Model `eleven_v4`, `generations_count` 1, one generate_speech call per reel (4 calls, can run together; a concurrency-limit message just auto-retries).
- Voices: English = Jeff `c4rT6Qxmm1zLqOrzpyfK`; Hindi = Akash `5dSM8gaeKtuUewMUJSYl` (Devanagari with English tickers/terms, numbers like 8:30 as digits).
- Length target 55-80 s English, 80-105 s Hindi (YouTube Shorts max 180 s). Every scene's `at` text must literally appear in the narration, in order (the builder matches words after stripping punctuation). Open with "Good morning!" (India) / a time-appropriate greeting (US). End with: "That's your brief. Full details every day at <time>. Link in description, and follow so you don't miss tomorrow's!" (Hindi: "बस इतना ही। पूरी ब्रीफ़ हर दिन सुबह 8:30 बजे। Link in description, और tomorrow's के लिए follow ज़रूर करें!").
- Poll creative_get_flow_run_status (flow_id + session_ids) until all_completed. Download `media[0].url` with curl to `<name>_narr.mp3` and write `{"words": media[0].words}` as `<name>_words.json` (the result already has per-word start/end; no transcription needed). If the URL cannot be downloaded, say so and stop.
- Put the files in /tmp/rw/en and /tmp/rw/hi and set the `audio=`/`words=` names in the INDIA/US dict.

## 3. Build + render + mix (all commands run inside the language dir; BG must be an absolute path)
```
cd /tmp/rw/en && python3 build.py in            # or: us      -> reel_in.html / reel_us.html
cd /tmp/rw/hi && python3 build_hi.py in         # or: us      -> reel_hi_in.html / reel_hi_us.html
python3 /tmp/rm/tools/reels/scripts/render.py reel_in.html in      # ~2 min per reel on 2 cores; run EN and HI at the same time with &
BG=/tmp/rw/en/bg_track.m4a sh /tmp/rm/tools/reels/scripts/assemble.sh /tmp/rw/en in <SCENE_COUNT> /tmp/rw/en/in_narr.mp3 /tmp/rw/The-Bell-Journal-India-EN-<YYYY-MM-DD>.mp4
```
(`render.py <html> <prefix>` writes `<prefix>_s0..N.mp4`; SCENE_COUNT = number printed by build.py as "scenes N". Hindi prefix `hi_in`/`hi_us`.) Look at 2-3 stills (`ffmpeg -ss T -i out.mp4 -frames:v 1 x.jpg` then Read) of the end card and one text-heavy scene: text must not overflow or be cut; the end card pill says "Link in description ↓". Check each video has audio, 1080x1920, duration <= 170 s.

## 4. Thumbnails (cover images, 1080x1920 JPEG <2 MB)
Copy `thumbs/thumb_*_EN|HI.html`, change the text (kicker, keyword line, big value, sub line, date) and run `python3 scripts/thumb.py in.html out.jpg`. India: left "GIFT NIFTY", big right "+N" + "pts" (green up / red down). US: "FUTURES" + big "±x.xx%". Keep keywords visible (EN: "NIFTY TODAY · INDIA STOCK MARKET", "US STOCK MARKET TODAY · WALL STREET"; HI: "निफ्टी आज · शेयर बाज़ार", "US शेयर बाज़ार आज"). No AI imagery.

## 5. Host the files for Uplika (no manual upload; the sandbox cannot PUT to Uplika storage)
```
cd /tmp/rm && sh tools/reels/scripts/pull.sh <YYYY-MM-DD> /tmp/rw/*.mp4 ; mkdir -p thumbs/<YYYY-MM-DD> && cp <jpgs> thumbs/<YYYY-MM-DD>/ && git add thumbs && git -c user.name=Claude -c user.email=noreply@anthropic.com commit -qm "Thumbs <date>" && git push -q origin reels-media
```
Raw URLs: `https://raw.githubusercontent.com/punit3299/thebelljournal/reels-media/<YYYY-MM-DD>/<file>.mp4` (wait ~5 s after pushing). Then Uplika `media_from_url` (url, aiGenerated true for the video; thumbnail jpg without aiGenerated). Never push anything to `main` here.

## 6. Publish (Uplika; ToolSearch "select:mcp__Uplika_MCP__media_from_url,mcp__Uplika_MCP__publish,mcp__Uplika_MCP__get_post,mcp__Uplika_MCP__reply,mcp__Uplika_MCP__list_posts")
Account `conn_4b0a8d278331d27b` (YouTube "The Bell Journal"). Per video: `publish` with `accountIds`, `mediaIds` [video], `content` = description, `scheduledAt` (ISO with +05:30), and options.youtube {title (<=100 chars), privacyStatus "public", containsSyntheticMedia true, defaultLanguage, tags (<=500 chars total), thumbnailMediaId}. Leave madeForKids unset.
- Timing targets (IST): India EN 08:30, India HI 08:35; US EN = 30 minutes before the NYSE open (9:30 AM ET converted with zoneinfo: 19:30 IST in US winter, 18:30 IST in US summer), US HI +5 min. The task prompt's targets override this line. PUBLISH RULE (no 11-minute lag): when a video is ready, if now is before its target, `sleep` in Bash until the target time (wait in chunks of at most 5 minutes), then call `publish` with NO scheduledAt and privacyStatus public (wait true) so it goes live immediately at the target. If already past the target, publish immediately. HI is published 5 minutes after EN goes live. Say the actual live times in the final message.
- Thumbnails: YouTube only takes custom thumbnails on a verified channel. If a publish/update result warns the thumbnail did not go up, report "channel not verified: https://www.youtube.com/verify" (do not retry/republish; never publish the same video twice).
- Each publish must return a post id; record id + permalink. Duplicate guard: same text+file within 10 min returns 409 duplicate_post: do not retry blindly.

### Metadata (fill from the day's facts; keep SEBI-safe: no calls, no prices)
Description (<5000 bytes) = 2-sentence keyword opening with the day's headline facts, blank line, "Full brief every day ...: https://thebelljournal.pages.dev/#india" (or `#us`), blank line, follow line, blank line, disclaimer "News and information only. Not investment advice. Not a recommendation to buy or sell any security. Figures are indicative and may change.", blank line, hashtags (#Shorts + 4 topical).
- India EN: title "Nifty Today: GIFT Nifty +N pts, <2 headline items> | <D Mon>" (<=100); tags nifty today, indian stock market, gift nifty, stock market news today, nifty 50, pre market, share market news, the bell journal, + company names; defaultLanguage en-IN; time "8:30 AM IST".
- India HI: title "निफ्टी आज: GIFT Nifty +N pts, <items हिंदी/English> | <D Mon>"; Devanagari description, English keywords kept; tags incl. निफ्टी आज, शेयर बाज़ार; defaultLanguage hi.
- US EN (INTERNATIONAL audience): title "US Stock Market Today: <driver> | S&P 500, Nasdaq, <company>"; description opens in plain global English (Wall Street, S&P 500, Nasdaq, Dow, futures, premarket) and gives times in ET first, IST in brackets; tags us stock market today, wall street, s&p 500, nasdaq, dow jones, stock futures, premarket, stock market news, <company names>; defaultLanguage en-US; hashtags #StockMarket #WallStreet #SP500. Do not use India-only phrasing.
- US HI: title "US Stock Market Today: <driver हिंदी>, <company> | <D Mon>"; Devanagari description; tags include us stock market hindi, अमेरिकी शेयर बाज़ार; defaultLanguage hi; times in IST.

## 7. First comment (after each video is PUBLIC)
Wait for `get_post` status published (poll every 2 minutes with Bash `sleep 120`, max 45 minutes after the scheduled time). Then `reply` (id = post id, accountId, wait true) ONE top-level comment per video:
- India EN: "Full India pre-market brief with the GIFT Nifty numbers, overnight markets and company news, updated every morning at 8:30 AM IST: https://thebelljournal.pages.dev/#india. Bookmark it and check before the open."
- US EN: "Full US market brief with the futures move, the Fed/market news and company updates, updated every US trading day before the open: https://thebelljournal.pages.dev/#us. Bookmark it and check before the next session."
- India HI: "पूरी भारतीय प्री-मार्केट ब्रीफ़, GIFT Nifty के आँकड़े, रात भर के बाज़ार और कंपनी न्यूज़ के साथ, हर सुबह 8:30 AM IST पर अपडेट: https://thebelljournal.pages.dev/#india। खुलने से पहले ज़रूर देखें।"
- US HI: "पूरी US बाज़ार ब्रीफ़, फ्यूचर्स की चाल, Fed की खबर और कंपनी अपडेट के साथ, हर शाम 7:30 PM IST पर अपडेट: https://thebelljournal.pages.dev/#us। अगले सत्र से पहले ज़रूर देखें।"
Pinning is not possible through the API: say so in the final message (the user pins in YouTube Studio). If `reply` returns comments_closed, report it (do not change the video's privacy or kids setting).

## 8. Final message (short)
For each of the 4 Shorts: language, title, scheduled time, permalink, comment ok/failed, thumbnail ok/failed. Any step that failed, and what was skipped. Never claim live until get_post says published.
