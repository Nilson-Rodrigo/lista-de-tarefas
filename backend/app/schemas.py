"""Contratos de entrada e saída; nunca expõem hashes ou tokens internos."""

from datetime import UTC, date, datetime
from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    StringConstraints,
    field_validator,
    model_validator,
)

Titulo = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=120, pattern=r"^[^\x00]+$"),
]
Descricao = Annotated[str, StringConstraints(max_length=1000, pattern=r"^[^\x00]*$")]
Tag = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=50, pattern=r"^[^\x00]+$"),
]
Senha = Annotated[str, StringConstraints(min_length=8, max_length=128)]


def utc(valor: datetime) -> datetime:
    return valor.replace(tzinfo=UTC) if valor.tzinfo is None else valor.astimezone(UTC)


class TarefaCriar(BaseModel):
    model_config = ConfigDict(extra="forbid")
    titulo: Titulo
    descricao: Descricao | None = None
    concluida: bool = False
    tags: list[Tag] = Field(default_factory=list, max_length=20)

    @field_validator("tags")
    @classmethod
    def normalizar_tags(cls, tags: list[str]) -> list[str]:
        normalizadas = list(dict.fromkeys(tag.lower() for tag in tags))
        if any(len(tag) > 50 for tag in normalizadas):
            raise ValueError("Tag ultrapassa 50 caracteres")
        return normalizadas


class TarefaAtualizar(TarefaCriar):
    concluida: bool


class TarefaResposta(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    titulo: str
    descricao: str | None
    concluida: bool
    tags: list[str]
    criada_em: datetime
    atualizada_em: datetime

    @field_validator("criada_em", "atualizada_em")
    @classmethod
    def em_utc(cls, valor: datetime) -> datetime:
        return utc(valor)


class FiltroTarefas(BaseModel):
    model_config = ConfigDict(extra="forbid")
    concluida: bool | None = None
    titulo: (
        Annotated[
            str,
            StringConstraints(
                strip_whitespace=True, min_length=1, max_length=120, pattern=r"^[^\x00]+$"
            ),
        ]
        | None
    ) = None
    tag: Tag | None = None
    data_inicio: date | None = None
    data_fim: date | None = None
    ordenar_por: Literal["id", "titulo", "criada_em", "atualizada_em"] = "id"
    ordem: Literal["asc", "desc"] = "asc"
    offset: int = Field(default=0, ge=0, le=1_000_000)
    limite: int = Field(default=50, ge=1, le=100)

    @model_validator(mode="after")
    def validar_periodo(self):
        if self.data_inicio and self.data_fim and self.data_inicio > self.data_fim:
            raise ValueError("Data inicial não pode ser posterior à final")
        return self


class UsuarioCriar(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email: Annotated[EmailStr, Field(max_length=254)]
    senha: Senha

    @field_validator("email")
    @classmethod
    def email_normalizado(cls, email: str) -> str:
        return email.lower()


class UsuarioAtualizar(BaseModel):
    model_config = ConfigDict(extra="forbid")
    senha_atual: Senha
    email: Annotated[EmailStr, Field(max_length=254)] | None = None
    nova_senha: Senha | None = None

    @model_validator(mode="after")
    def validar_alteracao(self):
        if self.email is None and self.nova_senha is None:
            raise ValueError("Informe um novo e-mail ou uma nova senha")
        return self


class UsuarioResposta(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: EmailStr
    criado_em: datetime

    @field_validator("criado_em")
    @classmethod
    def em_utc(cls, valor: datetime) -> datetime:
        return utc(valor)


class TokenResposta(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int
