"""Views: só tradução HTTP. Nenhuma regra de negócio ou query aqui."""
from flask import Blueprint, jsonify, request

from src.controllers import report_controller, task_controller, user_controller
from src.middlewares.auth import require_auth, require_role
from src.utils.helpers import utcnow

bp = Blueprint("api", __name__)


def _responder(resultado):
    corpo, status = resultado
    return jsonify(corpo), status


@bp.route("/")
def index():
    return jsonify({"message": "Task Manager API", "version": "1.0"})


@bp.route("/health")
def health():
    return jsonify({"status": "ok", "timestamp": str(utcnow())})


# Usuários
@bp.route("/users", methods=["GET"])
@require_role("admin", "manager")
def get_users():
    return _responder(user_controller.listar())


@bp.route("/users/<int:user_id>", methods=["GET"])
@require_auth
def get_user(user_id):
    return _responder(user_controller.buscar(user_id))


@bp.route("/users", methods=["POST"])
def create_user():
    return _responder(user_controller.criar(request.get_json(silent=True)))


@bp.route("/users/<int:user_id>", methods=["PUT"])
@require_auth
def update_user(user_id):
    return _responder(user_controller.atualizar(user_id, request.get_json(silent=True)))


@bp.route("/users/<int:user_id>", methods=["DELETE"])
@require_role("admin")
def delete_user(user_id):
    return _responder(user_controller.deletar(user_id))


@bp.route("/users/<int:user_id>/tasks", methods=["GET"])
@require_auth
def get_user_tasks(user_id):
    return _responder(user_controller.tarefas_do_usuario(user_id))


@bp.route("/login", methods=["POST"])
def login():
    return _responder(user_controller.login(request.get_json(silent=True)))


# Tarefas (rotas fixas antes da rota com <int:task_id> por clareza)
@bp.route("/tasks", methods=["GET"])
@require_auth
def get_tasks():
    return _responder(task_controller.listar())


@bp.route("/tasks/search", methods=["GET"])
@require_auth
def search_tasks():
    return _responder(task_controller.buscar_por_filtros(request.args))


@bp.route("/tasks/stats", methods=["GET"])
@require_auth
def task_stats():
    return _responder(task_controller.estatisticas())


@bp.route("/tasks/<int:task_id>", methods=["GET"])
@require_auth
def get_task(task_id):
    return _responder(task_controller.buscar(task_id))


@bp.route("/tasks", methods=["POST"])
@require_auth
def create_task():
    return _responder(task_controller.criar(request.get_json(silent=True)))


@bp.route("/tasks/<int:task_id>", methods=["PUT"])
@require_auth
def update_task(task_id):
    return _responder(task_controller.atualizar(task_id, request.get_json(silent=True)))


@bp.route("/tasks/<int:task_id>", methods=["DELETE"])
@require_auth
def delete_task(task_id):
    return _responder(task_controller.deletar(task_id))


# Relatórios e categorias
@bp.route("/reports/summary", methods=["GET"])
@require_role("admin", "manager")
def summary_report():
    return _responder(report_controller.resumo())


@bp.route("/reports/user/<int:user_id>", methods=["GET"])
@require_role("admin", "manager")
def user_report(user_id):
    return _responder(report_controller.relatorio_do_usuario(user_id))


@bp.route("/categories", methods=["GET"])
@require_auth
def get_categories():
    return _responder(report_controller.listar_categorias())


@bp.route("/categories", methods=["POST"])
@require_role("admin", "manager")
def create_category():
    return _responder(report_controller.criar_categoria(request.get_json(silent=True)))


@bp.route("/categories/<int:cat_id>", methods=["PUT"])
@require_role("admin", "manager")
def update_category(cat_id):
    return _responder(
        report_controller.atualizar_categoria(cat_id, request.get_json(silent=True))
    )


@bp.route("/categories/<int:cat_id>", methods=["DELETE"])
@require_role("admin")
def delete_category(cat_id):
    return _responder(report_controller.deletar_categoria(cat_id))
