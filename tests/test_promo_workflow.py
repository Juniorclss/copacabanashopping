import pytest

from promo_workflow import AuthError, PromotionWorkflowService, WorkflowError, WorkflowStage


def test_login_and_create_promotion() -> None:
    service = PromotionWorkflowService()
    service.register_user("admin", "123456")

    token = service.login("admin", "123456")
    item = service.create_promotion(
        token=token,
        titulo="Leve 3 pague 2",
        categoria="Mercearia",
        descricao="Promoção para produtos selecionados",
        canal_origem="WhatsApp",
    )

    assert item.stage == WorkflowStage.RECEBIDO
    assert item.criado_por == "admin"
    assert len(service.list_promotions()) == 1


def test_stage_flow_until_finalized() -> None:
    service = PromotionWorkflowService()
    service.register_user("gestor", "segredo")
    token = service.login("gestor", "segredo")

    item = service.create_promotion(
        token=token,
        titulo="Festival de carnes",
        categoria="Açougue",
        descricao="Descontos progressivos",
        canal_origem="E-mail",
    )

    for _ in range(5):
        item = service.advance_stage(token, item.id)

    assert item.stage == WorkflowStage.FINALIZADO
    with pytest.raises(WorkflowError):
        service.advance_stage(token, item.id)


def test_dashboard_summary_counts_items_per_stage() -> None:
    service = PromotionWorkflowService()
    service.register_user("editor", "senha")
    token = service.login("editor", "senha")

    item = service.create_promotion(
        token=token,
        titulo="Semana do chocolate",
        categoria="Bomboniere",
        descricao="Preço especial",
        canal_origem="Telegram",
    )
    service.advance_stage(token, item.id)

    summary = service.dashboard_summary()
    assert summary["recebido"] == 0
    assert summary["estudo_copy"] == 1
    assert summary["total"] == 1


def test_login_with_invalid_password_raises_error() -> None:
    service = PromotionWorkflowService()
    service.register_user("admin", "correta")

    with pytest.raises(AuthError):
        service.login("admin", "errada")
