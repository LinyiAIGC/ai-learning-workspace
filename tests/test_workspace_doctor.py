import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "workspace-template" / ".agents" / "tools" / "workspace_doctor.py"
START = "<!-- ai-learning-workspace:topic-index:start -->"
END = "<!-- ai-learning-workspace:topic-index:end -->"


def write_text(path, text, newline=""):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline=newline) as handle:
        handle.write(text)


def read_text(path):
    with open(path, "r", encoding="utf-8", newline="") as handle:
        return handle.read()


def inline_list(values):
    return "[" + ", ".join(values) + "]"


def write_readme(root, block_content="暂无主题", prefix="", suffix="", eol="\n"):
    text = prefix + START + eol + block_content + eol + END + suffix
    write_text(root / "README.md", text)
    return text


def init_workspace(root, eol="\n"):
    write_text(root / "AGENTS.md", "# Learning Workspace\n\nRules.\n")
    write_text(root / ".agents" / "root-allowlist.txt", "# user allowlist\n")
    write_readme(root, eol=eol)


def make_topic(
    root,
    section,
    name,
    title,
    status="learning",
    updated="2026-12-29",
    aliases=None,
    tags=None,
    mastery=None,
    next_review=None,
    entry_name="README.md",
    h1=None,
    body="",
):
    aliases = aliases or []
    tags = tags or []
    heading = h1 if h1 is not None else title
    lines = [
        "---",
        "title: {}".format(title),
        "aliases: {}".format(inline_list(aliases)),
        "tags: {}".format(inline_list(tags)),
        "status: {}".format(status),
    ]
    if mastery is not None:
        lines.append("mastery: {}".format(mastery))
    if next_review is not None:
        lines.append("next_review: {}".format(next_review))
    lines.append("updated: {}".format(updated))
    lines.append("---")
    lines.append("")
    lines.append("# {}".format(heading))
    lines.append("")
    lines.append(body)
    text = "\n".join(lines) + "\n"
    topic_dir = root / section / name if section else root / name
    write_text(topic_dir / entry_name, text)
    return topic_dir


