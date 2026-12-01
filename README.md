# Sukuna X Music — modular project

This fresh project uses the file layout shown in your screenshots.

## Files
- `app.py` — starts the bot and registers group commands
- `assistant_join.py` — assistant-account readiness helper
- `botstate.py` — in-memory queue and playback state
- `client.py` — PyTgCalls client
- `clients.py` — Pyrogram bot and assistant clients
- `config.py` — environment configuration
- `db.py` — placeholder for optional database integration
- `generate_session.py` — creates the assistant user session locally
- `helpers.py` — force-channel membership checks
- `music_queue.py` — queue functions
- `nowplaying.py` — current playback state helpers
- `play.py` — `/play` and `/radio`
- `progress.py` — status message helper
- `youtube.py` — audio search/download helper
- `requirements.txt` — dependencies
- `sample.env` — environment-variable template
- `Dockerfile` — Render container
- `README.md` — setup guide

## Environment variables
Copy `sample.env` to `.env` locally and fill in your own values. On Render,
enter the same variables in the service Environment page.

Required: `API_ID`, `API_HASH`, `BOT_TOKEN`, `STRING_SESSION`.
Optional: `OWNER_ID`, `STREAM_URL`, `FORCE_CHANNEL`, `CHANNEL_LINK`.

## Render deployment
1. Upload all project files to a GitHub repository.
2. Create a Render **Background Worker** using the Docker runtime.
3. Use the included `Dockerfile`.
4. Add environment variables from `sample.env`.
5. Deploy. No web port is required.

## Telegram setup
1. Create the bot with BotFather and get API credentials.
2. Generate `STRING_SESSION` locally with `generate_session.py`.
3. Add the bot and assistant user account to your group.
4. Add the bot as an administrator in `@youcanplaymusicbyurchoice` so it can check channel membership.
5. Start a group voice chat before `/play` or `/radio`.

## Commands
`/play <song name>`, `/radio`, `/skip`, `/pause`, `/resume`, `/stop`,
`/queue`, `/shuffle`, `/clear`, `/volume <1-200>`, `/help`.

Owner displayed by the bot: `@kingofcursesX`.

## Notes
- `STREAM_URL` must be a direct audio stream URL supported by FFmpeg; it is blank
  in `sample.env` because no actual URL was supplied.
- `sample.env` contains placeholders, not working credentials.
- Use audio you have permission to stream and comply with the source platform's terms.
- This is a modular starter project. Test in a private group. PyTgCalls and
  media-source compatibility can change; live playback and Render deployment
  have not been verified here.
