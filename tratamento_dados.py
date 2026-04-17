import pandas as pd
import numpy as np
from sqlalchemy import create_engine, text

# Configuração da Conexão
engine = create_engine(
    "mysql+pymysql://root:Tricolor99@127.0.0.1:3306/db_df_imoveis")

CORRECAO_BAIRROS = {
    "5 Ch 09": "Lago Sul",
    "6 (Entre Balao Do Torto E Colorado)": "Taquari",
    "Brasilia": "Brasília"  # Padronização inicial
}


def carregar_dados_brutos():
    query = """
        SELECT 
            i.id, i.codigo_personalizado, i.endereco, i.bairro,
            i.tamanho_m2, i.preco, i.quartos, i.vagas, i.suites,
            i.url_anuncio, i.data_coleta,
            i.id_operacao, i.id_imobiliaria, i.id_tipo_imovel,
            o.nome_operacao,
            t.nome_tipo_imovel,
            imob.nome_imobiliaria
        FROM tb_imoveis i
        LEFT JOIN tb_tipo_operacao o ON i.id_operacao = o.id
        LEFT JOIN tb_tipo_imovel t ON i.id_tipo_imovel = t.id
        LEFT JOIN tb_imobiliaria imob ON i.id_imobiliaria = imob.id
    """
    return pd.read_sql(query, engine)


def limpar_preco(df):
    # 1. Limpeza padrão de preço
    df["preco"] = pd.to_numeric(
        df["preco"].astype(str)
        .str.replace("R$", "", regex=False)
        .str.replace(".", "", regex=False)
        .str.replace(",", ".", regex=False)
        .str.strip(),
        errors="coerce"
    )

    # Remove nulos e garante que a coluna de operação existe
    df = df[df["preco"] > 0].copy()
    df["nome_operacao"] = df["nome_operacao"].fillna("venda")

    # 2. Remoção de Outliers Manual (Segura)
    df_final_list = []
    for operacao in df["nome_operacao"].unique():
        # Filtra o subgrupo (venda ou aluguel)
        subgrupo = df[df["nome_operacao"] == operacao].copy()

        if len(subgrupo) >= 10:
            q1 = subgrupo["preco"].quantile(0.01)
            q99 = subgrupo["preco"].quantile(0.99)
            subgrupo = subgrupo[(subgrupo["preco"] >= q1)
                                & (subgrupo["preco"] <= q99)]

        df_final_list.append(subgrupo)

    # Junta tudo de novo em um único DataFrame
    df_tratado = pd.concat(df_final_list, ignore_index=True)

    return df_tratado


def limpar_tamanho(df):
    df["tamanho_m2"] = pd.to_numeric(
        df["tamanho_m2"].astype(str)
        .str.replace("m²", "", regex=False)
        .str.strip(),
        errors="coerce"
    )
    return df


def limpar_quartos(df):
    df["quartos"] = pd.to_numeric(
        df["quartos"].astype(str).str.extract(r"(\d+)")[0],
        errors="coerce"
    ).astype("Int64")
    return df


def limpar_vagas(df):
    df["vagas"] = pd.to_numeric(
        df["vagas"].astype(str).str.extract(r"(\d+)")[0],
        errors="coerce"
    ).astype("Int64")
    return df


def limpar_suites(df):
    df["suites"] = pd.to_numeric(
        df["suites"].astype(str).str.extract(r"(\d+)")[0],
        errors="coerce"
    ).astype("Int64")
    return df


def limpar_bairros(df):
    # 1. Aplica as substituições manuais básicas
    df["bairro"] = df["bairro"].replace(CORRECAO_BAIRROS)

    # 2. Lista de bairros que costumam estar escondidos no endereço
    BAIRROS_DF = [
        "Asa Sul", "Asa Norte", "Sudoeste", "Noroeste",
        "Park Sul", "Lago Sul", "Lago Norte", "Cruzeiro",
        "Octogonal", "Guará", "Águas Claras", "Taguatinga"
    ]

    def resgatar_bairro(row):
        # Se o bairro estiver genérico como 'Brasília'
        if row["bairro"] == "Brasília":
            endereco_txt = str(row["endereco"]).lower()
            # Procura cada bairro da nossa lista dentro do endereço
            for b in BAIRROS_DF:
                if b.lower() in endereco_txt:
                    return b  # Retorna o bairro específico encontrado
        return row["bairro"]

    # Aplica a lógica de resgate
    df["bairro"] = df.apply(resgatar_bairro, axis=1)

    return df


def calcular_preco_por_m2(df):
    # Substitui tamanho 0 ou nulo para evitar erro de divisão
    df.loc[df["tamanho_m2"] <= 0, "tamanho_m2"] = np.nan
    df["preco_por_m2"] = df["preco"] / df["tamanho_m2"]

    # Limpa possíveis infinitos gerados por erros nos dados brutos
    df["preco_por_m2"] = df["preco_por_m2"].replace([np.inf, -np.inf], np.nan)
    return df


def salvar_dados_tratados(df):
    # Prepara o dataframe final
    df_final = df.rename(columns={"id": "id_original"})

    # Substitui qualquer valor infinito por NaN para o MySQL aceitar
    df_final = df_final.replace([np.inf, -np.inf], np.nan)

    # ENVIO PARA O BANCO (Tabela de Visualização)
    # Aqui usamos 'replace' para garantir que a tabela tratada seja recriada limpa
    df_final.to_sql(
        "tb_imoveis_tratados",
        engine,
        if_exists="replace",
        index=False,
        chunksize=500
    )
    print(
        f"[✓] {len(df_final)} registros processados e salvos em 'tb_imoveis_tratados'")


if __name__ == "__main__":
    print("\n--- Iniciando Processamento de Dados (ETL) ---")

    print("[1/6] Carregando dados da tb_imoveis...")
    df = carregar_dados_brutos()

    if df.empty:
        print("[!] Erro: A tabela tb_imoveis está vazia. Importe o backup primeiro.")
    else:
        print(f"      {len(df)} registros brutos encontrados.")

        print("[2/6] Tratando preços e removendo outliers...")
        df = limpar_preco(df)

        print("[3/6] Tratando metragens (m²)...")
        df = limpar_tamanho(df)

        print("[4/6] Formatando colunas numéricas (quartos/vagas)...")
        df = limpar_quartos(df)
        df = limpar_vagas(df)
        df = limpar_suites(df)

        print("[5/6] Padronizando nomes de bairros...")
        df = limpar_bairros(df)

        print("[6/6] Calculando indicadores e salvando...")
        df = calcular_preco_por_m2(df)
        salvar_dados_tratados(df)

        print("\n[✓] PROCESSO CONCLUÍDO COM SUCESSO!")
