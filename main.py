import datetime
import customtkinter as ctk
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

# Tema e paleta minimalista
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

COR_FUNDO = "#1E1F1E"
COR_CARD = "#2A2C2A"
COR_DESTAQUE = "#F5D042"
COR_DESTAQUE_HOVER = "#E0BC2E"
COR_TEXTO = "#F2F2F0"
COR_TEXTO_SEC = "#9A9E99"
COR_TEXTO_ESCURO = "#1E1E1E"
COR_VERDE = "#4CAF50"
COR_VERMELHO = "#E53935"
COR_BOTAO_NEUTRO = "#3A3D3A"
COR_BOTAO_HOVER = "#4A4E4A"

inicializar_banco()
popular_roadmap_inicial()

app = ctk.CTk()
app.title("Pig Save")
app.geometry("420x700")
app.minsize(360, 640)
app.configure(fg_color=COR_FUNDO)

# Apenas a linha central (row=1) cresce ao redimensionar
app.grid_columnconfigure(0, weight=1)
app.grid_rowconfigure(1, weight=1)

# =========================
# HEADER MINIMALISTA
# =========================
header_frame = ctk.CTkFrame(app, fg_color=COR_FUNDO, corner_radius=0)
header_frame.grid(row=0, column=0, sticky="ew", padx=16, pady=(14, 8))
header_frame.grid_columnconfigure(0, weight=1)

ctk.CTkLabel(
    header_frame,
    text="PIG SAVE",
    text_color=COR_TEXTO,
    font=("Helvetica", 16, "bold"),
    anchor="w",
).grid(row=0, column=0, sticky="w")

progresso_header_label = ctk.CTkLabel(
    header_frame,
    text="0/0",
    text_color=COR_TEXTO_SEC,
    font=("Helvetica", 13),
    anchor="e",
)
progresso_header_label.grid(row=0, column=1, sticky="e")

# =========================
# ÁREA CENTRAL
# =========================
content_frame = ctk.CTkFrame(app, fg_color=COR_FUNDO, corner_radius=0)
content_frame.grid(row=1, column=0, sticky="nsew", padx=14, pady=4)
content_frame.grid_columnconfigure(0, weight=1)
content_frame.grid_rowconfigure(0, weight=1)

# =========================
# NAVEGAÇÃO INFERIOR
# =========================
footer_frame = ctk.CTkFrame(app, fg_color=COR_CARD, corner_radius=10)
footer_frame.grid(row=2, column=0, sticky="ew", padx=14, pady=(8, 14))

nav_items = [
    ("trilha", "Trilha"),
    ("caixa", "Caixa"),
    ("notas", "Notas"),
    ("investir", "Investir"),
]
nav_buttons = {}
aba_atual = "trilha"
licao_aberta_id = None


def atualizar_header():
    concluidas, total = progresso_roadmap()
    progresso_header_label.configure(text=f"{concluidas}/{total}")


def destacar_aba(nome_aba):
    for chave, btn in nav_buttons.items():
        if chave == nome_aba:
            btn.configure(
                fg_color=COR_DESTAQUE,
                text_color=COR_TEXTO_ESCURO,
                hover_color=COR_DESTAQUE_HOVER,
            )
        else:
            btn.configure(
                fg_color="transparent",
                text_color=COR_TEXTO_SEC,
                hover_color=COR_BOTAO_NEUTRO,
            )


def render_content(nome_aba):
    global aba_atual
    aba_atual = nome_aba
    destacar_aba(nome_aba)
    atualizar_header()

    for widget in list(content_frame.winfo_children()):
        widget.destroy()

    if nome_aba == "trilha":
        tela_trilha(content_frame)
    elif nome_aba == "caixa":
        tela_caixa(content_frame)
    elif nome_aba == "notas":
        tela_notas(content_frame)
    elif nome_aba == "investir":
        tela_investir(content_frame)