def run_doctor(root, *args):
    environment = os.environ.copy()
    environment["PYTHONIOENCODING"] = "utf-8"
    command = [sys.executable, str(SCRIPT), "--root", str(root)]
    command.extend(args)
    return subprocess.run(
        command,
        cwd=str(REPO_ROOT),
        env=environment,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def run_json(root, *args):
    result = run_doctor(root, *(list(args) + ["--json"]))
    return result, json.loads(result.stdout)


class WorkspaceDoctorTests(unittest.TestCase):
    def test_empty_workspace_passes(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            init_workspace(root)
            result, data = run_json(root, "check")
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            self.assertTrue(data["ok"])
            self.assertEqual(data["errors"], [])

    def test_root_file_is_warning(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            init_workspace(root)
            write_text(root / "notes.txt", "ordinary file\n")
            result, data = run_json(root, "check")
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            self.assertTrue(data["ok"])
            self.assertTrue(any(item["code"] == "root_not_allowed" for item in data["warnings"]))

    def test_metadata_errors_are_reported(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            init_workspace(root)
            (root / "topics" / "no-entry").mkdir(parents=True)
            no_fields = root / "topics" / "no-fields"
            write_text(no_fields / "README.md", "# No fields\n")
            bad_fields = root / "topics" / "bad-fields"
            write_text(
                bad_fields / "README.md",
                (
                    "---\n"
                    "title: Bad\n"
                    "status: unknown\n"
                    "mastery: expert\n"
                    "next_review: 2026-13-40\n"
                    "updated: 2026-99-99\n"
                    "---\n\n# Bad\n"
                ),
            )
            make_topic(root, "archive", "learning-in-archive", "Learning in archive", status="learning")
            make_topic(root, "topics", "archived-in-topics", "Archived in topics", status="archived")

            result, data = run_json(root, "check")
            self.assertEqual(result.returncode, 1)
            codes = {item["code"] for item in data["errors"]}
            self.assertIn("missing_entry", codes)
            self.assertIn("missing_field", codes)
            self.assertIn("invalid_status", codes)
            self.assertIn("invalid_mastery", codes)
            self.assertIn("invalid_next_review", codes)
            self.assertIn("invalid_updated", codes)
            self.assertIn("status_location_conflict", codes)

    def test_context_entry_wins_over_readme(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            init_workspace(root)
            topic = root / "topics" / "context-priority"
            write_text(topic / "README.md", "# Course Repo README\n\nThis is a repo description.\n")
            write_text(
                topic / "CONTEXT.md",
                (
                    "---\n"
                    "title: Context Wins\n"
                    "aliases: []\n"
                    "tags: [llm]\n"
                    "status: learning\n"
                    "mastery: familiar\n"
                    "updated: 2026-12-29\n"
                    "---\n\n# Context Wins\n"
                ),
            )
            write_result = run_doctor(root, "index", "--write")
            self.assertEqual(write_result.returncode, 0, write_result.stderr + write_result.stdout)
            check_result, data = run_json(root, "check")
            self.assertEqual(check_result.returncode, 0, check_result.stderr + check_result.stdout)
            self.assertTrue(data["ok"])
            find_result, find_data = run_json(root, "find", "context")
            self.assertEqual(find_result.returncode, 0)
            self.assertEqual(find_data["results"][0]["title"], "Context Wins")
            self.assertEqual(find_data["results"][0]["mastery_label"], "熟悉")
            self.assertTrue(find_data["results"][0]["entry"].endswith("CONTEXT.md"))

    def test_index_write_preserves_outside_and_newlines(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            init_workspace(root)
            prefix = "# Learning Workspace\r\n\r\nIntro with `inline code`.\r\n\r\n"
            suffix = "\r\n\r\nTail text stays exactly.\r\n"
            before = write_readme(root, block_content="old content", prefix=prefix, suffix=suffix, eol="\r\n")
            start = before.index(START)
            end = before.index(END) + len(END)
            old_prefix = before[:start]
            old_suffix = before[end:]

            make_topic(root, "topics", "alpha", "Alpha", mastery="novice")
            result = run_doctor(root, "index", "--write")
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            after = read_text(root / "README.md")
            self.assertTrue(after.startswith(old_prefix))
            self.assertTrue(after.endswith(old_suffix))
            self.assertIn("Alpha", after)
            self.assertIn("初学", after)
            self.assertNotIn("old content", after)
            self.assertIn("\r\n", after)
            self.assertNotIn("Intro with `inline code`.\n", after)

    def test_index_sorting_mastery_and_markdown_escaping(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            init_workspace(root)
            make_topic(root, "topics", "zeta", "Zeta", status="learning", mastery="novice")
            make_topic(root, "topics", "alpha", "A | B", status="learning", mastery="familiar", tags=["x|y", "z"])
            make_topic(root, "topics", "rev", "Review Topic", status="review", mastery="familiar")
            make_topic(root, "topics", "todo", "Todo Topic", status="todo")
            make_topic(root, "topics", "paused", "Paused", status="paused")
            make_topic(root, "topics", "mastered", "Mastered", status="mastered", mastery="proficient")
            make_topic(root, "archive", "old", "Old", status="archived", mastery="mastered")

            result = run_doctor(root, "index", "--write")
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            text = read_text(root / "README.md")
            positions = [
                text.index(name)
                for name in ("A \\| B", "Zeta", "Review Topic", "Todo Topic", "Paused", "Mastered", "Old")
            ]
            self.assertEqual(positions, sorted(positions))
            self.assertNotIn("| 更新 |", text)
            self.assertIn("| 主题 | 入口 | 状态 | 掌握度 | 标签 |", text)
            self.assertIn("x\\|y, z", text)
            self.assertIn("学习中", text)
            self.assertIn("待复习", text)
            self.assertIn("待开始", text)
            self.assertIn("熟练", text)

    def test_updated_and_next_review_changes_do_not_invalidate_index(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            init_workspace(root)
            topic = make_topic(
                root,
                "topics",
                "alpha",
                "Alpha",
                updated="2026-12-01",
                next_review="2026-12-10",
                mastery="novice",
            )
            write_result = run_doctor(root, "index", "--write")
            self.assertEqual(write_result.returncode, 0, write_result.stderr + write_result.stdout)

            entry = topic / "README.md"
            entry_text = (
                read_text(entry)
                .replace("updated: 2026-12-01", "updated: 2026-12-29")
                .replace("next_review: 2026-12-10", "next_review: 2027-01-15")
            )
            write_text(entry, entry_text)

            check_result, check_data = run_json(root, "check")
            self.assertEqual(check_result.returncode, 0, check_result.stderr + check_result.stdout)
            self.assertTrue(check_data["ok"])
            index_result, index_data = run_json(root, "index")
            self.assertEqual(index_result.returncode, 0, index_result.stderr + index_result.stdout)
            self.assertFalse(index_data["changed"])

            # Updating mastery SHOULD require index refresh
            write_text(entry, entry_text.replace("mastery: novice", "mastery: familiar"))
            index_result2, index_data2 = run_json(root, "index")
            self.assertEqual(index_result2.returncode, 1)
            self.assertTrue(index_data2["changed"])

    def test_index_write_with_metadata_errors_returns_one(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            init_workspace(root)
            make_topic(root, "topics", "valid", "Valid Topic")
            bad = root / "topics" / "bad"
            write_text(
                bad / "README.md",
                "---\ntitle: Bad Topic\nstatus: invalid\nupdated: 2026-12-29\n---\n\n# Bad Topic\n",
            )

            result = run_doctor(root, "index", "--write", "--json")
            self.assertEqual(result.returncode, 1, result.stderr + result.stdout)
            data = json.loads(result.stdout)
            self.assertTrue(data["written"])
            self.assertTrue(any(item["code"] == "invalid_status" for item in data["errors"]))
            text = read_text(root / "README.md")
            self.assertIn("Valid Topic", text)
            self.assertNotIn("Bad Topic", text)

    def test_find_matches_and_orders_fields(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            init_workspace(root)
            make_topic(root, "topics", "exact", "Exact Topic", aliases=["attention"], tags=["llm"])
            make_topic(root, "topics", "contains", "Attention Notes", tags=[])
            make_topic(root, "topics", "tag", "Tag Topic", tags=["Attention"])
            make_topic(root, "topics", "attention-dir", "Directory Topic")
            make_topic(root, "topics", "h1", "Hidden Topic", h1="Hidden Attention Heading")

            result, data = run_json(root, "find", "attention")
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            titles = [item["title"] for item in data["results"]]
            self.assertEqual(titles[:4], ["Exact Topic", "Attention Notes", "Hidden Topic", "Tag Topic"])
            self.assertIn("Directory Topic", titles)
            self.assertIn("别名", data["results"][0]["matched_fields"])

            h1_result, h1_data = run_json(root, "find", "hidden attention")
            self.assertEqual(h1_result.returncode, 0)
            self.assertEqual(h1_data["results"][0]["title"], "Hidden Topic")

    def test_find_requires_all_terms_and_prefers_exact_phrase(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            init_workspace(root)
            make_topic(
                root,
                "topics",
                "transformer-learning",
                "Transformer 原理学习",
                aliases=["注意力机制 笔记"],
            )
            make_topic(root, "topics", "exact-phrase", "Transformer 笔记")
            make_topic(root, "topics", "only", "Transformer Only")

            result, data = run_json(root, "find", "transformer 笔记")
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            titles = [item["title"] for item in data["results"]]
            self.assertEqual(titles[0], "Transformer 笔记")
            self.assertIn("Transformer 原理学习", titles)
            self.assertNotIn("Transformer Only", titles)
            combined = next(item for item in data["results"] if item["title"] == "Transformer 原理学习")
            self.assertIn("标题", combined["matched_fields"])
            self.assertIn("别名", combined["matched_fields"])

    def test_review_lists_due_overdue_status_review_and_upcoming(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            init_workspace(root)
            make_topic(
                root,
                "topics",
                "overdue",
                "Overdue Topic",
                status="learning",
                mastery="novice",
                next_review="2026-12-20",
            )
            make_topic(
                root,
                "topics",
                "today",
                "Due Today",
                status="mastered",
                mastery="proficient",
                next_review="2026-12-29",
            )
            make_topic(
                root,
                "topics",
                "flag-only",
                "Flag Review Only",
                status="review",
                mastery="familiar",
            )
            make_topic(
                root,
                "topics",
                "upcoming",
                "Upcoming Review",
                status="learning",
                next_review="2027-01-10",
            )
            make_topic(
                root,
                "archive",
                "archived-overdue",
                "Archived Overdue",
                status="archived",
                next_review="2026-01-01",
            )

            result, data = run_json(root, "review", "--as-of", "2026-12-29")
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            self.assertEqual(data["as_of"], "2026-12-29")
            due_titles = [item["title"] for item in data["due"]]
            self.assertEqual(due_titles, ["Overdue Topic", "Due Today", "Flag Review Only"])
            self.assertEqual(data["due"][0]["reasons"], ["已逾期"])
            self.assertEqual(data["due"][1]["reasons"], ["今日到期"])
            self.assertEqual(data["due"][2]["reasons"], ["待复习状态"])
            self.assertEqual([item["title"] for item in data["upcoming"]], ["Upcoming Review"])

            text = run_doctor(root, "review", "--as-of", "2026-12-29").stdout
            self.assertIn("需要复习（3 个）", text)
            self.assertIn("后续已排期（1 个）", text)

            bad = run_doctor(root, "review", "--as-of", "2026-99-99")
            self.assertEqual(bad.returncode, 2)

    def test_links_check_relative_and_skip_external(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            init_workspace(root)
            make_topic(
                root,
                "topics",
                "links",
                "Links",
                body=(
                    "[ok](../../AGENTS.md)\n"
                    "[broken](missing.md)\n"
                    "[external](https://example.com/not-local)\n"
                    "[anchor](#section)\n"
                ),
            )
            write_result = run_doctor(root, "index", "--write")
            self.assertEqual(write_result.returncode, 0, write_result.stderr + write_result.stdout)
            result, data = run_json(root, "check")
            self.assertEqual(result.returncode, 1)
            broken = [item for item in data["errors"] if item["code"] == "broken_link"]
            self.assertEqual(len(broken), 1)
            self.assertIn("missing.md", broken[0]["message"])
            self.assertFalse(any("example.com" in item["message"] for item in data["errors"]))

    def test_index_write_refuses_missing_or_duplicate_markers(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            init_workspace(root)
            no_markers = "# Learning Workspace\n\nNo markers here.\n"
            write_text(root / "README.md", no_markers)
            result = run_doctor(root, "index", "--write")
            self.assertEqual(result.returncode, 2)
            self.assertEqual(read_text(root / "README.md"), no_markers)

            duplicate = "# Learning Workspace\n\n" + START + "\n暂无主题\n" + START + "\n暂无主题\n" + END + "\n"
            write_text(root / "README.md", duplicate)
            result = run_doctor(root, "index", "--write", "--json")
            self.assertEqual(result.returncode, 2)
            self.assertEqual(read_text(root / "README.md"), duplicate)
            data = json.loads(result.stdout)
            self.assertFalse(data["ok"])

    def test_json_outputs_are_parseable(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            init_workspace(root)
            make_topic(root, "topics", "json-topic", "JSON Topic")

            check_result, check_data = run_json(root, "check")
            self.assertEqual(check_result.returncode, 1)
            self.assertFalse(check_data["ok"])
            self.assertIsInstance(check_data["errors"], list)

            index_result = run_doctor(root, "index", "--json")
            self.assertEqual(index_result.returncode, 1)
            index_data = json.loads(index_result.stdout)
            self.assertTrue(index_data["changed"])
            self.assertFalse(index_data["written"])

            find_result, find_data = run_json(root, "find", "json")
            self.assertEqual(find_result.returncode, 0)
            self.assertEqual(find_data["results"][0]["title"], "JSON Topic")

    def test_version_flag(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            init_workspace(root)
            result = run_doctor(root, "--version")
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            self.assertIn("workspace_doctor v0.2.0", result.stdout)

    def test_links_check_covers_topic_notes_reviews_roadmap_and_builds_backlinks(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            init_workspace(root)
            make_topic(root, "topics", "ml", "ML", entry_name="CONTEXT.md")
            write_text(root / "topics" / "ml" / "roadmap.md", "[bad-roadmap](notes/missing.md)\n")
            write_text(root / "topics" / "ml" / "notes" / "01.md", "[ok](../CONTEXT.md)\n[bad-note](02.md)\n")
            write_text(root / "topics" / "ml" / "reviews" / "r1.md", "[bad-review](../notes/nope.md)\n")
            write_text(
                root / "builds" / "demo" / "README.md",
                "[ok](../../topics/ml/CONTEXT.md)\n[bad-build](../../topics/gone/CONTEXT.md)\n",
            )
            # External repos/ READMEs must NOT be checked by workspace_doctor
            write_text(root / "repos" / "upstream" / "README.md", "[external-broken](does-not-exist.md)\n")
            # Scratch paths written in inline backticks must NOT trigger broken_link
            write_text(
                root / "topics" / "ml" / "CONTEXT.md",
                (
                    "---\n"
                    "title: ML\n"
                    "status: learning\n"
                    "updated: 2026-12-30\n"
                    "---\n\n"
                    "# ML\n\n"
                    "- 临时日志：`assets/scratch/deleted.log`\n"
                ),
            )
            self.assertEqual(run_doctor(root, "index", "--write").returncode, 0)
            result, data = run_json(root, "check")
            self.assertEqual(result.returncode, 1)
            broken_paths = {item["path"] for item in data["errors"] if item["code"] == "broken_link"}
            self.assertEqual(
                broken_paths,
                {
                    "topics/ml/roadmap.md",
                    "topics/ml/notes/01.md",
                    "topics/ml/reviews/r1.md",
                    "builds/demo/README.md",
                },
            )

    def test_tiered_storage_buckets_allowed_linked_and_scanned(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            init_workspace(root)
            (root / "repos" / "nanoGPT" / ".git").mkdir(parents=True)
            write_text(root / "repos" / "nanoGPT" / "model.py", "class GPT: pass\n")
            write_text(root / "builds" / "mini-gpt" / "pyproject.toml", "[project]\nname='mini-gpt'\n")
            write_text(root / "assets" / "materials" / "attention.pdf", "%PDF-1.4\n")
            write_text(root / "assets" / "scratch" / "tiny.txt", "temp\n")

            make_topic(
                root,
                "topics",
                "transformer",
                "Transformer",
                entry_name="CONTEXT.md",
                body=(
                    "- 源码：[repos/nanoGPT](../../repos/nanoGPT)\n"
                    "- 项目：[builds/mini-gpt](../../builds/mini-gpt)\n"
                    "- 资料：[attention.pdf](../../assets/materials/attention.pdf)\n"
                ),
            )
            self.assertEqual(run_doctor(root, "index", "--write").returncode, 0)
            check_result, check_data = run_json(root, "check")
            self.assertEqual(check_result.returncode, 0, check_result.stdout)
            self.assertEqual(check_data["warnings"], [])

            # Scan each bucket directly
            scan_repos, repos_data = run_json(root, "scan", "repos")
            self.assertEqual(scan_repos.returncode, 0)
            self.assertEqual(repos_data["directories"][0]["name"], "nanoGPT")
            self.assertIn("git", repos_data["directories"][0]["markers"])

            # Removing a linked material triggers broken_link
            (root / "assets" / "materials" / "attention.pdf").unlink()
            broken_res, broken_data = run_json(root, "check")
            self.assertEqual(broken_res.returncode, 1)
            self.assertTrue(any(item["code"] == "broken_link" for item in broken_data["errors"]))

    def test_move_protects_top_level_buckets_but_allows_moving_into_them(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            init_workspace(root)
            write_text(root / "paper.pdf", "pdf\n")
            write_text(root / "repos" / "demo" / "a.py", "x=1\n")

            bad_plan = self.write_plan(root, ["repos\tarchive/repos"])
            bad_res, bad_data = run_json(root, "move", "--plan", bad_plan)
            self.assertEqual(bad_res.returncode, 1)
            self.assertEqual(bad_data["errors"][0]["code"], "plan_invalid")

            good_plan = self.write_plan(root, ["paper.pdf\tassets/materials/paper.pdf"])
            good_res, good_data = run_json(root, "move", "--plan", good_plan, "--apply")
            self.assertEqual(good_res.returncode, 0, good_res.stdout)
            self.assertTrue((root / "assets" / "materials" / "paper.pdf").is_file())

    def make_adopted(self, root, rel, title, **kwargs):
        topic_dir = make_topic(root, "", rel, title, entry_name="CONTEXT.md", **kwargs)
        adopted = root / ".agents" / "adopted.txt"
        previous = read_text(adopted) if adopted.exists() else "# adopted\n"
        write_text(adopted, previous + rel + "\n")
        return topic_dir

    def test_adopted_topic_is_indexed_found_reviewed_and_allowed_in_place(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            init_workspace(root)
            write_text(root / "cs231n" / "README.md", "# CS231n\n\ncourse repo readme\n")
            self.make_adopted(root, "cs231n", "CS231n 视觉课程", aliases=["stanford vision"], next_review="2026-12-28")
            self.make_adopted(root, "courses/rust-book", "Rust 官方教程")

            write_result = run_doctor(root, "index", "--write")
            self.assertEqual(write_result.returncode, 0, write_result.stderr + write_result.stdout)
            readme = read_text(root / "README.md")
            self.assertIn("(cs231n/CONTEXT.md)", readme)
            self.assertIn("(courses/rust-book/CONTEXT.md)", readme)

            result, data = run_json(root, "check")
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertEqual(data["warnings"], [])

            _, by_alias = run_json(root, "find", "stanford")
            self.assertEqual(by_alias["results"][0]["entry"], "cs231n/CONTEXT.md")
            _, by_path = run_json(root, "find", "courses/rust-book")
            self.assertEqual(by_path["results"][0]["title"], "Rust 官方教程")
            _, review_data = run_json(root, "review", "--as-of", "2026-12-29")
            self.assertEqual([item["title"] for item in review_data["due"]], ["CS231n 视觉课程"])
            self.assertEqual(read_text(root / "cs231n" / "README.md"), "# CS231n\n\ncourse repo readme\n")

    def test_adopted_registry_errors(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            init_workspace(root)
            make_topic(root, "topics", "kept", "Kept")
            (root / "no-entry").mkdir()
            write_text(
                root / ".agents" / "adopted.txt",
                "gone\n../outside\ntopics/kept\nno-entry\n",
            )
            run_doctor(root, "index", "--write")
            result, data = run_json(root, "check")
            self.assertEqual(result.returncode, 1)
            codes = sorted(item["code"] for item in data["errors"])
            self.assertEqual(codes, ["adopted_invalid", "adopted_invalid", "adopted_missing", "missing_entry"])

    def test_adopted_topic_cannot_be_archived(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            init_workspace(root)
            self.make_adopted(root, "old-course", "老课程", status="archived")
            _, data = run_json(root, "check")
            self.assertIn("status_location_conflict", [item["code"] for item in data["errors"]])

    def test_scan_lists_existing_content_without_changes(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            init_workspace(root)
            write_text(root / "old-course" / "AGENTS.md", "rules\n")
            write_text(root / "old-course" / "package.json", "{}\n")
            write_text(root / "old-course" / "src" / "main.js", "x\n")
            write_text(root / "old-course" / "node_modules" / "dep" / "index.js", "skipped\n")
            (root / "old-course" / ".git").mkdir()
            write_text(root / "notes.txt", "note\n")
            before = read_text(root / ".agents" / "root-allowlist.txt")

            result, data = run_json(root, "scan")
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            self.assertEqual(data["unregistered"], ["notes.txt", "old-course"])
            directory = data["directories"][0]
            self.assertEqual(directory["name"], "old-course")
            self.assertEqual(directory["files"], 3)
            self.assertEqual(directory["markers"], ["git", "project", "agent"])
            self.assertEqual(data["files"][0]["name"], "notes.txt")
            self.assertEqual(data["written"], 0)
            self.assertEqual(read_text(root / ".agents" / "root-allowlist.txt"), before)

            text_result = run_doctor(root, "scan", "--limit", "0")
            self.assertEqual(text_result.returncode, 0)
            self.assertIn("未登记 2 个", text_result.stdout)
            self.assertNotIn("- old-course/", text_result.stdout)

    def test_scan_write_allowlist_appends_once_and_keeps_content(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            init_workspace(root)
            write_text(root / ".agents" / "root-allowlist.txt", "# user allowlist\nkept-item")
            write_text(root / "old-course" / "main.py", "print(1)\n")
            write_text(root / "notes.txt", "note\n")
            self.make_adopted(root, "legacy", "Legacy")

            result, data = run_json(root, "scan", "--write-allowlist")
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            self.assertEqual(data["written"], 2)
            self.assertEqual(
                read_text(root / ".agents" / "root-allowlist.txt"),
                "# user allowlist\nkept-item\nnotes.txt\nold-course\n",
            )
            states = {item["name"]: item["state"] for item in data["directories"]}
            self.assertEqual(states, {"legacy": "adopted", "old-course": "allowlisted"})

            _, again = run_json(root, "scan", "--write-allowlist")
            self.assertEqual(again["written"], 0)
            self.assertEqual(again["unregistered"], [])
            self.assertTrue((root / "old-course" / "main.py").is_file())

            run_doctor(root, "index", "--write")
            check_result, check_data = run_json(root, "check")
            self.assertEqual(check_result.returncode, 0, check_result.stdout)
            self.assertEqual(check_data["warnings"], [])

    def make_messy_workspace(self, root):
        init_workspace(root)
        write_text(root / "a.txt", "a\n")
        write_text(root / "笔记 final.docx", "b\n")
        write_text(root / "新建文件夹 (2)" / "x" / "c.md", "c\n")
        write_text(root / "proj" / "main.py", "d\n")

    def write_plan(self, root, lines):
        write_text(root / ".agents" / "move-plan.tsv", "# plan\n" + "\n".join(lines) + "\n")
        return ".agents/move-plan.tsv"

    def test_move_dry_run_then_apply_records_and_where_resolves(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.make_messy_workspace(root)
            plan = self.write_plan(
                root,
                [
                    "a.txt\ttopics/misc/a.txt",
                    "笔记 final.docx -> topics/misc/笔记 final.docx",
                    "新建文件夹 (2)\ttopics/notes",
                ],
            )

            dry, dry_data = run_json(root, "move", "--plan", plan)
            self.assertEqual(dry.returncode, 0, dry.stdout)
            self.assertFalse(dry_data["applied"])
            self.assertTrue((root / "a.txt").is_file())
            self.assertFalse((root / ".agents" / "moves.tsv").exists())

            applied, applied_data = run_json(root, "move", "--plan", plan, "--apply")
            self.assertEqual(applied.returncode, 0, applied.stdout)
            self.assertEqual(len(applied_data["moved"]), 3)
            self.assertFalse((root / "a.txt").exists())
            self.assertEqual(read_text(root / "topics" / "notes" / "x" / "c.md"), "c\n")

            result, data = run_json(
                root, "where", "新建文件夹 (2)\\x\\c.md", str(root / "a.txt"), "proj/main.py", "gone.txt"
            )
            self.assertEqual(result.returncode, 1)
            by_query = {item["query"]: item for item in data["results"]}
            self.assertEqual(by_query["新建文件夹 (2)/x/c.md"]["current"], "topics/notes/x/c.md")
            self.assertEqual(by_query["a.txt"]["current"], "topics/misc/a.txt")
            self.assertFalse(by_query["proj/main.py"]["moved"])
            self.assertTrue(by_query["proj/main.py"]["exists"])
            self.assertFalse(by_query["gone.txt"]["exists"])

    def test_move_chain_is_followed_and_undo_restores_last_batch(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.make_messy_workspace(root)
            first = self.write_plan(root, ["proj\ttopics/proj"])
            self.assertEqual(run_doctor(root, "move", "--plan", first, "--apply").returncode, 0)
            second = self.write_plan(root, ["topics/proj/main.py\ttopics/tools/main.py"])
            self.assertEqual(run_doctor(root, "move", "--plan", second, "--apply").returncode, 0)

            _, data = run_json(root, "where", "proj/main.py")
            self.assertEqual(data["results"][0]["current"], "topics/tools/main.py")

            undo, undo_data = run_json(root, "move", "--undo")
            self.assertEqual(undo.returncode, 0, undo.stdout)
            self.assertEqual(len(undo_data["moved"]), 1)
            self.assertTrue((root / "topics" / "proj" / "main.py").is_file())
            _, after = run_json(root, "where", "proj/main.py")
            self.assertEqual(after["results"][0]["current"], "topics/proj/main.py")

    def test_move_rejects_invalid_plan_without_moving_anything(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.make_messy_workspace(root)
            write_text(root / "taken.txt", "keep\n")
            plan = self.write_plan(
                root,
                [
                    "a.txt\ttopics/ok/a.txt",
                    "proj\tproj/sub",
                    "missing\ttopics/x",
                    "AGENTS.md\ttopics/y",
                    "笔记 final.docx\ttaken.txt",
                    "proj/main.py\ttopics/z.py",
                    "proj\ttopics/p",
                    "a.txt\t../outside.txt",
                    "新建文件夹 (2)\t.agents/hidden",
                ],
            )
            result, data = run_json(root, "move", "--plan", plan, "--apply")
            self.assertEqual(result.returncode, 1)
            self.assertFalse(data["applied"])
            self.assertEqual({item["code"] for item in data["errors"]}, {"plan_invalid"})
            self.assertEqual(len(data["errors"]), 7)
            self.assertTrue((root / "a.txt").is_file())
            self.assertEqual(read_text(root / "taken.txt"), "keep\n")
            self.assertFalse((root / ".agents" / "moves.tsv").exists())
            self.assertFalse((root / "topics").exists())

    def test_scan_marks_abspath_env_cache_and_nested_workspace(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            init_workspace(root)
            backslash = str(root).replace("/", "\\")
            write_text(root / "kepu" / "SKILL.md", "run {}\\bin\\x.mjs\n".format(backslash.upper()))
            write_text(root / "kepu" / ".venv" / "pyvenv.cfg", "home = x\n")
            write_text(root / "kepu" / "data.json", '{"p": "%s"}\n' % backslash.replace("\\", "\\\\"))
            write_text(root / "plain" / "a.txt", "nothing here\n")
            write_text(root / "deep" / "tools" / "runtime" / ".venv" / "pyvenv.cfg", "home = x\n")
            write_text(root / ".npm-cache" / "_logs" / "d.log", "cwd {}\n".format(str(root).replace("\\", "/")))
            write_text(root / "loose.md", "see {}\n".format(backslash))
            write_text(root / "other.md", "see {}2\n".format(backslash[:-1]))

            result, data = run_json(root, "scan")
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            dirs = {item["name"]: item for item in data["directories"]}
            self.assertEqual(dirs["kepu"]["markers"], ["agent", "env", "abspath"])
            self.assertEqual(dirs["kepu"]["abspath_files"], 2)
            self.assertEqual(dirs["plain"]["markers"], [])
            self.assertEqual(dirs["deep"]["markers"], ["env"])
            self.assertEqual(dirs[".npm-cache"]["markers"], ["cache", "abspath"])
            files = {item["name"]: item for item in data["files"]}
            self.assertEqual(files["loose.md"]["markers"], ["abspath"])
            self.assertEqual(files["other.md"]["markers"], [])

            text = run_doctor(root, "scan").stdout
            self.assertIn("写死绝对路径的文件 2 个", text)
            self.assertNotIn("x.mjs", text)

    def test_scan_subdirectory_lists_next_level_only(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.make_messy_workspace(root)
            result, data = run_json(root, "scan", "新建文件夹 (2)")
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            self.assertEqual([item["name"] for item in data["directories"]], ["x"])
            self.assertEqual(data["files"], [])
            self.assertEqual(data["unregistered"], [])
            self.assertEqual(run_doctor(root, "scan", "nope").returncode, 2)


if __name__ == "__main__":
    unittest.main()
