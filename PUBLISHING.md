# Publishing z9 Research

> **Publishing is optional.** Friends can already install straight from the GitHub repo (see the README). This guide is for people who want their own copy in a plugin marketplace, and for the original owner who ships updates.

Placeholders: `OWNER` is your GitHub username, `REPO` is your repo name (keep `research`, because the install URLs include it), and `YOUR_NAME` is the owner name you replace the original with.

## A. Make it yours (fork)

1. Fork and clone the repo. (Or click Fork on https://github.com/z9dotcom/research and clone your fork.)

   ```
   gh repo fork z9dotcom/research --clone
   ```

2. Enter the folder.

   ```
   cd research
   ```

3. List the files that contain the original owner name. This skips `LICENSE` and this guide. Expect about six files: the two manifests in `.claude-plugin/`, `README.md`, `install.sh`, and two `welcome.md` files.

   ```
   grep -rl z9dotcom --exclude-dir=.git . | grep -vE 'LICENSE|PUBLISHING'
   ```

4. Replace the owner name in those files. On macOS:

   ```
   grep -rl z9dotcom --exclude-dir=.git . | grep -vE 'LICENSE|PUBLISHING' | xargs sed -i '' 's/z9dotcom/YOUR_NAME/g'
   ```

   On Linux:

   ```
   grep -rl z9dotcom --exclude-dir=.git . | grep -vE 'LICENSE|PUBLISHING' | xargs sed -i 's/z9dotcom/YOUR_NAME/g'
   ```

5. Check. This should print nothing.

   ```
   grep -rln z9dotcom --exclude-dir=.git . | grep -vE 'LICENSE|PUBLISHING'
   ```

6. Keep the original copyright line, because the MIT license requires it. Add your own line below it in `LICENSE`, for example `Copyright (c) 2026 YOUR_NAME`.

7. Commit and push.

   ```
   git add -A
   ```

   ```
   git commit -m "Fork z9 Research under YOUR_NAME"
   ```

   ```
   git push
   ```

## B. Claude Code

Your repo is already a Claude Code plugin marketplace (`.claude-plugin/marketplace.json`).

1. Validate the plugin from the repo root.

   ```
   claude plugin validate .
   ```

2. Install from your repo. Inside Claude Code, run these two slash commands:

   ```
   /plugin marketplace add OWNER/REPO
   ```

   ```
   /plugin install research@research
   ```

   Or from a shell:

   ```
   claude plugin marketplace add OWNER/REPO
   ```

   ```
   claude plugin install research@research
   ```

   The part after `@` is the marketplace `name` in `.claude-plugin/marketplace.json`. It is not your repo name.

3. Command names. Plugin skills are namespaced: the skill is `/research:z9`, and the agents are `research:z9-builder`, `research:z9-researcher`, `research:z9-editor` and `research:z9-specialist`. The `install.sh` route gives the plain `/z9` command instead. Use one route, not both, so you don't end up with two copies.

4. Optional: submit to Anthropic's directory at https://claude.ai/directory/manage. You need a paid claude.ai plan, or the Owner role on a Team or Enterprise plan.

5. A community marketplace also exists, `anthropics/claude-plugins-community`. Its submission process is not documented, so this guide does not cover it.

## C. ChatGPT desktop app and Codex

Your repo is already an OpenAI plugin marketplace (`.agents/plugins/marketplace.json`). It is named `research` and displays as "z9 Research".

1. Add the marketplace.

   ```
   codex plugin marketplace add OWNER/REPO
   ```

2. Restart the ChatGPT desktop app, open the Plugins Directory, choose the "z9 Research" marketplace, and install the plugin.

3. Other marketplace commands: `codex plugin marketplace list`, `codex plugin marketplace upgrade`, and `codex plugin marketplace remove research`.

4. Standalone skill, without a marketplace: copy `chatgpt/research/skills/z9` to `~/.agents/skills/z9`. From a clone, this command does that and also copies the Codex agents to `~/.codex/agents`.

   ```
   ./install.sh chatgpt
   ```

## D. ChatGPT workspace (admins only)

This is for ChatGPT Business or Enterprise. It keeps the plugin inside your workspace. It is not the public directory.

1. Install the plugin locally first (Section C).
2. In ChatGPT, go to Plugins, then Personal. Open the plugin's ⋯ menu and choose Publish.
3. Choose which workspace roles get the plugin.

## E. OpenAI public plugin directory

This makes the plugin show up in ChatGPT on web, desktop and mobile.

1. Build the ZIP from the repo root. The ZIP lands in the repo root.

   ```
   (cd chatgpt && zip -r ../research-chatgpt.zip research -x '*.DS_Store')
   ```

2. Read these first: the package guide at https://developers.openai.com/plugins/build/plugins, the guidelines at https://developers.openai.com/plugins/plugin-guidelines, and the submission steps at https://developers.openai.com/plugins/deploy/submission.
3. Complete individual or business verification in your organization settings. This is needed to publish under your name.
4. In the OpenAI Plugins dashboard, choose "Upload new or existing plugin", pick your verified developer identity, and upload the ZIP. Organization owners can submit. Other members need the Apps Management Write permission.
5. Resolve any automated findings under "Metadata & Skills": use "Copy issues", fix them in your package, rebuild the ZIP and upload the corrected version.
6. Submit for review. After approval, you choose when to publish. Any change to skills or metadata needs a new ZIP.

## F. Release checklist (owner)

1. Bump `version` to the same new number in `.claude-plugin/plugin.json` and `chatgpt/research/plugin.json`.
2. Update `README.md` if the install steps or features changed.
3. Validate the Claude plugin.

   ```
   claude plugin validate .
   ```

4. Commit and push.

   ```
   git commit -am "Release vX.Y.Z"
   ```

   ```
   git push
   ```

5. Tag the release and push the tag.

   ```
   git tag vX.Y.Z
   ```

   ```
   git push --tags
   ```

6. Optional: create a GitHub release with `gh release create vX.Y.Z --generate-notes`. If you built the ZIP in Section E, attach it with `gh release upload vX.Y.Z research-chatgpt.zip`.

7. Tell users how to update. Claude Code users run these two commands:

   ```
   claude plugin marketplace update research
   ```

   ```
   claude plugin update research@research
   ```

   Codex users run `codex plugin marketplace upgrade`, then restart the ChatGPT desktop app.

## G. Share it

Anyone can install the skills with one line. This needs git.

```
curl -fsSL https://raw.githubusercontent.com/OWNER/REPO/main/install.sh | bash
```

For the ChatGPT and Codex side only:

```
curl -fsSL https://raw.githubusercontent.com/OWNER/REPO/main/install.sh | bash -s -- chatgpt
```

`install.sh` contains the repo URL. The replace step in Section A updates it, so your fork installs from your own copy.
