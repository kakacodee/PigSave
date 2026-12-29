import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "pig_save.db")


def conectar_banco():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def inicializar_banco():
    conn = None
    try:
        conn = conectar_banco()
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS roadmap_financeiro (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                resumo_simples TEXT NOT NULL,
                categoria TEXT NOT NULL,
                ordem INTEGER NOT NULL,
                concluida INTEGER NOT NULL DEFAULT 0,
                data_conclusao TEXT
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS perguntas_roadmap (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                licao_id INTEGER NOT NULL,
                enunciado TEXT NOT NULL,
                opcao_a TEXT NOT NULL,
                opcao_b TEXT NOT NULL,
                opcao_c TEXT NOT NULL,
                opcao_d TEXT NOT NULL,
                correta TEXT NOT NULL,
                explicacao TEXT NOT NULL,
                FOREIGN KEY (licao_id) REFERENCES roadmap_financeiro(id)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS movimentacoes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tipo TEXT NOT NULL,
                valor REAL NOT NULL,
                categoria TEXT NOT NULL,
                descricao TEXT,
                data TEXT NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS anotacoes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                conteudo TEXT NOT NULL,
                data_criacao TEXT NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS investimentos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                tipo TEXT NOT NULL,
                valor_aportado REAL NOT NULL,
                valor_atual REAL NOT NULL,
                taxa_juros REAL NOT NULL DEFAULT 0,
                data_aporte TEXT NOT NULL,
                observacao TEXT
            )
        """)

        conn.commit()
    except sqlite3.Error as erro:
        print(f"Erro ao inicializar banco de dados: {erro}")
        raise
    finally:
        if conn:
            conn.close()


def popular_roadmap_inicial():
    conn = None
    try:
        conn = conectar_banco()
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM roadmap_financeiro")
        if cursor.fetchone()[0] > 0:
            return

        licoes = [
            (
                "Conheça o básico do orçamento",
                "Aprenda a dividir seu dinheiro em entradas e saídas para saber para onde ele vai.",
                "Orçamento",
                1,
                0,
            ),
            (
                "Estabeleça metas financeiras",
                "Defina objetivos claros com prazo e valor para manter o foco ao poupar.",
                "Metas",
                2,
                0,
            ),
            (
                "Aprenda a poupar",
                "Descubra como criar uma reserva de emergência antes de assumir riscos.",
                "Poupança",
                3,
                0,
            ),
            (
                "Aprenda a investir",
                "Entenda a diferença básica entre renda fixa, renda variável e seus riscos.",
                "Investimentos",
                4,
                0,
            ),
            (
                "Crie um orçamento mensal",
                "Organize seus gastos do mês para gastar menos do que ganha e guardar a diferença.",
                "Orçamento",
                5,
                0,
            ),
        ]

        cursor.executemany(
            """
            INSERT INTO roadmap_financeiro (titulo, resumo_simples, categoria, ordem, concluida)
            VALUES (?, ?, ?, ?, ?)
            """,
            licoes,
        )

        # Busca os IDs reais criados para manter a chave estrangeira íntegra
        cursor.execute("SELECT ordem, id FROM roadmap_financeiro ORDER BY ordem")
        ids_por_ordem = dict(cursor.fetchall())

        perguntas = [
            (
                ids_por_ordem[1],
                "Qual é o primeiro passo para montar um orçamento?",
                "Mapear tudo o que entra e sai",
                "Gastar primeiro e anotar depois",
                "Parar de pagar contas fixas",
                "Investir sem ter controle dos gastos",
                "A",
                "Sem saber quanto entra e quanto sai, não há como planejar o dinheiro.",
            ),
            (
                ids_por_ordem[2],
                "Qual é a principal diferença entre metas de curto e longo prazo?",
                "Não existe diferença entre elas",
                "O horizonte de tempo e o tipo de objetivo",
                "Metas de longo prazo nunca exigem dinheiro",
                "Metas de curto prazo sempre duram mais de 10 anos",
                "B",
                "Metas de curto prazo são para meses ou poucos anos; as de longo prazo costumam levar vários anos.",
            ),
            (
                ids_por_ordem[3],
                "Qual é o principal papel de uma reserva de emergência?",
                "Gastar em compras por impulso",
                "Substituir o salário para sempre",
                "Cobrir imprevistos sem precisar se endividar",
                "Apostar em ativos muito arriscados",
                "C",
                "A reserva protege você contra imprevistos como perda de renda ou despesas médicas.",
            ),
            (
                ids_por_ordem[4],
                "Qual característica define melhor o investimento em ações?",
                "Retorno fixo e garantido todo mês",
                "Renda variável com possibilidade de ganho e perda",
                "Impossibilidade de perder valor",
                "Isenção total de riscos de mercado",
                "B",
                "Ações oscilam conforme o mercado: podem valorizar bem, mas também cair no curto prazo.",
            ),
            (
                ids_por_ordem[5],
                "Qual é o objetivo principal de um orçamento mensal?",
                "Gastar o máximo possível todo mês",
                "Gastar menos do que ganha e poupar a diferença",
                "Zerar a conta bancária no fim do mês",
                "Aumentar os gastos no cartão de crédito",
                "B",
                "Viver abaixo do que ganha é o que permite formar reserva e investir com consistência.",
            ),
        ]

        cursor.executemany(
            """
            INSERT INTO perguntas_roadmap (
                licao_id, enunciado, opcao_a, opcao_b, opcao_c, opcao_d, correta, explicacao
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            perguntas,
        )

        conn.commit()
    except sqlite3.Error as erro:
        print(f"Erro ao popular roadmap inicial: {erro}")
        raise
    finally:
        if conn:
            conn.close()


if __name__ == "__main__":
    inicializar_banco()
    popular_roadmap_inicial()
    print("Banco de dados inicializado e populado com sucesso!")