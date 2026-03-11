from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from hashlib import sha256
from typing import Dict, List, Optional
from uuid import uuid4


class WorkflowStage(str, Enum):
    RECEBIDO = "recebido"
    ESTUDO_COPY = "estudo_copy"
    ESTUDO_IMAGEM = "estudo_imagem"
    ELABORACAO_PROMOCAO = "elaboracao_promocao"
    INSERCAO = "insercao"
    FINALIZADO = "finalizado"


STAGE_ORDER = [
    WorkflowStage.RECEBIDO,
    WorkflowStage.ESTUDO_COPY,
    WorkflowStage.ESTUDO_IMAGEM,
    WorkflowStage.ELABORACAO_PROMOCAO,
    WorkflowStage.INSERCAO,
    WorkflowStage.FINALIZADO,
]


@dataclass
class User:
    username: str
    password_hash: str


@dataclass
class PromotionItem:
    id: str
    titulo: str
    categoria: str
    descricao: str
    canal_origem: str
    criado_por: str
    criado_em: datetime = field(default_factory=datetime.utcnow)
    stage: WorkflowStage = WorkflowStage.RECEBIDO
    historico: List[str] = field(default_factory=list)


class AuthError(Exception):
    pass


class WorkflowError(Exception):
    pass


class PromotionWorkflowService:
    """Serviço de gerenciamento de promoções para dashboard interno."""

    def __init__(self) -> None:
        self._users: Dict[str, User] = {}
        self._tokens: Dict[str, str] = {}
        self._items: Dict[str, PromotionItem] = {}

    @staticmethod
    def _hash_password(password: str) -> str:
        return sha256(password.encode("utf-8")).hexdigest()

    def register_user(self, username: str, password: str) -> None:
        if username in self._users:
            raise AuthError("Usuário já cadastrado.")
        self._users[username] = User(username=username, password_hash=self._hash_password(password))

    def login(self, username: str, password: str) -> str:
        user = self._users.get(username)
        if not user:
            raise AuthError("Usuário não encontrado.")
        if user.password_hash != self._hash_password(password):
            raise AuthError("Senha inválida.")

        token = str(uuid4())
        self._tokens[token] = username
        return token

    def _user_from_token(self, token: str) -> str:
        username = self._tokens.get(token)
        if not username:
            raise AuthError("Sessão inválida. Faça login novamente.")
        return username

    def create_promotion(
        self,
        token: str,
        titulo: str,
        categoria: str,
        descricao: str,
        canal_origem: str,
    ) -> PromotionItem:
        username = self._user_from_token(token)
        item_id = str(uuid4())
        item = PromotionItem(
            id=item_id,
            titulo=titulo,
            categoria=categoria,
            descricao=descricao,
            canal_origem=canal_origem,
            criado_por=username,
        )
        item.historico.append(f"{datetime.utcnow().isoformat()} - Item criado por {username}")
        self._items[item_id] = item
        return item

    def list_promotions(self, stage: Optional[WorkflowStage] = None) -> List[PromotionItem]:
        items = list(self._items.values())
        if stage:
            items = [item for item in items if item.stage == stage]
        return sorted(items, key=lambda item: item.criado_em, reverse=True)

    def advance_stage(self, token: str, item_id: str) -> PromotionItem:
        username = self._user_from_token(token)
        item = self._items.get(item_id)
        if not item:
            raise WorkflowError("Promoção não encontrada.")

        current_index = STAGE_ORDER.index(item.stage)
        if current_index == len(STAGE_ORDER) - 1:
            raise WorkflowError("Promoção já está finalizada.")

        item.stage = STAGE_ORDER[current_index + 1]
        item.historico.append(
            f"{datetime.utcnow().isoformat()} - Etapa alterada para {item.stage.value} por {username}"
        )
        return item

    def dashboard_summary(self) -> Dict[str, int]:
        summary = {stage.value: 0 for stage in STAGE_ORDER}
        for item in self._items.values():
            summary[item.stage.value] += 1
        summary["total"] = len(self._items)
        return summary
