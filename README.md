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

---

## ⚙️ 2. Configuração do Ambiente e Banco de Dados

### Clonando e Instalando Dependências

Abra o seu terminal, escolha uma pasta e execute:

```bash
git clone https://github.com/brunodantas9/projeto_df_imoveis.git
cd Projeto_df_imoveis
uv sync
uv run playwright install chromium
```

---

###  Configuração da Senha do Banco (Local)

**Atenção:** Como as senhas do MySQL variam de máquina para máquina, você precisa ajustar a conexão para que o Python tenha permissão de acesso no seu computador.

1. No seu editor (VS Code), abra os seguintes arquivos:
   * `database.py`
   * `tratamento_dados.py`
2. Em ambos os arquivos, localize a linha que começa com `create_engine`.
3. Substitua o termo `Tricolor99` pela senha que **você** criou ao instalar o MySQL localmente.

**Exemplo prático:**
* **Como está no código:** `...root:Tricolor99@127.0.0.1...`
* **Se a sua senha for 'admin123', mude para:** `...root:admin123@127.0.0.1...`

*Dica: Certifique-se de manter os dois pontos (`:`) antes e o arroba (`@`) depois da senha.*
---

### Criando a Estrutura do Banco

Abra o MySQL Workbench, abra uma nova aba de Query e execute o script abaixo inteiro de uma vez para criar as tabelas e popular as categorias:

```sql
-- 1. Cria e usa o banco
CREATE DATABASE IF NOT EXISTS db_df_imoveis;
USE db_df_imoveis;

-- 2. Cria as tabelas necessárias
CREATE TABLE IF NOT EXISTS tb_tipo_operacao (
  id INT AUTO_INCREMENT PRIMARY KEY,
  nome_operacao VARCHAR(50) NOT NULL
);

CREATE TABLE IF NOT EXISTS tb_tipo_imovel (
  id INT AUTO_INCREMENT PRIMARY KEY,
  nome_tipo_imovel VARCHAR(50) NOT NULL
);

CREATE TABLE IF NOT EXISTS tb_imobiliaria (
  id INT AUTO_INCREMENT PRIMARY KEY,
  nome_imobiliaria VARCHAR(255) NOT NULL
);

CREATE TABLE IF NOT EXISTS tb_imoveis (
    id INT AUTO_INCREMENT PRIMARY KEY,
    codigo_personalizado VARCHAR(100),
    endereco TEXT,
    bairro VARCHAR(100),
    tamanho_m2 VARCHAR(50),  
    preco VARCHAR(50),      
    quartos VARCHAR(50),    
    vagas VARCHAR(50),      
    suites VARCHAR(50),     
    url_anuncio TEXT,
    data_coleta DATETIME,
    id_operacao INT,
    id_imobiliaria INT,
    id_tipo_imovel INT,
    FOREIGN KEY (id_operacao) REFERENCES tb_tipo_operacao(id),
    FOREIGN KEY (id_imobiliaria) REFERENCES tb_imobiliaria(id),
    FOREIGN KEY (id_tipo_imovel) REFERENCES tb_tipo_imovel(id)
);

-- 3. Popula as referências obrigatórias
INSERT IGNORE INTO tb_tipo_operacao (id, nome_operacao) VALUES (1, 'aluguel'), (2, 'venda');
INSERT IGNORE INTO tb_tipo_imovel (id, nome_tipo_imovel) VALUES (1, 'apartamento'), (2, 'casa');



## 🤖 Rodando o Robô de Coleta

### Passo 1 — Abra o Chrome com depuração remota
Abra um terminal e rode:
```powershell
& "C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 --user-data-dir="C:\chrome-debug"
```

### Passo 2 — Acesse o site manualmente
No Chrome que abriu, acesse:
https://www.dfimoveis.com.br/aluguel/df/brasilia/casa/5-quartos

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



### Finalização

Acompanhe o terminal da API.

O processo termina quando aparecer a confirmação de que os registros foram salvos.

---

## 🧹 4. Processamento de Dados (ETL)

Com os dados brutos no banco, execute o script no terminal.

Ele é responsável por:

- Remover outliers de preços irreais
- Limpar formatações de texto
- Corrigir bairros ocultos no endereço
- Calcular o preço por m²

Execute:

```bash
uv run python tratamento_dados.py
```

Aguarde a mensagem:

```
[✓] PROCESSO CONCLUÍDO COM SUCESSO!
```

---

## 📊 5. Visualização no Dashboard

Para visualizar os dados tratados:

```bash
uv run streamlit run dashboard.py
```

O painel será aberto automaticamente no navegador:

```
http://localhost:8501
```

---