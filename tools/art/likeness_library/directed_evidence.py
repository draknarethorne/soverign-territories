"""Read and validate historical directed-reformation receipt evidence."""
import base64
import collections
import copy
import gzip
import hashlib
import json

MAX_PACKED_EVIDENCE_BYTES = 64 * 1024 * 1024


def pack_boundary_snapshot(snapshot):
    """Intern one frozen boundary before retaining it beside the next boundary."""
    packed = pack_runtime_decisions([
        {"photoId": "boundary", "directedReformation": snapshot},
    ])
    if packed["expandedBytes"] > MAX_PACKED_EVIDENCE_BYTES:
        raise ValueError(
            "directed immutable boundary snapshot exceeds 64 MiB expanded; comparison incomplete: "
            + json.dumps({"id": snapshot.get("id"), "expandedBytes": packed["expandedBytes"]},
                         sort_keys=True)
        )
    compact = {
        key: snapshot[key]
        for key in ("id", "title", "at", "scope", "populationCount", "summary", "evidenceKind")
        if key in snapshot
    }
    compact["boundaryEvidenceVersion"] = 1
    compact["rows"] = [
        {key: row[key] for key in ("photoId", "status", "coreUse") if key in row}
        for row in snapshot.get("rows", [])
    ]
    compact["boundaryEvidence"] = packed
    return compact

def unpack_boundary_snapshot(snapshot):
    """Restore one producer boundary and verify its stable readable index."""
    packed = snapshot.get("boundaryEvidence")
    if not isinstance(packed, dict):
        raise ValueError("missing directed boundary evidence")
    evidence_version = snapshot.get("boundaryEvidenceVersion")
    if (evidence_version is not None
            and (type(evidence_version) is not int or evidence_version != 1)):
        raise ValueError("unsupported directed boundary evidence version")
    decoded = unpack_runtime_decisions(
        packed,
        max_expanded_bytes=MAX_PACKED_EVIDENCE_BYTES if evidence_version == 1 else None,
    )
    full = decoded.get("boundary") if isinstance(decoded, dict) else None
    if not isinstance(full, dict):
        raise ValueError("invalid directed boundary evidence root")
    if not isinstance(full.get("id"), str) or snapshot.get("id") != full["id"]:
        raise ValueError("boundary evidence differs from readable metadata")
    rows = full.get("rows")
    if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
        raise ValueError("invalid directed boundary row inventory")
    expected = [
        {key: row[key] for key in ("photoId", "status", "coreUse") if key in row}
        for row in rows
    ]
    if not isinstance(snapshot.get("rows"), list) or expected != snapshot["rows"]:
        raise ValueError("boundary evidence differs from readable row index")
    if "evidenceKind" in snapshot and snapshot.get("evidenceKind") != full.get("evidenceKind"):
        raise ValueError("boundary evidence differs from readable metadata")
    for key in ("id", "title", "at", "scope", "populationCount", "summary", "evidenceKind"):
        if key in full and snapshot.get(key) != full[key]:
            raise ValueError("boundary evidence differs from readable metadata")
    return full

def pack_lifecycle_stages(lifecycle):
    """Keep immutable full boundary evidence once, with a small readable index."""
    for index, stage in enumerate(lifecycle.get("stages", [])):
        if "boundaryEvidence" in stage:
            continue
        if "boundaryEvidenceVersion" in stage:
            raise ValueError("missing directed boundary evidence")
        packed = pack_runtime_decisions([
            {"photoId": "boundary", "directedReformation": stage},
        ])
        compact = {
            key: copy.deepcopy(stage[key])
            for key in ("id", "title", "at", "scope", "populationCount", "summary", "evidenceKind")
            if key in stage
        }
        compact["rows"] = [
            {key: row[key] for key in ("photoId", "status", "coreUse") if key in row}
            for row in stage.get("rows", [])
        ]
        compact["boundaryEvidence"] = packed
        lifecycle["stages"][index] = compact
    boundary_sizes = []
    for stage in lifecycle.get("stages", []):
        if "boundaryEvidenceVersion" not in stage:
            continue
        if type(stage["boundaryEvidenceVersion"]) is not int or stage["boundaryEvidenceVersion"] != 1:
            raise ValueError("unsupported directed boundary evidence version")
        packed = stage.get("boundaryEvidence")
        size = packed.get("uncompressedBytes") if isinstance(packed, dict) else None
        if type(size) is not int or not 0 <= size <= MAX_PACKED_EVIDENCE_BYTES:
            raise ValueError("invalid directed boundary evidence size")
        boundary_sizes.append({"id": stage.get("id"), "storedBytes": size})
    total = sum(item["storedBytes"] for item in boundary_sizes)
    if total > MAX_PACKED_EVIDENCE_BYTES:
        raise ValueError(
            "directed immutable boundary evidence exceeds 64 MiB after lifecycle repack; "
            "comparison incomplete: "
            + json.dumps({"storedBytes": total, "boundaries": boundary_sizes}, sort_keys=True)
        )

