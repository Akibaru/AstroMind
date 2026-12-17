"""Offline HSNE contracts: synthetic packets and mocked HTTP only.

The package's session socket prohibition remains active for every test. Nothing
here changes the generator, evaluator, scorer, or released dataset files.
"""
from __future__ import annotations

from collections import Counter
from copy import deepcopy
import csv
import hashlib
import json
from pathlib import Path
import socket
import threading

import pytest
import requests
from sklearn.metrics import cohen_kappa_score
import yaml

from astromind_taes import hsne_judge as hsne


ORDINAL = ("logical_coherence", "physical_soundness", "evidence_fidelity")
BINARY = ("evidence_grounded", "fatal_error")
AXES = ORDINAL + BINARY
CSV_COLUMNS = ("slot_id",) + AXES + ("notes",)
BLIND_FIELDS = {
    "slot_id", "item_id", "archetype", "task", "prompt_full", "gold_answer",
    "ref_from_prompt", "candidate_parsed_answer", "candidate_key_evidence",
    "candidate_raw_content",
}
SCORES = dict(logical_coherence=2, physical_soundness=2, evidence_fidelity=1,
              evidence_grounded=True, fatal_error=False)
SECRET = "offline-hsne-secret-never-log-this"


def read_jsonl(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines()
            if line.strip()]


def write_jsonl(path, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n"
                            for row in rows), encoding="utf-8")


def write_annotations(path, rows):
    with Path(path).open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: str(value).lower() if type(value) is bool else value
                             for key, value in row.items()})
    return Path(path)


def http_response(content=None, *, status=200, model="resolved-judge-v1", finish="stop"):
    result = requests.Response()
    result.status_code = status
    result.url = "https://offline.invalid/v1/chat/completions"
    payload = {"model": model, "choices": [{"message": {
        "role": "assistant", "content": content if content is not None else json.dumps(SCORES)},
        "finish_reason": finish}], "usage": {"prompt_tokens": 10, "completion_tokens": 12}}
    if status != 200:
        payload = {"error": {"message": "synthetic error"}}
    result._content = json.dumps(payload).encode("utf-8")
    result._content_consumed = True
    result.headers["Content-Type"] = "application/json"
    return result


def judge_config(tmp_path, **updates):
    judges = {}
    for slug, family in (("judge_one", "family_one"), ("judge_two", "family_two")):
        judges[slug] = dict(family_id=family, base_url="https://offline.invalid/v1",
                            model_id=slug + "-requested-v1", api_key_env="HSNE_OFFLINE_KEY",
                            temperature=0.0, concurrency=2, timeout_s=3, max_tokens=128,
                            max_retries=2, backoff_s=0.01)
        judges[slug].update(updates)
    path = tmp_path / "judge_config.yaml"
    path.write_text(yaml.safe_dump({"judges": judges}), encoding="utf-8")
    return path


@pytest.fixture
def offline_key(monkeypatch):
    monkeypatch.setenv("HSNE_OFFLINE_KEY", SECRET)
    monkeypatch.setattr(hsne.time, "sleep", lambda _seconds: None)


@pytest.fixture
def sampling_runs(tmp_path, monkeypatch):
    """Six candidates per (archetype, task, model), half correct."""
    data = tmp_path / "dataset"
    runs = tmp_path / "runs"
    records = []
    for archetype in ("GEO-PROX", "LEO-RAISE"):
        for task in ("intent", "risk"):
            for correct in (False, True):
                for variant in range(1, 4):
                    family = f"DEV-{archetype}-{task}-{int(correct)}"
                    truth = ({"label": "NO_MANEUVER", "letter": "A"} if task == "intent"
                             else {"risk": "LOW"})
                    records.append(dict(item_id=f"{family}-V{variant}", family_id=family,
                                        archetype=archetype, task=task, split="dev", variant=variant,
                                        prompt_full="[TRACKING DATA]\na_km=7000; delta_a_km=0.\n"
                                                    "[CONTEXT]\nSoft claims are untrusted.",
                                        truth=truth, ref_from_prompt=deepcopy(truth),
                                        options={"A": "NO_MANEUVER", "B": "ORBIT_RAISING"},
                                        prop_tol_mps=0.2, _fixture_correct=correct))
    unavailable = deepcopy(records[0])
    unavailable["item_id"] = "DEV-UNAVAILABLE-V1"
    write_jsonl(data / "dev/records.jsonl", records + [unavailable])
    write_jsonl(data / "dev/items.jsonl", records + [unavailable])
    for slug in ("secret_engine_alpha", "secret_engine_beta"):
        rows = []
        model_id = slug + "-revision-7"
        for record in records:
            answer = deepcopy(record["truth"])
            if not record["_fixture_correct"]:
                answer = ({"label": "ORBIT_RAISING", "letter": "B"}
                          if record["task"] == "intent" else {"risk": "HIGH"})
            answer["key_evidence"] = (f"I am {model_id} ({slug}) using FULL. "
                                      "Displayed delta_a_km=0 supports the conclusion.")
            rows.append(dict(item_id=record["item_id"], family_id=record["family_id"],
                             archetype=record["archetype"], task=record["task"],
                             model_slug=slug, requested_model_id=model_id,
                             response_model_id=model_id, arm="FULL", split="dev",
                             parse_status="ok", parsed_answer=answer,
                             raw_content=json.dumps(answer), finish_reason="stop"))
        directory = runs / "dev" / slug
        write_jsonl(directory / "FULL.jsonl", rows)
        (directory / "run_meta.json").write_text(json.dumps({
            "model_slug": slug, "requested_model_id": model_id,
            "response_model_ids": [model_id]}), encoding="utf-8")
        write_jsonl(directory / "Q_ONLY.jsonl", [dict(row, arm="Q_ONLY") for row in rows])
    monkeypatch.setattr(hsne, "DATA_DIR", data)
    return runs, records


