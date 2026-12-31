# Artefact shapes and verification commands

Applies when step 1 proposes an `artifact_ref`, step 4 checks its shape before the
publish, and step 5 validates it. The shapes come from `spec/project/release-artifact/`
§Artefact taxonomy, the commands from its §Validation at sprint closure; the spec wins
over this table.

| Project type | `artifact_ref` shape | Verification |
|---|---|---|
| Claude plugin | `<plugin>@<version>`, never a bare tag | the three plugin checks below |
| Python application | list: `v<semver>` and `ghcr.io/<owner>/<repo>:v<semver>` (or an equivalent registry path) | tag, release, and image |
| Python library | list: `v<semver>` and `<dist>==<version>` | tag, release, and `pip index versions <dist>` lists `<version>` |
| Node / TypeScript | list: `v<semver>` and `<pkg>@<version>`, or the image tag when shipped as a runtime image | tag, release, and `npm view <pkg>@<version>` or image |
| CLI tool | `v<semver>`; a list when a binary asset or image is distributed too | tag, release, and each extra entry |
| HACS integration | `v<semver>`; the HACS listing URL may follow as a list entry | tag, release, and `version` in `custom_components/<name>/manifest.json` at the tag equals the tag's version |
| Documentation-only | `<host>@<YYYY-MM-DD>`, optionally with the deploy commit SHA as a suffix | HEAD request to the deploy URL succeeds |

- **Tag:** `git rev-parse <tag>`.
- **Release:** `gh release view <tag> --json isDraft`; a draft fails.
- **Image:** `docker manifest inspect <image>`.

A hybrid project combines entries of several rows in one list; `artifact_kinds` in
`.github/release-skill-layer.yml` declares which rows apply.

## Claude plugin

All three checks must pass; a tag alone is insufficient.

1. `git rev-parse v<version>` and the release check for that tag.
2. `git show v<version>:<plugin-root>/.claude-plugin/plugin.json`: `name` and `version` equal the two parts of `artifact_ref`.
3. Marketplace probe: `.claude-plugin/marketplace.json` at HEAD lists the plugin at that version, in its `plugins[]` entry or, when the entries carry no version, in `metadata.version`.

A project may tag plugin releases in another form than `v<version>`; use its own tag then.
