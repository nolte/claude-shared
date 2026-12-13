"""Unit tests for plugins/nolte-media/skills/image-generate/scripts/image_generate.py.

No real network calls: every test that exercises a provider mocks
`urllib.request.urlopen`. Covers the shared layer plus the three MVP providers
(cloudflare, pollinations, gemini).
"""
from __future__ import annotations

import base64
import hashlib
import json
import re
import sys
import urllib.error
from email import policy
from email.parser import BytesParser
from io import BytesIO
from pathlib import Path
from unittest import mock

import pytest

SCRIPTS = Path(__file__).resolve().parent.parent / "plugins" / "nolte-media" / "skills" / "image-generate" / "scripts"
sys.path.insert(0, str(SCRIPTS))

import image_generate as ig  # noqa: E402

SCRIPT_PATH = SCRIPTS / "image_generate.py"
JPEG = b"\xff\xd8\xff-fake-jpeg"
CF_ACCOUNT = "0123456789abcdef0123456789abcdef"  # a well-formed 32-hex Cloudflare account ID
PNG = b"\x89PNG-fake"


# --------------------------------------------------------------------------- #
# Fakes
# --------------------------------------------------------------------------- #
class _Headers:
    def __init__(self, ct: str) -> None:
        self._ct = ct

    def get_content_type(self) -> str:
        return self._ct


class _FakeResp:
    """Stand-in for an HTTPResponse, with its ``read(amt=None)`` signature.

    Reads consume the payload like the real stream does, so a bounded reader that
    loops until EOF terminates here too; the cursor resets per ``with`` block, so a
    single fake can still answer repeated calls (``-n 2``).
    """

    def __init__(self, payload: bytes, content_type: str = "application/json") -> None:
        self._payload = payload
        self._pos = 0
        self.headers = _Headers(content_type)

    def __enter__(self):
        self._pos = 0
        return self

    def __exit__(self, *exc):
        return False

    def read(self, amt: int | None = None) -> bytes:
        end = len(self._payload) if amt is None else min(len(self._payload), self._pos + amt)
        chunk = self._payload[self._pos:end]
        self._pos = end
        return chunk


def cloudflare_json(img: bytes = JPEG) -> _FakeResp:
    body = {"result": {"image": base64.b64encode(img).decode()}, "success": True, "errors": []}
    return _FakeResp(json.dumps(body).encode(), "application/json")


def gemini_json(img: bytes = PNG, mime: str = "image/png", n: int = 1) -> _FakeResp:
    part = {"inlineData": {"mimeType": mime, "data": base64.b64encode(img).decode()}}
    cands = [{"content": {"parts": [part]}} for _ in range(n)]
    return _FakeResp(json.dumps({"candidates": cands}).encode(), "application/json")


def pollinations_bytes(img: bytes = JPEG) -> _FakeResp:
    return _FakeResp(img, "image/jpeg")


def http_error(code: int, body: str = "") -> urllib.error.HTTPError:
    fp = BytesIO(body.encode()) if body else None
    return urllib.error.HTTPError("https://x", code, "err", {}, fp)


def executable_source() -> str:
    src = SCRIPT_PATH.read_text(encoding="utf-8")
    src = re.sub(r'""".*?"""', "", src, count=1, flags=re.DOTALL)
    src = re.sub(r"(?m)^\s*#.*$", "", src)
    return src


@pytest.fixture
def state(tmp_path, monkeypatch):
    """Isolate the consent-ack directory; return the tmp working dir."""
    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path / "state"))
    return tmp_path


@pytest.fixture
def cf_env(monkeypatch):
    monkeypatch.setenv("CLOUDFLARE_API_TOKEN", "cf-token-xyz")
    monkeypatch.setenv("CLOUDFLARE_ACCOUNT_ID", CF_ACCOUNT)


@pytest.fixture
def gemini_env(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "gem-key-xyz")


def run(argv, response=None):
    with mock.patch("urllib.request.urlopen") as m:
        if response is not None:
            m.return_value = response
        code = ig.main(argv)
    return code, m


# --------------------------------------------------------------------------- #
# Shared layer
# --------------------------------------------------------------------------- #
def test_default_provider_is_cloudflare():
    assert ig.DEFAULT_PROVIDER == "cloudflare"
    assert set(ig.PROVIDERS) == {"cloudflare", "pollinations", "gemini"}


def test_no_paid_or_vertex_strings_in_executable():
    code = executable_source().lower()
    assert "imagen" not in code
    assert "aiplatform" not in code


def test_missing_out_is_usage_error():
    with pytest.raises(SystemExit) as exc:
        ig.main(["--prompt", "x"])
    assert exc.value.code == 2


def test_unknown_provider_rejected():
    with pytest.raises(SystemExit) as exc:
        ig.main(["--provider", "midjourney", "--prompt", "x", "--out", "/tmp/x.png"])
    assert exc.value.code == 2


# --------------------------------------------------------------------------- #
# Cloudflare (default provider)
# --------------------------------------------------------------------------- #
def test_cloudflare_writes_image_and_sidecar(state, cf_env):
    out = state / "hero.png"
    code, _ = run(["--prompt", "a fox", "--out", str(out)], cloudflare_json())
    assert code == 0
    assert out.read_bytes() == JPEG
    meta = json.loads((state / "hero.png.meta.json").read_text())
    assert meta["provider"] == "cloudflare"
    assert meta["model"] == "@cf/black-forest-labs/flux-1-schnell"
    assert meta["prompt"] == "a fox"
    assert set(meta) == {"provider", "model", "source", "prompt", "timestamp", "mime_type"}


def test_cloudflare_missing_creds_setup_hint(state, monkeypatch, capsys):
    monkeypatch.delenv("CLOUDFLARE_API_TOKEN", raising=False)
    monkeypatch.delenv("CLOUDFLARE_ACCOUNT_ID", raising=False)
    code, m = run(["--prompt", "x", "--out", str(state / "x.png")])
    assert code != 0
    assert m.call_count == 0  # never hit the network
    err = capsys.readouterr().err
    assert "CLOUDFLARE_API_TOKEN" in err
    assert "CLOUDFLARE_ACCOUNT_ID" in err
    assert "neurons" in err.lower()


def test_cloudflare_no_consent_notice(state, cf_env):
    # Cloudflare has a clear licence → no one-time notice, no ack file.
    run(["--prompt", "x", "--out", str(state / "x.png")], cloudflare_json())
    assert not ig.ack_path("cloudflare").exists()


def test_no_credentials_leak_into_sidecar_or_stderr(state, cf_env, capsys):
    # Credential-handling regression guard: neither the token nor the account id
    # may appear in the sidecar or the operator-facing output.
    img = state / "x.png"
    run(["--prompt", "a secret subject", "--out", str(img)], cloudflare_json())
    err = capsys.readouterr().err
    sidecar = (state / "x.png.meta.json").read_text()
    for secret in ("cf-token-xyz", "acct-123"):
        assert secret not in sidecar
        assert secret not in err


def test_cloudflare_uses_flux_optimal_steps(state, cf_env):
    # FLUX.1-schnell is optimal at 1-4 steps (spec/design/flux-image-generation/);
    # 8 is only Cloudflare's hard cap. Guard against regressing back to the cap.
    code, m = run(["--prompt", "x", "--out", str(state / "x.png")], cloudflare_json())
    assert code == 0
    sent = json.loads(m.call_args.args[0].data)
    assert sent["steps"] == 4


def test_cloudflare_n_images(state, cf_env):
    with mock.patch("urllib.request.urlopen", side_effect=[cloudflare_json(), cloudflare_json()]):
        code = ig.main(["--prompt", "p", "-n", "2", "--out", str(state / "x.png")])
    assert code == 0
    assert sorted(p.name for p in state.glob("x-*.png")) == ["x-1.png", "x-2.png"]


# --------------------------------------------------------------------------- #
# Pollinations (forced private=true, disclaimer)
# --------------------------------------------------------------------------- #
def test_pollinations_forces_private_true(state):
    # The load-bearing privacy guard: the request URL MUST carry private=true.
    code, m = run(
        ["--provider", "pollinations", "--prompt", "a tree", "--out", str(state / "t.png"),
         "--accept-data-policy"],
        pollinations_bytes(),
    )
    assert code == 0
    called_url = m.call_args.args[0].full_url
    assert "private=true" in called_url
    assert "image.pollinations.ai/prompt/" in called_url


def test_pollinations_disclaimer_mentions_feed_and_licence(state, capsys):
    run(["--provider", "pollinations", "--prompt", "x", "--out", str(state / "x.png"),
         "--accept-data-policy"], pollinations_bytes())
    err = capsys.readouterr().err
    assert "public feed" in err.lower()
    assert "licence" in err.lower() or "license" in err.lower()
    assert "myceli" in err.lower()  # operating legal entity named (GDPR)
    assert "model" in err.lower()  # output rights deferred to the model licence


def test_pollinations_writes_binary_and_needs_no_auth(state):
    out = state / "t.png"
    code, _ = run(["--provider", "pollinations", "--prompt", "x", "--out", str(out),
                   "--accept-data-policy"], pollinations_bytes())
    assert code == 0
    assert out.read_bytes() == JPEG
    assert json.loads((state / "t.png.meta.json").read_text())["provider"] == "pollinations"


