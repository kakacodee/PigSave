import datetime
import flet as ft
from database import inicializar_banco, popular_roadmap_inicial
from services import (
    listar_licoes,
    progresso_roadmap,
    marcar_licao_concluida,
    buscar_pergunta_da_licao,
    adicionar_movimentacao,
    listar_movimentacoes,
    excluir_movimentacao,
    calcular_resumo_financeiro,
    adicionar_anotacao,
    listar_anotacoes,
    excluir_anotacao,
    adicionar_investimento,
    listar_investimentos,
    excluir_investimento,
)

# Paleta minimalista
COR_FUNDO = "#1E1F1E"
COR_CARD = "#2A2C2A"
COR_DESTAQUE = "#F5D042"
COR_TEXTO = "#F2F2F0"
COR_TEXTO_SEC = "#9A9E99"
COR_TEXTO_ESCURO = "#1E1E1E"
COR_VERDE = "#4CAF50"
COR_VERMELHO = "#E53935"
COR_BOTAO_NEUTRO = "#3A3D3A"


def validar_data_iso(data_str: str) -> str:
    texto = (data_str or "").strip()
    if not texto:
        return datetime.date.today().isoformat()
    datetime.date.fromisoformat(texto)  # dispara ValueError se inválida
    return texto


def botao_plano(texto, on_click, bg=COR_BOTAO_NEUTRO, fg=COR_TEXTO, expand=False, height=38, tamanho=13, bold=True):
    return ft.Container(
        content=ft.Text(
            texto,
            color=fg,
            size=tamanho,
            weight=ft.FontWeight.BOLD if bold else ft.FontWeight.NORMAL,
            no_wrap=False,
        ),
        bgcolor=bg,
        border_radius=8,
        padding=ft.Padding.symmetric(horizontal=12, vertical=8),
        height=height,
        alignment=ft.Alignment.CENTER,
        expand=expand,
        on_click=on_click,
    )


def campo_texto(label, value="", multiline=False, min_lines=1, max_lines=1, keyboard_type=None):
    return ft.TextField(
        label=label,
        value=value,
        multiline=multiline,
        min_lines=min_lines,
        max_lines=max_lines,
        keyboard_type=keyboard_type,
        bgcolor=COR_FUNDO,
        color=COR_TEXTO,
        border_color=COR_BOTAO_NEUTRO,
        focused_border_color=COR_DESTAQUE,
        label_style=ft.TextStyle(color=COR_TEXTO_SEC, size=12),
        text_size=13,
        border_radius=8,
        dense=True,
    )


