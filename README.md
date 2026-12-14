# SACI — Superior Automaton for Collaborative Intelligence

Private AI that runs on your own computers. SACI reads long documents, answers questions about
them, writes code and text, and carries out tasks, locally without a bill per question. Web search and connected services use the network when you choose them.

[Website and documentation](https://pedrobsb.github.io/saci/) · [SACI 0.2.1 downloads and release notes](https://github.com/PedroBSB/saci/releases/tag/v0.2.1)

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

## Run from a USB drive

Install SACI and a model on a computer that matches the operating system and processor you will use. Run `saci doctor`, then save the [USB preparation script](https://github.com/PedroBSB/saci/releases/download/v0.2.1/prepare-usb.py) in Downloads. From Downloads, choose a new folder on a writable drive with at least 3 GB free for the default model and program.

| System | Prepare the drive | Check it from the new SACI folder |
| --- | --- | --- |
| macOS | `python3 prepare-usb.py "/Volumes/FIELD/SACI"` | `./saci.sh doctor` |
| Linux | `python3 prepare-usb.py "/media/$USER/FIELD/SACI"` | `./saci.sh doctor` |
| Windows PowerShell | `py -3 .\prepare-usb.py "E:\SACI"` | `.\saci.cmd doctor` |

Replace the example mount point or drive letter with your own. The launcher keeps the profile in `data` and reads relative paths from `work`. You can disconnect, move the drive and reopen a saved reading on a compatible computer. [Offline example and Windows prerequisites](https://pedrobsb.github.io/saci/docs.html#usb)

## Models

```sh
saci pull                      # list the published models: size, accuracy loss, speed, everyday-task score
saci pull --max-loss 2         # install the smallest model within 2% accuracy loss (SACI 0.1.3+)
saci pull saci-4b-q5           # or a model by name: saci-4b-small, saci-4b-q4, saci-4b-q4-qkv5, saci-4b-q4-qkv5-abl (default), saci-4b-rot64-qkv8, saci-4b-q5, saci-4b-base
saci                           # then, inside the chat: /model lists and switches models
```

## License

SACI is free for noncommercial use and needs a paid license for commercial use. See the
[license agreement](LICENSE.md) and the [third-party notices](NOTICE.md). The source code is not
published. For a commercial license, write to pedro.melo.albuquerque@gmail.com.
