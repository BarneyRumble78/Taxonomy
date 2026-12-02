# Interfaces: command line, tool server, web explorer

Written 1 December 2026 on branch `v4-generative-rebuild`.

## Command line

`python3 taxonomy.py --help` lists every command in three groups. `python3 taxonomy.py <command> --help` gives a command's options.

| Group | Commands |
|---|---|
| Cross-field tools | `study`, `pyramid`, `rosetta`, `transfer`, `connect-all` |
| Interfaces | `explore`, `mcp` |
| Single-field modes from v3 | `check`, `frame`, `survey`, `consult`, `connect` |

The tree is one table, `COMMANDS` in `taxonomy.py`. Every earlier command and flag still works.
`study` now uses a standard option parser, so `study --help` works.

## Shared tool layer

`engine/v3/tools.py` holds seven read-only tools: `study`, `pyramid`, `translate`, `relax`, `collide`, `holes` and `transfer` (brief only).
None calls a language model, writes a file or reaches the network. `study` uses the local embedding index unless `words_only` is set.
An unknown tool, a missing argument or an extra argument is an error.

## Tool server (MCP)

    python3 taxonomy.py mcp            # waits for a client on standard input
    python3 taxonomy.py mcp --list     # prints the tools

`engine/v3/mcp_server.py` offers the seven tools to a model client over standard input and output.
It uses the Python standard library only. It answers `initialize`, `ping`, `tools/list` and `tools/call`.
A tool error goes back to the client as an error result with its message.

To use it from Claude Code, add this to an MCP settings file, with the real path:

    {"mcpServers": {"taxonomy": {"command": "python3", "args": ["/path/to/taxonomy.py", "mcp"]}}}

**Not yet tested with a real client.** The tests drive the protocol messages directly and run the server as a process.
No MCP client library is installed here, so a connection from Claude Code or another client has not been tried.

## Web explorer

    python3 taxonomy.py explore        # then open http://127.0.0.1:7810

`engine/v3/explorer.py` serves one page, `explorer/index.html`, and a small JSON interface over the same seven tools.
It listens on this machine only. The page loads nothing from outside. It is not the public site and is not in the site build.

Pages:
- **Pyramids.** The 25 fields. Open a field for its governing thought, key line and cells. Open a cell to go up or down and see its cards, cores and open holes.
- **Study.** Ask a question. No language model is called from the page.
- **Cores.** All cores. Each shows its conditions, guarantee, named sources, uses by field and breaks.
- **Translate.** One core between two fields, role by role and condition by condition.
- **Relax.** Tick conditions to drop. The core and the recorded result sit side by side.
- **Collide.** Two cores side by side, shared fields, and open questions.
- **Holes.** Fields where a core has no recorded use. Choose a core, a field, or both.
- **Transfer.** The brief for carrying a core into a field with no recorded use: roles to fill and conditions to check. No model is called.

Translate lists one option per use, so a core with two uses in one field can be translated from either.

Checked in a browser on 1 December 2026: a cell page, a relax page, a study query and a collide page at phone width. No console errors.
Use the address with `127.0.0.1`; `localhost` may not connect.
