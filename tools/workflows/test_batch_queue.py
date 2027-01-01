"""Tests for the command-line batch queue and the batch board it shares with the ST Queue panel. Run from the repo root."""

import http.server
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import threading
import types
import unittest
from unittest.mock import patch

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import batch_queue as bq  # noqa: E402
from batch import BatchBoard, batch_request  # noqa: E402  (sovereign_territories_nodes, put on the path by batch_queue)
import jobs  # noqa: E402

PATHS = [
    "Female/0_Edit/background/Female_Qwen_Edit_Background.json",
    "Female/0_Edit/background/qwen21/Female_Qwen21_Edit_Background.json",
    "Female/0_Edit/background/qwen21/Female_Qwen21_Edit_Background_Pose.json",
    "Female/0_Edit/background/ideogram/Female_Ideogram_Edit_Background.json",
    "Female/0_Edit/pose/qwen21/Female_Qwen21_Edit_Pose.json",
    "Female/1_Alpha/Female_Qwen_Alpha.json",
    "_templates/ST2_Qwen21_Edit.json",
    "Female/0_Edit/zz_old/Old.json",
    "Female/notes.txt",
]
PLAN = {"workflows": ["a/b.json"], "images": ["Models/x/1.png", "Models/x/2.png"], "runs": 2}
# Edit offers Qwen and Qwen 2.1 and ticks only Qwen 2.1; every other stage offers all and ticks Qwen.
CHOICES = bq.cw.engine_choices_doc({"workspaces": {"W": {"engineChoices": {
    "preselect": ["qwen"], "byStage": {"edit": {"offer": ["qwen", "qwen21"], "preselect": ["qwen21"]}}}}}}, "W")
STAGE_NAMES = ["Female_Qwen_Alpha_1_Prime.json", "Female_Qwen21_Edit_Background.json", "Female_FireRed_Scene_Glamour.json",
               "Female_Qwen_X_Head_Front.json", "Female_Qwen_X_Back.json", "Female_SenseNova_Polish.json", "notes.json"]


