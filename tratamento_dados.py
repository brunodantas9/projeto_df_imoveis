import pandas as pd
from sqlalchemy import create_engine, text

engine = create_engine("mysql+pymysql://root:Tricolor99@127.0.0.1:3306/db_df_imoveis")

CORRECAO_BAIRROS = {
    "5 Ch 09": "Lago Sul",
    "6 (Entre Balao Do Torto E Colorado)": "Taquari"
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
    df["preco"] = pd.to_numeric(
        df["preco"].astype(str)
        .str.replace("R$", "", regex=False)
        .str.replace(".", "", regex=False)
        .str.replace(",", ".", regex=False)
        .str.strip(),
        errors="coerce"
    )

    def remover_outliers(grupo):
        q1 = grupo["preco"].quantile(0.01)
        q99 = grupo["preco"].quantile(0.99)
        return grupo[(grupo["preco"] >= q1) & (grupo["preco"] <= q99)]

    # Separa os que têm nome_operacao dos que não têm
    df_com_op = df[df["nome_operacao"].notna()]
    df_sem_op = df[df["nome_operacao"].isna()]

    df_com_op = df_com_op.groupby("nome_operacao", group_keys=False).apply(remover_outliers)
    
    df = pd.concat([df_com_op, df_sem_op], ignore_index=True)
    return df
    # Remove outliers por grupo de operação
    def remover_outliers(grupo):
        q1 = grupo["preco"].quantile(0.01)
        q99 = grupo["preco"].quantile(0.99)
        return grupo[(grupo["preco"] >= q1) & (grupo["preco"] <= q99)]
    
    df = df.groupby("nome_operacao", group_keys=False).apply(remover_outliers)
    return df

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
    df["bairro"] = df["bairro"].replace(CORRECAO_BAIRROS)
    return df

def calcular_preco_por_m2(df):
    # Substitui tamanho 0 por NaN para evitar divisão por zero (inf)
    df["tamanho_m2"] = df["tamanho_m2"].replace(0, float("nan"))
    df["preco_por_m2"] = df["preco"] / df["tamanho_m2"]
    # Garante que não há inf nem -inf
    df["preco_por_m2"] = df["preco_por_m2"].replace([float("inf"), float("-inf")], float("nan"))
    return df
def salvar_dados_tratados(df):
    import numpy as np
    
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE tb_imoveis_tratados"))
    
    df_final = df.rename(columns={"id": "id_original"})
    df_final = df_final.replace([np.inf, -np.inf], float("nan"))
    
    df_final.to_sql(
        "tb_imoveis_tratados",
        engine,
        if_exists="append",
        index=False,
        chunksize=500
    )
    print(f"[✓] {len(df_final)} registros salvos em tb_imoveis_tratados")

if __name__ == "__main__":
    print("[1/6] Carregando dados brutos...")
    df = carregar_dados_brutos()
    print(f"     {len(df)} registros carregados")

    print("[2/6] Limpando preços e removendo outliers...")
    df = limpar_preco(df)
    print(f"     {len(df)} registros após remoção de outliers")

    print("[3/6] Limpando tamanho...")
    df = limpar_tamanho(df)

    print("[4/6] Limpando quartos, vagas e suítes...")
    df = limpar_quartos(df)
    df = limpar_vagas(df)
    df = limpar_suites(df)

    print("[5/6] Corrigindo bairros...")
    df = limpar_bairros(df)

    print("[6/6] Calculando preço por m² e salvando...")
    df = calcular_preco_por_m2(df)
    salvar_dados_tratados(df)

    print("\n[✓] ETL concluído com sucesso!")