def test_pollinations_sidecar_says_the_model_variant_is_undisclosed(state):
    # #592 / F37: `flux` is a Pollinations alias, so the sidecar can't name the licensed variant.
    run(["--provider", "pollinations", "--prompt", "x", "--out", str(state / "t.png"),
         "--accept-data-policy"], pollinations_bytes())
    meta = json.loads((state / "t.png.meta.json").read_text())
    assert meta["model"] == "flux" and "variant" in meta["model_variant_note"]


def test_cloudflare_sidecar_names_the_concrete_model_without_a_note(state, cf_env):
    run(["--provider", "cloudflare", "--prompt", "x", "--out", str(state / "c.png")], cloudflare_json())
    meta = json.loads((state / "c.png.meta.json").read_text())
    assert meta["model"] == "@cf/black-forest-labs/flux-1-schnell" and "model_variant_note" not in meta


def test_pollinations_rejects_non_image_response(state):
    code, _ = run(["--provider", "pollinations", "--prompt", "x", "--out", str(state / "x.png"),
                   "--accept-data-policy"], _FakeResp(b"<html>error</html>", "text/html"))
    assert code != 0


# --------------------------------------------------------------------------- #
# Gemini (billing-required, error-body surfacing from #240)
# --------------------------------------------------------------------------- #
def test_gemini_inlinedata_image(state, gemini_env):
    out = state / "g.png"
    code, _ = run(["--provider", "gemini", "--prompt", "x", "--out", str(out),
                   "--accept-data-policy"], gemini_json())
    assert code == 0
    assert out.read_bytes() == PNG
    assert json.loads((state / "g.png.meta.json").read_text())["provider"] == "gemini"


@pytest.mark.parametrize("payload", [b"[1, 2]", b"null", b'"candidates"', b"5"])
def test_gemini_non_object_json_response_exits_one_without_a_traceback(
    state, gemini_env, capsys, payload
):
    # #820: a JSON body whose top level isn't an object used to end in an
    # AttributeError traceback on the Gemini path.
    code, _ = run(["--provider", "gemini", "--prompt", "x", "--out", str(state / "g.png"),
                   "--accept-data-policy"], _FakeResp(payload, "application/json"))
    assert code == ig.EXIT_ERROR
    err = capsys.readouterr().err
    assert "error: the provider returned a malformed (non-object JSON) response" in err
    assert "Traceback" not in err
    assert not (state / "g.png").exists()


def test_schnell_non_object_json_response_is_malformed(state, cf_env, capsys):
    code, _ = run(["--prompt", "x", "--out", str(state / "s.png")],
                  _FakeResp(b"[1, 2]", "application/json"))
    assert code == ig.EXIT_ERROR
    err = capsys.readouterr().err
    assert "malformed" in err.lower() and "Traceback" not in err


def test_gemini_missing_key_setup_hint(state, monkeypatch, capsys):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    code, _ = run(["--provider", "gemini", "--prompt", "x", "--out", str(state / "x.png"),
                   "--accept-data-policy"])
    assert code != 0
    err = capsys.readouterr().err
    assert "GEMINI_API_KEY" in err
    assert "billing" in err.lower()


def test_gemini_zero_quota_reports_billing(state, gemini_env, capsys):
    body = json.dumps({"error": {"message": "Quota exceeded ... limit: 0, model: x",
                                  "status": "RESOURCE_EXHAUSTED"}})
    with mock.patch("urllib.request.urlopen", side_effect=http_error(429, body)):
        code = ig.main(["--provider", "gemini", "--prompt", "x", "--out", str(state / "x.png"),
                        "--accept-data-policy"])
    assert code == ig.EXIT_RATE_LIMIT
    err = capsys.readouterr().err
    assert "billing" in err.lower()
    assert "limit: 0" in err


def test_gemini_notice_mentions_billing(state, gemini_env, capsys):
    run(["--provider", "gemini", "--prompt", "x", "--out", str(state / "x.png"),
         "--accept-data-policy"], gemini_json())
    assert "billing" in capsys.readouterr().err.lower()


# --------------------------------------------------------------------------- #
# Consent mechanics (per-provider keyed, digest-versioned)
# --------------------------------------------------------------------------- #
def test_consent_ack_is_per_provider_keyed(state):
    assert "pollinations" in str(ig.ack_path("pollinations"))
    assert "gemini" in str(ig.ack_path("gemini"))
    assert ig.ack_path("pollinations") != ig.ack_path("gemini")


def test_consent_noninteractive_without_flag_aborts(state, monkeypatch):
    monkeypatch.setattr("sys.stdin.isatty", lambda: False)
    code, _ = run(["--provider", "pollinations", "--prompt", "x", "--out", str(state / "x.png")],
                  pollinations_bytes())
    assert code != 0
    assert not (state / "x.png").exists()


def test_consent_digest_versioned(state):
    ig.ack_path("pollinations").parent.mkdir(parents=True, exist_ok=True)
    ig.ack_path("pollinations").write_text("deadbeef\n")
    code, _ = run(["--provider", "pollinations", "--prompt", "x", "--out", str(state / "x.png"),
                   "--accept-data-policy"], pollinations_bytes())
    assert code == 0
    stored = ig.ack_path("pollinations").read_text().strip()
    assert re.fullmatch(r"[0-9a-f]{64}", stored)  # rewritten with the real digest


# --------------------------------------------------------------------------- #
# Shared output behaviour
# --------------------------------------------------------------------------- #
def test_overwrite_guard(state, cf_env):
    out = state / "x.png"
    out.write_bytes(b"orig")
    code, m = run(["--prompt", "x", "--out", str(out)])
    assert code != 0
    assert m.call_count == 0
    assert out.read_bytes() == b"orig"


def test_extension_mime_mismatch_warns_but_writes(state, cf_env, capsys):
    out = state / "x.webp"  # cloudflare returns image/jpeg
    code, _ = run(["--prompt", "x", "--out", str(out)], cloudflare_json())
    assert code == 0
    assert out.exists()
    assert "warning" in capsys.readouterr().err.lower()


def test_error_body_surfaced_generic(state, cf_env, capsys):
    body = json.dumps({"error": {"message": "Specific upstream failure", "status": "INTERNAL"}})
    with mock.patch("urllib.request.urlopen", side_effect=http_error(500, body)):
        code = ig.main(["--prompt", "x", "--out", str(state / "x.png")])
    assert code == ig.EXIT_ERROR
    assert "Specific upstream failure" in capsys.readouterr().err


# --------------------------------------------------------------------------- #
# Prompt resolution (graphic-prompt-generator pipeline glue)
# --------------------------------------------------------------------------- #
DOC = (
    "# Graphic Prompt: Fox\n\n"
    "## Prompt — Light Mode\n```\nteal fox on white\n```\n\n"
    "## Prompt — Dark Mode\n```\nteal fox on charcoal\n```\n"
)


def test_extract_variant_from_prompt_doc():
    assert ig.extract_prompt_from_doc(DOC, "dark") == "teal fox on charcoal"


def test_from_prompt_doc_end_to_end(state, cf_env):
    doc = state / "fox.md"
    doc.write_text(DOC)
    code, _ = run(["--from-prompt-doc", str(doc), "--variant", "light", "--out", str(state / "x.png")],
                  cloudflare_json())
    assert code == 0
    assert json.loads((state / "x.png.meta.json").read_text())["prompt"] == "teal fox on white"


# --------------------------------------------------------------------------- #
# Gemini request shape (#581 migration). A billed call can't run in CI, so the
# request itself is the thing to pin: these fail against the retired 2.5 pin,
# against a `-preview` pin, and against a plain call that carries a
# generationConfig the documented minimal v1 call doesn't send.
# --------------------------------------------------------------------------- #
def _sent_request(m):
    req = m.call_args[0][0]
    return req.full_url, json.loads(req.data)


def test_gemini_request_targets_stable_v1_endpoint(state, gemini_env):
    code, m = run(["--provider", "gemini", "--prompt", "x", "--out", str(state / "g.png"),
                   "--accept-data-policy"], gemini_json())
    assert code == 0
    url, _ = _sent_request(m)
    assert url == "https://generativelanguage.googleapis.com/v1/models/gemini-3.1-flash-image:generateContent"
    assert "preview" not in url
    assert "v1beta" not in url


def test_gemini_plain_call_sends_contents_only(state, gemini_env):
    code, m = run(["--provider", "gemini", "--prompt", "a teal fox", "--out", str(state / "g.png"),
                   "--accept-data-policy"], gemini_json())
    assert code == 0
    _, body = _sent_request(m)
    assert body == {"contents": [{"parts": [{"text": "a teal fox"}]}]}
    assert "generationConfig" not in body


def test_gemini_seed_adds_only_the_requested_config(state, gemini_env):
    code, m = run(["--provider", "gemini", "--prompt", "x", "--out", str(state / "g.png"),
                   "--seed", "7", "--accept-data-policy"], gemini_json())
    assert code == 0
    _, body = _sent_request(m)
    assert body["generationConfig"] == {"seed": 7}


