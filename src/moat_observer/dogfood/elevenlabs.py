from __future__ import annotations

import hashlib
from datetime import UTC, date, datetime
from typing import Any
from uuid import uuid4

from moat_observer.models import (
    Artifact,
    Company,
    CompanyType,
    Confidence,
    Depth,
    EpistemicType,
    Evidence,
    FreshnessClass,
    Lens,
    Observation,
    ResearchCoverage,
    RunMetadata,
    Source,
    SourceType,
)
from moat_observer.models.strategy import (
    Dependency,
    InternalBuild,
    Moat,
    Pressure,
    Scenario,
    Signal,
    Thesis,
    ValueChain,
    ValueChainLayer,
)
from moat_observer.pipeline import PIPELINE_STAGES, REQUIRED_DOMAINS

AS_OF = date(2026, 9, 16)


def _source(
    source_id: str,
    url: str,
    title: str,
    publisher: str,
    source_type: SourceType,
    primary: bool,
    independence_group: str,
    notes: str,
    published_at: str | None = None,
) -> Source:
    return Source(
        source_id=source_id,
        url=url,
        title=title,
        publisher=publisher,
        published_at=published_at,
        accessed_at=datetime(2026, 9, 16, 12, 0, tzinfo=UTC),
        source_type=source_type,
        primary=primary,
        independence_group=independence_group,
        content_hash=hashlib.sha256(notes.encode("utf-8")).hexdigest(),
        retrieval_method="web research capture",
        notes=notes,
    )


def _sources() -> list[Source]:
    return [
        _source(
            "src_series_d",
            "https://elevenlabs.io/blog/series-d",
            "ElevenLabs raises $500M Series D at $11B valuation",
            "ElevenLabs",
            SourceType.OFFICIAL,
            True,
            "elevenlabs-series-d-2026",
            "Company announcement: $500M Series D, $11B valuation, $781M total funding; "
            "reported more than $330M 2025 ARR and named enterprise deployments.",
            "2026-02-04T00:00:00Z",
        ),
        _source(
            "src_arr",
            "https://elevenlabs.io/blog/500m-arr-and-new-investors",
            "ElevenLabs crosses $500M ARR and welcomes new investors",
            "ElevenLabs",
            SourceType.OFFICIAL,
            True,
            "elevenlabs-arr-2026",
            "Company announcement: more than $500M ARR in the first four months of 2026, "
            "after ending 2025 at $350M ARR; attributes growth to enterprise voice agents.",
            "2026-05-05T00:00:00Z",
        ),
        _source(
            "src_models",
            "https://elevenlabs.io/docs/overview/models",
            "Models",
            "ElevenLabs Documentation",
            SourceType.TECHNICAL_DOCS,
            True,
            "elevenlabs-model-catalog",
            "Current model catalog covers expressive and low-latency TTS, speech recognition, "
            "sound effects, and music; v3 supports 70+ languages and Flash advertises ~75ms "
            "model inference excluding network and application latency.",
        ),
        _source(
            "src_pricing",
            "https://elevenlabs.io/pricing",
            "Flexible pricing for your needs",
            "ElevenLabs",
            SourceType.OFFICIAL,
            True,
            "elevenlabs-pricing-2026-09",
            "Public self-serve tiers range from free through Business, with usage credits and "
            "custom enterprise pricing; pricing is usage-based across multiple audio products.",
        ),
        _source(
            "src_agents",
            "https://elevenlabs.io/docs/eleven-agents/overview",
            "ElevenAgents",
            "ElevenLabs Documentation",
            SourceType.TECHNICAL_DOCS,
            True,
            "elevenagents-platform",
            "Agents platform combines ASR, a selectable or custom LLM, TTS, and proprietary "
            "turn-taking with workflow design, telephony/web/mobile deployment, tests, evals, "
            "analytics, versioning, and 5k+ voices.",
        ),
        _source(
            "src_custom_llm",
            "https://elevenlabs.io/docs/eleven-agents/customization/llm/custom-llm",
            "Integrate your own model",
            "ElevenLabs Documentation",
            SourceType.TECHNICAL_DOCS,
            True,
            "elevenagents-custom-llm",
            "Customers can bring an OpenAI key or connect an OpenAI-compatible custom model "
            "server, making the reasoning layer explicitly substitutable.",
        ),
        _source(
            "src_voice_payouts",
            "https://elevenlabs.io/docs/eleven-creative/voices/payouts",
            "Payouts",
            "ElevenLabs Documentation",
            SourceType.TECHNICAL_DOCS,
            True,
            "elevenlabs-voice-library-payouts",
            "Professional voice owners can opt into the Voice Library, set withdrawal notice "
            "periods, receive usage-linked payouts through Stripe, and enable live moderation.",
        ),
        _source(
            "src_marketplace",
            "https://elevenlabs.io/blog/22-million-earned-by-voice-creators-on-elevenlabs",
            "$22M earned by voice creators, doubling in 6 months",
            "ElevenLabs",
            SourceType.OFFICIAL,
            True,
            "elevenlabs-marketplace-payouts-2026",
            "Company reports cumulative creator payouts of $22M and describes a reviewed, "
            "licensed marketplace for professional voice clones.",
            "2026-06-01T00:00:00Z",
        ),
        _source(
            "src_voice_library",
            "https://elevenlabs.io/voice-cloning",
            "AI Voice Cloning",
            "ElevenLabs",
            SourceType.OFFICIAL,
            True,
            "elevenlabs-voice-library-size",
            "Company product page advertises a Voice Library with more than 10,000 voices, "
            "professional cloning, revenue sharing, and enterprise controls.",
        ),
        _source(
            "src_safety",
            "https://elevenlabs.io/safety",
            "Safety",
            "ElevenLabs",
            SourceType.OFFICIAL,
            True,
            "elevenlabs-safety",
            "Company describes a speech classifier, provenance work including C2PA, policy "
            "enforcement, and cooperation with authorities; effectiveness is not independently "
            "established by the page itself.",
        ),
        _source(
            "src_residency",
            "https://elevenlabs.io/docs/overview/administration/data-residency",
            "Data residency",
            "ElevenLabs Documentation",
            SourceType.TECHNICAL_DOCS,
            True,
            "elevenlabs-data-residency",
            "Default U.S. storage with additional enterprise residency options in the EU, India, "
            "and Singapore, plus isolated-environment discussions for enterprise customers.",
        ),
        _source(
            "src_techcrunch_arr",
            "https://techcrunch.com/2026/05/05/elevenlabs-lists-blackrock-jamie-foxx-and-eva-longoria-as-new-investors/",
            "ElevenLabs lists BlackRock, Jamie Foxx, and Eva Longoria as new investors",
            "TechCrunch",
            SourceType.NEWS,
            False,
            "elevenlabs-arr-2026",
            "Independent reporting repeats company-reported ARR milestones and the $11B February "
            "2026 valuation; this corroborates publication, not audited economics.",
            "2026-05-05T00:00:00Z",
        ),
        _source(
            "src_bloomberg",
            "https://www.bloomberg.com/news/articles/2026-02-04/ai-startup-elevenlabs-more-than-triples-valuation-to-11-billion",
            "AI Startup ElevenLabs More Than Triples Valuation to $11 Billion",
            "Bloomberg",
            SourceType.NEWS,
            False,
            "elevenlabs-series-d-2026",
            "Independent funding report confirms an $11B valuation for the February 2026 round.",
            "2026-02-04T00:00:00Z",
        ),
        _source(
            "src_benchmark",
            "https://easy-benchmarks.com/audio",
            "Audio Benchmarks",
            "Easy Benchmarks",
            SourceType.RESEARCH,
            False,
            "artificial-analysis-tts-arena-2026-05",
            "Snapshot of Artificial Analysis public preference data placed Eleven v3 third among "
            "73 models on May 4, 2026, demonstrating strong but not unique model leadership.",
            "2026-05-04T00:00:00Z",
        ),
        _source(
            "src_voice_api_landscape",
            "https://rywalker.com/research/agentic-voice-apis",
            "Agentic Voice APIs Compared",
            "Ry Walker Research",
            SourceType.RESEARCH,
            False,
            "agentic-voice-landscape-2026",
            "Practitioner comparison covers 13 agentic voice platforms and notes native speech "
            "APIs from OpenAI, Google, and AWS alongside ElevenLabs and specialist competitors.",
            "2026-02-01T00:00:00Z",
        ),
        _source(
            "src_likeness_index",
            "https://www.likenessindex.com/platforms",
            "Marketplaces indexed",
            "Likeness Index",
            SourceType.RESEARCH,
            False,
            "likeness-index-2026-09",
            "Independent index found 347 opt-in professional voice listings through the documented "
            "shared-voices API on September 15, far below the broader 10,000+ voice-library claim; "
            "the catalogs likely use different inclusion definitions.",
            "2026-09-15T00:00:00Z",
        ),
        _source(
            "src_axios_safety",
            "https://www.axios.com/2026/04/16/hassan-congress-scams-audio-deepfakes",
            "Senator presses AI voice cloning companies on stopping scammers",
            "Axios",
            SourceType.NEWS,
            False,
            "us-senate-voice-cloning-scrutiny-2026",
            "Reports U.S. Senate scrutiny of ElevenLabs and peers over scam prevention; ElevenLabs "
            "said it blocks cloning of public figures and uses automated and human review.",
            "2026-04-16T00:00:00Z",
        ),
        _source(
            "src_voice_lawsuit",
            "https://business.cch.com/ipld/VackerElevenLabsBriefOpposeMotionDismiss20250116.pdf",
            "Vacker response to motion to dismiss",
            "U.S. District Court filing via CCH",
            SourceType.FILING,
            True,
            "vacker-elevenlabs-litigation",
            "Plaintiffs allege unauthorized use of voice actors' voices and likenesses. These are "
            "contested allegations, not adjudicated facts in this observation.",
            "2025-01-16T00:00:00Z",
        ),
        _source(
            "src_pfluxtts",
            "https://arxiv.org/abs/2602.04160",
            "PFluxTTS: Hybrid Flow-Matching TTS",
            "arXiv",
            SourceType.RESEARCH,
            True,
            "pfluxtts-paper-2026",
            "Research paper reports an open system exceeding ElevenLabs on one speaker-similarity "
            "measure; this is a narrow research result, not proof of production parity.",
            "2026-02-04T00:00:00Z",
        ),
    ]


