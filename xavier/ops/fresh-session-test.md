# Fresh-session capability test

Run: 2026-12-25, in a new scheduled session. Read-only checks; nothing was posted, followed or changed on any site or account.

| # | Check | Result | Detail |
|---|---|---|---|
| 1 | Clone `Agent-Operations` and read `xavier/OPERATING-LOOP.md` | Yes | The repo was not attached at start. `add_repo` with push access worked, then clone and read worked. |
| 2 | Buffer tools, `list_channels` | Yes | Tools load via ToolSearch. Two channels returned, both connected and unlocked: XavierDataLabs (X/Twitter) and oddly.useful.stuff (TikTok). No Bluesky channel. |
| 3a | Claude in Chrome tools available | Yes | Tools load via ToolSearch, and `tabs_context_mcp` answered without an error. |
| 3b | bsky.app tab listed | No | No tabs were listed, because a new session starts without a tab group. See the text below. |
| 4 | Memory tools, read `/channel_private/MEMORY.md` | Yes | Read in full. |

Text returned by `tabs_context_mcp` (called without `createIfEmpty`):

> This session has no tab group of its own. Any tabs opened earlier in this conversation may still be open in Chrome, in a group this session cannot see or control. Use createIfEmpty: true to create this session's group.

Not tested: opening a tab, loading bsky.app, or whether Bluesky is signed in. This test therefore does not show that a fresh session can post to Bluesky.
