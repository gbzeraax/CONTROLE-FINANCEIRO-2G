# +----------------------------------------------------------+
# |                                                          |
# |    NOME DO PROGRAMA : CONTROLE FINANCEIRO 2G             |
# |    DESCRIÇÃO : SISTEMA DE CONTROLE FINANCEIRO PESSOAL    |
# |    COM LOGIN GRAFICOS E FILTROS POR MÊS/ANO.             |
# |    DESENVOLVEDOR : GABRIEL RIQUEZA                       |
# |    GITHUB : https://github.com/gbzeraax                  |
# |                                                          |
# +----------------------------------------------------------+

# +------------------------------------+
# | APIS E BIBLIOTECAS USADAS AQUI !!! |
# +------------------------------------+

from flask import Flask, render_template, request, redirect, url_for, jsonify, flash
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
import sqlite3
from datetime import datetime


# +------------------------------------+
# | CONSTANTES USADAS EM TODO PROGRAMA |
# +------------------------------------+


BANCO_DE_DADOS = "financas.db"
CHAVE_SECRETA = "financas2g_chave_secreta" 

app = Flask(__name__)
app.secret_key = "financas2g_chave_secreta"



# +----------------------------------------------------------------------------------------------------------------------------------------------+
# | AGORA COMEÇAR TODAS A CONFIGURAÇÕES E ROTAS DO PROGRAMA, COMO LOGIN, REGISTRO, ADICIONAR TRANSAÇÃO, DELETAR, BANCO DE DADOS, GRÁFICOS, ETC.. |
# +----------------------------------------------------------------------------------------------------------------------------------------------+



#  CONFIGURAÇÃO DO LOGIN


login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"  # ROTA DE LOGIN PARA USUÁRIOS NÃO AUTENTICADOS

# MODELO DE USUÁRIO PARA O FLASK-LOGIN
# DEFINE A CLASSE DE USUÁRIO QUE O FLASK-LOGIN VAI USAR PARA GERENCIAR SESSÕES E AUTENTICAÇÃO. ESSA CLASSE PRECISA HERDAR DE UserMixin E IMPLEMENTAR OS ATRIBUTOS NECESSÁRIOS (ID, USUÁRIO, SENHA).

class User(UserMixin):
    def __init__(self, id, usuario, senha):
        self.id      = id
        self.usuario = usuario
        self.senha   = senha

