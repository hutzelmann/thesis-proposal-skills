# Design

## Sources

- Field run, Windows 11, 2026-11-22, German UI, Team account (screenshots in the maintainer's talk folder, not in the repository): s06, g01, g03, g06, g07, g08, g10, g11 for the plugin route; p03, p05, p08 for the prompt route. Every screenshot shows the Code mode (the `</>` toggle); the Chat mode's Customize was not opened.
- Anthropic Help Center, "Use plugins in Claude" (support.claude.com/en/articles/13837440, read 2026-11-22). Customize › Plugins › Add › Add marketplace, "Add from a repository". Plugins added in Claude on the web or in Claude Desktop "are saved to your account … so they follow you to chat, Cowork, and Claude Code", and sync to Claude Code from v2.1.273.
- Claude Code docs, "Claude Desktop" (code.claude.com/docs/en/desktop, "Install plugins"): in a local Code-tab session, + › Add plugins or the sidebar's Customize; the plugin scope is user, project or local. Cowork "sources its skills, plugins, and connectors from [the claude.ai account] configuration … not from the CLI's `~/.claude` directory".
- Claude Code docs, "Discover and install plugins" (code.claude.com/docs/en/plugins/install): plugins installed in Claude Code "stay on this machine and aren't added to your claude.ai account". "Plugin loading" (…/plugins/loading, "Which marketplaces and plugins auto-update"): automatic updates are off by default for any marketplace but Anthropic's and those added from claude.ai.
- Claude Code docs, "Set up Claude Code" (…/setup): on native Windows Git for Windows is optional, and without it Claude Code runs commands through PowerShell. That is the field run's case for the prompt route, which worked.

## Decisions

**D1 — The prompt is the Claude desktop route.** The open change `desktop-first-install` requires a recipe to name one route where an app offers both. Field evidence decides it:
- the prompt route was carried out end to end in this app and needs only Python, which every script-bearing skill needs anyway;
- the Code-tab plugin route needs Git for Windows, an installer and a full restart, and reaches only the Code tab on that computer;
- the account route that would reach Chat and Cowork has not been carried out.

For a professor who has never used an agent, one paste and two approvals beat three installs. The plugin button keeps its paragraph, so a reader who already uses it is not left without the path.

**D2 — Describe what was seen; name what was not.** The plugin paragraph follows the screenshots step by step. The account route is named with its Help Center source and marked as not carried out for this guide. Chat and Cowork coverage are claimed only for that route, as Anthropic's help states it, never for the Code-tab install. The English labels are the Help Center's where it names them (Customize, Plugins, Discover, Add, Add marketplace). The others (Upload plugin, Create with Claude, Sync, Check for updates, Remove, installed locally) are translated from the German interface the run used. An English-UI run should confirm them.

**D3 — Stamp the platform, ask for the version.** The stamp reads `*Verified 2026-11-22 with Claude desktop on Windows 11*`, which matches the guide test's pattern. The onboarding requirement asks for the app version, which the field report does not give; the maintainer supplies it (Help › About Claude) before this lands, or accepts the platform stamp. macOS was not run and is not claimed. On macOS the plugin route's Git would come from the Command Line Tools, whose install dialog the guide tells Python users to cancel. That is a reason to keep the prompt first there too, not a verified finding.

**D4 — Literature claims say what the code does.** Records come from `search.py` (DBLP, Crossref, arXiv, Semantic Scholar, and OpenAlex with a key) and `snowball.py` (Semantic Scholar, OpenAlex and Crossref; OpenCitations returns bare DOIs, which Crossref completes). The read-only fallback queries Crossref, DBLP and arXiv. Supervise allows no paper "without a record returned in this run". The rules list and the skills table now say the same.