class SelectionTests(unittest.TestCase):
    def test_choices_follow_the_folder_and_engines(self):
        self.assertEqual(bq.select_workflows(PATHS, "Female/0_Edit", ["qwen21"]), [
            "Female/0_Edit/background/qwen21/Female_Qwen21_Edit_Background.json",
            "Female/0_Edit/background/qwen21/Female_Qwen21_Edit_Background_Pose.json",
            "Female/0_Edit/pose/qwen21/Female_Qwen21_Edit_Pose.json"])
        self.assertEqual(bq.engines_under(PATHS, "Female/0_Edit/background"), ["qwen", "qwen21", "ideogram"])
        self.assertNotIn("_templates", bq.workflow_folders(PATHS))
        self.assertNotIn("Female/0_Edit/background/qwen21", bq.workflow_folders(PATHS))

    @unittest.skipUnless(shutil.which("node"), "Node.js not installed")
    def test_python_and_the_panel_choose_the_same_workflows(self):
        cases = [["Female/0_Edit", ["qwen21"]], ["Female/0_Edit/background", ["qwen", "ideogram"]], ["Female", ["qwen"]],
                 [["Female/0_Edit/pose", "Female/0_Edit", "Female/1_Alpha"], ["qwen", "qwen21"]],
                 ["Female", ["qwen", "qwen21", "ideogram"]]]
        script = (f"import * as b from {json.dumps((HERE / 'sovereign_territories_nodes/web/batch_queue.js').as_uri())};"
                  f"const p={json.dumps(PATHS)};const c={json.dumps(CHOICES)};"
                  f"console.log(JSON.stringify({{folders:b.workflowFolders(p),"
                  f"chosen:{json.dumps(cases)}.map(([f,e])=>b.selectWorkflows(p,f,e)),"
                  f"engines:b.workflowFolders(p).map((f)=>b.enginesUnder(p,f)),"
                  f"offered:{json.dumps(cases)}.map(([f,e])=>b.selectWorkflows(p,f,e,c)),"
                  f"offeredEngines:b.workflowFolders(p).map((f)=>b.enginesUnder(p,f,c)),"
                  f"ticked:b.workflowFolders(p).map((f)=>b.preselectedUnder(p,f,c)),"
                  f"stages:{json.dumps(STAGE_NAMES)}.map((n)=>b.stageOf(n,c))}}))")
        result = subprocess.run(["node", "--input-type=module", "-e", script], capture_output=True, text=True, check=True)
        folders = bq.workflow_folders(PATHS)
        self.assertEqual(json.loads(result.stdout), {
            "folders": folders,
            "chosen": [bq.select_workflows(PATHS, f, e) for f, e in cases],
            "engines": [bq.engines_under(PATHS, f) for f in folders],
            "offered": [bq.select_workflows(PATHS, f, e, CHOICES) for f, e in cases],
            "offeredEngines": [bq.engines_under(PATHS, f, CHOICES) for f in folders],
            "ticked": [bq.preselected_under(PATHS, f, CHOICES) for f in folders],
            "stages": [bq.stage_of(n, CHOICES) for n in STAGE_NAMES]})

    @unittest.skipUnless(shutil.which("node"), "Node.js not installed")
    def test_a_v3_short_name_runs_its_versions_engine_and_stage_folder_in_python_and_the_panel(self):
        # V3 short names beside their V2 twins: the stamp (choices["versions"]) makes Background.json Qwen21 and its
        # qwen/ copy Qwen; the stage comes from 0_Edit. Unstamped short names stay Qwen, stage "other".
        v3 = "Female/0_Edit/background/Background.json"
        copy = "Female/0_Edit/background/qwen/Background.json"
        paths = [*PATHS, v3, copy, "_custom/0_Edit/Basic.json"]
        choices = {**CHOICES, "versions": {v3: "V3", copy: "V3"}}
        self.assertEqual([bq.engine_in(p, choices) for p in (v3, copy, "_custom/0_Edit/Basic.json")], ["qwen21", "qwen", "qwen"])
        self.assertEqual([bq.stage_of(p, choices) for p in (v3, "_custom/0_Edit/Basic.json")], ["edit", "other"])
        self.assertNotIn("Female/0_Edit/background/qwen", bq.workflow_folders(paths, choices))
        self.assertIn(v3, bq.select_workflows(paths, "Female/0_Edit/background", ["qwen21"], choices))
        self.assertIn(copy, bq.select_workflows(paths, "Female/0_Edit/background", ["qwen"], choices))
        cases = [["Female/0_Edit/background", ["qwen21"]], ["Female/0_Edit", ["qwen"]], ["_custom", ["qwen"]]]
        script = (f"import * as b from {json.dumps((HERE / 'sovereign_territories_nodes/web/batch_queue.js').as_uri())};"
                  f"const p={json.dumps(paths)};const c={json.dumps(choices)};"
                  f"console.log(JSON.stringify({{folders:b.workflowFolders(p,c),"
                  f"offered:{json.dumps(cases)}.map(([f,e])=>b.selectWorkflows(p,f,e,c)),"
                  f"engines:b.workflowFolders(p,c).map((f)=>b.enginesUnder(p,f,c)),"
                  f"ticked:b.workflowFolders(p,c).map((f)=>b.preselectedUnder(p,f,c)),"
                  f"stages:p.map((n)=>b.stageOf(n,c))}}))")
        result = subprocess.run(["node", "--input-type=module", "-e", script], capture_output=True, text=True, check=True)
        folders = bq.workflow_folders(paths, choices)
        self.assertEqual(json.loads(result.stdout), {
            "folders": folders,
            "offered": [bq.select_workflows(paths, f, e, choices) for f, e in cases],
            "engines": [bq.engines_under(paths, f, choices) for f in folders],
            "ticked": [bq.preselected_under(paths, f, choices) for f in folders],
            "stages": [bq.stage_of(n, choices) for n in paths]})

    def test_the_server_lists_each_saved_workflows_version_by_path(self):
        from workflow_versions import versions
        with tempfile.TemporaryDirectory() as root:
            base = pathlib.Path(root)
            files = {"a/V3.json": {"extra": {"st_version": "V3"}}, "a/V2.json": {"extra": {"st_version": "V2"}},
                     "b/Plain.json": {"nodes": [{"type": "STFilenamePrefix"}]},
                     "b/Prompt.json": {"nodes": [{"type": "STPrompt"}]}}
            for rel, wf in files.items():
                (base / rel).parent.mkdir(parents=True, exist_ok=True)
                (base / rel).write_text(json.dumps(wf, indent=1), encoding="utf-8")
            self.assertEqual(versions(base), {"a/V3.json": "V3", "a/V2.json": "V2", "b/Prompt.json": "V3"})
            (base / "a/V3.json").write_text(json.dumps({"extra": {"st_version": "V4"}}), encoding="utf-8")
            (base / "b/Prompt.json").unlink()
            self.assertEqual(versions(base), {"a/V3.json": "V4", "a/V2.json": "V2"}, "rescanned when changed; gone when removed")

    def test_the_stage_mirror_matches_the_generator(self):
        self.assertEqual([bq.stage_of(n, CHOICES) for n in STAGE_NAMES], [bq.cw.stage_of(n) for n in STAGE_NAMES])

    def test_engine_choices_decide_what_is_offered_and_ticked(self):
        self.assertEqual(bq.engines_under(PATHS, "Female/0_Edit/background", CHOICES), ["qwen", "qwen21"])
        self.assertEqual(bq.preselected_under(PATHS, "Female/0_Edit/background", CHOICES), ["qwen21"])
        self.assertEqual(bq.preselected_under(PATHS, "Female", CHOICES), ["qwen", "qwen21"])
        with tempfile.TemporaryDirectory() as root:
            (pathlib.Path(root) / "Models/x").mkdir(parents=True)
            (pathlib.Path(root) / "Models/x/a.png").write_bytes(b"")
            plan = bq.make_plan(PATHS, root, ["Models"], "Female/0_Edit/background", None, choices=CHOICES)
            self.assertEqual((plan["engines"], len(plan["workflows"])), (["qwen21"], 2))
            with self.assertRaisesRegex(ValueError, "No ideogram workflows offered"):
                bq.make_plan(PATHS, root, ["Models"], "Female/0_Edit/background", ["ideogram"], choices=CHOICES)
            none = dict(CHOICES, stages={"edit": {"offer": ["qwen", "qwen21"], "preselect": []}})
            self.assertEqual(bq.make_plan(PATHS, root, ["Models"], "Female/0_Edit", None, choices=none)["engines"], ["qwen"],
                             "nothing pre-selected there: Qwen")
            with self.assertRaisesRegex(ValueError, "No engine is pre-selected"):
                bq.make_plan(PATHS, root, ["Models"], "Female/0_Edit/pose", None, choices=none)

    def test_plan_counts_every_workflow_for_every_image(self):
        with tempfile.TemporaryDirectory() as root:
            for rel in ("Models/catalina/a.png", "Models/catalina/b.png", "Angels/Azaline/c.png", "Angels/Azaline/d.png"):
                (pathlib.Path(root) / rel).parent.mkdir(parents=True, exist_ok=True)
                (pathlib.Path(root) / rel).write_bytes(b"")
            plan = bq.make_plan(PATHS, root, ["Models", "Angels", "Models/catalina"], "Female/0_Edit/background",
                                ["qwen21"], cap=1, runs=2)
            self.assertEqual(plan["images"], ["Models/catalina/a.png", "Angels/Azaline/c.png"])
            self.assertEqual((len(plan["workflows"]), plan["jobs"]), (2, 8))
            self.assertEqual(bq.make_plan(PATHS, root, ["Models"], "Female/0_Edit/background", None)["engines"],
                             ["qwen", "qwen21", "ideogram"])
            with self.assertRaisesRegex(ValueError, "No sensenova workflows"):
                bq.make_plan(PATHS, root, ["Models"], "Female/0_Edit/background", ["sensenova"])
            with self.assertRaisesRegex(ValueError, "No workflow folder"):
                bq.make_plan(PATHS, root, ["Models"], "Female/9_Missing", None)
            both = bq.make_plan(PATHS, root, ["Models"], ["Female/0_Edit/pose", "Female/1_Alpha", "Female/0_Edit/pose"], None)
            self.assertEqual((both["folders"], both["engines"], len(both["workflows"])),
                             (["Female/0_Edit/pose", "Female/1_Alpha"], ["qwen", "qwen21"], 2))


