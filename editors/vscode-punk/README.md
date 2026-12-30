# punk VS Code Extension (`punk-lang`)

Zero-dependency Visual Studio Code extension for **punk 0.7.0** (`.pnk`):
- Full TextMate syntax highlighting for keywords, types (`i64`, `VecI64`, `ByteBuf`), builtins, UEFA/bare-metal intrinsics, format placeholders `{}` and operators (`..=`, `~`, `->`).
- Live diagnostics on open/save powered by `punk check --json` (`< 2 ms` feedback).
- Hover documentation for core builtins.

## Quick Local Install
```bash
ln -s "$(pwd)/editors/vscode-punk" ~/.vscode/extensions/punk-lang-0.7.0
# Reload VS Code window (Ctrl+Shift+P -> "Developer: Reload Window")
```
