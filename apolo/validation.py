from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class ValidationResult:
    valid: bool
    errors: list[str]
    warnings: list[str]


REQUIRED_FIELDS = [
    "Edad",
    "Dependientes",
    "Ingresos_mensuales_USD",
    "Gastos_mensuales_USD",
    "Deuda_actual_USD",
    "Antiguedad_laboral_anios",
    "Creditos_anteriores",
    "Atrasos_en_pagos",
    "Utilizacion_credito_pct",
    "Pago_puntual_servicios",
    "Actividad_billetera_digital",
    "Nivel_educativo",
    "Ocupacion",
    "Tipo_empleo",
    "Tipo_vivienda",
    "Area",
]


def validate_client(data: dict[str, Any]) -> ValidationResult:
    errors: list[str] = []
    warnings: list[str] = []

    missing = [field for field in REQUIRED_FIELDS if field not in data]
    if missing:
        errors.append("Faltan campos obligatorios: " + ", ".join(missing))
        return ValidationResult(False, errors, warnings)

    age = float(data["Edad"])
    income = float(data["Ingresos_mensuales_USD"])
    expenses = float(data["Gastos_mensuales_USD"])
    debt = float(data["Deuda_actual_USD"])
    tenure = float(data["Antiguedad_laboral_anios"])
    utilization = float(data["Utilizacion_credito_pct"])

    if not 18 <= age <= 75:
        errors.append("La edad debe estar entre 18 y 75 años.")
    if income <= 0:
        errors.append("Los ingresos deben ser mayores que cero.")
    if expenses < 0:
        errors.append("Los gastos no pueden ser negativos.")
    if debt < 0:
        errors.append("La deuda no puede ser negativa.")
    if not 0 <= utilization <= 100:
        errors.append("La utilización del crédito debe estar entre 0 y 100 %.")
    if tenure < 0:
        errors.append("La antigüedad laboral no puede ser negativa.")
    if tenure > age - 17:
        errors.append("La antigüedad laboral no es compatible con la edad.")

    if expenses > income:
        warnings.append("Los gastos superan los ingresos: caso de estrés financiero.")
    if utilization >= 90:
        warnings.append("La utilización del crédito es igual o superior al 90 %.")
    if int(data["Creditos_anteriores"]) == 0:
        warnings.append("Cliente sin historial crediticio tradicional.")
    if int(data["Atrasos_en_pagos"]) >= 3:
        warnings.append("Se detectan tres o más atrasos.")

    return ValidationResult(not errors, errors, warnings)
