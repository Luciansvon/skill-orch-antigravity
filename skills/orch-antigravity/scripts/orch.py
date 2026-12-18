"""Read-only routing, source lookup and follower prompt rendering for Orch Antigravity."""
import argparse
import hashlib
import json
import random
import re
import sys
import textwrap
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
INDEX = SKILL / "source-index.json"
SIZES = {"minimal": (1, 1), "small": (3, 3), "medium": (5, 15), "large": (9, 45)}
PROFILES = {"small": ("minimal", 2), "medium": ("small", 3), "large": ("medium", 5)}
AUDITS = {"document": "teamwork_document_victory_auditor",
          "optimizer": "teamwork_optimizer_victory_auditor",
          "mathematics": "teamwork_victory_auditor", "project": "teamwork_victory_auditor"}
AGENTS = {"swe-light": "teamwork_swe", "project": "teamwork_legacy_orchestrator",
          "document": "teamwork_document", "lean": "teamwork_lean",
          "proof": "teamwork_proof", "mathematics": "teamwork_pipeline",
          "optimizer": "teamwork_optimizer", "swe-team": "teamwork_orchestrator",
          "swarm": "teamwork_orchestrator", "pipeline": "teamwork_conductor",
          "critic": "teamwork_critic_orchestrator"}


def read_entry(name, *, strict=False):
    entry = json.loads(INDEX.read_bytes())["entries"][name]
    path = (SKILL / entry["path"]).resolve()
    if not path.is_relative_to(SKILL):
        raise ValueError(f"Invalid source location for {name}")
    data = path.read_bytes()
    if not data.decode("utf-8-sig").strip():
        raise ValueError(f"Empty prompt: {name}")
    if len(data) != entry["bytes"] or hashlib.sha256(data).hexdigest() != entry["sha256"]:
        if strict:
            raise ValueError(f"Changed from 44.9.1: {name}")
        print(f"Using local edit: {name}", file=sys.stderr)
    return data


def source(name, wrapped=False, section=None):
    data = read_entry(name)
    if wrapped:
        if name.startswith("base/") or name in ("wrapper", "pure-description"):
            raise ValueError("Select a full role to wrap")
        return read_entry("wrapper").replace(b"%s", data, 1)
    if not section:
        return data
    data = data.replace(b"\r\n", b"\n")
    headings = []
    fenced = False
    for line in re.finditer(rb"^(?:(#{1,6}) (.+)|[ ]{0,3}```.*)$", data, re.M):
        if not line[1]:
            fenced = not fenced
        elif not fenced:
            headings.append(line)
    matches = [i for i, h in enumerate(headings) if h[2].decode() == section]
    if len(matches) != 1:
        raise ValueError("Use one exact, unique heading without the # prefix")
    i = matches[0]
    stop = next((h.start() for h in headings[i + 1:] if len(h[1]) <= len(headings[i][1])), len(data))
    return data[headings[i].start():stop]


def route(a):
    if a.external in ("ask", "solo"):
        return "confirm" if a.external == "ask" else "sentinel-direct"
    if a.entry:
        return a.entry
    if a.review_document:
        return "document"
    if a.lean:
        return "lean" if a.lean == "verify" else "swe-team"
    if a.math:
        return "proof" if a.huge_team else "mathematics"
    if a.optimize and a.benchmark:
        return "optimizer"
    return "swe-team"


def select_worker(path, effort):
    """Use a host-supplied snapshot, never infer availability from a model name."""
    if not path:
        return {"dispatch": False, "reason": "check_host"}
    host = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(host, dict) or host.get("delegation") is not True:
        return {"dispatch": False, "reason": "direct"}
    models = host.get("models", [])
    if not isinstance(models, list):
        raise ValueError("models must be an array")
    choices = []
    for model in models:
        if not isinstance(model, dict) or model.get("available") is not True:
            continue
        cost = model.get("cost")
        if cost not in ("free", "approved"):
            continue
        provider, name = model.get("provider"), model.get("model")
        if not all(isinstance(s, str) and s.strip() for s in (provider, name)):
            continue
        levels = model.get("levels")
        if not isinstance(levels, dict) or effort not in levels:
            continue
        value = levels[effort]
        options = {}
        if value is not None:
            option = model.get("option")
            if not all(isinstance(s, str) and s.strip() for s in (option, value)):
                continue
            options[option] = value
        if model.get("driverKind"):
            target = dict(driverKind=model["driverKind"], providerInstanceId=provider,
                          model=name, options=options)
        else:
            target = dict(provider=provider, model=name, options=options)
        choices.append((cost, target))
    if not choices:
        return {"dispatch": False, "reason": "no_eligible_model"}
    cost, target = min(choices, key=lambda item: item[0] != "free")
    return {"target": target, "cost": cost}


