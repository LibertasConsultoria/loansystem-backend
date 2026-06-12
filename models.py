from sqlalchemy import Column, Integer, String, Numeric, Date, DateTime, ForeignKey, Boolean
from sqlalchemy.sql import func
from database import Base

class Contrato(Base):
    __tablename__ = "contratos"

    id = Column(Integer, primary_key=True, index=True)
    numero_contrato = Column(String(50), unique=True, index=True, nullable=True)
    
    valor_contrato = Column(Numeric(15, 2), nullable=False)
    data_emissao = Column(Date, nullable=False)
    data_primeiro_vencimento = Column(Date, nullable=True)
    
    prazo_total = Column(Integer, nullable=False)
    carencia = Column(Integer, default=0)
    paga_juros_carencia = Column(Boolean, default=True)   # Novo
    
    taxa_juros_mensal = Column(Numeric(10, 6), nullable=False)
    taxa_juros_anual = Column(Numeric(10, 6), nullable=True)
    taxa_correcao_mensal = Column(Numeric(10, 6), default=0)
    
    sistema_amortizacao = Column(String(10), nullable=False)
    garantias = Column(String(500), nullable=True)
    
    # Despesas
    valor_iof = Column(Numeric(15, 2), default=0)
    valor_tarifas = Column(Numeric(15, 2), default=0)
    valor_seguro = Column(Numeric(15, 2), default=0)
    valor_comissao = Column(Numeric(15, 2), default=0)
    outras_despesas = Column(Numeric(15, 2), default=0)
    valor_total_despesas = Column(Numeric(15, 2), default=0)
    
    cet_mensal = Column(Numeric(10, 6), nullable=True)
    cet_anual = Column(Numeric(10, 6), nullable=True)
    
    observacoes = Column(String, nullable=True)
    status = Column(String(20), default='ATIVO')
    
    criado_em = Column(DateTime, server_default=func.now())
    atualizado_em = Column(DateTime, server_default=func.now(), onupdate=func.now())


class Parcela(Base):
    __tablename__ = "parcelas"

    id = Column(Integer, primary_key=True, index=True)
    contrato_id = Column(Integer, ForeignKey("contratos.id", ondelete="CASCADE"), nullable=False)
    numero_parcela = Column(Integer, nullable=False)
    data_vencimento = Column(Date, nullable=False)
    valor_pmt = Column(Numeric(15, 2), nullable=False)
    valor_amortizacao = Column(Numeric(15, 2), nullable=False)
    valor_juros = Column(Numeric(15, 2), nullable=False)
    valor_correcao = Column(Numeric(15, 2), default=0)
    saldo_devedor = Column(Numeric(15, 2), nullable=True)
    status = Column(String(20), default='PENDENTE')
    pago_em = Column(DateTime, nullable=True)
    criado_em = Column(DateTime, server_default=func.now())