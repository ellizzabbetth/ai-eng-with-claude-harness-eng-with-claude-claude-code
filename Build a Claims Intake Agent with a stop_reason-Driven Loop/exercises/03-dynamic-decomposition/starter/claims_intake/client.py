"""Anthropic client factory and model config."""

import os

from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()  # reads .env into os.environ before make_client() checks for the key

def make_client() -> Anthropic:
    """Construct an Anthropic client from env. Fails fast if API key is missing."""
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError(
            "ANTHROPIC_API_KEY is not set. Export it before running, e.g.:\n"
            "    export ANTHROPIC_API_KEY=sk-ant-..."
        )
    client_options = {"api_key": api_key}
    base_url = os.environ.get("ANTHROPIC_BASE_URL")
    if base_url:
        client_options["base_url"] = base_url
    return Anthropic(**client_options)


DEFAULT_MODEL = "claude-haiku-5-5"


def default_model() -> str:
    """The model a run uses when no --model is given.

    `CLAUDE_MODEL` wins if it is set; otherwise `ANTHROPIC_MODEL`, which Udacity's
    labs set to a model their key accepts; otherwise DEFAULT_MODEL.
    """
    return os.environ.get("CLAUDE_MODEL") or os.environ.get("ANTHROPIC_MODEL") or DEFAULT_MODEL
