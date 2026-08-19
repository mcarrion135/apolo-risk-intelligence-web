from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO
import re
import unicodedata
from typing import Any

import pandas as pd

from .application_service import evaluate_client
from .predictive_model import load_model, model_available
from .validation import REQUIRED_FIELDS


REFERENCE_FIELD = "Referencia_cliente"

ALIASES: dict[str, tuple[str, ...]] = {
    REFERENCE_FIELD: ("id_cliente", "cliente_id", "referencia", "referencia_cliente", "codigo_cliente"),
    "Edad": ("edad", "anos", "anios"),
    "Dependientes": ("dependientes", "numero_dependientes", "num_dependientes", "cargas_familiares"),
    "Ingresos_mensuales_USD": ("ingresos_mensuales_usd", "ingresos_mensuales", "ingreso_mensual", "ingresos", "sueldo", "salario"),
    "Gastos_mensuales_USD": ("gastos_mensuales_usd", "gastos_mensuales", "gasto_mensual", "gastos", "egresos_mensuales"),
    "Deuda_actual_USD": ("deuda_actual_usd", "deuda_actual", "deuda_total", "saldo_deuda", "deuda"),
    "Antiguedad_laboral_anios": ("antiguedad_laboral_anios", "antiguedad_laboral_anos", "antiguedad_laboral", "anos_trabajo", "anios_trabajo"),
    "Creditos_anteriores": ("creditos_anteriores", "numero_creditos", "num_creditos", "historial_creditos"),
    "Atrasos_en_pagos": ("atrasos_en_pagos", "atrasos", "moras", "pagos_atrasados"),
    "Utilizacion_credito_pct": ("utilizacion_credito_pct", "utilizacion_del_credito_pct", "utilizacion_credito", "uso_credito_pct"),
    "Pago_puntual_servicios": ("pago_puntual_servicios", "puntualidad_servicios", "pago_servicios"),
    "Actividad_billetera_digital": ("actividad_billetera_digital", "billetera_digital", "uso_billetera_digital"),
    "Nivel_educativo": ("nivel_educativo", "educacion", "escolaridad"),
    "Ocupacion": ("ocupacion", "profesion", "actividad_economica"),
    "Tipo_empleo": ("tipo_empleo", "empleo", "situacion_laboral"),
    "Tipo_vivienda": ("tipo_vivienda", "vivienda", "tenencia_vivienda"),
    "Area": ("area", "zona", "area_residencia", "zona_residencia"),
}

NUMERIC_FIELDS = {
    "Edad", "Dependientes", "Ingresos_mensuales_USD", "Gastos_mensuales_USD",
    "Deuda_actual_USD", "Antiguedad_laboral_anios", "Creditos_anteriores",
    "Atrasos_en_pagos", "Utilizacion_credito_pct",
}

CATEGORY_MAPS = {
    "Pago_puntual_servicios": {
        "nunca": "Nunca", "a veces": "A veces", "aveces": "A veces",
        "frecuente": "Frecuente", "frecuentemente": "Frecuente", "siempre": "Siempre",
    },
    "Actividad_billetera_digital": {
        "nula": "Nula", "ninguna": "Nula", "baja": "Baja", "media": "Media", "alta": "Alta",
    },
    "Tipo_empleo": {
        "formal": "Formal", "independiente": "Independiente", "informal": "Informal",
    },
    "Area": {
        "urbana": "Urbana", "urbano": "Urbana", "rural": "Rural",
    },
}


def normalize_name(value: Any) -> str:
    text = unicodedata.normalize("NFKD", str(value).strip())
    text = "".join(char for char in text if not unicodedata.combining(char))
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")


def detect_mapping(columns: list[Any]) -> dict[str, str | None]:
    normalized = {normalize_name(column): str(column) for column in columns}
    mapping: dict[str, str | None] = {}
    for canonical, aliases in ALIASES.items():
        candidates = (normalize_name(canonical),) + tuple(normalize_name(a) for a in aliases)
        mapping[canonical] = next((normalized[name] for name in candidates if name in normalized), None)
    return mapping


def compatibility(mapping: dict[str, str | None]) -> tuple[int, list[str]]:
    found = sum(bool(mapping.get(field)) for field in REQUIRED_FIELDS)
    missing = [field for field in REQUIRED_FIELDS if not mapping.get(field)]
    return found, missing


