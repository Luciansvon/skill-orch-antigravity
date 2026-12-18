"""Run with python -B -m unittest discover -s tests -v from this project."""
import hashlib
import json
import re
import struct
import subprocess
import sys
import tempfile
import unittest
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/orch-antigravity"
CLI = SKILL / "scripts/orch.py"
sys.path.insert(0, str(CLI.parent))
import orch


def run(*args):
    return subprocess.run([sys.executable, "-B", str(CLI), *args],
                          capture_output=True, timeout=12)


def plan(*args):
    result = run("plan", *args)
    if result.returncode != 0:
        raise AssertionError(result.stderr.decode())
    return json.loads(result.stdout)


def full(*args):
    return plan("--mode", "full", *args)


class Economy(unittest.TestCase):
    def test_no_agent_for_small_tasks(self):
        a = plan("--work", "small")
        self.assertFalse(a["dispatch"])
        self.assertEqual(a["max_calls"], 0)
        self.assertNotIn("target", a)

    def test_bounded_free_target(self):
        for work, role, effort in [("implement", "implementer", "t3:default"),
                                    ("review", "reviewer", "high"),
                                    ("test", "test-writer", "t3:default"),
                                    ("research", "project-explorer", "t3:default")]:
            a = plan("--work", work, "--capabilities", str(SKILL/"references/bima.example.json"))
            self.assertEqual((a["mode"], a["max_calls"], a["max_parallel"]), ("hemat", 1, 1))
            self.assertFalse(a["paid_fallback"])
            self.assertEqual(a["target"], {"driverKind": "opencode", "providerInstanceId": "opencode",
                                           "model": "opencode/hy4-flash-free", "options": {"variant": effort}})
            self.assertEqual(a["prompt_file"], f"roles/{role}.md")
            self.assertEqual((SKILL/a["prompt_file"]).read_bytes(), orch.source(role))
            self.assertTrue(orch.source(role, section=a["section"]))

    def test_portable_defaults(self):
        for work, tier in zip(("research", "implement", "test", "review"),
                              ("low", "medium", "medium", "high")):
            result = plan("--work", work)
            self.assertEqual(result["requested_effort"], tier)
            self.assertFalse(result["dispatch"])
            self.assertNotIn("target", result)

    def test_host_selection(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"host.json"
            def choose(models, *args, enabled=True):
                path.write_text(json.dumps(dict(delegation=enabled, models=models)), encoding="utf8")
                return plan("--capabilities", str(path), *args)

            one = dict(provider="local", model="small", cost="approved", available=True,
                       option="model_reasoning_effort", levels={"medium": "medium", "high": "high"})
            free = dict(one, provider="other", model="fast", cost="free", levels={"medium": None})
            self.assertEqual(choose([one], "--work", "review")["target"]["options"],
                             {"model_reasoning_effort": "high"})
            self.assertEqual(choose([one, free])["target"],
                             dict(provider="other", model="fast", options={}))
            for result in (choose([one], enabled=False), choose([one], "--effort", "xhigh"),
                           choose([dict(one, cost="unknown")]), choose([dict(one, available=False)]),
                           choose([free, one], "--free-unavailable"), choose([free], "--work", "small")):
                self.assertFalse(result["dispatch"])
                self.assertNotIn("target", result)

    def test_technical_critic_uses_document_prompt(self):
        for args in (("--entry", "critic"), ("--review-document",)):
            a = plan(*args)
            self.assertEqual(a["prompt_file"], "roles/document-worker.md")
            self.assertTrue(orch.source("document-worker", section=a["section"]))

    def test_independent_check_is_one_fresh_tester(self):
        args = ("--work", "implement", "--independent")
        a, b, c = [plan(*args, "--used", str(i)) for i in range(3)]
        self.assertEqual([p["remaining"] for p in (a, b, c)], [2, 1, 0])
        self.assertEqual((a["role"], b["role"]), ("implementation", "test"))
        self.assertFalse(c["dispatch"])
        self.assertNotIn("target", c)

    def test_quota_and_attempt_limit_stop_without_upgrade(self):
        for args in [("--used", "1"), ("--free-unavailable",),
                     ("--independent", "--used", "1", "--free-unavailable"),
                     ("--mode", "full", "--free-unavailable")]:
            decision = plan(*args)
            self.assertFalse(decision["dispatch"])
            self.assertNotIn("target", decision)
        self.assertEqual(run("plan", "--used", "-1").returncode, 2)

    def test_no_implicit_fanout(self):
        self.assertEqual(plan("--entry", "swarm", "--size", "large")["max_calls"], 1)
        self.assertEqual(plan("--review-document", "--segments", "4")["max_calls"], 1)
        self.assertNotIn("stages", plan("--math"))
        self.assertEqual(full("--entry", "swarm")["prompt_file"], "roles/swarm.md")
        self.assertEqual(full()["prompt_file"], "roles/swe-team.md")


class Routing(unittest.TestCase):
    def test_project_sentinel_precedence(self):
        scenarios = [
            ("--review-document --math --huge-team", "document"),
            ("--lean verify --math --huge-team", "lean"),
            ("--lean syntax --math", "swe-team"),
            ("--math --huge-team", "proof"),
            ("--math --benchmark --optimize", "mathematics"),
            ("--benchmark --optimize", "optimizer"),
            ("--optimize", "swe-team"), ("--benchmark", "swe-team"),
            ("--entry swe-light --review-document", "swe-light"),
            ("--entry project", "project"), ("", "swe-team")]
        for flags, expected in scenarios:
            with self.subTest(flags=flags):
                actual = full(*flags.split())
                self.assertEqual(actual["route"], expected)
                self.assertEqual(plan(*flags.split())["route"], expected)
                self.assertTrue((SKILL / actual["prompt_file"]).is_file())
                self.assertEqual(actual["preflight"], expected in ("document", "optimizer", "lean"))

    def test_external_mutations(self):
        for status, expected in [("ask", "confirm"), ("solo", "sentinel-direct")]:
            self.assertEqual(plan("--entry", "swarm", "--external", status),
                             {"route": expected, "dispatch": False})
        self.assertEqual(plan("--entry", "swarm", "--external", "parallel")["route"], "swarm")

    def test_swarm_capacity_excludes_support(self):
        for size, lanes, calls in [("minimal", 1, 1), ("small", 3, 3),
                                   ("medium", 5, 15), ("large", 9, 45)]:
            a = full("--entry", "swarm", "--size", size)
            self.assertEqual((a["lanes"], a["follower_calls"], a["updaters"], a["synthesizers"]),
                             (lanes, calls, 1, 1))

    def test_pipeline_fork_join_and_loop(self):
        for size, aux, loops in [("small", "minimal", 2), ("medium", "small", 3),
                                  ("large", "medium", 5)]:
            a = full("--math", "--size", size)
            nodes = {s["stage"]: s for s in a["stages"]}
            self.assertEqual(len(nodes), 7)
            self.assertEqual(nodes["critic"]["agent"], "teamwork_critic_orchestrator")
            self.assertEqual(nodes["ref_check"]["size"], aux)
            self.assertEqual(nodes["critic"]["depends_on"], ["improve"])
            self.assertEqual(nodes["ref_check"]["depends_on"], ["improve"])
            self.assertEqual(set(nodes["verify"]["depends_on"]), {"critic", "ref_check"})
            self.assertEqual(nodes["revise"]["depends_on"], ["verify"])
            self.assertEqual((a["max_loops"], a["loop_to"]), (loops, "referee"))

    def test_critic_and_document_are_different(self):
        a = full("--entry", "critic", "--sections", "4")
        self.assertEqual(a["section_verifiers"] + a["holistic_verifiers"], 5)
        b = full("--review-document", "--segments", "4")
        self.assertEqual(b["group_and_tree_calls"], 38)
        self.assertEqual(b["segment"], [4, 2, 1])
        self.assertEqual(b["synthesis"], [4, 1])
        self.assertEqual(b["audit_on_claim"], "teamwork_document_victory_auditor")

    def test_gate_shards(self):
        for kb, expect in [(1, (1, 1)), (500, (1, 1)), (730, (2, 1)), (1001, (3, 2))]:
            a = full("--review-kb", str(kb))
            self.assertEqual((a["reviewers"], a["challengers"]), expect)
            self.assertIsNone(a["audit_on_claim"])

    def test_invalid_plans(self):
        for args in ("--math --size minimal", "--segments 3", "--review-document --segments 0",
                     "--entry critic --sections -1", "--review-kb 0", "--entry pipeline --size medium"):
            r = run("plan", *args.split())
            self.assertEqual((r.returncode, r.stdout), (2, b""))

    def test_sampling_reproducible_and_distinct_within_node(self):
        seen = set()
        for i in range(100):
            a = orch.samples(str(i))
            self.assertEqual(a, orch.samples(str(i)))
            self.assertEqual(len(a["level_1"]), 2)
            for pair in a["level_1"]:
                self.assertEqual(len(set(pair)), 2)
                self.assertTrue(set(pair) <= {1, 2, 3, 4})
                seen.add(tuple(sorted(pair)))
            self.assertEqual(a["level_2"], [1, 2])
            self.assertEqual(a["synthesis_reducer"], [1, 2, 3, 4])
        self.assertEqual(len(seen), 6)

    def test_worker_persists_multiline_goal_as_data(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            goal = "Uji meja Ø 60\n{goal} %s <workspace> — selesai"
            f = root / "goal file.md"
            f.write_bytes(goal.encode())
            for kind in ("Build", "Artifact", "Message"):
                r = run("worker", kind, f, root/"board.md", "agent-1", root)
                self.assertEqual(r.returncode, 0)
                body = r.stdout.decode()
                self.assertTrue(body.startswith(f"Task Type: {kind}\nGlobal Goal: {goal}\n"))
                self.assertIn(f"Blackboard Path: {root / 'board.md'}\nBlackboard Updater ID: agent-1", body)
                self.assertIn(f"User Workspace Root: {root}", body)
            self.assertEqual(list(root.iterdir()), [f])


class Fidelity(unittest.TestCase):
    def test_loose_prompts_match_original_metadata(self):
        self.assertFalse(list(SKILL.rglob("*.zip")))
        entries = json.loads(orch.INDEX.read_bytes())["entries"]
        self.assertEqual(len(entries), 84)
        self.assertEqual(len(list((SKILL/"roles").glob("*.md"))), 70)
        self.assertEqual(len(list((SKILL/"templates").glob("*.tmpl"))), 11)
        self.assertEqual(len({item["path"] for item in entries.values()}), len(entries))
        for name, entry in entries.items():
            data = (SKILL / entry["path"]).read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), entry["sha256"])
            self.assertEqual(orch.source(name), data)
        self.assertEqual(run("verify").returncode, 0)

    def test_edits_used_without_repack_and_original_drift_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            local = Path(tmp)/"copy"
            shutil.copytree(SKILL, local)
            path = local/"roles/swarm.md"
            changed = path.read_bytes().replace(b"non-redundant", b"test-only")
            self.assertNotEqual(changed, path.read_bytes())
            path.write_bytes(changed)
            def call(*args):
                return subprocess.run([sys.executable, "-B", str(local/"scripts/orch.py"), *args],
                                      capture_output=True, timeout=12)
            self.assertEqual(call("source", "swarm").stdout, changed)
            rendered = call("worker", "Message", local/"SKILL.md", "board.md", "updater", tmp)
            self.assertIn(b"test-only", rendered.stdout)
            self.assertNotEqual(call("verify").returncode, 0)
            self.assertIn(b"swarm", call("verify").stderr)

    def test_document_boundary_and_fixed_prefixes(self):
        a = orch.source("document-group")
        b = orch.source("document")
        self.assertEqual((len(a), len(b)), (71798, 75750))
        for n, role in [(7, "sentinel"), (8, "conductor"), (9, "swarm"), (10, "critic"),
                        (11, "swe-light"), (12, "document-group"), (13, "swe-team")]:
            old = next((ROOT/"extracted").glob(f"{n:02}*.txt")).read_text(encoding="utf-8")
            old = old.split("\n", 3)[3].rstrip().encode()
            if n == 12:
                self.assertTrue((a + b).startswith(old))
                self.assertTrue(len(a) < len(old) < len(a + b))
            elif n == 10:
                self.assertEqual(orch.source(role)[488:] + b"---", old)
            else:
                self.assertTrue(orch.source(role).endswith(old))

    def test_exact_wrapper(self):
        r = run("source", "swarm", "--wrapped")
        self.assertEqual(r.stdout, b"<ORCHESTRATOR>\n" + orch.source("swarm") + b"\n</ORCHESTRATOR>")
        self.assertEqual(run("source", "pure-description", "--wrapped").returncode, 2)
        self.assertEqual(run("source", "../../file").returncode, 2)

    def test_section_lookup_and_internal_links(self):
        for name, heading in [("project-sentinel", "Route Summary"), ("project", "Orchestrator Procedure"),
                              ("optimizer", "Codebase Optimization — The Artifact Contract"),
                              ("document", "General Papers (ML/AI Conferences)"),
                              ("document", "Economics Papers"), ("document", "Math/TCS Papers"),
                              ("document", "Operations Research Papers")]:
            self.assertGreater(len(orch.source(name, section=heading)), 120)
        # Original role texts include example paths on the Antigravity host.
        # Only links authored by this skill refer to its own local files.
        for md in [SKILL/"SKILL.md", *(SKILL/"protocols").glob("*.md")]:
            for path in re.findall(r"\]\(([^)]+)\)", md.read_text(encoding="utf-8")):
                self.assertTrue((md.parent / path).is_file(), path)
        catalog = (SKILL/"protocols/roles.md").read_text(encoding="utf-8")
        linked = re.findall(r"\]\(\.\./roles/([\w-]+\.md)\)", catalog)
        self.assertCountEqual(linked, [path.name for path in (SKILL/"roles").glob("*.md")])

    def test_against_local_binary(self):
        meta = json.loads((ROOT/"extracted/00-evidence.json").read_text(encoding="utf-8"))
        binary = Path(meta["binary"])
        if not binary.is_file():
            self.skipTest("Matching local PE not installed")
        data = binary.read_bytes()
        index = json.loads(run("index").stdout)
        self.assertEqual(hashlib.sha256(data).hexdigest(), index["binary_sha256"])
        # Independent check against this build's PE .rdata VA and each Go descriptor.
        for name, entry in index["entries"].items():
            pos, size = entry["offset"], entry["bytes"]
            if entry["header"] is not None:
                ptr, length = struct.unpack_from("<QQ", data, entry["header"])
                self.assertEqual((ptr - 0x140000000 - 73175040 + 73169408, length), (pos, size))
            self.assertEqual(data[pos:pos+size], orch.source(name), name)
        roles = data[index["model_roles_offset"]:][:480].decode()
        self.assertEqual(json.loads(json.JSONDecoder().raw_decode(roles.split(": ", 1)[1])[0]), index["model_roles"])


if __name__ == "__main__":
    unittest.main()
