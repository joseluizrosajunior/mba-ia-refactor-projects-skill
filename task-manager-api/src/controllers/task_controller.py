import logging
from datetime import datetime

from sqlalchemy import func
from sqlalchemy.orm import joinedload

from src.config import settings
from src.database import db
from src.models.category import Category
from src.models.task import Task
from src.models.user import User
from src.utils.helpers import calculate_percentage, utcnow

logger = logging.getLogger(__name__)


def _validar_titulo(title):
    if not title:
        return "Título é obrigatório"
    if len(title) < settings.MIN_TITLE_LENGTH:
        return "Título muito curto"
    if len(title) > settings.MAX_TITLE_LENGTH:
        return "Título muito longo"
    return None


def _parse_due_date(valor):
    return datetime.strptime(valor, "%Y-%m-%d")


def _normalizar_tags(tags):
    if isinstance(tags, list):
        return ",".join(tags)
    return tags


def listar():
    tasks = (
        Task.query.options(joinedload(Task.user), joinedload(Task.category))
        .all()
    )
    return [t.to_dict(include_relations=True) for t in tasks], 200


def buscar(task_id):
    task = db.session.get(Task, task_id)
    if not task:
        return {"error": "Task não encontrada"}, 404
    return task.to_dict(), 200


def criar(dados):
    if not dados:
        return {"error": "Dados inválidos"}, 400
    erro = _validar_titulo(dados.get("title"))
    if erro:
        return {"error": erro}, 400

    status = dados.get("status", "pending")
    priority = dados.get("priority", settings.DEFAULT_PRIORITY)
    if status not in settings.VALID_STATUSES:
        return {"error": "Status inválido"}, 400
    if not Task.validate_priority(priority):
        return {"error": "Prioridade deve ser entre 1 e 5"}, 400
    if dados.get("user_id") and not db.session.get(User, dados["user_id"]):
        return {"error": "Usuário não encontrado"}, 404
    if dados.get("category_id") and not db.session.get(Category, dados["category_id"]):
        return {"error": "Categoria não encontrada"}, 404

    task = Task(
        title=dados["title"],
        description=dados.get("description", ""),
        status=status,
        priority=priority,
        user_id=dados.get("user_id"),
        category_id=dados.get("category_id"),
    )
    if dados.get("due_date"):
        try:
            task.due_date = _parse_due_date(dados["due_date"])
        except (ValueError, TypeError):
            return {"error": "Formato de data inválido. Use YYYY-MM-DD"}, 400
    if dados.get("tags"):
        task.tags = _normalizar_tags(dados["tags"])

    db.session.add(task)
    db.session.commit()
    logger.info("Task criada: %s - %s", task.id, task.title)
    return task.to_dict(), 201


def atualizar(task_id, dados):
    task = db.session.get(Task, task_id)
    if not task:
        return {"error": "Task não encontrada"}, 404
    if not dados:
        return {"error": "Dados inválidos"}, 400

    if "title" in dados:
        erro = _validar_titulo(dados["title"])
        if erro:
            return {"error": erro}, 400
        task.title = dados["title"]
    if "description" in dados:
        task.description = dados["description"]
    if "status" in dados:
        if dados["status"] not in settings.VALID_STATUSES:
            return {"error": "Status inválido"}, 400
        task.status = dados["status"]
    if "priority" in dados:
        if not Task.validate_priority(dados["priority"]):
            return {"error": "Prioridade deve ser entre 1 e 5"}, 400
        task.priority = dados["priority"]
    if "user_id" in dados:
        if dados["user_id"] and not db.session.get(User, dados["user_id"]):
            return {"error": "Usuário não encontrado"}, 404
        task.user_id = dados["user_id"]
    if "category_id" in dados:
        if dados["category_id"] and not db.session.get(Category, dados["category_id"]):
            return {"error": "Categoria não encontrada"}, 404
        task.category_id = dados["category_id"]
    if "due_date" in dados:
        if dados["due_date"]:
            try:
                task.due_date = _parse_due_date(dados["due_date"])
            except (ValueError, TypeError):
                return {"error": "Formato de data inválido"}, 400
        else:
            task.due_date = None
    if "tags" in dados:
        task.tags = _normalizar_tags(dados["tags"])

    task.updated_at = utcnow()
    db.session.commit()
    logger.info("Task atualizada: %s", task.id)
    return task.to_dict(), 200


def deletar(task_id):
    task = db.session.get(Task, task_id)
    if not task:
        return {"error": "Task não encontrada"}, 404
    db.session.delete(task)
    db.session.commit()
    logger.info("Task deletada: %s", task_id)
    return {"message": "Task deletada com sucesso"}, 200


def buscar_por_filtros(args):
    query = Task.query
    termo = args.get("q", "")
    if termo:
        query = query.filter(
            db.or_(Task.title.like(f"%{termo}%"), Task.description.like(f"%{termo}%"))
        )
    if args.get("status"):
        query = query.filter(Task.status == args["status"])
    if args.get("priority"):
        query = query.filter(Task.priority == int(args["priority"]))
    if args.get("user_id"):
        query = query.filter(Task.user_id == int(args["user_id"]))
    return [t.to_dict() for t in query.all()], 200


def estatisticas():
    por_status = dict(
        db.session.query(Task.status, func.count(Task.id)).group_by(Task.status).all()
    )
    total = sum(por_status.values())
    overdue = (
        Task.query.filter(
            Task.due_date.isnot(None),
            Task.due_date < utcnow(),
            Task.status.notin_(["done", "cancelled"]),
        ).count()
    )
    done = por_status.get("done", 0)
    return {
        "total": total,
        "pending": por_status.get("pending", 0),
        "in_progress": por_status.get("in_progress", 0),
        "done": done,
        "cancelled": por_status.get("cancelled", 0),
        "overdue": overdue,
        "completion_rate": calculate_percentage(done, total),
    }, 200
