# RHP Discord Command Center — GitHub Actions setup

## What this implementation does

This repository is a static GitHub Pages website. GitHub Actions provides the server-side execution for scheduled content generation and a manually triggered, single-message Discord publisher.

- At **00:00 UTC every day**, the draft workflow requests exactly 100 educational post drafts from an OpenAI-compatible AI API.
- It validates the response and opens or updates a pull request containing the JSON drafts under `content/discord-drafts/`.
- A human reviews the drafts. No generated content is automatically sent to Discord.
- A separate manual workflow publishes **one** reviewed message to **one** numeric channel ID per run.
- The publisher disables all Discord mentions and retries a limited number of times when Discord returns a rate limit response.

This is intentionally not a persistent Discord gateway bot. GitHub Actions jobs are short-lived and do not provide an always-on bot connection, OAuth dashboard sessions, or live analytics.

## Configure AI draft generation

In the GitHub repository, open **Settings → Secrets and variables → Actions**.

1. Add repository secret `AI_API_KEY` with an API key from your chosen AI provider.
2. Optionally add repository variable `AI_BASE_URL`. It must be an OpenAI-compatible chat-completions API base URL. The default is `https://api.openai.com/v1`.
3. Optionally add repository variable `AI_MODEL`. The default is `gpt-4o-mini`; choose a model enabled for your provider account.
4. In **Settings → Actions → General**, enable **Allow GitHub Actions to create and approve pull requests** if it is not already enabled; the workflow uses a narrowly scoped `GITHUB_TOKEN` to open/update the draft-review PR.
5. Open **Actions → Discord - Generate Daily Content Drafts → Run workflow** to test. The workflow also runs daily at 00:00 UTC. If `AI_API_KEY` is absent, the workflow safely skips generation with a warning.

The API key is read only by the server-side GitHub Actions runner. Do not put it in HTML, JavaScript, a committed configuration file, an issue, or a pull request. Provider API usage may incur charges; check the provider's pricing and usage limits before enabling the schedule.

If the AI provider does not support the OpenAI-compatible `/chat/completions` API and JSON response format, its adapter must be implemented before use.

## Configure the Discord bot

1. Create an application and bot in the [Discord Developer Portal](https://discord.com/developers/applications).
2. Invite the bot only to servers you own or where an administrator has explicitly authorized it.
3. Grant only the permissions required in the target channel, normally **View Channel** and **Send Messages**. Add **Embed Links** only if a future feature needs embeds.
4. Enable Developer Mode in Discord, then copy the ID of the specific channel where the bot is permitted to post.
5. In GitHub **Settings → Secrets and variables → Actions → Secrets**, add repository secret `DISCORD_BOT_TOKEN`.
6. Never paste the token into the dashboard, chat, source code, GitHub variables, or a commit. If it is exposed, reset it immediately in the Developer Portal.

## Publish one reviewed message

1. Review the generated content-review pull request and select one suitable message.
2. Open **Actions → Discord - Publish One Approved Message → Run workflow**.
3. Enter the authorized channel ID and the reviewed message (maximum 2,000 characters).
4. Run the workflow and inspect its log for the Discord API result.

This workflow sends one message to one channel per manual run. It does not scrape Discord servers, post to unrelated communities, send unsolicited DMs, mass-mention users, or attempt to bypass Discord rate limits. Follow each server's rules and Discord's Developer Terms and Community Guidelines.

## Current limitations

- The static dashboard cannot securely store secrets or directly invoke a privileged workflow. Use the GitHub Actions interface to run the workflows.
- GitHub Actions is not an always-on bot host. Features such as live server discovery, Discord OAuth, interactive dashboard analytics, and persistent queues require a separate backend service.
- Drafts are AI-assisted suggestions, not verified security advice. Review facts, links, local reporting guidance, and brand suitability before publishing.
- The daily schedule is UTC and may be delayed by GitHub Actions scheduling load.
- No workflow can post unless the relevant repository secrets are configured and the bot has permission in the selected channel.
