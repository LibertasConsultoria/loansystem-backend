from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from database import get_db
from models import Contrato, Parcela
from schemas import ContratoBase, ContratoResponse, SimulacaoResponse
from loan_calculator import simular_emprestimo

app = FastAPI(title="Loan System - Simulador de Empréstimos")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ===================== SIMULAÇÃO =====================
@app.post("/simulate/", response_model=SimulacaoResponse)
async def simulate_loan(request: ContratoBase, db: Session = Depends(get_db)):
    
    total_despesas = (request.valor_iof + request.valor_tarifas + 
                     request.valor_seguro + request.valor_comissao + 
                     request.outras_despesas)

    parcelas_data = simular_emprestimo(
        valor_contrato=request.valor_contrato,
        valor_total_despesas=total_despesas,
        taxa_juros_mensal=request.taxa_juros_mensal,
        taxa_juros_anual=request.taxa_juros_anual,
        prazo_total=request.prazo_total,
        carencia=request.carencia,
        paga_juros_carencia=request.paga_juros_carencia,
        sistema_amortizacao=request.sistema_amortizacao,
        data_emissao=request.data_emissao.isoformat() if request.data_emissao else None,
        data_primeiro_vencimento=request.data_primeiro_vencimento.isoformat() if request.data_primeiro_vencimento else None
    )

    contrato = Contrato(
        numero_contrato=request.numero_contrato or f"CONTRATO-{datetime.now().strftime('%Y%m%d%H%M%S')}",
        valor_contrato=request.valor_contrato,
        data_emissao=request.data_emissao,
        data_primeiro_vencimento=request.data_primeiro_vencimento,
        prazo_total=request.prazo_total,
        carencia=request.carencia,
        paga_juros_carencia=request.paga_juros_carencia,
        taxa_juros_mensal=request.taxa_juros_mensal,
        taxa_juros_anual=request.taxa_juros_anual,
        taxa_correcao_mensal=request.taxa_correcao_mensal,
        sistema_amortizacao=request.sistema_amortizacao.upper(),
        garantias=request.garantias,
        valor_iof=request.valor_iof,
        valor_tarifas=request.valor_tarifas,
        valor_seguro=request.valor_seguro,
        valor_comissao=request.valor_comissao,
        outras_despesas=request.outras_despesas,
        valor_total_despesas=total_despesas,
        observacoes=request.observacoes
    )
    
    db.add(contrato)
    db.commit()
    db.refresh(contrato)

    for p in parcelas_data:
        parcela = Parcela(contrato_id=contrato.id, **p)
        db.add(parcela)
    
    db.commit()

    return {"contrato": contrato, "parcelas": parcelas_data}


# ===================== CRUD =====================
@app.get("/contratos/", response_model=List[ContratoResponse])
def list_contratos(db: Session = Depends(get_db)):
    return db.query(Contrato).order_by(Contrato.criado_em.desc()).all()


@app.get("/contratos/{contrato_id}", response_model=ContratoResponse)
def get_contrato(contrato_id: int, db: Session = Depends(get_db)):
    contrato = db.query(Contrato).filter(Contrato.id == contrato_id).first()
    if not contrato:
        raise HTTPException(status_code=404, detail="Contrato não encontrado")
    return contrato


@app.put("/contratos/{contrato_id}", response_model=ContratoResponse)
def update_contrato(contrato_id: int, request: ContratoBase, db: Session = Depends(get_db)):
    contrato = db.query(Contrato).filter(Contrato.id == contrato_id).first()
    if not contrato:
        raise HTTPException(status_code=404, detail="Contrato não encontrado")
    
    for key, value in request.dict(exclude_unset=True).items():
        setattr(contrato, key, value)
    
    db.commit()
    db.refresh(contrato)
    return contrato


@app.delete("/contratos/{contrato_id}")
def delete_contrato(contrato_id: int, db: Session = Depends(get_db)):
    contrato = db.query(Contrato).filter(Contrato.id == contrato_id).first()
    if not contrato:
        raise HTTPException(status_code=404, detail="Contrato não encontrado")
    
    db.delete(contrato)  # Parcelas são deletadas automaticamente pelo CASCADE
    db.commit()
    return {"message": f"Contrato {contrato_id} excluído com sucesso"}


@app.get("/contratos/{contrato_id}/parcelas")
def get_parcelas(contrato_id: int, db: Session = Depends(get_db)):
    return db.query(Parcela).filter(Parcela.contrato_id == contrato_id).order_by(Parcela.numero_parcela).all()


@app.get("/")
def root():
    return {"message": "✅ Backend rodando com CRUD completo!"}