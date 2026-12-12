#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Testes automatizados do módulo AgroPrecision (AgTech, VRT & Produtividade Agrícola)."""

from pathlib import Path
import os
import sys
import numpy as np
import pandas as pd
import pytest

MODULE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if MODULE_DIR not in sys.path:
    sys.path.insert(0, MODULE_DIR)

from pipeline_agrotech_analytics import (
    AgroConfig,
    AgroAnalyticsPipeline,
    export_visual_reports,
    responder_pergunta_1,
    responder_pergunta_2,
    responder_pergunta_3,
)


@pytest.fixture(scope="module")
def pipeline_processed() -> AgroAnalyticsPipeline:
    config = AgroConfig(n_talhoes=300, seed=42)
    pipeline = AgroAnalyticsPipeline(config)
    pipeline.gerar_dados_sinteticos()
    pipeline.engenharia_features_e_kpis()
    return pipeline


def test_agro_config_defaults():
    """Valida parâmetros agronômicos e preços padrão."""
    cfg = AgroConfig()
    assert cfg.seed == 42
    assert cfg.n_talhoes == 550
    assert cfg.preco_saca_soja_rs == 135.00
    assert cfg.preco_saca_milho_rs == 62.00
    assert cfg.meta_produtividade_soja_scha == 72.00
    assert cfg.meta_produtividade_milho_scha == 115.00


def test_gerar_dados_sinteticos_estrutura(pipeline_processed: AgroAnalyticsPipeline):
    """Valida formato, schema e limites físicos na geração vetorizada."""
    df = pipeline_processed.df
    assert len(df) == 300
    assert not df.isnull().values.any()
    colunas_esperadas = [
        "talhao_id", "regiao", "cultura", "area_ha", "textura_solo",
        "tipo_manejo", "saturacao_bases_v_pct", "ph_solo_cacl2",
        "dose_npk_kgha", "custo_insumos_rs_ha", "precipitacao_ciclo_mm",
        "ndvi_medio_vegetativo", "produtividade_scha",
    ]
    for col in colunas_esperadas:
        assert col in df.columns
    assert (df["area_ha"] > 0).all()
    assert (df["produtividade_scha"] > 0).all()
    assert (df["saturacao_bases_v_pct"] >= 30.0).all() and (df["saturacao_bases_v_pct"] <= 85.0).all()
    assert (df["ph_solo_cacl2"] >= 4.2).all() and (df["ph_solo_cacl2"] <= 6.8).all()


def test_gerar_dados_determinismo():
    """Garante reprodutibilidade determinística sob a mesma seed."""
    p1 = AgroAnalyticsPipeline(AgroConfig(n_talhoes=100, seed=42))
    p2 = AgroAnalyticsPipeline(AgroConfig(n_talhoes=100, seed=42))
    pd.testing.assert_frame_equal(p1.gerar_dados_sinteticos(), p2.gerar_dados_sinteticos())


def test_engenharia_features_e_kpis_regras_agronomicas():
    """Verifica regras de precificação de grãos, margens e fertilidade V%."""
    df_teste = pd.DataFrame({
        "talhao_id": ["TAL-1", "TAL-2", "TAL-3"],
        "regiao": ["Cerrado / Mato Grosso"] * 3,
        "cultura": ["Soja Safra Principal", "Milho 2ª Safra (Safrinha)", "Soja Safra Principal"],
        "area_ha": [100.0, 100.0, 100.0],
        "textura_solo": ["Argiloso (>35% argila)"] * 3,
        "tipo_manejo": ["Manejo em Taxa Variável (VRT)", "Aplicação Convencional (Taxa Fixa)", "Manejo em Taxa Variável (VRT)"],
        "saturacao_bases_v_pct": [45.0, 58.0, 72.0],
        "ph_solo_cacl2": [4.8, 5.4, 6.2],
        "dose_npk_kgha": [350.0, 420.0, 310.0],
        "custo_insumos_rs_ha": [2500.0, 3200.0, 2400.0],
        "precipitacao_ciclo_mm": [650.0, 650.0, 650.0],
        "ndvi_medio_vegetativo": [0.60, 0.68, 0.80],
        "produtividade_scha": [50.0, 100.0, 75.0],
    })

    pipeline = AgroAnalyticsPipeline()
    pipeline.df = df_teste
    df_res = pipeline.engenharia_features_e_kpis()

    assert df_res.loc[0, "preco_saca_rs"] == 135.00
    assert df_res.loc[0, "receita_bruta_rs_ha"] == 6750.00
    assert df_res.loc[0, "margem_liquida_rs_ha"] == 4250.00
    assert df_res.loc[0, "faixa_fertilidade_solo"] == "Crítica / Ácida (V < 50%)"
    assert df_res.loc[1, "preco_saca_rs"] == 62.00
    assert df_res.loc[1, "receita_bruta_rs_ha"] == 6200.00
    assert df_res.loc[1, "faixa_fertilidade_solo"] == "Média / Regular (V 50-65%)"
    assert df_res.loc[2, "faixa_fertilidade_solo"] == "Excelente / Corrigida (V > 65%)"


