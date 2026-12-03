"""Pruebas unitarias con pytest para clasificación socioeconómica y cálculos de dominio."""

import pytest
from config import (
    CANASTA_ALIMENTARIA_BASE,
    CANASTA_TOTAL_BASE,
    FACTOR_RURAL_ESTIMADO,
    HOGAR_REFERENCIA_ESTRATOS,
)
from domain.calculos import evaluar_alimento_hogar, simular_suficiencia_hogar
from domain.clasificador import (
    calcular_ingreso_per_capita,
    clasificar_nivel_economico,
    construir_estratos_referenciales,
    derivar_preset_estrato,
)


@pytest.mark.parametrize(
    "ingreso,integrantes,codigo_esperado",
    [
        # Valores límite para hogar de 1 integrante
        (0.0, 1, "E"),
        (2599.99, 1, "E"),
        (2600.00, 1, "D"),
        (4499.99, 1, "D"),
        (4500.00, 1, "D+"),
        (7199.99, 1, "D+"),
        (7200.00, 1, "C-"),
        (11499.99, 1, "C-"),
        (11500.00, 1, "C"),
        (18499.99, 1, "C"),
        (18500.00, 1, "C+"),
        (29999.99, 1, "C+"),
        (30000.00, 1, "A/B"),
        (100000.00, 1, "A/B"),
        # Valores límite para hogar de 10 integrantes (escala 10x)
        (25999.90, 10, "E"),
        (26000.00, 10, "D"),
        (44999.90, 10, "D"),
        (45000.00, 10, "D+"),
        (71999.90, 10, "D+"),
        (72000.00, 10, "C-"),
        (114999.90, 10, "C-"),
        (115000.00, 10, "C"),
        (184999.90, 10, "C"),
        (185000.00, 10, "C+"),
        (299999.90, 10, "C+"),
        (300000.00, 10, "A/B"),
    ],
)
def test_clasificar_nivel_economico_limites(
    ingreso: float, integrantes: int, codigo_esperado: str
) -> None:
    """Verifica todos los umbrales exactos para 1 y 10 integrantes."""
    resultado = clasificar_nivel_economico(ingreso, integrantes)
    assert resultado["codigo"] == codigo_esperado


def test_integrantes_menor_a_uno_se_normaliza() -> None:
    """Si integrantes <= 0, debe normalizarse a 1 integrante sin división por cero."""
    assert calcular_ingreso_per_capita(5000.0, 0) == 5000.0
    assert clasificar_nivel_economico(5000.0, 0)["codigo"] == "D+"


def test_ingreso_negativo_lanza_error() -> None:
    """Un ingreso negativo debe lanzar ValueError."""
    with pytest.raises(ValueError):
        clasificar_nivel_economico(-100.0, 4)


def test_consistencia_estratos_derivados() -> None:
    """Cada preset de ESTRATOS debe caer exactamente en su nivel referencial declarado."""
    estratos = construir_estratos_referenciales()
    assert len(estratos) == 4
    for _, datos in estratos.items():
        nivel_real = clasificar_nivel_economico(
            datos["ingreso"], HOGAR_REFERENCIA_ESTRATOS
        )
        assert nivel_real["codigo"] == datos["nivel_ref"]


def test_derivar_preset_invalido_lanza_error() -> None:
    """Un código de nivel inexistente debe lanzar ValueError."""
    with pytest.raises(ValueError):
        derivar_preset_estrato("Z")


def test_simular_suficiencia_hogar_urbano_y_rural() -> None:
    """Verifica el cálculo exacto de LPEI, LPI y estados de cobertura."""
    res_urb = simular_suficiencia_hogar(
        ingreso_mensual=20000.0, integrantes=4, es_urbano=True, inflacion_pct=0.0
    )
    assert res_urb.lpei == pytest.approx(CANASTA_ALIMENTARIA_BASE * 4)
    assert res_urb.lpi == pytest.approx(CANASTA_TOTAL_BASE * 4)
    assert res_urb.estado_cobertura == "suficiencia"

    res_rur = simular_suficiencia_hogar(
        ingreso_mensual=10000.0, integrantes=4, es_urbano=False, inflacion_pct=10.0
    )
    assert res_rur.lpi == pytest.approx(
        CANASTA_TOTAL_BASE * FACTOR_RURAL_ESTIMADO * 4 * 1.10
    )
    assert res_rur.estado_cobertura == "deficit_moderado"


def test_evaluar_alimento_hogar_dias_ingreso() -> None:
    """Verifica cálculo de gasto simulado y días de ingreso necesarios."""
    muestra = {
        "valor": 20.0,
        "precio_2018": 10.0,
        "consumo_mensual_persona": 5.0,
        "unidad": "kg",
        "categoria": "Prueba",
    }
    res = evaluar_alimento_hogar(
        nombre="Producto Test",
        datos_alimento=muestra,
        ingreso_mensual=15000.0,
        integrantes=3,
        inflacion_pct=0.0,
    )
    # Consumo hogar = 15 kg * $20 = $300 MXN; ingreso diario = $15,000 / 30 = $500 -> 0.6 días
    assert res.gasto_mensual_simulado == pytest.approx(300.0)
    assert res.dias_ingreso_necesarios == pytest.approx(0.6)