def _evidence() -> list[Evidence]:
    observed = datetime(2026, 9, 16, 12, 0, tzinfo=UTC)

    def item(
        evidence_id: str,
        statement: str,
        source_ids: list[str],
        confidence: Confidence,
        freshness: FreshnessClass,
        tags: list[str],
        epistemic_type: EpistemicType = EpistemicType.FACT,
        locator: str | None = None,
    ) -> Evidence:
        return Evidence(
            evidence_id=evidence_id,
            statement=statement,
            source_ids=source_ids,
            locator=locator,
            observed_at=observed,
            epistemic_type=epistemic_type,
            confidence=confidence,
            freshness_class=freshness,
            tags=tags,
        )

    return [
        item(
            "ev_funding",
            "ElevenLabs announced a $500M Series D at an $11B valuation, bringing disclosed total "
            "funding to $781M; Bloomberg independently reported the valuation.",
            ["src_series_d", "src_bloomberg"],
            Confidence.HIGH,
            FreshnessClass.DURABLE,
            ["funding", "valuation"],
        ),
        item(
            "ev_arr",
            "ElevenLabs reported surpassing $500M ARR in the first four months of 2026 after "
            "ending 2025 at $350M; the figures are company-provided and unaudited here.",
            ["src_arr", "src_techcrunch_arr"],
            Confidence.MEDIUM,
            FreshnessClass.SHORT,
            ["economics", "company_claim"],
        ),
        item(
            "ev_enterprise",
            "The company attributes recent growth to enterprise voice-agent deployments and names "
            "customers including Deutsche Telekom, Square, Revolut, and government users.",
            ["src_series_d", "src_arr"],
            Confidence.MEDIUM,
            FreshnessClass.SHORT,
            ["customers", "agents", "company_claim"],
        ),
        item(
            "ev_model_breadth",
            "The current product stack spans expressive and low-latency TTS, batch and real-time "
            "speech recognition, voice conversion, sound effects, and music.",
            ["src_models"],
            Confidence.HIGH,
            FreshnessClass.SHORT,
            ["technology", "products"],
        ),
        item(
            "ev_v3",
            "Eleven v3 supports 70+ languages; Flash v2.5 advertises about 75ms model inference, "
            "explicitly excluding network and application latency.",
            ["src_models"],
            Confidence.HIGH,
            FreshnessClass.SHORT,
            ["technology", "latency", "languages"],
        ),
        item(
            "ev_agents_stack",
            "ElevenAgents integrates ASR, a selectable LLM, TTS, and a proprietary turn-taking "
            "model with deployment, testing, evaluation, analytics, and workflow tooling.",
            ["src_agents"],
            Confidence.HIGH,
            FreshnessClass.SHORT,
            ["agents", "workflow", "integration"],
        ),
        item(
            "ev_custom_llm",
            "ElevenAgents accepts customer-provided OpenAI-compatible LLM endpoints, so the LLM "
            "reasoning component can be replaced without leaving the agent platform.",
            ["src_custom_llm"],
            Confidence.HIGH,
            FreshnessClass.SHORT,
            ["dependency", "substitutability", "agents"],
        ),
        item(
            "ev_voice_library",
            "ElevenLabs advertises a library of 10,000+ voices, but an independent API-based index "
            "counted 347 professional opt-in listings; the scope difference is unresolved.",
            ["src_voice_library", "src_likeness_index"],
            Confidence.MEDIUM,
            FreshnessClass.SHORT,
            ["marketplace", "voice_supply", "uncertainty"],
        ),
        item(
            "ev_payouts",
            "The company reports $22M in cumulative voice-creator payouts; its documented system "
            "ties payouts to paid usage and lets creators choose withdrawal notice periods.",
            ["src_marketplace", "src_voice_payouts"],
            Confidence.MEDIUM,
            FreshnessClass.SHORT,
            ["marketplace", "network", "company_claim"],
        ),
        item(
            "ev_pricing",
            "ElevenLabs uses tiered subscriptions and usage credits from free self-serve plans to "
            "custom enterprise arrangements.",
            ["src_pricing"],
            Confidence.HIGH,
            FreshnessClass.SHORT,
            ["pricing", "business_model"],
        ),
        item(
            "ev_residency",
            "Enterprise deployment controls include regional data-residency options and isolated "
            "environment discussions, raising the operational bar beyond a raw model API.",
            ["src_residency"],
            Confidence.HIGH,
            FreshnessClass.MEDIUM,
            ["enterprise", "compliance", "switching_cost"],
        ),
        item(
            "ev_benchmark",
            "A May 2026 snapshot of Artificial Analysis preference data placed Eleven v3 third, "
            "evidence of strong quality but not uncontested model leadership.",
            ["src_benchmark"],
            Confidence.MEDIUM,
            FreshnessClass.SHORT,
            ["competition", "benchmark", "counterevidence"],
        ),
        item(
            "ev_platform_competition",
            "The agentic-voice market includes native real-time speech APIs from OpenAI, Google, "
            "and AWS plus specialists such as Cartesia, Deepgram, Vapi, Retell, and LiveKit.",
            ["src_voice_api_landscape"],
            Confidence.MEDIUM,
            FreshnessClass.SHORT,
            ["competition", "platform_absorption", "counterevidence"],
        ),
        item(
            "ev_open_research",
            "PFluxTTS reports outperforming ElevenLabs on one speaker-similarity measure; its "
            "production reliability, licensing, and breadth were not established here.",
            ["src_pfluxtts"],
            Confidence.MEDIUM,
            FreshnessClass.SHORT,
            ["open_source", "research", "counterevidence"],
        ),
        item(
            "ev_safety_controls",
            "ElevenLabs describes detection, provenance, policy, and review safeguards, while U.S. "
            "lawmakers continue to scrutinize voice-cloning providers over scam prevention.",
            ["src_safety", "src_axios_safety"],
            Confidence.HIGH,
            FreshnessClass.VARIABLE,
            ["safety", "regulation", "risk"],
        ),
        item(
            "ev_litigation",
            "Voice-actor plaintiffs allege unauthorized use of voices and likenesses in pending "
            "litigation; this observation does not treat the allegations as proven.",
            ["src_voice_lawsuit"],
            Confidence.HIGH,
            FreshnessClass.VARIABLE,
            ["litigation", "training_data", "risk"],
        ),
        item(
            "ev_upstack_inference",
            "The combination of agent tooling, enterprise controls, and reported agent-led growth "
            "suggests value capture is migrating upward from raw synthesis toward operated workflows.",
            ["src_agents", "src_arr", "src_residency"],
            Confidence.MEDIUM,
            FreshnessClass.SHORT,
            ["inference", "value_capture"],
            EpistemicType.INFERENCE,
        ),
        item(
            "ev_switching_inference",
            "Switching costs appear low for a raw TTS endpoint but potentially higher once tests, "
            "telephony, analytics, workflows, voices, and compliance controls are embedded.",
            ["src_agents", "src_custom_llm", "src_residency"],
            Confidence.MEDIUM,
            FreshnessClass.MEDIUM,
            ["inference", "switching_cost"],
            EpistemicType.INFERENCE,
        ),
    ]


