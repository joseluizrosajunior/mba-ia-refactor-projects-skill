import logging

from sqlalchemy import func
from sqlalchemy.orm import joinedload

from src.config import settings
from src.database import db
from src.models.task import Task
from src.models.user import User
from src.utils.helpers import validate_email

logger = logging.getLogger(__name__)


def _validar_usuario(dados, parcial=False):
    if not parcial or "name" in dados:
        if not dados.get("name"):
            return "Nome é obrigatório"
    if not parcial or "email" in dados:
        if not dados.get("email"):
            return "Email é obrigatório"
        if not validate_email(dados["email"]):
            return "Email inválido"
    if not parcial or "password" in dados:
        if not dados.get("password"):
            return "Senha é obrigatória"
        if len(dados["password"]) < settings.MIN_PASSWORD_LENGTH:
            return (
                "Senha deve ter no mínimo "
                f"{settings.MIN_PASSWORD_LENGTH} caracteres"
            )
    if "role" in dados and dados["role"] not in settings.VALID_ROLES:
        return "Role inválido"
    return None


def listar():
    users = (
        db.session.query(User, func.count(Task.id))
        .outerjoin(Task, Task.user_id == User.id)
        .group_by(User.id)
        .all()
    )
    result = []
    for user, task_count in users:
        data = user.to_dict()
        data["task_count"] = task_count
        result.append(data)
    return result, 200


def buscar(user_id):
    user = db.session.get(User, user_id)
    if not user:
        return {"error": "Usuário não encontrado"}, 404
    data = user.to_dict()
    tasks = Task.query.filter_by(user_id=user_id).all()
    data["tasks"] = [t.to_dict() for t in tasks]
    return data, 200


def criar(dados):
    if not dados:
        return {"error": "Dados inválidos"}, 400
    erro = _validar_usuario(dados)
    if erro:
        return {"error": erro}, 400
    if User.query.filter_by(email=dados["email"]).first():
        return {"error": "Email já cadastrado"}, 409

    user = User(
        name=dados["name"],
        email=dados["email"],
        role=dados.get("role", "user"),
    )
    user.set_password(dados["password"])
    db.session.add(user)
    db.session.commit()
    logger.info("Usuário criado: %s - %s", user.id, user.name)
    return user.to_dict(), 201


def atualizar(user_id, dados):
    user = db.session.get(User, user_id)
    if not user:
        return {"error": "Usuário não encontrado"}, 404
    if not dados:
        return {"error": "Dados inválidos"}, 400
    erro = _validar_usuario(dados, parcial=True)
    if erro:
        # Mensagem histórica do endpoint para senha curta.
        if erro.startswith("Senha deve"):
            erro = "Senha muito curta"
        return {"error": erro}, 400
    if "email" in dados:
        existing = User.query.filter_by(email=dados["email"]).first()
        if existing and existing.id != user_id:
            return {"error": "Email já cadastrado"}, 409
        user.email = dados["email"]
    if "name" in dados:
        user.name = dados["name"]
    if "password" in dados:
        user.set_password(dados["password"])
    if "role" in dados:
        user.role = dados["role"]
    if "active" in dados:
        user.active = dados["active"]
    db.session.commit()
    return user.to_dict(), 200


def deletar(user_id):
    user = db.session.get(User, user_id)
    if not user:
        return {"error": "Usuário não encontrado"}, 404
    Task.query.filter_by(user_id=user_id).delete()
    db.session.delete(user)
    db.session.commit()
    logger.info("Usuário deletado: %s", user_id)
    return {"message": "Usuário deletado com sucesso"}, 200


def tarefas_do_usuario(user_id):
    user = db.session.get(User, user_id)
    if not user:
        return {"error": "Usuário não encontrado"}, 404
    tasks = Task.query.filter_by(user_id=user_id).all()
    result = []
    for task in tasks:
        data = task.to_dict()
        # Contrato histórico deste endpoint: sem user_id/category_id/tags.
        for campo in ("user_id", "category_id", "tags", "updated_at"):
            data.pop(campo, None)
        result.append(data)
    return result, 200


def login(dados):
    if not dados:
        return {"error": "Dados inválidos"}, 400
    email = dados.get("email")
    password = dados.get("password")
    if not email or not password:
        return {"error": "Email e senha são obrigatórios"}, 400
    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return {"error": "Credenciais inválidas"}, 401
    if not user.active:
        return {"error": "Usuário inativo"}, 403
    return {
        "message": "Login realizado com sucesso",
        "user": user.to_dict(),
        # Token provisório mantido por compatibilidade de contrato;
        # autenticação real (JWT) é etapa própria, registrada na auditoria.
        "token": f"fake-jwt-token-{user.id}",
    }, 200
