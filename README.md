# SACI — Superior Automaton for Collaborative Intelligence

Private AI that runs on your own computers. SACI reads long documents, answers questions about
them, writes code and text, and carries out tasks, with no bill per question and no data leaving
the device.

**Website and full description:** https://pedrobsb.github.io/saci/

## Install

macOS, Linux and Android (Termux):

```sh
curl -fsSL https://raw.githubusercontent.com/PedroBSB/saci/main/install/install.sh | sh
```

Windows (PowerShell):

```powershell
irm https://raw.githubusercontent.com/PedroBSB/saci/main/install/install.ps1 | iex
```

Then run `saci`. Type `/help` to see what it can do and `/about` for a short description.

The installer downloads the program and one model package (about 2.4 GB) into `~/.saci`. It needs
about 6 GB of free disk space during installation and a computer with 8 GB of memory or more.

## Models

```sh
saci pull                      # list the published models: size, accuracy loss, speed, everyday-task score
saci pull --max-loss 2         # install the smallest model within 2% accuracy loss (SACI 0.1.3+)
saci pull saci-4b-q5           # or a model by name: saci-4b-small, saci-4b-q4, saci-4b-q4-qkv5 (default), saci-4b-rot64-qkv8, saci-4b-q5, saci-4b-base
saci                           # then, inside the chat: /model lists and switches models
```

## License

SACI is free for noncommercial use and needs a paid license for commercial use. See the
[license agreement](LICENSE.md) and the [third-party notices](NOTICE.md). The source code is not
published. For a commercial license, write to pedro.melo.albuquerque@gmail.com.