def economy(a, key):
    """Suggest one worker. The host owns calls and remaining budget."""
    if a.work == "small":
        return {"route": key, "mode": "hemat", "dispatch": False, "max_calls": 0,
                "reason": "direct"}
    work = a.work or ("review" if key in ("document", "critic") else
                      "implement" if key in ("swe-team", "swe-light", "project") else "research")
    limit = 2 if a.independent else 1
    result = dict(route=key, mode="hemat", execution="plan only", max_calls=limit,
                  remaining=max(0, limit - a.used), max_parallel=1, paid_fallback=False)
    if a.free_unavailable or not result["remaining"]:
        result.update(dispatch=False, reason="free_unavailable" if a.free_unavailable else "budget_used")
        return result
    if a.used:
        work = "test" if work == "implement" else "review"
    role, kind, section = {
        "implement": ("implementer", "implementation", "Code Modification"),
        "research": ("project-explorer", "research", "Investigation"),
        "test": ("test-writer", "test", "Test Enhancement"),
        "review": ("reviewer", "review", "Quality Review"),
    }[work]
    if work == "review" and key in ("document", "critic"):
        role, section = "document-worker", "Document Input Contract"
    read_entry(role)
    effort = a.effort or {"research": "low", "implement": "medium",
                          "test": "medium", "review": "high"}[work]
    result.update(role=kind, prompt_file=f"roles/{role}.md", section=section,
                  requested_effort=effort)
    result.update(select_worker(a.capabilities, effort))
    return result


