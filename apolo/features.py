from __future__ import annotations

from typing import Any


SERVICE_SCORE = {
    "Nunca": 0,
    "A veces": 1,
    "Frecuente": 2,
    "Siempre": 3,
}

WALLET_SCORE = {
    "Nula": 0,
    "Baja": 1,
    "Media": 2,
    "Alta": 3,
}


def build_features(client: dict[str, Any]) -> dict[str, Any]:
    result = dict(client)

    income = float(client["Ingresos_mensuales_USD"])
    expenses = float(client["Gastos_mensuales_USD"])
    debt = float(client["Deuda_actual_USD"])
    utilization = float(client["Utilizacion_credito_pct"])
    arrears = float(client["Atrasos_en_pagos"])
    tenure = float(client["Antiguedad_laboral_anios"])

    disposable = income - expenses
    expense_ratio = expenses / income
    saving_capacity = disposable / income
    debt_income_annual = debt / (income * 12)

    service_score = SERVICE_SCORE[str(client["Pago_puntual_servicios"])]
    wallet_score = WALLET_SCORE[str(client["Actividad_billetera_digital"])]

    financial_pressure = (
        0.40 * min(max(expense_ratio, 0), 1.5) / 1.5
        + 0.35 * utilization / 100
        + 0.25 * min(max(debt_income_annual, 0), 1)
    )

    payment_discipline = (
        0.60 * (1 - min(max(arrears, 0), 5) / 5)
        + 0.40 * service_score / 3
    )

    employment_stability = (
        0.60 * min(max(tenure, 0), 15) / 15
        + 0.40 * int(str(client["Tipo_empleo"]) == "Formal")
    )

    result.update({
        "Ratio_gastos_ingresos": expense_ratio,
        "Ingreso_disponible_USD": disposable,
        "Capacidad_ahorro_pct": saving_capacity,
        "Ratio_deuda_ingreso_anual": debt_income_annual,
        "Indice_presion_financiera": financial_pressure,
        "Indice_disciplina_pago": payment_discipline,
        "Indice_estabilidad": employment_stability,
        "Sin_historial_crediticio": int(int(client["Creditos_anteriores"]) == 0),
        "Estres_financiero": int(expenses > income),
        "Puntaje_servicios": service_score,
        "Puntaje_billetera": wallet_score,
    })
    return result
