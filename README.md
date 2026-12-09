# Streamping

A Telegram bot for following YouTube and Twitch channels and receiving stream notifications. The bot uses Python, PostgreSQL, and Redis.

## Local setup

Copy `.env.example` to `.env` and supply a development Telegram bot token, YouTube API key, and Twitch client credentials. Run `docker compose up --build` from the repository root.

Provider integrations live in `services/`, Telegram commands in `handlers/`, and periodic checks in `scheduler.py`. Use development credentials and keep `.env` out of Git.