# Composition (NT12 slice 3): FireRed and SenseNova composable; Qwen 2.1 too, but it has pre-generated copies here.
COMPOSE = {**CHOICES, "compose": {"firered": {"label": "FireRed", "template": "ST3_FireRed_Final"},
                                  "qwen21": {"label": "Qwen21", "template": "ST2_Qwen21_Edit"},
                                  "sensenova": {"label": "SenseNova", "template": "ST2_SenseNova_Edit"}},
           "stages": {"edit": {"offer": ["qwen", "qwen21", "sensenova"], "preselect": ["qwen21"]}}}


class ComposeTests(unittest.TestCase):
    def test_composable_engines_join_the_choice_where_they_have_no_copy(self):
        self.assertEqual(bq.select_workflows(PATHS, "Female/0_Edit/background", ["sensenova"], COMPOSE),
                         ["Female/0_Edit/background/sensenova/Female_SenseNova_Edit_Background.json"])
        self.assertEqual(bq.select_workflows(PATHS, "Female/1_Alpha", ["firered"], COMPOSE),
                         ["Female/1_Alpha/firered/Female_FireRed_Alpha.json"])
        self.assertEqual(bq.engines_under(PATHS, "Female/0_Edit/background", COMPOSE), ["qwen", "qwen21", "sensenova"],
                         "FireRed is not offered for edit; Qwen 2.1's installed copies are used, not composed twice")
        with tempfile.TemporaryDirectory() as root:
            (pathlib.Path(root) / "Models/x").mkdir(parents=True)
            (pathlib.Path(root) / "Models/x/a.png").write_bytes(b"")
            plan = bq.make_plan(PATHS, root, ["Models"], "Female/0_Edit/background", ["qwen21", "sensenova"], choices=COMPOSE)
            self.assertEqual(plan["composed"], ["Female/0_Edit/background/sensenova/Female_SenseNova_Edit_Background.json"])
            self.assertIn("  * Female/0_Edit/background/sensenova/", bq.describe(plan, ["Models"]))

    @unittest.skipUnless(shutil.which("node"), "Node.js not installed")
    def test_python_and_the_panel_compose_the_same_choice(self):
        folders = bq.workflow_folders(PATHS)
        script = (f"import * as b from {json.dumps((HERE / 'sovereign_territories_nodes/web/batch_queue.js').as_uri())};"
                  f"const p={json.dumps(PATHS)};const c={json.dumps(COMPOSE)};const f={json.dumps(folders)};"
                  "const all=b.candidates(p,c);"
                  "console.log(JSON.stringify({all,engines:f.map((x)=>b.enginesUnder(p,x,c)),"
                  "ticked:f.map((x)=>b.preselectedUnder(p,x,c)),"
                  "chosen:f.map((x)=>b.selectWorkflows(p,x,['qwen','firered','qwen21','sensenova'],c)),"
                  "from:all.map((x)=>b.composedFrom(x,p,c))}))")
        result = subprocess.run(["node", "--input-type=module", "-e", script], capture_output=True, text=True, check=True)
        got = json.loads(result.stdout)
        self.assertEqual(got["all"], bq.candidates(PATHS, COMPOSE))
        self.assertEqual(got["engines"], [bq.engines_under(PATHS, f, COMPOSE) for f in folders])
        self.assertEqual(got["ticked"], [bq.preselected_under(PATHS, f, COMPOSE) for f in folders])
        self.assertEqual(got["chosen"], [bq.select_workflows(PATHS, f, ["qwen", "firered", "qwen21", "sensenova"], COMPOSE)
                                         for f in folders])
        self.assertEqual([bool(x) for x in got["from"]], [bq.composed(p, PATHS) for p in got["all"]])
        self.assertEqual(got["from"][got["all"].index("Female/1_Alpha/firered/Female_FireRed_Alpha.json")],
                         {"engine": "firered", "source": "Female/1_Alpha/Female_Qwen_Alpha.json"})

    @unittest.skipUnless(shutil.which("node"), "Node.js not installed")
    def test_a_composed_job_is_the_generated_engine_workflow(self):
        """compose.js on a deployed Qwen workflow gives what deploy installs for the engine's generated copy (id aside), in a
        single-hero and a multi-hero workspace layout. Sample: every Qwen 2.1/Ideogram/SenseNova copy and a spread of FireRed
        (Primes, Signature scenes and every 400th), built in memory as `make --create` would, since FireRed is now pre-generated
        only for 0_Edit and Final and composed everywhere else."""
        cw = bq.cw
        cfg = cw.load_cfg()
        rules, files = cw.compose_rules(cfg, "Sovereign Test"), cw.repo_files(cfg)
        pairs, built = [], {}
        for name in sorted(files):
            engine = cw.engine_of(name)
            twin = name.replace(f"_{cw.ENGINES.get(engine, '-')}_", "_Qwen_", 1)
            if engine in rules and engine != "firered" and twin in files:
                pairs.append((engine, name, twin))
        make_args = types.SimpleNamespace(input=None, verbose=False)
        bare_heroes = {i["hero"] for i in cw.prompt_index(cfg, "qwen") if cw.has_bare_source(i["stage"], i["family"])}
        firered = []
        for item in cw.prompt_index(cfg, "firered"):
            item["engine"] = "firered"
            twin = f"{cw.standard_twin(item['name'])}.json"
            # FireRed has no text-to-image graph, and polish, brand and card stay Qwen only
            if twin in files and not cw.is_text_item(item) and item["stage"] not in ("polish", "brand", "card"):
                firered.append(("firered", item, twin))
        sample = ([p for p in firered if "_Alpha_1_Prime" in p[1]["name"]][:6]
                  + [p for p in firered if "_Scene_Signature" in p[1]["name"]][:6] + firered[::400])
        for _, item, twin in sample:
            built[f"{item['name']}.json"] = cw.created_workflow(cfg, item, make_args, bare_heroes)
        # Both sides are built from the current prompts, so editing data/art never needs a regeneration for this to pass.
        items = {f"{i['name']}.json": {**i, "engine": e} for e in {"qwen", *(p[0] for p in pairs)} for i in cw.prompt_index(cfg, e)}
        pairs = [p for p in pairs if p[1] in items and p[2] in items]
        for _, name, _ in pairs:
            built[name] = cw.created_workflow(cfg, items[name], make_args, bare_heroes)
        sample = pairs + [("firered", f"{item['name']}.json", twin) for _, item, twin in sample]
        self.assertGreater(len(sample), 60)
        sources, cases = {}, []
        for engine, name, twin in sample:
            hero, src = files[twin][1], cw.source_of(twin)
            if twin not in sources:
                sources[twin] = cw.created_workflow(cfg, items[twin], make_args, bare_heroes)
                cw.keep_input(sources[twin], cw.read_wf(files[twin][2]))  # the deployed twin's incoming image, as the engine copy keeps
                cw.align_input(sources[twin], cfg)
            expected = cw.as_format(built[name], True, hero)[0]
            cw.align_size(expected, cfg)
            template = cw.read_wf(cw.WF / "_templates" / f"{rules[engine]['template']}_V2.json")
            for folder in ("/".join(src.dirs), pathlib.PurePath(src.install_dir).as_posix()):
                cases.append({"engine": engine, "path": f"{folder}/{twin}", "expected": expected, "template": template,
                              "source": cw.as_format(sources[twin], True, hero)[0]})
        with tempfile.TemporaryDirectory() as tmp:
            data = pathlib.Path(tmp) / "cases.json"
            data.write_text(json.dumps({"rules": rules, "mp": cw.standard_megapixels(cfg), "cases": cases}), encoding="utf-8")
            script = (f"import {{readFileSync}} from 'node:fs';"
                      f"import {{composeWorkflow}} from {json.dumps((HERE / 'sovereign_territories_nodes/web/compose.js').as_uri())};"
                      f"const d=JSON.parse(readFileSync({json.dumps(str(data))},'utf8'));"
                      "console.log(JSON.stringify(d.cases.map((c)=>{try{const w=composeWorkflow(c.source,c.template,c.path,"
                      "c.engine,d.rules[c.engine],d.mp);w.id=c.expected.id;return w;}catch(e){return String(e.message);}})))")
            result = subprocess.run(["node", "--input-type=module", "-e", script], capture_output=True, text=True,
                                    encoding="utf-8", check=True)
        for case, got in zip(cases, json.loads(result.stdout), strict=True):
            with self.subTest(case["path"], engine=case["engine"]):
                self.assertIsInstance(got, dict, got)
                want = case["expected"]
                if got != want:
                    # Known divergence: the generator gives an engine's copy of a folder's base scene (Scene_Signature in
                    # signature/) a subsection of its own name, because its folder is the engine's; composed renders stay
                    # one folder up. Nothing else may differ.
                    have, prefix = cw.get_values(got)[2], cw.get_values(want)[2]
                    self.assertNotEqual(have, prefix, "same output prefix, so the workflows must match")
                    *dirs, sub, file = prefix.split("/")
                    self.assertEqual(have, "/".join([*dirs, file]))
                    v2_workflows = sys.modules["v2_workflows"]
                    cw.set_prefix(got, prefix)
                    v2_workflows.sync_fields(got, file.split("_")[0])
                    self.assertEqual(got, want)


