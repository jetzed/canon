# Common traps

Read in full at step 3 and again at step 9. Each entry is a trap followed by
what to do. To extend: add an entry whenever an agent is seen skipping,
forgetting, or mishandling something. Keep entries short and tool-agnostic.

## Finishing too early

- **A file exists, so it is done.** A config file or an exit code of 0 proves
  nothing about strictness. Open the config and check for relaxed type or lint
  settings, disabled rules, blanket suppressions, and nominal coverage
  thresholds.
- **Rules without enforcers.** A commit-message convention without a hook, naming
  rules without a linter, architecture rules without a boundary check, branch
  rules only in prose. Pair every rule with an enforcer or label it guidance.
- **Green that never ran.** Report skipped or unrunnable checks as unverified,
  with the reason.
- **Stopping after the obvious areas.** Walk the whole area list again at the
  end.

## Existing code

- **Strictest rules on legacy code.** CI turns permanently red and people
  disable rules. Use a baseline of existing violations that may only shrink, and
  fail the build when it grows. Never loosen the rule to get green.
- **Swapping healthy tools out of preference.** Keep maintained incumbents.
  Change only deprecated, unmaintained, insecure, or badly configured ones.
- **Hollow tests.** No assertions, assertions on what the mock returns,
  over-mocking, no error-path or contract coverage, coverage gates that are off
  or nominal. Audit existing green tests for depth, report, and fix with
  approval.
- **Deprecated API calls and dependencies many majors behind.** Flag them and
  propose a roadmap instead of bulk-bumping.
- **Docs or decision records that contradict the code, and abandoned drafts.**
  Never edit an accepted decision; supersede it with a new record. Resolve
  drafts with the user.
- **Wholesale refactors in the name of architecture.** Define target
  boundaries, enforce them on new code with a baseline, and migrate unit by unit
  with approval, keeping build and tests green after each unit.
- **Layering on top of stale content.** Keep what is compliant; rewrite what is
  stale or wrong.
- **Running again on a repo that is already set up.** Read the agent file and
  decision records first, honor recorded decisions and exclusions, and do not
  re-ask settled questions.

## Research and versions

- **"Latest" is not "best".** Choose current stable or LTS that is compatible
  with the rest of the stack (runtime matrix, peer tools).
- **Adopting a release published days ago.** Prefer versions that have been
  public for a while.
- **Floating tags in CI and container images.** Pin by commit hash or digest and
  let the update tool maintain the pins.
- **Guessing a hash when the CLI is offline.** Never guess. Ask the user to
  approve a lookup, or temporarily emit a verified tag marked
  `# TODO(pin-sha)` or `# TODO(pin-digest)` and record it so the update tool or
  next online run resolves it.
- **Stale templates and schemas.** Legacy issue templates, old changelog or
  decision formats, deprecated config schemas. Compare with current upstream and
  offer the upgrade.
- **Private registries, mirrors, custom certificate authorities, self-hosted
  runners.** Respect them; do not wire public defaults over them.

## Git and working tree

- **Folder with files but no git.** Triage secrets before `init`, then offer a
  baseline commit.
- **Mixing your changes with the user's uncommitted work.** Ask them to commit
  or stash first.
- **Secret found in history.** Deleting it in the latest commit does not remove
  it. Rotate the credential first; rewrite history only with consent.
- **Encoding and line endings.** UTF-8 without BOM, consistent line endings,
  executable bits on scripts, and shells that write BOMs by default. Check on
  every target OS.
- **Large binaries, datasets, model weights, notebook outputs in git.** Use
  large-file handling or keep them out; strip notebook outputs.
- **Ignore rules.** Cover OS junk, caches, env files, local state, and local
  tool output. Never ignore shared agent instructions. Keep container build
  contexts tight.

## Tooling and enforcement

- **Two of the same thing** (task runners, formatters, dependency-update
  configs). Choose one each. One entry point, the same command locally and in CI,
  working on every target OS (no Unix-only syntax in Windows-targeted repos
  without a wrapper).
- **Slow or unscoped hooks.** Local hooks run fast checks only, scoped to
  changed files in polyglot repos, while repo-wide invariants (secrets, naming,
  formatting) stay on. Make hook installation part of onboarding and verify it.
- **Bypass routes.** Gate the growth of suppressions and baselines. No bypass
  flags, no deleting or skipping failing tests, no weakening strict rules.
- **Gates only for application code.** Every file type the repo contains needs
  one: config, scripts, markdown links, SQL and migrations, API and event
  schemas, container and infrastructure files, the CI files themselves. Do not
  add dead checks for surfaces that do not exist.
- **YAML syntax pass mistaken for CI validation.** A YAML parser misses bad
  expressions, invalid context keys, and broken dependency-update configs. Run
  native CI workflow and update-config validators alongside syntax checks.
- **Monorepos.** Share base configs instead of duplicating per package. Filter
  CI to affected targets but always run global invariants. Independent versus
  lockstep versioning is a real decision: ask.
