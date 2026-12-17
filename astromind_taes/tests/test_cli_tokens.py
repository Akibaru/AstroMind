"""Verified local tokenization and CLI workflows in fresh offline interpreters."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

from astromind_taes import tokens
from astromind_taes.physics import load_config

PACKAGE = Path(__file__).resolve().parents[1]
REPOSITORY = PACKAGE.parent
DEPENDENCIES = r"D:\Workspace\AstroMind\.deps\astromind_v2"


@pytest.fixture
def cli_environment(tmp_path):
    # pytest's in-process socket patches do not extend across exec. Python loads
    # this local guard before importing the package in every subprocess, without
    # changing the required PYTHONPATH or writing a repository-root startup hook.
    guard = tmp_path / "offline_startup"
    guard.mkdir()
    (guard / "sitecustomize.py").write_text(
        "import socket\n"
        "def blocked(*args, **kwargs):\n"
        "    raise AssertionError('offline subprocess: socket networking is forbidden')\n"
        "for name in ('connect','connect_ex','sendto','sendall','send'):\n"
        "    setattr(socket.socket, name, blocked)\n"
        "for name in ('create_connection','getaddrinfo','gethostbyname','gethostbyname_ex','gethostbyaddr'):\n"
        "    setattr(socket, name, blocked)\n",
        encoding="utf-8", newline="\n")
    environment = os.environ.copy()
    environment["PYTHONPATH"] = r".;D:\Workspace\AstroMind\.deps\astromind_v2"
    environment["ASTROMIND_OFFLINE_GUARD"] = str(guard / "sitecustomize.py")
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    environment["PYTHONIOENCODING"] = "utf-8"
    return environment


def _run_cli(environment, *arguments, check=True):
    bootstrap = ("import os,runpy,sys; runpy.run_path(os.environ['ASTROMIND_OFFLINE_GUARD']); "
                 "sys.argv[0]='astromind_taes'; runpy.run_module('astromind_taes',run_name='__main__')")
    return subprocess.run([sys.executable, "-c", bootstrap, *map(str, arguments)],
                          cwd=REPOSITORY, env=environment, capture_output=True,
                          text=True, encoding="utf-8", check=check, timeout=60)


@pytest.fixture
def cli_release(tmp_path, cli_environment):
    output = tmp_path / "generated"
    result = _run_cli(cli_environment, "generate", "--split", "dev", "--n-per-archetype", "3",
                      "--seed", "20261123", "--out", output)
    records = [json.loads(line) for line in (output / "records.jsonl").read_text(encoding="utf-8").splitlines()]
    return output, records, json.loads(result.stdout)


def test_verified_local_vocabulary_and_known_token_counts(monkeypatch):
    data = (PACKAGE / "resources" / "cl100k_base.tiktoken").read_bytes()
    assert hashlib.sha256(data).hexdigest() == load_config()["rendering"]["token_vocab_sha256"]
    # Calling tiktoken's registry would risk a download. This package constructs
    # the encoding directly from its bundled, checksum-verified rank bytes.
    def forbidden_registry(*args, **kwargs):
        raise AssertionError("the downloading tiktoken registry must not be used")
    monkeypatch.setattr(tokens.tiktoken, "get_encoding", forbidden_registry)
    tokens.encoding.cache_clear()
    encoding = tokens.encoding()
    assert tokens.encoding() is encoding
    for text, expected in (("", 0), ("hello world", 2), ("Hello, world!", 4)):
        assert tokens.token_count(text) == expected
        assert tokens.token_count(text) == expected
    assert tokens.encoding().decode(tokens.encoding().encode("轨道 inclination Δv")) == "轨道 inclination Δv"


def test_corrupt_token_vocabulary_fails_closed(monkeypatch):
    original_read = Path.read_bytes
    def corrupted(path):
        value = original_read(path)
        return value + b"corrupted" if path.name == "cl100k_base.tiktoken" else value
    tokens.encoding.cache_clear()
    monkeypatch.setattr(Path, "read_bytes", corrupted)
    try:
        with pytest.raises(ValueError, match="checksum mismatch"):
            tokens.encoding()
    finally:
        tokens.encoding.cache_clear()


def test_cli_generation_manifest_and_public_private_separation(cli_release):
    output, records, summary = cli_release
    manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
    public = [json.loads(line) for line in (output / "items.jsonl").read_text(encoding="utf-8").splitlines()]
    answers = [json.loads(line) for line in (output / "answers.jsonl").read_text(encoding="utf-8").splitlines()]
    assert summary == manifest
    assert summary["items"] == len(records) == len(public) == len(answers) == 204
    assert summary["families"] == 21 and summary["variants"] == 84
    assert summary["param_omissions"] == 0
    assert summary["test_frozen"] is False
    assert summary["metadata"]["seed"] == 20261123
    private = {"truth", "ref_from_prompt", "prop_tol_mps", "dv_sigma_mps", "simulation", "attempt", "claim_consistent", "claim_type", "noise_sigmas"}
    assert all(private.isdisjoint(item) for item in public)
    assert all(private <= item.keys() for item in records)
    assert all(answer["ref_from_prompt"] == record["ref_from_prompt"] for answer, record in zip(answers, records))
    assert all("truth" in answer for answer in answers)
    assert (output / "defaults.yaml").read_bytes() == (PACKAGE / "config" / "defaults.yaml").read_bytes()
    assert (output / "human_review_prompts.md").is_file()
    assert (output / "human_review_answers.md").is_file()


def test_cli_oracle_returns_gold_from_complete_prompt(cli_release, cli_environment, tmp_path):
    _, records, _ = cli_release
    for task in ("intent", "param", "risk"):
        item = next(r for r in records if r["task"] == task)
        prompt = tmp_path / f"{task}_prompt.txt"
        prompt.write_text(item["prompt_full"], encoding="utf-8")
        answer = json.loads(_run_cli(cli_environment, "oracle", prompt).stdout)
        if task == "param":
            for key in ("maneuver_detected", "first_burn_interval", "direction"):
                assert answer[key] == item["truth"][key]
            assert abs(answer["total_dv_mps"] - item["truth"]["total_dv_mps"]) <= item["prop_tol_mps"]
        else:
            assert answer == item["truth"]


def test_cli_scorer_perfect_full_and_2000_paired_confidence_intervals(cli_release, cli_environment, tmp_path):
    output, records, _ = cli_release
    predictions = {"FULL": {item["item_id"]: item["truth"] for item in records}}
    prediction_path = tmp_path / "predictions.json"
    prediction_path.write_text(json.dumps(predictions), encoding="utf-8")
    report_path = tmp_path / "scores.json"
    _run_cli(cli_environment, "score", output, prediction_path, "--output", report_path)
    report = json.loads(report_path.read_text(encoding="utf-8"))
    assert report["conditions"]["FULL"]["accuracy"] == 1
    assert report["conditions"]["FULL"]["param_detection"]["accuracy"] == 1
    assert report["conditions"]["FULL"]["param_inversion"]["propagated"]["accuracy"] == 1
    assert report["conditions"]["FULL"]["family_exact"]["accuracy"] == 1
    assert report["bootstrap"]["replicates"] == 2000
    assert report["bootstrap"]["confidence"] == 0.95
    for condition in ("CTX_ONLY", "OBS_ONLY", "Q_ONLY"):
        delta = report["paired_differences"][f"FULL-{condition}"]["accuracy"]
        assert delta["difference"] == delta["ci_low"] == delta["ci_high"] == 1
        assert delta["replicates"] == delta["valid_replicates"] == 2000
        assert delta["n_families"] == 21


def test_cli_rejects_equal_dev_test_seeds(cli_environment, tmp_path):
    result = _run_cli(cli_environment, "generate", "--split", "test", "--n-per-archetype", "1",
                      "--dev-seed", "17", "--test-seed", "17", "--out", tmp_path / "invalid", check=False)
    assert result.returncode != 0
    assert "independent" in result.stderr
    assert not (tmp_path / "invalid" / "records.jsonl").exists()


def test_fresh_cli_interpreter_is_socket_blocked(cli_environment):
    result = subprocess.run([sys.executable, "-c", "import os,runpy; runpy.run_path(os.environ['ASTROMIND_OFFLINE_GUARD']); import socket; socket.getaddrinfo('example.invalid',80)"],
                            cwd=REPOSITORY, env=cli_environment, capture_output=True,
                            text=True, encoding="utf-8", timeout=60)
    assert result.returncode != 0
    assert "offline subprocess: socket networking is forbidden" in result.stderr


def test_configuration_retains_required_precision_and_review_assumptions():
    cfg = load_config()
    assert cfg["generation"]["dev_seed"] != cfg["generation"]["test_seed"]
    assert cfg["noise"]["snr_targets"]["high"] > cfg["noise"]["snr_targets"]["medium"] > cfg["noise"]["snr_targets"]["low"]
    assert cfg["noise"]["tier_scale"]["high"] < cfg["noise"]["tier_scale"]["medium"] < cfg["noise"]["tier_scale"]["low"]
    assert cfg["validation"]["token_budget"] == 2000
    assert cfg["noise"]["oracle_max_tol_fraction"] == 0.80
    assert cfg["validation"]["permutation_replicates"] == 1000
    assert cfg["scoring"]["bootstrap_replicates"] == 2000
    assert cfg["rendering"]["decimals"]["i_deg"] >= 5
    assert "ASSUMED, needs domain review" in (PACKAGE / "config" / "defaults.yaml").read_text(encoding="utf-8")
