# 🏠 Dashboard Imobiliário — Mercado do Distrito Federal

Este repositório contém um pipeline completo de **Engenharia e Ciência de Dados** focado no mercado imobiliário de Brasília/DF. O projeto realiza **extração de dados automatizada (Web Scraping)**, **processamento e limpeza (ETL)** e **visualização interativa de KPIs geolocalizados**.

---

## 🛠️ 1. Pré-Requisitos do Sistema

Antes de iniciar, você precisará ter os seguintes softwares instalados na sua máquina:

- **Python 3.12+**
- **Gerenciador de pacotes `uv`** (instale via terminal com `pip install uv`)
- **MySQL Server** e **MySQL Workbench**
- **Google Chrome**

---

## ⚙️ 2. Configuração do Ambiente e Banco de Dados

### Clonando e Instalando Dependências

Abra o seu terminal, escolha uma pasta e execute:

```bash
git clone https://github.com/brunodantas9/projeto_df_imoveis.git
cd Projeto_df_imoveis
uv sync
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
  tamanho_m2 FLOAT,
  preco FLOAT,
  quartos INT,
  vagas INT,
  suites INT,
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



## 🚀 3. Executando o Pipeline (Simulação Rápida)

Para fins de avaliação e demonstração, utilizaremos um escopo reduzido de coleta:

**Casas com  5 ou mais quartos**

Isso permite que o processo completo termine em menos de 3 minutos.

---

### Passo A: Preparar o Navegador (Modo Debug)

Feche todas as janelas abertas do Google Chrome.

Abra um terminal e execute:

```bash
chrome.exe --remote-debugging-port=9222
```

Mantenha essa janela do Chrome aberta.

---

### Passo B: Iniciar a API de Scraping

Em um novo terminal dentro da pasta do projeto:

```bash
uv run uvicorn main:app --reload
```

---

### Passo C: Disparar o Robô

Acesse a documentação da API:

```
http://127.0.0.1:8000/docs
```

Siga os passos:

1. Expanda a rota **POST /scraping**
2. Clique em **Try it out**
3. No campo `url`, cole:

```
https://www.dfimoveis.com.br/aluguel/df/brasilia/casa/5-quartos
```

4. Clique em **Execute**

---

### ⚠️ Atenção (Cloudflare)

Observe a janela do Chrome em modo debug.

Se aparecer verificação de segurança:

- Clique manualmente em **"Sou humano"**

---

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