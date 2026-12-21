"""Views: só tradução HTTP. Nenhuma regra de negócio ou SQL aqui."""
from flask import Blueprint, jsonify, request

from src.controllers import pedido_controller, produto_controller, usuario_controller
from src.middlewares.auth import require_auth, require_role

bp = Blueprint("api", __name__)


def _responder(resultado):
    corpo, status = resultado
    return jsonify(corpo), status


@bp.route("/")
def index():
    return jsonify(
        {
            "mensagem": "Bem-vindo à API da Loja",
            "versao": "1.0.0",
            "endpoints": {
                "produtos": "/produtos",
                "usuarios": "/usuarios",
                "pedidos": "/pedidos",
                "login": "/login",
                "relatorios": "/relatorios/vendas",
                "health": "/health",
            },
        }
    )


@bp.route("/produtos", methods=["GET"])
def listar_produtos():
    return _responder(produto_controller.listar())


@bp.route("/produtos/busca", methods=["GET"])
def buscar_produtos():
    return _responder(produto_controller.buscar_por_filtros(request.args))


@bp.route("/produtos/<int:produto_id>", methods=["GET"])
def buscar_produto(produto_id):
    return _responder(produto_controller.buscar(produto_id))


@bp.route("/produtos", methods=["POST"])
@require_auth
def criar_produto():
    return _responder(produto_controller.criar(request.get_json(silent=True)))


@bp.route("/produtos/<int:produto_id>", methods=["PUT"])
@require_auth
def atualizar_produto(produto_id):
    return _responder(
        produto_controller.atualizar(produto_id, request.get_json(silent=True))
    )


@bp.route("/produtos/<int:produto_id>", methods=["DELETE"])
@require_role("admin")
def deletar_produto(produto_id):
    return _responder(produto_controller.deletar(produto_id))


@bp.route("/usuarios", methods=["GET"])
@require_role("admin")
def listar_usuarios():
    return _responder(usuario_controller.listar())


@bp.route("/usuarios/<int:usuario_id>", methods=["GET"])
@require_auth
def buscar_usuario(usuario_id):
    return _responder(usuario_controller.buscar(usuario_id))


@bp.route("/usuarios", methods=["POST"])
def criar_usuario():
    return _responder(usuario_controller.criar(request.get_json(silent=True)))


@bp.route("/login", methods=["POST"])
def login():
    return _responder(usuario_controller.login(request.get_json(silent=True)))


@bp.route("/pedidos", methods=["POST"])
@require_auth
def criar_pedido():
    return _responder(pedido_controller.criar(request.get_json(silent=True)))


@bp.route("/pedidos", methods=["GET"])
@require_auth
def listar_todos_pedidos():
    return _responder(pedido_controller.listar_todos())


@bp.route("/pedidos/usuario/<int:usuario_id>", methods=["GET"])
@require_auth
def listar_pedidos_usuario(usuario_id):
    return _responder(pedido_controller.listar_do_usuario(usuario_id))


@bp.route("/pedidos/<int:pedido_id>/status", methods=["PUT"])
@require_auth
def atualizar_status_pedido(pedido_id):
    return _responder(
        pedido_controller.atualizar_status(pedido_id, request.get_json(silent=True))
    )


@bp.route("/relatorios/vendas", methods=["GET"])
@require_role("admin")
def relatorio_vendas():
    return _responder(pedido_controller.relatorio_vendas())


@bp.route("/health", methods=["GET"])
def health_check():
    return _responder(pedido_controller.health())
