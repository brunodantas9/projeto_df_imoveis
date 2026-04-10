# 🏠 Projeto Ciência de Dados — Imóveis DF

Pipeline completo de extração, armazenamento e visualização de dados do mercado imobiliário de Brasília/DF.

---

## 🛠️ Tecnologias Utilizadas

- **Python 3.14** — linguagem principal
- **FastAPI** — API REST para controle do robô
- **Playwright** — automação do navegador para Web Scraping
- **BeautifulSoup4** — extração de dados do HTML
- **SQLAlchemy** — ORM para comunicação com o banco
- **MySQL** — banco de dados relacional
- **Streamlit** — dashboard interativo
- **Pandas** — limpeza e transformação dos dados
- **Plotly** — gráficos interativos
- **uv** — gerenciador de pacotes e ambiente virtual

---

## 📁 Estrutura do Projeto
Projeto_df_imoveis/
├── main.py          # API FastAPI — controla o robô e salva no banco
├── robo.py          # Robô de Web Scraping com Playwright
├── models.py        # Mapeamento das tabelas do banco (SQLAlchemy)
├── database.py      # Configuração da conexão com o MySQL
├── dashboard.py     # Dashboard interativo com Streamlit
├── pyproject.toml   # Dependências do projeto (gerenciado pelo uv)
└── README.md        # Este arquivo

---

## ⚙️ Pré-requisitos

Instale antes de começar:

- [Python 3.11+](https://www.python.org/downloads/)
- [uv](https://docs.astral.sh/uv/getting-started/installation/) — gerenciador de pacotes
- [MySQL Server](https://dev.mysql.com/downloads/mysql/)
- [MySQL Workbench](https://dev.mysql.com/downloads/workbench/)
- [Google Chrome](https://www.google.com/chrome/)

---

## 🗄️ Configuração do Banco de Dados

1. Abra o **MySQL Workbench**
2. Conecte no servidor local
3. Execute o script abaixo para criar o banco e as tabelas:

```sql
CREATE DATABASE IF NOT EXISTS db_df_imoveis;
USE db_df_imoveis;

CREATE TABLE tb_tipo_operacao (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome_operacao VARCHAR(20) NOT NULL
) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

CREATE TABLE tb_imobiliaria (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome_imobiliaria VARCHAR(100) NOT NULL
) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

CREATE TABLE tb_tipo_imovel (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome_tipo_imovel VARCHAR(20) NOT NULL
) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

CREATE TABLE tb_imoveis (
    id INT AUTO_INCREMENT PRIMARY KEY,
    codigo_personalizado VARCHAR(10),
    endereco VARCHAR(255),
    bairro VARCHAR(100),
    tamanho_m2 VARCHAR(50),
    preco VARCHAR(50),
    quartos VARCHAR(20),
    vagas VARCHAR(20),
    suites VARCHAR(20),
    url_anuncio TEXT,
    data_coleta DATETIME DEFAULT CURRENT_TIMESTAMP,
    id_operacao INT,
    id_imobiliaria INT,
    id_tipo_imovel INT,
    CONSTRAINT fk_id_tipo_imovel FOREIGN KEY (id_tipo_imovel) REFERENCES tb_tipo_imovel(id),
    CONSTRAINT fk_id_operacao FOREIGN KEY (id_operacao) REFERENCES tb_tipo_operacao(id),
    CONSTRAINT fk_id_imobiliaria FOREIGN KEY (id_imobiliaria) REFERENCES tb_imobiliaria(id)
) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- Popula tabelas de referência
INSERT INTO tb_tipo_operacao (id, nome_operacao) VALUES (1, 'aluguel'), (2, 'venda');
INSERT INTO tb_tipo_imovel (id, nome_tipo_imovel) VALUES (1, 'apartamento'), (2, 'casa');
```

4. Abra o arquivo `database.py` e ajuste a senha do MySQL:

```python
SQLALCHEMY_DATABASE_URL = "mysql+pymysql://root:SUA_SENHA@127.0.0.1:3306/db_df_imoveis"
```

---

## 🚀 Instalação e Execução

### 1. Clone o repositório
```bash
git clone https://github.com/brunodantas9/projeto_df_imoveis.git
cd projeto-df-imoveis
```

### 2. Instale as dependências
```bash
uv sync
```

### 3. Instale o navegador do Playwright
```bash
uv run playwright install chromium
```

---

## 🤖 Rodando o Robô de Coleta

### Passo 1 — Abra o Chrome com depuração remota
Abra um terminal e rode:
```powershell
& "C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 --user-data-dir="C:\chrome-debug"
```

### Passo 2 — Acesse o site manualmente
No Chrome que abriu, acesse:

https://www.dfimoveis.com.br/aluguel/df/brasilia/apartamento

Se aparecer verificação do Cloudflare, clique no checkbox e aguarde carregar.

### Passo 3 — Inicie a API
Em outro terminal:
```bash
uv run uvicorn main:app --reload
```

### Passo 4 — Dispare a coleta
Acesse `http://127.0.0.1:8000/docs`, clique em `POST /scraping` → **Try it out** e use as URLs:

| URL | Descrição |
|-----|-----------|
| `https://www.dfimoveis.com.br/aluguel/df/brasilia/apartamento` | Apartamentos para alugar |
| `https://www.dfimoveis.com.br/aluguel/df/brasilia/casa` | Casas para alugar |
| `https://www.dfimoveis.com.br/venda/df/brasilia/apartamento` | Apartamentos à venda |
| `https://www.dfimoveis.com.br/venda/df/brasilia/casa` | Casas à venda |

> ⚠️ Rode uma URL por vez. Aguarde terminar antes de iniciar a próxima.

---

## 📊 Rodando o Dashboard

Com o banco de dados populado, rode:
```bash
uv run streamlit run dashboard.py
```

Acesse `http://localhost:8501` no navegador.

---

## 🗃️ Exportando e Importando os Dados

Para transferir os dados entre computadores sem precisar rodar o robô novamente:

### Exportar (no computador de origem)
No MySQL Workbench: `Server` → `Data Export` → selecione `db_df_imoveis` → `Export to Self-Contained File` → clique em **Start Export**

### Importar (no computador de destino)
No MySQL Workbench: `Server` → `Data Import` → `Import from Self-Contained File` → selecione o arquivo exportado → clique em **Start Import**