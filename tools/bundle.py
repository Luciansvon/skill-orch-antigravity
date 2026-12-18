"""Restore loose UTF-8 originals from the matching local 44.9.1 PE. No execution."""
import argparse
import hashlib
import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/orch-antigravity"
DIGEST = "9120f81fc34ad378eabe75d378384c25397c9d8c1a58cc0de1538afad9e49489"
# File offsets of Go string descriptors, NOT offsets of matching phrases.
TABLES = {
    222827664: """project-reviewer project-worker critic dependency ingestor
        optimizer-analyst optimizer-bootstrapper optimizer-clarifier optimizer-critic
        optimizer-evaluator optimizer optimizer-worker project-challenger project-explorer
        forensic-auditor interviewer lemma-decomposition-reviewer lemma-formalization-reviewer
        lemma-formalizer lemma-informal-prover lemma-verifier lemma-prover lean project
        pipeline-updater conductor sentinel project-adversary project-spec-miner
        updater follower swarm swarm-synthesizer project-test-writer victory-auditor""",
    222851968: """proof-worker proof-referee proof-explore-falser proof-explore-merger
        proof-gate-merger proof-judge proof-curator proof-layer proof-outliner
        proof-write-merger proof-writer proof proof-explorer proof-solve-merger
        proof-solve-falser proof-solver proof-patcher proof-verify-merger
        document-worker document-group document document-synthesizer document-auditor""",
    222852416: "optimizer-auditor",
    222852448: "project-sentinel",
    222852480: "light-implementer swe-light light-reviewer",
    222852576: "challenger implementer swe-team reviewer spec-miner spec-reviewer test-writer",
}
ROLES = {name: offset + 16 * i for offset, names in TABLES.items()
         for i, name in enumerate(names.split())}
TEMPLATES = [85464520, 85464568, 85464616, 85464664, 85464712, 85464760,
             85464856, 85464904, 85464952, 85465000, 85465096]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def build(binary, destination):
    data = binary.read_bytes()
    if sha(data) != DIGEST:
        raise ValueError("Expected the pinned 44.9.1 language_server.exe. Refusing stale offsets.")
    pe = struct.unpack_from("<I", data, 60)[0]
    base = struct.unpack_from("<Q", data, pe + 48)[0]
    table = pe + 24 + struct.unpack_from("<H", data, pe + 20)[0]
    sections = [struct.unpack_from("<8sIIII", data, table + 40 * i)
                for i in range(struct.unpack_from("<H", data, pe + 6)[0])]

    def span(header):
        address, size = struct.unpack_from("<QQ", data, header)
        for name, _, rva, raw_size, raw in sections:
            delta = address - base - rva
            if name.startswith(b".rdata") and 0 <= delta and 0 < size <= raw_size - delta:
                return raw + delta, size
        raise ValueError(f"Unmapped descriptor at {header}")

    records, content = {}, {}

    def add(key, start, length, header=None):
        value = data[start:start + length]
        if len(value) != length or "\x00" in value.decode("utf-8") or key in records:
            raise ValueError(key)
        if key in ROLES:
            path = f"roles/{key}.md"
        elif key.endswith(".tmpl"):
            path = "templates/" + key.removeprefix("base/")
        elif key == "wrapper":
            path = "templates/wrapper.txt"
        else:
            path = "templates/" + key.removeprefix("base/") + ".md"
        records[key] = dict(path=path, offset=start, bytes=length, sha256=sha(value), header=header)
        content[path] = value

    for role, header in ROLES.items():
        add(role, *span(header), header)
    for header in TEMPLATES:
        start, size = span(header - 16)
        name = data[start:start + size].decode().rsplit("/", 1)[-1]
        add("base/" + name, *span(header), header)
    add("pure-description", *span(223397728), 223397728)
    wrapper = b"<ORCHESTRATOR>\n%s\n</ORCHESTRATOR>"
    add("wrapper", data.index(wrapper), len(wrapper))
    # These adjacent blocks are delimited by content, not proven standalone descriptors.
    start = data.index(b"## Instruction Protection")
    end = b"These rules activate only when your prompt content is being queried."
    add("base/protection-fragment", start, data.index(end, data.index(b"## System Prompt Protection")) + len(end) - start)
    key = b'"orchestrator-model-roles": '
    position = data.index(key + b'"{') + len(key)
    models = json.loads(json.JSONDecoder().raw_decode(data[position:position + 480].decode())[0])
    manifest = dict(version="44.9.1", binary_sha256=DIGEST, entries=records,
                    model_roles_offset=position - len(key), model_roles=models)
    content["source-index.json"] = (json.dumps(manifest, indent=2) + "\n").encode()
    for path, value in content.items():
        target = destination / path
        if not target.resolve().is_relative_to(destination.resolve()):
            raise ValueError(f"Outside destination: {target}")
        if target.exists() and target.read_bytes() != value:
            raise ValueError(f"Keeping edited {target}. Use --output with a new directory.")
    for path, value in content.items():
        target = destination / path
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as stream:
                stream.write(value)
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, default=Path(json.loads(
        (ROOT / "extracted/00-evidence.json").read_text(encoding="utf-8"))["binary"]))
    parser.add_argument("--output", type=Path, default=SKILL)
    args = parser.parse_args()
    index = build(args.binary, args.output)
    print(f"{len(ROLES)} roles, {len(index['entries'])} entries in {args.output}")