class BoardTests(unittest.TestCase):
    def test_one_browser_claims_a_batch_and_reports_back(self):
        board = BatchBoard()
        batch = board.submit(PLAN)
        self.assertEqual((batch["state"], batch["jobs"]), ("pending", 4))
        self.assertFalse(board.finish(batch["id"], {"queued": 4}))
        self.assertEqual(board.claim(batch["id"])["images"], PLAN["images"])
        self.assertIsNone(board.claim(batch["id"]))
        self.assertFalse(board.cancel(batch["id"]))
        self.assertTrue(board.finish(batch["id"], {"queued": 2, "skipped": ["x: no loader"], "stopped": "Cancelled."}))
        self.assertEqual(board.status(batch["id"])["result"], {"queued": 2, "skipped": ["x: no loader"], "stopped": "Cancelled."})

    def test_unclaimed_batches_can_be_withdrawn_and_bad_plans_are_refused(self):
        board = BatchBoard()
        batch_id = board.submit(PLAN)["id"]
        self.assertTrue(board.cancel(batch_id))
        self.assertIsNone(board.claim(batch_id))
        for bad in ({**PLAN, "runs": 0}, {**PLAN, "images": []}, {**PLAN, "workflows": ["../x.json"]}, [1]):
            body, status, announce = batch_request(board, "POST", [], bad, "in", 1)
            self.assertEqual((status, announce), (400, None), bad)

    def test_requests_need_an_open_browser_to_announce_to(self):
        board = BatchBoard()
        self.assertEqual(batch_request(board, "GET", [], None, "B:/in", 0)[:2], ({"input": "B:/in", "browsers": 0}, 200))
        self.assertEqual(batch_request(board, "POST", [], PLAN, "B:/in", 0)[1], 409)
        body, status, announce = batch_request(board, "POST", [], PLAN, "B:/in", 2)
        self.assertEqual((status, announce, body["browsers"]), (200, body["id"], 2))
        self.assertEqual(batch_request(board, "GET", ["nope"], None, "", 1)[1], 404)