def main(page: ft.Page):
    inicializar_banco()
    popular_roadmap_inicial()

    page.title = "Pig Save"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = COR_FUNDO
    page.padding = 0
    page.window.width = 420
    page.window.height = 740
    page.window.min_width = 360
    page.window.min_height = 640

    estado = {
        "aba": "trilha",
        "licao_aberta_id": None,
        "feedback_quiz": {},  # licao_id -> (mensagem, cor)
        "form_caixa": False,
        "form_notas": False,
        "form_investir": False,
    }

    progresso_header = ft.Text("0/0", color=COR_TEXTO_SEC, size=13)
    conteudo = ft.Container(expand=True, padding=ft.Padding.symmetric(horizontal=14, vertical=4))
    footer_row = ft.Row(spacing=6)

    def atualizar_header():
        concluidas, total = progresso_roadmap()
        progresso_header.value = f"{concluidas}/{total}"

    # =========================
    # 1. TRILHA (COM QUIZ)
    # =========================
    def construir_trilha():
        licoes = listar_licoes()
        concluidas, total = progresso_roadmap()
        fracao = (concluidas / total) if total > 0 else 0

        lista = ft.ListView(expand=True, spacing=8)

        def alternar_licao(licao_id):
            estado["licao_aberta_id"] = None if estado["licao_aberta_id"] == licao_id else licao_id
            render()

        def responder_quiz(licao_id, letra, correta, explicacao):
            if letra == correta:
                marcar_licao_concluida(licao_id)
                estado["feedback_quiz"][licao_id] = (f"Correto. {explicacao}", COR_VERDE)
            else:
                estado["feedback_quiz"][licao_id] = (f"Tente novamente. {explicacao}", COR_VERMELHO)
            render()

        for licao in licoes:
            licao_id, titulo, resumo, categoria, ordem, concluida, _ = licao
            aberta = estado["licao_aberta_id"] == licao_id

            cor_badge = COR_DESTAQUE if concluida else COR_BOTAO_NEUTRO
            cor_txt_badge = COR_TEXTO_ESCURO if concluida else COR_TEXTO

            cabecalho_card = ft.Row(
                controls=[
                    ft.Container(
                        content=ft.Text(str(ordem), color=cor_txt_badge, weight=ft.FontWeight.BOLD, size=13),
                        width=36,
                        height=36,
                        bgcolor=cor_badge,
                        border_radius=8,
                        alignment=ft.Alignment.CENTER,
                        on_click=lambda e, lid=licao_id: alternar_licao(lid),
                    ),
                    ft.Column(
                        controls=[
                            ft.Text(titulo, color=COR_TEXTO, size=13, weight=ft.FontWeight.BOLD),
                            ft.Text(
                                "Concluída" if concluida else categoria,
                                color=COR_DESTAQUE if concluida else COR_TEXTO_SEC,
                                size=11,
                            ),
                        ],
                        spacing=2,
                        expand=True,
                    ),
                    botao_plano(
                        "Fechar" if aberta else "Abrir",
                        on_click=lambda e, lid=licao_id: alternar_licao(lid),
                        bg=COR_BOTAO_NEUTRO,
                        height=30,
                        tamanho=11,
                        bold=False,
                    ),
                ],
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=10,
            )

            itens_card = [cabecalho_card]

            if aberta:
                itens_quiz = [
                    ft.Text(resumo, color=COR_TEXTO_SEC, size=12),
                ]
                pergunta = buscar_pergunta_da_licao(licao_id)
                if pergunta:
                    _, _, enunciado, op_a, op_b, op_c, op_d, correta, explicacao = pergunta
                    itens_quiz.append(
                        ft.Text(enunciado, color=COR_TEXTO, size=13, weight=ft.FontWeight.BOLD)
                    )
                    for letra, txt in [("A", op_a), ("B", op_b), ("C", op_c), ("D", op_d)]:
                        itens_quiz.append(
                            ft.Container(
                                content=ft.Text(f"{letra}) {txt}", color=COR_TEXTO, size=12),
                                bgcolor=COR_BOTAO_NEUTRO,
                                border_radius=6,
                                padding=ft.Padding.symmetric(horizontal=10, vertical=9),
                                on_click=lambda e, lt=letra, lid=licao_id, c=correta, exp=explicacao: responder_quiz(
                                    lid, lt, c, exp
                                ),
                            )
                        )

                    if licao_id in estado["feedback_quiz"]:
                        msg, cor_fb = estado["feedback_quiz"][licao_id]
                        itens_quiz.append(ft.Text(msg, color=cor_fb, size=12))

                itens_card.append(
                    ft.Container(
                        content=ft.Column(controls=itens_quiz, spacing=8),
                        bgcolor=COR_FUNDO,
                        border_radius=8,
                        padding=12,
                    )
                )

            lista.controls.append(
                ft.Container(
                    content=ft.Column(controls=itens_card, spacing=10),
                    bgcolor=COR_CARD,
                    border_radius=8,
                    padding=12,
                )
            )

        return ft.Column(
            expand=True,
            spacing=8,
            controls=[
                ft.Text(f"Progresso: {int(fracao * 100)}%", color=COR_TEXTO_SEC, size=12),
                ft.ProgressBar(value=fracao, height=6, color=COR_DESTAQUE, bgcolor=COR_CARD, border_radius=4),
                lista,
            ],
        )

    # =========================
    # 2. CAIXA (MOVIMENTAÇÕES)
    # =========================
    def construir_caixa():
        resumo = calcular_resumo_financeiro()

        def card_resumo(titulo, valor, cor):
            return ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text(titulo, color=COR_TEXTO_SEC, size=11),
                        ft.Text(f"R$ {valor:.2f}", color=cor, size=13, weight=ft.FontWeight.BOLD),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=2,
                ),
                bgcolor=COR_CARD,
                border_radius=8,
                padding=ft.Padding.symmetric(vertical=8, horizontal=4),
                expand=True,
            )

        def toggle_form(e):
            estado["form_caixa"] = not estado["form_caixa"]
            render()

        controles = [
            ft.Row(
                controls=[
                    card_resumo("Entradas", resumo["total_entradas"], COR_VERDE),
                    card_resumo("Saídas", resumo["total_saidas"], COR_VERMELHO),
                    card_resumo("Saldo", resumo["saldo"], COR_DESTAQUE),
                ],
                spacing=6,
            ),
            botao_plano(
                "Fechar" if estado["form_caixa"] else "+ Novo",
                on_click=toggle_form,
                bg=COR_DESTAQUE,
                fg=COR_TEXTO_ESCURO,
                height=38,
            ),
        ]

        if estado["form_caixa"]:
            tipo_dd = ft.Dropdown(
                label="Tipo",
                value="entrada",
                options=[
                    ft.dropdown.Option("entrada", "Entrada"),
                    ft.dropdown.Option("saida", "Saída"),
                ],
                bgcolor=COR_FUNDO,
                color=COR_TEXTO,
                border_color=COR_BOTAO_NEUTRO,
                focused_border_color=COR_DESTAQUE,
                border_radius=8,
                dense=True,
            )
            tf_valor = campo_texto("Valor (ex: 120.50)", keyboard_type=ft.KeyboardType.NUMBER)
            tf_cat = campo_texto("Categoria")
            tf_desc = campo_texto("Descrição (opcional)")
            tf_data = campo_texto("Data (YYYY-MM-DD)", value=datetime.date.today().isoformat())
            lbl_erro = ft.Text("", color=COR_VERMELHO, size=11)

            def salvar(e):
                try:
                    valor = float((tf_valor.value or "").replace(",", "."))
                    data_ok = validar_data_iso(tf_data.value)
                    adicionar_movimentacao(
                        tipo_dd.value or "entrada",
                        valor,
                        tf_cat.value or "",
                        tf_desc.value or "",
                        data_ok,
                    )
                    estado["form_caixa"] = False
                    render()
                except ValueError as err:
                    msg = str(err)
                    if "isoformat" in msg or "month" in msg or "day" in msg:
                        lbl_erro.value = "Use uma data válida no formato YYYY-MM-DD."
                    elif "valor" in msg.lower():
                        lbl_erro.value = msg
                    else:
                        lbl_erro.value = "Informe um valor numérico válido."
                    page.update()

            controles.append(
                ft.Container(
                    content=ft.Column(
                        controls=[
                            tipo_dd,
                            tf_valor,
                            tf_cat,
                            tf_desc,
                            tf_data,
                            lbl_erro,
                            botao_plano("Salvar", on_click=salvar, bg=COR_DESTAQUE, fg=COR_TEXTO_ESCURO),
                        ],
                        spacing=8,
                    ),
                    bgcolor=COR_CARD,
                    border_radius=8,
                    padding=12,
                )
            )

        lista = ft.ListView(expand=True, spacing=6)
        for mov_id, tipo, valor, categoria, descricao, data in listar_movimentacoes():
            cor = COR_VERDE if tipo == "entrada" else COR_VERMELHO
            sinal = "+" if tipo == "entrada" else "-"
            sub = f"{data} • {descricao}" if descricao else data

            def excluir(e, i=mov_id):
                excluir_movimentacao(i)
                render()

            lista.controls.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Column(
                                controls=[
                                    ft.Text(categoria, color=COR_TEXTO, size=13, weight=ft.FontWeight.BOLD),
                                    ft.Text(sub, color=COR_TEXTO_SEC, size=11),
                                ],
                                spacing=2,
                                expand=True,
                            ),
                            ft.Column(
                                controls=[
                                    ft.Text(f"{sinal} R$ {valor:.2f}", color=cor, size=13, weight=ft.FontWeight.BOLD),
                                    botao_plano(
                                        "Excluir",
                                        on_click=excluir,
                                        bg=COR_BOTAO_NEUTRO,
                                        height=26,
                                        tamanho=11,
                                        bold=False,
                                    ),
                                ],
                                horizontal_alignment=ft.CrossAxisAlignment.END,
                                spacing=4,
                            ),
                        ],
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    bgcolor=COR_CARD,
                    border_radius=8,
                    padding=10,
                )
            )

        controles.append(lista)
        return ft.Column(expand=True, spacing=8, controls=controles)

    # =========================
    # 3. NOTAS
    # =========================
    def construir_notas():
        def toggle_form(e):
            estado["form_notas"] = not estado["form_notas"]
            render()

        controles = [
            botao_plano(
                "Fechar" if estado["form_notas"] else "+ Novo",
                on_click=toggle_form,
                bg=COR_DESTAQUE,
                fg=COR_TEXTO_ESCURO,
                height=38,
            ),
        ]

        if estado["form_notas"]:
            tf_titulo = campo_texto("Título")
            tf_conteudo = campo_texto("Conteúdo", multiline=True, min_lines=3, max_lines=5)
            lbl_erro = ft.Text("", color=COR_VERMELHO, size=11)

            def salvar(e):
                try:
                    adicionar_anotacao(tf_titulo.value or "", tf_conteudo.value or "")
                    estado["form_notas"] = False
                    render()
                except ValueError as err:
                    lbl_erro.value = str(err)
                    page.update()

            controles.append(
                ft.Container(
                    content=ft.Column(
                        controls=[
                            tf_titulo,
                            tf_conteudo,
                            lbl_erro,
                            botao_plano("Salvar", on_click=salvar, bg=COR_DESTAQUE, fg=COR_TEXTO_ESCURO),
                        ],
                        spacing=8,
                    ),
                    bgcolor=COR_CARD,
                    border_radius=8,
                    padding=12,
                )
            )

        lista = ft.ListView(expand=True, spacing=6)
        for anot_id, titulo, texto, _ in listar_anotacoes():
            def excluir(e, i=anot_id):
                excluir_anotacao(i)
                render()

            lista.controls.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Column(
                                controls=[
                                    ft.Text(titulo, color=COR_TEXTO, size=13, weight=ft.FontWeight.BOLD),
                                    ft.Text(texto, color=COR_TEXTO_SEC, size=12),
                                ],
                                spacing=2,
                                expand=True,
                            ),
                            botao_plano(
                                "Excluir",
                                on_click=excluir,
                                bg=COR_BOTAO_NEUTRO,
                                height=26,
                                tamanho=11,
                                bold=False,
                            ),
                        ],
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    bgcolor=COR_CARD,
                    border_radius=8,
                    padding=10,
                )
            )

        controles.append(lista)
        return ft.Column(expand=True, spacing=8, controls=controles)

    # =========================
    # 4. INVESTIR
    # =========================
    def construir_investir():
        def toggle_form(e):
            estado["form_investir"] = not estado["form_investir"]
            render()

        controles = [
            botao_plano(
                "Fechar" if estado["form_investir"] else "+ Novo",
                on_click=toggle_form,
                bg=COR_DESTAQUE,
                fg=COR_TEXTO_ESCURO,
                height=38,
            ),
        ]

        if estado["form_investir"]:
            tf_nome = campo_texto("Nome (ex: Tesouro Selic)")
            tf_tipo = campo_texto("Tipo (ex: Renda Fixa)")
            tf_aportado = campo_texto("Valor aportado", keyboard_type=ft.KeyboardType.NUMBER)
            tf_atual = campo_texto("Valor atual", keyboard_type=ft.KeyboardType.NUMBER)
            tf_juros = campo_texto("Taxa de juros % a.a. (ex: 10.5)", keyboard_type=ft.KeyboardType.NUMBER)
            tf_data = campo_texto("Data aporte (YYYY-MM-DD)", value=datetime.date.today().isoformat())
            tf_obs = campo_texto("Observação (opcional)")
            lbl_erro = ft.Text("", color=COR_VERMELHO, size=11)

            def salvar(e):
                try:
                    aportado = float((tf_aportado.value or "").replace(",", "."))
                    atual = float((tf_atual.value or "").replace(",", "."))
                    juros_txt = (tf_juros.value or "").strip().replace(",", ".")
                    juros = float(juros_txt) if juros_txt else 0.0
                    data_ok = validar_data_iso(tf_data.value)

                    adicionar_investimento(
                        tf_nome.value or "",
                        tf_tipo.value or "",
                        aportado,
                        atual,
                        juros,
                        data_ok,
                        tf_obs.value or "",
                    )
                    estado["form_investir"] = False
                    render()
                except ValueError as err:
                    msg = str(err)
                    if "isoformat" in msg or "month" in msg or "day" in msg:
                        lbl_erro.value = "Use uma data válida no formato YYYY-MM-DD."
                    elif any(p in msg.lower() for p in ("nome", "valores", "aporte")):
                        lbl_erro.value = msg
                    else:
                        lbl_erro.value = "Informe números válidos para aporte, atual e juros."
                    page.update()

            controles.append(
                ft.Container(
                    content=ft.Column(
                        controls=[
                            tf_nome,
                            tf_tipo,
                            tf_aportado,
                            tf_atual,
                            tf_juros,
                            tf_data,
                            tf_obs,
                            lbl_erro,
                            botao_plano("Salvar", on_click=salvar, bg=COR_DESTAQUE, fg=COR_TEXTO_ESCURO),
                        ],
                        spacing=7,
                    ),
                    bgcolor=COR_CARD,
                    border_radius=8,
                    padding=12,
                )
            )

        lista = ft.ListView(expand=True, spacing=6)
        for inv_id, nome, tipo, aportado, atual, taxa_juros, _, obs in listar_investimentos():
            rent = atual - aportado
            cor = COR_VERDE if rent >= 0 else COR_VERMELHO
            detalhes = f"Aporte: R$ {aportado:.2f} | Atual: R$ {atual:.2f} | {taxa_juros:.2f}% a.a."
            if obs:
                detalhes += f"\n{obs}"

            def excluir(e, i=inv_id):
                excluir_investimento(i)
                render()

            lista.controls.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Column(
                                controls=[
                                    ft.Text(f"{nome} ({tipo})", color=COR_TEXTO, size=13, weight=ft.FontWeight.BOLD),
                                    ft.Text(detalhes, color=COR_TEXTO_SEC, size=11),
                                ],
                                spacing=2,
                                expand=True,
                            ),
                            ft.Column(
                                controls=[
                                    ft.Text(
                                        f"{'+' if rent >= 0 else ''}R$ {rent:.2f}",
                                        color=cor,
                                        size=13,
                                        weight=ft.FontWeight.BOLD,
                                    ),
                                    botao_plano(
                                        "Excluir",
                                        on_click=excluir,
                                        bg=COR_BOTAO_NEUTRO,
                                        height=26,
                                        tamanho=11,
                                        bold=False,
                                    ),
                                ],
                                horizontal_alignment=ft.CrossAxisAlignment.END,
                                spacing=4,
                            ),
                        ],
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    bgcolor=COR_CARD,
                    border_radius=8,
                    padding=10,
                )
            )

        controles.append(lista)
        return ft.Column(expand=True, spacing=8, controls=controles)

    # =========================
    # NAVEGAÇÃO E RENDER
    # =========================
    abas = [
        ("trilha", "Trilha"),
        ("caixa", "Caixa"),
        ("notas", "Notas"),
        ("investir", "Investir"),
    ]

    def ir_para(chave):
        estado["aba"] = chave
        render()

    def render():
        atualizar_header()

        footer_row.controls = [
            botao_plano(
                label,
                on_click=lambda e, c=chave: ir_para(c),
                bg=COR_DESTAQUE if estado["aba"] == chave else "transparent",
                fg=COR_TEXTO_ESCURO if estado["aba"] == chave else COR_TEXTO_SEC,
                expand=True,
                height=38,
                tamanho=12,
            )
            for chave, label in abas
        ]

        if estado["aba"] == "trilha":
            conteudo.content = construir_trilha()
        elif estado["aba"] == "caixa":
            conteudo.content = construir_caixa()
        elif estado["aba"] == "notas":
            conteudo.content = construir_notas()
        elif estado["aba"] == "investir":
            conteudo.content = construir_investir()

        page.update()

    header = ft.Container(
        content=ft.Row(
            controls=[
                ft.Text("PIG SAVE", color=COR_TEXTO, size=16, weight=ft.FontWeight.BOLD),
                progresso_header,
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        ),
        padding=ft.Padding.only(left=16, right=16, top=14, bottom=8),
    )

    footer = ft.Container(
        content=footer_row,
        bgcolor=COR_CARD,
        border_radius=10,
        margin=ft.Margin.only(left=14, right=14, top=8, bottom=14),
        padding=4,
    )

    page.add(
        ft.SafeArea(
            content=ft.Column(
                expand=True,
                spacing=0,
                controls=[header, conteudo, footer],
            ),
            expand=True,
        )
    )

    render()


ft.run(main)