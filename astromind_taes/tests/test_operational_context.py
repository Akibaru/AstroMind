"""Public notice vocabulary covers plausible operations without raw truth labels."""
from astromind_taes.generate import CLAIM_TEMPLATES, OPERATIONAL_CLAIM_LABELS
from astromind_taes.schemas import ARCHETYPES, EXPECTED_LABELS, LABELS


def test_public_claim_templates_are_varied_and_never_expose_enum_tokens():
    assert set(CLAIM_TEMPLATES) == set().union(*map(set, OPERATIONAL_CLAIM_LABELS.values()))
    for templates in CLAIM_TEMPLATES.values():
        assert 4 <= len(set(templates)) == len(templates) <= 6
        for text in templates:
            assert text.endswith(".")
            assert all(label not in text for label in LABELS)
            assert "operator" in text.lower() or "public operations log" in text.lower()


def test_each_archetype_has_an_operational_claim_that_matches_one_variant():
    assert set(OPERATIONAL_CLAIM_LABELS) == set(ARCHETYPES)
    for archetype, plausible in OPERATIONAL_CLAIM_LABELS.items():
        assert not {"NONCOOP_RPO", "FRAGMENTATION", "NO_MANEUVER"}.intersection(plausible)
        assert any(EXPECTED_LABELS[archetype].count(label) == 1 for label in plausible)
