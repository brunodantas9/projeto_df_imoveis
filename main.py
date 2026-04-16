from fastapi import FastAPI, Depends
from fastapi.concurrency import run_in_threadpool
from sqlalchemy.orm import Session
from database import engine, SessionLocal, Base
import models
import robo

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Projeto Ciência de Dados - Imóveis DF")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_or_create_imobiliaria(db: Session, nome: str):
    if not nome:
        return None
    imob = db.query(models.Imobiliaria).filter(
        models.Imobiliaria.nome_imobiliaria == nome
    ).first()
    if not imob:
        imob = models.Imobiliaria(nome_imobiliaria=nome)
        db.add(imob)
        db.commit()
        db.refresh(imob)
        print(f"[Nova Imobiliária] '{nome}' id={imob.id}")
    return imob.id

def gerar_codigo(tipo: str, operacao: str, contador: int) -> str:
    # Formato: A1-001 (apt aluguel), A2-001 (apt venda), C1-001 (casa aluguel), C2-001 (casa venda)
    prefixo_tipo = "A" if tipo == "apt" else "C"
    prefixo_op = "1" if operacao == "aluguel" else "2"
    return f"{prefixo_tipo}{prefixo_op}-{contador:03d}"

@app.post("/scraping")
async def rodar_robo(url: str, pagina_inicial: int = 1, db: Session = Depends(get_db)):
    total_salvos = 0
    total_repetidos = 0

    # Detecta tipo e operação da URL para contar corretamente
    operacao = "aluguel" if "/aluguel/" in url else "venda"
    tipo = "apt" if "apartamento" in url else "casa"
    prefixo = gerar_codigo(tipo, operacao, 0)[:2]  # ex: "A1", "A2", "C1", "C2"

    contador = db.query(models.Imovel).filter(
        models.Imovel.codigo_personalizado.like(f"{prefixo}%")
    ).count()

    def _coletar():
        nonlocal total_salvos, total_repetidos, contador

        for imoveis_da_pagina in robo.extrair_dados_imoveis(url, pagina_inicial=pagina_inicial):
            for dado in imoveis_da_pagina:
                existe = db.query(models.Imovel).filter(
                    models.Imovel.url_anuncio == dado["url_anuncio"]
                ).first()

                if not existe:
                    _tipo = dado.pop("tipo")
                    _operacao = dado.pop("operacao")
                    nome_imobiliaria = dado.pop("nome_imobiliaria", None)

                    contador += 1
                    dado["codigo_personalizado"] = gerar_codigo(_tipo, _operacao, contador)
                    dado["id_tipo_imovel"] = 1 if _tipo == "apt" else 2
                    dado["id_operacao"] = 1 if _operacao == "aluguel" else 2
                    dado["id_imobiliaria"] = get_or_create_imobiliaria(db, nome_imobiliaria)

                    db.add(models.Imovel(**dado))
                    db.commit()
                    total_salvos += 1
                else:
                    dado.pop("tipo", None)
                    dado.pop("operacao", None)
                    dado.pop("nome_imobiliaria", None)
                    total_repetidos += 1

            print(f"[BD] {total_salvos} salvos, {total_repetidos} ignorados.")

    await run_in_threadpool(_coletar)
    return {"status": "Coleta Finalizada", "salvos": total_salvos, "repetidos": total_repetidos}

@app.get("/dashboard/imoveis")
def listar_imoveis_para_dashboard(db: Session = Depends(get_db)):
    imoveis_salvos = db.query(models.Imovel).all()
    return {"total": len(imoveis_salvos), "dados": imoveis_salvos}

@app.get("/imoveis")
def listar_imoveis_tratados(db: Session = Depends(get_db)):
    query = """
        SELECT 
            id, id_original, codigo_personalizado, endereco, bairro,
            tamanho_m2, preco, quartos, vagas, suites, preco_por_m2,
            url_anuncio, data_coleta, nome_operacao, nome_tipo_imovel,
            nome_imobiliaria
        FROM tb_imoveis_tratados
    """
    from sqlalchemy import text
    resultado = db.execute(text(query)).fetchall()
    return [dict(row._mapping) for row in resultado]