const vscode = require("vscode");
const cp = require("child_process");
const path = require("path");

const DOCS = {
  vec_filled: "`vec_filled(n: i64, val: i64) -> VecI64` — Preallocated heap vector of `n` 64-bit ints initialized via hardware `rep stosq`. Automatically freed via deterministic RAII.",
  buf_filled: "`buf_filled(n: i64, byte: i64) -> ByteBuf` — Packed 1-byte `u8` buffer (**8x less RAM** than `VecI64`), initialized via `rep stosb` with bounds-checked `buf_get`/`buf_set` + BCE.",
  buf_get: "`buf_get(b: &ByteBuf, idx: i64) -> i64` — Bounds-checked unsigned byte load (0..255). Hoisted by punk's BCE pass inside loops.",
  buf_set: "`buf_set(b: &mut ByteBuf, idx: i64, byte: i64)` — Bounds-checked 1-byte store. Hoisted by punk's BCE pass inside loops.",
  println: "`println(fmt, args...)` — Zero-libc formatted print to stdout (`{}` placeholders) followed by newline.",
  min: "`min(a: i64, b: i64) -> i64` — Branchless hardware `cmovg` / ARM64 `csel` minimum.",
  max: "`max(a: i64, b: i64) -> i64` — Branchless hardware `cmovl` / ARM64 `csel` maximum.",
  popcnt: "`popcnt(x: i64) -> i64` — Single-instruction hardware population count (`popcntq`)."
};

function runCheck(doc, collection) {
  if (doc.languageId !== "punk" || doc.uri.scheme !== "file") return;
  const cfg = vscode.workspace.getConfiguration("punk");
  const bin = cfg.get("compilerPath", "punk");
  const cwd = vscode.workspace.workspaceFolders?.[0]?.uri.fsPath || path.dirname(doc.fileName);

  cp.execFile(bin, ["check", "--json", doc.fileName], { cwd }, (err, stdout, stderr) => {
    const diags = [];
    const combined = (stdout || "") + "\n" + (stderr || "");
    const lines = combined.split(/\r?\n/);
    let lastLoc = { line: 0, col: 0 };
    for (const line of lines) {
      const lm = line.match(/\[(\d+):(\d+)\]/);
      if (lm) lastLoc = { line: Math.max(0, parseInt(lm[1], 10) - 1), col: Math.max(0, parseInt(lm[2], 10) - 1) };
      const em = line.match(/error\[(E\d+)\]:\s*(.+)/);
      if (em) {
        const range = new vscode.Range(lastLoc.line, lastLoc.col, lastLoc.line, lastLoc.col + 12);
        const d = new vscode.Diagnostic(range, `[${em[1]}] ${em[2]}`, vscode.DiagnosticSeverity.Error);
        d.source = "punk";
        diags.push(d);
      }
    }
    collection.set(doc.uri, diags);
  });
}

function activate(context) {
  const diags = vscode.languages.createDiagnosticCollection("punk");
  context.subscriptions.push(diags);

  context.subscriptions.push(
    vscode.workspace.onDidSaveTextDocument((doc) => runCheck(doc, diags)),
    vscode.workspace.onDidOpenTextDocument((doc) => runCheck(doc, diags)),
    vscode.languages.registerHoverProvider("punk", {
      provideHover(doc, pos) {
        const wr = doc.getWordRangeAtPosition(pos, /[a-zA-Z_][a-zA-Z0-9_]*/);
        if (!wr) return;
        const word = doc.getText(wr);
        if (DOCS[word]) return new vscode.Hover(new vscode.MarkdownString(DOCS[word]));
      }
    })
  );

  for (const doc of vscode.workspace.textDocuments) runCheck(doc, diags);
}

function deactivate() {}

module.exports = { activate, deactivate };
