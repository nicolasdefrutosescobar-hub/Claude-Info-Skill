# Claude workflow utilities

This repository contains two small, dependency-free Python tools for working with Claude and other AI assistants. Both run locally and make no API calls.

- [`context-budget-cli/`](context-budget-cli/README.md) estimates the size of files selected as context.
- [`prompt-checks/`](prompt-checks/README.md) checks saved outputs against literal required and forbidden phrases.

Each project has its own instructions and tests. From the repository root, run its tests with:

```bash
(cd context-budget-cli && python -m unittest discover -s tests -v)
(cd prompt-checks && python -m unittest discover -s tests -v)
```

Requires Python 3.10 or newer. See the individual READMEs for usage and limitations.