def lifecycle_stage(stage):
    """Materialize saved or legacy boundary rows without changing the receipt."""
    if "boundaryEvidence" not in stage:
        return stage
    full = unpack_boundary_snapshot(stage)
    for key in ("title", "at", "scope", "populationCount", "summary"):
        if key not in full and key in stage:
            full[key] = stage[key]
    return full

def pack_runtime_decisions(rows):
    """Keep complete diagnostic evidence once inside the bounded run receipt."""
    evidence = {row["photoId"]: row["directedReformation"]
                for row in rows if row.get("directedReformation")}

    def compact_json_bytes(value):
        encoder = json.JSONEncoder(sort_keys=True, separators=(",", ":"))
        return sum(len(chunk.encode("utf-8")) for chunk in encoder.iterencode(value))

    sections = collections.Counter()
    for decision in evidence.values():
        for key, value in decision.items():
            sections[key] += compact_json_bytes({key: value})
    expanded_bytes = compact_json_bytes(evidence)
    nodes, indices = [], {}
    strings, string_indices, schemas, schema_indices = [], {}, [], {}

    def string_index(value):
        if value not in string_indices:
            string_indices[value] = len(strings)
            strings.append(value)
        return string_indices[value]

    def intern(value):
        if isinstance(value, dict):
            keys = tuple(sorted(value))
            if keys not in schema_indices:
                schema_indices[keys] = len(schemas)
                schemas.append([string_index(key) for key in keys])
            node = ["record", [schema_indices[keys], [intern(value[key]) for key in keys]]]
        elif isinstance(value, list):
            node = (["strings", [string_index(item) for item in value]]
                    if value and all(isinstance(item, str) for item in value)
                    else ["list", [intern(item) for item in value]])
        elif isinstance(value, str):
            return {"s": string_index(value)}
        else:
            return value
        key = json.dumps(node, separators=(",", ":"), sort_keys=True)
        if key not in indices:
            indices[key] = len(nodes)
            nodes.append(node)
        return {"$": indices[key]}

    root = intern(evidence)
    components = {"nodes": nodes, "root": root, "strings": strings, "schemas": schemas}
    stored_sections = {
        key: compact_json_bytes(value)
        for key, value in components.items()
    }
    payload = json.dumps(components, separators=(",", ":"), sort_keys=True).encode()
    if len(payload) > MAX_PACKED_EVIDENCE_BYTES:
        raise ValueError(
            "directed decision evidence exceeds 64 MiB uncompressed after lossless interning: "
            + json.dumps({"storedBytes": len(payload), "expandedBytes": expanded_bytes,
                          "expandedSectionBytes": dict(sorted(sections.items())),
                          "storedSectionBytes": stored_sections}, sort_keys=True)
        )
    packed = {
        "encoding": "gzip-base64-interned-json-v2", "uncompressedBytes": len(payload),
        "expandedBytes": expanded_bytes,
        "expandedSectionBytes": dict(sorted(sections.items())),
        "internedNodeCount": len(nodes),
        "storedSectionBytes": stored_sections,
        "sharedStringCount": len(strings), "sharedRecordSchemaCount": len(schemas),
        "sha256": hashlib.sha256(payload).hexdigest(),
        "data": base64.b64encode(gzip.compress(payload, mtime=0)).decode("ascii"),
    }
    for row in rows:
        decision = row.get("directedReformation")
        if decision:
            row["directedReformation"] = {
                key: value for key, value in decision.items()
                if value is None or isinstance(value, (str, bool, int, float))
            }
            row["directedReformation"]["decisionEvidencePhotoId"] = row["photoId"]
    return packed

