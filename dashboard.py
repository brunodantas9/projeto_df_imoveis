import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from sqlalchemy import create_engine

engine = create_engine(
    "mysql+pymysql://root:Tricolor99@127.0.0.1:3306/db_df_imoveis")

st.set_page_config(
    page_title="Imóveis DF | Dashboard",
    page_icon="🏠",
    layout="wide"
)

st.markdown("""
<style>
    [data-testid="stAppViewContainer"] { background-color: #0d1117; }
    [data-testid="stSidebar"] { background-color: #161b22; }
    [data-testid="metric-container"] {
        background: linear-gradient(135deg, #161b22, #21262d);
        border: 1px solid #30363d;
        border-radius: 12px;
        padding: 16px;
    }
    .block-container { padding-top: 2rem; }
    h1, h2, h3 { color: #e6edf3 !important; }
    .stCaption { color: #8b949e; }
    div[data-testid="stMetricValue"] { color: #58a6ff; font-size: 1.6rem; }
    div[data-testid="stMetricLabel"] { color: #8b949e; }
</style>
""", unsafe_allow_html=True)

CORES = ["#58a6ff", "#3fb950", "#f78166", "#d2a8ff", "#ffa657", "#79c0ff"]
TEMPLATE = "plotly_dark"


@st.cache_data
def carregar_dados():
    query = """
        SELECT 
            i.id, i.codigo_personalizado, i.endereco, i.bairro,
            i.tamanho_m2, i.preco, i.quartos, i.vagas, i.suites,
            i.data_coleta,
            o.nome_operacao,
            t.nome_tipo_imovel,
            imob.nome_imobiliaria
        FROM tb_imoveis i
        LEFT JOIN tb_tipo_operacao o ON i.id_operacao = o.id
        LEFT JOIN tb_tipo_imovel t ON i.id_tipo_imovel = t.id
        LEFT JOIN tb_imobiliaria imob ON i.id_imobiliaria = imob.id
    """
    df = pd.read_sql(query, engine)

    df["preco_num"] = pd.to_numeric(
        df["preco"].astype(str)
        .str.replace("R$", "", regex=False)
        .str.replace(".", "", regex=False)
        .str.replace(",", ".", regex=False)
        .str.strip(),
        errors="coerce"
    )
    df["tamanho_num"] = pd.to_numeric(
        df["tamanho_m2"].astype(str)
        .str.replace("m²", "", regex=False)
        .str.strip(),
        errors="coerce"
    )
    df["quartos_num"] = pd.to_numeric(
        df["quartos"].astype(str).str.extract(r"(\d+)")[0],
        errors="coerce"
    )

    p99 = df["preco_num"].quantile(0.99)
    df = df[df["preco_num"] <= p99]
    df["preco_por_m2"] = df["preco_num"] / df["tamanho_num"]

    return df


df = carregar_dados()

# ── CABEÇALHO ──
st.markdown("""
<div style='margin-bottom:1.5rem'>
    <h1 style='font-size:2rem;font-weight:800;color:#e6edf3;margin:0'>
        🏠 Dashboard — Mercado Imobiliário de Brasília/DF
    </h1>
    <p style='color:#8b949e;margin-top:4px;font-size:0.95rem'>
        Análise do Plano Piloto · Dados coletados via Web Scraping automatizado
    </p>
</div>
""", unsafe_allow_html=True)

# ── FILTROS ──
with st.expander("🔍 Filtros", expanded=True):
    col1, col2, col3 = st.columns(3)
    with col1:
        operacao = st.multiselect("Operação", options=df["nome_operacao"].dropna(
        ).unique(), default=df["nome_operacao"].dropna().unique())
    with col2:
        tipo = st.multiselect("Tipo de Imóvel", options=df["nome_tipo_imovel"].dropna(
        ).unique(), default=df["nome_tipo_imovel"].dropna().unique())
    with col3:
        bairros = st.multiselect("Bairro", options=sorted(
            df["bairro"].dropna().unique()), default=[])

df_f = df[df["nome_operacao"].isin(
    operacao) & df["nome_tipo_imovel"].isin(tipo)]
if bairros:
    df_f = df_f[df_f["bairro"].isin(bairros)]

st.caption(f"📦 {len(df_f):,} imóveis exibidos")
st.divider()

# ── MÉTRICAS ──
col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("🏘️ Total de Imóveis", f"{len(df_f):,}")
col2.metric("📍 Bairros", f"{df_f['bairro'].nunique():,}")
col3.metric("🏢 Imobiliárias", f"{df_f['nome_imobiliaria'].nunique():,}")
col4.metric("💰 Preço Mediano", f"R$ {df_f['preco_num'].median()/1e6:.2f}M")
col5.metric("📐 Mediana R$/m²", f"R$ {df_f['preco_por_m2'].median():,.0f}")

st.divider()

# ── GRÁFICOS LINHA 1 ──
col1, col2 = st.columns(2)

