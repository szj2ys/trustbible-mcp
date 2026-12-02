# TrustBible MCP server - setup guide and worked examples

A read-only [Model Context Protocol](https://modelcontextprotocol.io) server that returns **exact** public-domain
Bible text, so an AI assistant quotes scripture from the source instead of recalling it from training data.
Every passage comes back with a link to the chapter page.

- Endpoint: `https://trustbible.org/mcp` (Streamable HTTP)
- Translations: King James Version (KJV, English) and Chinese Union Version simplified (CUV)
- Auth: none. API key: none. Account: none. Rate-limit contract to sign: none.
- Server card: `https://trustbible.org/.well-known/mcp/server-card.json`
- Name announced by the server: `org.trustbible/bible`

## Why this exists

Language models paraphrase Bible verses, merge two passages into one, and attribute lines to the Bible
that were never written there - sermon illustrations and song lyrics in particular get quoted as scripture,
because a model cannot tell the difference inside its own training data. This server gives the assistant
something to quote *from* rather than *about*, and gives the human a URL to check.

It does not answer questions. TrustBible's AI reflections are only in the web app at
[trustbible.org](https://trustbible.org/). This is the text layer.

## Add it

### Claude (desktop, web, or mobile)

Custom connectors are available on Pro, Max, Team and Enterprise.

1. Open **Customize** -> **Connectors** -> **+ Add** -> **Add custom connector**.
2. Name: `TrustBible`. URL: `https://trustbible.org/mcp`. Sign-in: **No sign in**.
3. Turn it on with the **+** button in a chat.

Then ask: *Use TrustBible to quote Philippians 4:6-7 and link the chapter.*

Official steps: [Get started with custom connectors](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors).

### Claude Code

```bash
claude mcp add --transport http trustbible https://trustbible.org/mcp
```

Check it registered:

```bash
claude mcp list
```

### ChatGPT

ChatGPT has no remote-MCP picker for ordinary accounts, so give it the chapter URL and let it read the page:

```text
Read https://trustbible.org/en/bible/philippians/4/ and quote verses 6-7 exactly from the KJV.
Then explain what they say about worry, keeping your explanation separate from the quotation,
and link to the chapter. If you cannot open the page, say so instead of quoting from memory.
```

Chapter pages answer `Accept: text/markdown` with clean Markdown, which is why this works well.

### Cursor, Windsurf, Cline and other stdio/HTTP clients

```json
{
  "mcpServers": {
    "trustbible": { "type": "http", "url": "https://trustbible.org/mcp" }
  }
}
```

## Tools

### `get_passage`

Exact text of one chapter, or a verse range inside it.

| Argument | Type | Notes |
| --- | --- | --- |
| `book` | string | `"John"`, `"1 Corinthians"`, `"song-of-solomon"`, `"约翰福音"` |
| `chapter` | integer | 1-based |
| `verse_start` | integer | optional |
| `verse_end` | integer | optional |
| `translation` | `"kjv"` \| `"cuv"` | default `kjv` |

### `search_verses`

Verses containing a word or phrase, case-insensitive, with the total match count.

| Argument | Type | Notes |
| --- | --- | --- |
| `query` | string | 1-100 chars, e.g. `"fear not"`, `"平安"` |
| `translation` | `"kjv"` \| `"cuv"` | default `kjv` |
| `limit` | integer | max verses returned |

### `list_books`

No arguments. Returns the 66 books with English name, Chinese name, URL slug and chapter count.

## Verified call

Initialize, then list tools. This is the real handshake against the live server:

```bash
curl -s -X POST https://trustbible.org/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"probe","version":"1"}}}'
```

The server answers with `serverInfo.name = org.trustbible/bible`, `version 1.0.0`, and instructions naming the
three tools. `tools/list` returns `get_passage`, `search_verses` and `list_books` with the schemas above.

A runnable check for all three is in [`verify_mcp.py`](verify_mcp.py):

```bash
python verify_mcp.py
```

## Plain-URL access, with no MCP client

Any chapter is a normal page, and English chapters render as Markdown on request:

```bash
curl -s -H 'Accept: text/markdown' https://trustbible.org/en/bible/john/3/
```

Deep-link a verse with a fragment: `https://trustbible.org/en/bible/john/3/#verse-16`

## Bulk corpus

One verse per line, gzipped, public domain:

- `https://trustbible.org/data/kjv.jsonl.gz`
- `https://trustbible.org/data/cuv-simplified.jsonl.gz`

Machine-readable API description: `https://trustbible.org/data/openapi.json`

## Agent skill

For assistants that load skills rather than connectors:
`https://trustbible.org/.well-known/agent-skills/trustbible/SKILL.md`

## Limits and honesty

- Read-only. There is no write API and no question-answering API.
- KJV and CUV are public-domain translations. Contemporary copyrighted translations (NIV, ESV, NLT, NASB) are
  **not** served here, and asking this server for them returns nothing.
- The Chinese corpus is Simplified CUV only.
- Verse numbering follows the Protestant 66-book canon; the apocrypha and deuterocanonical books are not included.

## Related

- App: <https://trustbible.org/>
- Bible word counter (exports matching verses as CSV): <https://trustbible.org/en/bible-word-counter/>
- Reading plan generator, timed from measured reading times for all 1,189 chapters:
  <https://trustbible.org/en/bible-reading-plan-generator/>
- How long each chapter takes to read: <https://trustbible.org/blog/how-long-to-read-each-bible-chapter/>