def unpack_runtime_decisions(packed, *, max_expanded_bytes=None):
    import base64
    import gzip
    import io

    if packed.get("encoding") not in (
            "gzip-base64-json", "gzip-base64-interned-json-v1", "gzip-base64-interned-json-v2"):
        raise ValueError("unsupported directed evidence encoding")
    size = packed.get("uncompressedBytes")
    if type(size) is not int or not 0 <= size <= MAX_PACKED_EVIDENCE_BYTES:
        raise ValueError("invalid directed evidence size")
    data = packed.get("data")
    if (not isinstance(data, str)
            or len(data) > ((MAX_PACKED_EVIDENCE_BYTES + 64 * 1024) * 4 // 3) + 16):
        raise ValueError("invalid directed evidence payload size")
    with gzip.GzipFile(fileobj=io.BytesIO(base64.b64decode(data, validate=True))) as stream:
        payload = stream.read(size + 1)
    if len(payload) != size or hashlib.sha256(payload).hexdigest() != packed["sha256"]:
        raise ValueError("directed evidence content binding differs")
    decoded = json.loads(payload)
    if packed["encoding"] == "gzip-base64-json":
        return decoded
    nodes = decoded["nodes"]
    strings = decoded.get("strings", [])
    schemas = decoded.get("schemas", [])
    if any(not isinstance(value, str) for value in strings):
        raise ValueError("invalid interned evidence string table")
    for schema in schemas:
        if (not isinstance(schema, list) or any(type(i) is not int or not 0 <= i < len(strings)
                                               for i in schema)
                or len({strings[i] for i in schema}) != len(schema)):
            raise ValueError("invalid interned evidence record schema")

    def record_entries(entries):
        schema, values = entries
        if (type(schema) is not int or not 0 <= schema < len(schemas)
                or len(values) != len(schemas[schema])):
            raise ValueError("invalid interned evidence record")
        return [(strings[key], value) for key, value in zip(schemas[schema], values)]

    def shared_string(value):
        index = value.get("s")
        if set(value) != {"s"} or type(index) is not int or not 0 <= index < len(strings):
            raise ValueError("invalid interned evidence string reference")
        return strings[index]

    lengths = []

    def expanded_length(value, before):
        if not isinstance(value, dict):
            if isinstance(value, list):
                raise ValueError("invalid interned evidence scalar")
            return len(json.dumps(value, separators=(",", ":"), sort_keys=True))
        if "s" in value:
            return len(json.dumps(shared_string(value)))
        index = value.get("$")
        if set(value) != {"$"} or type(index) is not int or not 0 <= index < before:
            raise ValueError("invalid or cyclic interned evidence reference")
        return lengths[index]

    for index, (kind, entries) in enumerate(nodes):
        if kind == "record":
            kind, entries = "dict", record_entries(entries)
        if kind == "dict":
            keys = [key for key, _ in entries]
            if len(set(keys)) != len(keys) or any(not isinstance(key, str) for key in keys):
                raise ValueError("invalid interned evidence keys")
            length = 2 + max(0, len(entries) - 1) + sum(
                len(json.dumps(key)) + 1 + expanded_length(item, index) for key, item in entries
            )
        elif kind == "list":
            length = 2 + max(0, len(entries) - 1) + sum(expanded_length(item, index) for item in entries)
        elif kind == "strings":
            length = 2 + max(0, len(entries) - 1) + sum(
                len(json.dumps(shared_string({"s": item}))) for item in entries
            )
        else:
            raise ValueError("invalid interned evidence node")
        lengths.append(length)
    expanded_bytes = expanded_length(decoded["root"], len(nodes))
    if expanded_bytes != packed.get("expandedBytes"):
        raise ValueError("interned evidence expanded byte count differs")
    if (max_expanded_bytes is not None
            and (type(expanded_bytes) is not int or expanded_bytes > max_expanded_bytes)):
        raise ValueError("interned evidence expanded size exceeds the explicit limit")

    def materialize(value, before, depth=0):
        if not isinstance(value, dict):
            if isinstance(value, list):
                raise ValueError("invalid interned evidence scalar")
            return value
        if "s" in value:
            return shared_string(value)
        index = value.get("$")
        if set(value) != {"$"} or type(index) is not int or not 0 <= index < before or depth > 64:
            raise ValueError("invalid or cyclic interned evidence reference")
        kind, entries = nodes[index]
        if kind == "record":
            kind, entries = "dict", record_entries(entries)
        if kind == "dict":
            keys = [key for key, _ in entries]
            if len(set(keys)) != len(keys):
                raise ValueError("duplicate interned evidence key")
            return {key: materialize(item, index, depth + 1) for key, item in entries}
        if kind == "list":
            return [materialize(item, index, depth + 1) for item in entries]
        if kind == "strings":
            return [shared_string({"s": item}) for item in entries]
        raise ValueError("invalid interned evidence node")

    result = materialize(decoded["root"], len(nodes))
    if len(result) > 5000:
        raise ValueError("interned evidence expanded population differs")
    return result