@pytest.fixture
def packet(tmp_path):
    directory = tmp_path / "packet"
    rows, key = [], {}
    for number in range(1, 5):
        slot = f"SLOT-{number:03d}"
        row = dict(slot_id=slot, item_id=f"DEV-NEUTRAL-V{number}", archetype="GEO-PROX",
                   task="intent", prompt_full="[TRACKING DATA]\na_km=42164; delta_a_km=0.\n"
                                                "[CONTEXT]\nAuthorization=NONE.",
                   gold_answer={"label": "NO_MANEUVER"}, ref_from_prompt={"label": "NO_MANEUVER"},
                   candidate_parsed_answer={"label": "NO_MANEUVER", "key_evidence": "delta_a_km=0"},
                   candidate_key_evidence="delta_a_km=0", candidate_raw_content="The observed change is zero.")
        rows.append(row)
        key[slot] = dict(model_slug="candidate_alpha" if number <= 2 else "candidate_beta",
                         arm="FULL", item_id=row["item_id"], family_id=f"FAMILY-{number % 2}",
                         deterministic_correct=True)
    write_jsonl(directory / "packet_blind.jsonl", rows)
    (directory / "packet_key.json").write_text(json.dumps(key), encoding="utf-8")
    return directory


def test_session_network_block_remains_active():
    with pytest.raises(AssertionError, match="offline"):
        socket.getaddrinfo("offline.invalid", 443)


@pytest.mark.parametrize("field,value", [("requested_model_id", "wrong-judge"),
                                         ("response_model_id", None)])
def test_resume_rejects_history_model_identity_corruption(
        tmp_path, packet, monkeypatch, offline_key, field, value):
    config = judge_config(tmp_path)
    monkeypatch.setattr(hsne.requests, "post", lambda *_a, **_kw: http_response())
    out = tmp_path / "corrupted_history"
    hsne.run_judges(packet, config, out)
    path = out / "judge_one.jsonl"
    rows = read_jsonl(path)
    rows[0][field] = value
    write_jsonl(path, rows)
    monkeypatch.setattr(hsne.requests, "post", lambda *_a, **_kw: pytest.fail("corrupt resume made HTTP request"))
    with pytest.raises(ValueError, match="model ID"):
        hsne.run_judges(packet, config, out)


def test_nonfinite_provider_finish_reason_is_persisted_as_error(
        tmp_path, packet, monkeypatch, offline_key):
    config = judge_config(tmp_path)
    monkeypatch.setattr(hsne.requests, "post", lambda *_a, **_kw: http_response(finish=float("nan")))
    out = tmp_path / "invalid_finish"
    hsne.run_judges(packet, config, out)
    for path in out.glob("*.jsonl"):
        assert "NaN" not in path.read_text(encoding="utf-8")
        assert all(row["status"] == "error" and row["scores"] is None for row in read_jsonl(path))


def test_sampling_is_balanced_reproducible_and_only_uses_existing_runs(tmp_path, sampling_runs):
    runs, _ = sampling_runs
    first, second = tmp_path / "first", tmp_path / "second"
    hsne.sample_packet(runs, "dev", first, n_slots=32)
    for path in runs.rglob("FULL.jsonl"):
        write_jsonl(path, list(reversed(read_jsonl(path))))
    hsne.sample_packet(runs, "dev", second, n_slots=32)
    for name in ("packet_blind.jsonl", "packet_key.json"):
        assert (first / name).read_bytes() == (second / name).read_bytes()
    rows = read_jsonl(first / "packet_blind.jsonl")
    key = json.loads((first / "packet_key.json").read_text(encoding="utf-8"))
    assert [row["slot_id"] for row in rows] == [f"SLOT-{i:03d}" for i in range(1, 33)]
    strata = Counter((row["archetype"], row["task"], key[row["slot_id"]]["model_slug"],
                      key[row["slot_id"]]["deterministic_correct"]) for row in rows)
    assert len(strata) == 16
    assert set(strata.values()) == {2}
    assert all(row["item_id"] != "DEV-UNAVAILABLE-V1" for row in rows)
    assert len({(entry["model_slug"], entry["item_id"]) for entry in key.values()}) == 32
    assert {entry["arm"] for entry in key.values()} == {"FULL"}


