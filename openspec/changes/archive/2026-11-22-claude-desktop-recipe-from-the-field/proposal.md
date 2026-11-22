# Proposal

## Why

The Claude desktop recipe in `docs/install.md` and the README's step 3 were stamped *unverified*. They met the app for the first time in the Windows field run of 2026-11-22: Claude desktop with a German interface, a Team account, Windows 11, no Git at first. Three statements did not hold:

- **"Customize › Plugins › Add › Add marketplace".** In the Code tab, where the recipe sends the student afterwards, Customize › Plugins › Add offers only "Upload plugin" and "Create with Claude" (screenshot s06). The way in is Discover. Without Git it shows only "Git is required … download Git for Windows" (g01). With Git for Windows installed and Claude fully restarted, a + appears that opens "Add marketplace" (g03, g06). The plugin then sits on the directory's Code tab, installs after a warning that it may run code, and is listed as installed locally (g07, g08, g11). The guide mentions none of this, Git included.
- **"Turn on Sync automatically".** The marketplace's menu offers "Check for updates" and "Remove", and no such switch (g10). Claude Code's plugin docs leave automatic updates off by default for a marketplace added in Claude Code; only Anthropic's and claude.ai-added ones update by themselves.
- **"It covers the Chat tab, Cowork and the Code tab at once".** That holds for a plugin added to the Claude account through Customize in the Chat tab or Cowork (Anthropic Help Center, "Use plugins in Claude"). The Code-tab route the student is sent to installs on the one computer (Claude Code docs, "Discover and install plugins": "stay on this machine and aren't added to your claude.ai account"), and nobody has carried out the account route for this guide.

In the same app, the install prompt worked exactly as documented: two command approvals, the scope question, about three minutes, eleven skills in `~/.agents/skills` and `~/.claude/skills` (p03, p05, p08). It needs no Git. Separately, the README's rules list says every literature entry "is verified against Crossref, arXiv, or DBLP", while its skills table names six sources. Neither says what happens: an entry enters a file only from a record that Crossref, DBLP, arXiv, Semantic Scholar or OpenAlex returned, and OpenCitations supplies citation links whose metadata comes from Crossref.

## What Changes

- The Claude desktop recipe names the install prompt, pasted in a Code-tab session on the proposals folder, as the route to use, stamped with the Windows run's date. The plugin button stays as the other route and is never to be combined with the prompt. It is described as the app showed it: Discover, Git for Windows first, a full restart, + › Add marketplace, the Code tab of the directory, the trust warning, installed locally for the Code tab on this computer, Check for updates in the marketplace's menu. The account route through the Chat tab is named with its source and marked as not yet carried out.
- The README's step 3 and the guide's app table follow. "Sync automatically" goes from the guide's update section, the README's troubleshooting lines and the checklist.
- The README states which databases supply literature records and which only supplies citation links, in the rules list and the skills table alike.

## Capabilities

### New Capabilities

### Modified Capabilities

None: documentation only (`skip_specs: true`). The open change `desktop-first-install` requires each recipe to name one route where an app offers both, and to carry the date and app version of its last end-to-end run; the recipe keeps both rules. The app version of the field run was not reported; the stamp names the platform until it is.

## Impact

`docs/install.md` (app table, Claude desktop recipe, chat-only table, checklist, updating), `README.md` (quick start step 3, update lines, rules list, skills table). macOS was not run; the recipe's stamp says Windows.

Changelog: The install guide's Claude desktop recipe now matches the app: it installs with the prompt in the Code tab, and describes the plugin button as it really appears, including that it needs Git on Windows and installs for the Code tab on that computer only.