# --------------------------------------------------------------------------- #
# Documented flags must exist. Class guard for the `--n` slip in the #596 specs.
# A flag counts as documented when it sits where an operator would copy it from:
#   - anywhere in the repo, a fenced command that invokes the script, with
#     backslash continuations joined so a flag on a later line is still seen,
#     or an inline code span that names the script;
#   - in the tool's own docs, any inline span that starts with a flag, such as
#     `-n <N>`.
# Inline spans for other programs (`claude --plugin-dir .`) are not checked.
# The defined set comes from build_parser(), so aliases count.
# --------------------------------------------------------------------------- #
import subprocess

REPO = Path(__file__).resolve().parent.parent
TOOL_DOC_GLOBS = (
    "plugins/nolte-media/skills/image-generate/**/*.md",
    "plugins/nolte-media/skills/gemini-image-handoff/**/*.md",
    "spec/tools/image-generation/*.md",
    "spec/design/gemini-image-generation/*.md",
    "docs/*/guides/image-generation.md",
)
_FLAG = re.compile(r"(?<![\w/.=-])(--[a-z][a-z0-9-]*|-[a-zA-Z])(?![\w-])")
_INLINE = re.compile(r"`([^`\n]+)`")
_INVOKES = re.compile(r"image_generate\.py|image:generate")


def _option_strings(parser) -> set[str]:
    # Every name each action answers to, aliases included.
    return {name for action in parser._actions for name in action.option_strings}


def _tool_docs() -> set[str]:
    return {p.relative_to(REPO).as_posix() for g in TOOL_DOC_GLOBS for p in REPO.glob(g)}


def _checked_contexts(rel_path, text, tool_docs):
    in_fence, command, start = False, "", 0
    for lineno, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("```"):
            if in_fence and command and _INVOKES.search(command):
                yield start, command
            in_fence, command = not in_fence, ""
            continue
        if in_fence:
            if not command:
                start = lineno
            stripped = line.rstrip()
            if stripped.endswith("\\"):
                command += stripped[:-1] + " "
                continue
            command += stripped
            if _INVOKES.search(command):
                yield start, command
            command = ""
            continue
        for span in _INLINE.findall(line):
            if _INVOKES.search(span) or (rel_path in tool_docs and span.lstrip().startswith("-")):
                yield lineno, span


def _unknown_flags(rel_path, text, defined, tool_docs):
    return [
        f"{rel_path}:{lineno}: {token}"
        for lineno, context in _checked_contexts(rel_path, text, tool_docs)
        for token in _FLAG.findall(context)
        if token not in defined
    ]


def test_documented_flags_exist_in_parser():
    tracked = subprocess.run(
        ["git", "ls-files", "*.md"], cwd=REPO, capture_output=True, text=True, check=True
    ).stdout.split()
    docs = [p for p in tracked if not p.startswith(".audits/")]
    assert docs, "git ls-files found no Markdown, so the guard would check nothing"
    orphaned = [g for g in TOOL_DOC_GLOBS if not any(REPO.glob(g))]
    assert not orphaned, f"tool-doc globs that match nothing, so their files would go unchecked: {orphaned}"
    tool_docs = _tool_docs()
    defined = _option_strings(ig.build_parser())
    unknown = [
        u for p in docs for u in _unknown_flags(p, (REPO / p).read_text(encoding="utf-8"), defined, tool_docs)
    ]
    assert not unknown, "documented flags the parser does not define:\n" + "\n".join(unknown)


_DEFINED = {"-h", "--help", "-n", "--prompt", "--out", "--provider"}
_TOOL_DOC = "spec/tools/image-generation/en.md"


def test_flag_guard_flags_a_bare_single_letter_long_flag():
    # The first draft required two characters after `--` and missed `--n` itself.
    assert _unknown_flags(_TOOL_DOC, "pass `--n` for more", _DEFINED, {_TOOL_DOC}) == [f"{_TOOL_DOC}:1: --n"]


def test_flag_guard_reads_flags_on_continuation_lines():
    text = "```bash\npython3 scripts/image_generate.py \\\n    --prompt x \\\n    --n 3\n```\n"
    assert _unknown_flags("README.md", text, _DEFINED, set()) == ["README.md:2: --n"]


def test_flag_guard_checks_an_inline_flag_with_its_argument():
    assert _unknown_flags(_TOOL_DOC, "use `-n <N>` here", _DEFINED, {_TOOL_DOC}) == []
    assert _unknown_flags(_TOOL_DOC, "use `--n <N>` here", _DEFINED, {_TOOL_DOC}) == [f"{_TOOL_DOC}:1: --n"]


def test_flag_guard_ignores_other_programs():
    assert _unknown_flags(_TOOL_DOC, "run `claude --plugin-dir .` first", _DEFINED, {_TOOL_DOC}) == []
    assert _unknown_flags("CLAUDE.md", "`--resume` resumes a session", _DEFINED, set()) == []


def test_flag_guard_counts_aliases():
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("-o", "--out")
    assert {"-o", "--out"} <= _option_strings(parser)


# --------------------------------------------------------------------------- #
# Cloudflare model selection (#638): FLUX.2 [klein] 4B via --model. The klein-4b
# endpoint takes multipart/form-data only and fixes steps server-side, so the
# request shape is the thing to pin; the schnell path must stay byte-identical.
# --------------------------------------------------------------------------- #
KLEIN = ["--model", "flux-2-klein-4b"]
KLEIN_ID = "@cf/black-forest-labs/flux-2-klein-4b"


def _multipart(m, call: int = 0):
    """Return (url, content_type, {part_name: {"headers": str, "body": bytes}}).

    Asserts RFC 2046 framing byte for byte on the way through — a dropped CRLF, a
    missing blank line after a header block, or a missing closing delimiter fails
    here rather than silently producing a body Cloudflare would reject.
    """
    req = m.call_args_list[call].args[0]
    ctype = req.get_header("Content-type")
    boundary = ctype.split("boundary=", 1)[1]
    body, marker = req.data, b"--" + boundary.encode()

    assert body.startswith(marker + b"\r\n"), "body must open with the first delimiter"
    assert body.endswith(marker + b"--\r\n"), "body must end with the closing delimiter"
    idx = body.find(marker, 1)
    while idx != -1:
        assert body[idx - 2:idx] == b"\r\n", f"delimiter at offset {idx} not preceded by CRLF"
        idx = body.find(marker, idx + len(marker))

    parts = {}
    for chunk in body.split(marker):
        if not chunk.strip(b"-\r\n"):
            continue
        head, sep, raw = chunk.lstrip(b"\r\n").partition(b"\r\n\r\n")
        assert sep == b"\r\n\r\n", f"header block not terminated by a blank line: {head!r}"
        assert raw.endswith(b"\r\n"), "part payload must be followed by CRLF"
        name = re.search(r'name="([^"]+)"', head.decode()).group(1)
        parts[name] = {"headers": head.decode(), "body": raw[:-2]}

    # Cross-check with a real MIME parser: escaping and framing must survive it.
    parsed = BytesParser(policy=policy.default).parsebytes(
        b"Content-Type: " + ctype.encode() + b"\r\n\r\n" + body
    )
    assert parsed.is_multipart(), "a real MIME parser must see a multipart body"
    seen = {}
    for part in parsed.iter_parts():
        name = part.get_param("name", header="content-disposition")
        seen[name] = {"filename": part.get_filename(), "body": part.get_payload(decode=True)}
    assert set(seen) == set(parts), f"parser saw {sorted(seen)}, splitter saw {sorted(parts)}"
    for name, got in seen.items():
        assert got["body"] == parts[name]["body"], f"payload mismatch for part {name!r}"
        if got["filename"] is not None:
            parts[name]["filename"] = got["filename"]
    return req.full_url, ctype, parts


def test_cloudflare_klein_sends_multipart_with_size_and_no_steps(state, cf_env):
    out = state / "k.png"
    code, m = run(["--prompt", "a fox", "--out", str(out), "--width", "1280", "--height", "720"] + KLEIN,
                  cloudflare_json(PNG))
    assert code == 0
    url, ctype, parts = _multipart(m)
    assert ctype.startswith("multipart/form-data; boundary=")
    assert url.endswith("/ai/run/" + KLEIN_ID)
    assert parts["prompt"]["body"] == b"a fox"
    assert parts["width"]["body"] == b"1280"
    assert parts["height"]["body"] == b"720"
    assert "steps" not in parts  # the endpoint fixes steps at 4; sending it is rejected
    assert b'name="steps"' not in m.call_args.args[0].data
    assert json.loads((state / "k.png.meta.json").read_text())["model"] == KLEIN_ID


def test_cloudflare_klein_accepts_base64_json_response(state, cf_env):
    out = state / "k.png"
    code, _ = run(["--prompt", "x", "--out", str(out)] + KLEIN, cloudflare_json(PNG))
    assert code == 0
    assert out.read_bytes() == PNG
    assert json.loads((state / "k.png.meta.json").read_text())["mime_type"] == "image/png"


def test_cloudflare_klein_accepts_raw_image_bytes_response(state, cf_env):
    out = state / "k.png"
    code, _ = run(["--prompt", "x", "--out", str(out)] + KLEIN, _FakeResp(PNG, "image/png"))
    assert code == 0
    assert out.read_bytes() == PNG
    assert json.loads((state / "k.png.meta.json").read_text())["mime_type"] == "image/png"


