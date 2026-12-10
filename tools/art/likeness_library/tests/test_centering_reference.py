import pathlib
import sys
import tempfile
import types
import unittest
from unittest import mock

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[4]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.art.likeness_library import centering_reference as ref  # noqa: E402
from tools.art.likeness_library import normal_rebase  # noqa: E402


def groups(identities, photos=5, unassigned=0, seed=0):
    rng = np.random.default_rng(seed)
    entries = [(f"{name}-{index}", f"Models/{name}", rng.normal(size=4))
               for name in range(identities) for index in range(photos)]
    entries += [(f"u-{index}", None, rng.normal(size=4)) for index in range(unassigned)]
    return ref.group_vectors(entries)


class CenteringReferenceTests(unittest.TestCase):
    def setUp(self):
        scratch = ROOT / "tmp" / "centering-reference-tests"
        scratch.mkdir(parents=True, exist_ok=True)
        temp = tempfile.TemporaryDirectory(dir=scratch)
        self.addCleanup(temp.cleanup)
        self.base = pathlib.Path(temp.name).resolve()
        self.registry = self.base / "registry"
        patcher = mock.patch.object(ref, "REGISTRY", self.registry)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.universe = self.base / "Sovereign Territories Universes" / "duvals-1"
        self.universe.mkdir(parents=True)

    def register(self, name="females-v1", vector=(0.1, 0.2, 0.3, 0.4), model="m1"):
        record = ref.make_record(np.asarray(vector), name, model, {"namedIdentities": 20})
        ref.write_new(self.registry / f"{name}.json", record)
        return record

    def test_records_are_hash_checked_and_never_overwritten(self):
        record = self.register()
        self.assertEqual(ref.load_registry("females-v1")["vectorSha256"], record["vectorSha256"])
        with self.assertRaises(FileExistsError):
            self.register()
        tampered = dict(record, vector=[0.5, *record["vector"][1:]])
        with self.assertRaisesRegex(ValueError, "vectorSha256"):
            ref.validate_record(tampered, "tampered")

    def test_universe_requires_a_pin_and_rejects_a_conflicting_request(self):
        with self.assertRaisesRegex(ValueError, "pins no centering reference"):
            ref.resolve(self.universe)
        self.assertIsNone(ref.resolve(self.base / "outside"))
        self.register()
        with self.assertRaisesRegex(ValueError, "not in the registry"):
            ref.write_pin(self.universe, "females-v2")
        ref.write_pin(self.universe, "females-v1")
        self.assertEqual(ref.resolve(self.universe)["choice"], "females-v1")
        with self.assertRaisesRegex(ValueError, "differs from this Universe's pin"):
            ref.resolve(self.universe, "self")
        with self.assertRaisesRegex(ValueError, "already pins"):
            ref.write_pin(self.universe, "self")

    def test_self_reference_needs_enough_identities_and_is_balanced(self):
        with self.assertRaisesRegex(ValueError, "Pin a registry reference"):
            ref.build_self(groups(19), "duvals-1", "m1")
        with self.assertRaisesRegex(ValueError, "this run has 0"):
            ref.build_self(groups(25, photos=4), "duvals-1", "m1")
        population = groups(20, unassigned=3)
        record = ref.build_self(population, "people-1", "m1")
        expected = np.mean([np.mean(vectors, axis=0) for vectors in population.values()], axis=0)
        np.testing.assert_allclose(record["vector"], expected, atol=1e-7)
        self.assertEqual(record["provenance"]["namedIdentities"], 20)

    def test_run_record_flags_drift_and_identity_growth(self):
        record = self.register(vector=(0.0, 0.0, 0.0, 0.0))
        resolved = {"choice": "females-v1"}
        receipt = ref.run_record(resolved, record, groups(40))
        self.assertGreater(receipt["populationDrift"], ref.DRIFT_NOTICE)
        self.assertEqual(len(receipt["notices"]), 2)
        self.assertEqual(receipt["runNamedIdentities"], 40)

    def test_rebase_uses_the_fixed_mean_whatever_the_population(self):
        record = self.register(model="m1")
        centering = {"choice": "females-v1", "record": record, "vector": np.asarray(record["vector"])}
        embedder = types.SimpleNamespace(_model_identity=lambda _cv2: ({}, "m1"))

        def rows(count, offset):
            built = [{"source": f"s{index}", "sourceHash": f"h{index}", "owner": "Models/Molly Duval",
                      "bucket": "gallery"} for index in range(count)]
            raw = {row["source"]: types.SimpleNamespace(raw=np.full(4, offset + index))
                   for index, row in enumerate(built)}
            return built, raw

        narrow, wide = rows(3, 10.0), rows(30, -4.0)
        first, receipt = normal_rebase._fixed_centering(self.universe, centering, *narrow, embedder)
        second, _ = normal_rebase._fixed_centering(self.universe, centering, *wide, embedder)
        np.testing.assert_array_equal(first, second)
        self.assertEqual(receipt["vectorSha256"], record["vectorSha256"])
        other = types.SimpleNamespace(_model_identity=lambda _cv2: ({}, "m2"))
        with self.assertRaisesRegex(ValueError, "face model"):
            normal_rebase._fixed_centering(self.universe, centering, *narrow, other)


if __name__ == "__main__":
    unittest.main()
