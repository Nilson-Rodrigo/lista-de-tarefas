"""Controllers orquestram os casos de uso, sem consultas de banco."""

from app.auth import Identidade
from app.database import Banco
from app.services.tarefa_service import TarefaService


def get_tarefa_service(banco: Banco, identidade: Identidade) -> TarefaService:
    usuario, _sessao = identidade
    return TarefaService(banco, usuario.id)
