"""Subject notebook mappings and artifact export specifications."""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class SubjectConfig:
    """Configuration for a UPMSP Class 12 subject notebook."""

    code: str
    upmsp_code: str
    env_var: str
    default_id: str
    label: str
    title_hi: str


@dataclass(frozen=True)
class ArtifactSpec:
    """Export specification for a NotebookLM artifact type."""

    artifact_type: str
    cli_subcommand: str
    folder: str
    filename_suffix: str
    title_suffix_hi: str
    default_delivery: str
    ncert_verify_note: bool = False
    note: str = ""


SUBJECTS: dict[str, SubjectConfig] = {
    "physics": SubjectConfig(
        code="physics",
        upmsp_code="151",
        env_var="NOTEBOOKLM_ID_PHYSICS",
        default_id="upmsp-12-physics-2027",
        label="Class 12 Physics",
        title_hi="भौतिक विज्ञान",
    ),
    "chemistry": SubjectConfig(
        code="chemistry",
        upmsp_code="152",
        env_var="NOTEBOOKLM_ID_CHEMISTRY",
        default_id="upmsp-12-chemistry-2027",
        label="Class 12 Chemistry",
        title_hi="रसायन विज्ञान",
    ),
    "biology": SubjectConfig(
        code="biology",
        upmsp_code="153",
        env_var="NOTEBOOKLM_ID_BIOLOGY",
        default_id="upmsp-12-biology-2027",
        label="Class 12 Biology",
        title_hi="जीव विज्ञान",
    ),
    "maths": SubjectConfig(
        code="maths",
        upmsp_code="131",
        env_var="NOTEBOOKLM_ID_MATHS",
        default_id="upmsp-12-maths-2027",
        label="Class 12 Mathematics",
        title_hi="गणित",
    ),
    "english": SubjectConfig(
        code="english",
        upmsp_code="117",
        env_var="NOTEBOOKLM_ID_ENGLISH",
        default_id="upmsp-12-english-2027",
        label="Class 12 English",
        title_hi="अंग्रेजी",
    ),
    "hindi": SubjectConfig(
        code="hindi",
        upmsp_code="101/102",
        env_var="NOTEBOOKLM_ID_HINDI",
        default_id="upmsp-12-hindi-2027",
        label="Class 12 Hindi",
        title_hi="हिन्दी",
    ),
}

ARTIFACT_SPECS: dict[str, ArtifactSpec] = {
    "audio": ArtifactSpec(
        artifact_type="audio",
        cli_subcommand="audio",
        folder="audio",
        filename_suffix="overview.mp3",
        title_suffix_hi="ऑडियो रिवीजन",
        default_delivery="on_demand_cache",
        ncert_verify_note=True,
        note="Verify generated audio explanations against NCERT textbooks.",
    ),
    "mindmap": ArtifactSpec(
        artifact_type="mindmap",
        cli_subcommand="mind-map",
        folder="mindmaps",
        filename_suffix="mindmap.json",
        title_suffix_hi="माइंड मैप",
        default_delivery="bundled",
    ),
    "infographic": ArtifactSpec(
        artifact_type="infographic",
        cli_subcommand="infographic",
        folder="infographics",
        filename_suffix="infographic.png",
        title_suffix_hi="इन्फोग्राफिक",
        default_delivery="on_demand_cache",
    ),
    "table": ArtifactSpec(
        artifact_type="table",
        cli_subcommand="data-table",
        folder="tables",
        filename_suffix="pyq_table.csv",
        title_suffix_hi="PYQ तुलनात्मक तालिका",
        default_delivery="bundled",
    ),
    "deck": ArtifactSpec(
        artifact_type="deck",
        cli_subcommand="slide-deck",
        folder="decks",
        filename_suffix="feb2027_review.pdf",
        title_suffix_hi="फरवरी 2027 रिवीजन स्लाइड डेक",
        default_delivery="on_demand_cache",
        note="Slide deck PDF for Feb 2027 board exam review.",
    ),
}


def resolve_notebook_id(subject: SubjectConfig) -> str:
    """Return notebook ID from environment variable or clean default label."""
    env_value = os.environ.get(subject.env_var, "").strip()
    return env_value or subject.default_id