@login_manager.user_loader
def load_user(user_id):
    conn = sqlite3.connect("financas.db")
    conn.row_factory = sqlite3.Row
    u = conn.execute("SELECT * FROM usuarios WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    if u:
        return User(u["id"], u["usuario"], u["senha"])
    return None

# CONEXÃO AUXILIAR COM O BANCO DE DADOS

def init_db():
    conn = sqlite3.connect("financas.db") 
    conn.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario  TEXT    NOT NULL UNIQUE,
            senha    TEXT    NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS transacoes (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            descricao TEXT    NOT NULL,
            valor     REAL    NOT NULL,
            tipo      TEXT    NOT NULL,
            categoria TEXT    NOT NULL,
            data      TEXT    NOT NULL,
            user_id   INTEGER NOT NULL
        )
    """)
    conn.commit()
    conn.close()


# AREA DE AUTENTICAÇÃO ( LOGIN,REGISTRO, LOGOUT )


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        usuario = request.form["usuario"]
        senha   = request.form["senha"]

        conn = sqlite3.connect("financas.db")
        conn.row_factory = sqlite3.Row
        u = conn.execute(
            "SELECT * FROM usuarios WHERE usuario = ? AND senha = ?",
            (usuario, senha)
        ).fetchone()
        conn.close()

        if u:
            user = User(u["id"], u["usuario"], u["senha"])
            login_user(user)
            return redirect(url_for("index"))
        else:
            flash("Usuário ou senha incorretos!")

    return render_template("login.html")


# AREA DE REGISTRO


@app.route("/registro", methods=["GET", "POST"])
def registro():
    if request.method == "POST":
        usuario = request.form["usuario"]
        senha   = request.form["senha"]

        try:
            conn = sqlite3.connect("financas.db")
            conn.execute(
                "INSERT INTO usuarios (usuario, senha) VALUES (?, ?)",
                (usuario, senha)
            )
            conn.commit()
            conn.close()
            flash("Conta criada com sucesso! Faça login.")
            return redirect(url_for("login"))
        except:
            flash("Esse usuário já existe!")

    return render_template("registro.html")


# AREA DE LOGOUT ( SAIR DA CONTA )

@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))


# +-----------------------------------------------------------------+
# | FUNÇÕES AUXILIARES DO BANCO DE DADOS                            |
# +-----------------------------------------------------------------+

def conectar_banco():
    conn = sqlite3.connect(BANCO_DE_DADOS)
    conn.row_factory = sqlite3.Row
    return conn

def buscar_transacoes(conn, user_id, filtro):
    return conn.execute(
        "SELECT * FROM transacoes WHERE user_id = ? AND strftime('%Y-%m', data) = ? ORDER BY data DESC",
        (user_id, filtro)
    ).fetchall()

def calcular_totais(conn, user_id, filtro):
    return conn.execute("""
        SELECT
            COALESCE(SUM(CASE WHEN tipo='ganhos' THEN valor ELSE 0 END), 0) as ganhos,
            COALESCE(SUM(CASE WHEN tipo='gastos' THEN valor ELSE 0 END), 0) as gastos
        FROM transacoes
        WHERE user_id = ? AND strftime('%Y-%m', data) = ?
    """, (user_id, filtro)).fetchone()

def buscar_anos_disponiveis(conn, user_id):
    anos = conn.execute("""
        SELECT DISTINCT strftime('%Y', data) as ano
        FROM transacoes WHERE user_id = ?
        ORDER BY ano DESC
    """, (user_id,)).fetchall()
    lista_anos = [a["ano"] for a in anos]
    if not lista_anos:
        lista_anos = [datetime.now().strftime("%Y")]
    return lista_anos


# PÁGINA PRINCIPAL - RESUMO FINANCEIRO DO MÊS COM FILTROS POR MÊS E ANO, LISTA DE TRANSAÇÕES, GANHOS, GASTOS E SALDO DO MÊS SELECIONADO

@app.route("/")
@login_required
def index():
    conn = conectar_banco()

    # PEGA O FILTRO DA URL OU USA O MÊS E ANO ATUAL COMO PADRÃO.
    mes    = request.args.get("mes", datetime.now().strftime("%m"))
    ano    = request.args.get("ano", datetime.now().strftime("%Y"))
    filtro = f"{ano}-{mes}"

    # BUSCA AS TRANSAÇÕES DO USUÁRIO PARA O MÊS/ANO SELECIONADO, CALCULA GANHOS, GASTOS E SALDO, E TAMBÉM BUSCA OS ANOS DISPONÍVEIS PARA FILTRO.
    transacoes       = buscar_transacoes(conn, current_user.id, filtro)
    totais           = calcular_totais(conn, current_user.id, filtro)
    anos_disponiveis = buscar_anos_disponiveis(conn, current_user.id)

    conn.close()

    # CALCULA O SALDO DO MÊS SUBTRAINDO OS GASTOS DOS GANHOS, E ENTÃO RENDERIZA A PÁGINA PRINCIPAL COM AS TRANSAÇÕES, GANHOS, GASTOS, SALDO, FILTROS DE MÊS/ANO E ANOS DISPONÍVEIS PARA FILTRO.
    ganhos = totais["ganhos"]
    gastos = totais["gastos"]
    saldo  = ganhos - gastos

    return render_template("index.html",
        transacoes=transacoes,
        ganhos=ganhos,
        gastos=gastos,
        saldo=saldo,
        mes=mes,
        ano=ano,
        anos_disponiveis=anos_disponiveis
    )

# GERENCIAMENTO DE TRANSAÇÕES (ADICIONAR, DELETAR, EDITAR)


@app.route("/adicionar", methods=["POST"])
@login_required
def adicionar():
# RECEBER O FORMULARIO E SALVAR COMO UMA NOVA TRANSAÇÃO NO BANCO DE DADOS, ASSOCIADA AO USUÁRIO LOGADO. A DATA DA TRANSAÇÃO VAI SER A DATA ATUAL DO SISTEMA.

    descricao = request.form["descricao"]
    valor     = float(request.form["valor"])
    tipo      = request.form["tipo"]
    categoria = request.form["categoria"]
    data      = datetime.now().strftime("%Y-%m-%d")

    conn = sqlite3.connect("financas.db")
    conn.execute(
        "INSERT INTO transacoes (descricao, valor, tipo, categoria, data, user_id) VALUES (?, ?, ?, ?, ?, ?)",
        (descricao, valor, tipo, categoria, data, current_user.id)
    )
    conn.commit()
    conn.close()
    return redirect(url_for("index"))


# DELETAR TRANSAÇÃO DO BANCO 


@app.route("/deletar/<int:id>")
@login_required
def deletar(id):
    conn = sqlite3.connect("financas.db")
    conn.execute("DELETE FROM transacoes WHERE id = ? AND user_id = ?", (id, current_user.id))
    conn.commit()
    conn.close()
    return redirect(url_for("index"))


# EDITAR TRANSAÇÃO DO BANCO 

@app.route("/editar/<int:id>")
@login_required
def editar(id):
    conn = sqlite3.connect("financas.db")
    conn.row_factory = sqlite3.Row
    transacao = conn.execute(
        "SELECT * FROM transacoes WHERE id = ? AND user_id = ?",
        (id, current_user.id)
    ).fetchone()
    conn.close()
    return render_template("editar.html", transacao=transacao)


# ATUALIZAR TRANSAÇÃO DO BANCO 


@app.route("/atualizar/<int:id>", methods=["POST"])
@login_required
def atualizar(id):
    descricao = request.form["descricao"]
    valor     = float(request.form["valor"])
    tipo      = request.form["tipo"]
    categoria = request.form["categoria"]

    conn = sqlite3.connect("financas.db")
    conn.execute("""
        UPDATE transacoes
        SET descricao=?, valor=?, tipo=?, categoria=?
        WHERE id=? AND user_id=?
    """, (descricao, valor, tipo, categoria, id, current_user.id))
    conn.commit()
    conn.close()
    return redirect(url_for("index"))


# API DOS GRAFICOS - ESSA ROTA VAI SER CHAMADA PELO JAVASCRIPT DO FRONTEND PARA PEGAR OS DADOS DE GANHOS E GASTOS POR CATEGORIA, 
# E ENTÃO EXIBIR O GRÁFICO DE PIZZA COM ESSES DADOS. A API RETORNA UM JSON COM AS CATEGORIAS E OS VALORES DE GANHOS E GASTOS PARA CADA CATEGORIA.

@app.route("/api/grafico")
@login_required
def grafico():

# PEGA O FILTRO DA URL OU USA O MÊS E ANO ATUAL COMO PADRÃO, PARA FILTRAR AS TRANSAÇÕES DO GRÁFICO PELO MÊS/ANO SELECIONADO.

    mes    = request.args.get("mes", datetime.now().strftime("%m"))
    ano    = request.args.get("ano", datetime.now().strftime("%Y"))
    filtro = f"{ano}-{mes}"

    conn = sqlite3.connect("financas.db")
    conn.row_factory = sqlite3.Row
    dados = conn.execute("""
        SELECT categoria,
               SUM(CASE WHEN tipo='ganhos' THEN valor ELSE 0 END) as ganhos,
               SUM(CASE WHEN tipo='gastos' THEN valor ELSE 0 END) as gastos
        FROM transacoes
        WHERE user_id = ?
        GROUP BY categoria
    """, (current_user.id,)).fetchall()

    conn.close()

# LISTA DE RESULTADOS PARA ENVIAR AO JAVA SCRIPT 

    resultado = []
    for d in dados:
        resultado.append({
            "categoria": d["categoria"],
            "ganhos":   d["ganhos"],
            "gastos":   d["gastos"]
        })

    return jsonify(resultado)

# +---------------------------+
# | INICIALIZADOR DE SERVIDOR |
# +---------------------------+

if __name__ == "__main__":
    init_db()
    app.run(debug=True)