from __future__ import annotations

from datetime import UTC, date, datetime
from pathlib import Path
from uuid import uuid4

from .models import (
    Artifact,
    Company,
    CompanyType,
    Confidence,
    Depth,
    Lens,
    Observation,
    ResearchCoverage,
    RunMetadata,
)
from .persistence.paths import observation_directory, slugify
from .persistence.repository import ObservationRepository

PIPELINE_STAGES = [
    "resolve_company",
    "plan_research",
    "research",
    "quality_gate",
    "analyze",
    "build_theses",
    "contradiction_research",
    "forecast",
    "compile_observation",
    "render_artifacts",
    "validate_citations",
]

REQUIRED_DOMAINS = [
    "identity",
    "business_model",
    "products",
    "customers",
    "economics",
    "market_structure",
    "competitors",
    "substitutes",
    "pricing",
    "technology",
    "value_chain",
    "moats",
    "dependencies",
    "switching_costs",
    "distribution",
    "platform_absorption",
    "internal_build",
    "management_adaptation",
    "capital_or_funding",
    "recent_developments",
    "counterevidence",
    "scenarios",
    "signals",
    "unknowns",
]


def create_dry_run(
    *,
    company_name: str,
    website: str | None,
    company_type: CompanyType | None,
    ticker: str | None,
    lens: Lens,
    depth: Depth,
    as_of: date,
    output_root: Path,
    model_alias: str | None,
    research_budget: int,
    include_pdf: bool = True,
    include_one_pager: bool = True,
) -> tuple[Observation, Path]:
    now = datetime.now(UTC)
    run_id = f"run_{uuid4().hex}"
    slug = slugify(company_name)
    company = Company(
        canonical_name=company_name.strip(),
        slug=slug,
        official_domain=website,
        company_type=company_type,
        ticker=ticker,
        resolution_confidence=Confidence.LOW,
    )
    metadata = RunMetadata(
        run_id=run_id,
        dry_run=True,
        created_at=now,
        lens=lens,
        depth=depth,
        model_alias=model_alias,
        research_budget=research_budget,
        external_calls=0,
        pipeline_stages=PIPELINE_STAGES,
    )
    artifacts = [
        Artifact(type="html", path="report.html"),
        Artifact(type="markdown", path="executive-summary.md"),
    ]
    if include_pdf:
        artifacts.append(Artifact(type="pdf", path="report.pdf"))
    if include_one_pager:
        artifacts.append(Artifact(type="one_pager", path="one-pager.pdf"))

    observation = Observation(
        observation_id=f"obs_{uuid4().hex}",
        company=company,
        as_of=as_of,
        generated_at=now,
        run_metadata=metadata,
        research_coverage=ResearchCoverage(
            required_domains=REQUIRED_DOMAINS,
            gaps=["Dry run: no research performed."],
        ),
        unknowns=["Company identity and all research claims remain unresolved in dry-run mode."],
        artifacts=artifacts,
    )
    directory = observation_directory(output_root, slug, as_of)
    repository = ObservationRepository(directory)
    repository.initialize()
    repository.write_observation(observation)
    repository.write_json("evidence.json", [])
    repository.write_json("sources.json", [])
    repository.write_json(
        "config.json",
        {
            "lens": lens,
            "depth": depth,
            "model_alias": model_alias,
            "research_budget": research_budget,
            "include_pdf": include_pdf,
            "include_one_pager": include_one_pager,
        },
    )
    repository.write_json("run-metadata.json", metadata.model_dump(mode="json"))
    repository.append_event(
        {
            "event": "dry_run_initialized",
            "run_id": run_id,
            "ts": now.isoformat(),
            "external_calls": 0,
        }
    )
    return observation, directory
