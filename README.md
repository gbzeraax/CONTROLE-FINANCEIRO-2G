# 💰 Controle Financeiro 2G

> Sistema web de controle financeiro pessoal desenvolvido com Python, Flask, SQLite e JavaScript.

---

## 📸 Sobre o Projeto

O **Controle Financeiro 2G** é uma aplicação web completa para gerenciamento de finanças pessoais. O sistema permite que cada usuário cadastre seus ganhos e gastos, visualize gráficos por categoria e filtre as transações por mês e ano — tudo salvo em banco de dados.

---

## ✅ Funcionalidades

- 🔐 **Login e Cadastro** — sistema de autenticação com sessão por usuário
- 💰 **Cards de Resumo** — total de ganhos, gastos e saldo do mês
- ➕ **Adicionar Transações** — com descrição, valor, tipo e categoria
- ✏️ **Editar Transações** — altere qualquer dado de uma transação
- 🗑️ **Apagar Transações** — remova transações com um clique
- 📊 **Gráfico de Barras** — ganhos x gastos por categoria
- 🍕 **Gráfico de Pizza** — distribuição dos gastos por categoria
- 📅 **Filtro por Mês e Ano** — visualize apenas o período desejado
- 🗄️ **Banco de Dados** — cada usuário vê apenas suas próprias transações

---

## 🛠️ Tecnologias Utilizadas

| Tecnologia | Função |
|---|---|
| **Python 3** | Linguagem principal |
| **Flask** | Framework web |
| **Flask-Login** | Sistema de autenticação |
| **SQLite** | Banco de dados |
| **HTML5 + Jinja2** | Templates da interface |
| **CSS3 + Flexbox** | Estilização e layout |
| **JavaScript** | Interatividade |
| **Chart.js** | Gráficos interativos |

---

## 📁 Estrutura do Projeto

```
financas/
├── app.py                  → backend principal (Python/Flask)
├── financas.db             → banco de dados (SQLite)
├── requirements.txt        → bibliotecas necessárias
├── .gitignore              → arquivos ignorados pelo Git
├── templates/
│   ├── index.html          → página principal
│   ├── login.html          → página de login
│   ├── registro.html       → página de cadastro
│   └── editar.html         → página de edição
└── static/
    └── css/
        └── style.css       → estilos (tema preto e azul ciano)
```

---

## 🚀 Como Rodar o Projeto

**1. Clone o repositório**
```bash
git clone https://github.com/gbzeraax/financas.git
cd financas
```

**2. Instale as dependências**
```bash
pip install -r requirements.txt
```

**3. Rode o servidor**
```bash
python app.py
```

**4. Acesse no navegador**
```
http://localhost:5000
```

---

## 👨‍💻 Desenvolvedor

**Gabriel Riqueza**
- GitHub: [@gbzeraax](https://github.com/gbzeraax)

---

## 📄 Licença

Este projeto foi desenvolvido para fins de aprendizado.