def test_cloudflare_without_model_keeps_the_schnell_json_body(state, cf_env):
    code, m = run(["--prompt", "a fox", "--out", str(state / "s.png")], cloudflare_json())
    assert code == 0
    req = m.call_args.args[0]
    assert req.get_header("Content-type") == "application/json"
    assert json.loads(req.data) == {"prompt": "a fox", "steps": 4}
    assert json.loads((state / "s.png.meta.json").read_text())["model"] == "@cf/black-forest-labs/flux-1-schnell"


def test_unknown_model_is_a_usage_error(state):
    with pytest.raises(SystemExit) as exc:
        ig.main(["--model", "nonsense", "--prompt", "x", "--out", str(state / "x.png")])
    assert exc.value.code == 2


def test_model_on_a_non_cloudflare_provider_is_a_usage_error(state, capsys):
    code, m = run(["--provider", "pollinations", "--prompt", "x", "--out", str(state / "x.png"),
                   "--accept-data-policy"] + KLEIN)
    assert code == ig.EXIT_USAGE
    assert m.call_count == 0
    assert "--model" in capsys.readouterr().err


def test_schnell_warns_that_it_ignores_width_and_height(state, cf_env, capsys):
    code, m = run(["--prompt", "x", "--out", str(state / "s.png"), "--width", "512"], cloudflare_json())
    assert code == 0
    err = capsys.readouterr().err.lower()
    assert "width" in err and "height" in err and "ignore" in err
    assert "width" not in json.loads(m.call_args.args[0].data)


def test_cloudflare_klein_increments_the_seed_per_image(state, cf_env):
    code, m = run(["--prompt", "x", "-n", "2", "--seed", "7", "--out", str(state / "k.png")] + KLEIN,
                  cloudflare_json(PNG))
    assert code == 0
    assert m.call_count == 2
    assert [_multipart(m, i)[2]["seed"]["body"] for i in (0, 1)] == [b"7", b"8"]


def _ref_files(state):
    (state / "a.png").write_bytes(PNG)
    (state / "b.jpg").write_bytes(JPEG)
    return str(state / "a.png"), str(state / "b.jpg")


def test_cloudflare_klein_uploads_reference_images_and_records_their_digests(state, cf_env):
    a, b = _ref_files(state)
    code, m = run(["--prompt", "x", "--out", str(state / "k.png"),
                   "--ref-image", a, "--ref-image", b] + KLEIN, cloudflare_json(PNG))
    assert code == 0
    _, _, parts = _multipart(m)
    assert parts["input_image_0"]["body"] == PNG
    assert 'filename="a.png"' in parts["input_image_0"]["headers"]
    assert "Content-Type: image/png" in parts["input_image_0"]["headers"]
    assert parts["input_image_1"]["body"] == JPEG
    assert 'filename="b.jpg"' in parts["input_image_1"]["headers"]
    assert "Content-Type: image/jpeg" in parts["input_image_1"]["headers"]
    refs = json.loads((state / "k.png.meta.json").read_text())["reference_images"]
    assert refs == [
        {"name": "a.png", "sha256": hashlib.sha256(PNG).hexdigest()},
        {"name": "b.jpg", "sha256": hashlib.sha256(JPEG).hexdigest()},
    ]
    assert not any("/" in r["name"] for r in refs)  # basenames only, never a path


def test_ref_image_on_schnell_is_a_usage_error(state, cf_env, capsys):
    a, _ = _ref_files(state)
    code, m = run(["--prompt", "x", "--out", str(state / "x.png"), "--ref-image", a])
    assert code == ig.EXIT_USAGE
    assert m.call_count == 0
    assert "flux-2-klein-4b" in capsys.readouterr().err


def test_ref_image_on_another_provider_is_a_usage_error(state):
    a, _ = _ref_files(state)
    code, m = run(["--provider", "pollinations", "--prompt", "x", "--out", str(state / "x.png"),
                   "--accept-data-policy", "--ref-image", a])
    assert code == ig.EXIT_USAGE
    assert m.call_count == 0


def test_more_than_four_ref_images_is_a_usage_error(state, cf_env):
    a, _ = _ref_files(state)
    argv = ["--prompt", "x", "--out", str(state / "x.png")] + KLEIN
    for _ in range(5):
        argv += ["--ref-image", a]
    code, m = run(argv)
    assert code == ig.EXIT_USAGE
    assert m.call_count == 0


def test_unreadable_ref_image_is_a_runtime_error_before_the_call(state, cf_env):
    code, m = run(["--prompt", "x", "--out", str(state / "x.png"),
                   "--ref-image", str(state / "missing.png")] + KLEIN)
    assert code == ig.EXIT_ERROR
    assert m.call_count == 0


def test_no_credentials_leak_into_a_klein_multipart_body(state, cf_env, capsys):
    a, _ = _ref_files(state)
    code, m = run(["--prompt", "a secret subject", "--out", str(state / "k.png"),
                   "--ref-image", a] + KLEIN, cloudflare_json(PNG))
    assert code == 0
    body = m.call_args.args[0].data
    err = capsys.readouterr().err
    sidecar = (state / "k.png.meta.json").read_text()
    for secret in (b"cf-token-xyz", b"acct-123"):
        assert secret not in body  # the token travels in the Authorization header only
        assert secret.decode() not in sidecar
        assert secret.decode() not in err


# --------------------------------------------------------------------------- #
# Reference-image filename handling (SCR-001/SEC-001): a basename is attacker-
# influenced input that lands in a Content-Disposition header, so it must be
# escaped there while the sidecar keeps the untouched original.
# --------------------------------------------------------------------------- #
def _hostile_ref_image(state):
    """Create a ref image whose basename carries a quote (and CR/LF where allowed)."""
    for name in ('a"b\r\nc.png', 'a"b.png'):
        path = state / name
        try:
            path.write_bytes(PNG)
        except OSError:  # filesystem refuses CR/LF in names -> fall back to the quote
            continue
        return path
    raise AssertionError("could not create a reference image with a quote in its name")


def test_ref_image_filename_is_escaped_in_the_part_header(state, cf_env):
    ref = _hostile_ref_image(state)
    code, m = run(["--prompt", "x", "--out", str(state / "k.png"), "--ref-image", str(ref)] + KLEIN,
                  cloudflare_json(PNG))
    assert code == 0
    _, _, parts = _multipart(m)
    head = parts["input_image_0"]["headers"]
    assert '\\"' in head, f"the quote in the filename was not escaped: {head!r}"
    assert '"; filename="' in head  # name= parameter still terminates correctly
    for line in head.split("\r\n"):
        assert "\r" not in line and "\n" not in line
    assert head.count("Content-Disposition:") == 1  # no injected extra header
    # A real MIME parser recovers the sanitized name, not a truncated one.
    assert parts["input_image_0"]["filename"] == ref.name.replace("\r", "").replace("\n", "")
    assert parts["input_image_0"]["body"] == PNG
    refs = json.loads((state / "k.png.meta.json").read_text())["reference_images"]
    assert refs[0]["name"] == ref.name  # the sidecar keeps the original basename


def test_encode_multipart_sanitizes_crlf_in_filename_and_content_type():
    body, _ = ig._encode_multipart({}, [("f", "a\r\nX-Evil: 1\rb.png", "image/png\r\nX-Evil: 2", b"d")])
    head = body.split(b"\r\n\r\n", 1)[0].decode()
    lines = head.split("\r\n")
    assert len(lines) == 3 and lines[0].startswith("--")  # delimiter + exactly two headers
    assert lines[1].startswith('Content-Disposition: form-data; name="f"; filename="')
    assert lines[2] == "Content-Type: image/pngX-Evil: 2"  # CRLF stripped, no third header
    assert "X-Evil: 1" in lines[1]  # kept, but inside the quoted filename


def test_encode_multipart_falls_back_when_the_filename_sanitizes_to_nothing():
    body, _ = ig._encode_multipart({}, [("f", "\r\n", "image/png", b"d")])
    assert b'filename="image"' in body


# --------------------------------------------------------------------------- #
# Klein base64 responses carry no content type, so the sidecar MIME comes from
# magic bytes (SCR-003).
# --------------------------------------------------------------------------- #
WEBP = b"RIFF\x20\x00\x00\x00WEBPVP8 rest"
UNKNOWN = b"\x00\x01\x02not-an-image"


@pytest.mark.parametrize(
    "payload, expected",
    [(JPEG, "image/jpeg"), (WEBP, "image/webp"), (UNKNOWN, "image/png")],
    ids=["jpeg-magic", "webp-magic", "unknown-falls-back-to-png"],
)
def test_cloudflare_klein_sidecar_mime_comes_from_the_magic_bytes(state, cf_env, payload, expected):
    out = state / "k.png"
    code, _ = run(["--prompt", "x", "--out", str(out)] + KLEIN, cloudflare_json(payload))
    assert code == 0
    assert out.read_bytes() == payload
    assert json.loads((state / "k.png.meta.json").read_text())["mime_type"] == expected


