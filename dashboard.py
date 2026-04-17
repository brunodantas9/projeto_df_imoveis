import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine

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
    div[data-testid="stMetricValue"] { color: #58a6ff; font-size: 1.6rem; }
    div[data-testid="stMetricLabel"] { color: #8b949e; }
</style>
""", unsafe_allow_html=True)

CORES = ["#58a6ff", "#3fb950", "#f78166", "#d2a8ff", "#ffa657", "#79c0ff"]
TEMPLATE = "plotly_dark"

@st.cache_data
def carregar_dados():
    # Usando o engine direto para ler a tabela tratada
    from database import engine 
    query = "SELECT * FROM tb_imoveis_tratados"
    
    # O pandas lê diretamente do SQL e já transforma em DataFrame
    df = pd.read_sql(query, engine)
    
    # Garantindo a tipagem para os cálculos do dashboard
    df["preco"] = pd.to_numeric(df["preco"], errors="coerce")
    df["tamanho_m2"] = pd.to_numeric(df["tamanho_m2"], errors="coerce")
    df["preco_por_m2"] = pd.to_numeric(df["preco_por_m2"], errors="coerce")
    df["quartos_num"] = pd.to_numeric(df["quartos"], errors="coerce")
    
    # Agrupa quartos acima de 5 em "6+"
    df["quartos_grupo"] = df["quartos_num"].apply(
        lambda x: "6+" if pd.notna(x) and x >= 6 else (str(int(x)) if pd.notna(x) else "N/A")
    )
    return df

df = carregar_dados()



# ── SIDEBAR ──
with st.sidebar:
    st.markdown("## 🔍 Filtros")
    operacao = st.multiselect(
        "Operação",
        options=df["nome_operacao"].dropna().unique(),
        default=list(df["nome_operacao"].dropna().unique())
    )
    tipo = st.multiselect(
        "Tipo de Imóvel",
        options=df["nome_tipo_imovel"].dropna().unique(),
        default=list(df["nome_tipo_imovel"].dropna().unique())
    )
    bairros = st.multiselect(
        "Bairro",
        options=sorted(df["bairro"].dropna().unique()),
        default=[]
    )

# ── FILTROS ──
df_f = df[
    df["nome_operacao"].isin(operacao) &
    df["nome_tipo_imovel"].isin(tipo)
]
if bairros:
    df_f = df_f[df_f["bairro"].isin(bairros)]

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

st.caption(f"📦 {len(df_f):,} imóveis exibidos")
st.divider()

# ── FORMATAÇÃO KPI ──
def formatar_preco(valor, operacoes_selecionadas):
    if pd.isna(valor):
        return "N/A"
    if len(operacoes_selecionadas) == 1 and "aluguel" in operacoes_selecionadas:
        return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {valor/1e6:.2f}M"

# ── MÉTRICAS ──
col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("🏘️ Total de Imóveis", f"{len(df_f):,}")
col2.metric("📍 Bairros", f"{df_f['bairro'].nunique():,}")
col3.metric("🏢 Imobiliárias", f"{df_f['nome_imobiliaria'].nunique():,}")
col4.metric("💰 Preço Médio", formatar_preco(df_f["preco"].mean(), operacao))
col5.metric("📐 Média R$/m²", f"R$ {df_f['preco_por_m2'].mean():,.0f}" if df_f["preco_por_m2"].notna().any() else "N/A")

st.divider()

# ── GRÁFICOS PIZZA ──
col1, col2 = st.columns(2)

with col1:
    st.subheader("Distribuição por Tipo de Imóvel")
    tipo_count = df_f["nome_tipo_imovel"].value_counts().reset_index()
    tipo_count.columns = ["Tipo", "Quantidade"]
    fig = px.pie(tipo_count, values="Quantidade", names="Tipo",
                 color_discrete_sequence=CORES, hole=0.45, template=TEMPLATE)
    fig.update_traces(textposition="outside", textinfo="percent+label", textfont_size=13)
    fig.update_layout(showlegend=True, legend=dict(orientation="h", yanchor="bottom", y=-0.2),
                      margin=dict(t=20, b=40), height=350)
    st.plotly_chart(fig, use_container_width=True)

with col2:
    if len(operacao) > 1:
        st.subheader("Distribuição por Operação")
        op_count = df_f["nome_operacao"].value_counts().reset_index()
        op_count.columns = ["Operação", "Quantidade"]
        fig = px.pie(op_count, values="Quantidade", names="Operação",
                     color_discrete_sequence=[CORES[2], CORES[0]], hole=0.45, template=TEMPLATE)
        fig.update_traces(textposition="outside", textinfo="percent+label", textfont_size=13)
        fig.update_layout(showlegend=True, legend=dict(orientation="h", yanchor="bottom", y=-0.2),
                          margin=dict(t=20, b=40), height=350)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Selecione 'Venda' e 'Aluguel' simultaneamente para ver a distribuição por operação.")

# ── TABS PREÇO ──
tab1, tab2 = st.tabs(["💰 Preço Médio por Bairro", "📐 Preço Médio/m² por Bairro"])

with tab1:
    preco_bairro = (
        df_f.groupby("bairro")["preco"]
        .mean().dropna()
        .sort_values(ascending=True)
        .tail(15).reset_index()
    )
    preco_bairro.columns = ["Bairro", "Preço Médio"]
    preco_bairro["label"] = preco_bairro["Preço Médio"].apply(
        lambda x: f"R$ {x/1e6:.2f}M" if x >= 1e6 else f"R$ {x:,.0f}"
    )
    fig = px.bar(preco_bairro, x="Preço Médio", y="Bairro", orientation="h",
                 text="label", color="Preço Médio",
                 color_continuous_scale=["#1f3a5f", "#58a6ff"], template=TEMPLATE)
    fig.update_traces(textposition="outside", textfont_size=11)
    fig.update_layout(coloraxis_showscale=False,
                      xaxis=dict(showticklabels=False, title=""),
                      yaxis=dict(title=""), margin=dict(l=10, r=150, t=10, b=10), height=450)
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    pm2_bairro = (
        df_f.groupby("bairro")["preco_por_m2"]
        .mean().dropna()
        .sort_values(ascending=True)
        .tail(15).reset_index()
    )
    pm2_bairro.columns = ["Bairro", "R$/m²"]
    pm2_bairro["label"] = pm2_bairro["R$/m²"].apply(lambda x: f"R$ {x:,.0f}")
    fig = px.bar(pm2_bairro, x="R$/m²", y="Bairro", orientation="h",
                 text="label", color="R$/m²",
                 color_continuous_scale=["#1a3a2a", "#3fb950"], template=TEMPLATE)
    fig.update_traces(textposition="outside", textfont_size=11)
    fig.update_layout(coloraxis_showscale=False,
                      xaxis=dict(showticklabels=False, title=""),
                      yaxis=dict(title=""), margin=dict(l=10, r=120, t=10, b=10), height=450)
    st.plotly_chart(fig, use_container_width=True)

# ── QUARTOS ──
st.subheader("🛏️ Quantidade de Imóveis por Número de Quartos")
quartos_count = (
    df_f["quartos_grupo"]
    .value_counts()
    .reindex(["1", "2", "3", "4", "5", "6+", "N/A"], fill_value=0)
    .reset_index()
)
quartos_count.columns = ["Quartos", "Quantidade"]
fig = px.bar(quartos_count, x="Quartos", y="Quantidade", text="Quantidade",
             color="Quantidade", color_continuous_scale=["#2d1a4a", "#d2a8ff"], template=TEMPLATE)
fig.update_traces(textposition="outside", textfont_size=12)
fig.update_layout(coloraxis_showscale=False,
                  xaxis=dict(title="Número de Quartos"),
                  yaxis=dict(title="Quantidade", showgrid=True, gridcolor="#21262d"),
                  margin=dict(t=20, b=20), height=380)
st.plotly_chart(fig, use_container_width=True)

st.divider()

# ── TABELA ──
st.subheader("📋 Base de Dados Completa")
st.dataframe(
    df_f[[
        "codigo_personalizado", "endereco", "bairro", "preco",
        "tamanho_m2", "quartos", "vagas", "nome_operacao",
        "nome_tipo_imovel", "nome_imobiliaria"
    ]].rename(columns={
        "codigo_personalizado": "Código",
        "endereco": "Endereço",
        "bairro": "Bairro",
        "preco": "Preço (R$)",
        "tamanho_m2": "Tamanho (m²)",
        "quartos": "Quartos",
        "vagas": "Vagas",
        "nome_operacao": "Operação",
        "nome_tipo_imovel": "Tipo",
        "nome_imobiliaria": "Imobiliária"
    }).reset_index(drop=True),
    use_container_width=True,
    height=400
)