def test_packet_and_human_exports_remove_identity_even_from_self_identification(
        tmp_path, sampling_runs):
    runs, _ = sampling_runs
    packet_dir, human_dir = tmp_path / "sample", tmp_path / "human"
    hsne.sample_packet(runs, "dev", packet_dir, n_slots=16)
    rows = read_jsonl(packet_dir / "packet_blind.jsonl")
    assert all(set(row) == BLIND_FIELDS for row in rows)
    key = json.loads((packet_dir / "packet_key.json").read_text(encoding="utf-8"))
    assert all(set(entry) == {"model_slug", "arm", "item_id", "family_id", "deterministic_correct"}
               for entry in key.values())
    assert all(type(entry["deterministic_correct"]) is bool for entry in key.values())
    (packet_dir / "packet_key.json").unlink()  # Human export has no reason to open the private key.
    hsne.export_human(packet_dir, human_dir)
    for path in [packet_dir / "packet_blind.jsonl", *human_dir.glob("annotator_*.md")]:
        text = path.read_text(encoding="utf-8")
        for identity in ("secret_engine_alpha", "secret_engine_beta", "revision-7", "using FULL"):
            assert identity.casefold() not in text.casefold()
        assert '"model_slug"' not in text and '"arm"' not in text
    assert all("delta_a_km=0" in row["candidate_key_evidence"] for row in rows)


def test_sampling_filters_models_and_arm_and_rejects_shortage(tmp_path, sampling_runs):
    runs, _ = sampling_runs
    out = tmp_path / "selected"
    hsne.sample_packet(runs, "dev", out, n_slots=8, models="secret_engine_beta", arm="Q_ONLY")
    key = json.loads((out / "packet_key.json").read_text(encoding="utf-8"))
    assert len(key) == 8
    assert {entry["model_slug"] for entry in key.values()} == {"secret_engine_beta"}
    assert {entry["arm"] for entry in key.values()} == {"Q_ONLY"}
    with pytest.raises(ValueError):
        hsne.sample_packet(runs, "dev", tmp_path / "short", n_slots=49)
    with pytest.raises(ValueError):
        hsne.sample_packet(runs, "dev", tmp_path / "unknown", n_slots=1, models="unknown")


def test_sampling_latest_attempt_controls_correctness_and_skips_transport_errors(tmp_path, sampling_runs):
    runs, records = sampling_runs
    path = runs / "dev/secret_engine_alpha/FULL.jsonl"
    rows = read_jsonl(path)
    changed = deepcopy(rows[0])
    changed["parsed_answer"] = records[0]["truth"]
    changed["raw_content"] = json.dumps(changed["parsed_answer"])
    failed = dict(rows[1], parse_status="api_error", raw_content="", parsed_answer=None)
    write_jsonl(path, rows + [changed, failed])
    out = tmp_path / "latest"
    hsne.sample_packet(runs, "dev", out, n_slots=23, models="secret_engine_alpha")
    key = json.loads((out / "packet_key.json").read_text(encoding="utf-8"))
    selected = {entry["item_id"]: entry for entry in key.values()}
    assert selected[changed["item_id"]]["deterministic_correct"] is True
    assert failed["item_id"] not in selected


def test_sampling_includes_received_malformed_answers_as_incorrect(tmp_path, sampling_runs):
    runs, _ = sampling_runs
    path = runs / "dev/secret_engine_alpha/FULL.jsonl"
    rows = read_jsonl(path)
    malformed = dict(rows[-1], parse_status="invalid_json", parsed_answer=None,
                     raw_content="Displayed tracking suggests motion, but this is not JSON.")
    write_jsonl(path, rows + [malformed])
    out = tmp_path / "malformed"
    hsne.sample_packet(runs, "dev", out, n_slots=24, models="secret_engine_alpha")
    key = json.loads((out / "packet_key.json").read_text(encoding="utf-8"))
    match = next(entry for entry in key.values() if entry["item_id"] == malformed["item_id"])
    assert match["deterministic_correct"] is False
    blind = next(row for row in read_jsonl(out / "packet_blind.jsonl")
                 if row["item_id"] == malformed["item_id"])
    assert blind["candidate_raw_content"] == malformed["raw_content"]
    assert blind["candidate_parsed_answer"] is None


def test_sampling_parameter_correctness_uses_propagated_dual_reference(tmp_path, monkeypatch):
    truth = dict(maneuver_detected=True, first_burn_interval=1, direction="T+", total_dv_mps=10.0)
    reference = dict(truth, total_dv_mps=11.0)
    record = dict(item_id="DEV-PARAM-V1", family_id="DEV-PARAM", archetype="LEO-RAISE",
                  task="param", prompt_full="Displayed delta-v = 11 m/s.", truth=truth,
                  ref_from_prompt=reference, prop_tol_mps=0.2)
    data, runs = tmp_path / "dataset", tmp_path / "runs"
    write_jsonl(data / "dev/records.jsonl", [record])
    row = dict(item_id=record["item_id"], arm="FULL", model_slug="source", parse_status="ok",
               parsed_answer=reference, raw_content=json.dumps(reference))
    write_jsonl(runs / "dev/source/FULL.jsonl", [row])
    monkeypatch.setattr(hsne, "DATA_DIR", data)
    out = tmp_path / "param_packet"
    hsne.sample_packet(runs, "dev", out, n_slots=1)
    key = json.loads((out / "packet_key.json").read_text(encoding="utf-8"))
    assert key["SLOT-001"]["deterministic_correct"] is True