# =========================
# 1. TRILHA (COM QUIZ)
# =========================
def tela_trilha(container):
    global licao_aberta_id
    licoes = listar_licoes()
    concluidas, total = progresso_roadmap()
    fracao = (concluidas / total) if total > 0 else 0

    frame = ctk.CTkFrame(container, fg_color=COR_FUNDO)
    frame.grid(row=0, column=0, sticky="nsew")
    frame.grid_columnconfigure(0, weight=1)
    frame.grid_rowconfigure(2, weight=1)

    ctk.CTkLabel(
        frame,
        text=f"Progresso: {int(fracao * 100)}%",
        text_color=COR_TEXTO_SEC,
        font=("Helvetica", 12),
        anchor="w",
    ).grid(row=0, column=0, sticky="ew", padx=4, pady=(2, 4))

    pbar = ctk.CTkProgressBar(
        frame,
        height=6,
        progress_color=COR_DESTAQUE,
        fg_color=COR_CARD,
    )
    pbar.set(fracao)
    pbar.grid(row=1, column=0, sticky="ew", padx=4, pady=(0, 10))

    scroll = ctk.CTkScrollableFrame(frame, fg_color=COR_FUNDO)
    scroll.grid(row=2, column=0, sticky="nsew")
    scroll.grid_columnconfigure(0, weight=1)

    def abrir_quiz(licao):
        global licao_aberta_id
        licao_aberta_id = licao[0]
        render_content("trilha")

    for idx, licao in enumerate(licoes):
        licao_id, titulo, resumo, categoria, ordem, concluida, _ = licao

        card = ctk.CTkFrame(scroll, fg_color=COR_CARD, corner_radius=8)
        card.grid(row=idx, column=0, sticky="ew", pady=4, padx=2)
        card.grid_columnconfigure(1, weight=1)

        cor_badge = COR_DESTAQUE if concluida else COR_BOTAO_NEUTRO
        cor_txt_badge = COR_TEXTO_ESCURO if concluida else COR_TEXTO

        ctk.CTkButton(
            card,
            text=str(ordem),
            width=36,
            height=36,
            corner_radius=8,
            fg_color=cor_badge,
            hover_color=COR_DESTAQUE_HOVER if concluida else COR_BOTAO_HOVER,
            text_color=cor_txt_badge,
            font=("Helvetica", 13, "bold"),
            command=lambda l=licao: abrir_quiz(l),
        ).grid(row=0, column=0, padx=(10, 8), pady=10, sticky="n")

        info = ctk.CTkFrame(card, fg_color="transparent")
        info.grid(row=0, column=1, sticky="ew", padx=(0, 10), pady=8)
        info.grid_columnconfigure(0, weight=1)

        status_txt = "Concluída" if concluida else categoria
        ctk.CTkLabel(
            info,
            text=titulo,
            text_color=COR_TEXTO,
            font=("Helvetica", 13, "bold"),
            anchor="w",
            wraplength=250,
            justify="left",
        ).grid(row=0, column=0, sticky="ew")

        ctk.CTkLabel(
            info,
            text=status_txt,
            text_color=COR_DESTAQUE if concluida else COR_TEXTO_SEC,
            font=("Helvetica", 11),
            anchor="w",
        ).grid(row=1, column=0, sticky="w")

        ctk.CTkButton(
            card,
            text="Abrir" if licao_aberta_id != licao_id else "Aberta",
            width=62,
            height=28,
            corner_radius=6,
            fg_color=COR_BOTAO_NEUTRO,
            hover_color=COR_BOTAO_HOVER,
            text_color=COR_TEXTO,
            font=("Helvetica", 11),
            command=lambda l=licao: abrir_quiz(l),
        ).grid(row=0, column=2, padx=(0, 10), pady=10, sticky="n")

        # Se for a lição aberta, exibe resumo + quiz logo abaixo dentro do card
        if licao_aberta_id == licao_id:
            quiz_box = ctk.CTkFrame(card, fg_color=COR_FUNDO, corner_radius=8)
            quiz_box.grid(row=1, column=0, columnspan=3, sticky="ew", padx=10, pady=(0, 10))
            quiz_box.grid_columnconfigure(0, weight=1)

            ctk.CTkLabel(
                quiz_box,
                text=resumo,
                text_color=COR_TEXTO_SEC,
                font=("Helvetica", 12),
                wraplength=310,
                justify="left",
                anchor="w",
            ).grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 6))

            pergunta = buscar_pergunta_da_licao(licao_id)
            if pergunta:
                _, _, enunciado, op_a, op_b, op_c, op_d, correta, explicacao = pergunta

                ctk.CTkLabel(
                    quiz_box,
                    text=enunciado,
                    text_color=COR_TEXTO,
                    font=("Helvetica", 13, "bold"),
                    wraplength=310,
                    justify="left",
                    anchor="w",
                ).grid(row=1, column=0, sticky="ew", padx=10, pady=(4, 6))

                feedback_lbl = ctk.CTkLabel(
                    quiz_box,
                    text="",
                    text_color=COR_TEXTO_SEC,
                    font=("Helvetica", 11),
                    wraplength=310,
                    justify="left",
                    anchor="w",
                )
                feedback_lbl.grid(row=6, column=0, sticky="ew", padx=10, pady=(4, 10))

                def responder(letra, cor_certa=correta, exp=explicacao, l_id=licao_id, fb=feedback_lbl):
                    if letra == cor_certa:
                        marcar_licao_concluida(l_id)
                        atualizar_header()
                        fb.configure(
                            text=f"Correto. {exp}",
                            text_color=COR_VERDE,
                        )
                    else:
                        fb.configure(
                            text=f"Tente novamente. {exp}",
                            text_color=COR_VERMELHO,
                        )

                alternativas = [("A", op_a), ("B", op_b), ("C", op_c), ("D", op_d)]
                for i, (letra, texto_op) in enumerate(alternativas, start=2):
                    ctk.CTkButton(
                        quiz_box,
                        text=f"{letra}) {texto_op}",
                        corner_radius=6,
                        fg_color=COR_BOTAO_NEUTRO,
                        hover_color=COR_BOTAO_HOVER,
                        text_color=COR_TEXTO,
                        font=("Helvetica", 12),
                        anchor="w",
                        command=lambda lt=letra: responder(lt),
                    ).grid(row=i, column=0, sticky="ew", padx=10, pady=3)