def prompt(image, stage="", model=""):
    nodes = {"1": {"class_type": "STLoadImage", "inputs": {"image": image}}}
    if stage:
        nodes["2"] = {"class_type": "STFilenamePrefix", "inputs": {"stage": stage, "label": "L"}}
    if model:
        nodes["3"] = {"class_type": "UNETLoader", "inputs": {"unet_name": model}}
    return nodes


def queued(number, stage, created=0, image="Angels/Angelica/a.png"):
    return jobs.queued_job([number, f"id{number}", prompt(image, stage), {"create_time": created}, []])


def finished(stage, seconds, end, state="execution_success"):
    status = {"status_str": "success", "messages": [["execution_start", {"timestamp": end - seconds * 1000}],
                                                    [state, {"timestamp": end}]]}
    return jobs.finished_job({"prompt": [0, "x", prompt("Models/petra/p.png", stage)], "status": status})


class JobsTests(unittest.TestCase):
    def test_jobs_are_described_by_person_stage_engine_and_variant(self):
        self.assertEqual(jobs.describe(prompt("Angels/Angelica/a.png", "0_Edit/deluxe/qwen21/Resting-Propped")),
                         {"person": "Angels/Angelica", "stage": "0_Edit/deluxe", "engine": "qwen21",
                          "variant": "Resting-Propped", "label": "L"})
        # Without an engine folder in the stage, the model file tells Qwen 2.1 from the original Qwen.
        self.assertEqual(jobs.describe(prompt("a.png", "0_Edit/background/Basic", "qwen_image_2.1_int8.safetensors"))["engine"], "qwen21")
        original = jobs.describe(prompt("Models/x/a.png", "0_Edit/background/Basic", "qwen_image_edit_2509.safetensors"))
        self.assertEqual((original["engine"], original["stage"], original["variant"]), ("qwen", "0_Edit/background", "Basic"))
        self.assertEqual(jobs.describe({})["engine"], jobs.UNKNOWN)

    def test_a_prefix_with_an_engine_field_names_its_engine_and_variant(self):
        nodes = prompt("Models/x/a.png")
        nodes["2"] = {"class_type": "STFilenamePrefix", "inputs": {"stage": "4_Wardrobe/armor/themes",
                                                                     "label": "Wardrobe_Alchemist", "engine": "Qwen21",
                                                                     "variant": "Alchemist"}}
        self.assertEqual(jobs.describe(nodes), {"person": "Models/x", "stage": "4_Wardrobe/armor/themes",
                                                "engine": "qwen21", "variant": "Alchemist",
                                                "label": "Wardrobe_Alchemist"})

    def test_a_variant_linked_from_st_adaptations_is_its_pick_not_the_link(self):
        nodes = prompt("Models/x/a.png")
        nodes["2"] = {"class_type": "STFilenamePrefix", "inputs": {"stage": "0_Edit/pose", "engine": "Qwen21",
                                                                     "variant": ["9", 1]}}
        nodes["9"] = {"class_type": "STAdaptations", "inputs": {"adaptations": True, "pose": "crouch-ready"}}
        self.assertEqual(jobs.describe(nodes)["variant"], "crouch-ready")
        nodes["9"]["inputs"]["adaptations"] = False
        self.assertEqual(jobs.describe(nodes)["variant"], "base")

    def test_a_hand_made_custom_prefix_without_a_stage_is_named_from_its_template(self):
        def custom(template):
            nodes = prompt("Sisters/Drakness/a.png")
            nodes["2"] = {"class_type": "STFilenamePrefix", "inputs": {
                "layout": "Custom", "custom_template": template, "stage": "", "engine": "FireRed", "variant": ""}}
            return jobs.describe(nodes)

        job = custom("{name}/{engine}/{variant}/{name}_{Engine}_Elegant_2_{id}")
        self.assertEqual((job["person"], job["stage"], job["engine"], job["variant"]),
                         ("Sisters/Drakness", "Elegant_2", "firered", "base"))
        # The file name's words outrank an odd literal folder; with no words, the literal folders are the stage.
        self.assertEqual(custom("{name}/Draknora/{engine}/{name}_{Engine}_Elegant_Translucent_{id}")["stage"],
                         "Elegant_Translucent")
        self.assertEqual(custom("{name}/9_Heroes/{engine}/{name}_{id}")["stage"], "9_Heroes")
        self.assertEqual(custom("{name}_{id}")["stage"], jobs.UNKNOWN)

    def test_a_blank_prefix_is_named_from_the_queued_workflows_path(self):
        nodes = prompt("Sisters/Drakness/a.png", model="qwen_image_2.1_int8.safetensors")
        nodes["2"] = {"class_type": "STFilenamePrefix", "inputs": {"layout": "Category and character folders",
                                                                     "stage": "", "label": "", "engine": "", "variant": ""}}
        stamp = {"extra_pnginfo": {"workflow": {"extra": {
            "st_source": "_custom/Curated/Drakness/0_Edit/0b_Background/0b_Background_Basic.json"}}}}
        neighbours = ["0b_Background.json", "0b_Background_Basic.json", "0b_Background_Bust.json"]
        with patch.object(sys.modules[jobs.derive_source.__module__], "neighbour_files", return_value=neighbours):
            job = jobs.queued_job([3, "id", nodes, stamp, []])
            finished = jobs.finished_job({"prompt": [3, "id", nodes, stamp, []], "status": {}, "outputs": {}})
        self.assertEqual({k: job[k] for k in ("person", "stage", "engine", "variant", "label")},
                         {"person": "Sisters/Drakness", "stage": "_custom/Curated/0_Edit/0b_Background", "engine": "qwen21",
                          "variant": "Basic", "label": "0b_Background_Basic"})
        # The _ branch stays and the character folder goes, as in the output path.
        self.assertEqual((finished["stage"], finished["variant"]), ("_custom/Curated/0_Edit/0b_Background", "Basic"))

    def test_the_running_workflow_is_the_graph_the_browser_queued(self):
        graph = {"nodes": [], "links": []}
        running = [[1, "a", {}, {"extra_pnginfo": {"workflow": graph}}, []], [2, "b", {}, {}, []]]
        self.assertEqual(jobs.running_workflow(running), {"id": "a", "workflow": graph})
        self.assertEqual(jobs.running_workflow(running, "a")["workflow"], graph)
        self.assertIsNone(jobs.running_workflow(running, "b"))  # queued from the API, with no editor graph
        self.assertIsNone(jobs.running_workflow(running, "c"))

    def test_engine_folders_match_the_generator(self):
        # Every engine, Qwen and MiniMax included, has an output folder of its own through the {engine} field.
        self.assertEqual(set(jobs.ENGINE_FOLDERS), set(bq.cw.source_naming.ENGINES))

    def test_estimates_use_each_jobs_own_stage_and_engine_timing(self):
        day = 1_000_000_000
        done = ([finished("0_Edit/background/qwen21", 40, day + i * 1000) for i in range(3)]
                + [finished("0_Edit/pose/qwen21", 60, day + 10_000 + i) for i in range(3)]
                + [finished("0_Edit/background", 20, day + 20_000 + i) for i in range(3)]
                + [finished("0_Edit/pose/qwen21", 5, day + 30_000, "execution_error")])
        waiting = [queued(5, "0_Edit/pose/qwen21", 1000), queued(4, "0_Edit/deluxe/qwen21", 1000),
                   queued(9, "0_Edit/background/sensenova", 500_000, "Sisters/Draknoxa/z.png")]
        s = jobs.summarize([], waiting, done, now_ms=day + 40_000, since_ms=day)
        # pose/qwen21 60 s; deluxe/qwen21 has no stage timing, so qwen21's mean 50 s; sensenova was never timed.
        self.assertEqual(s["estimate"]["seconds"], 110)
        self.assertEqual(s["estimate"]["unknown"], 1)
        self.assertEqual(s["waitingBy"]["engine"], [{"engine": "qwen21", "jobs": 2, "seconds": 110, "unknown": 0},
                                                    {"engine": "sensenova", "jobs": 1, "seconds": 0, "unknown": 1}])
        self.assertEqual(s["today"], {"done": 9, "failed": 1, "interrupted": 0})
        self.assertEqual([n["stage"] for n in s["next"]], ["0_Edit/deluxe", "0_Edit/pose", "0_Edit/background"])
        # Jobs queued minutes apart are separate batches.
        self.assertEqual([(b["jobs"], b["people"]) for b in s["batches"]],
                         [(2, [["Angels/Angelica", 2]]), (1, [["Sisters/Draknoxa", 1]])])
        self.assertEqual(s["recent"][0]["state"], "error")

    def test_a_finished_job_shows_its_saved_image_before_any_preview(self):
        outputs = {"7": {"images": [{"filename": "cmp.png", "subfolder": "", "type": "temp"}]},
                   "9": {"images": [{"filename": "a_00001_.png", "subfolder": "Models/petra/qwen", "type": "output"}]}}
        entry = {"prompt": [0, "x", prompt("Models/petra/p.png", "0_Edit/background")], "outputs": outputs}
        self.assertEqual(jobs.finished_job(entry)["image"],
                         {"filename": "a_00001_.png", "subfolder": "Models/petra/qwen", "type": "output"})
        self.assertEqual(jobs.first_image({"7": outputs["7"]})["type"], "temp")
        self.assertIsNone(jobs.first_image({"3": {"text": ["no images"]}}))

    def test_the_running_job_counts_only_its_remaining_time(self):
        day = 1_000_000_000
        done = [finished("0_Edit/background/qwen21", 40, day + i) for i in range(3)]
        s = jobs.summarize([queued(1, "0_Edit/background/qwen21")], [], done, now_ms=day + 2 + 15_000, since_ms=day)
        self.assertEqual((s["running"][0]["elapsed"], s["running"][0]["expected"], s["estimate"]["seconds"]), (15, 40.0, 25))


