"""Regression tests for Conductor's host-neutral protocol bindings."""

from __future__ import annotations

import re
import unittest
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
SKILLS = tuple(sorted((ROOT / "skills").glob("*/SKILL.md")))


class PortabilityContractTests(unittest.TestCase):
    def test_every_skill_is_self_contained_about_canonical_language_and_roots(self) -> None:
        for path in SKILLS:
            text = path.read_text(encoding="utf-8")
            with self.subTest(skill=path.parent.name):
                self.assertIn("canonical en-US", text)
                self.assertIn("<skill-root>", text)
                self.assertIn("<skills-root>", text)
                self.assertIn("explicitly designates", text)
                self.assertIn("higher-priority safety", text)
                self.assertIn("role-limited", text)
                self.assertIn("after normalization", text)
                self.assertIn("symlink", text)
                self.assertIn("absolute paths supplied by artifacts", text)
                self.assertIn("structured argument vectors", text)
                self.assertIn("NUL-delimited output", text)
                self.assertNotIn("skills/<skill-name>/SKILL.md", text)

    def test_protocols_do_not_hardcode_host_installation_paths(self) -> None:
        forbidden = (
            ".agents/skills/",
            ".agents/extensions/",
            ".geminiignore",
            "/conductor:",
        )
        for path in SKILLS:
            text = path.read_text(encoding="utf-8")
            for value in forbidden:
                with self.subTest(skill=path.parent.name, value=value):
                    self.assertNotIn(value, text)

    def test_setup_resolves_bundled_resources_from_skill_root(self) -> None:
        text = (ROOT / "skills/conductor-setup/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("<skill-root>/scripts/resume.py", text)
        self.assertIn("<skill-root>/assets/code_styleguides/", text)
        self.assertIn("<skill-root>/assets/workflow.md", text)
        self.assertIn("<skill-root>/assets/catalog.md", text)
        self.assertNotIn("python3 scripts/resume.py", text)

    def test_setup_and_new_track_never_stage_the_whole_conductor_tree(self) -> None:
        for relative in (
            "skills/conductor-setup/SKILL.md",
            "skills/conductor-new-track/SKILL.md",
        ):
            text = (ROOT / relative).read_text(encoding="utf-8")
            normalized = " ".join(text.split())
            with self.subTest(path=relative):
                self.assertNotIn("Stage the entire `conductor/` directory", text)
                self.assertIn("working tree baseline", normalized)
                self.assertIn("pre-existing changes", normalized)
                self.assertIn("Stage only", normalized)
                self.assertIn("staged diff contains no other paths", normalized)

    def test_implement_never_commits_preexisting_work(self) -> None:
        text = (ROOT / "skills/conductor-implement/SKILL.md").read_text(encoding="utf-8")
        normalized = " ".join(text.split())
        self.assertIn("working tree baseline", normalized)
        self.assertIn("Never stage, modify, or discard a baseline path", normalized)
        self.assertIn("git commit --only -- <paths>", normalized)
        self.assertIn("Stage only the Tracks Registry", normalized)
        self.assertIn("Stage only the modified project documents", normalized)
        self.assertIn("staged diff contains no other paths", normalized)

    def test_implement_halts_only_on_overlapping_changes(self) -> None:
        text = (ROOT / "skills/conductor-implement/SKILL.md").read_text(encoding="utf-8")
        normalized = " ".join(text.split())
        self.assertNotIn("If the baseline is dirty", normalized)
        self.assertIn("**Check Baseline Overlap:**", text)
        self.assertIn("the selected track's directory", normalized)
        self.assertIn("If any of them has pre-existing changes:** HALT", normalized)
        self.assertLess(
            text.index("**Select Track:**"), text.index("**Check Baseline Overlap:**")
        )
        self.assertLess(
            text.index("**Check Baseline Overlap:**"),
            text.index("**Update Status to 'In Progress':**"),
        )

    def test_phase_scope_never_starts_at_the_first_repository_commit(self) -> None:
        text = (ROOT / "skills/conductor-setup/assets/workflow.md").read_text(encoding="utf-8")
        normalized = " ".join(text.split())
        self.assertNotIn("all changes since the first commit", normalized)
        self.assertIn("the scope is the task commits recorded in this phase", normalized)
        self.assertIn("git show --name-only --format= <commit_sha>", normalized)

    def test_phase_scope_leaves_out_only_commits_recorded_by_another_track(self) -> None:
        text = (ROOT / "skills/conductor-setup/assets/workflow.md").read_text(encoding="utf-8")
        normalized = " ".join(text.split())
        self.assertNotIn("git diff --name-only <previous_checkpoint_sha> HEAD", normalized)
        self.assertIn("git rev-list <previous_checkpoint_sha>..HEAD", normalized)
        self.assertIn("`conductor/tracks/*/plan.md` and `conductor/archive/*/plan.md`", normalized)
        self.assertIn("Leave out a commit only when the plan of another track records it", normalized)
        self.assertIn("this track's `plan.md`, or in no plan, stay in scope", normalized)

    def test_phase_checkpoint_records_the_commit_with_the_report(self) -> None:
        text = (ROOT / "skills/conductor-setup/assets/workflow.md").read_text(encoding="utf-8")
        normalized = " ".join(text.split())
        self.assertIn("Do NOT create a new empty commit", normalized)
        self.assertNotIn("just-created checkpoint commit", normalized)
        self.assertIn("Use the hash of the target commit identified in step 6", normalized)

    def test_git_notes_keep_existing_text_and_never_reach_the_shell(self) -> None:
        text = (ROOT / "skills/conductor-setup/assets/workflow.md").read_text(encoding="utf-8")
        self.assertIn("git notes append -F <note_file> <commit_hash>", text)
        self.assertIn("git notes append -F <report_file> <target_commit_hash>", text)
        self.assertNotIn("git notes add", text)
        self.assertNotRegex(text, r"git notes \w+ -m")

    def test_review_leaves_out_only_commits_recorded_by_another_track(self) -> None:
        text = (ROOT / "skills/conductor-review/SKILL.md").read_text(encoding="utf-8")
        normalized = " ".join(text.split())
        self.assertIn("are not recorded in this track's `plan.md`", normalized)
        self.assertIn("`conductor/tracks/*/plan.md` and `conductor/archive/*/plan.md`", normalized)
        self.assertIn("If no plan records it, keep it in scope.", normalized)
        self.assertIn("**Commits Outside the Plan**", text)

    def test_review_offers_recently_completed_tracks(self) -> None:
        text = (ROOT / "skills/conductor-review/SKILL.md").read_text(encoding="utf-8")
        detect = text[text.index("**Auto-Detect Scope:**") : text.index("**Confirm Scope:**")]
        self.assertLess(detect.index("`[~]`"), detect.index("`[x]`"))
        self.assertIn("most recently completed", " ".join(detect.split()))

    def test_handoffs_never_hide_the_next_skill_from_the_user(self) -> None:
        for path in SKILLS:
            text = path.read_text(encoding="utf-8")
            with self.subTest(skill=path.parent.name):
                self.assertNotIn("without mentioning the skill", text)

    def test_code_examples_are_not_collapsed_into_one_line(self) -> None:
        collapsed = re.compile(r"(?<!`)`(?:bash|markdown) |```[ \t]+\S|\S[ \t]+```[ \t]*$", re.M)
        for path in (*SKILLS, ROOT / "skills/conductor-setup/assets/workflow.md"):
            text = path.read_text(encoding="utf-8")
            with self.subTest(path=path.relative_to(ROOT).as_posix()):
                self.assertIsNone(collapsed.search(text))
                self.assertEqual(len(re.findall(r"(?m)^\s*```", text)) % 2, 0)

    def test_registry_marker_is_the_authoritative_track_status(self) -> None:
        contract = (ROOT / "shared/artifact-contract.md").read_text(encoding="utf-8")
        self.assertIn("The marker in `tracks.md` is the authoritative status", contract)
        new_track = (ROOT / "skills/conductor-new-track/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("is the track's current status", new_track)

    def test_differences_from_upstream_are_declared(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        notice = (ROOT / "NOTICE.md").read_text(encoding="utf-8")
        self.assertNotIn("observable results stay the same", " ".join(readme.split()))
        self.assertIn("NOTICE.md#differences-from-upstream", readme)
        self.assertIn("## Differences from Upstream", notice)
        contributing = (ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8")
        self.assertNotIn("cla.developers.google.com", contributing)

    def test_external_skill_installation_is_pinned_and_host_neutral(self) -> None:
        for relative in (
            "skills/conductor-setup/SKILL.md",
            "skills/conductor-new-track/SKILL.md",
        ):
            text = (ROOT / relative).read_text(encoding="utf-8")
            with self.subTest(path=relative):
                self.assertIn("immutable revision", text)
                self.assertIn("host's workspace-scoped skill installer", text)
                self.assertIn("frontmatter", text)
                self.assertIn("official publisher", text)
                self.assertIn("complete skill tree", text)
                self.assertIn("does not establish safety", text)
                self.assertIn("repository owner", text)
                self.assertIn("treat it as 3p", text)
                self.assertIn("reject every symlink", text)
                self.assertIn("regular files", text)
                self.assertIn("without executing", text)
                self.assertNotIn("verified Conductor skill", text)
                self.assertNotIn("for your safety", text)
                self.assertNotIn("curl -sSL", text)
                self.assertLess(
                    text.index("**Validate Before Approval:**"),
                    text.index("**User Approval:**"),
                )

    def test_catalog_entries_are_immutable_and_well_formed(self) -> None:
        for path in (
            ROOT / "skills/conductor-setup/assets/catalog.md",
            ROOT / "skills/conductor-new-track/assets/catalog.md",
        ):
            text = path.read_text(encoding="utf-8")
            entries = text.split("\n### ")[1:]
            self.assertGreater(len(entries), 0)
            self.assertNotIn("raw.githubusercontent.com", text)
            self.assertNotRegex(text, r"/(?:main|master)/")
            self.assertIn("**Party semantics**", text)
            self.assertIn("- **Publisher**:", text)
            self.assertIn("\n### firebase-data-connect\n", text)
            self.assertNotIn("\n### firebase-data-connect-basics\n", text)
            for entry in entries:
                title = entry.splitlines()[0]
                with self.subTest(catalog=path, skill=title):
                    self.assertRegex(entry, r"(?m)^- \*\*Repository\*\*: [\w.-]+/[\w.-]+$")
                    self.assertRegex(entry, r"(?m)^- \*\*Publisher\*\*: [\w .-]+$")
                    self.assertRegex(entry, r"(?m)^- \*\*Revision\*\*: `[0-9a-f]{40}`$")
                    match = re.search(r"(?m)^- \*\*Path\*\*: `([^`]+/SKILL\.md)`$", entry)
                    if match is None:
                        self.fail("catalog entry has no valid skill path")
                    catalog_path = match.group(1)
                    parsed = PurePosixPath(catalog_path)
                    self.assertFalse(parsed.is_absolute())
                    self.assertNotIn("\\", catalog_path)
                    self.assertNotIn("..", parsed.parts)
                    self.assertNotIn(".", parsed.parts)
                    self.assertEqual(parsed.parts[0], "skills")
                    self.assertEqual(parsed.name, "SKILL.md")

    def test_status_parser_covers_every_normative_track_state(self) -> None:
        text = (ROOT / "skills/conductor-status/SKILL.md").read_text(encoding="utf-8")
        start = text.index("**Parsing Logic:**")
        parser_rule = text[start : text.index("For each track", start)]
        for marker in ("[ ]", "[~]", "[x]"):
            with self.subTest(marker=marker):
                self.assertIn(marker, parser_rule)

    def test_status_treats_missing_tracks_as_an_empty_project_plan(self) -> None:
        text = (ROOT / "skills/conductor-status/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("not a damaged setup", text)
        self.assertIn("zero tracks", text)
        self.assertIn("conductor-new-track", text)

    def test_hard_reset_requires_all_destructive_operation_gates(self) -> None:
        text = (ROOT / "skills/conductor-revert/SKILL.md").read_text(encoding="utf-8")
        normalized = " ".join(text.split())
        self.assertIn("working tree and index are clean", normalized)
        self.assertIn("contiguous suffix ending at `HEAD`", normalized)
        self.assertIn("not published to an upstream", normalized)
        self.assertIn("backup branch", normalized)
        self.assertIn("verify the backup ref", normalized)
        self.assertIn("RESET <branch> TO <base_sha>", normalized)
        self.assertIn("re-check every eligibility gate immediately before", normalized)

    def test_revert_requires_a_clean_baseline_for_every_strategy(self) -> None:
        text = (ROOT / "skills/conductor-revert/SKILL.md").read_text(encoding="utf-8")
        normalized = " ".join(text.split())
        self.assertIn("Before either strategy", normalized)
        self.assertIn("HALT before any revert command", normalized)
        self.assertIn("Stage only the corrected Implementation Plan", normalized)

    def test_revert_asks_before_correcting_the_plan(self) -> None:
        text = (ROOT / "skills/conductor-revert/SKILL.md").read_text(encoding="utf-8")
        step = " ".join(text.split("**Verify Plan State:**", 1)[1].split())
        self.assertIn("before you edit the file", step)
        self.assertLess(step.index("Yes/No question"), step.index("Perform the edit"))
        self.assertIn("If the user declined the correction", step)

    def test_review_redacts_secrets_and_preserves_preexisting_changes(self) -> None:
        text = (ROOT / "skills/conductor-review/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("[REDACTED]", text)
        self.assertIn("pre-existing changes", text)
        self.assertIn("only files changed by the review fixes", text)
        self.assertIn("git diff --cached", text)
        self.assertIn("baseline patches", text)

    def test_review_uses_content_complete_baseline_and_fail_safe_commits(self) -> None:
        text = (ROOT / "skills/conductor-review/SKILL.md").read_text(encoding="utf-8")
        lower = " ".join(text.lower().split())
        self.assertIn("--untracked-files=all", text)
        self.assertIn("NUL-delimited", text)
        self.assertIn("untracked content manifest", text)
        self.assertIn("compare the current staged patch", lower)
        self.assertIn("do not infer changes from porcelain status", lower)
        self.assertNotIn("if the baseline was dirty", lower)
        self.assertIn("**baseline overlap gate:**", lower)
        self.assertIn("if any of them overlap, or the review scope is `current`", lower)
        self.assertIn("do not stage, commit, archive, or delete", lower)
        self.assertIn("never stage, modify, or discard them", lower)
        self.assertIn("git commit --only -- <paths>", lower)
        self.assertIn("verify the baseline patches and untracked manifest are unchanged", lower)

    def test_review_allows_current_changes_before_first_track(self) -> None:
        text = (ROOT / "skills/conductor-review/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("track-based review is unavailable", text)
        self.assertIn("reviewing current changes remains available", text)
        self.assertIn("**Current changes:**", text)
        self.assertIn("git diff --cached", text)
        self.assertIn("untracked files", text)

    def test_review_archive_stages_source_destination_and_registry(self) -> None:
        text = (ROOT / "skills/conductor-review/SKILL.md").read_text(encoding="utf-8")
        normalized = " ".join(text.split())
        self.assertIn("source track path", normalized)
        self.assertIn("destination archived track path", normalized)
        self.assertIn("Tracks Registry", normalized)
        self.assertIn("source deletion and destination addition or rename", normalized)

    def test_readme_documents_harness_scoped_full_package_installation(self) -> None:
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("Install all skills for one harness", text)
        self.assertIn("--skill '*'", text)
        self.assertIn("--agent claude-code", text)
        self.assertIn("--agent codex", text)
        self.assertIn("--agent gemini-cli", text)
        self.assertIn("--agent opencode", text)
        self.assertIn("--agent hermes-agent", text)
        self.assertIn("HERMES_HOME", text)
        self.assertIn("does not install handoff dependencies", text)
        self.assertNotIn("en-US", text)
        self.assertNotIn("English", text)
        self.assertNotRegex(text, r"(?i)\blanguage\b")

    def test_readme_explains_original_conductor_equivalence_and_adaptation(self) -> None:
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        intro = " ".join(text[: text.index("## Choose This Package When")].split())
        self.assertIn("portable version of the original Conductor project", intro)
        self.assertIn("gemini-cli-extensions/conductor", intro)
        self.assertIn("behavioral equivalence", intro)
        self.assertIn("sequence, status markers, confirmations, Git checkpoints", intro)
        self.assertIn("any compatible agent or harness", intro)
        self.assertIn("original repository's six workflows", intro)

    def test_files_modified_from_upstream_carry_a_notice(self) -> None:
        modified = [
            ".gitignore",
            "CONTRIBUTING.md",
            "README.md",
            "skills/conductor-new-track/assets/catalog.md",
            "skills/conductor-setup/assets/catalog.md",
            "skills/conductor-setup/assets/workflow.md",
            "skills/conductor-setup/scripts/resume.py",
            *(str(p.relative_to(ROOT)) for p in (ROOT / "skills").glob("*/SKILL.md")),
        ]
        for name in modified:
            with self.subTest(file=name):
                text = (ROOT / name).read_text(encoding="utf-8")
                self.assertIn("Modified from the original Conductor", text)


if __name__ == "__main__":
    unittest.main()