# =========================
# 2. CAIXA (MOVIMENTAÇÕES)
# =========================
def tela_caixa(container):
    resumo = calcular_resumo_financeiro()

    frame = ctk.CTkFrame(container, fg_color=COR_FUNDO)
    frame.grid(row=0, column=0, sticky="nsew")
    frame.grid_columnconfigure(0, weight=1)
    frame.grid_rowconfigure(3, weight=1)

    # Resumo compacto em 3 colunas
    cards = ctk.CTkFrame(frame, fg_color=COR_FUNDO)
    cards.grid(row=0, column=0, sticky="ew", pady=(0, 8))
    cards.grid_columnconfigure((0, 1, 2), weight=1)

    itens_resumo = [
        ("Entradas", resumo["total_entradas"], COR_VERDE),
        ("Saídas", resumo["total_saidas"], COR_VERMELHO),
        ("Saldo", resumo["saldo"], COR_DESTAQUE),
    ]
    for col, (lbl, val, cor) in enumerate(itens_resumo):
        box = ctk.CTkFrame(cards, fg_color=COR_CARD, corner_radius=8)
        box.grid(row=0, column=col, sticky="ew", padx=3)
        box.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(box, text=lbl, text_color=COR_TEXTO_SEC, font=("Helvetica", 11)).grid(
            row=0, column=0, pady=(6, 0)
        )
        ctk.CTkLabel(
            box, text=f"R$ {val:.2f}", text_color=cor, font=("Helvetica", 13, "bold")
        ).grid(row=1, column=0, pady=(0, 6))

    # Formulário recolhido por padrão
    form = ctk.CTkFrame(frame, fg_color=COR_CARD, corner_radius=8)
    form.grid_columnconfigure(0, weight=1)
    form_visivel = {"aberto": False}

    def toggle_form():
        if form_visivel["aberto"]:
            form.grid_forget()
            btn_novo.configure(text="+ Novo")
            form_visivel["aberto"] = False
        else:
            form.grid(row=2, column=0, sticky="ew", pady=(0, 8))
            btn_novo.configure(text="Fechar")
            form_visivel["aberto"] = True

    btn_novo = ctk.CTkButton(
        frame,
        text="+ Novo",
        height=34,
        corner_radius=8,
        fg_color=COR_DESTAQUE,
        hover_color=COR_DESTAQUE_HOVER,
        text_color=COR_TEXTO_ESCURO,
        font=("Helvetica", 13, "bold"),
        command=toggle_form,
    )
    btn_novo.grid(row=1, column=0, sticky="ew", padx=2, pady=(0, 8))

    tipo_menu = ctk.CTkOptionMenu(
        form,
        values=["entrada", "saida"],
        fg_color=COR_BOTAO_NEUTRO,
        button_color=COR_BOTAO_HOVER,
        text_color=COR_TEXTO,
    )
    tipo_menu.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 4))

    entry_valor = ctk.CTkEntry(form, placeholder_text="Valor (ex: 120.50)")
    entry_valor.grid(row=1, column=0, sticky="ew", padx=10, pady=4)

    entry_categoria = ctk.CTkEntry(form, placeholder_text="Categoria")
    entry_categoria.grid(row=2, column=0, sticky="ew", padx=10, pady=4)

    entry_descricao = ctk.CTkEntry(form, placeholder_text="Descrição (opcional)")
    entry_descricao.grid(row=3, column=0, sticky="ew", padx=10, pady=4)

    entry_data = ctk.CTkEntry(form, placeholder_text="Data (YYYY-MM-DD)")
    entry_data.insert(0, datetime.date.today().isoformat())
    entry_data.grid(row=4, column=0, sticky="ew", padx=10, pady=4)

    feedback = ctk.CTkLabel(form, text="", text_color=COR_VERMELHO, font=("Helvetica", 11))
    feedback.grid(row=5, column=0, padx=10)

    def salvar():
        try:
            valor = float(entry_valor.get().replace(",", "."))
            adicionar_movimentacao(
                tipo_menu.get(),
                valor,
                entry_categoria.get(),
                entry_descricao.get(),
                entry_data.get() or datetime.date.today().isoformat(),
            )
            render_content("caixa")
        except ValueError as erro:
            feedback.configure(
                text=str(erro) if "valor" in str(erro).lower() else "Informe um valor numérico válido."
            )

    ctk.CTkButton(
        form,
        text="Salvar",
        corner_radius=8,
        fg_color=COR_DESTAQUE,
        hover_color=COR_DESTAQUE_HOVER,
        text_color=COR_TEXTO_ESCURO,
        font=("Helvetica", 13, "bold"),
        command=salvar,
    ).grid(row=6, column=0, sticky="ew", padx=10, pady=(2, 10))

    # Lista de movimentações
    scroll = ctk.CTkScrollableFrame(frame, fg_color=COR_FUNDO)
    scroll.grid(row=3, column=0, sticky="nsew")
    scroll.grid_columnconfigure(0, weight=1)

    for idx, mov in enumerate(listar_movimentacoes()):
        mov_id, tipo, valor, categoria, descricao, data = mov
        cor = COR_VERDE if tipo == "entrada" else COR_VERMELHO
        sinal = "+" if tipo == "entrada" else "-"

        card = ctk.CTkFrame(scroll, fg_color=COR_CARD, corner_radius=8)
        card.grid(row=idx, column=0, sticky="ew", pady=3, padx=2)
        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            card,
            text=categoria,
            text_color=COR_TEXTO,
            font=("Helvetica", 13, "bold"),
            anchor="w",
        ).grid(row=0, column=0, sticky="w", padx=10, pady=(8, 0))

        sub = f"{data} • {descricao}" if descricao else data
        ctk.CTkLabel(
            card,
            text=sub,
            text_color=COR_TEXTO_SEC,
            font=("Helvetica", 11),
            anchor="w",
            wraplength=220,
            justify="left",
        ).grid(row=1, column=0, sticky="w", padx=10, pady=(0, 8))

        ctk.CTkLabel(
            card,
            text=f"{sinal} R$ {valor:.2f}",
            text_color=cor,
            font=("Helvetica", 13, "bold"),
        ).grid(row=0, column=1, padx=8, pady=(8, 0), sticky="e")

        ctk.CTkButton(
            card,
            text="Excluir",
            width=58,
            height=24,
            corner_radius=6,
            fg_color=COR_BOTAO_NEUTRO,
            hover_color=COR_VERMELHO,
            text_color=COR_TEXTO,
            font=("Helvetica", 11),
            command=lambda i=mov_id: (excluir_movimentacao(i), render_content("caixa")),
        ).grid(row=1, column=1, padx=8, pady=(2, 8), sticky="e")


