"""Corpus source registry (decision 2026-12-07).

Each source is an open-source library with a permissive license and public
docs, relevant to the technical-documentation-retrieval domain.

Note (2026-12-07): LangChain/LangGraph docs moved out of their main repos
into the unified docs repo (langchain-ai/docs, Mintlify, .mdx files), so
those entries set ``docs_url`` — the base that ``docs_paths`` are relative
to. ``docs_url is None`` means docs live in ``repo`` itself.

To add a library: append a SourceSpec here and add a sanity test.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

class SourceConfigError(ValueError):
    """Raised when configs/data.yaml is missing or malformed."""

@dataclass(frozen=True)
class SourceSpec:
    name: str
    repo: str
    docs_paths: tuple[str, ...]
    license: str
    topic: str
    docs_url: str | None = None
    include_ext: tuple[str, ...] = (".md", ".rst", ".mdx")
    exclude_globs: tuple[str, ...] = (
        "**/node_modules/**",
        "**/_build/**",
        "**/static/**",
        "**/dist/**",
    )
    notes: str = ""

    @property
    def base_url(self) -> str:
        """Repository that docs_paths are relative to."""
        return self.docs_url or self.repo


DEFAULT_CONFIG_PATH = (
    Path(__file__).resolve().parents[3] / "configs" / "data.yaml"
)

def load_sources(
    path: Path | str = DEFAULT_CONFIG_PATH,
) -> dict[str, SourceSpec]:
    """Load and validate source specs from a YAML config file."""
    path = Path(path)
    if not path.exists():
        raise SourceConfigError(f"config file not found: {path}")

    text = path.read_text(encoding="utf-8")
    data = yaml.safe_load(text)
    if not isinstance(data, dict):
        raise SourceConfigError(
            f"config root must be a mapping, got {type(data).__name__}"
        )

    entries = data.get("sources")
    if not isinstance(entries, list) or not entries:
        raise SourceConfigError(
            "config must contain a non-empty 'sources' list"
        )

    sources: dict[str, SourceSpec] = {}
    for index, entry in enumerate(entries):
        spec = _validate_entry(entry, index)
        if spec.name in sources:
            raise SourceConfigError(
                f"duplicate source name: {spec.name!r} "
                f"(sources #{sources[spec.name]} and #{index})"
            )
        sources[spec.name] = spec

    return sources

def _validate_entry(entry: object, index: int) -> SourceSpec:
    """Validate one YAML entry and build a SourceSpec. Private helper."""
    if not isinstance(entry, dict):
        raise SourceConfigError(
            f"source #{index} must be a mapping, got {type(entry).__name__}"
        )

    name = entry.get("name")
    if not isinstance(name, str) or not name.strip():
        raise SourceConfigError(
            f"source #{index}: 'name' must be a non-empty string"
        )
    required_str_fields = ("repo", "license", "topic")
    for field_name in required_str_fields:
        value = entry.get(field_name)
        if not isinstance(value, str) or not value.strip():
            raise SourceConfigError(
                f"source {name!r}: '{field_name}' must be a "
                f"non-empty string"
            )
    docs_paths = entry.get("docs_paths")
    if not isinstance(docs_paths, list) or not docs_paths:
        raise SourceConfigError(
            f"source {name!r}: 'docs_paths' must be a non-empty list"
        )
    for p in docs_paths:
        if not isinstance(p, str) or not p.strip():
            raise SourceConfigError(
                f"source {name!r}: each 'docs_paths' entry must be "
                f"a non-empty string"
            )
    docs_paths = tuple(p.strip() for p in docs_paths)
    docs_url = entry.get("docs_url")
    if docs_url is not None and (
        not isinstance(docs_url, str) or not docs_url.strip()
    ):
        raise SourceConfigError(
            f"source {name!r}: 'docs_url' must be a non-empty string "
            f"or omitted"
        )
    return SourceSpec(
        name=name.strip(),
        repo=entry["repo"].strip(),
        docs_paths=docs_paths,
        license=entry["license"].strip(),
        topic=entry["topic"].strip(),
        docs_url=docs_url.strip() if docs_url else None,
        notes=entry.get("notes", "") or "",
    )


