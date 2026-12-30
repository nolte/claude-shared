"""Conformance tests for scripts/readability_lix.py.

Each test pins an Acceptance Criterion from spec/project/readability-lix/. The
load-bearing one is the canonical formula: a hand-computed fixture must yield
exactly LIX = A/B + (C * 100)/A, never the transposed textstat docstring form.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))

import readability_lix as lix  # noqa: E402


def test_canonical_formula_hand_fixture():
    # Two sentences, ten words, zero long words: LIX = 10/2 + 0 = 5.
    r = lix.compute("The cat sat on the mat. The dog ran fast.", "en", "explanation")
    assert r["words"] == 10
    assert r["sentences"] == 2
    assert r["long_words"] == 0
    assert r["lix"] == 5
    assert r["asl"] == 5.0
    assert r["lwp"] == 0.0


def test_canonical_formula_long_words():
    # Four words, all long, one sentence: LIX = 4/1 + (4*100)/4 = 104.
    r = lix.compute("Configuration management requires understanding.", "en", "explanation")
    assert (r["words"], r["sentences"], r["long_words"]) == (4, 1, 4)
    assert r["lix"] == 104
    # Guard against the transposed docstring formula A/B + A*100/C (= 4/1 + 4*100/4
    # happens to coincide here, so use an asymmetric fixture too):
    r2 = lix.compute("Configuration is short.", "en", "explanation")
    # words: Configuration(long), is, short -> A=3, C=1, B=1
    assert (r2["words"], r2["long_words"]) == (3, 1)
    # canonical: 3/1 + 1*100/3 = 36.33 -> 36 ; transposed (3/1 + 3*100/1)=303
    assert r2["lix"] == 36


def test_long_word_threshold_boundary():
    # 6 letters is NOT long; 7 letters IS long.
    r6 = lix.compute("Sixsix word here.", "en", "reference")  # 'Sixsix' = 6 letters
    assert r6["long_words"] == 0
    r7 = lix.compute("Sevenly word here.", "en", "reference")  # 'Sevenly' = 7 letters
    assert r7["long_words"] == 1


def test_numeric_token_never_long():
    r = lix.compute("Built 2026 on v1.2.0 fast.", "en", "reference")
    # 2026 and v1.2.0 count as words but neither is a long word (no short word
    # in the fixture exceeds 6 letters either).
    assert r["long_words"] == 0
    assert r["words"] == 5


def test_german_umlauts_count_as_letters():
    # 'Grüßen' = G r ü ß e n = 6 letters (not long); 'Begrüßung' = 9 letters (long).
    r = lix.compute("Begrüßung folgt.", "de", "tutorial")
    assert r["long_words"] == 1


def test_trailing_punctuation_does_not_change_classification():
    a = lix.compute("Konfiguration.", "de", "reference")
    b = lix.compute("Konfiguration", "de", "reference")
    assert a["long_words"] == b["long_words"] == 1


def test_structural_boundaries_terminate_sentences():
    # Spec §Word and sentence segmentation: a heading, list item, or table row
    # ends a sentence at its line end even without terminal punctuation, so
    # flattened structure never concatenates into one synthetic sentence.
    md = (
        "# Heading\n"
        "\n"
        "- first item without period\n"
        "- second item\n"
        "\n"
        "| left | right |\n"
        "| --- | --- |\n"
        "| cell one | cell two |\n"
    )
    r = lix.compute(md, "en", "reference")
    assert r["sentences"] == 5  # heading, two items, header row, data row


def test_emoji_shortcodes_are_stripped():
    # Spec (lektorat §Language handling): emoji/icon shortcodes render as
    # symbols, not prose, and must not count as words.
    r = lix.compute("Nice :rocket: day.", "en", "reference")
    assert r["words"] == 2


def test_code_and_links_stripped():
    md = (
        "Visit [the dashboard](https://example.com/very/long/path) now.\n\n"
        "```python\nthis_is_ignored_completely_longword = 1\n```\n\n"
        "Inline `also_ignored_longword` stays out.\n"
    )
    r = lix.compute(md, "en", "explanation")
    # Link text "the dashboard" is prose; the URL, the fenced block, and the
    # inline code must not contribute long words.
    assert r["long_words"] == 1  # only "dashboard" (9 letters)


def test_frontmatter_stripped():
    md = "---\ntitle: Supercalifragilistic\naudience: developers\n---\n\nShort text here.\n"
    r = lix.compute(md, "en", "reference")
    assert r["long_words"] == 0  # frontmatter value not counted


def test_abbreviation_and_decimal_no_false_boundary():
    r = lix.compute("We wait 3.14 seconds, e.g. now. Then we stop.", "en", "tutorial")
    assert r["sentences"] == 2


def test_meta_is_exempt():
    r = lix.compute("Configuration management overview navigation.", "en", "meta")
    assert r["exempt"] is True
    assert r["severity"] == "exempt"
    assert r["corridor"] is None


def test_german_offset_is_five():
    for key, modes in (("tutorial", "tutorial"), ("explanation", "reference"), ("blog", "blog")):
        en = lix.CORRIDORS["en"][key]
        de = lix.CORRIDORS["de"][key]
        assert de["warn"] - en["warn"] == 5
        assert de["crit"] - en["crit"] == 5


def test_de_corridors_match_lektorat_existing():
    # lektorat §D1 German LIX corridors must stay verbatim.
    assert lix.CORRIDORS["de"]["tutorial"]["warn"] == 50
    assert lix.CORRIDORS["de"]["tutorial"]["crit"] == 60
    assert lix.CORRIDORS["de"]["explanation"]["warn"] == 60
    assert lix.CORRIDORS["de"]["explanation"]["crit"] == 70


def test_severity_classification():
    # Force a high LIX (all long words, one sentence) on a tutorial page.
    high = lix.compute("Configuration management requires understanding.", "en", "tutorial")
    assert high["severity"] == "critical"  # 104 > 55
    low = lix.compute("The cat sat on the mat.", "en", "tutorial")
    assert low["severity"] == "ok"
    assert low["within_corridor"] is True


def test_dominant_lever_present():
    r = lix.compute("Configuration management requires understanding.", "en", "tutorial")
    assert r["dominant_lever"] == "LWP"  # lwp=100 dominates asl=4
    r2 = lix.compute(
        "the cat and the dog and the fox and the owl and the bee and the ant ran.",
        "en",
        "tutorial",
    )
    assert r2["dominant_lever"] == "ASL"  # long single sentence, short words


def test_pipeline_metadata_shape():
    en = lix.compute("Short text.", "en", "reference")["pipeline_metadata"]
    assert en["long_word_threshold"] == 6
    assert en["library"] == lix.LIBRARY
    assert "decompounding" not in en  # DE-only field
    de = lix.compute("Kurzer Text.", "de", "reference")["pipeline_metadata"]
    assert de["decompounding"] is False


# --- #819: input that isn't UTF-8 is named, exit 1, never a traceback ----------


def test_a_file_that_is_not_utf8_is_named_with_exit_1(tmp_path, capsys):
    path = tmp_path / "page.md"
    path.write_bytes(b"# Page\n\nCaf\xe9 prose.\n")
    rc = lix.main(["--file", str(path), "--language", "en", "--content-mode", "tutorial"])
    assert rc == 1
    assert f"readability_lix: {path} is not valid UTF-8" in capsys.readouterr().err


@pytest.mark.parametrize(
    "locale_env",
    [
        {"LC_ALL": "C.UTF-8"},
        {"LC_ALL": "C.UTF-8", "PYTHONUTF8": "1"},
        {"LC_ALL": "C"},
    ],
    ids=["c-utf8", "c-utf8-utf8-mode", "c"],
)
def test_stdin_that_is_not_utf8_is_named_with_exit_1(locale_env):
    # The C / C.UTF-8 locales and UTF-8 mode give text stdin the
    # surrogateescape handler, so a text-mode read never raises; the script
    # must decode the raw bytes strictly. PYTHONIOENCODING would mask that.
    env = {
        k: v for k, v in os.environ.items() if k not in {"PYTHONIOENCODING", "PYTHONUTF8", "LANG", "LC_ALL", "LC_CTYPE"}
    }
    env.update(locale_env)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    proc = subprocess.run(
        [
            sys.executable,
            str(SCRIPTS / "readability_lix.py"),
            "--file",
            "-",
            "--language",
            "en",
            "--content-mode",
            "tutorial",
        ],
        input=b"Caf\xe9 prose.\n",
        capture_output=True,
        check=False,
        env=env,
    )
    assert proc.returncode == 1
    assert b"readability_lix: stdin is not valid UTF-8" in proc.stderr
    assert b"Traceback" not in proc.stderr


def test_stdin_that_is_utf8_is_measured_under_the_c_locale():
    env = {
        k: v for k, v in os.environ.items() if k not in {"PYTHONIOENCODING", "PYTHONUTF8", "LANG", "LC_ALL", "LC_CTYPE"}
    }
    env.update({"LC_ALL": "C", "PYTHONDONTWRITEBYTECODE": "1"})
    proc = subprocess.run(
        [
            sys.executable,
            str(SCRIPTS / "readability_lix.py"),
            "--file",
            "-",
            "--language",
            "de",
            "--content-mode",
            "reference",
        ],
        input="Café ist gut.\n".encode(),
        capture_output=True,
        check=False,
        env=env,
    )
    assert proc.returncode == 0, proc.stderr
    assert json.loads(proc.stdout)["language"] == "de"


def test_crlf_stdin_with_frontmatter_measures_like_lf():
    # Text-mode stdin translated CRLF on Windows; the strict byte decode must
    # keep universal newlines, or the frontmatter regex misses a CRLF file.
    lf = "---\ntitle: Supercalifragilistic\naudience: developers\n---\n\nShort text here.\n"
    env = {k: v for k, v in os.environ.items() if k != "PYTHONIOENCODING"}
    env["PYTHONDONTWRITEBYTECODE"] = "1"

    def measure(payload: str) -> dict:
        proc = subprocess.run(
            [
                sys.executable,
                str(SCRIPTS / "readability_lix.py"),
                "--file",
                "-",
                "--language",
                "en",
                "--content-mode",
                "reference",
            ],
            input=payload.encode("utf-8"),
            capture_output=True,
            check=False,
            env=env,
        )
        assert proc.returncode == 0, proc.stderr
        return json.loads(proc.stdout)

    crlf = measure(lf.replace("\n", "\r\n"))
    assert crlf == measure(lf)
    assert crlf["long_words"] == 0  # frontmatter value not counted