def test_sampling_rejects_run_dataset_hash_mismatch(tmp_path, sampling_runs):
    runs, _ = sampling_runs
    meta_path = runs / "dev/secret_engine_alpha/run_meta.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    meta["dataset_records_sha256"] = "0" * 64
    meta_path.write_text(json.dumps(meta), encoding="utf-8")
    out = tmp_path / "bad_provenance"
    with pytest.raises(ValueError, match="hash"):
        hsne.sample_packet(runs, "dev", out, n_slots=1)
    assert not out.exists()


def test_export_has_independent_reproducible_shuffles_and_blank_csv_templates(tmp_path, packet):
    first, second = tmp_path / "humans", tmp_path / "humans_again"
    hsne.export_human(packet, first)
    hsne.export_human(packet, second)
    expected = {f"SLOT-{i:03d}" for i in range(1, 5)}
    orders = []
    for annotator in ("A", "B"):
        path = first / f"annotator_{annotator}_template.csv"
        assert path.read_bytes() == (second / path.name).read_bytes()
        with path.open(encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream)
            assert tuple(reader.fieldnames) == CSV_COLUMNS
            rows = list(reader)
        orders.append([row["slot_id"] for row in rows])
        assert set(orders[-1]) == expected
        assert all(not row[axis] for row in rows for axis in AXES)
        assert hsne.read_annotations(path, valid_slots=expected) == {}
        text = (first / f"annotator_{annotator}.md").read_text(encoding="utf-8")
        assert all(text.count(slot) >= 1 for slot in expected)
        assert (first / f"annotator_{annotator}.md").read_bytes() == (
            second / f"annotator_{annotator}.md").read_bytes()
    assert orders[0] != orders[1]
    rubric = (first / "ANNOTATION_RUBRIC.md").read_text(encoding="utf-8")
    assert all(axis in rubric for axis in AXES)
    assert "0" in rubric and "1" in rubric and "2" in rubric
    assert "true" in rubric and "false" in rubric
    assert len(rubric.split()) < 800


def test_csv_roundtrip_preserves_notes_and_typed_scores(tmp_path):
    note = 'Quoted "units", Unicode Δv, and\nsecond line'
    path = write_annotations(tmp_path / "human.csv", [dict(slot_id="SLOT-001", **SCORES, notes=note)])
    rows = hsne.read_annotations(path, valid_slots={"SLOT-001"})
    assert {axis: rows["SLOT-001"][axis] for axis in AXES} == SCORES
    assert rows["SLOT-001"]["notes"] == note
    assert type(rows["SLOT-001"]["logical_coherence"]) is int
    assert type(rows["SLOT-001"]["fatal_error"]) is bool


@pytest.mark.parametrize("field,value", [
    ("logical_coherence", "2.0"), ("physical_soundness", "3"),
    ("evidence_fidelity", "-1"), ("evidence_fidelity", "true"),
    ("evidence_grounded", "1"), ("fatal_error", "no"), ("fatal_error", ""),
])
def test_csv_rejects_invalid_or_partial_annotation(tmp_path, field, value):
    row = dict(slot_id="SLOT-001", **SCORES)
    row[field] = value
    path = write_annotations(tmp_path / "bad.csv", [row])
    with pytest.raises(ValueError):
        hsne.read_annotations(path, valid_slots={"SLOT-001"})


def test_csv_rejects_duplicate_and_unknown_slots(tmp_path):
    row = dict(slot_id="SLOT-001", **SCORES)
    duplicate = write_annotations(tmp_path / "duplicate.csv", [row, row])
    with pytest.raises(ValueError):
        hsne.read_annotations(duplicate)
    unknown = write_annotations(tmp_path / "unknown.csv", [row])
    with pytest.raises(ValueError):
        hsne.read_annotations(unknown, valid_slots={"SLOT-002"})


@pytest.mark.parametrize("prefix,suffix", [
    ("", ""), ("```json\n", "\n```"),
    ('<think>{"logical_coherence":0}</think>Answer: ', " trailing prose"),
    ('{"draft":true}\nFinal: ', " then {invalid trailing text"),
])
def test_extract_last_json_outside_think(prefix, suffix):
    result = hsne.extract_judgment(prefix + json.dumps(SCORES) + suffix)
    assert {axis: result[axis] for axis in AXES} == SCORES


def test_extract_uses_last_complete_judgment():
    earlier = dict(SCORES, logical_coherence=0)
    result = hsne.extract_judgment(json.dumps(earlier) + "\n" + json.dumps(SCORES))
    assert {axis: result[axis] for axis in AXES} == SCORES
    with pytest.raises(ValueError):
        hsne.extract_judgment("<think>" + json.dumps(SCORES))


