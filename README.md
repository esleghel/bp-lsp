# bp-lsp

Language Server Protocol implementation for Android.bp (Soong/Blueprint) files.

## Features

- **Completion** — module types and properties
- **Diagnostics** — syntax error detection
- **Hover** — documentation for module types and properties
- **Go-to-definition** — navigate to module definitions

## Install

```bash
pip install -e .
```

## Usage

```bash
bp-lsp
```

Or add to `~/.copilot/lsp-config.json`:

```json
{
  "lspServers": {
    "blueprint": {
      "command": "bp-lsp",
      "args": [],
      "fileExtensions": {
        ".bp": "blueprint"
      }
    }
  }
}
```
