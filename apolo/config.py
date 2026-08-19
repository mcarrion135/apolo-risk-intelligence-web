from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = PROJECT_ROOT / "models" / "modelo_predictivo_regresion_logistica.pkl"
HISTORY_PATH = PROJECT_ROOT / "data" / "historial_evaluaciones.csv"
REPORTS_DIR = PROJECT_ROOT / "reports"

EXPERT_WEIGHT = 0.30
PREDICTIVE_WEIGHT = 0.70

APPROVAL_THRESHOLD = 0.25
REVIEW_THRESHOLD = 0.45
DISAGREEMENT_THRESHOLD = 0.25

EXPERT_RISK_LOW = 35.0
EXPERT_RISK_HIGH = 55.0

MODEL_NUMERIC_FEATURES = [
    "Edad",
    "Dependientes",
    "Ingresos_mensuales_USD",
    "Gastos_mensuales_USD",
    "Deuda_actual_USD",
    "Antiguedad_laboral_anios",
    "Creditos_anteriores",
    "Atrasos_en_pagos",
    "Utilizacion_credito_pct",
    "Ratio_gastos_ingresos",
    "Ingreso_disponible_USD",
    "Capacidad_ahorro_pct",
    "Ratio_deuda_ingreso_anual",
    "Indice_presion_financiera",
    "Indice_disciplina_pago",
    "Indice_estabilidad",
    "Sin_historial_crediticio",
    "Estres_financiero",
]

MODEL_CATEGORICAL_FEATURES = [
    "Pago_puntual_servicios",
    "Actividad_billetera_digital",
    "Nivel_educativo",
    "Ocupacion",
    "Tipo_empleo",
    "Tipo_vivienda",
    "Area",
]

MODEL_FEATURES = MODEL_NUMERIC_FEATURES + MODEL_CATEGORICAL_FEATURES

EXPERT_WEIGHTS = {
    "Atrasos": 0.18,
    "Utilizacion": 0.12,
    "Gastos_ingresos": 0.15,
    "Deuda_ingreso": 0.12,
    "Servicios": 0.10,
    "Antiguedad": 0.08,
    "Experiencia_crediticia": 0.05,
    "Billetera": 0.04,
    "Empleo": 0.06,
    "Dependientes": 0.05,
    "Sin_historial": 0.05,
}