# --------------------------------------------------------------------------- #
# Klein error paths (SCR-004/SEC-005): every malformed response shape exits 1
# with a readable message — never an AttributeError traceback.
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize(
    "response, expected_fragment",
    [
        (_FakeResp(b"", "image/png"), "no image data"),
        (_FakeResp(b"[1, 2]", "application/json"), "no image data"),
        (_FakeResp(b"<html>gateway</html>", "application/json"), "malformed"),
        (_FakeResp(json.dumps({"result": {"image": "!!!not base64!!!"}}).encode(),
                   "application/json"), "undecodable"),
        (_FakeResp(json.dumps({"result": [1, 2]}).encode(), "application/json"), "no image data"),
    ],
    ids=["empty-image-body", "json-not-an-object", "non-json-json-type",
         "undecodable-base64", "result-not-an-object"],
)
def test_cloudflare_klein_malformed_responses_exit_one_without_a_traceback(
    state, cf_env, capsys, response, expected_fragment
):
    code, _ = run(["--prompt", "x", "--out", str(state / "k.png")] + KLEIN, response)
    assert code == ig.EXIT_ERROR
    err = capsys.readouterr().err
    assert expected_fragment in err.lower()
    assert err.startswith("error: ")
    assert "Traceback" not in err
    assert not (state / "k.png").exists()


def test_schnell_survives_a_result_that_is_not_an_object(state, cf_env, capsys):
    # SEC-005 on the JSON path: `(resp.get("result") or {}).get(...)` used to raise.
    code, _ = run(["--prompt", "x", "--out", str(state / "s.png")],
                  _FakeResp(json.dumps({"result": [1, 2]}).encode(), "application/json"))
    assert code == ig.EXIT_ERROR
    assert "no image data" in capsys.readouterr().err.lower()


def test_klein_gate_uses_the_named_registry_key(state):
    # SCR-005: the --ref-image gate compares against the registry key, not a literal.
    assert ig.CloudflareProvider.KLEIN_MODEL_KEY in ig.CloudflareProvider.MODELS
    assert ig.CloudflareProvider.KLEIN_MODEL == ig.CloudflareProvider.MODELS[
        ig.CloudflareProvider.KLEIN_MODEL_KEY
    ]


# --------------------------------------------------------------------------- #
# P1 hardening (#643): three bounds on untrusted input.
#   H1/D1/D3/D5 -- a --ref-image is read only when it is a regular file of a known
#                  image type under the read cap; nothing else is uploaded.
#   H2/D2       -- a response body is read under a cap, so a hostile endpoint
#                  cannot exhaust memory or stream gigabytes onto disk.
#   H3/D4       -- server-controlled text is stripped of control characters and
#                  truncated before it reaches stderr or the sidecar, while the
#                  provider's own wording stays visible.
# --------------------------------------------------------------------------- #
import os

ESC = "\x1b"


def test_hardening_bounds_are_the_decided_constants():
    assert ig.MAX_REF_IMAGE_BYTES == 20 * 1024 * 1024
    assert ig.MAX_RESPONSE_BYTES == 64 * 1024 * 1024
    assert ig.MAX_PROVIDER_TEXT_CHARS == 500


def _klein_ref_argv(state, ref):
    return ["--prompt", "x", "--out", str(state / "k.png"), "--ref-image", str(ref)] + KLEIN


def test_ref_image_on_a_directory_is_refused_before_the_call(state, cf_env, capsys):
    target = state / "refs"
    target.mkdir()
    code, m = run(_klein_ref_argv(state, target))
    assert code == ig.EXIT_USAGE
    assert m.call_count == 0  # refused before anything leaves the machine
    assert "not a regular file" in capsys.readouterr().err


def test_ref_image_on_a_fifo_is_refused_before_the_call(state, cf_env, capsys):
    # The /dev/zero hazard in reproducible form: a non-regular file would otherwise
    # be read unbounded. The descriptor is opened non-blocking and fstat'd, so the
    # FIFO is refused without a single byte being read and without hanging.
    fifo = state / "pipe.png"
    try:
        os.mkfifo(fifo)
    except (AttributeError, OSError):  # pragma: no cover - platform without FIFOs
        pytest.skip("this platform cannot create a FIFO")
    code, m = run(_klein_ref_argv(state, fifo))
    assert code == ig.EXIT_USAGE
    assert m.call_count == 0
    assert "not a regular file" in capsys.readouterr().err


def test_ref_image_with_an_unknown_extension_is_refused_not_uploaded(state, cf_env, capsys):
    blob = state / "payload.bin"
    blob.write_bytes(PNG)
    code, m = run(_klein_ref_argv(state, blob))
    assert code == ig.EXIT_USAGE
    assert m.call_count == 0
    err = capsys.readouterr().err
    assert "unsupported extension" in err and ".bin" in err
    assert ".png" in err and ".webp" in err  # names what is supported
    assert "application/octet-stream" not in err  # never the silent fallback


def test_ref_image_above_the_read_cap_is_refused_before_the_call(state, cf_env, capsys):
    big = state / "big.png"
    big.write_bytes(PNG)
    os.truncate(big, ig.MAX_REF_IMAGE_BYTES + 1)  # sparse: no 20 MiB of real I/O
    code, m = run(_klein_ref_argv(state, big))
    assert code == ig.EXIT_USAGE
    assert m.call_count == 0
    err = capsys.readouterr().err
    assert "20 MiB" in err and "MAX_REF_IMAGE_BYTES" in err
    assert "Downscale" in err  # says what to do


def test_ref_image_exactly_at_the_read_cap_is_still_accepted(state, cf_env):
    # Positive control for the bound's direction: the cap itself is not "too big".
    ref = state / "edge.png"
    ref.write_bytes(PNG)
    os.truncate(ref, ig.MAX_REF_IMAGE_BYTES)
    code, m = run(_klein_ref_argv(state, ref), cloudflare_json(PNG))
    assert code == 0
    assert m.call_count == 1


def test_missing_ref_image_still_exits_one_not_two(state, cf_env):
    # The new refusals must not reclassify the pre-existing unreadable-file error.
    code, m = run(_klein_ref_argv(state, state / "nope.png"))
    assert code == ig.EXIT_ERROR
    assert m.call_count == 0


# --------------------------------------------------------------------------- #
# H2/D2: response-body cap
# --------------------------------------------------------------------------- #
class _EndlessResp:
    """A hostile endpoint: answers every read with as many bytes as were asked for."""

    def __init__(self, content_type: str = "image/png") -> None:
        self.headers = _Headers(content_type)
        self.served = 0

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def read(self, amt: int | None = None) -> bytes:
        amt = 1 << 20 if amt is None else amt
        self.served += amt
        return bytes(amt)


def test_read_capped_accepts_a_body_exactly_at_the_limit():
    assert ig._read_capped(BytesIO(b"abc"), 3, "the provider response body") == b"abc"


def test_read_capped_refuses_one_byte_past_the_limit():
    with pytest.raises(ig.GenerationError) as exc:
        ig._read_capped(BytesIO(b"abcd"), 3, "the provider response body")
    assert "safety cap" in str(exc.value)


def test_oversize_response_body_exits_one_and_leaves_no_file(state, cf_env, capsys):
    out = state / "k.png"
    code, _ = run(["--prompt", "x", "--out", str(out)] + KLEIN, _EndlessResp("image/png"))
    assert code == ig.EXIT_ERROR
    err = capsys.readouterr().err
    assert "64 MiB" in err and "MAX_RESPONSE_BYTES" in err
    assert "Traceback" not in err
    assert not out.exists() and not (state / "k.png.meta.json").exists()


def test_oversize_response_body_stops_reading_at_the_cap(state, cf_env):
    # Bounds the memory: the reader never asks for more than the cap plus one byte.
    resp = _EndlessResp("image/png")
    run(["--prompt", "x", "--out", str(state / "k.png")] + KLEIN, resp)
    assert resp.served <= ig.MAX_RESPONSE_BYTES + 1


# --------------------------------------------------------------------------- #
# H3/D4: sanitizing server-controlled text
# --------------------------------------------------------------------------- #
def test_ansi_error_message_reaches_stderr_sanitized_but_still_readable(state, cf_env, capsys):
    hostile = f"{ESC}[31mQuota exceeded{ESC}[0m\r\nfor model x"
    body = json.dumps({"error": {"message": hostile}})
    with mock.patch("urllib.request.urlopen", side_effect=http_error(500, body)):
        code = ig.main(["--prompt", "x", "--out", str(state / "x.png")])
    assert code == ig.EXIT_ERROR
    err = capsys.readouterr().err
    assert ESC not in err and "\r" not in err
    assert "Quota exceeded" in err and "for model x" in err  # the provider's text survives
    assert err.count("\n") == 1  # one line: no injected extra output line


def test_overlong_error_message_is_truncated_with_a_marker(state, cf_env, capsys):
    detail = "Upstream said: " + "A" * 5000
    body = json.dumps({"error": {"message": detail}})
    with mock.patch("urllib.request.urlopen", side_effect=http_error(500, body)):
        ig.main(["--prompt", "x", "--out", str(state / "x.png")])
    err = capsys.readouterr().err
    assert "Upstream said:" in err  # the head of the provider's text is kept
    assert ig.TRUNCATION_MARKER.strip() in err
    assert err.count("A") <= ig.MAX_PROVIDER_TEXT_CHARS