class FakeComfy:
    """A local server answering /sovereign/batch like the ST node; `browser` decides what an open tab does."""

    def __init__(self, input_root, browsers=1, browser=None, node=True):
        self.board, self.input_root, self.browsers = BatchBoard(), str(input_root), browsers
        self.posts = 0
        fake = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, *_):
                pass

            def answer(self, method):
                if not node or not self.path.startswith("/sovereign/batch"):
                    body, status, announce = {"error": "Not Found"}, 404, None
                else:
                    length = int(self.headers.get("Content-Length") or 0)
                    data = json.loads(self.rfile.read(length)) if length else None
                    parts = [p for p in self.path[len("/sovereign/batch"):].split("/") if p]
                    fake.posts += method == "POST" and not parts
                    body, status, announce = batch_request(fake.board, method, parts, data, fake.input_root, fake.browsers)
                raw = json.dumps(body).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
                if announce and browser:
                    browser(fake.board, announce)

            def do_GET(self):
                self.answer("GET")

            def do_POST(self):
                self.answer("POST")

        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()


def queues_everything(board, batch_id):
    plan = board.claim(batch_id)
    board.finish(batch_id, {"queued": plan["jobs"], "skipped": [], "stopped": ""})


class SendTests(unittest.TestCase):
    def setUp(self):
        self.inputs = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.inputs)
        self.plan = {**PLAN, "source": "test", "jobs": 4}
        self.lines = []

    def send(self, comfy, inputs=None, claim_timeout=60, approved=False):
        self.addCleanup(comfy.close)
        return bq.send(comfy.url, self.plan, inputs or self.inputs, "Sovereign Test", claim_timeout, 60,
                       sleep=lambda _: None, out=self.lines.append, approved=approved)

    def test_yes_tells_the_browser_the_batch_is_already_approved(self):
        claimed = []

        def browser(board, batch_id):
            claimed.append(board.claim(batch_id)["approved"])
            board.finish(batch_id, {"queued": 4, "skipped": [], "stopped": ""})

        self.assertEqual(self.send(FakeComfy(self.inputs, browser=browser), approved=True), 0)
        self.assertEqual(self.send(FakeComfy(self.inputs, browser=browser)), 0)
        self.assertEqual(claimed, [True, False])
        self.assertIn("without asking (--yes)", self.lines[0])

    def test_a_claimed_batch_reports_the_browsers_result(self):
        self.assertEqual(self.send(FakeComfy(self.inputs, browser=queues_everything)), 0)
        self.assertIn("Queued 4 of 4 job(s).", self.lines)

    def test_an_unclaimed_batch_is_withdrawn(self):
        comfy = FakeComfy(self.inputs)
        self.assertEqual(self.send(comfy, claim_timeout=3), 1)
        self.assertIn("withdrawn", self.lines[-1])
        self.assertEqual(comfy.board.status(self.lines[0].split()[2])["state"], "cancelled")

    def test_another_workspace_or_an_old_node_gets_nothing(self):
        comfy = FakeComfy(self.inputs, browser=queues_everything)
        self.assertEqual(self.send(comfy, inputs=tempfile.gettempdir()), 2)
        self.assertIn("not Sovereign Test", self.lines[-1])
        self.assertEqual(comfy.posts, 0)
        self.assertEqual(self.send(FakeComfy(self.inputs, node=False)), 2)
        self.assertIn("older ST node", self.lines[-1])
        self.assertEqual(self.send(FakeComfy(self.inputs, browsers=0)), 2)
        self.assertIn("No browser has this workspace open", self.lines[-1])


if __name__ == "__main__":
    unittest.main()