# =========================
# 3. NOTAS
# =========================
def tela_notas(container):
    frame = ctk.CTkFrame(container, fg_color=COR_FUNDO)
    frame.grid(row=0, column=0, sticky="nsew")
    frame.grid_columnconfigure(0, weight=1)
    frame.grid_rowconfigure(2, weight=1)

    form = ctk.CTkFrame(frame, fg_color=COR_CARD, corner_radius=8)
    form.grid_columnconfigure(0, weight=1)
    form_visivel = {"aberto": False}

    def toggle_form():
        if form_visivel["aberto"]:
            form.grid_forget()
            btn_novo.configure(text="+ Novo")
            form_visivel["aberto"] = False
        else:
            form.grid(row=1, column=0, sticky="ew", pady=(0, 8))
            btn_novo.configure(text="Fechar")
            form_visivel["aberto"] = True

    btn_novo = ctk.CTkButton(
        frame,
        text="+ Novo",
        height=34,
        corner_radius=8,
        fg_color=COR_DESTAQUE,
        hover_color=COR_DESTAQUE_HOVER,
        text_color=COR_TEXTO_ESCURO,
        font=("Helvetica", 13, "bold"),
        command=toggle_form,
    )
    btn_novo.grid(row=0, column=0, sticky="ew", padx=2, pady=(0, 8))

    entry_titulo = ctk.CTkEntry(form, placeholder_text="Título")
    entry_titulo.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 4))

    ctk.CTkLabel(
        form, text="Conteúdo:", text_color=COR_TEXTO_SEC, font=("Helvetica", 11), anchor="w"
    ).grid(row=1, column=0, sticky="w", padx=10)

    entry_conteudo = ctk.CTkTextbox(form, height=90)
    entry_conteudo.grid(row=2, column=0, sticky="ew", padx=10, pady=(2, 4))

    feedback = ctk.CTkLabel(form, text="", text_color=COR_VERMELHO, font=("Helvetica", 11))
    feedback.grid(row=3, column=0, padx=10)

    def salvar():
        try:
            adicionar_anotacao(
                entry_titulo.get().strip(),
                entry_conteudo.get("1.0", "end-1c").strip(),
            )
            render_content("notas")
        except ValueError as erro:
            feedback.configure(text=str(erro))

    ctk.CTkButton(
        form,
        text="Salvar",
        corner_radius=8,
        fg_color=COR_DESTAQUE,
        hover_color=COR_DESTAQUE_HOVER,
        text_color=COR_TEXTO_ESCURO,
        font=("Helvetica", 13, "bold"),
        command=salvar,
    ).grid(row=4, column=0, sticky="ew", padx=10, pady=(2, 10))

    scroll = ctk.CTkScrollableFrame(frame, fg_color=COR_FUNDO)
    scroll.grid(row=2, column=0, sticky="nsew")
    scroll.grid_columnconfigure(0, weight=1)

    for idx, anot in enumerate(listar_anotacoes()):
        anot_id, titulo, conteudo, data_criacao = anot
        card = ctk.CTkFrame(scroll, fg_color=COR_CARD, corner_radius=8)
        card.grid(row=idx, column=0, sticky="ew", pady=3, padx=2)
        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            card,
            text=titulo,
            text_color=COR_TEXTO,
            font=("Helvetica", 13, "bold"),
            anchor="w",
        ).grid(row=0, column=0, sticky="w", padx=10, pady=(8, 0))

        ctk.CTkLabel(
            card,
            text=conteudo,
            text_color=COR_TEXTO_SEC,
            font=("Helvetica", 12),
            anchor="w",
            wraplength=260,
            justify="left",
        ).grid(row=1, column=0, sticky="w", padx=10, pady=(2, 8))

        ctk.CTkButton(
            card,
            text="Excluir",
            width=58,
            height=24,
            corner_radius=6,
            fg_color=COR_BOTAO_NEUTRO,
            hover_color=COR_VERMELHO,
            text_color=COR_TEXTO,
            font=("Helvetica", 11),
            command=lambda i=anot_id: (excluir_anotacao(i), render_content("notas")),
        ).grid(row=0, column=1, rowspan=2, padx=10, pady=8, sticky="e")