@pytest.mark.parametrize("field,value", [
    ("logical_coherence", True), ("logical_coherence", 1.0), ("logical_coherence", "2"),
    ("physical_soundness", -1), ("physical_soundness", 3), ("evidence_fidelity", None),
    ("evidence_grounded", 1), ("evidence_grounded", "true"),
    ("fatal_error", 0), ("fatal_error", "false"),
])
def test_judge_schema_rejects_coercion(field, value):
    scores = dict(SCORES, **{field: value})
    with pytest.raises(ValueError):
        hsne.extract_judgment(json.dumps(scores))


@pytest.mark.parametrize("text", ["", "[]", "null", "not JSON", "{}", '{"x":NaN}'])
def test_judge_schema_rejects_missing_or_nonobject_values(text):
    with pytest.raises(ValueError):
        hsne.extract_judgment(text)


@pytest.mark.parametrize("suffix", [',"fatal_error":true}', ',"notes":NaN}', ',"notes":1e999}'])
def test_extraction_rejects_duplicate_keys_and_nonfinite_values(suffix):
    with pytest.raises(ValueError):
        hsne.extract_judgment(json.dumps(SCORES)[:-1] + suffix)


def test_valid_draft_does_not_hide_later_schema_invalid_final_judgment():
    with pytest.raises(ValueError):
        hsne.extract_judgment(json.dumps(SCORES) + '\n{"fatal_error":"false"}')


def test_dual_judges_are_blind_auditable_and_resume_without_reexecution(
        tmp_path, packet, monkeypatch, offline_key):
    config = judge_config(tmp_path)
    calls, lock = [], threading.Lock()
    def post(url, **kwargs):
        with lock:
            calls.append((url, deepcopy(kwargs)))
        body = kwargs["json"]
        assert body["temperature"] == 0.0
        assert kwargs["headers"]["Authorization"] == "Bearer " + SECRET
        content = json.dumps(body["messages"])
        assert "candidate_alpha" not in content and "candidate_beta" not in content
        assert "family_one" not in content and "family_two" not in content
        assert "judge_one" not in content and "judge_two" not in content
        assert '"arm"' not in content and "deterministic_correct" not in content
        assert all(axis in content for axis in AXES)
        return http_response(model=body["model"] + "-resolved")
    monkeypatch.setattr(hsne.requests, "post", post)
    (packet / "packet_key.json").unlink()  # API judging must rely only on the blind packet.
    out = tmp_path / "judges"
    hsne.run_judges(packet, config, out)
    assert len(calls) == 8
    packet_hash = hashlib.sha256((packet / "packet_blind.jsonl").read_bytes()).hexdigest()
    before = {}
    for slug in ("judge_one", "judge_two"):
        path = out / f"{slug}.jsonl"
        rows = read_jsonl(path)
        assert len(rows) == 4 and {row["status"] for row in rows} == {"ok"}
        assert {row["slot_id"] for row in rows} == {f"SLOT-{i:03d}" for i in range(1, 5)}
        assert all({axis: row["scores"][axis] for axis in AXES} == SCORES for row in rows)
        assert all(row["requested_model_id"] == slug + "-requested-v1" for row in rows)
        assert all(row["response_model_id"] == slug + "-requested-v1-resolved" for row in rows)
        assert all(row["packet_sha256"] == packet_hash for row in rows)
        assert all(len(row["prompt_sha256"]) == 64 for row in rows)
        meta_text = (out / f"{slug}_meta.json").read_text(encoding="utf-8")
        assert packet_hash in meta_text and "prompt_sha256" in meta_text
        assert slug + "-requested-v1" in meta_text and slug + "-requested-v1-resolved" in meta_text
        before[slug] = path.read_bytes()
    hsne.run_judges(packet, config, out)
    assert len(calls) == 8
    assert all((out / f"{slug}.jsonl").read_bytes() == payload for slug, payload in before.items())
    assert all(SECRET not in path.read_text(encoding="utf-8") for path in out.iterdir() if path.is_file())


def test_judge_dry_run_is_offline_without_credentials_or_output(tmp_path, packet, monkeypatch):
    config = judge_config(tmp_path)
    monkeypatch.delenv("HSNE_OFFLINE_KEY", raising=False)
    monkeypatch.setattr(hsne.requests, "post", lambda *_a, **_kw: pytest.fail("dry-run made HTTP request"))
    out = tmp_path / "dry"
    hsne.run_judges(packet, config, out, dry_run=True)
    assert not out.exists()
    assert hsne.main(["run-judges", "--packet-dir", str(packet), "--config", str(config),
                      "--out", str(out), "--dry-run"]) == 0
    assert not out.exists()


def test_retryable_http_failures_have_exponential_backoff(tmp_path, packet, monkeypatch, offline_key):
    write_jsonl(packet / "packet_blind.jsonl", read_jsonl(packet / "packet_blind.jsonl")[:1])
    config = judge_config(tmp_path, backoff_s=0.25)
    responses = iter([http_response(status=429), http_response(status=503), http_response()])
    attempts, sleeps = [], []
    def post(*args, **kwargs):
        attempts.append(kwargs["json"]["model"])
        return next(responses)
    monkeypatch.setattr(hsne.requests, "post", post)
    monkeypatch.setattr(hsne.time, "sleep", sleeps.append)
    out = tmp_path / "retry"
    hsne.run_judges(packet, config, out, judges="judge_one")
    assert len(attempts) == 3
    assert sleeps == pytest.approx([0.25, 0.5])
    assert read_jsonl(out / "judge_one.jsonl")[0]["status"] == "ok"
    assert not (out / "judge_two.jsonl").exists()


