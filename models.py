from sqlalchemy import Column, Integer, String, Text, DateTime
import datetime
from database import Base


class TipoOperacao(Base):
    __tablename__ = "tb_tipo_operacao"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    nome_operacao = Column(String(20), nullable=False)


class Imobiliaria(Base):
    __tablename__ = "tb_imobiliaria"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    nome_imobiliaria = Column(String(100), nullable=False, unique=True)


class TipoImovel(Base):
    __tablename__ = "tb_tipo_imovel"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    nome_tipo_imovel = Column(String(20), nullable=False)


class Imovel(Base):
    __tablename__ = "tb_imoveis"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    codigo_personalizado = Column(String(10))
    endereco = Column(String(255))
    bairro = Column(String(100))
    tamanho_m2 = Column(String(50))
    preco = Column(String(50))
    quartos = Column(String(20))
    vagas = Column(String(20))
    suites = Column(String(20))
    url_anuncio = Column(Text)
    data_coleta = Column(DateTime, default=datetime.datetime.utcnow)
    id_operacao = Column(Integer, nullable=True)
    id_imobiliaria = Column(Integer, nullable=True)
    id_tipo_imovel = Column(Integer, nullable=True)