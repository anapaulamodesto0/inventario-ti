import os
import sqlite3
from pathlib import Path
from datetime import datetime
from werkzeug.security import generate_password_hash

# Localizacao do banco de dados
BASE_DIR = Path(__file__).resolve().parent
BANCO = BASE_DIR / "inventario.db"

# Credenciais configuradas no Render
LOGIN = os.environ.get("ADMIN_LOGIN", "admin.ti")
SENHA = os.environ.get("ADMIN_PASSWORD")

if not SENHA:
    raise RuntimeError(
        "Configure a variavel ADMIN_PASSWORD."
    )

conexao = sqlite3.connect(BANCO)

try:
    conexao.execute("PRAGMA foreign_keys = ON")

    conexao.executescript("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id_usuario INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            login TEXT NOT NULL UNIQUE,
            senha_hash TEXT NOT NULL,
            administrador INTEGER NOT NULL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS setores (
            id_setor INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL UNIQUE
        );

        CREATE TABLE IF NOT EXISTS responsaveis (
            id_responsavel INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            setor TEXT NOT NULL,
            id_setor INTEGER,
            FOREIGN KEY (id_setor)
                REFERENCES setores(id_setor)
        );

        CREATE TABLE IF NOT EXISTS equipamentos (
            id_equipamento INTEGER PRIMARY KEY AUTOINCREMENT,
            patrimonio TEXT NOT NULL UNIQUE,
            tipo TEXT NOT NULL,
            modelo TEXT NOT NULL,
            numero_serie TEXT,
            id_responsavel INTEGER,
            id_usuario INTEGER NOT NULL,
            observacoes TEXT,
            data_cadastro TEXT,
            FOREIGN KEY (id_responsavel)
                REFERENCES responsaveis(id_responsavel),
            FOREIGN KEY (id_usuario)
                REFERENCES usuarios(id_usuario)
        );
    """)

    # Criar administrador
    conexao.execute("""
        INSERT INTO usuarios (
            nome, login, senha_hash, administrador
        )
        VALUES (?, ?, ?, 1)
        ON CONFLICT(login) DO UPDATE SET
            senha_hash = excluded.senha_hash,
            administrador = 1
    """, (
        "Administrador de Demonstracao",
        LOGIN,
        generate_password_hash(SENHA)
    ))

    # Identificar administrador
    id_usuario = conexao.execute("""
        SELECT id_usuario FROM usuarios
        WHERE login = ?
    """, (LOGIN,)).fetchone()[0]

    # Cadastrar setores ficticios
    setores = [
        "Tecnologia da Informacao",
        "Administrativo",
        "Financeiro",
        "Comercial",
        "Operacional"
    ]

    conexao.executemany("""
        INSERT OR IGNORE INTO setores (nome)
        VALUES (?)
    """, [(setor,) for setor in setores])

    # Cadastrar responsaveis ficticios
    responsaveis = [
        ("Colaborador Teste 01", "Tecnologia da Informacao"),
        ("Colaborador Teste 02", "Administrativo"),
        ("Colaborador Teste 03", "Financeiro")
    ]

    for nome, setor in responsaveis:
        id_setor = conexao.execute("""
            SELECT id_setor FROM setores
            WHERE nome = ?
        """, (setor,)).fetchone()[0]

        conexao.execute("""
            INSERT INTO responsaveis (
                nome, setor, id_setor
            )
            SELECT ?, ?, ?
            WHERE NOT EXISTS (
                SELECT 1 FROM responsaveis
                WHERE nome = ? AND id_setor = ?
            )
        """, (nome, setor, id_setor, nome, id_setor))

    # Equipamentos ficticios para demonstracao
    equipamentos = [
        ("DEMO-001", "Notebook", "Dell Latitude",
         "SERIE-001", "Colaborador Teste 01"),
        ("DEMO-002", "Monitor", "LG 24 polegadas",
         "SERIE-002", "Colaborador Teste 02"),
        ("DEMO-003", "Desktop", "Dell OptiPlex",
         "SERIE-003", "Colaborador Teste 03"),
        ("DEMO-004", "Impressora", "HP LaserJet",
         "SERIE-004", "Colaborador Teste 02"),
        ("DEMO-005", "Switch", "TP-Link 24 portas",
         "SERIE-005", "Colaborador Teste 01")
    ]

    data = datetime.now().strftime("%d/%m/%Y %H:%M")

    for patrimonio, tipo, modelo, serie, nome in equipamentos:
        id_responsavel = conexao.execute("""
            SELECT id_responsavel
            FROM responsaveis
            WHERE nome = ?
        """, (nome,)).fetchone()[0]

        conexao.execute("""
            INSERT OR IGNORE INTO equipamentos (
                patrimonio,
                tipo,
                modelo,
                numero_serie,
                id_responsavel,
                id_usuario,
                observacoes,
                data_cadastro
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            patrimonio,
            tipo,
            modelo,
            serie,
            id_responsavel,
            id_usuario,
            "Registro ficticio para demonstracao academica.",
            data
        ))

    conexao.commit()
    print("Banco inicializado com sucesso!")

except Exception:
    conexao.rollback()
    raise

finally:
    conexao.close()
