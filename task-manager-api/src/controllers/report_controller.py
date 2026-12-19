from datetime import timedelta

from sqlalchemy import func

from src.config import settings
from src.database import db
from src.models.category import Category
from src.models.task import Task
from src.models.user import User
from src.utils.helpers import calculate_percentage, utcnow


def _contagem_por(coluna):
    return dict(db.session.query(coluna, func.count(Task.id)).group_by(coluna).all())


def resumo():
    agora = utcnow()
    sete_dias_atras = agora - timedelta(days=7)

    por_status = _contagem_por(Task.status)
    por_prioridade = _contagem_por(Task.priority)

    overdue_tasks = (
        Task.query.filter(
            Task.due_date.isnot(None),
            Task.due_date < agora,
            Task.status.notin_(["done", "cancelled"]),
        ).all()
    )

    # Produtividade por usuário em uma query agregada (sem N+1).
    produtividade = (
        db.session.query(
            User.id,
            User.name,
            func.count(Task.id),
            func.sum(func.coalesce(Task.status == "done", 0)),
        )
        .outerjoin(Task, Task.user_id == User.id)
        .group_by(User.id)
        .all()
    )
    user_stats = [
        {
            "user_id": user_id,
            "user_name": name,
            "total_tasks": total,
            "completed_tasks": int(completed or 0),
            "completion_rate": calculate_percentage(int(completed or 0), total),
        }
        for user_id, name, total, completed in produtividade
    ]

    return {
        "generated_at": str(agora),
        "overview": {
            "total_tasks": Task.query.count(),
            "total_users": User.query.count(),
            "total_categories": Category.query.count(),
        },
        "tasks_by_status": {
            status: por_status.get(status, 0) for status in settings.VALID_STATUSES
        },
        "tasks_by_priority": {
            "critical": por_prioridade.get(1, 0),
            "high": por_prioridade.get(2, 0),
            "medium": por_prioridade.get(3, 0),
            "low": por_prioridade.get(4, 0),
            "minimal": por_prioridade.get(5, 0),
        },
        "overdue": {
            "count": len(overdue_tasks),
            "tasks": [
                {
                    "id": t.id,
                    "title": t.title,
                    "due_date": str(t.due_date),
                    "days_overdue": (agora - t.due_date).days,
                }
                for t in overdue_tasks
            ],
        },
        "recent_activity": {
            "tasks_created_last_7_days": Task.query.filter(
                Task.created_at >= sete_dias_atras
            ).count(),
            "tasks_completed_last_7_days": Task.query.filter(
                Task.status == "done", Task.updated_at >= sete_dias_atras
            ).count(),
        },
        "user_productivity": user_stats,
    }, 200


def relatorio_do_usuario(user_id):
    user = db.session.get(User, user_id)
    if not user:
        return {"error": "Usuário não encontrado"}, 404

    tasks = Task.query.filter_by(user_id=user_id).all()
    por_status = {status: 0 for status in settings.VALID_STATUSES}
    overdue = 0
    high_priority = 0
    for task in tasks:
        if task.status in por_status:
            por_status[task.status] += 1
        if task.priority <= 2:
            high_priority += 1
        if task.is_overdue():
            overdue += 1

    total = len(tasks)
    return {
        "user": {"id": user.id, "name": user.name, "email": user.email},
        "statistics": {
            "total_tasks": total,
            "done": por_status["done"],
            "pending": por_status["pending"],
            "in_progress": por_status["in_progress"],
            "cancelled": por_status["cancelled"],
            "overdue": overdue,
            "high_priority": high_priority,
            "completion_rate": calculate_percentage(por_status["done"], total),
        },
    }, 200


def listar_categorias():
    categorias = (
        db.session.query(Category, func.count(Task.id))
        .outerjoin(Task, Task.category_id == Category.id)
        .group_by(Category.id)
        .all()
    )
    result = []
    for categoria, task_count in categorias:
        data = categoria.to_dict()
        data["task_count"] = task_count
        result.append(data)
    return result, 200


def criar_categoria(dados):
    if not dados:
        return {"error": "Dados inválidos"}, 400
    if not dados.get("name"):
        return {"error": "Nome é obrigatório"}, 400
    categoria = Category(
        name=dados["name"],
        description=dados.get("description", ""),
        color=dados.get("color", settings.DEFAULT_COLOR),
    )
    db.session.add(categoria)
    db.session.commit()
    return categoria.to_dict(), 201


def atualizar_categoria(cat_id, dados):
    categoria = db.session.get(Category, cat_id)
    if not categoria:
        return {"error": "Categoria não encontrada"}, 404
    dados = dados or {}
    for campo in ("name", "description", "color"):
        if campo in dados:
            setattr(categoria, campo, dados[campo])
    db.session.commit()
    return categoria.to_dict(), 200


def deletar_categoria(cat_id):
    categoria = db.session.get(Category, cat_id)
    if not categoria:
        return {"error": "Categoria não encontrada"}, 404
    db.session.delete(categoria)
    db.session.commit()
    return {"message": "Categoria deletada"}, 200
