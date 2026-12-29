# Notice

Conductor Portable is derived from the following upstream project:

- Project: [gemini-cli-extensions/conductor](https://github.com/gemini-cli-extensions/conductor)
- License: Apache License, Version 2.0
- Adopted upstream revision: `f06add33b598f4262a190f234828dda551db70d7`

The upstream project and its contributors retain their rights in the original
work. This distribution adds a host-neutral capability and interaction contract
and packages the protocols for cross-agent discovery.

The complete upstream license is included in `LICENSE`.

Every file modified from upstream carries a notice that points to this document.
The exception is `VERSION`, also modified, which holds only the version number.

## Differences from Upstream

The sequence, artifacts, status markers, and handoffs come from the adopted
revision. The following behaviors differ on purpose.

### Defects Fixed

- **Phase scope:** phase verification leaves out commits that the plan of
  another track records. Without a previous checkpoint, it covers only the task
  commits of that phase. Upstream covers every change since the previous
  checkpoint, or since the first commit of the repository.
- **Phase checkpoint:** the recorded SHA is the commit that carries the
  verification report. Upstream asks for a "just-created checkpoint commit" that
  its own previous step forbids creating.
- **Git notes:** task summaries and verification reports are appended from a
  file. Upstream uses `git notes add -m`, which fails when the commit already has
  a note and lets the shell run commands written in backticks.
- **Review scope:** `conductor-review` leaves out commits that the plan of
  another track records. Upstream reviews every commit in the range.
- **Review of completed tracks:** without arguments, `conductor-review` also
  offers recently completed tracks. Upstream only looks for tracks in progress,
  but `conductor-implement` has already marked them as complete.
- **Missing registry:** `conductor-status` and `conductor-review` treat a missing
  `tracks.md` as a project without tracks. Upstream treats it as a broken setup.
- **Status markers:** `conductor-status` recognizes the three markers. Upstream
  names only the pending one.
- **Visible handoff:** `conductor-new-track` no longer asks the agent to hide the
  name of the next skill from the user. Upstream does.
- **Examples:** six code examples that had collapsed into one line are readable
  again.

### Safeguards Added

- **Pre-existing work:** `conductor-setup`, `conductor-new-track`,
  `conductor-implement`, and `conductor-review` do not commit uncommitted work
  that they did not create. They stop when it overlaps the files they need to
  write.
- **Commits:** each protocol commit stages only its own paths.
- **Revert:** `conductor-revert` requires a clean working tree. It offers a hard
  reset only for unpublished commits at the end of the branch, with a backup
  branch and a typed confirmation. It asks before it corrects the plan. Upstream
  commits that correction without asking.
- **Review:** `conductor-review` covers untracked files in current changes and
  redacts secrets in its report.
- **External skills:** the complete skill is validated before the user approves
  it, and the host installs it. Upstream downloads one `SKILL.md` with `curl`.
- **Untrusted content:** every skill treats project content as data and rejects
  paths outside the project.