def test_a_normal_error_message_passes_through_unchanged(state, cf_env, capsys):
    # Positive control for D4: sanitizing must not rewrite benign provider text.
    detail = "Input prompt rejected (policy: no real people); see docs at https://x/y?a=1&b=2."
    body = json.dumps({"error": {"message": detail}})
    with mock.patch("urllib.request.urlopen", side_effect=http_error(400, body)):
        ig.main(["--prompt", "x", "--out", str(state / "x.png")])
    assert detail in capsys.readouterr().err


def test_hostile_content_type_is_sanitized_into_the_sidecar(state, cf_env, capsys):
    out = state / "k.png"
    code, _ = run(["--prompt", "x", "--out", str(out)] + KLEIN,
                  _FakeResp(PNG, f"image/png{ESC}[2J{ESC}[1;1H"))
    assert code == 0
    sidecar = (state / "k.png.meta.json").read_text()
    err = capsys.readouterr().err
    assert ESC not in sidecar and ESC not in err
    assert json.loads(sidecar)["mime_type"].startswith("image/png")


def test_safe_text_strips_c0_and_c1_but_keeps_the_words():
    assert ig._safe_text(f"{ESC}[31mred\x00\x9bbold\x7f") == "[31mredbold"
    assert ig._safe_text("line one\nline two") == "line one line two"


# --------------------------------------------------------------------------- #
# P3 hardening (#643): the three findings this PR's own code introduced.
#   SEC-003 -- an operator-supplied path is untrusted text too, so it is
#              sanitized before it is echoed back in a refusal.
#   SEC-002 -- type and size are decided by fstat() on the descriptor that is
#              then read, not by resolving the name a second time.
#   SEC-004 -- the control-character class covers the Unicode bidirectional
#              overrides and isolates, not only C0/DEL/C1.
# --------------------------------------------------------------------------- #
import signal
import stat as stat_module

RLO = "‮"  # RIGHT-TO-LEFT OVERRIDE
PDI = "⁩"  # POP DIRECTIONAL ISOLATE


def test_ansi_in_a_ref_image_path_is_stripped_from_the_refusal(state, cf_env, capsys):
    # A path is picked up by a shell glob over a directory the operator does not
    # control, so its bytes forge terminal output exactly like a provider message.
    hostile_dir = state / f"pack{ESC}[31m.png"
    hostile_dir.mkdir()
    hostile_file = state / f"sheet{ESC}[2J.bin"
    hostile_file.write_bytes(PNG)
    for target, expected in ((hostile_dir, "not a regular file"),
                             (hostile_file, "unsupported extension")):
        code, m = run(_klein_ref_argv(state, target))
        assert code == ig.EXIT_USAGE
        assert m.call_count == 0
        err = capsys.readouterr().err
        assert expected in err
        assert ESC not in err, f"the escape survived into stderr: {err!r}"
        # The path stays recognizable: only the escape byte is dropped.
        assert target.name.replace(ESC, "") in err


def test_open_ref_image_does_not_block_on_a_fifo(state):
    # The measurement behind SEC-002's remediation: a plain open() on a FIFO blocks
    # until a writer appears, so the descriptor the type check needs would never
    # exist. O_NONBLOCK is what makes "fstat what you hold" possible at all.
    fifo = state / "pipe.png"
    try:
        os.mkfifo(fifo)
    except (AttributeError, OSError):  # pragma: no cover - platform without FIFOs
        pytest.skip("this platform cannot create a FIFO")

    def _timeout(*_):  # pragma: no cover - only runs when the open blocks
        raise AssertionError("opening the FIFO blocked; O_NONBLOCK is missing")

    signal.signal(signal.SIGALRM, _timeout)
    signal.setitimer(signal.ITIMER_REAL, 3.0)
    try:
        descriptor = ig._open_ref_image(str(fifo))
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
    try:
        assert stat_module.S_ISFIFO(os.fstat(descriptor).st_mode)
    finally:
        os.close(descriptor)


def test_ref_image_type_and_size_are_decided_on_the_open_descriptor(state, cf_env, capsys, monkeypatch):
    """Pins the mechanism, not the race.

    A genuine TOCTOU race -- swapping the path between the check and the read -- is
    not reproducible in a unit test. What is testable is the property the fix rests
    on: both decisions read ``os.fstat`` on the descriptor that is then read, so a
    lie told by the *name* cannot get a FIFO or an oversize file past the gate.
    Here ``Path.is_file``/``Path.stat`` are forced to report a small regular file;
    a name-based gate would accept both inputs, a descriptor-based one refuses them.
    """
    fifo = state / "pipe.png"
    try:
        os.mkfifo(fifo)
    except (AttributeError, OSError):  # pragma: no cover - platform without FIFOs
        pytest.skip("this platform cannot create a FIFO")
    big = state / "big.png"
    big.write_bytes(PNG)
    os.truncate(big, ig.MAX_REF_IMAGE_BYTES + 1)  # sparse: no 20 MiB of real I/O

    honest_stat = Path.stat

    class _SmallRegular:
        st_mode = stat_module.S_IFREG | 0o644
        st_size = 8

    def _lying_stat(self, *args, **kwargs):
        if Path(self) in (fifo, big):
            return _SmallRegular()
        return honest_stat(self, *args, **kwargs)

    monkeypatch.setattr(Path, "stat", _lying_stat)
    monkeypatch.setattr(Path, "is_file", lambda self: True)

    code, m = run(_klein_ref_argv(state, fifo))
    assert code == ig.EXIT_USAGE
    assert m.call_count == 0
    assert "not a regular file" in capsys.readouterr().err

    code, m = run(_klein_ref_argv(state, big))
    assert code == ig.EXIT_USAGE
    assert m.call_count == 0
    err = capsys.readouterr().err
    # The *size* refusal, not the "grew past the cap while being read" fallback: the
    # cap has to be decided before the read, on the descriptor's own st_size.
    assert "bytes, above the" in err and "Downscale" in err
    assert "grew past" not in err


def test_bidi_override_in_a_provider_message_never_reaches_stderr(state, cf_env, capsys):
    hostile = f"Quota {RLO}exceeded{PDI} for model x"
    body = json.dumps({"error": {"message": hostile}})
    with mock.patch("urllib.request.urlopen", side_effect=http_error(500, body)):
        code = ig.main(["--prompt", "x", "--out", str(state / "x.png")])
    assert code == ig.EXIT_ERROR
    err = capsys.readouterr().err
    assert RLO not in err and PDI not in err, f"a direction control survived: {err!r}"
    assert "Quota" in err and "exceeded" in err and "for model x" in err


def test_safe_text_strips_bidi_overrides_and_isolates():
    assert ig._safe_text("a‪b‫c‬d‭e‮f") == "abcdef"
    assert ig._safe_text("a⁦b⁧c⁨d⁩e") == "abcde"


# --------------------------------------------------------------------------- #
# P1 (#655): a redirect must never carry a provider credential to another host.
#
# This block deliberately breaks the file's mocking convention. Every other test
# patches ``urllib.request.urlopen``, which *replaces the opener entirely* -- so a
# test in that style cannot observe redirect handling at all and would pass against
# the unfixed script. Measured and confirmed. The behaviour only exists against a
# real server, so these tests run two loopback ``http.server`` instances: the first
# answers with a redirect to the second, the second records everything it receives.
# --------------------------------------------------------------------------- #
import socket
import threading
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

SECRET = "SECRET-TOKEN-must-not-travel"


class _SinkHandler(BaseHTTPRequestHandler):
    """The host the request was *not* addressed to. Records anything that arrives."""

    protocol_version = "HTTP/1.0"

    def log_message(self, *args):  # keep pytest output clean
        pass

    def _record(self):
        self.server.received.append((self.command, dict(self.headers)))
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(b'{"result": {}}')

    do_GET = _record
    do_POST = _record


def _redirect_handler_class(target: str):
    class _RedirectHandler(BaseHTTPRequestHandler):
        """The provider endpoint, answering /start/<code> with a redirect to the sink."""

        protocol_version = "HTTP/1.0"

        def log_message(self, *args):
            pass

        def _redirect(self):
            try:
                code = int(self.path.rsplit("/", 1)[-1])
            except ValueError:  # pragma: no cover - only reachable on a typo in a test
                code = 302
            self.send_response(code)
            self.send_header("Location", target)
            self.send_header("Content-Length", "0")
            self.end_headers()

        do_GET = _redirect
        do_POST = _redirect

    return _RedirectHandler


@pytest.fixture
def redirect_pair():
    """(provider_base_url, sink) -- two loopback servers, torn down after the test."""
    try:
        sink = HTTPServer(("127.0.0.1", 0), _SinkHandler)
    except OSError as exc:  # no loopback bind in this environment: skip loudly
        pytest.skip(f"cannot bind a loopback port for the redirect test: {exc}")
    sink.received = []
    target = f"http://127.0.0.1:{sink.server_port}/sink"
    try:
        provider = HTTPServer(("127.0.0.1", 0), _redirect_handler_class(target))
    except OSError as exc:  # pragma: no cover - the first bind already proved it works
        sink.server_close()
        pytest.skip(f"cannot bind a loopback port for the redirect test: {exc}")
    threads = []
    for srv in (sink, provider):
        srv.timeout = 5
        t = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True)
        t.start()
        threads.append(t)
    try:
        yield f"http://127.0.0.1:{provider.server_port}", sink
    finally:
        for srv in (provider, sink):
            srv.shutdown()
            srv.server_close()
        for t in threads:
            t.join(timeout=5)


