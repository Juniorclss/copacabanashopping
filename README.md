# Sistema de Gestão de Promoções (MVP)

Este repositório contém um MVP em Python para organizar promoções que chegam por mensagens (WhatsApp, e-mail, Telegram etc.) e acompanhar o fluxo operacional em dashboard.

## Fluxo de trabalho implementado

Cada solicitação de promoção passa pelas etapas:

1. `recebido`
2. `estudo_copy`
3. `estudo_imagem`
4. `elaboracao_promocao`
5. `insercao`
6. `finalizado`

## Funcionalidades principais

- Cadastro de usuário com login/senha.
- Autenticação por sessão (token simples em memória).
- Cadastro de promoção com categoria, descrição e canal de origem.
- Lista de promoções por etapa.
- Avanço de etapa com histórico de alterações.
- Resumo de dashboard com contagem por status e total.

## Estrutura

- `src/promo_workflow.py`: regras de domínio e serviço principal.
- `tests/test_promo_workflow.py`: testes unitários de autenticação, fluxo e dashboard.

## Como executar os testes

```bash
pytest -q
```

## Próximos passos sugeridos

- Expor o serviço por API (FastAPI/Django).
- Persistência em banco (PostgreSQL).
- Perfis e permissões (editor, aprovador, admin).
- Interface web para dashboard e funil de status.
- Upload e revisão de imagens/copies.