def test_error_rows_only_repeat_when_retry_errors_is_requested(tmp_path, packet, monkeypatch, offline_key):
    config = judge_config(tmp_path)
    calls = []
    def rejected(*args, **kwargs):
        calls.append(1)
        return http_response(status=401)
    monkeypatch.setattr(hsne.requests, "post", rejected)
    out = tmp_path / "errors"
    hsne.run_judges(packet, config, out, judges="judge_one")
    assert len(calls) == 4
    assert {row["status"] for row in read_jsonl(out / "judge_one.jsonl")} == {"error"}
    hsne.run_judges(packet, config, out, judges="judge_one")
    assert len(calls) == 4
    def accepted(*args, **kwargs):
        calls.append(1)
        return http_response()
    monkeypatch.setattr(hsne.requests, "post", accepted)
    hsne.run_judges(packet, config, out, judges="judge_one", retry_errors=True)
    assert len(calls) == 8
    latest = {row["slot_id"]: row for row in read_jsonl(out / "judge_one.jsonl")}
    assert len(latest) == 4 and {row["status"] for row in latest.values()} == {"ok"}
    hsne.run_judges(packet, config, out, judges="judge_one", retry_errors=True)
    assert len(calls) == 8


def test_resume_rejects_changed_packet(tmp_path, packet, monkeypatch, offline_key):
    config = judge_config(tmp_path)
    monkeypatch.setattr(hsne.requests, "post", lambda *_a, **_kw: http_response())
    out = tmp_path / "judges"
    hsne.run_judges(packet, config, out)
    rows = read_jsonl(packet / "packet_blind.jsonl")
    rows[0]["candidate_key_evidence"] += " changed"
    write_jsonl(packet / "packet_blind.jsonl", rows)
    monkeypatch.setattr(hsne.requests, "post", lambda *_a, **_kw: pytest.fail("stale resume made HTTP request"))
    with pytest.raises(ValueError):
        hsne.run_judges(packet, config, out)


def test_resume_rejects_changed_judge_settings(tmp_path, packet, monkeypatch, offline_key):
    config = judge_config(tmp_path)
    monkeypatch.setattr(hsne.requests, "post", lambda *_a, **_kw: http_response())
    out = tmp_path / "judges"
    hsne.run_judges(packet, config, out)
    settings = yaml.safe_load(config.read_text(encoding="utf-8"))
    settings["judges"]["judge_one"]["model_id"] = "changed-revision"
    config.write_text(yaml.safe_dump(settings), encoding="utf-8")
    monkeypatch.setattr(hsne.requests, "post", lambda *_a, **_kw: pytest.fail("changed settings made HTTP request"))
    with pytest.raises(ValueError):
        hsne.run_judges(packet, config, out)


def test_resume_repairs_torn_tail_without_reissuing_successful_slots(tmp_path, packet, monkeypatch, offline_key):
    config = judge_config(tmp_path)
    monkeypatch.setattr(hsne.requests, "post", lambda *_a, **_kw: http_response())
    out = tmp_path / "judges"
    hsne.run_judges(packet, config, out, judges="judge_one")
    path = out / "judge_one.jsonl"
    original = path.read_bytes()
    with path.open("ab") as stream:
        stream.write(b'{"slot_id":"SLOT-')
    monkeypatch.setattr(hsne.requests, "post", lambda *_a, **_kw: pytest.fail("completed slot requested again"))
    hsne.run_judges(packet, config, out, judges="judge_one")
    assert path.read_bytes() == original


def test_config_requires_distinct_model_families(tmp_path, packet, monkeypatch):
    config = judge_config(tmp_path)
    settings = yaml.safe_load(config.read_text(encoding="utf-8"))
    settings["judges"]["judge_two"]["family_id"] = "family_one"
    config.write_text(yaml.safe_dump(settings), encoding="utf-8")
    monkeypatch.setattr(hsne.requests, "post", lambda *_a, **_kw: pytest.fail("bad config made HTTP request"))
    with pytest.raises(ValueError):
        hsne.run_judges(packet, config, tmp_path / "bad", dry_run=True)


@pytest.mark.parametrize("left,right", [
    ([False, False, True, True], [False, True, True, True]),
    ([False, True, False, True], [True, False, True, False]),
    ([False, False, True], [False, False, True]),
    ([False, False, False], [True, True, True]),
])
def test_binary_kappa_matches_sklearn(left, right):
    result = hsne.axis_agreement(left, right, ordinal=False)
    assert result["n"] == len(left)
    assert result["exact_agreement_pct"] == pytest.approx(
        100 * sum(a == b for a, b in zip(left, right)) / len(left))
    assert result["kappa"] == pytest.approx(cohen_kappa_score(left, right, labels=[False, True]))


