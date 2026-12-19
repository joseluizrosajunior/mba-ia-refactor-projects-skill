import logging

from src.config import settings
from src.database import get_db
from src.models import pedido_model

logger = logging.getLogger(__name__)


def criar(dados):
    if not dados:
        return {"erro": "Dados inválidos"}, 400
    usuario_id = dados.get("usuario_id")
    itens = dados.get("itens", [])
    if not usuario_id:
        return {"erro": "Usuario ID é obrigatório"}, 400
    if not itens:
        return {"erro": "Pedido deve ter pelo menos 1 item"}, 400

    resultado = pedido_model.criar(usuario_id, itens)
    if "erro" in resultado:
        return {"erro": resultado["erro"], "sucesso": False}, 400

    # Notificações fora do handler HTTP: apenas log estruturado por enquanto.
    logger.info("Pedido %s criado para usuario %s", resultado["pedido_id"], usuario_id)
    return {"dados": resultado, "sucesso": True, "mensagem": "Pedido criado com sucesso"}, 201


def listar_do_usuario(usuario_id):
    return {"dados": pedido_model.listar_do_usuario(usuario_id), "sucesso": True}, 200


def listar_todos():
    return {"dados": pedido_model.listar_todos(), "sucesso": True}, 200


def atualizar_status(pedido_id, dados):
    novo_status = (dados or {}).get("status", "")
    if novo_status not in settings.STATUS_PEDIDO_VALIDOS:
        return {"erro": "Status inválido"}, 400
    pedido_model.atualizar_status(pedido_id, novo_status)
    logger.info("Pedido %s atualizado para %s", pedido_id, novo_status)
    return {"sucesso": True, "mensagem": "Status atualizado"}, 200


def relatorio_vendas():
    return {"dados": pedido_model.relatorio_vendas(), "sucesso": True}, 200


def health():
    cursor = get_db().cursor()
    counts = {}
    for tabela in ("produtos", "usuarios", "pedidos"):
        cursor.execute(f"SELECT COUNT(*) FROM {tabela}")
        counts[tabela] = cursor.fetchone()[0]
    return {
        "status": "ok",
        "database": "connected",
        "counts": counts,
        "versao": "1.0.0",
    }, 200
