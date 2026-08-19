from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from .decision import combine_results
from .expert_model import evaluate_expert
from .explanations import explain_complete
from .features import build_features
from .history import append_history
from .predictive_model import (
    PredictiveModelUnavailable,
    evaluate_predictive,
    load_model,
    model_available,
)
from .credit_report import create_pdf_report
from .validation import ValidationResult, validate_client
from .runtime import PUBLIC_DEMO_MODE


@dataclass(frozen=True)
class EvaluationResult:
    evaluation_id: str
    timestamp_utc: str
    success: bool
    status: str
    client_reference: str
    validation: dict[str, Any]
    features: dict[str, Any] | None
    expert: dict[str, Any] | None
    predictive: dict[str, Any] | None
    hybrid: dict[str, Any] | None
    explanation: dict[str, Any] | None
    predictive_status: str
    errors: tuple[str, ...]
    warnings: tuple[str, ...]
    report_pdf: bytes | None

    def to_dict(self, include_pdf: bool = False) -> dict[str, Any]:
        result = asdict(self)
        if not include_pdf:
            result.pop("report_pdf", None)
        return result


def _validation_to_dict(result: ValidationResult) -> dict[str, Any]:
    return {
        "valid": result.valid,
        "errors": list(result.errors),
        "warnings": list(result.warnings),
    }


def _predictive_evaluation(
    features: dict[str, Any],
    predictive_model=None,
) -> tuple[dict[str, Any] | None, str, list[str]]:
    errors: list[str] = []

    try:
        if predictive_model is not None:
            output = evaluate_predictive(
                features,
                model=predictive_model,
            )
            return output, "Disponible", errors

        if not model_available():
            return None, "No instalado", errors

        output = evaluate_predictive(
            features,
            model=load_model(),
        )
        return output, "Disponible", errors

    except PredictiveModelUnavailable as exc:
        errors.append(str(exc))
        return None, "No disponible", errors
    except (
        ValueError,
        TypeError,
        AttributeError,
        ModuleNotFoundError,
        ImportError,
    ) as exc:
        errors.append(str(exc))
        return None, "Incompatible", errors
    except Exception as exc:
        errors.append(
            "Error no previsto al ejecutar el Modelo Predictivo: "
            + str(exc)
        )
        return None, "Error", errors


def evaluate_client(
    client: dict[str, Any],
    client_reference: str | None = None,
    predictive_model=None,
    save_history: bool = True,
    generate_pdf: bool = True,
) -> EvaluationResult:
    """
    Servicio único de APOLO Risk Engine.

    Flujo:
    1. validar;
    2. crear variables derivadas;
    3. ejecutar Modelo Experto;
    4. ejecutar Modelo Predictivo si está disponible;
    5. integrar con el Motor Híbrido;
    6. generar explicación;
    7. registrar historial;
    8. generar PDF.

    La interfaz nunca debe duplicar esta lógica.
    """
    if PUBLIC_DEMO_MODE:
        save_history = False
    evaluation_id = f"EVA-{uuid4().hex[:12].upper()}"
    timestamp = datetime.now(timezone.utc).isoformat()
    reference = (
        str(client_reference).strip()
        if client_reference and str(client_reference).strip()
        else f"SOL-{uuid4().hex[:8].upper()}"
    )

    validation = validate_client(client)
    validation_dict = _validation_to_dict(validation)

    if not validation.valid:
        return EvaluationResult(
            evaluation_id=evaluation_id,
            timestamp_utc=timestamp,
            success=False,
            status="Datos inválidos",
            client_reference=reference,
            validation=validation_dict,
            features=None,
            expert=None,
            predictive=None,
            hybrid=None,
            explanation=None,
            predictive_status="No ejecutado",
            errors=tuple(validation.errors),
            warnings=tuple(validation.warnings),
            report_pdf=None,
        )

    errors: list[str] = []
    warnings = list(validation.warnings)

    try:
        features = build_features(client)
    except Exception as exc:
        errors.append(
            "No se pudieron construir las variables derivadas: "
            + str(exc)
        )
        return EvaluationResult(
            evaluation_id=evaluation_id,
            timestamp_utc=timestamp,
            success=False,
            status="Error de variables",
            client_reference=reference,
            validation=validation_dict,
            features=None,
            expert=None,
            predictive=None,
            hybrid=None,
            explanation=None,
            predictive_status="No ejecutado",
            errors=tuple(errors),
            warnings=tuple(warnings),
            report_pdf=None,
        )

    try:
        expert = evaluate_expert(features)
    except Exception as exc:
        errors.append(
            "No se pudo ejecutar el Modelo Experto: "
            + str(exc)
        )
        return EvaluationResult(
            evaluation_id=evaluation_id,
            timestamp_utc=timestamp,
            success=False,
            status="Error del Modelo Experto",
            client_reference=reference,
            validation=validation_dict,
            features=features,
            expert=None,
            predictive=None,
            hybrid=None,
            explanation=None,
            predictive_status="No ejecutado",
            errors=tuple(errors),
            warnings=tuple(warnings),
            report_pdf=None,
        )

    predictive, predictive_status, predictive_errors = (
        _predictive_evaluation(
            features,
            predictive_model=predictive_model,
        )
    )
    errors.extend(predictive_errors)

    hybrid = combine_results(
        expert=expert,
        predictive=predictive,
        warnings=warnings,
    )

    explanation_bundle = explain_complete(
        expert=expert,
        predictive=predictive,
        hybrid=hybrid,
        warnings=warnings,
    )
    explanation = explanation_bundle.to_dict()

    report_pdf = None
    if generate_pdf:
        try:
            report_pdf = create_pdf_report(
    reference,
    expert,
    predictive,
    hybrid,
    explanation,
    evaluation_id=evaluation_id,
    timestamp_utc=timestamp,
    client=client,
    features=features,
    validation=validation_dict,
    predictive_status=predictive_status,
    warnings=warnings,
)
            
        except Exception as exc:
            errors.append(
                "No se pudo generar el reporte PDF: "
                + str(exc)
            )

    if save_history:
        try:
            append_history(
                reference,
                expert,
                predictive,
                hybrid,
            )
        except Exception as exc:
            errors.append(
                "No se pudo guardar el historial: "
                + str(exc)
            )

    status = (
        "Evaluación completada"
        if predictive is not None
        else "Evaluación completada en modo experto"
    )

    return EvaluationResult(
        evaluation_id=evaluation_id,
        timestamp_utc=timestamp,
        success=True,
        status=status,
        client_reference=reference,
        validation=validation_dict,
        features=features,
        expert=expert,
        predictive=predictive,
        hybrid=hybrid,
        explanation=explanation,
        predictive_status=predictive_status,
        errors=tuple(errors),
        warnings=tuple(warnings),
        report_pdf=report_pdf,
    )