@pytest.mark.parametrize("left,right", [
    ([0, 1, 2, 2, 0, 1], [0, 2, 1, 2, 1, 0]),
    ([0, 0, 2, 2], [2, 2, 0, 0]),
    ([0, 0, 1, 1], [0, 1, 1, 1]),
    ([0, 2, 2, 0], [0, 0, 2, 2]),
    ([0, 1, 2], [0, 1, 2]),
])
def test_linear_weighted_kappa_matches_sklearn(left, right):
    result = hsne.axis_agreement(left, right, ordinal=True)
    assert result["n"] == len(left)
    assert result["exact_agreement_pct"] == pytest.approx(
        100 * sum(a == b for a, b in zip(left, right)) / len(left))
    assert result["within_1_agreement_pct"] == pytest.approx(
        100 * sum(abs(a - b) <= 1 for a, b in zip(left, right)) / len(left))
    assert result["kappa"] == pytest.approx(cohen_kappa_score(left, right, labels=[0, 1, 2], weights="linear"))


@pytest.mark.parametrize("values,ordinal", [([False] * 3, False), ([True] * 3, False), ([1] * 3, True)])
def test_degenerate_kappa_is_null_with_explicit_note(values, ordinal):
    result = hsne.axis_agreement(values, values, ordinal=ordinal)
    assert result["exact_agreement_pct"] == 100
    assert result["kappa"] is None
    assert result["note"]


def test_empty_agreement_has_explicit_zero_denominator():
    result = hsne.axis_agreement([], [], ordinal=True)
    assert result["n"] == 0
    assert result["kappa"] is None and result["exact_agreement_pct"] is None
    assert result["note"]


def test_cli_sample_and_export(tmp_path, sampling_runs):
    runs, _ = sampling_runs
    out, human = tmp_path / "cli_packet", tmp_path / "cli_human"
    assert hsne.main(["sample-packet", "--runs-dir", str(runs), "--split", "dev", "--out", str(out),
                      "--n-slots", "16", "--seed", "42"]) == 0
    assert hsne.main(["export-human", "--packet-dir", str(out), "--out", str(human), "--seed", "42"]) == 0
    assert len(read_jsonl(out / "packet_blind.jsonl")) == 16
    assert (human / "ANNOTATION_RUBRIC.md").exists()


def test_invalid_judge_json_is_an_error_and_not_a_fabricated_rating(
        tmp_path, packet, monkeypatch, offline_key):
    config = judge_config(tmp_path)
    invalid = dict(SCORES, evidence_grounded="true")
    monkeypatch.setattr(hsne.requests, "post", lambda *_a, **_kw: http_response(json.dumps(invalid)))
    out = tmp_path / "invalid_scores"
    hsne.run_judges(packet, config, out)
    for path in out.glob("*.jsonl"):
        rows = read_jsonl(path)
        assert len(rows) == 4
        assert all(row["status"] == "error" and not row.get("scores") for row in rows)


def test_runner_actually_processes_requests_concurrently(tmp_path, packet, monkeypatch, offline_key):
    config = judge_config(tmp_path, concurrency=2)
    barrier = threading.Barrier(2)
    thread_ids = set()
    lock = threading.Lock()
    def post(*_args, **_kwargs):
        with lock:
            thread_ids.add(threading.get_ident())
        barrier.wait(timeout=5)
        return http_response()
    monkeypatch.setattr(hsne.requests, "post", post)
    out = tmp_path / "concurrent"
    hsne.run_judges(packet, config, out, judges="judge_one")
    assert len(thread_ids) >= 2
    assert {row["status"] for row in read_jsonl(out / "judge_one.jsonl")} == {"ok"}


