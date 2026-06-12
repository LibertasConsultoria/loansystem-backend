from datetime import datetime
from dateutil.relativedelta import relativedelta
from decimal import Decimal, ROUND_HALF_UP

def calcular_taxa_equivalente(taxa_mensal=None, taxa_anual=None):
    if taxa_anual and float(taxa_anual) > 0:
        return (Decimal(str(taxa_anual)) / Decimal('12')) / Decimal('100')
    if taxa_mensal:
        return Decimal(str(taxa_mensal)) / Decimal('100')
    return Decimal('0')


def simular_emprestimo(**kwargs):
    valor_contrato = Decimal(str(kwargs.get('valor_contrato', 0)))
    total_despesas = Decimal(str(kwargs.get('valor_total_despesas', 0)))
    valor_financiado = valor_contrato + total_despesas

    taxa_mensal = calcular_taxa_equivalente(
        kwargs.get('taxa_juros_mensal'),
        kwargs.get('taxa_juros_anual')
    )

    prazo_total = int(kwargs.get('prazo_total', 0))
    carencia = int(kwargs.get('carencia', 0))
    paga_juros_carencia = kwargs.get('paga_juros_carencia', True)
    sistema = kwargs.get('sistema_amortizacao', 'SAC').upper()

    # Data base
    data_base = datetime.now().date()
    if kwargs.get('data_primeiro_vencimento'):
        data_base = datetime.strptime(str(kwargs.get('data_primeiro_vencimento')), "%Y-%m-%d").date()
    elif kwargs.get('data_emissao'):
        data_base = datetime.strptime(str(kwargs.get('data_emissao')), "%Y-%m-%d").date()

    parcelas = []
    saldo = valor_financiado

    if sistema == "SAC":
        prazo_amort = prazo_total - carencia
        for i in range(prazo_total):
            data_venc = data_base + relativedelta(months=i + 1)
            juros = saldo * taxa_mensal

            if i < carencia:
                if paga_juros_carencia:
                    pmt = juros
                    amort = Decimal('0')
                else:
                    pmt = Decimal('0')
                    amort = Decimal('0')
                    saldo += juros
            else:
                amort = saldo / Decimal(str(prazo_amort - (i - carencia))) if (prazo_amort - (i - carencia)) > 0 else Decimal('0')
                pmt = amort + juros
                saldo -= amort

            parcelas.append({
                "numero_parcela": i + 1,
                "data_vencimento": data_venc,
                "valor_pmt": float(pmt.quantize(Decimal('0.01'), ROUND_HALF_UP)),
                "valor_amortizacao": float(amort.quantize(Decimal('0.01'), ROUND_HALF_UP)),
                "valor_juros": float(juros.quantize(Decimal('0.01'), ROUND_HALF_UP)),
                "saldo_devedor": float(saldo.quantize(Decimal('0.01'), ROUND_HALF_UP))
            })

    else:  # ==================== PRICE ====================
        # Primeiro simula a carência para atualizar o saldo
        for i in range(carencia):
            data_venc = data_base + relativedelta(months=i + 1)
            juros = saldo * taxa_mensal
            if paga_juros_carencia:
                pmt = juros
                amort = Decimal('0')
            else:
                pmt = Decimal('0')
                amort = Decimal('0')
                saldo += juros   # Capitalização

            parcelas.append({
                "numero_parcela": i + 1,
                "data_vencimento": data_venc,
                "valor_pmt": float(pmt.quantize(Decimal('0.01'), ROUND_HALF_UP)),
                "valor_amortizacao": float(amort.quantize(Decimal('0.01'), ROUND_HALF_UP)),
                "valor_juros": float(juros.quantize(Decimal('0.01'), ROUND_HALF_UP)),
                "saldo_devedor": float(saldo.quantize(Decimal('0.01'), ROUND_HALF_UP))
            })

        # Agora calcula a PMT constante com o saldo APÓS a carência
        prazo_amort = prazo_total - carencia
        if prazo_amort > 0:
            if taxa_mensal == 0:
                pmt_constante = saldo / Decimal(str(prazo_amort))
            else:
                fator = (Decimal('1') + taxa_mensal) ** prazo_amort
                pmt_constante = saldo * taxa_mensal * fator / (fator - Decimal('1'))
        else:
            pmt_constante = Decimal('0')

        # Gera as parcelas de amortização
        for i in range(prazo_amort):
            data_venc = data_base + relativedelta(months=carencia + i + 1)
            juros = saldo * taxa_mensal
            amort = pmt_constante - juros
            saldo -= amort

            parcelas.append({
                "numero_parcela": carencia + i + 1,
                "data_vencimento": data_venc,
                "valor_pmt": float(pmt_constante.quantize(Decimal('0.01'), ROUND_HALF_UP)),
                "valor_amortizacao": float(amort.quantize(Decimal('0.01'), ROUND_HALF_UP)),
                "valor_juros": float(juros.quantize(Decimal('0.01'), ROUND_HALF_UP)),
                "saldo_devedor": float(saldo.quantize(Decimal('0.01'), ROUND_HALF_UP))
            })

    return parcelas