                try:
                    conexao.execute(
                        "INSERT INTO setores (nome) VALUES (?)",
                        (nome,)
                    )

                    conexao.commit()
                    sucesso = "Setor cadastrado com sucesso."

                except sqlite3.IntegrityError:
                    conexao.rollback()
                    erro = "Este setor ja esta cadastrado."

    return render_template(
        "setores.html",
        setores=listar_setores(),
        erro=erro,
        sucesso=sucesso
    )


# ==================================================
# ADMINISTRACAO DE RESPONSAVEIS
# ==================================================

@app.route(
    "/admin/responsaveis",
    methods=["GET", "POST"]
)
@admin_obrigatorio
def cadastrar_responsavel():
    erro = None
    sucesso = None

    if request.method == "POST":
        nome = request.form.get("nome", "").strip()

        id_setor = request.form.get(
            "id_setor", ""
        ).strip()

        if not nome:
            erro = "Informe o nome do responsavel."

        elif len(nome) > 150:
            erro = "O nome deve ter ate 150 caracteres."

        elif not id_setor.isdigit():
            erro = "Selecione um setor valido."

        else:
            setor = buscar_um(
                """
                SELECT id_setor, nome
                FROM setores
                WHERE id_setor = ?
                """,
                (int(id_setor),)
            )

            if not setor:
                erro = "O setor selecionado nao existe."

            else:
                with closing(conectar_banco()) as conexao:
                    try:
                        conexao.execute(
                            """
                            INSERT INTO responsaveis (
                                nome,
                                setor,
                                id_setor
                            )
                            VALUES (?, ?, ?)
                            """,
                            (
                                nome,
                                setor["nome"],
                                setor["id_setor"]
                            )
                        )

                        conexao.commit()
                        sucesso = (
                            "Responsavel cadastrado com sucesso."
                        )

                    except sqlite3.IntegrityError:
                        conexao.rollback()
                        erro = (
                            "Nao foi possivel cadastrar "
                            "o responsavel."
                        )

    return render_template(
        "responsaveis.html",
        setores=listar_setores(),
        responsaveis=listar_responsaveis(),
        erro=erro,
        sucesso=sucesso
    )


# ==================================================
# INICIALIZACAO
# ==================================================

if __name__ == "__main__":
    app.run(debug=True)
