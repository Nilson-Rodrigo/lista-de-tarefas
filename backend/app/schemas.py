"""Schemas Pydantic: contrato e validação de entrada/saída da API."""
from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

Titulo = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
Descricao = Annotated[str, StringConstraints(max_length=1000)]


class TarefaCriar(BaseModel):
    titulo: Titulo
    descricao: Descricao | None = None
    concluida: bool = False


class TarefaAtualizar(BaseModel):
    titulo: Titulo
    descricao: Descricao | None = None
    concluida: bool


class TarefaResposta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    titulo: str
    descricao: str | None
    concluida: bool
    criada_em: datetime