def plan(a):
    key = route(a)
    if key not in AGENTS:
        return {"route": key, "dispatch": False}
    if a.segments is not None and (key != "document" or a.segments < 1):
        raise ValueError("--segments requires a positive document segment count")
    if a.sections is not None and (key != "critic" or a.sections < 1):
        raise ValueError("--sections requires a positive critic section count")
    if a.size and key not in ("swarm", "mathematics"):
        raise ValueError("Only swarm and mathematics accept --size")
    if key == "mathematics" and a.size == "minimal":
        raise ValueError("Math profiles are small, medium or large")
    if a.review_kb is not None and (key != "swe-team" or a.review_kb <= 0):
        raise ValueError("--review-kb requires positive SWE Team review scope")
    if a.used < 0:
        raise ValueError("--used must be non-negative")
    if a.mode == "hemat":
        return economy(a, key)
    if a.used or a.work or a.independent or a.capabilities or a.effort:
        raise ValueError("Worker selection and call budgets apply to hemat only")
    if a.free_unavailable:
        return {"route": key, "mode": a.mode, "dispatch": False, "reason": "free_unavailable"}
    role = {"mathematics": "sentinel", "pipeline": "conductor"}.get(key, key)
    result = dict(route=key, mode=a.mode, agent=AGENTS[key], prompt_file=f"roles/{role}.md",
                  preflight=key in ("document", "lean", "optimizer"),
                  audit_on_claim=AUDITS.get(key), execution="plan only", paid_fallback=False)
    if key == "mathematics":
        profile = a.size or "medium"
        aux, limit = PROFILES[profile]
        stages = {"generate": [], "referee": ["generate"], "improve": ["referee"],
                  "critic": ["improve"], "ref_check": ["improve"],
                  "verify": ["critic", "ref_check"], "revise": ["verify"]}
        result.update(profile=profile, max_loops=limit, loop_to="referee",
                      success=r"\boxed{Correct}", stages=[
                          dict(stage=s, depends_on=deps, agent="teamwork_critic_orchestrator"
                               if s == "critic" else "teamwork_orchestrator",
                               size=aux if s in ("referee", "improve", "ref_check") else profile)
                          for s, deps in stages.items()])
    elif key == "swarm" and a.size:
        lanes, calls = SIZES[a.size]
        result.update(lanes=lanes, follower_calls=calls, updaters=1, synthesizers=1)
    elif key == "document":
        result.update(segment=[4, 2, 1], sample=2, synthesis=[4, 1], final_sample=4)
        if a.segments:
            result.update(segment_groups=a.segments, group_and_tree_calls=8*a.segments + 6,
                          excluded=["sentinel", "dependency", "document", "ingestor", "document-auditor", "retries"])
    elif key == "critic" and a.sections:
        result.update(section_verifiers=a.sections, holistic_verifiers=1, updaters=1)
    elif key == "swe-team" and a.review_kb:
        n = (a.review_kb + 499) // 500
        result.update(reviewers=n, challengers=(n + 1) // 2)
    elif key == "swe-light":
        result.update(max_iterations=32, blocking_internal_audits=2)
    return result


def worker(task_type, goal, board, updater, root):
    """Fill only the five slots in the original uniform template, once."""
    if not goal.strip() or not updater.strip():
        raise ValueError("A goal and updater ID are required")
    text = read_entry("swarm").decode("utf-8-sig").replace("\r\n", "\n")
    _, opening, block = text.partition("```text\n")
    template, closing, _ = block.partition("```")
    if not opening or not closing or len(template.strip().splitlines()) < 5:
        raise ValueError("Missing uniform worker template in roles/swarm.md")
    lines = textwrap.dedent(template).rstrip().splitlines()
    lines[:5] = [line.split(": ", 1)[0] + ": " + value for line, value in
                 zip(lines[:5], (task_type, goal, str(board), updater, str(root)))]
    return "\n".join(lines)


def samples(seed):
    rng = random.Random(seed)
    return {"level_1": [rng.sample(range(1, 5), 2) for _ in range(2)],
            "level_2": [1, 2], "synthesis_reducer": [1, 2, 3, 4]}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    seq = sub.add_parser("plan", help="Supply observed signals, not guesses. No dispatch.")
    seq.add_argument("--mode", choices=["hemat", "full"], default="hemat",
                     help="Default: one eligible worker. Full: explicit team topology.")
    seq.add_argument("--capabilities", type=Path, help="Verified host snapshot, cheapest first")
    seq.add_argument("--effort", choices=["low", "medium", "high", "xhigh"],
                     help="Override the requested reasoning tier for this step")
    seq.add_argument("--work", choices=["small", "implement", "research", "test", "review"],
                     help="Use small for a direct answer or a small local change.")
    seq.add_argument("--independent", action="store_true", help="Reserve one extra independent check")
    seq.add_argument("--used", type=int, default=0, help="Prior child calls in this task including failures")
    seq.add_argument("--free-unavailable", action="store_true", help="Stop delegation, never auto-switch providers")
    seq.add_argument("--entry", choices=["swe-light", "project", "pipeline", "swarm", "mathematics", "critic"],
                     help="Only for a user-selected workflow")
    seq.add_argument("--external", choices=["ask", "solo", "parallel"],
                     help="For external writes: unconfirmed, confirmed solo or explicitly parallel")
    for flag in ("review-document", "math", "huge-team", "optimize", "benchmark"):
        seq.add_argument("--" + flag, action="store_true")
    seq.add_argument("--lean", choices=["syntax", "verify"])
    seq.add_argument("--size", choices=SIZES)
    seq.add_argument("--review-kb", type=int)
    seq.add_argument("--segments", type=int, help="Document review segments")
    seq.add_argument("--sections", type=int, help="Critic manuscript sections")
    sub.add_parser("index", help="List local source spans, hashes and embedded model lists")
    sub.add_parser("verify", help="Check loose prompts against the 44.9.1 SHA-256 index")
    src = sub.add_parser("source", help="Read a local prompt or a named section")
    src.add_argument("name")
    options = src.add_mutually_exclusive_group()
    options.add_argument("--section")
    options.add_argument("--wrapped", action="store_true")
    work = sub.add_parser("worker", help="Print the uniform Swarm prompt without sending it")
    work.add_argument("kind", choices=["Build", "Artifact", "Message"])
    work.add_argument("goal_file", type=Path)
    work.add_argument("board", type=Path)
    work.add_argument("updater")
    work.add_argument("root", type=Path)
    sub.add_parser("sample", help="Document group assignments, 1-based").add_argument("seed")
    a = p.parse_args()
    try:
        if a.cmd == "source":
            out = source(a.name, a.wrapped, a.section)
        elif a.cmd == "index":
            out = INDEX.read_bytes()
        elif a.cmd == "verify":
            entries = json.loads(INDEX.read_bytes())["entries"]
            if len(entries) != 84 or len({entry["path"] for entry in entries.values()}) != 84:
                raise ValueError("Expected 84 distinct sources from 44.9.1")
            for name in entries:
                read_entry(name, strict=True)
            out = f"{len(entries)} matching entries\n".encode()
        elif a.cmd == "worker":
            out = worker(a.kind, a.goal_file.read_bytes().decode("utf-8-sig"),
                         a.board.resolve(), a.updater, a.root.resolve()).encode()
        else:
            out = (json.dumps(plan(a) if a.cmd == "plan" else samples(a.seed), indent=2) + "\n").encode()
        sys.stdout.buffer.write(out)
    except (KeyError, OSError, ValueError) as error:
        p.error(str(error))


if __name__ == "__main__":
    main()
