import os
import sqlite3

from contextlib import closing
from datetime import datetime
from functools import wraps
from pathlib import Path

from flask import (
    Flask,
    abort,
    redirect,
    render_template,
    request,
    session,
    url_for
)

from werkzeug.security import check_password_hash


# ==================================================
# CONFIGURACAO
# ==================================================

BASE_DIR = Path(__file__).resolve().parent
BANCO = BASE_DIR / "inventario.db"

app = Flask(__name__)

app.secret_key = os.environ.get("SECRET_KEY")

if not app.secret_key:
    raise RuntimeError(
        "Configure a variavel de ambiente SECRET_KEY."
    )

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax"
)


# ==================================================
# BANCO DE DADOS
# ==================================================

def conectar_banco():
    conexao = sqlite3.connect(BANCO)
    conexao.row_factory = sqlite3.Row
    conexao.execute("PRAGMA foreign_keys = ON")
    return conexao


def buscar_todos(sql, parametros=()):
    with closing(conectar_banco()) as conexao:
        return conexao.execute(
            sql, parametros
        ).fetchall()


def buscar_um(sql, parametros=()):
    with closing(conectar_banco()) as conexao:
        return conexao.execute(
            sql, parametros
        ).fetchone()


def listar_setores():
    return buscar_todos(
        "SELECT id_setor, nome FROM setores ORDER BY nome"
    )


def listar_responsaveis():
    return buscar_todos(
        """
        SELECT
            r.id_responsavel,
            r.nome,
            COALESCE(s.nome, r.setor) AS setor
        FROM responsaveis r
        LEFT JOIN setores s
            ON s.id_setor = r.id_setor
        ORDER BY r.nome
        """
    )


# ==================================================
# AUTENTICACAO E PERMISSOES
# ==================================================

def login_obrigatorio(funcao):
    @wraps(funcao)
    def verificar(*args, **kwargs):
