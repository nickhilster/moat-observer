from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from moat_observer.models import Confidence, EpistemicType, Evidence, FreshnessClass
from moat_observer.persistence.paths import slugify


def test_fact_requires_source() -> None:
    with pytest.raises(ValidationError, match="must cite"):
        Evidence(
            evidence_id="ev_1",
            statement="A factual claim",
            source_ids=[],
            observed_at=datetime.now(UTC),
            epistemic_type=EpistemicType.FACT,
            confidence=Confidence.HIGH,
            freshness_class=FreshnessClass.MEDIUM,
        )


def test_inference_can_exist_without_source_record() -> None:
    evidence = Evidence(
        evidence_id="ev_2",
        statement="An inference retained for inspection",
        source_ids=[],
        observed_at=datetime.now(UTC),
        epistemic_type=EpistemicType.INFERENCE,
        confidence=Confidence.LOW,
        freshness_class=FreshnessClass.VARIABLE,
    )
    assert evidence.epistemic_type is EpistemicType.INFERENCE


def test_slugify() -> None:
    assert slugify(" ElevenLabs, Inc. ") == "elevenlabs-inc"