def _sink_saw_credential(sink) -> bool:
    return any(
        SECRET in " ".join(str(v) for v in headers.values()) for _, headers in sink.received
    )


@pytest.mark.parametrize("status", [301, 302, 303, 307, 308])
def test_post_redirect_is_refused_and_no_credential_reaches_the_other_host(
    redirect_pair, status
):
    """The Cloudflare / Gemini shape: credentials in headers on a POST."""
    base, sink = redirect_pair
    with pytest.raises(ig.GenerationError) as excinfo:
        ig._post_json(
            f"{base}/start/{status}",
            {"prompt": "x"},
            {"Authorization": f"Bearer {SECRET}"},
            None,
        )
    assert sink.received == [], f"the redirect target was contacted: {sink.received!r}"
    assert not _sink_saw_credential(sink)
    message = str(excinfo.value)
    assert "Refused" in message and str(status) in message
    assert excinfo.value.code == ig.EXIT_ERROR


@pytest.mark.parametrize("status", [301, 302, 303, 307, 308])
def test_get_redirect_is_refused_and_no_credential_reaches_the_other_host(
    redirect_pair, status
):
    """The Pollinations shape: a GET, which urllib follows on *all five* statuses."""
    base, sink = redirect_pair
    with pytest.raises(ig.GenerationError) as excinfo:
        ig._get_bytes(f"{base}/start/{status}", {"Authorization": f"Bearer {SECRET}"}, None)
    assert sink.received == [], f"the redirect target was contacted: {sink.received!r}"
    assert not _sink_saw_credential(sink)
    message = str(excinfo.value)
    assert "Refused" in message and str(status) in message
    assert excinfo.value.code == ig.EXIT_ERROR


def test_refusal_is_distinguishable_from_a_real_provider_http_error(redirect_pair):
    """A refused redirect must not read as "Provider API returned HTTP 302".

    Returning ``None`` from ``redirect_request`` -- the obvious implementation --
    falls through to ``HTTPDefaultErrorHandler``, which raises ``HTTPError(302)``;
    ``_request`` would then classify it as a provider status and the operator would
    never learn a credential leak was blocked. This pins the distinction.
    """
    base, sink = redirect_pair
    with pytest.raises(ig.GenerationError) as excinfo:
        ig._get_bytes(f"{base}/start/302", {"Authorization": f"Bearer {SECRET}"}, None)
    message = str(excinfo.value)
    assert "Provider API returned HTTP" not in message
    assert "credentials to a host the request was not addressed to" in message
    assert "127.0.0.1" in message  # names both the endpoint host and the target host
    assert sink.received == []


def test_a_non_redirect_response_still_carries_its_own_headers_to_its_own_host(
    redirect_pair,
):
    """The opener only refuses redirects -- it must not strip legitimate headers.

    Pollinations sits behind Cloudflare bot protection that rejects the default
    urllib User-Agent, so a request reaching *its own* host must still carry the
    script's ``User-Agent``.
    """
    _, sink = redirect_pair
    url = f"http://127.0.0.1:{sink.server_port}/sink"
    content_type, raw = ig._get_bytes(url, {}, None)
    assert raw == b'{"result": {}}'
    assert len(sink.received) == 1
    command, headers = sink.received[0]
    assert command == "GET"
    assert headers.get("User-Agent") == ig.USER_AGENT
    assert content_type == "application/json"


def test_the_installed_opener_refuses_redirects_and_is_the_one_urlopen_uses():
    """The shape of the fix: one opener, built once, installed as the default."""
    assert any(isinstance(h, ig._RefuseRedirects) for h in ig._OPENER.handlers)
    assert urllib.request._opener is ig._OPENER


def test_host_for_message_drops_userinfo_so_a_target_cannot_forge_the_provider_host():
    assert ig._host_for_message("https://api.example.com/v1") == "api.example.com"
    assert ig._host_for_message("http://127.0.0.1:8080/x") == "127.0.0.1:8080"
    assert ig._host_for_message("http://api.cloudflare.com@evil.example/x") == "evil.example"


def test_loopback_is_actually_available_for_these_tests():
    """A positive control: if this fails, the skips above are hiding a broken env."""
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        assert s.getsockname()[0] == "127.0.0.1"


# --------------------------------------------------------------------------- #
# Pre-merge review of PR #658 (SEC-001 / SEC-002), both confirmed by measurement.
#
# SEC-001: stock ``http_error_302`` returns early when no ``Location``/``URI``
# header is present, and raises ``HTTPError`` itself when the target scheme is not
# http/https/ftp -- both *before* ``redirect_request`` runs. Measured against the
# first version of the fix: each produced "Provider API returned HTTP 302", the
# misreading the refusal exists to prevent.
#
# SEC-002: a ``Location`` whose port is out of range makes ``urlsplit(...).port``
# raise, and the first version fell back to printing the raw URL -- putting
# ``api.cloudflare.com@evil.example`` back in the message and breaking the MUST in
# ``spec/tools/image-generation/`` that the host is read from the host field alone.
# --------------------------------------------------------------------------- #
def _odd_redirect_class(location: str | None):
    class _OddRedirect(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.0"

        def log_message(self, *args):
            pass

        def _answer(self):
            self.send_response(302)
            if location is not None:
                self.send_header("Location", location)
            self.send_header("Content-Length", "0")
            self.end_headers()

        do_GET = _answer
        do_POST = _answer

    return _OddRedirect


@pytest.mark.parametrize(
    ("location", "rendered"),
    [
        (None, "(no Location header)"),
        ("file:///etc/passwd", "(no host; scheme file)"),
    ],
    ids=["absent-location", "non-http-scheme"],
)
def test_an_odd_shaped_3xx_still_reads_as_a_refusal(location, rendered):
    """Every 3xx renders as a refusal, never as a provider error."""
    try:
        srv = HTTPServer(("127.0.0.1", 0), _odd_redirect_class(location))
    except OSError as exc:  # pragma: no cover - environment without loopback
        pytest.skip(f"cannot bind a loopback port for this test: {exc}")
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.02})
    thread.daemon = True
    thread.start()
    try:
        url = f"http://127.0.0.1:{srv.server_port}/x"
        with pytest.raises(ig.GenerationError) as excinfo:
            ig._post_json(url, {"prompt": "x"}, {"Authorization": f"Bearer {SECRET}"}, "https://k")
        message = str(excinfo.value)
        assert "Refused" in message, message
        assert "Provider API returned" not in message, message
        assert rendered in message, message
        assert SECRET not in message
    finally:
        srv.shutdown()
        srv.server_close()
        thread.join(timeout=5)


def test_an_unparsable_port_never_puts_userinfo_back_in_the_message():
    """The ValueError fallback must not degrade to printing the raw URL."""
    rendered = ig._host_for_message("http://api.cloudflare.com@evil.example:999999/x")
    assert "api.cloudflare.com@" not in rendered
    assert "evil.example" in rendered


def test_a_hostless_target_names_its_scheme_rather_than_its_path():
    """The path of a ``file:``/``data:`` target is attacker text; the scheme is not."""
    assert ig._host_for_message("file:///etc/passwd") == "(no host; scheme file)"
    assert "etc/passwd" not in ig._host_for_message("file:///etc/passwd")


# --------------------------------------------------------------------------- #
# #657: the two operator-named prompt sources are bounded exactly like --ref-image.
#
# Both --prompt-file and --from-prompt-doc used to go through
# Path(...).read_text(), which accepts a directory (opaque error), a device, a FIFO
# (hangs), or a file of any size. The bounds below are decided on the open
# descriptor and, for --from-prompt-doc, *before* section extraction -- the memory
# is spent at the read, so a cap applied after parsing would bound nothing.
# --------------------------------------------------------------------------- #
PROMPT_SOURCE_FLAGS = ("--prompt-file", "--from-prompt-doc")


def _prompt_source_argv(state, flag, path):
    argv = [flag, str(path), "--out", str(state / "p.png")]
    if flag == "--from-prompt-doc":
        argv += ["--variant", "light"]
    return argv


def test_prompt_file_cap_is_the_decided_constant():
    assert ig.MAX_PROMPT_FILE_BYTES == 1024 * 1024


@pytest.mark.parametrize("flag", PROMPT_SOURCE_FLAGS)
def test_a_prompt_source_that_is_a_directory_is_refused_before_the_call(flag, state, cf_env, capsys):
    target = state / "prompts"
    target.mkdir()
    code, m = run(_prompt_source_argv(state, flag, target))
    assert code == ig.EXIT_USAGE
    assert m.call_count == 0  # refused before anything leaves the machine
    err = capsys.readouterr().err
    assert "not a regular file" in err and flag in err