def build_observation() -> tuple[Observation, list[dict[str, Any]]]:
    now = datetime.now(UTC)
    sources = _sources()
    evidence = _evidence()
    run_id = f"run_{uuid4().hex}"
    observation = Observation(
        observation_id=f"obs_{uuid4().hex}",
        company=Company(
            canonical_name="ElevenLabs",
            slug="elevenlabs",
            official_domain="elevenlabs.io",
            company_type=CompanyType.PRIVATE,
            aliases=["Eleven Labs"],
            resolution_confidence=Confidence.HIGH,
        ),
        as_of=AS_OF,
        generated_at=now,
        run_metadata=RunMetadata(
            run_id=run_id,
            dry_run=False,
            created_at=now,
            lens=Lens.GENERAL,
            depth=Depth.DEEP,
            model_alias="manual-evidence-backed-dogfood-v1",
            research_budget=40,
            external_calls=5,
            pipeline_stages=PIPELINE_STAGES,
        ),
        research_coverage=ResearchCoverage(
            required_domains=REQUIRED_DOMAINS,
            completed_domains=REQUIRED_DOMAINS,
            gaps=[
                "No audited financial statements, gross margin, retention, concentration, or churn.",
                "No direct customer interviews or authenticated product telemetry.",
                "No controlled first-party audio benchmark was run in this observation.",
                "Cloud/compute suppliers and unit economics remain undisclosed.",
            ],
        ),
        executive_summary={
            "headline": "The moat is moving upward faster than the model advantage is widening.",
            "summary": "ElevenLabs has built a broad, high-quality audio stack and reports exceptional "
            "commercial growth. Yet standalone speech quality is increasingly contested. The more "
            "durable thesis is that value capture is relocating into enterprise voice-agent operations, "
            "distribution, deployment controls, and rights-cleared voice supply. Evidence for that "
            "relocation is promising but incomplete because retention, margin, product-mix, and "
            "marketplace-liquidity data are not public.",
            "key_findings": [
                "Company-reported ARR surpassed $500M in early 2026, but economics are unaudited here.",
                "ElevenAgents packages speech into workflow, testing, analytics, and governed deployment.",
                "Independent evidence no longer supports uncontested speech-model leadership.",
                "Licensed voice supply may differentiate the platform, but network lock-in is unproven.",
                "Raw API switching appears easier than migrating an embedded enterprise agent workflow.",
            ],
            "decision_question": "Can ElevenLabs turn model-led distribution into durable enterprise "
            "workflow retention before bundled and open alternatives compress raw speech economics?",
        },
        business_model={
            "summary": "Usage-based AI audio and agent infrastructure sold through self-serve "
            "subscriptions, APIs, creator tools, and enterprise contracts.",
            "customer_groups": [
                "developers and product teams",
                "media and creative teams",
                "enterprise customer-operations teams",
                "voice creators and rights holders",
            ],
            "revenue_mechanisms": [
                "subscription and usage credits",
                "enterprise platform contracts",
                "marketplace/licensing participation",
            ],
        },
        market={
            "structure": "Converging speech-model, voice-agent, creative-production, and licensed "
            "voice markets with hyperscaler, specialist, orchestration, and open-source substitutes.",
            "expectations": "The $11B private valuation and company-reported >$500M ARR imply high "
            "growth expectations, but private-company disclosure prevents an expectation-gap model.",
            "capability_matrix": {
                "columns": ["ElevenLabs", "Hyperscalers", "Voice specialists", "Open/self-hosted"],
                "rows": [
                    {
                        "capability": "Expressive TTS",
                        "values": ["high", "medium", "high", "medium"],
                    },
                    {
                        "capability": "Licensed voice supply",
                        "values": ["high", "low", "medium", "low"],
                    },
                    {"capability": "Agent operations", "values": ["high", "high", "high", "low"]},
                    {
                        "capability": "Cloud/procurement bundle",
                        "values": ["low", "high", "low", "low"],
                    },
                    {
                        "capability": "Self-host/data control",
                        "values": ["low", "medium", "medium", "high"],
                    },
                ],
                "caveat": "Qualitative synthesis of cited product evidence; not a controlled benchmark.",
            },
        },
        value_chain=ValueChain(
            layers=[
                ValueChainLayer(
                    id="vc_1",
                    name="Rights & data",
                    description="Training data, consent, voice identity, and licensed talent supply.",
                    company_control="medium",
                    value_capture_role="Enables differentiated and licensable voices.",
                    dependencies=["dep_voice_rights", "dep_regulation"],
                    substitutes=["customer-owned voices", "other marketplaces"],
                    pressures=["pr_regulation", "pr_open"],
                ),
                ValueChainLayer(
                    id="vc_2",
                    name="Speech models",
                    description="TTS, STT, voice conversion, and turn-taking models.",
                    company_control="high",
                    value_capture_role="Core quality, latency, and expressive capability.",
                    dependencies=["dep_compute"],
                    substitutes=["hyperscaler APIs", "specialist APIs", "open weights"],
                    pressures=["pr_platform", "pr_open", "pr_price"],
                ),
                ValueChainLayer(
                    id="vc_3",
                    name="Agent orchestration",
                    description="LLM selection, tools, workflows, knowledge, tests, and turn control.",
                    company_control="medium",
                    value_capture_role="Packages speech into an operable enterprise agent.",
                    dependencies=["dep_llm"],
                    substitutes=["Vapi", "Retell", "LiveKit", "in-house orchestration"],
                    pressures=["pr_platform"],
                ),
                ValueChainLayer(
                    id="vc_4",
                    name="Deployment & operations",
                    description="Telephony, web/mobile delivery, analytics, privacy, and residency.",
                    company_control="medium",
                    value_capture_role="Raises production reliability and organizational switching cost.",
                    dependencies=["dep_telephony", "dep_regulation"],
                    substitutes=["cloud contact-center stacks", "internal platform teams"],
                    pressures=["pr_platform"],
                ),
                ValueChainLayer(
                    id="vc_5",
                    name="Customer outcome",
                    description="Support, sales, localization, content, and accessibility outcomes.",
                    company_control="low",
                    value_capture_role="Economic benefit is realized in customer workflows.",
                    dependencies=[],
                    substitutes=["human labor", "text/chat", "other automation"],
                    pressures=["pr_customer"],
                ),
            ],
            edges=[
                ("vc_1", "vc_2"),
                ("vc_2", "vc_3"),
                ("vc_3", "vc_4"),
                ("vc_4", "vc_5"),
            ],
        ),
        moats=[
            Moat(
                moat_id="moat_models",
                name="Speech research and product breadth",
                mechanism="technology",
                description="A broad proprietary audio stack can improve quality and product iteration.",
                supporting_evidence_ids=["ev_model_breadth", "ev_v3"],
                counter_evidence_ids=["ev_benchmark", "ev_open_research"],
                affected_value_chain_layers=["vc_2"],
                trajectory="weakening",
                trajectory_reason="Strong capability remains, but third-party leadership is contested "
                "and credible substitutes are multiplying.",
                confidence=Confidence.MEDIUM,
                unknowns=["No normalized current benchmark across all production use cases."],
            ),
            Moat(
                moat_id="moat_workflow",
                name="Enterprise agent operations",
                mechanism="switching_cost",
                description="Workflows, tests, analytics, integrations, and compliance can become embedded.",
                supporting_evidence_ids=["ev_agents_stack", "ev_residency", "ev_enterprise"],
                counter_evidence_ids=["ev_custom_llm", "ev_platform_competition"],
                affected_value_chain_layers=["vc_3", "vc_4"],
                trajectory="strengthening",
                trajectory_reason="Product scope and reported growth are moving toward operated agents.",
                confidence=Confidence.MEDIUM,
                unknowns=["No observed retention, migration time, or net revenue retention."],
            ),
            Moat(
                moat_id="moat_marketplace",
                name="Licensed voice supply",
                mechanism="network",
                description="Opt-in voices, licensing, discovery, and payouts may form a two-sided asset.",
                supporting_evidence_ids=["ev_voice_library", "ev_payouts"],
                counter_evidence_ids=["ev_open_research"],
                affected_value_chain_layers=["vc_1", "vc_2"],
                trajectory="strengthening",
                trajectory_reason="Reported payouts are growing, but catalog scope and multi-homing are unclear.",
                confidence=Confidence.MEDIUM,
                unknowns=[
                    "Active paid voices, concentration, buyer liquidity, and creator multi-homing."
                ],
            ),
            Moat(
                moat_id="moat_distribution",
                name="Brand and developer distribution",
                mechanism="distribution",
                description="Category recognition, self-serve adoption, and enterprise reach reduce discovery cost.",
                supporting_evidence_ids=["ev_arr", "ev_enterprise", "ev_pricing"],
                counter_evidence_ids=["ev_platform_competition"],
                affected_value_chain_layers=["vc_2", "vc_3", "vc_4"],
                trajectory="strengthening",
                trajectory_reason="Company-reported ARR acceleration and product expansion indicate reach.",
                confidence=Confidence.MEDIUM,
                unknowns=["Independent market share and cohort retention."],
            ),
            Moat(
                moat_id="moat_compliance",
                name="Enterprise trust and deployment controls",
                mechanism="regulatory",
                description="Residency, security, safety, and governance can reduce deployment friction.",
                supporting_evidence_ids=["ev_residency", "ev_safety_controls"],
                counter_evidence_ids=["ev_litigation", "ev_safety_controls"],
                affected_value_chain_layers=["vc_1", "vc_4"],
                trajectory="unclear",
                trajectory_reason="Controls are expanding while legal and political scrutiny also rises.",
                confidence=Confidence.MEDIUM,
                unknowns=["Safeguard effectiveness and enterprise incident history."],
            ),
        ],
        pressures=[
            Pressure(
                pressure_id="pr_platform",
                name="Platform absorption",
                type="platform_absorption",
                mechanism="Cloud and foundation-model platforms bundle real-time speech with models, "
                "distribution, and enterprise procurement.",
                affected_moat_ids=["moat_models", "moat_workflow", "moat_distribution"],
                evidence_ids=["ev_platform_competition"],
                trajectory="strengthening",
                confidence=Confidence.HIGH,
            ),
            Pressure(
                pressure_id="pr_open",
                name="Open-weight capability compression",
                type="open_source",
                mechanism="Open research and weights reduce scarcity for cloning and synthesis.",
                affected_moat_ids=["moat_models", "moat_marketplace"],
                evidence_ids=["ev_open_research"],
                trajectory="strengthening",
                confidence=Confidence.MEDIUM,
            ),
            Pressure(
                pressure_id="pr_price",
                name="Model price compression",
                type="price_compression",
                mechanism="API and self-hosted substitutes make raw speech pricing easier to compare.",
                affected_moat_ids=["moat_models", "moat_distribution"],
                evidence_ids=["ev_pricing", "ev_platform_competition"],
                trajectory="strengthening",
                confidence=Confidence.MEDIUM,
            ),
            Pressure(
                pressure_id="pr_regulation",
                name="Voice rights and misuse regulation",
                type="regulation",
                mechanism="Deepfake harm, consent, data provenance, and litigation can raise cost and "
                "constrain product design.",
                affected_moat_ids=["moat_marketplace", "moat_compliance"],
                evidence_ids=["ev_safety_controls", "ev_litigation"],
                trajectory="strengthening",
                confidence=Confidence.HIGH,
            ),
            Pressure(
                pressure_id="pr_customer",
                name="Customer internalization",
                type="internalization",
                mechanism="Capable teams can assemble modular STT, LLM, TTS, and telephony components.",
                affected_moat_ids=["moat_workflow"],
                evidence_ids=["ev_custom_llm", "ev_platform_competition"],
                trajectory="strengthening",
                confidence=Confidence.MEDIUM,
            ),
        ],
        dependencies=[
            Dependency(
                dependency_id="dep_compute",
                name="Training and inference compute",
                category="infrastructure",
                provider_or_actor="Undisclosed cloud and accelerator suppliers",
                criticality="high",
                substitutability="unknown",
                evidence_ids=[],
                strategic_risk="Unit economics and supplier concentration are not publicly observable.",
            ),
            Dependency(
                dependency_id="dep_llm",
                name="Language-model reasoning",
                category="model",
                provider_or_actor="Integrated or customer-selected LLM providers",
                criticality="high",
                substitutability="high",
                evidence_ids=["ev_custom_llm"],
                strategic_risk="LLM providers can improve native audio and move into orchestration.",
            ),
            Dependency(
                dependency_id="dep_telephony",
                name="Telephony and channel delivery",
                category="distribution",
                provider_or_actor="Twilio and other channel providers",
                criticality="medium",
                substitutability="medium",
                evidence_ids=["ev_agents_stack"],
                strategic_risk="Channel economics and reliability partly sit outside ElevenLabs.",
            ),
            Dependency(
                dependency_id="dep_voice_rights",
                name="Voice creators and rights holders",
                category="supply",
                provider_or_actor="Professional voice creators, talent, and estates",
                criticality="medium",
                substitutability="medium",
                evidence_ids=["ev_payouts", "ev_litigation"],
                strategic_risk="Consent, compensation, removal, and rights disputes affect supply trust.",
            ),
            Dependency(
                dependency_id="dep_regulation",
                name="Evolving AI, privacy, and likeness rules",
                category="regulation",
                provider_or_actor="Global regulators and courts",
                criticality="high",
                substitutability="low",
                evidence_ids=["ev_safety_controls", "ev_litigation"],
                strategic_risk="Rules can alter verification, disclosure, retention, and liability costs.",
            ),
        ],
        substitutes=[
            {
                "class": "direct",
                "examples": ["Cartesia", "Deepgram", "Inworld", "Rime"],
                "mechanism": "Comparable speech or voice-agent APIs.",
            },
            {
                "class": "platform_absorption",
                "examples": ["OpenAI Realtime", "Gemini Live", "AWS Nova Sonic"],
                "mechanism": "Native speech inside broader model and cloud platforms.",
            },
            {
                "class": "orchestration",
                "examples": ["Vapi", "Retell", "LiveKit", "Pipecat"],
                "mechanism": "Vendor-neutral agent assembly and operations.",
            },
            {
                "class": "internalization",
                "examples": ["modular STT + LLM + TTS + telephony"],
                "mechanism": "Customer builds and operates the stack directly.",
            },
            {
                "class": "open_source",
                "examples": ["open-weight TTS and cloning models"],
                "mechanism": "Self-hosting exchanges vendor fees for engineering and operations.",
            },
        ],
        internal_build=[
            InternalBuild(
                capability="Production-quality text-to-speech endpoint",
                target_level="commercially_adequate",
                team_range=None,
                time_months_range=None,
                capital_notes="No defensible numeric estimate from collected evidence; costs depend "
                "heavily on whether the customer self-hosts open weights or buys another API.",
                infrastructure=["inference compute", "streaming API", "observability", "voice QA"],
                dependencies=["open or commercial speech model", "voice rights"],
                maintenance_burden="Model upgrades, pronunciation, latency, scaling, and abuse controls.",
                remaining_gap="Expressiveness, long-form consistency, multilingual quality, licensed "
                "voice supply, and enterprise support may remain below ElevenLabs.",
                assumptions=["Customer accepts commercially adequate rather than exact parity."],
                evidence_ids=["ev_benchmark", "ev_open_research", "ev_v3"],
                confidence=Confidence.MEDIUM,
            ),
            InternalBuild(
                capability="Enterprise conversational voice-agent platform",
                target_level="commercially_adequate",
                team_range=None,
                time_months_range=None,
                capital_notes="Numeric ranges withheld; scope varies from one narrow workflow to a "
                "multi-region governed platform.",
                infrastructure=[
                    "STT/TTS streaming",
                    "LLM/tool orchestration",
                    "telephony",
                    "testing and evals",
                    "analytics",
                    "security and residency",
                ],
                dependencies=["speech providers", "LLM", "telephony", "compliance operations"],
                maintenance_burden="High: full-duplex timing, incidents, model drift, integrations, QA, "
                "and regulated-data handling.",
                remaining_gap="Turn-taking quality and reliable operations across messy real calls.",
                assumptions=["Customer already has a capable platform and operations team."],
                evidence_ids=["ev_agents_stack", "ev_custom_llm", "ev_residency"],
                confidence=Confidence.MEDIUM,
            ),
        ],
        management_adaptation=[
            {
                "move": "Expand from TTS into a full audio model portfolio",
                "evidence_ids": ["ev_model_breadth"],
                "state": "demonstrated product action",
            },
            {
                "move": "Move upward into enterprise conversational-agent workflows",
                "evidence_ids": ["ev_agents_stack", "ev_enterprise", "ev_upstack_inference"],
                "state": "product action with company-reported commercial traction",
            },
            {
                "move": "Formalize licensed voice supply and creator payouts",
                "evidence_ids": ["ev_payouts"],
                "state": "operating marketplace; economics incompletely disclosed",
            },
        ],
        theses=[
            Thesis(
                thesis_id="th_upstack",
                statement="ElevenLabs is relocating value capture from standalone synthesis toward "
                "enterprise agent deployment and operations.",
                mechanism="Bundled workflow, testing, analytics, integrations, and governance create "
                "more durable customer embedding than a raw TTS endpoint.",
                supporting_evidence_ids=[
                    "ev_agents_stack",
                    "ev_arr",
                    "ev_residency",
                    "ev_upstack_inference",
                ],
                counter_evidence_ids=["ev_platform_competition", "ev_custom_llm"],
                assumptions=["Agent-led ARR reflects durable deployments rather than trials."],
                affected_moat_ids=["moat_workflow", "moat_distribution"],
                status="supported",
                confidence=Confidence.MEDIUM,
                contradiction_queries=[
                    "Which native platform and specialist agent offerings can replace ElevenAgents?",
                    "Is the orchestration layer portable through standard APIs?",
                ],
            ),
            Thesis(
                thesis_id="th_marketplace",
                statement="Licensed voice supply could become a differentiated network asset, but "
                "current evidence does not establish self-reinforcing lock-in.",
                mechanism="More rights-cleared voices attract buyers and usage-funded payouts attract supply.",
                supporting_evidence_ids=["ev_voice_library", "ev_payouts"],
                counter_evidence_ids=["ev_voice_library", "ev_open_research"],
                assumptions=[
                    "Buyers value persistent licensed identity more than synthetic substitutes."
                ],
                affected_moat_ids=["moat_marketplace"],
                status="unresolved",
                confidence=Confidence.MEDIUM,
                contradiction_queries=[
                    "Can creators multi-home or customers reproduce acceptable voices elsewhere?",
                    "How many voices and buyers are active and economically meaningful?",
                ],
            ),
            Thesis(
                thesis_id="th_model",
                statement="Speech-model quality remains an advantage but is not independently durable enough "
                "to anchor the whole moat.",
                mechanism="Preference leadership changes, substitutes proliferate, and price/performance compresses.",
                supporting_evidence_ids=["ev_model_breadth", "ev_v3"],
                counter_evidence_ids=[
                    "ev_benchmark",
                    "ev_open_research",
                    "ev_platform_competition",
                ],
                assumptions=[
                    "External preference rankings are directionally relevant to buyer choice."
                ],
                affected_moat_ids=["moat_models"],
                status="weakened",
                confidence=Confidence.MEDIUM,
                contradiction_queries=[
                    "Does ElevenLabs still lead on the production dimensions customers pay for?",
                    "Can open or bundled systems match reliability, rights, and breadth?",
                ],
            ),
            Thesis(
                thesis_id="th_switching",
                statement="Switching costs are segmented: low at the raw API layer and potentially "
                "meaningful in deployed, governed agent workflows.",
                mechanism="API substitution is simpler than migrating tests, workflows, telephony, voices, "
                "analytics, and compliance controls.",
                supporting_evidence_ids=[
                    "ev_agents_stack",
                    "ev_residency",
                    "ev_switching_inference",
                ],
                counter_evidence_ids=["ev_custom_llm", "ev_platform_competition"],
                assumptions=["Customers use the broader operating layer, not only TTS."],
                affected_moat_ids=["moat_workflow"],
                status="supported",
                confidence=Confidence.MEDIUM,
                contradiction_queries=[
                    "What evidence shows rapid migrations, multi-homing, or low implementation time?"
                ],
            ),
        ],
        contradiction_results=[
            {
                "thesis_id": "th_upstack",
                "new_research": ["src_voice_api_landscape", "src_custom_llm"],
                "result": "weakened_but_supported",
                "revision": "Agent operations are a plausible relocation, not a protected category; "
                "hyperscalers and specialists contest it, while standardized LLM boundaries ease substitution.",
            },
            {
                "thesis_id": "th_marketplace",
                "new_research": ["src_likeness_index", "src_pfluxtts"],
                "result": "unresolved",
                "revision": "Catalog definitions conflict and no buyer liquidity or multi-homing data was found.",
            },
            {
                "thesis_id": "th_model",
                "new_research": ["src_benchmark", "src_pfluxtts", "src_voice_api_landscape"],
                "result": "weakened",
                "revision": "Strong model capability persists, but uncontested quality leadership was falsified.",
            },
            {
                "thesis_id": "th_switching",
                "new_research": ["src_custom_llm", "src_voice_api_landscape"],
                "result": "segmented",
                "revision": "The thesis now explicitly separates raw API portability from workflow embedding.",
            },
        ],
        scenarios=[
            Scenario(
                scenario_id="sc_platform",
                title="Enterprise agent operating layer compounds",
                horizon="12-36 months",
                description="ElevenLabs converts speech quality and distribution into a governed agent "
                "platform whose operational tooling becomes the primary value-capture layer.",
                starting_evidence_ids=["ev_agents_stack", "ev_arr", "ev_residency"],
                mechanism="Workflow embedding and operational reliability raise switching cost.",
                assumptions=[
                    "Agent deployments reach production",
                    "Reliability improves faster than rivals",
                ],
                company_response_options=[
                    "Deepen vertical workflows",
                    "Expand evals and governance",
                ],
                implications=[
                    "Model price compression matters less",
                    "Enterprise mix and support burden rise",
                ],
                leading_indicator_ids=["sig_agent_mix", "sig_retention", "sig_reliability"],
                disconfirming_evidence=["High pilot churn", "Customers use only raw speech APIs"],
                unknowns=["Agent gross margin", "Production deployment count"],
                confidence_in_mechanism=Confidence.MEDIUM,
            ),
            Scenario(
                scenario_id="sc_bundle",
                title="Hyperscaler bundling compresses the standalone layer",
                horizon="12-36 months",
                description="Native speech-to-speech capabilities become good enough and are bundled with "
                "cloud procurement, models, and contact-center infrastructure.",
                starting_evidence_ids=["ev_platform_competition", "ev_benchmark"],
                mechanism="Distribution and bundling outweigh marginal speech-quality differences.",
                assumptions=[
                    "Native APIs reach production quality",
                    "Enterprise bundling lowers total cost",
                ],
                company_response_options=[
                    "Remain model-neutral",
                    "Specialize in premium voices and operations",
                ],
                implications=["Raw API pricing falls", "Partner/platform dependence rises"],
                leading_indicator_ids=["sig_price", "sig_benchmarks", "sig_platform_wins"],
                disconfirming_evidence=["Specialist win rates remain strong despite bundling"],
                unknowns=["Procurement-level price gaps"],
                confidence_in_mechanism=Confidence.HIGH,
            ),
            Scenario(
                scenario_id="sc_rights",
                title="Licensed identity becomes the scarce layer",
                horizon="24-48 months",
                description="Synthetic voice quality commoditizes, but rights-cleared, persistent, recognizable "
                "voices become more valuable under tighter consent and disclosure regimes.",
                starting_evidence_ids=["ev_payouts", "ev_safety_controls", "ev_litigation"],
                mechanism="Regulation and buyer risk shift value from generation to rights and provenance.",
                assumptions=["Rights enforcement tightens", "Buyers pay for trusted identity"],
                company_response_options=[
                    "Expand verified catalog",
                    "Offer rights and provenance infrastructure",
                ],
                implications=[
                    "Marketplace economics matter more",
                    "Compliance becomes product, not overhead",
                ],
                leading_indicator_ids=["sig_marketplace", "sig_regulation", "sig_incidents"],
                disconfirming_evidence=["Synthetic designed voices satisfy most demand"],
                unknowns=["Marketplace concentration and take rate"],
                confidence_in_mechanism=Confidence.MEDIUM,
            ),
        ],
        signals=[
            Signal(
                signal_id="sig_agent_mix",
                name="Agent revenue and production mix",
                why_it_matters="Tests whether the moat is truly moving into workflows.",
                what_to_watch="Disclosed agent ARR, production calls, and named scaled deployments.",
                source_targets=["company disclosures", "customer case studies"],
                related_thesis_ids=["th_upstack", "th_switching"],
                cadence_hint="quarterly",
            ),
            Signal(
                signal_id="sig_retention",
                name="Retention and migration evidence",
                why_it_matters="Directly tests switching-cost claims.",
                what_to_watch="NRR, churn, multi-homing, migration tooling, and competitor wins.",
                source_targets=[
                    "company metrics",
                    "customer engineering posts",
                    "competitor case studies",
                ],
                related_thesis_ids=["th_switching"],
                cadence_hint="quarterly",
            ),
            Signal(
                signal_id="sig_reliability",
                name="Production reliability",
                why_it_matters="Operations are the proposed durable layer.",
                what_to_watch="Status history, SLA disclosures, latency under load, and eval pass rates.",
                source_targets=["status page", "technical documentation", "customer reports"],
                related_thesis_ids=["th_upstack"],
                cadence_hint="monthly",
            ),
            Signal(
                signal_id="sig_price",
                name="Effective speech and agent pricing",
                why_it_matters="Shows whether raw-model surplus is compressing.",
                what_to_watch="Price per character/minute, committed-use discounts, and bundle pricing.",
                source_targets=["vendor pricing pages"],
                related_thesis_ids=["th_model"],
                cadence_hint="monthly",
            ),
            Signal(
                signal_id="sig_benchmarks",
                name="Independent preference and latency benchmarks",
                why_it_matters="Tests whether model advantage persists on buyer-relevant dimensions.",
                what_to_watch="Blind preference, latency, multilingual, long-form, and cloning results.",
                source_targets=["Artificial Analysis", "academic benchmarks"],
                related_thesis_ids=["th_model"],
                cadence_hint="monthly",
            ),
            Signal(
                signal_id="sig_platform_wins",
                name="Hyperscaler voice wins",
                why_it_matters="Measures platform absorption.",
                what_to_watch="Contact-center integrations and customers choosing native speech stacks.",
                source_targets=["cloud announcements", "customer architecture posts"],
                related_thesis_ids=["th_upstack", "th_model"],
                cadence_hint="event",
            ),
            Signal(
                signal_id="sig_marketplace",
                name="Marketplace liquidity",
                why_it_matters="Distinguishes catalog size from a network effect.",
                what_to_watch="Active paid voices, buyers, payout concentration, repeat licensing, and take rate.",
                source_targets=["company disclosures", "voice API", "creator reports"],
                related_thesis_ids=["th_marketplace"],
                cadence_hint="quarterly",
            ),
            Signal(
                signal_id="sig_regulation",
                name="Voice rights and disclosure rules",
                why_it_matters="Can turn compliance into advantage or cost.",
                what_to_watch="EU AI Act implementation, U.S. likeness laws, and platform disclosure rules.",
                source_targets=["regulators", "courts", "legislation"],
                related_thesis_ids=["th_marketplace"],
                cadence_hint="event",
            ),
            Signal(
                signal_id="sig_incidents",
                name="Misuse and rights incidents",
                why_it_matters="Tests trust controls and tail risk.",
                what_to_watch="Verified abuse cases, enforcement actions, lawsuits, and detection performance.",
                source_targets=["regulators", "court records", "credible reporting"],
                related_thesis_ids=["th_marketplace"],
                cadence_hint="event",
            ),
        ],
        unknowns=[
            "Audited revenue, gross margin, inference cost, and cash burn.",
            "Customer concentration, cohort retention, churn, and net revenue retention.",
            "Share of ARR attributable to ElevenAgents versus creative tools and raw APIs.",
            "Production deployment count and reliability under real enterprise traffic.",
            "Active marketplace supply, buyer liquidity, take rate, and creator multi-homing.",
            "Compute-provider concentration and contract exposure.",
            "Outcome and financial exposure of pending voice-rights litigation.",
        ],
        evidence=evidence,
        sources=sources,
        artifacts=[
            Artifact(type="html", path="report.html"),
            Artifact(type="pdf", path="report.pdf"),
            Artifact(type="one_pager", path="one-pager.pdf"),
            Artifact(type="markdown", path="executive-summary.md"),
            Artifact(type="visual", path="charts/moat-map.svg"),
            Artifact(type="visual", path="diagrams/value-chain.svg"),
            Artifact(type="visual", path="charts/competitive-capability-matrix.svg"),
            Artifact(type="visual", path="diagrams/dependency-map.svg"),
        ],
    )
    research_log = [
        {
            "event": "query",
            "worker": "company",
            "query": "ElevenLabs funding valuation ARR enterprise customers 2025 2026",
            "ts": now.isoformat(),
        },
        {
            "event": "query",
            "worker": "technology",
            "query": "ElevenLabs models agents pricing voice library documentation",
            "ts": now.isoformat(),
        },
        {
            "event": "query",
            "worker": "market",
            "query": "ElevenLabs competitors open source platform voice AI 2026",
            "ts": now.isoformat(),
        },
        {
            "event": "quality_gate",
            "status": "passed_with_gaps",
            "gaps": observation.research_coverage.gaps,
            "ts": now.isoformat(),
        },
        {
            "event": "contradiction_query",
            "worker": "contradiction",
            "query": "native voice platforms, switching, marketplace multi-homing, open TTS parity",
            "ts": now.isoformat(),
        },
    ]
    research_log.extend(
        {"event": "source", "source_id": source.source_id, "ts": now.isoformat()}
        for source in sources
    )
    research_log.extend(
        {"event": "evidence", "evidence_id": item.evidence_id, "ts": now.isoformat()}
        for item in evidence
    )
    research_log.extend(
        {
            "event": "thesis_revision",
            "thesis_id": result["thesis_id"],
            "result": result["result"],
            "ts": now.isoformat(),
        }
        for result in observation.contradiction_results
    )
    return observation, research_log
