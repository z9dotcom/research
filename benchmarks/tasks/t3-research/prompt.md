Research these 10 GitHub repositories:

pallets/flask, fastapi/fastapi, psf/requests, encode/httpx, pydantic/pydantic, junegunn/fzf, cli/cli, tokio-rs/axum, expressjs/express, golang/go

For each repository find:
1. license — the license as GitHub reports it, as an SPDX id (e.g. "MIT")
2. language — the primary language GitHub reports for the repository
3. created_year — the year the repository was created on GitHub (integer)
4. latest_release — the tag name of the repository's latest GitHub release, or "none" if it has no GitHub releases

Use the web (github.com pages, or the GitHub REST API at https://api.github.com via WebFetch). Write the answers to answers.json in this folder, in exactly this format:

{
  "pallets/flask": {"license": "...", "language": "...", "created_year": 2000, "latest_release": "...", "source": "<url you used>"},
  ...one entry per repository...
}
