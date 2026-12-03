# Changelog

All notable changes to the Render plugin are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.5.1] - 2026-12-03

### Changed

- Synced `render-migrate-from-heroku` to `render-oss/skills` 8f74e78. The skill no longer tells you to set up a local Heroku MCP server. It uses one only if it's already connected. Otherwise it reads dyno sizes, add-on plans, Postgres details and config var names with read-only Heroku CLI commands, each of which goes through your command approval.

## [0.5.0] - 2026-11-27

### Changed

- Refreshed all 22 bundled skills from `render-oss/skills`, including Blueprint planning and approval through MCP or CLI, explicit workspace selection, and durable Workflows flows and recovery guidance.
- Synced `render-workflows` to `render-oss/skills` 74dc11d: a guided first-time onboarding path, TypeScript as the default for new projects, and guidance on sleep and task invocation.
- Replaced inline Render CLI installer examples with official installation links, including the GitHub Actions example in `render-cli` that downloaded `install.sh` and ran it with `sudo sh`. The sync now does this in `scripts/export-skills.py` and fails if a download-and-run installer remains. Updated the README installation guidance and removed an illustrative installer command from the earlier changelog entry.
- Shared reference files that upstream copies into several skills now ship once, in `shared/references/`, with skill links pointing there. This removes 39 duplicate files. The sync checks that every relative link still resolves.

### Fixed

- Quoted the validation hook's plugin path so it works when the installation path contains spaces.

## [0.4.1] - 2026-10-27

### Changed

- The `render.yaml` hook no longer runs the Render CLI. It asks Claude to run `render blueprints validate`, so validation goes through your normal command approval instead of using your Render login automatically.
- Replaced the plugin icon with a plain SVG and pointed CLI install hints at the Render documentation instead of an inline shell installer.

### Added

- `privacyPolicyUrl` in `plugin.json`.

### Removed

- `scripts/validate-render-yaml.sh`. Run `render blueprints validate` directly.

## [0.4.0] - 2026-10-27

### Added

- Bundled the `render-sandboxes` skill and six reference files from `render-oss/skills`, covering SDK and CLI usage, creation options, environment and access, snapshots, and troubleshooting. The plugin now includes 22 skills.

## [0.3.0] - 2026-10-08

### Changed

- Synced all 21 bundled skills from `render-oss/skills` release `skills-v1.0.0`: shared, single-sourced reference content across skills, doc retrieval that does not require `curl`, and the Render Workflows skill updated for SDK 1.x.

### Removed

- Reference files replaced by shared references: `render-deploy/references/blueprint-spec.md`, `render-disks/references/sizing-and-snapshots.md`, `render-networking/references/troubleshooting.md`, `render-scaling/references/instance-types.md`, and `render-web-services/references/deploy-lifecycle.md`.

## [0.2.1] - 2026-08-03

### Changed

- Synced the bundled deploy, debug, monitoring, MCP, and Heroku migration guidance from `render-oss/skills`.

## [0.2.0] - 2026-07-06

### Added

- Bundled the Render MCP server, preconfigured over OAuth (`.mcp.json`), so Claude can manage services, deploys, logs, metrics, and databases directly — no API key required.
- README section documenting the MCP server, its OAuth sign-in flow, and how it complements the Render CLI.

## [0.1.0] - Initial release

### Added

- Skills covering deploying, debugging, and monitoring applications on Render, including blueprints, web services, static sites, background workers, cron jobs, Postgres, key-value stores, disks, domains, networking, scaling, environment variables, Docker, private services, the Render CLI, and Heroku migration.
- `render-assistant` agent.
- `deploy-to-render` and `check-render-status` slash commands.
- `render.yaml` validation hook.

[0.5.1]: https://github.com/render-oss/render-plugin-claude-code/releases/tag/v0.5.1
[0.5.0]: https://github.com/render-oss/render-plugin-claude-code/releases/tag/v0.5.0
[0.4.1]: https://github.com/render-oss/render-plugin-claude-code/releases/tag/v0.4.1
[0.4.0]: https://github.com/render-oss/render-plugin-claude-code/releases/tag/v0.4.0
[0.3.0]: https://github.com/render-oss/render-plugin-claude-code/releases/tag/v0.3.0
[0.2.1]: https://github.com/render-oss/render-plugin-claude-code/releases/tag/v0.2.1
[0.2.0]: https://github.com/render-oss/render-plugin-claude-code/releases/tag/v0.2.0
[0.1.0]: https://github.com/render-oss/render-plugin-claude-code/releases/tag/v0.1.0
