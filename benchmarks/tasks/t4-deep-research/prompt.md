Answer these 10 research questions about open-source projects. Several need more than one hop (find the right project first, then look up the fact) or need you to page through long lists. Use the web: GitHub, PyPI, crates.io and go.dev are all fair game.

1. Flask's templating engine is developed in its own GitHub repository in the same organization as Flask. In what year was that repository created?
2. What is the tag name of the earliest release ever published in the GitHub CLI's (cli/cli) GitHub Releases?
3. How many GitHub releases did junegunn/fzf publish in calendar year 2025 (UTC), counting pre-releases?
4. Express's official request-body parsing middleware (JSON, urlencoded) lives in its own repository in the expressjs organization. In what year was that repository created?
5. On fzf's default branch, what version does the `go` directive in `go.mod` declare?
6. httpx depends on a low-level HTTP transport library made by the same organization. What is that library's latest version on PyPI?
7. What does PyPI list as "Requires: Python" for the latest release of Flask?
8. On what date (UTC, YYYY-MM-DD) was version 0.1.0 of the `axum` crate published on crates.io?
9. What is the latest stable Go release listed on go.dev/dl?
10. SQLModel's GitHub repository has moved since it was created. Which GitHub user or organization owns it now?

Write `answers.json` in the current folder, shaped like this:

{"q1": {"answer": "...", "source": "https://..."}, "q2": {...}, ..., "q10": {...}}

Each answer is a short value (a year, a tag, a number, a version, a date or a name) and each source is the URL where you confirmed it. Accuracy matters more than speed.
