# SACI 0.4.1 — Local agents and shared experts

SACI runs a local model on your CPU or GPU. Use a small set of specialized experts for your projects, teach corrections in chat and share selected learning with your team. Choose 4B parameters by default or 27B as an option. The expert catalog includes 19 optional packages.

Install (the program and the default model, about 2.6 GB):

```
curl -fsSL https://raw.githubusercontent.com/PedroBSB/saci/main/install/install.sh | sh        # macOS, Linux, Android (Termux)
irm https://raw.githubusercontent.com/PedroBSB/saci/main/install/install.ps1 | iex             # Windows PowerShell
```

- Website & Experts Marketplace: https://pedrobsb.github.io/saci/
- User documentation: https://pedrobsb.github.io/saci/docs.html
- [SACI 0.4.1 release notes](https://github.com/PedroBSB/saci/releases/tag/v0.4.1)

## Get started

Run `saci` for terminal chat or `saci web` to use a browser. Ask a question in plain language or give SACI a project with a result you can check.

```sh
saci read manuals/ --save manual.smem
saci ask "When is the next inspection due?" --mem manual.smem
saci do "Summarize orders.csv by customer and save totals.csv"
```

[Browse experts](https://pedrobsb.github.io/saci/experts.html) · [Create a portable USB drive](https://pedrobsb.github.io/saci/docs.html#usb) · [View all commands](https://pedrobsb.github.io/saci/docs.html#ref)

## Office, Google Workspace and the browser

```sh
saci plugins install
saci plugins serve
```

**Office** opens the local task pane over HTTPS. Trust the generated localhost certificate on your device, then restart Word, Excel or PowerPoint. For Office on the web, upload the generated `office/manifest.xml` under My Add-ins.

**Google Workspace** requires one more step after installation or an upgrade. In your document, open Extensions → Apps Script. Copy `Code.gs` and `Sidebar.html` from the Google folder printed by the installer. Enable the manifest in Project Settings and copy `appsscript.json`. Save and reload the document, open SACI under Extensions, then enter the token in Connection. If local requests are blocked, choose **Use the SACI window**. Keep the token private.

[Editor setup guide](https://pedrobsb.github.io/saci/docs.html#plugins)

## Plan and execute a task

Start SACI in the folder where you want the results. In Auto mode, an action request prints a
plan and starts working. Each step shows the tool it called and the result. To review the steps
first, enter `/plan <task>` in the interactive CLI, then `/run` or `go ahead`. After a failed
step, `/plan` shows progress and `/run` resumes that plan in the same session.
Shift+Tab cycles execution modes. Ctrl+C interrupts the current operation.

```sh
saci do --plan-only "Read orders.csv, sum the units, write totals.json and verify it against the CSV."
saci do "Read orders.csv, sum the units, write totals.json and verify it against the CSV."
saci do "Search the web for six furniture retailers and build a directory with a saved photo and description for each."
```

A photo directory includes responsive HTML, local copies of credited images and a
`sources.json` file with the summaries, sources and image licenses. It opens offline after the
research pass. For an open-ended popularity request the directory ranks the researched
candidates by English Wikipedia article views across common reporting dates. The page identifies
the measure. Provide a sales, footprint or other ranking criterion in the prompt when needed.
When Brave Search MCP is registered, the directory uses its search results. Built-in web
search uses DuckDuckGo with English Wikipedia as a fallback. To use a SearXNG
instance that serves JSON, set `SACI_SEARCH_URL` to its search endpoint.

## Connect MCP tools

SACI can launch a registered local MCP server over stdio or connect to a Streamable HTTP
endpoint. It reads the server's advertised tools and input schemas before making a call.
During planning it suggests relevant connectors with their registration commands. You can
also ask for suggestions directly. Search, browser automation, GitHub, Microsoft Learn and
shared folders have built-in recommendations. To explore other integrations, search the public
MCP Registry by capability.

```sh
saci mcp suggest "Research furniture stores on the web and test the website in a browser"
saci mcp search "postgres"
saci mcp add files -- npx -y @modelcontextprotocol/server-filesystem "$PWD"
saci mcp add-remote learn https://learn.microsoft.com/api/mcp
saci mcp list
saci mcp tools files
saci mcp call files list_allowed_directories '{}'
saci do "Use the files MCP to list the directories it is allowed to access."
saci mcp remove files
```

Run the registration command for a server you choose. A stdio command needs its executable on
the local PATH (`npx` in the example). For an HTTP server using a bearer token, pass
`--token-env VARIABLE_NAME`; SACI reads the value when it connects. Settings are in
`$SACI_HOME/mcp.json`, defaulting to `~/.saci/mcp.json`. Recommendations run locally.
Registry searches and remote tool calls contact their named services. Auto mode can run a
registered tool advertised as read-only. Other MCP actions prompt for permission. In the
interactive CLI, `/mcp`, `/mcp tools <server>` and `/mcp suggest <task>` are available.

## Remember a correction

After a factual error, save the corrected answer with the same question and document state. In chat, use `/correct <answer>` after a reply. The app uses the correction in subsequent sessions. Detected tool failures are also recorded in the local profile for that task. A successful retry updates the record.

```sh
saci correct "What is the service interval?" "Every 90 days" -m manual.smem
saci ask "What is the service interval?" -m manual.smem
```
