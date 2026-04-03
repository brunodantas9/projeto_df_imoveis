from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base

class TipoOperacao(Base):
    __tablename__ = "tb_tipo_operacao"

    id = Column(Integer, primary_key=True, autoincrement=True)
    nome_operacao = Column(String(20), nullable=False)

    imoveis = relationship("Imovel", back_populates="operacao")


class Imobiliaria(Base):
    __tablename__ = "tb_imobiliaria"

    id = Column(Integer, primary_key=True, autoincrement=True)
    nome_imobiliaria = Column(String(100), nullable=False)

    imoveis = relationship("Imovel", back_populates="imobiliaria")


class TipoImovel(Base):
    __tablename__ = "tb_tipo_imovel"

    id = Column(Integer, primary_key=True, autoincrement=True)
    nome_tipo_imovel = Column(String(20), nullable=False)

    imoveis = relationship("Imovel", back_populates="tipo_imovel")


class Imovel(Base):
    __tablename__ = "tb_imoveis"

    id = Column(Integer, primary_key=True, autoincrement=True)
    codigo_personalizado = Column(String(10)) # Ex: 101, 202
    endereco = Column(String(255))
    bairro = Column(String(100))
    tamanho_m2 = Column(String(50))          
    preco = Column(String(50))
    quartos = Column(String(20))
    vagas = Column(String(20))
    suites = Column(String(20))
    url_anuncio = Column(Text)
    data_coleta = Column(DateTime, default=datetime.utcnow)

    #Foreign Keys
    id_operacao = Column(Integer, ForeignKey("tb_tipo_operacao.id"))
    id_imobiliaria = Column(Integer, ForeignKey("tb_imobiliaria.id"))
    id_tipo_imovel = Column(Integer, ForeignKey("tb_tipo_imovel.id"))

    #  relacionamentos para  buscar os nomes depois
    operacao = relationship("TipoOperacao", back_populates="imoveis")
    imobiliaria = relationship("Imobiliaria", back_populates="imoveis")
    tipo_imovel = relationship("TipoImovel", back_populates="imoveis")