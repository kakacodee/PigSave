import sqlite3
from database import conectar_banco


# =========================
# ROADMAP E QUIZ
# =========================
def listar_licoes():
    conn = None
    try:
        conn = conectar_banco()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM roadmap_financeiro ORDER BY ordem")
        return cursor.fetchall()
    except sqlite3.Error as erro:
        print(f"Erro ao listar lições: {erro}")
        return []
    finally:
        if conn:
            conn.close()


def progresso_roadmap():
    conn = None
    try:
        conn = conectar_banco()
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT
                SUM(CASE WHEN concluida = 1 THEN 1 ELSE 0 END),
                COUNT(*)
            FROM roadmap_financeiro
            """
        )
        concluidas, total = cursor.fetchone()
        return (concluidas or 0, total or 0)
    except sqlite3.Error as erro:
        print(f"Erro ao calcular progresso do roadmap: {erro}")
        return (0, 0)
    finally:
        if conn:
            conn.close()


def marcar_licao_concluida(id_licao):
    conn = None
    try:
        conn = conectar_banco()
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE roadmap_financeiro
            SET concluida = 1, data_conclusao = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (id_licao,),
        )
        conn.commit()
    except sqlite3.Error as erro:
        print(f"Erro ao marcar lição como concluída: {erro}")
        raise
    finally:
        if conn:
            conn.close()


def buscar_pergunta_da_licao(licao_id):
    conn = None
    try:
        conn = conectar_banco()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM perguntas_roadmap WHERE licao_id = ?",
            (licao_id,),
        )
        return cursor.fetchone()
    except sqlite3.Error as erro:
        print(f"Erro ao buscar pergunta da lição: {erro}")
        return None
    finally:
        if conn:
            conn.close()


# =========================
# MOVIMENTAÇÕES (CAIXA)
# =========================
def adicionar_movimentacao(tipo, valor, categoria, descricao, data):
    if tipo not in ("entrada", "saida"):
        raise ValueError("O tipo deve ser 'entrada' ou 'saida'.")
    if valor <= 0:
        raise ValueError("O valor deve ser maior que zero.")

    conn = None
    try:
        conn = conectar_banco()
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO movimentacoes (tipo, valor, categoria, descricao, data)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                tipo,
                valor,
                (categoria or "").strip() or "Geral",
                (descricao or "").strip(),
                (data or "").strip(),
            ),
        )
        conn.commit()
    except sqlite3.Error as erro:
        print(f"Erro ao adicionar movimentação: {erro}")
        raise
    finally:
        if conn:
            conn.close()


def listar_movimentacoes():
    conn = None
    try:
        conn = conectar_banco()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM movimentacoes ORDER BY data DESC, id DESC")
        return cursor.fetchall()
    except sqlite3.Error as erro:
        print(f"Erro ao listar movimentações: {erro}")
        return []
    finally:
        if conn:
            conn.close()


def excluir_movimentacao(id_mov):
    conn = None
    try:
        conn = conectar_banco()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM movimentacoes WHERE id = ?", (id_mov,))
        conn.commit()
    except sqlite3.Error as erro:
        print(f"Erro ao excluir movimentação: {erro}")
        raise
    finally:
        if conn:
            conn.close()


def calcular_resumo_financeiro():
    conn = None
    try:
        conn = conectar_banco()
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT
                SUM(CASE WHEN tipo = 'entrada' THEN valor ELSE 0 END),
                SUM(CASE WHEN tipo = 'saida' THEN valor ELSE 0 END)
            FROM movimentacoes
            """
        )
        entradas, saidas = cursor.fetchone()
        entradas = entradas or 0.0
        saidas = saidas or 0.0
        return {
            "total_entradas": entradas,
            "total_saidas": saidas,
            "saldo": entradas - saidas,
        }
    except sqlite3.Error as erro:
        print(f"Erro ao calcular resumo financeiro: {erro}")
        return {"total_entradas": 0.0, "total_saidas": 0.0, "saldo": 0.0}
    finally:
        if conn:
            conn.close()


# =========================
# ANOTAÇÕES
# =========================
def adicionar_anotacao(titulo, conteudo):
    if not titulo or not titulo.strip():
        raise ValueError("O título da anotação não pode ficar vazio.")

    conn = None
    try:
        conn = conectar_banco()
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO anotacoes (titulo, conteudo, data_criacao)
            VALUES (?, ?, CURRENT_TIMESTAMP)
            """,
            (titulo.strip(), (conteudo or "").strip()),
        )
        conn.commit()
    except sqlite3.Error as erro:
        print(f"Erro ao adicionar anotação: {erro}")
        raise
    finally:
        if conn:
            conn.close()


def listar_anotacoes():
    conn = None
    try:
        conn = conectar_banco()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM anotacoes ORDER BY data_criacao DESC, id DESC")
        return cursor.fetchall()
    except sqlite3.Error as erro:
        print(f"Erro ao listar anotações: {erro}")
        return []
    finally:
        if conn:
            conn.close()


def excluir_anotacao(id_anot):
    conn = None
    try:
        conn = conectar_banco()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM anotacoes WHERE id = ?", (id_anot,))
        conn.commit()
    except sqlite3.Error as erro:
        print(f"Erro ao excluir anotação: {erro}")
        raise
    finally:
        if conn:
            conn.close()


# =========================
# INVESTIMENTOS
# =========================
def adicionar_investimento(
    nome, tipo, valor_aportado, valor_atual, taxa_juros, data_aporte, observacao
):
    if not nome or not nome.strip():
        raise ValueError("O nome do investimento não pode ficar vazio.")
    if valor_aportado <= 0 or valor_atual < 0 or taxa_juros < 0:
        raise ValueError(
            "Informe valores válidos (aporte > 0, atual >= 0 e taxa de juros >= 0)."
        )

    conn = None
    try:
        conn = conectar_banco()
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO investimentos (
                nome, tipo, valor_aportado, valor_atual, taxa_juros, data_aporte, observacao
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                nome.strip(),
                (tipo or "").strip() or "Geral",
                valor_aportado,
                valor_atual,
                taxa_juros,
                (data_aporte or "").strip(),
                (observacao or "").strip(),
            ),
        )
        conn.commit()
    except sqlite3.Error as erro:
        print(f"Erro ao adicionar investimento: {erro}")
        raise
    finally:
        if conn:
            conn.close()


def listar_investimentos():
    conn = None
    try:
        conn = conectar_banco()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM investimentos ORDER BY data_aporte DESC, id DESC")
        return cursor.fetchall()
    except sqlite3.Error as erro:
        print(f"Erro ao listar investimentos: {erro}")
        return []
    finally:
        if conn:
            conn.close()


def excluir_investimento(id_inv):
    conn = None
    try:
        conn = conectar_banco()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM investimentos WHERE id = ?", (id_inv,))
        conn.commit()
    except sqlite3.Error as erro:
        print(f"Erro ao excluir investimento: {erro}")
        raise
    finally:
        if conn:
            conn.close()