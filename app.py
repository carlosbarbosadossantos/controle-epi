import pandas as pd
import os
import sqlite3

from datetime import datetime

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    jsonify,
    flash,
    send_file
)

app = Flask(__name__)

app.secret_key = "controle_epi_secret_key"

# ================================
# BANCO SQLITE
# ================================

def conectar():

    conn = sqlite3.connect("controle_epi.db")

    # permite acessar colunas pelo nome
    conn.row_factory = sqlite3.Row

    return conn

# ===================== ROTAS =====================

@app.route("/")
def home():
    return redirect(url_for("cadastrar_page"))

# ---------- CADASTRAR EPI ----------
@app.route("/cadastrar", methods=["GET", "POST"])
def cadastrar_page():
    if request.method == "POST":
        try:
            nome = request.form["nome"]
            ca = request.form["ca"]
            quantidade = int(request.form["quantidade"])

            if quantidade <= 0:
                flash("Quantidade deve ser maior que zero.")
                return redirect(url_for("cadastrar_page"))

            conn = conectar()
            cursor = conn.cursor()

            cursor.execute(
                "INSERT INTO epis (nome, ca, quantidade) VALUES (%s, %s, %s)",
                (nome, ca, quantidade)
            )

            conn.commit()
            flash("EPI cadastrado com sucesso!")

        except Exception as e:
            print("Erro ao cadastrar:", e)
            flash("Erro ao cadastrar EPI.")
        finally:
            if conn:
                conn.close()

        

    return render_template("cadastrar.html", mostrar_pesquisa=False)

# ---------- TABELA EPIs ----------
@app.route("/tabela_epis")
def tabela_epis():
    termo = request.args.get("q", "")

    conn = conectar()
    cursor = conn.cursor(dictionary=True)

    try:
        if termo:
            cursor.execute("""
                SELECT * FROM epis
                WHERE nome LIKE %s OR ca LIKE %s
            """, (f"%{termo}%", f"%{termo}%"))
        else:
            cursor.execute("SELECT * FROM epis")

        epis = cursor.fetchall()

    except Exception as e:
        print("Erro ao buscar EPIs:", e)
        epis = []

    finally:
        conn.close()

    return render_template(
        "tabela_epis.html",
        epis=epis,
        mostrar_pesquisa=True
    )

# ---------- RETIRADA ----------
@app.route("/retirada")
def retirada_page():

    conn = conectar()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT id, nome, ca
        FROM epis
    """)

    epis = cursor.fetchall()

    conn.close()

    return render_template(
        "retirada.html",
        epis=epis
    )

@app.route("/retirar", methods=["POST"])
def retirar():

    conn = None

    try:

        funcionario_id = int(request.form["funcionario_id"])
        epi_id = int(request.form["epi_id"])

        descricao = request.form.get("descricao", "")
        quantidade = int(request.form["quantidade"])

        assinatura = request.form["assinatura"]

        if quantidade <= 0:
            return "Quantidade inválida"

        conn = conectar()
        cursor = conn.cursor(dictionary=True)

        # VERIFICA ESTOQUE
        cursor.execute(
            "SELECT quantidade FROM epis WHERE id = %s",
            (epi_id,)
        )

        resultado = cursor.fetchone()

        if not resultado:
            return "EPI não encontrado"

        estoque = resultado["quantidade"]

        if quantidade > estoque:
            return "Estoque insuficiente"

        # BAIXA ESTOQUE
        cursor.execute(
            "UPDATE epis SET quantidade = quantidade - %s WHERE id = %s",
            (quantidade, epi_id)
        )

        # SALVA RETIRADA
        cursor.execute("""
            INSERT INTO retiradas (
                funcionario_id,
                epi_id,
                descricao,
                quantidade,
                assinatura
            )
            VALUES (%s, %s, %s, %s, %s)
        """, (

            funcionario_id,
            epi_id,
            descricao,
            quantidade,
            assinatura

        ))

        conn.commit()

        return redirect(url_for("retirada_page"))

    except Exception as e:

        import traceback
        traceback.print_exc()

        return f"Erro ao realizar retirada: {e}"

    finally:

        if conn:
            conn.close()

# ---------- AUTOCOMPLETE ----------
@app.route("/buscar_funcionarios")
def buscar_funcionarios():
    termo = request.args.get("q", "")

    conn = conectar()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT id, nome, matricula
        FROM funcionarios
        WHERE nome LIKE %s
        LIMIT 10
    """, (f"%{termo}%",))

    funcionarios = cursor.fetchall()
    conn.close()

    return jsonify(funcionarios)

