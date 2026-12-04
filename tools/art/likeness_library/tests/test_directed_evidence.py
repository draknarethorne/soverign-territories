"""Compatibility and integrity checks for historical directed receipt evidence."""
import copy
import gzip
import json
import unittest

from tools.art.likeness_library import directed_evidence as directed


class DirectedEvidenceTests(unittest.TestCase):
    def test_population_boundary_receipt_saves_actual_manifest_deficit_without_losing_stage_changes(self):
        lifecycle = {"stages": []}
        for boundary in range(10):
            rows = []
            for photo in range(3290):
                source = f"Potentials/Existing Person {photo % 194:03d}/gallery/original_long_source_image_{photo:08d}.jpg"
                destination = source if boundary < 5 else source.replace("Potentials", "Prospects")
                refs = [
                    f"photo:image_{(photo // 6 * 6 + offset):08d}"
                    for offset in range(32)
                ]
                rows.append({
                    "photoId": f"photo:image_{photo:08d}", "source": source, "sourceDestination": source,
                    "destination": destination, "proposedDestination": destination,
                    "personId": f"person_{photo % 194:032x}", "groupId": f"group_{photo % 776:032x}",
                    "status": "supported" if photo % 3 else "tentative", "coreUse": photo % 4 == 0,
                    "score": ((photo + boundary) % 1000) / 1000,
                    "rivalScore": (photo % 300) / 1000, "margin": (photo % 50) / 1000,
                    "qualifiedOwnReferenceViewIds": [f"view-{photo % 219:04d}"],
                    "independentSupportPhotoIds": [f"photo:image_{(photo // 6 * 6 + n):08d}" for n in range(4)],
                    "admissionBlockers": [] if photo % 3 else ["insufficient-independent-member-support"],
                    "reason": "actual frozen computational boundary; source routes unchanged until a qualified proposal is recorded",
                    "contentHash": f"{photo:064x}",
                    "sourceReferenceEvidence": {
                        "candidateReferencePhotoIds": refs,
                        "qualifiedReferencePhotoIds": refs,
                        "scoreBasis": "frozen independent-reference centroid",
                    },
                })
            lifecycle["stages"].append({
                "id": f"boundary-{boundary}", "title": f"Actual boundary {boundary}",
                "evidenceKind": "computational-boundary-snapshot", "rows": rows,
                "referenceInventory": {f"view-{v:04d}": [f"photo:image_{v * 6 + n:08d}" for n in range(6)]
                                       for v in range(219)},
                "witnessPolicy": {"boundary": boundary, "independentSupport": 4},
            })
        expected = copy.deepcopy(lifecycle)
        old_bytes = len(json.dumps(lifecycle["stages"], sort_keys=True, separators=(",", ":")).encode())
        self.assertGreater(old_bytes, 64 * 1024 * 1024)
        lifecycle["stages"] = [
            directed.pack_boundary_snapshot(stage) for stage in lifecycle["stages"]
        ]
        packed_bytes = sum(
            stage["boundaryEvidence"]["uncompressedBytes"] for stage in lifecycle["stages"]
        )
        expanded_bytes = sum(
            stage["boundaryEvidence"]["expandedBytes"] for stage in lifecycle["stages"]
        )
        self.assertGreater(expanded_bytes, 64 * 1024 * 1024)
        self.assertLess(packed_bytes, 64 * 1024 * 1024)
        self.assertEqual(
            [directed.unpack_boundary_snapshot(stage) for stage in lifecycle["stages"]],
            expected["stages"],
        )
        directed.pack_lifecycle_stages(lifecycle)
        new_bytes = len(json.dumps(lifecycle["stages"], sort_keys=True, separators=(",", ":")).encode())
        self.assertGreater(old_bytes - new_bytes, 79_192_840 - 64 * 1024 * 1024)
        self.assertLess(79_192_840 - 32_521_788 + new_bytes, 64 * 1024 * 1024)
        self.assertEqual([directed.lifecycle_stage(stage) for stage in lifecycle["stages"]],
                         expected["stages"])
        self.assertNotEqual(directed.lifecycle_stage(lifecycle["stages"][0])["rows"][0]["destination"],
                            directed.lifecycle_stage(lifecycle["stages"][9])["rows"][0]["destination"])
        lifecycle["stages"][0]["rows"][0]["coreUse"] = False
        with self.assertRaisesRegex(ValueError, "readable row index"):
            directed.lifecycle_stage(lifecycle["stages"][0])

    def test_packed_boundary_snapshot_roundtrip_rejects_bad_binding_index_and_size(self):
        snapshot = {
            "id": "references", "evidenceKind": "computational-boundary-snapshot",
            "rows": [{"photoId": "photo:one", "status": "supported", "coreUse": True}],
            "referenceInventory": {"view:one": ["photo:one", "photo:two"]},
            "witnessPolicy": {"configuredDistinctPersonPairs": [["person:a", "person:b"]]},
        }
        packed = directed.pack_boundary_snapshot(snapshot)
        self.assertEqual(directed.unpack_boundary_snapshot(packed), snapshot)
        lifecycle = {**packed, "title": "Validated references", "scope": "all inputs"}
        self.assertEqual(
            directed.lifecycle_stage(lifecycle)["title"], "Validated references",
        )
        self.assertEqual(directed.lifecycle_stage(lifecycle)["scope"], "all inputs")

        bad_binding = copy.deepcopy(packed)
        bad_binding["boundaryEvidence"]["sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "content binding"):
            directed.unpack_boundary_snapshot(bad_binding)

        bad_index = copy.deepcopy(packed)
        bad_index["rows"][0]["coreUse"] = False
        with self.assertRaisesRegex(ValueError, "readable row index"):
            directed.unpack_boundary_snapshot(bad_index)

        oversized = copy.deepcopy(packed)
        oversized["boundaryEvidence"]["uncompressedBytes"] = directed.MAX_PACKED_EVIDENCE_BYTES + 1
        with self.assertRaisesRegex(ValueError, "invalid directed evidence size"):
            directed.unpack_boundary_snapshot(oversized)

        bad_version = copy.deepcopy(packed)
        bad_version["boundaryEvidenceVersion"] = 2
        with self.assertRaisesRegex(ValueError, "unsupported directed boundary evidence version"):
            directed.unpack_boundary_snapshot(bad_version)

        bounded_first = copy.deepcopy(packed)
        bounded_second = copy.deepcopy(packed)
        bounded_first["boundaryEvidence"]["uncompressedBytes"] = directed.MAX_PACKED_EVIDENCE_BYTES
        bounded_second["boundaryEvidence"]["uncompressedBytes"] = directed.MAX_PACKED_EVIDENCE_BYTES
        with self.assertRaisesRegex(ValueError, "exceeds 64 MiB after lifecycle repack"):
            directed.pack_lifecycle_stages({"stages": [bounded_first, bounded_second]})

    def test_legacy_receipt_and_interned_size_binding_remain_verified(self):
        import base64
        import hashlib
        expected = {"photo:one": {"rivals": [{"referencePhotoIds": ["one", "two"]}]}}
        payload = json.dumps(expected, separators=(",", ":"), sort_keys=True).encode()
        legacy = {
            "encoding": "gzip-base64-json", "uncompressedBytes": len(payload),
            "sha256": hashlib.sha256(payload).hexdigest(),
            "data": base64.b64encode(gzip.compress(payload, mtime=0)).decode(),
        }
        self.assertEqual(directed.unpack_runtime_decisions(legacy), expected)
        old_expected = {"photo:one": {"value": "unchanged"}}
        old_payload = json.dumps({
            "nodes": [["dict", [["value", "unchanged"]]],
                      ["dict", [["photo:one", {"$": 0}]]]],
            "root": {"$": 1},
        }, separators=(",", ":"), sort_keys=True).encode()
        old = {
            "encoding": "gzip-base64-interned-json-v1", "uncompressedBytes": len(old_payload),
            "expandedBytes": len(json.dumps(old_expected, separators=(",", ":"), sort_keys=True)),
            "sha256": hashlib.sha256(old_payload).hexdigest(),
            "data": base64.b64encode(gzip.compress(old_payload, mtime=0)).decode(),
        }
        self.assertEqual(directed.unpack_runtime_decisions(old), old_expected)
        packed = directed.pack_runtime_decisions([
            {"photoId": key, "directedReformation": value} for key, value in expected.items()
        ])
        packed["expandedBytes"] += 1
        with self.assertRaisesRegex(ValueError, "expanded byte count"):
            directed.unpack_runtime_decisions(packed)

    def test_v2_shared_table_corruption_is_rejected_after_valid_content_binding(self):
        import base64
        import hashlib
        packed = directed.pack_runtime_decisions([
            {"photoId": "photo:one", "directedReformation": {"reason": "independent witness"}},
        ])
        decoded = json.loads(gzip.decompress(base64.b64decode(packed["data"])))
        for field in ("schemas", "nodes"):
            broken = copy.deepcopy(decoded)
            if field == "schemas":
                broken[field][0] = [len(broken["strings"])]
            else:
                record = next(node for node in broken[field] if node[0] == "record")
                record[1][1][0] = {"s": len(broken["strings"])}
            payload = json.dumps(broken, separators=(",", ":"), sort_keys=True).encode()
            receipt = {
                **packed, "uncompressedBytes": len(payload),
                "sha256": hashlib.sha256(payload).hexdigest(),
                "data": base64.b64encode(gzip.compress(payload, mtime=0)).decode(),
            }
            with self.assertRaisesRegex(ValueError, "invalid interned evidence"):
                directed.unpack_runtime_decisions(receipt)

    def test_packed_runtime_evidence_is_lossless_bounded_and_content_bound(self):
        details = {"shadowAction": "retain-in-place", "rivals": [
            {"referencePhotoIds": [f"photo:{i}" for i in range(1000)]}
        ]}
        rows = [{"photoId": f"photo:{i}", "directedReformation": copy.deepcopy(details)}
                for i in range(40)]
        expected = {row["photoId"]: copy.deepcopy(row["directedReformation"]) for row in rows}
        packed = directed.pack_runtime_decisions(rows)
        self.assertEqual(directed.unpack_runtime_decisions(packed), expected)
        self.assertLess(len(json.dumps(packed)), packed["expandedBytes"] // 5)
        packed["sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "content binding"):
            directed.unpack_runtime_decisions(packed)

    def test_population_sized_receipt_interns_repeated_views_losslessly_under_unchanged_cap(self):
        refs = [f"photo:reference_{i:06d}" for i in range(1000)]
        rows = [{
            "photoId": f"photo:image_{i:06d}",
            "directedReformation": {
                "sourcePersonId": f"person_{i % 21}",
                "rivals": [{
                    "appearanceId": f"view-{j}", "personId": f"person-{j}",
                    "score": (i % 100) / 100, "referencePhotoIds": refs,
                    "independentSupportPhotoIds": refs[:10],
                    "sharedOriginalReferencePhotoIds": refs,
                    "blockers": ["below-admission-floor"] if i % 2 else [],
                } for j in range(2)],
            },
        } for i in range(3290)]
        expected = copy.deepcopy({row["photoId"]: row["directedReformation"] for row in rows})
        packed = directed.pack_runtime_decisions(rows)
        self.assertGreater(packed["expandedBytes"], 64 * 1024 * 1024)
        self.assertLess(packed["uncompressedBytes"], 64 * 1024 * 1024)
        self.assertGreater(packed["expandedSectionBytes"]["rivals"], 64 * 1024 * 1024)
        decoded = directed.unpack_runtime_decisions(json.loads(json.dumps(packed)))
        self.assertEqual(decoded, expected)
        decoded["photo:image_000000"]["rivals"][0]["referencePhotoIds"].clear()
        self.assertEqual(len(decoded["photo:image_000001"]["rivals"][0]["referencePhotoIds"]), 1000)

    def test_population_varying_overlap_inventories_share_strings_and_record_schemas_losslessly(self):
        population = [f"photo:image_{i:019d}" for i in range(3290)]
        rows = []
        for i, pid in enumerate(population):
            rivals = []
            for view in range(18):
                refs = [population[(i * 17 + view * 31 + j * (7 + view * 2)) % 3290]
                        for j in range(45)]
                rivals.append({
                    "appearanceId": f"qualified-view:{view:032d}", "personId": f"person_{view % 7:032d}",
                    "folder": f"Prospects/Independent Owner {view % 7}", "category": "Prospects",
                    "score": (i + view) % 1000 / 1000, "sameIdentity": False,
                    "referencePhotoIds": refs, "sharedOriginalReferencePhotoIds": refs[:-1],
                    "independentSupportPhotoIds": refs[1:],
                    "blockers": ["insufficient-independent-member-support"] if i % 2 else [],
                })
            rows.append({"photoId": pid, "directedReformation": {"rivals": rivals}})
        expected = {row["photoId"]: row["directedReformation"] for row in rows}
        unique_inventories = {
            tuple(option[field])
            for decision in expected.values() for option in decision["rivals"]
            for field in ("referencePhotoIds", "sharedOriginalReferencePhotoIds",
                          "independentSupportPhotoIds")
        }
        v1_inventory_bytes = sum(len(json.dumps(list(refs), separators=(",", ":")))
                                 for refs in unique_inventories)
        self.assertGreater(v1_inventory_bytes, 64 * 1024 * 1024)
        del unique_inventories
        packed = directed.pack_runtime_decisions(rows)
        self.assertGreater(packed["expandedBytes"], 200_000_000)
        self.assertLess(packed["uncompressedBytes"], 64 * 1024 * 1024)
        self.assertEqual(packed["encoding"], "gzip-base64-interned-json-v2")
        self.assertGreater(packed["sharedStringCount"], 3290)
        self.assertLess(packed["sharedRecordSchemaCount"], 10)
        self.assertIn("strings", packed["storedSectionBytes"])
        decoded = directed.unpack_runtime_decisions(json.loads(json.dumps(packed)))
        self.assertEqual(decoded, expected)
        decoded[population[0]]["rivals"][0]["referencePhotoIds"].clear()
        self.assertEqual(len(decoded[population[1]]["rivals"][0]["referencePhotoIds"]), 45)