with col1:
    st.subheader("Distribuição por Tipo de Imóvel")
    tipo_count = df_f["nome_tipo_imovel"].value_counts().reset_index()
    tipo_count.columns = ["Tipo", "Quantidade"]
    fig = px.pie(
        tipo_count, values="Quantidade", names="Tipo",
        color_discrete_sequence=CORES,
        hole=0.45,
        template=TEMPLATE
    )
    fig.update_traces(textposition="outside",
                      textinfo="percent+label", textfont_size=13)
    fig.update_layout(
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=-0.2),
        margin=dict(t=20, b=40),
        height=350
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("Distribuição por Operação")
    op_count = df_f["nome_operacao"].value_counts().reset_index()
    op_count.columns = ["Operação", "Quantidade"]
    fig = px.pie(
        op_count, values="Quantidade", names="Operação",
        color_discrete_sequence=[CORES[2], CORES[0]],
        hole=0.45,
        template=TEMPLATE
    )
    fig.update_traces(textposition="outside",
                      textinfo="percent+label", textfont_size=13)
    fig.update_layout(
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=-0.2),
        margin=dict(t=20, b=40),
        height=350
    )
    st.plotly_chart(fig, use_container_width=True)

# ── GRÁFICOS LINHA 2 ──
st.subheader("💰 Preço Mediano por Bairro (Top 15)")
preco_bairro = (
    df_f.groupby("bairro")["preco_num"]
    .median().dropna()
    .sort_values(ascending=True)
    .tail(15).reset_index()
)
preco_bairro.columns = ["Bairro", "Preço Mediano"]
fig = px.bar(
    preco_bairro, x="Preço Mediano", y="Bairro",
    orientation="h",
    text=preco_bairro["Preço Mediano"].apply(
        lambda x: f"R$ {x/1e6:.2f}M" if x >= 1e6 else f"R$ {x:,.0f}"),
    color="Preço Mediano",
    color_continuous_scale=["#1f3a5f", "#58a6ff"],
    template=TEMPLATE
)
fig.update_traces(textposition="outside", textfont_size=11)
fig.update_layout(
    coloraxis_showscale=False,
    xaxis=dict(showticklabels=False, title=""),
    yaxis=dict(title=""),
    margin=dict(l=10, r=120, t=10, b=10),
    height=450
)
st.plotly_chart(fig, use_container_width=True)

st.subheader("📐 Mediana de R$/m² por Bairro (Top 15)")
pm2_bairro = (
    df_f.groupby("bairro")["preco_por_m2"]
    .median().dropna()
    .sort_values(ascending=True)
    .tail(15).reset_index()
)
pm2_bairro.columns = ["Bairro", "R$/m²"]
fig = px.bar(
    pm2_bairro, x="R$/m²", y="Bairro",
    orientation="h",
    text=pm2_bairro["R$/m²"].apply(lambda x: f"R$ {x:,.0f}"),
    color="R$/m²",
    color_continuous_scale=["#1a3a2a", "#3fb950"],
    template=TEMPLATE
)
fig.update_traces(textposition="outside", textfont_size=11)
fig.update_layout(
    coloraxis_showscale=False,
    xaxis=dict(showticklabels=False, title=""),
    yaxis=dict(title=""),
    margin=dict(l=10, r=120, t=10, b=10),
    height=450
)
st.plotly_chart(fig, use_container_width=True)

# ── GRÁFICO QUARTOS ──
st.subheader("🛏️ Quantidade de Imóveis por Número de Quartos")
quartos_count = (
    df_f["quartos_num"].dropna().astype(int)
    .value_counts().sort_index().reset_index()
)
quartos_count.columns = ["Quartos", "Quantidade"]
fig = px.bar(
    quartos_count, x="Quartos", y="Quantidade",
    text="Quantidade",
    color="Quantidade",
    color_continuous_scale=["#2d1a4a", "#d2a8ff"],
    template=TEMPLATE
)
fig.update_traces(textposition="outside", textfont_size=12)
fig.update_layout(
    coloraxis_showscale=False,
    xaxis=dict(title="Número de Quartos", tickmode="linear"),
    yaxis=dict(title="Quantidade", showgrid=True, gridcolor="#21262d"),
    margin=dict(t=20, b=20),
    height=380
)
st.plotly_chart(fig, use_container_width=True)

st.divider()

# ── TABELA ──
st.subheader("📋 Base de Dados Completa")
st.dataframe(
    df_f[[
        "codigo_personalizado", "endereco", "bairro",
        "preco", "tamanho_m2", "quartos", "vagas",
        "nome_operacao", "nome_tipo_imovel", "nome_imobiliaria"
    ]].rename(columns={
        "codigo_personalizado": "Código",
        "endereco": "Endereço",
        "bairro": "Bairro",
        "preco": "Preço",
        "tamanho_m2": "Tamanho",
        "quartos": "Quartos",
        "vagas": "Vagas",
        "nome_operacao": "Operação",
        "nome_tipo_imovel": "Tipo",
        "nome_imobiliaria": "Imobiliária"
    }).reset_index(drop=True),
    use_container_width=True,
    height=400
)