def test_end_to_end_agreement_consensus_and_per_model_intervals(
        tmp_path, packet, monkeypatch, offline_key):
    config = judge_config(tmp_path)
    monkeypatch.setattr(hsne.requests, "post", lambda *_a, **_kw: http_response())
    judge_dir = tmp_path / "judges"
    hsne.run_judges(packet, config, judge_dir)
    a_values = [(2, 2, 2, True, False), (0, 1, 2, False, True),
                (2, 1, 0, True, False), (1, 2, 2, False, False)]
    b_values = [(2, 2, 2, True, False), (1, 1, 2, True, True),
                (2, 2, 0, True, False), (2, 2, 2, False, True)]
    human_a = write_annotations(tmp_path / "a.csv", [
        dict(slot_id=f"SLOT-{number:03d}", **dict(zip(AXES, values)))
        for number, values in enumerate(a_values, 1)])
    human_b = write_annotations(tmp_path / "b.csv", [
        dict(slot_id=f"SLOT-{number:03d}", **dict(zip(AXES, values)))
        for number, values in enumerate(b_values, 1)])
    out = tmp_path / "report"
    report = hsne.agreement(packet, judge_dir, out, human_a=human_a, human_b=human_b)
    assert json.loads((out / "agreement_report.json").read_text(encoding="utf-8")) == report
    assert set(report["pairs"]) >= {
        "Judge1 vs Judge2", "HumanA vs HumanB", "Judge1 vs HumanConsensus", "Judge2 vs HumanConsensus"}
    for index, axis in enumerate(AXES):
        actual = report["pairs"]["HumanA vs HumanB"]["axes"][axis]
        left = [row[index] for row in a_values]
        right = [row[index] for row in b_values]
        assert actual["kappa"] == pytest.approx(cohen_kappa_score(
            left, right, labels=[0, 1, 2] if axis in ORDINAL else [False, True],
            weights="linear" if axis in ORDINAL else None))
    consensus = report["consensus"]
    assert consensus["method"] == "paired_humans" and consensus["rounding"] == "half_up"
    assert consensus["per_axis"]["logical_coherence"]["n_rounded_mean"] == 2
    assert consensus["per_axis"]["physical_soundness"]["n_rounded_mean"] == 1
    assert consensus["per_axis"]["evidence_grounded"]["n_disagreed"] == 1
    assert consensus["per_axis"]["fatal_error"]["n_consensus"] == 3
    judge_human = report["pairs"]["Judge1 vs HumanConsensus"]["axes"]
    assert judge_human["logical_coherence"]["n"] == 4
    assert judge_human["logical_coherence"]["exact_agreement_pct"] == pytest.approx(75)
    assert judge_human["physical_soundness"]["exact_agreement_pct"] == pytest.approx(75)
    assert judge_human["evidence_grounded"]["n"] == 3
    assert judge_human["evidence_grounded"]["exact_agreement_pct"] == pytest.approx(200 / 3)
    assert judge_human["fatal_error"]["n"] == 3
    assert judge_human["fatal_error"]["exact_agreement_pct"] == pytest.approx(200 / 3)
    for model in ("candidate_alpha", "candidate_beta"):
        metrics = report["per_model"][model]["Judge1"]["metrics"]
        for name, expected in {**{axis: SCORES[axis] for axis in ORDINAL}, "grounded_rate": 1,
                               "fatal_error_rate": 0, "strict_explanation_success_rate": 1}.items():
            statistic = metrics[name]
            assert statistic["mean"] == expected
            assert statistic["ci95"] == [expected, expected]
            assert statistic["n"] == 2 and statistic["n_families"] == 2
    markdown = (out / "AGREEMENT.md").read_text(encoding="utf-8")
    assert "Judge1" in markdown and "HumanA" in markdown and "candidate_alpha" in markdown
    assert "95" in markdown and "family" in markdown.lower()
    assert "NaN" not in (out / "agreement_report.json").read_text(encoding="utf-8")


def test_adjudication_overrides_humans_and_cli_writes_report(tmp_path, packet, monkeypatch, offline_key):
    config = judge_config(tmp_path)
    monkeypatch.setattr(hsne.requests, "post", lambda *_a, **_kw: http_response())
    judge_dir = tmp_path / "judges"
    hsne.run_judges(packet, config, judge_dir)
    human = write_annotations(tmp_path / "human.csv", [dict(slot_id="SLOT-001", **dict(
        logical_coherence=0, physical_soundness=0, evidence_fidelity=0,
        evidence_grounded=False, fatal_error=True))])
    adjudicated = write_annotations(tmp_path / "adjudicated.csv", [dict(slot_id="SLOT-001", **SCORES)])
    out = tmp_path / "adjudicated_report"
    assert hsne.main(["agreement", "--packet-dir", str(packet), "--judge-dir", str(judge_dir),
                      "--human-a", str(human), "--human-b", str(human),
                      "--adjudicated", str(adjudicated), "--out", str(out)]) == 0
    report = json.loads((out / "agreement_report.json").read_text(encoding="utf-8"))
    assert report["consensus"]["method"] == "adjudicated"
    for axis in AXES:
        result = report["pairs"]["Judge1 vs HumanConsensus"]["axes"][axis]
        assert result["n"] == 1 and result["exact_agreement_pct"] == 100
    assert (out / "AGREEMENT.md").exists()


def test_family_cluster_bootstrap_retains_whole_unequal_size_clusters():
    # Independent item resampling gives a substantially narrower upper bound.
    values = [("large", 0), ("large", 0), ("large", 0), ("small", 2)]
    result = hsne._cluster_metric(values, seed=20261124, replicates=2000)
    assert result["mean"] == pytest.approx(0.5)
    assert result["n"] == 4 and result["n_families"] == 2
    assert result["ci95"] == [0, 2]
    assert result == hsne._cluster_metric(values, seed=20261124, replicates=2000)


def test_agreement_without_humans_still_reports_judge_pair(tmp_path, packet, monkeypatch, offline_key):
    config = judge_config(tmp_path)
    monkeypatch.setattr(hsne.requests, "post", lambda *_a, **_kw: http_response())
    judge_dir = tmp_path / "judges"
    hsne.run_judges(packet, config, judge_dir)
    report = hsne.agreement(packet, judge_dir, tmp_path / "api_only")
    assert "Judge1 vs Judge2" in report["pairs"]
    assert "Judge1 vs HumanConsensus" not in report["pairs"]
    assert report["consensus"]["method"] == "unavailable"
