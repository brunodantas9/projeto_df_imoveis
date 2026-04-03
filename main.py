from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from database import engine, SessionLocal, Base
import models
import robo  

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Projeto Ciência de Dados - Imóveis DF")

# Abre e fecha a conexão com o banco para cada requisição
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Rota POST para fazer o scraping
@app.post("/scraping")
def fazer_scraping(url: str, db: Session = Depends(get_db)):
    
    # 1. Chamo o robô passando a URL
    dados_extraidos = robo.extrair_dados_imoveis(url)
    
    contador = 0
    
    # 2. Passo por cada dicionário que o robô me devolveu
    for dado in dados_extraidos:
        # Crio um novo registro usando o meu modelo (desempacoto o dicionário com **)
        novo_imovel = models.Imovel(**dado)
        
        # Preparo para salvar no banco
        db.add(novo_imovel)
        contador += 1
        
    # 3. Efetivo a gravação de todos os imóveis de uma vez
    db.commit()
    
    return {"status": "Sucesso", "imoveis_gravados": contador}

# Rota GET para o Dashboard (Item 9 do quadro)
@app.get("/dashboard/imoveis")
def listar_imoveis_para_dashboard(db: Session = Depends(get_db)):
    # Busco todos os imóveis salvos no banco de dados
    imoveis_salvos = db.query(models.Imovel).all()
    
    # Retorno os dados. O FastAPI automaticamente converte isso para JSON!
    return {"total": len(imoveis_salvos), "dados": imoveis_salvos}