# =========================
# 4. INVESTIR
# =========================
def tela_investir(container):
    frame = ctk.CTkFrame(container, fg_color=COR_FUNDO)
    frame.grid(row=0, column=0, sticky="nsew")
    frame.grid_columnconfigure(0, weight=1)
    frame.grid_rowconfigure(2, weight=1)

    form = ctk.CTkFrame(frame, fg_color=COR_CARD, corner_radius=8)
    form.grid_columnconfigure(0, weight=1)
    form_visivel = {"aberto": False}

    def toggle_form():
        if form_visivel["aberto"]:
            form.grid_forget()
            btn_novo.configure(text="+ Novo")
            form_visivel["aberto"] = False
        else:
            form.grid(row=1, column=0, sticky="ew", pady=(0, 8))
            btn_novo.configure(text="Fechar")
            form_visivel["aberto"] = True

    btn_novo = ctk.CTkButton(
        frame,
        text="+ Novo",
        height=34,
        corner_radius=8,
        fg_color=COR_DESTAQUE,
        hover_color=COR_DESTAQUE_HOVER,
        text_color=COR_TEXTO_ESCURO,
        font=("Helvetica", 13, "bold"),
        command=toggle_form,
    )
    btn_novo.grid(row=0, column=0, sticky="ew", padx=2, pady=(0, 8))

    entry_nome = ctk.CTkEntry(form, placeholder_text="Nome (ex: Tesouro Selic)")
    entry_nome.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 3))

    entry_tipo = ctk.CTkEntry(form, placeholder_text="Tipo (ex: Renda Fixa)")
    entry_tipo.grid(row=1, column=0, sticky="ew", padx=10, pady=3)

    entry_aportado = ctk.CTkEntry(form, placeholder_text="Valor aportado")
    entry_aportado.grid(row=2, column=0, sticky="ew", padx=10, pady=3)

    entry_atual = ctk.CTkEntry(form, placeholder_text="Valor atual")
    entry_atual.grid(row=3, column=0, sticky="ew", padx=10, pady=3)

    entry_juros = ctk.CTkEntry(form, placeholder_text="Taxa de juros % a.a. (ex: 10.5)")
    entry_juros.grid(row=4, column=0, sticky="ew", padx=10, pady=3)

    entry_data = ctk.CTkEntry(form, placeholder_text="Data aporte (YYYY-MM-DD)")
    entry_data.insert(0, datetime.date.today().isoformat())
    entry_data.grid(row=5, column=0, sticky="ew", padx=10, pady=3)

    entry_obs = ctk.CTkEntry(form, placeholder_text="Observação (opcional)")
    entry_obs.grid(row=6, column=0, sticky="ew", padx=10, pady=3)

    feedback = ctk.CTkLabel(form, text="", text_color=COR_VERMELHO, font=("Helvetica", 11))
    feedback.grid(row=7, column=0, padx=10)

    def salvar():
        try:
            aportado = float(entry_aportado.get().replace(",", "."))
            atual = float(entry_atual.get().replace(",", "."))
            juros_txt = entry_juros.get().strip().replace(",", ".")
            juros = float(juros_txt) if juros_txt else 0.0

            adicionar_investimento(
                entry_nome.get().strip(),
                entry_tipo.get().strip(),
                aportado,
                atual,
                juros,
                entry_data.get().strip() or datetime.date.today().isoformat(),
                entry_obs.get().strip(),
            )
            render_content("investir")
        except ValueError as erro:
            msg = str(erro)
            feedback.configure(
                text=msg
                if any(p in msg.lower() for p in ("nome", "valores", "aporte"))
                else "Informe números válidos para aporte, valor atual e juros."
            )

    ctk.CTkButton(
        form,
        text="Salvar",
        corner_radius=8,
        fg_color=COR_DESTAQUE,
        hover_color=COR_DESTAQUE_HOVER,
        text_color=COR_TEXTO_ESCURO,
        font=("Helvetica", 13, "bold"),
        command=salvar,
    ).grid(row=8, column=0, sticky="ew", padx=10, pady=(2, 10))

    scroll = ctk.CTkScrollableFrame(frame, fg_color=COR_FUNDO)
    scroll.grid(row=2, column=0, sticky="nsew")
    scroll.grid_columnconfigure(0, weight=1)

    for idx, inv in enumerate(listar_investimentos()):
        inv_id, nome, tipo, aportado, atual, taxa_juros, data_aporte, obs = inv
        rent = atual - aportado
        cor = COR_VERDE if rent >= 0 else COR_VERMELHO

        card = ctk.CTkFrame(scroll, fg_color=COR_CARD, corner_radius=8)
        card.grid(row=idx, column=0, sticky="ew", pady=3, padx=2)
        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            card,
            text=f"{nome} ({tipo})",
            text_color=COR_TEXTO,
            font=("Helvetica", 13, "bold"),
            anchor="w",
        ).grid(row=0, column=0, sticky="w", padx=10, pady=(8, 0))

        detalhes = f"Aporte: R$ {aportado:.2f} | Atual: R$ {atual:.2f} | {taxa_juros:.2f}% a.a."
        if obs:
            detalhes += f"\n{obs}"
        ctk.CTkLabel(
            card,
            text=detalhes,
            text_color=COR_TEXTO_SEC,
            font=("Helvetica", 11),
            anchor="w",
            wraplength=235,
            justify="left",
        ).grid(row=1, column=0, sticky="w", padx=10, pady=(2, 8))

        ctk.CTkLabel(
            card,
            text=f"{'+' if rent >= 0 else ''}R$ {rent:.2f}",
            text_color=cor,
            font=("Helvetica", 13, "bold"),
        ).grid(row=0, column=1, padx=8, pady=(8, 0), sticky="e")

        ctk.CTkButton(
            card,
            text="Excluir",
            width=58,
            height=24,
            corner_radius=6,
            fg_color=COR_BOTAO_NEUTRO,
            hover_color=COR_VERMELHO,
            text_color=COR_TEXTO,
            font=("Helvetica", 11),
            command=lambda i=inv_id: (excluir_investimento(i), render_content("investir")),
        ).grid(row=1, column=1, padx=8, pady=(2, 8), sticky="e")


# Cria botões da barra inferior (depois de render_content existir)
for col, (chave, texto) in enumerate(nav_items):
    footer_frame.grid_columnconfigure(col, weight=1)
    btn = ctk.CTkButton(
        footer_frame,
        text=texto,
        height=38,
        corner_radius=8,
        fg_color="transparent",
        font=("Helvetica", 12, "bold"),
        command=lambda c=chave: render_content(c),
    )
    btn.grid(row=0, column=col, sticky="ew", padx=4, pady=4)
    nav_buttons[chave] = btn

render_content("trilha")

app.mainloop()