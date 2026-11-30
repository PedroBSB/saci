# SACI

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

The installer downloads the program and one model package (about 2.6 GB) into `~/.saci`. It needs
about 6 GB of free disk space during installation and a computer with 8 GB of memory or more.

## Models

```sh
saci pull saci-4b-rot64-qkv8   # the default since 0.1.2 (about 20% faster; needs SACI 0.1.2+)
saci pull saci-4b-base         # the previous default, still available
saci                       # then, inside the chat: /model lists and switches models
```

## License

SACI is free for noncommercial use and needs a paid license for commercial use. See the
[license agreement](LICENSE.md) and the [third-party notices](NOTICE.md). The source code is not
published. For a commercial license, write to pedro.melo.albuquerque@gmail.com.