def test_margens_e_lucro_talhao_formulas(pipeline_processed: AgroAnalyticsPipeline):
    """Confirma consistência das equações financeiras por hectare e talhão."""
    df = pipeline_processed.df
    expected_lucro = (df["receita_total_talhao_rs"] - df["custo_total_talhao_rs"]).round(2)
    np.testing.assert_allclose(df["lucro_total_talhao_rs"], expected_lucro, atol=0.5)
    expected_margem = (df["receita_bruta_rs_ha"] - df["custo_insumos_rs_ha"]).round(2)
    np.testing.assert_allclose(df["margem_liquida_rs_ha"], expected_margem, atol=0.05)


def test_calcular_kpis_executivos(pipeline_processed: AgroAnalyticsPipeline):
    """Valida KPIs consolidados ponderados por área plantada."""
    kpis = pipeline_processed.calcular_kpis_executivos()
    assert kpis["total_talhoes"] == 300
    assert kpis["area_total_ha"] > 10_000.0
    assert 40.0 <= kpis["produtividade_media_soja_scha"] <= 85.0
    assert 70.0 <= kpis["produtividade_media_milho_scha"] <= 140.0
    assert kpis["lucro_total_safra_rs"] > 0


def test_pergunta_1_fertilidade_solo(pipeline_processed: AgroAnalyticsPipeline):
    """Valida Pergunta 1: impacto da saturação V% na produtividade e NDVI."""
    p1 = responder_pergunta_1(pipeline_processed.df)
    assert isinstance(p1, pd.DataFrame)
    assert "produtividade_media_scha" in p1.columns
    assert p1["produtividade_media_scha"].iloc[0] == p1["produtividade_media_scha"].max()


def test_pergunta_2_manejo_vrt_vs_convencional(pipeline_processed: AgroAnalyticsPipeline):
    """Valida Pergunta 2: VRT entrega margem líquida por ha superior à Taxa Fixa."""
    p2 = responder_pergunta_2(pipeline_processed.df)
    assert isinstance(p2, pd.DataFrame)
    assert "margem_liquida_media_ha" in p2.columns
    vrt_soja = p2[(p2["tipo_manejo"].str.contains("VRT")) & (p2["cultura"].str.contains("Soja"))]
    fixa_soja = p2[(p2["tipo_manejo"].str.contains("Fixa")) & (p2["cultura"].str.contains("Soja"))]
    assert float(vrt_soja["margem_liquida_media_ha"].iloc[0]) > float(fixa_soja["margem_liquida_media_ha"].iloc[0])


def test_pergunta_3_roi_conversao_vrt(pipeline_processed: AgroAnalyticsPipeline):
    """Valida Pergunta 3: economia de insumos, incremento na soja e ROI de VRT."""
    p3 = responder_pergunta_3(pipeline_processed.df)
    assert isinstance(p3, dict)
    assert p3["economia_insumos_ha_rs"] > 0
    assert p3["ganho_produtividade_soja_scha"] > 0
    assert p3["beneficio_total_safra_rs"] > p3["investimento_conversao_rs"]
    assert p3["roi_multiplicador"] > 5.0


def test_export_visual_reports(tmp_path: Path, pipeline_processed: AgroAnalyticsPipeline):
    """Garante geração de gráficos PNG (300 DPI) e painel Plotly HTML sem erros."""
    export_visual_reports(pipeline_processed.df, output_dir=tmp_path)
    png1 = tmp_path / "01_produtividade_por_fertilidade_solo.png"
    png2 = tmp_path / "02_margem_vrt_vs_convencional.png"
    html = tmp_path / "painel_agro_interativo.html"
    assert png1.exists() and png1.stat().st_size > 10_000
    assert png2.exists() and png2.stat().st_size > 10_000
    assert html.exists() and html.stat().st_size > 10_000