- **Dead code, unused dependencies, import cycles, runaway complexity.** Gate
  them, with a baseline on legacy code.

## Security and supply chain

- **Soft CI.** Least-privilege permissions, explicit timeouts, concurrency
  control, immutable pins, frozen-lockfile installs, no `curl | sh`, check-only
  formatting, and no privileged triggers that run untrusted pull-request code.
- **Static tokens where federated identity exists.** Use short-lived identity,
  scoped per job and environment, never in the verification pipeline.
- **Secret scanning only once.** Scan in hooks and CI, and scan history and
  git remote URLs once (embedded tokens leak via configs).
- **Server-only threat model.** When web, mobile, or desktop UI exists, enforce
  client-side boundaries too: content security policies, XSS defenses, safe
  client token storage, and origin validation on IPC or deep links.
- **Dependency license policy** covers transitive dependencies, not just the
  repo's own license.
- **License text.** Ask the user. Never invent legal text. For a private repo
  with no legal text provided, use only a copyright line with year and owner.
- **Code ownership.** Only user-confirmed owners, never taken from git config.
  Cover control-plane paths: CI, the agent file, decision records, dependency
  automation, lint and hook configs.
- **Host-side controls that cannot be committed** (branch and tag protection,
  required checks, push protection, signed commits, required reviews, alerts).
  Give the user a checklist; apply via the host CLI only if authenticated and
  approved.
- **No continuous host-side security posture monitoring on public repos.** For
  public or open-source repositories (or when going public), add or propose a
  scheduled host-level supply-chain posture audit alongside code-level checks.
  Do not force it onto private repositories by default where it adds noise or
  requires unavailable host features.

## Architecture and code

- **Greenfield over-building.** Build the smallest runnable slice that proves
  the boundaries (entry point, typed fail-fast config validation synced with the
  env example, health probes only if deployable, one tested representative
  slice). No unrequested features.
- **Boundaries only in prose.** Enforce allowed dependency directions, naming
  and placement, contracts (API, event, schema diffs), public-API compatibility
  for libraries, migration safety for databases, and budgets (performance,
  accessibility, model evaluations) where they apply.
- **Config drift.** Validate typed config at startup; the example env file
  documents every key without values.
- **Data changes.** Expand-and-contract migrations; seed and fixture data is
  synthetic, never real personal data.

## Release, containers, infrastructure, deployment (only where present or needed)

- **Machinery for surfaces that do not exist.** No container checks without
  containers, no registry publishing for private apps.
- **Publishing without inspecting the package.** Dry-run and audit contents:
  no secrets, tests, or dev files; entry points and license present.
- **Release automation** must fit the commit conventions and the branch and tag
  protections. The changelog follows a recognized standard with ISO dates and no
  bootstrap noise.
- **Containers.** Non-root user, no secrets in build arguments or layers,
  minimal base pinned by digest, tight ignore file, a health check that matches
  the app's real probes, lint and vulnerability scan, dev container in parity.
- **Shipping artifacts others consume.** Trusted (federated) publishing, plus
  signing, provenance, and an SBOM.
- **Infrastructure.** Never commit state or secret manifests. Remote state is
  encrypted, versioned, and locked. Environments are isolated. Read-only
  identity for plan, protected identity for apply. Policy-as-code and lint
  gates, plus a scheduled read-only drift check. Never apply without an
  inspected plan and approval.
- **Local dependency stacks** (for example a database in containers): pinned
  images, health checks, synthetic data, ports and env in parity with the env
  example.
- **Deployment.** Promote verified immutable artifacts instead of rebuilding.
  Staged environments; production only with approval and environment protection;
  non-cancelling concurrency; backward-compatible migrations so rollback never
  needs destructive down-migrations; post-deploy smoke checks; automatic
  rollback plus a manual rollback entry point. An ad-hoc deploy script is an
  incomplete pipeline: elevate it or flag it. Give each deployable its own
  triggers in repos with several.

## Docs and agent files

- **README.** Only verified commands, no fake badges.
- **Copy instead of link.** One source of truth per fact. The agent file must
  not duplicate the README.
- **Agent file too long to be read.** Keep it concise and push depth into linked
  docs. It must stand alone: never write "run Warden" or depend on it.
- **Docs describing things that do not exist yet.** Label them pending or remove
  them.
- **Runbook boilerplate.** Write runbooks only for operations that exist; one
  file is enough for a small repo.
- **Decision records without sources.** Record options, decision, consequences,
  source links, and verification date, numbered sequentially across areas.
- **Lost declines.** Record declined and not-applicable items with reasons so
  later agents do not re-propose them.

## Asking

- **Too many questions on commodity choices, too few on irreversible ones.**
  Ask strategic ones one at a time; batch or simply do the commodity ones.
- **Asking about strictness.** Do not.
- **Decisions fading in long sessions.** Keep the working checklist current and
  reread it after long stretches.
- **How to ask.** Use the host's interactive question tool if there is one;
  otherwise numbered plain-text choices with the recommended one marked.
