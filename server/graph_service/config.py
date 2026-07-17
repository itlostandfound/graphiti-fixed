from functools import lru_cache
from typing import Annotated

from fastapi import Depends
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict  # type: ignore


class Settings(BaseSettings):
    openai_api_key: str
    openai_base_url: str | None = Field(None)
    model_name: str | None = Field(None)
    # PATCHED: upstream defines embedding_model_name but get_graphiti() in
    # zep_graphiti.py never actually applies it -- see the matching patch
    # there. validation_alias reuses EMBEDDER_MODEL so this and graphiti-mcp
    # (which already fully supports arbitrary embedder model names) share
    # one env var instead of needing two differently-named ones for the
    # same value.
    embedding_model_name: str | None = Field(None, validation_alias='EMBEDDER_MODEL')
    # PATCHED: the embedder needs its own connection, separate from the LLM's
    # (openai_base_url/openai_api_key above) -- e.g. LLM via Ollama Cloud,
    # embedder via a local LM Studio instance. Field names match the
    # EMBEDDER_API_URL/EMBEDDER_API_KEY vars graphiti-mcp already uses.
    embedder_api_url: str | None = Field(None)
    embedder_api_key: str | None = Field(None)
    neo4j_uri: str
    neo4j_user: str
    neo4j_password: str

    model_config = SettingsConfigDict(env_file='.env', extra='ignore')


@lru_cache
def get_settings():
    return Settings()  # type: ignore[call-arg]


ZepEnvDep = Annotated[Settings, Depends(get_settings)]
