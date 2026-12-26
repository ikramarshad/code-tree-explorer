# Code Tree Explorer

[![Sponsor](https://img.shields.io/badge/Sponsor-%E2%9D%A4-ea4aaa?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/ikramarshad)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

An [Agent Skill](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview) that turns any
codebase into an **interactive tree diagram**. It starts at the entry point (what runs first), follows
which function calls which, in order, and explains every box in plain words: what it is, what it
belongs to, when it runs, what it does, what it takes and gives back, what it calls and who calls it.

The result is **one HTML file** that works offline. Open it in any browser and explore.

![Tree view: boxes joined by branches, with the explanation panel on the right](docs/tree-open.jpg)

**Live demo:** [Site Guard mapped with Code Tree Explorer](https://ikramarshad.github.io/code-tree-explorer/examples/site-guard/site-guard-code-tree.html)
(70 functions of the [Site Guard](https://github.com/ikramarshad/site-guard) Chrome extension).
You can also download [`examples/site-guard/site-guard-code-tree.html`](examples/site-guard/site-guard-code-tree.html) and open it.

## What you get

- **Tree view (default):** a real tree diagram. The first function sits on the left. Click a box to open
  its branch: the functions it calls appear to the right, numbered in the order they run, with a short note
  such as "on error" or "type 'ask'". Drag to move, scroll or +/− to zoom, **Fit** shows everything.
- **Explanation panel:** click any box to see its file and line, when it runs, what it does, its inputs and
  output, what it calls next (in order), who calls it, and a few telling lines of code. Every name in the
  panel is a link that jumps to that box.
- **List view:** the same flow as an indented list, with arrow-key browsing.
- **Files view:** every file and what lives in it, top to bottom.
- **Search** (press `/`) highlights matching functions and opens the branches that lead to them.
- **Repeats and loops are handled:** a function called from many places opens once; the other places say
  "opened above — click to jump". Recursion is marked "loops back".
- **Any language:** JavaScript/TypeScript, Python, Go, Rust, Java, C#, PHP, browser extensions, CLIs,
  web servers and more. The AI reads the code itself, so there is no parser to install.
- **Explanations in your language:** English by default, or any language you ask for. Code names stay as they are.

| Starting view | List view |
|---|---|
| ![The tree starts at the entry point](docs/tree-start.jpg) | ![The same flow as an indented list](docs/list-view.jpg) |

## Install

The skill is the [`code-tree-explorer/`](code-tree-explorer) folder:

```
code-tree-explorer/
  SKILL.md             instructions the AI follows
  assets/viewer.html   the tree page (data goes in between two markers)
  scripts/check.py     finds mistakes in the tree data
  scripts/build.py     puts the data into the page
```

- **Claude Code:** copy the folder to `~/.claude/skills/code-tree-explorer/` (for all projects) or to
  `.claude/skills/code-tree-explorer/` inside one project.
- **Claude apps (claude.ai, desktop):** zip the `code-tree-explorer` folder and upload the zip as a skill in Settings.
- **Other AI tools** (Codex, Gemini CLI, Cursor and others): put the folder in your project, or wherever your
  tool keeps skills, and ask the AI to follow `code-tree-explorer/SKILL.md`.

The scripts need Python 3 and nothing else (standard library only).

## Use

Ask in your own words, for example:

> Make a code tree of this project.
> Show me what runs first in this repo and what each function does.
> Map the `src/server` folder as a tree, explanations in Urdu.

The AI asks three quick things (which code, which language for the explanations, how deep), then:

1. finds the entry points (`package.json`, `manifest.json`, `main`, `__main__`, routes, event listeners…),
2. reads the code and follows every call in order, including calls across files, messages and events,
3. writes a short, plain explanation for every function,
4. saves it all as `tree.json`, checks it with `scripts/check.py`,
5. builds `<project>-code-tree.html` with `scripts/build.py`, and hands you the file.

### Without Python (plain chat)

If the AI can't run code (for example in a normal chat window), it gives you `tree.json` instead. Open
`code-tree-explorer/assets/viewer.html` in your browser and click **Open JSON** (or drag the file onto the
page). The tree appears straight away.

### By hand

```
python3 code-tree-explorer/scripts/check.py tree.json
python3 code-tree-explorer/scripts/build.py tree.json my-project-code-tree.html
```

## Tree data format

```json
{
  "project": "My App",
  "summary": "What the project is and where the tree starts.",
  "roots": ["main"],
  "files": { "src/app.js": "entry file" },
  "nodes": {
    "main": {
      "name": "main", "kind": "function", "file": "src/app.js", "line": 12,
      "purpose": "Starts the app: loads settings, then starts the server.",
      "trigger": "node src/app.js",
      "calls": [{ "to": "loadConfig", "note": "first" }, { "to": "startServer", "note": "if settings are valid" }]
    },
    "loadConfig":  { "name": "loadConfig",  "kind": "function", "file": "src/config.js", "line": 3,  "purpose": "Reads settings from .env.", "calls": [] },
    "startServer": { "name": "startServer", "kind": "function", "file": "src/server.js", "line": 8,  "purpose": "Opens the HTTP server on the chosen port.", "calls": [] }
  }
}
```

`kind` is one of `function`, `method`, `class`, `event`, `module`, `file`, `external`. Optional fields per node:
`belongsTo`, `trigger`, `details`, `params` (`[{ "name", "desc" }]`), `returns`, `snippet`. The full rules are in
[`SKILL.md`](code-tree-explorer/SKILL.md).

## Good to know

- **Accuracy:** the tree is as good as the AI's reading of the code. Strong models do this well. For very
  large projects, ask for one area or one entry point at a time.
- **Privacy:** the page makes no network requests. All data stays inside the HTML file. The skill tells the AI
  never to copy secrets (keys, tokens, passwords) into explanations, and `check.py` flags anything that looks
  like a key.
- **Big trees:** the viewer opens branches lazily and stays smooth with hundreds of functions.

## Contributing

Issues and pull requests are welcome: bugs in the viewer, better entry-point detection for a language or
framework, or a new example tree.

## License

[MIT](LICENSE)

## Support

Code Tree Explorer is free and open source. If it helped you, you can support my work on
[GitHub Sponsors](https://github.com/sponsors/ikramarshad) ❤ (one-time from $3 or monthly from $2).