@pytest.mark.parametrize("flag", PROMPT_SOURCE_FLAGS)
def test_a_prompt_source_that_is_a_fifo_is_refused_without_hanging(flag, state, cf_env, capsys):
    # The /dev/zero and FIFO hazards in reproducible form. Without the descriptor
    # check the read blocks forever, so the alarm -- not an assertion -- is what
    # catches a regression here.
    fifo = state / "pipe.md"
    try:
        os.mkfifo(fifo)
    except (AttributeError, OSError):  # pragma: no cover - platform without FIFOs
        pytest.skip("this platform cannot create a FIFO")

    def _timeout(*_):  # pragma: no cover - only runs when the read blocks
        raise AssertionError(f"reading {flag} on a FIFO blocked; the bound is missing")

    signal.signal(signal.SIGALRM, _timeout)
    signal.setitimer(signal.ITIMER_REAL, 5.0)
    try:
        code, m = run(_prompt_source_argv(state, flag, fifo))
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
    assert code == ig.EXIT_USAGE
    assert m.call_count == 0
    assert "not a regular file" in capsys.readouterr().err


@pytest.mark.parametrize("flag", PROMPT_SOURCE_FLAGS)
def test_a_prompt_source_above_the_read_cap_is_refused_before_the_call(flag, state, cf_env, capsys):
    # The document starts out perfectly usable, so an unbounded read would extract a
    # prompt from it and call the provider: only the cap can refuse it.
    src = state / "fox.md"
    src.write_text(DOC)
    os.truncate(src, ig.MAX_PROMPT_FILE_BYTES + 1)  # sparse: no 1 MiB of real I/O
    code, m = run(_prompt_source_argv(state, flag, src))
    assert code == ig.EXIT_USAGE
    assert m.call_count == 0
    err = capsys.readouterr().err
    assert "1 MiB" in err and "MAX_PROMPT_FILE_BYTES" in err
    assert "truncated" in err  # says the prompt is refused, never shortened


@pytest.mark.parametrize("flag", PROMPT_SOURCE_FLAGS)
def test_a_prompt_source_exactly_at_the_read_cap_is_still_accepted(flag, state, cf_env):
    # Positive control for the bound's direction: the cap itself is not "too big".
    src = state / "edge.md"
    src.write_text(DOC)
    os.truncate(src, ig.MAX_PROMPT_FILE_BYTES)
    code, m = run(_prompt_source_argv(state, flag, src), cloudflare_json(PNG))
    assert code == 0
    assert m.call_count == 1


@pytest.mark.parametrize("flag", PROMPT_SOURCE_FLAGS)
def test_a_non_utf8_prompt_source_fails_with_a_message_not_a_traceback(flag, state, cf_env, capsys):
    src = state / "latin1.md"
    src.write_bytes(b"# Prompt\n\n```\nteal f\xf8x\n```\n")
    code, m = run(_prompt_source_argv(state, flag, src))
    assert code == ig.EXIT_USAGE
    assert m.call_count == 0
    assert "not valid UTF-8" in capsys.readouterr().err


@pytest.mark.parametrize("flag", PROMPT_SOURCE_FLAGS)
def test_a_missing_prompt_source_still_exits_one_not_two(flag, state, cf_env):
    # The new refusals must not reclassify the pre-existing unreadable-file error.
    code, m = run(_prompt_source_argv(state, flag, state / "nope.md"))
    assert code == ig.EXIT_ERROR
    assert m.call_count == 0


def test_consent_ack_that_is_not_utf8_counts_as_no_acknowledgement(state):
    """#827: a corrupt ack file asks for consent again instead of ending in a traceback."""
    ig.ack_path("pollinations").parent.mkdir(parents=True, exist_ok=True)
    ig.ack_path("pollinations").write_bytes(b"\xff\xfe\n")
    code, _ = run(["--provider", "pollinations", "--prompt", "x", "--out", str(state / "x.png"),
                   "--accept-data-policy"], pollinations_bytes())
    assert code == 0
    assert re.fullmatch(r"[0-9a-f]{64}", ig.ack_path("pollinations").read_text(encoding="utf-8").strip())


# --------------------------------------------------------------------------- #
# Request timeout and account-ID validation (#883, SEC-004 / SEC-005)
# --------------------------------------------------------------------------- #
def test_request_timeout_is_the_decided_constant():
    assert ig.REQUEST_TIMEOUT_SECONDS == 120


def test_every_provider_request_carries_the_timeout(state, cf_env):
    code, m = run(["--prompt", "a cat", "--out", str(state / "a.jpg")], cloudflare_json())
    assert code == 0
    assert m.call_count == 1
    assert m.call_args.kwargs.get("timeout") == ig.REQUEST_TIMEOUT_SECONDS


def test_url_error_reason_is_sanitized(state, cf_env, capsys):
    reason = f"{ESC}[31mforged\nline\u202eevil"
    with mock.patch("urllib.request.urlopen", side_effect=urllib.error.URLError(reason)):
        code = ig.main(["--prompt", "a cat", "--out", str(state / "a.jpg")])
    err = capsys.readouterr().err
    assert code == ig.EXIT_ERROR
    assert "Network error reaching the provider" in err
    assert "forged" in err and "evil" in err
    assert ESC not in err and "\u202e" not in err and "forged\nline" not in err


def test_connect_timeout_wrapped_in_url_error_is_a_generation_error(state, cf_env, capsys):
    exc = urllib.error.URLError(TimeoutError("timed out"))
    with mock.patch("urllib.request.urlopen", side_effect=exc):
        code = ig.main(["--prompt", "a cat", "--out", str(state / "a.jpg")])
    err = capsys.readouterr().err
    assert code == ig.EXIT_ERROR
    assert f"within {ig.REQUEST_TIMEOUT_SECONDS} seconds" in err
    assert "api.cloudflare.com" in err
    assert "Traceback" not in err
    assert not (state / "a.jpg").exists()


class _StallingResp(_FakeResp):
    """A response whose body read times out, as a stalled socket does."""

    def read(self, amt: int | None = None) -> bytes:
        raise TimeoutError("The read operation timed out")


def test_timeout_during_body_read_is_a_generation_error(state, cf_env, capsys):
    code, _ = run(["--prompt", "a cat", "--out", str(state / "a.jpg")], _StallingResp(b""))
    err = capsys.readouterr().err
    assert code == ig.EXIT_ERROR
    assert f"within {ig.REQUEST_TIMEOUT_SECONDS} seconds" in err
    assert "Traceback" not in err
    assert not (state / "a.jpg").exists()


def test_timeout_error_reaches_request_callers_as_generation_error():
    req = ig.urllib.request.Request("https://api.cloudflare.com/x")
    with mock.patch("urllib.request.urlopen", return_value=_StallingResp(b"")):
        with pytest.raises(ig.GenerationError) as excinfo:
            ig._request(req)
    assert isinstance(excinfo.value.__cause__, TimeoutError)


@pytest.mark.parametrize(
    "account",
    [
        "../x",
        "0123456789abcdef0123456789abcde",  # 31 characters
        "0123456789abcdef0123456789abcdef0",  # 33 characters
        "0123456789abcdef/../../abcdef0123",
        "0123456789abcdef0123456789abcde?",
        "0123456789abcdef0123456789abcdeg",  # non-hex letter
        "0123456789abcdef0123456789abcdef\n",  # trailing newline must not slip past
        "\uff10123456789abcdef0123456789abcde",  # fullwidth digit, 32 characters
    ],
)
def test_malformed_account_id_is_refused_before_any_request(state, monkeypatch, capsys, account):
    monkeypatch.setenv("CLOUDFLARE_API_TOKEN", "cf-token-xyz")
    monkeypatch.setenv("CLOUDFLARE_ACCOUNT_ID", account)
    code, m = run(["--prompt", "a cat", "--out", str(state / "a.jpg")], cloudflare_json())
    err = capsys.readouterr().err
    assert code == ig.EXIT_ERROR
    assert m.call_count == 0
    assert "CLOUDFLARE_ACCOUNT_ID is not a Cloudflare account ID" in err
    assert account not in err
    assert "cf-token-xyz" not in err


def test_hostile_account_id_never_reaches_stderr(state, monkeypatch, capsys):
    monkeypatch.setenv("CLOUDFLARE_API_TOKEN", "cf-token-xyz")
    monkeypatch.setenv("CLOUDFLARE_ACCOUNT_ID", f"{ESC}[2Jsecret-looking-value")
    code, m = run(["--prompt", "a cat", "--out", str(state / "a.jpg")], cloudflare_json())
    err = capsys.readouterr().err
    assert code == ig.EXIT_ERROR
    assert m.call_count == 0
    assert ESC not in err and "secret-looking-value" not in err


def test_valid_account_id_lands_in_the_url_path(state, cf_env):
    code, m = run(["--prompt", "a cat", "--out", str(state / "a.jpg")], cloudflare_json())
    assert code == 0
    url = m.call_args[0][0].full_url
    assert url == f"https://api.cloudflare.com/client/v4/accounts/{CF_ACCOUNT}/ai/run/@cf/black-forest-labs/flux-1-schnell"


def test_uppercase_account_id_is_accepted_and_normalised(state, monkeypatch):
    monkeypatch.setenv("CLOUDFLARE_API_TOKEN", "cf-token-xyz")
    monkeypatch.setenv("CLOUDFLARE_ACCOUNT_ID", CF_ACCOUNT.upper())
    code, m = run(["--prompt", "a cat", "--out", str(state / "a.jpg")], cloudflare_json())
    assert code == 0
    assert f"/accounts/{CF_ACCOUNT}/ai/run/" in m.call_args[0][0].full_url
