---
name: code-tree-explorer
description: Map a codebase as a browsable tree that starts at the entry point and follows which function calls which, with a plain explanation of every node. Use when someone asks to see a project's code tree, call flow, what runs first, or what each function does.
---

# Code Tree Explorer

Turn a codebase into one self-contained HTML page: an interactive tree that starts at the
entry point (what runs first), branches into what it calls next, in order, and explains every
node: what it is, what it belongs to, when it runs, what it does, what it takes and gives back,
what it calls and who calls it. The person can expand, collapse, search and jump around.

## When it runs

Use it when someone wants to understand a codebase's structure or flow: "make a tree of this
code", "what runs first and what comes after", "explain every function", "call graph",
"show me how this app works". Works for any language.

## Step 1. Ask three quick things (skip any the person already answered)

1. **Which code?** A folder, repository or file. Default: the current repository.
2. **Explanation language?** Default: the language the person writes in. Code names stay as they are.
3. **How deep?** Default: every function and method in the person's own code.
   For big projects (more than ~300 functions) offer: "whole project" or "one area / entry point".

Then work without stopping until the page is done.

## Step 2. Find the entry points (the roots)

Roots are where execution starts. Check, in this order, and list them in the order they really run:

- Config that names a start file: `package.json` (`main`, `bin`, `scripts.start`), `manifest.json`
  (browser extensions: background, content scripts, popup), `pyproject.toml` / `setup.cfg`
  (`[project.scripts]`), `Cargo.toml`, `go.mod` + `func main`, `pom.xml`, `Dockerfile` `CMD`, `Procfile`.
- Conventional files: `main.*`, `index.*`, `app.*`, `server.*`, `cli.*`, `__main__.py`, `if __name__ == "__main__"`, `Program.cs`, `App.tsx`.
- Framework hooks that the framework calls for you: HTTP routes, React components rendered from the root,
  CLI commands, event listeners (`addEventListener`, `on(...)`, `chrome.*.addListener`), cron jobs, tests only if asked.

If there is a natural single start (like `manifest.json` or `main`), make it the one root and put the
other starts under it as children in run order. Otherwise use several roots.

## Step 3. Follow the calls

Read the code (do not guess from names). For each function, record what it calls, **in the order it
calls them**, and a short note on each call when the reason or condition matters ("on error",
"type 'ask'", "for each file"). Include:

- functions, methods, classes, event handlers, route handlers, and modules/files whose top-level code runs;
- calls across files (imports, message passing, events, HTTP calls between parts of the same project).
  When one part triggers another indirectly (a message, an event, a queue), still draw it as a call and say how in the note.

Leave out standard library and third-party calls unless they are important to understanding (then add
them as `external` nodes). For large files, group many small helpers under a section node
(kind `module`, e.g. "3. Keystroke logging") instead of hiding them.

Useful search helpers: `grep -nE "function |def |class |=>|func |fn "`, `grep -rn "addEventListener\|\.on(\|@app\.\|router\."`.
Read each function body to get its calls and purpose right; check the line numbers.

## Step 4. Write the explanations

For every node write in the chosen language, plain and short, as if to a smart beginner:

- `purpose` (required): one sentence, what it does and why it exists. No "This function...".
- `trigger`: when or by what it runs (for entry points and event handlers).
- `details`: optional 1-3 sentences on anything non-obvious (tricks, edge cases, security).
- `params` / `returns`: only when they help.
- `snippet`: optional, the 3-8 most telling lines for important functions (not whole bodies).

## Step 5. Build the data

Make a JSON object with this shape (ids are unique strings you choose, e.g. `file.functionName`):

```json
{
  "project": "Project name",
  "summary": "One or two sentences: what the project is and where the tree starts.",
  "roots": ["main"],
  "files": { "src/app.js": "short note on what this file is" },
  "nodes": {
    "main": {
      "name": "main", "kind": "function", "file": "src/app.js", "line": 12,
      "belongsTo": "App class / module name (optional)",
      "trigger": "when it runs (optional)",
      "purpose": "What it does, one sentence.",
      "details": "optional", "params": [{"name": "argv", "desc": "command line words"}],
      "returns": "optional", "snippet": "optional short code",
      "calls": [{"to": "loadConfig", "note": "first"}, {"to": "startServer", "note": "if config is valid"}]
    }
  }
}
```

`kind` is one of: `function`, `method`, `class`, `event`, `module`, `file`, `external`.
Every `calls[].to` must be an id in `nodes`. A node may be called from many places and may call
itself or loop back: the viewer handles repeats ("see first") and loops ("loops back") by itself.
Write the JSON with a script (Python or Node) so it is valid; Step 6 checks it.

## Step 6. Check the data, then make the page

This skill folder ships the finished viewer page and two small scripts. Use them as they are;
do not rewrite the viewer.

```
code-tree-explorer/
  SKILL.md
  assets/viewer.html   the tree page (data goes between two markers)
  scripts/check.py     finds mistakes in the JSON
  scripts/build.py     puts the JSON into the page
```

Save the JSON as `tree.json`, then run the scripts from this skill's folder (`<skill>` below is
the folder that holds this SKILL.md):

```
python3 <skill>/scripts/check.py tree.json
python3 <skill>/scripts/build.py tree.json <project>-code-tree.html
```

Fix every `ERROR` that check.py prints and run it again until it reports 0 errors. Warnings are
advice. build.py makes one self-contained HTML file that works offline.

Then open the page in a browser (Playwright or similar) if you can, check there are no console
errors, click a few boxes in the Tree view to open branches, and look at a screenshot.

**If you cannot run Python** (for example in a plain chat with no code tools): give the person
`tree.json` instead and tell them to open `assets/viewer.html` in a browser and click **Open JSON**
(or drag the file onto the page). The tree appears straight away.

## Step 7. Deliver

Give the person the HTML file (it works offline, no server, and can be shared as one file), say which entry point the tree starts
from and how many nodes it has, and mention how to use it: click to open, the panel on the right
explains. **Tree** (the default) is a real tree diagram: boxes joined by branches, click a box to
open its branch, drag to move, scroll or +/− to zoom, **Fit** shows everything. **List** shows the
same flow as an indented list (arrow keys move), **Files** shows what lives in each file, `/` searches. Offer to go deeper on any part.

Never put secrets from the code (keys, tokens, passwords) into explanations or snippets.