# ---------- HISTÓRICO ----------
@app.route("/historico")
def historico():

    conn = conectar()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""

        SELECT

            funcionarios.nome AS funcionario,
            funcionarios.matricula,
            funcionarios.setor,
            funcionarios.area,

            epis.nome AS epi,
            epis.ca,

            retiradas.quantidade,
            retiradas.descricao,
            retiradas.data,
            retiradas.assinatura

        FROM retiradas

        JOIN epis
            ON epis.id = retiradas.epi_id

        JOIN funcionarios
            ON funcionarios.id = retiradas.funcionario_id

        ORDER BY retiradas.id DESC

        LIMIT 20

    """)

    retiradas = cursor.fetchall()

    conn.close()

    return render_template(
        "historico.html",
        retiradas=retiradas,
        mostrar_pesquisa=False
    )

# ---------- INSIGHTS ----------
@app.route("/insights")

def insights():
    conn = conectar()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT COUNT(*) AS total FROM epis")
    total_epis = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS total FROM retiradas")
    total_retiradas = cursor.fetchone()["total"]

    cursor.execute("SELECT SUM(quantidade) AS total FROM retiradas")
    total_itens = cursor.fetchone()["total"] or 0

    cursor.execute("SELECT nome, quantidade FROM epis")
    estoque = cursor.fetchall()

    estoque_labels = [e["nome"] for e in estoque]
    estoque_valores = [e["quantidade"] for e in estoque]

    cursor.execute("""
        SELECT epis.nome, SUM(retiradas.quantidade) AS total
        FROM retiradas
        JOIN epis ON epis.id = retiradas.epi_id
        GROUP BY epis.nome
    """)

    retiradas = cursor.fetchall()

    retirada_labels = [r["nome"] for r in retiradas]
    retirada_valores = [r["total"] for r in retiradas]

    conn.close()

    estoque_alertas = list(zip(estoque_labels, estoque_valores))


    return render_template(
        "insights.html",
        total_epis=total_epis,
        total_retiradas=total_retiradas,
        total_itens_retirados=total_itens,
        estoque_labels=estoque_labels,
        estoque_valores=estoque_valores,
        retirada_labels=retirada_labels,
        retirada_valores=retirada_valores,
         estoque_alertas=estoque_alertas,
        mostrar_pesquisa=False
    )

# ---------- DELETAR ----------
@app.route("/deletar_epi/<int:epi_id>", methods=["POST"])
def deletar_epi(epi_id):
    conn = conectar()
    cursor = conn.cursor()

    try:
        cursor.execute("DELETE FROM retiradas WHERE epi_id = %s", (epi_id,))
        cursor.execute("DELETE FROM epis WHERE id = %s", (epi_id,))
        conn.commit()
    except Exception as e:
        print("Erro ao deletar:", e)
    finally:
        conn.close()

    return redirect(url_for("tabela_epis"))

# ---------- BUSCAR EPIs ----------
@app.route("/buscar_epis")
def buscar_epis():
    termo = request.args.get("q", "")

    conn = conectar()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT id, nome, ca
        FROM epis
        WHERE nome LIKE %s OR ca LIKE %s
        LIMIT 10
    """, (f"%{termo}%", f"%{termo}%"))

    epis = cursor.fetchall()
    conn.close()

    return jsonify(epis)

# ---------- HISTORICO individual ---------
@app.route("/historico_individual", methods=["GET", "POST"])
def historico_individual():

    funcionario = None
    historico = []

    if request.method == "POST":

        nome = request.form.get("nome")

        conn = conectar()
        cursor = conn.cursor(dictionary=True)

        # BUSCA FUNCIONÁRIO
        cursor.execute("""

            SELECT *
            FROM funcionarios

            WHERE nome LIKE %s

            LIMIT 1

        """, (f"%{nome}%",))

        funcionario = cursor.fetchone()

        # SE ENCONTROU
        if funcionario:

            cursor.execute("""

                SELECT

                    epis.nome AS epi_nome,
                    epis.ca,

                    retiradas.quantidade,
                    retiradas.descricao,
                    retiradas.data,
                    retiradas.assinatura

                FROM retiradas

                JOIN epis
                    ON retiradas.epi_id = epis.id

                WHERE retiradas.funcionario_id = %s

                ORDER BY retiradas.id DESC

            """, (funcionario["id"],))

            historico = cursor.fetchall()

        conn.close()

    return render_template(
        "historico_individual.html",
        funcionario=funcionario,
        historico=historico
    )
# ---------- IMPORTAR EXCEL ----------
@app.route("/importar", methods=["GET", "POST"])
def importar_excel():

    if request.method == "POST":

        if "arquivo" not in request.files:
            flash("Nenhum arquivo enviado.")
            return redirect(request.url)

        arquivo = request.files["arquivo"]

        if arquivo.filename == "":
            flash("Nenhum arquivo selecionado.")
            return redirect(request.url)

        if not arquivo.filename.endswith(".xlsx"):
            flash("Envie um arquivo Excel (.xlsx)")
            return redirect(request.url)

        try:
            df = pd.read_excel(arquivo)

            conn = conectar()
            cursor = conn.cursor()

            for _, row in df.iterrows():

                cursor.execute("""
                    INSERT INTO epis (
                        nome,
                        ca,
                        quantidade,
                        preco,
                        codigo_compra,
                        lote,
                        data_compra,
                        data_validade
                    )
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
                """, (

                    row["nome_epi"],
                    row["ca"],
                    int(row["quantidade"]),
                    float(row["preco"]),
                    row["codigo_compra"],
                    row["lote"],
                    row["data_compra"],
                    row["data_validade"]

                ))

            conn.commit()
            conn.close()

            flash("Importação realizada com sucesso!")

        except Exception as e:
            print("Erro ao importar:", e)
            flash("Erro ao importar arquivo.")

    return render_template("importar.html")
    
    # ---------- EXPORTAR EXCEL ----------
@app.route("/exportar")
def exportar_excel():
    try:
        conn = conectar()
        df = pd.read_sql("SELECT nome, ca, quantidade FROM epis", conn)
        conn.close()

        caminho = "epis_exportados.xlsx"
        df.to_excel(caminho, index=False)

        return send_file(
            caminho,
            as_attachment=True
        )

    except Exception as e:
        print("Erro ao exportar:", e)
        flash("Erro ao exportar arquivo.")
        return redirect(url_for("tabela_epis"))
    
# ===================== START =====================
if __name__ == "__main__":
    app.run(debug=True)