def read_portfolio(file_bytes: bytes, filename: str) -> tuple[pd.DataFrame, str, list[str]]:
    lower = filename.lower()
    if lower.endswith(".xlsx"):
        book = pd.ExcelFile(BytesIO(file_bytes))
        candidates: list[tuple[int, int, str, pd.DataFrame]] = []
        for sheet in book.sheet_names:
            frame = pd.read_excel(book, sheet_name=sheet)
            score, _ = compatibility(detect_mapping(list(frame.columns)))
            candidates.append((score, len(frame), sheet, frame))
        _, _, selected, data = max(candidates, key=lambda item: (item[0], item[1]))
        return data, selected, book.sheet_names

    if lower.endswith((".csv", ".txt")):
        last_error: Exception | None = None
        for encoding in ("utf-8-sig", "utf-8", "latin-1"):
            try:
                data = pd.read_csv(BytesIO(file_bytes), sep=None, engine="python", encoding=encoding)
                return data, "Archivo CSV", ["Archivo CSV"]
            except (UnicodeDecodeError, pd.errors.ParserError) as exc:
                last_error = exc
        raise ValueError(f"No se pudo interpretar el archivo CSV: {last_error}")

    raise ValueError("Formato no compatible. Utilice Excel (.xlsx) o CSV (.csv).")


def _clean_value(field: str, value: Any) -> Any:
    if pd.isna(value) or str(value).strip() == "":
        raise ValueError(f"{field}: valor vacío")
    if field in NUMERIC_FIELDS:
        if isinstance(value, str):
            value = value.strip().replace("$", "").replace("%", "").replace(" ", "")
            if value.count(",") == 1 and value.count(".") == 0:
                value = value.replace(",", ".")
            else:
                value = value.replace(",", "")
        number = float(value)
        if field in {"Edad", "Dependientes", "Creditos_anteriores", "Atrasos_en_pagos"}:
            return int(number)
        return number

    text = str(value).strip()
    category_map = CATEGORY_MAPS.get(field)
    if category_map:
        key = normalize_name(text).replace("_", " ")
        return category_map.get(key, text)
    return text


@dataclass(frozen=True)
class BatchResult:
    results: pd.DataFrame
    errors: pd.DataFrame
    total: int
    valid: int
    invalid: int


def evaluate_portfolio(
    data: pd.DataFrame,
    mapping: dict[str, str | None],
    *,
    progress_callback=None,
) -> BatchResult:
    _, missing = compatibility(mapping)
    if missing:
        raise ValueError("Faltan columnas obligatorias: " + ", ".join(missing))

    model = load_model() if model_available() else None
    result_rows: list[dict[str, Any]] = []
    error_rows: list[dict[str, Any]] = []
    total = len(data)

    for position, (source_index, row) in enumerate(data.iterrows(), start=1):
        reference_column = mapping.get(REFERENCE_FIELD)
        reference = (
            str(row[reference_column]).strip()
            if reference_column and not pd.isna(row[reference_column])
            else f"FILA-{position:05d}"
        )
        try:
            client = {
                field: _clean_value(field, row[mapping[field]])
                for field in REQUIRED_FIELDS
            }
            evaluated = evaluate_client(
                client=client,
                client_reference=reference,
                predictive_model=model,
                save_history=False,
                generate_pdf=False,
            )
            if not evaluated.success:
                raise ValueError("; ".join(evaluated.errors) or evaluated.status)

            expert = evaluated.expert or {}
            predictive = evaluated.predictive or {}
            hybrid = evaluated.hybrid or {}
            result_rows.append({
                "Fila_origen": int(source_index) + 2 if isinstance(source_index, int) else position,
                "Referencia_cliente": reference,
                "ID_evaluacion": evaluated.evaluation_id,
                "Score_APOLO": expert.get("score_300_850"),
                "Nivel_riesgo_experto": expert.get("risk_level"),
                "Riesgo_experto_pct": expert.get("risk_0_100"),
                "Riesgo_predictivo_pct": predictive.get("probability_pct"),
                "Riesgo_hibrido_pct": hybrid.get("hybrid_probability_pct"),
                "Decision_APOLO": hybrid.get("decision"),
                "Confianza": hybrid.get("confidence"),
                "Revision_humana": "Sí" if hybrid.get("requires_human_review") else "No",
                "Regla_aplicada": hybrid.get("decision_rule"),
                "Advertencias": " | ".join(evaluated.warnings),
            })
        except Exception as exc:
            error_rows.append({
                "Fila_origen": int(source_index) + 2 if isinstance(source_index, int) else position,
                "Referencia_cliente": reference,
                "Error": str(exc),
            })

        if progress_callback:
            progress_callback(position, total)

    results = pd.DataFrame(result_rows)
    errors = pd.DataFrame(error_rows)
    return BatchResult(results, errors, total, len(results), len(errors))


def portfolio_excel_bytes(result: BatchResult) -> bytes:
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        result.results.to_excel(writer, sheet_name="Resultados_APOLO", index=False)
        if not result.errors.empty:
            result.errors.to_excel(writer, sheet_name="Registros_con_error", index=False)
    return output.getvalue()
