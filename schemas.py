from pydantic import BaseModel
from datetime import date, datetime
from typing import List, Optional

class ParcelaBase(BaseModel):
    numero_parcela: int
    data_vencimento: date
    valor_pmt: float
    valor_amortizacao: float
    valor_juros: float
    saldo_devedor: Optional[float] = None

class ContratoBase(BaseModel):
    numero_contrato: Optional[str] = None
    valor_contrato: float
    data_emissao: date
    data_primeiro_vencimento: Optional[date] = None
    prazo_total: int
    carencia: int = 0
    paga_juros_carencia: bool = True
    taxa_juros_mensal: float
    taxa_juros_anual: Optional[float] = None
    taxa_correcao_mensal: float = 0.0
    sistema_amortizacao: str
    garantias: Optional[str] = None
    valor_iof: float = 0
    valor_tarifas: float = 0
    valor_seguro: float = 0
    valor_comissao: float = 0
    outras_despesas: float = 0
    observacoes: Optional[str] = None

class ContratoResponse(ContratoBase):
    id: int
    valor_total_despesas: float
    cet_mensal: Optional[float] = None
    cet_anual: Optional[float] = None
    status: str
    criado_em: datetime
    atualizado_em: datetime

    class Config:
        from_attributes = True

class SimulacaoResponse(BaseModel):
    contrato: ContratoResponse
    parcelas: List[ParcelaBase]