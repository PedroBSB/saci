# SACI

A local assistant for documents, spreadsheets and coding projects. Add experts as you need them and teach SACI the corrections you want it to remember. The installer includes 4B parameters. The 27B setup requires separate local files.

[Website](https://runsaci.com/) · [Quick start](https://runsaci.com/docs.html#start) · [Experts](https://runsaci.com/experts.html) · [Latest release](https://github.com/PedroBSB/saci/releases/latest)

## Install

**macOS, Linux or Android with Termux**

```sh
curl -fsSL https://raw.githubusercontent.com/PedroBSB/saci/main/install/install.sh | sh
```

**Windows PowerShell**

```powershell
irm https://raw.githubusercontent.com/PedroBSB/saci/main/install/install.ps1 | iex
```

Run `saci` in a terminal or `saci web` in a browser. After the initial download, you can work offline.

Already using SACI? Run `saci update` or type `/update` in chat, then restart. [How update prompts work](https://runsaci.com/docs.html#updates)

## SACI 0.5.5

Resume a conversation with `saci chat --continue` in the same folder. Supply a missing detail, accept a proposed rewrite or add a condition to a pending plan. SACI can also reuse verified steps for related repairs offline.

The [offline recheck](https://runsaci.com/#offline-results) scored 175/200 on previously evaluated questions. Consensus scored 198/200. The local result fell short of the 95% relative target.

[Optional consensus](https://runsaci.com/docs.html#consensus) sends eligible prompts to Claude, Codex and Agy and may incur charges. Run `saci trace status` to check whether SACI is saving raw replies locally.

[Release notes and evaluation limits](https://github.com/PedroBSB/saci/releases/tag/v0.5.5) · [Downloads and checksums](https://github.com/PedroBSB/saci/releases/latest)

## Causal Semantics 0.1.7

Ask “How can I estimate the causal effect of my ad campaign on sales?” SACI 0.5.5 can recommend [Causal Semantics](https://runsaci.com/experts.html#causal-semantics) on the default 4B model or Pro. Install it with `saci expert add causal-semantics`. To use the analysis tools, follow the [runtime setup and worked example](https://runsaci.com/docs.html#causal-semantics).

[401(k) example and results](https://runsaci.com/docs.html#retirement-401k) · [Python script](examples/retirement_401k.py) · [Terminal GIF](examples/retirement_401k.gif)

## Connect your editor

Follow the setup guide for [Word, Excel and PowerPoint](https://runsaci.com/docs.html#office) or [Google Docs, Sheets and Slides](https://runsaci.com/docs.html#google).

[Release checks](https://runsaci.com/docs.html#release-checks) · [Troubleshooting](https://runsaci.com/docs.html#help) · [Report an issue](https://github.com/PedroBSB/saci/issues) · [License](LICENSE.md)
