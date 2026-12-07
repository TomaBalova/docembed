def test_smoke(): assert True

from docembed.ingestion.sources import SourceSpec, load_sources, SourceConfigError

import dataclasses
import pytest

def make_spec(**overrides) -> SourceSpec:
    defaults = dict(
        name="x",
        repo="https://github.com/x/x",
        docs_paths=("docs",),
        license="MIT",
        topic="test",
    )
    defaults.update(overrides)
    return SourceSpec(**defaults)

def test_base_url_uses_repo_when_no_docs_url():
    spec = make_spec()  # docs_url не задан -> None
    assert spec.base_url == "https://github.com/x/x"

def test_base_url_prefers_docs_url():
    spec = make_spec(docs_url="https://github.com/other/docs")
    assert spec.base_url == "https://github.com/other/docs"

def test_default_include_ext_covers_mdx():
    spec = make_spec()
    assert set(spec.include_ext) == {".md", ".rst", ".mdx"}

def test_spec_is_frozen():
    spec = make_spec()
    with pytest.raises(dataclasses.FrozenInstanceError):
        spec.name = "other"

VALID_YAML = """
sources:
  - name: example
    repo: https://github.com/example/example
    docs_paths:
      - docs
    license: MIT
    topic: test
"""

@pytest.fixture
def write_config(tmp_path):
    def _write(content: str):
        path = tmp_path / "data.yaml"
        path.write_text(content, encoding="utf-8")
        return path
    return _write

def test_load_valid_config(write_config):
    path = write_config(VALID_YAML)
    sources = load_sources(path)

    assert set(sources) == {"example"}          # ключ словаря — имя источника
    spec = sources["example"]
    assert spec.docs_paths == ("docs",)          # кортеж, не список!
    assert spec.license == "MIT"


MISSING_LICENSE = """
sources:
  - name: example
    repo: https://github.com/example/example
    docs_paths: [docs]
    topic: test
"""

DUPLICATE_NAMES = VALID_YAML + """
  - name: example
    repo: https://github.com/other/other
    docs_paths: [docs]
    license: MIT
    topic: test
"""

@pytest.mark.parametrize(
    "bad_yaml",
    [
        MISSING_LICENSE,                          # нет обязательного поля
        VALID_YAML.replace("- docs\n", ""),       # docs_paths пустой
        DUPLICATE_NAMES,                          # два источника с одним именем
        "",                                       # пустой файл
    ],
)
def test_invalid_config_raises(write_config, bad_yaml):
    with pytest.raises(SourceConfigError):
        load_sources(write_config(bad_yaml))

def test_error_message_names_source_and_field(write_config):
    with pytest.raises(SourceConfigError, match="example.*license"):
        load_sources(write_config(MISSING_LICENSE))

def test_missing_file_raises(tmp_path):
    with pytest.raises(SourceConfigError, match="not found"):
        load_sources(tmp_path / "nope.yaml")

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = REPO_ROOT / "configs" / "data.yaml"

def test_real_config_has_seven_sources():
    sources = load_sources(CONFIG_PATH)
    assert set(sources) == {
        "fastapi", "langgraph", "langchain",
        "transformers", "pytorch", "scikit-learn", "pandas",
    }

def test_langchain_docs_point_to_unified_docs_repo():
    sources = load_sources(CONFIG_PATH)
    for name in ("langchain", "langgraph"):
        spec = sources[name]
        assert spec.base_url == "https://github.com/langchain-ai/docs"
        assert spec.docs_paths == (f"src/oss/{name}",)