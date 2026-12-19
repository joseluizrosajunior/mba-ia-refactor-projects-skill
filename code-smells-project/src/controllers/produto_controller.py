from src.config import settings
from src.models import produto_model


def _validar(dados):
    """Validação única de produto, usada em criar e atualizar."""
    if not dados:
        return "Dados inválidos"
    if "nome" not in dados:
        return "Nome é obrigatório"
    if "preco" not in dados:
        return "Preço é obrigatório"
    if "estoque" not in dados:
        return "Estoque é obrigatório"
    if dados["preco"] < 0:
        return "Preço não pode ser negativo"
    if dados["estoque"] < 0:
        return "Estoque não pode ser negativo"
    if len(dados["nome"]) < settings.NOME_PRODUTO_MIN:
        return "Nome muito curto"
    if len(dados["nome"]) > settings.NOME_PRODUTO_MAX:
        return "Nome muito longo"
    categoria = dados.get("categoria", "geral")
    if categoria not in settings.CATEGORIAS_VALIDAS:
        return f"Categoria inválida. Válidas: {settings.CATEGORIAS_VALIDAS}"
    return None


def _campos(dados):
    return (
        dados["nome"],
        dados.get("descricao", ""),
        dados["preco"],
        dados["estoque"],
        dados.get("categoria", "geral"),
    )


def listar():
    return {"dados": produto_model.listar(), "sucesso": True}, 200


def buscar(produto_id):
    produto = produto_model.buscar_por_id(produto_id)
    if not produto:
        return {"erro": "Produto não encontrado", "sucesso": False}, 404
    return {"dados": produto, "sucesso": True}, 200


def buscar_por_filtros(args):
    preco_min = args.get("preco_min")
    preco_max = args.get("preco_max")
    resultados = produto_model.buscar(
        args.get("q", ""),
        args.get("categoria"),
        float(preco_min) if preco_min else None,
        float(preco_max) if preco_max else None,
    )
    return {"dados": resultados, "total": len(resultados), "sucesso": True}, 200


def criar(dados):
    erro = _validar(dados)
    if erro:
        return {"erro": erro}, 400
    produto_id = produto_model.criar(*_campos(dados))
    return {"dados": {"id": produto_id}, "sucesso": True, "mensagem": "Produto criado"}, 201


def atualizar(produto_id, dados):
    if not produto_model.buscar_por_id(produto_id):
        return {"erro": "Produto não encontrado"}, 404
    erro = _validar(dados)
    if erro:
        return {"erro": erro}, 400
    produto_model.atualizar(produto_id, *_campos(dados))
    return {"sucesso": True, "mensagem": "Produto atualizado"}, 200


def deletar(produto_id):
    if not produto_model.buscar_por_id(produto_id):
        return {"erro": "Produto não encontrado"}, 404
    produto_model.deletar(produto_id)
    return {"sucesso": True, "mensagem": "Produto deletado"}, 200
