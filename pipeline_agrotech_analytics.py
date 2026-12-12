"""
Pipeline de Análise de Produtividade Agrícola, Eficiência de Insumos e Risco Climático.
Módulo executivo de Engenharia e Análise de Dados para o setor de AgroTech & Agronegócio de Precisão.

Padrão de Código: PEP 8 estrito com type hints, vetorização integral NumPy/Pandas e documentação Google-style.
Autor: Wendell Barbosa Costa
Projeto: AgroPrecision Analytics — AgTech & Agricultura de Precisão
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import sys
from typing import Dict, Optional

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.express as px
import seaborn as sns

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


@dataclass
class AgroConfig:
    """Parâmetros operacionais e agronômicos de simulação de safra."""

    seed: int = 42
    n_talhoes: int = 550
    output_dir: str = "relatorios_agro"
    preco_saca_soja_rs: float = 135.00
    preco_saca_milho_rs: float = 62.00
    meta_produtividade_soja_scha: float = 72.00
    meta_produtividade_milho_scha: float = 115.00


class AgroAnalyticsPipeline:
    """Pipeline executivo para diagnóstico de lavoura, insumos e margem operacional por hectare."""

    def __init__(self, config: Optional[AgroConfig] = None) -> None:
        self.config = config or AgroConfig()
        self.df: pd.DataFrame = pd.DataFrame()

    def gerar_dados_sinteticos(self) -> pd.DataFrame:
        """Gera de forma 100% vetorizada dataset calibrado de lavouras do Cerrado e Sul brasileiro."""
        n = self.config.n_talhoes
        rng = np.random.default_rng(self.config.seed)

        regioes = [
            "Cerrado / Mato Grosso",
            "Matopiba / Bahia",
            "Paraná / Campos Gerais",
            "Goiás / Sudoeste",
            "Mato Grosso do Sul",
        ]
        prob_regioes = [0.35, 0.20, 0.20, 0.15, 0.10]

        culturas = ["Soja Safra Principal", "Milho 2ª Safra (Safrinha)"]
        prob_culturas = [0.65, 0.35]

        texturas_solo = [
            "Argiloso (>35% argila)",
            "Médio / Franco-Argiloso",
            "Arenoso (<15% argila)",
        ]
        prob_texturas = [0.45, 0.40, 0.15]

        tipos_manejo = [
            "Manejo em Taxa Variável (VRT)",
            "Aplicação Convencional (Taxa Fixa)",
        ]
        prob_manejo = [0.42, 0.58]

        talhoes_id = np.array([f"TAL-{1000 + i}" for i in range(n)])
        regioes_alocadas = rng.choice(regioes, size=n, p=prob_regioes)
        culturas_alocadas = rng.choice(culturas, size=n, p=prob_culturas)
        texturas_alocadas = rng.choice(texturas_solo, size=n, p=prob_texturas)
        manejos_alocados = rng.choice(tipos_manejo, size=n, p=prob_manejo)
        areas_ha = np.round(rng.uniform(40.0, 220.0, size=n), 1)

        is_vrt = manejos_alocados == "Manejo em Taxa Variável (VRT)"
        is_soja = culturas_alocadas == "Soja Safra Principal"
        is_arenoso = texturas_alocadas == "Arenoso (<15% argila)"
        is_seca_reg = np.isin(
            regioes_alocadas, ["Matopiba / Bahia", "Mato Grosso do Sul"]
        )

        v_bases = np.round(
            np.clip(
                np.where(
                    is_vrt,
                    rng.normal(66.0, 5.0, size=n),
                    rng.normal(51.0, 10.0, size=n),
                ),
                30.0,
                85.0,
            ),
            1,
        )
        ph_solo = np.round(
            np.clip(
                np.where(
                    is_vrt,
                    rng.normal(5.8, 0.25, size=n),
                    rng.normal(5.2, 0.45, size=n),
                ),
                4.2,
                6.8,
            ),
            2,
        )
        doses_npk_kgha = np.maximum(
            np.round(
                np.where(
                    is_vrt,
                    rng.normal(320.0, 35.0, size=n),
                    rng.normal(410.0, 55.0, size=n),
                ),
                1,
            ),
            180.0,
        )
        custo_insumos_ha = np.maximum(
            np.round(
                np.where(
                    is_vrt,
                    rng.normal(2450.0, 220.0, size=n),
                    rng.normal(3180.0, 310.0, size=n),
                ),
                2,
            ),
            1500.0,
        )

        precipitacao_mm = rng.normal(680.0, 120.0, size=n) - np.where(
            is_seca_reg, rng.uniform(80.0, 160.0, size=n), 0.0
        )
        precipitacao_mm = np.maximum(np.round(precipitacao_mm, 1), 320.0)

        ndvi_raw = (
            0.45
            + (v_bases / 100.0) * 0.30
            + (np.minimum(precipitacao_mm, 750.0) / 1000.0) * 0.15
            - np.where(is_arenoso, 0.08, 0.0)
            + rng.normal(0.0, 0.03, size=n)
        )
        ndvi_medio = np.round(np.clip(ndvi_raw, 0.38, 0.92), 3)

        prod_soja = np.clip(
            58.0
            + (v_bases - 50.0) * 0.45
            + (np.minimum(precipitacao_mm, 800.0) - 500.0) * 0.03
            + np.where(is_vrt, 6.5, -2.5)
            + rng.normal(0.0, 3.2, size=n),
            32.0,
            84.0,
        )
        prod_milho = np.clip(
            95.0
            + (v_bases - 50.0) * 0.70
            + (np.minimum(precipitacao_mm, 700.0) - 450.0) * 0.06
            + np.where(is_vrt, 11.0, -4.0)
            + rng.normal(0.0, 5.5, size=n),
            55.0,
            138.0,
        )
        produtividade_scha = np.round(np.where(is_soja, prod_soja, prod_milho), 1)

        df = pd.DataFrame(
            {
                "talhao_id": talhoes_id,
                "regiao": regioes_alocadas,
                "cultura": culturas_alocadas,
                "area_ha": areas_ha,
                "textura_solo": texturas_alocadas,
                "tipo_manejo": manejos_alocados,
                "saturacao_bases_v_pct": v_bases,
                "ph_solo_cacl2": ph_solo,
                "dose_npk_kgha": doses_npk_kgha,
                "custo_insumos_rs_ha": custo_insumos_ha,
                "precipitacao_ciclo_mm": precipitacao_mm,
                "ndvi_medio_vegetativo": ndvi_medio,
                "produtividade_scha": produtividade_scha,
            }
        )
        self.df = df
        return df

    def engenharia_features_e_kpis(self) -> pd.DataFrame:
        """Enriquece a base com métricas financeiras e classificações agronômicas vetorizadas."""
        df = self.df.copy()
        df["preco_saca_rs"] = np.where(
            df["cultura"].str.contains("Soja"),
            self.config.preco_saca_soja_rs,
            self.config.preco_saca_milho_rs,
        )
        df["receita_bruta_rs_ha"] = (df["produtividade_scha"] * df["preco_saca_rs"]).round(2)
        df["receita_total_talhao_rs"] = (df["receita_bruta_rs_ha"] * df["area_ha"]).round(2)
        df["custo_total_talhao_rs"] = (df["custo_insumos_rs_ha"] * df["area_ha"]).round(2)
        df["margem_liquida_rs_ha"] = (df["receita_bruta_rs_ha"] - df["custo_insumos_rs_ha"]).round(2)
        df["lucro_total_talhao_rs"] = (
            df["receita_total_talhao_rs"] - df["custo_total_talhao_rs"]
        ).round(2)

        condicoes_fertilidade = [
            df["saturacao_bases_v_pct"] < 50.0,
            df["saturacao_bases_v_pct"] <= 65.0,
        ]
        rotulos_fertilidade = [
            "Crítica / Ácida (V < 50%)",
            "Média / Regular (V 50-65%)",
        ]
        df["faixa_fertilidade_solo"] = np.select(
            condicoes_fertilidade,
            rotulos_fertilidade,
            default="Excelente / Corrigida (V > 65%)",
        )
        self.df = df
        return df

    def calcular_kpis_executivos(self) -> Dict[str, float]:
        """Calcula os indicadores-chave agronômicos e financeiros da safra consolidada."""
        df = self.df
        area_total_ha = float(df["area_ha"].sum())
        soja_df = df[df["cultura"].str.contains("Soja")]
        milho_df = df[df["cultura"].str.contains("Milho")]
        prod_soja = (
            float((soja_df["produtividade_scha"] * soja_df["area_ha"]).sum() / soja_df["area_ha"].sum())
            if len(soja_df) > 0
            else 0.0
        )
        prod_milho = (
            float((milho_df["produtividade_scha"] * milho_df["area_ha"]).sum() / milho_df["area_ha"].sum())
            if len(milho_df) > 0
            else 0.0
        )

        return {
            "total_talhoes": len(df),
            "area_total_ha": round(area_total_ha, 1),
            "produtividade_media_soja_scha": round(prod_soja, 1),
            "produtividade_media_milho_scha": round(prod_milho, 1),
            "margem_liquida_media_rs_ha": round(float(df["lucro_total_talhao_rs"].sum()) / max(1.0, area_total_ha), 2),
            "custo_medio_insumos_rs_ha": round(float(df["custo_total_talhao_rs"].sum()) / max(1.0, area_total_ha), 2),
            "lucro_total_safra_rs": round(float(df["lucro_total_talhao_rs"].sum()), 2),
            "ndvi_medio_vegetativo": round(
                float((df["ndvi_medio_vegetativo"] * df["area_ha"]).sum()) / max(1.0, area_total_ha),
                3,
            ),
        }


# =============================================================================
# 4. STORYTELLING & RESPOSTA ÀS 3 PERGUNTAS CRÍTICAS DE NEGÓCIO
# =============================================================================

def responder_pergunta_1(df: pd.DataFrame) -> pd.DataFrame:
    """Pergunta 1: Impacto da acidez e saturação por bases (V%) na produtividade real da lavoura."""
    resumo = (
        df.groupby(["faixa_fertilidade_solo", "cultura"])
        .agg(
            total_talhoes=("talhao_id", "count"),
            area_total_ha=("area_ha", "sum"),
            produtividade_media_scha=("produtividade_scha", "mean"),
            custo_medio_insumos_ha=("custo_insumos_rs_ha", "mean"),
            margem_liquida_media_ha=("margem_liquida_rs_ha", "mean"),
            ndvi_medio=("ndvi_medio_vegetativo", "mean"),
        )
        .reset_index()
    )
    resumo["area_total_ha"] = resumo["area_total_ha"].round(1)
    resumo["produtividade_media_scha"] = resumo["produtividade_media_scha"].round(1)
    resumo["custo_medio_insumos_ha"] = resumo["custo_medio_insumos_ha"].round(2)
    resumo["margem_liquida_media_ha"] = resumo["margem_liquida_media_ha"].round(2)
    resumo["ndvi_medio"] = resumo["ndvi_medio"].round(3)
    return resumo.sort_values(by="produtividade_media_scha", ascending=False)


def responder_pergunta_2(df: pd.DataFrame) -> pd.DataFrame:
    """Pergunta 2: Eficiência agronômica e econômica do Manejo VRT vs Taxa Fixa Convencional."""
    resumo = (
        df.groupby(["tipo_manejo", "cultura"])
        .agg(
            total_talhoes=("talhao_id", "count"),
            area_total_ha=("area_ha", "sum"),
            produtividade_media_scha=("produtividade_scha", "mean"),
            dose_media_npk_kgha=("dose_npk_kgha", "mean"),
            custo_medio_insumos_ha=("custo_insumos_rs_ha", "mean"),
            margem_liquida_media_ha=("margem_liquida_rs_ha", "mean"),
        )
        .reset_index()
    )
    resumo["area_total_ha"] = resumo["area_total_ha"].round(1)
    resumo["produtividade_media_scha"] = resumo["produtividade_media_scha"].round(1)
    resumo["dose_media_npk_kgha"] = resumo["dose_media_npk_kgha"].round(1)
    resumo["custo_medio_insumos_ha"] = resumo["custo_medio_insumos_ha"].round(2)
    resumo["margem_liquida_media_ha"] = resumo["margem_liquida_media_ha"].round(2)
    return resumo.sort_values(by="margem_liquida_media_ha", ascending=False)


def responder_pergunta_3(df: pd.DataFrame) -> Dict[str, float]:
    """Pergunta 3: Modelagem de ROI de converter 100% da lavoura para Agricultura de Precisão (VRT)."""
    talhoes_fixos = df[df["tipo_manejo"] == "Aplicação Convencional (Taxa Fixa)"]
    area_fixa_ha = float(talhoes_fixos["area_ha"].sum())

    custo_medio_fixa = float(
        df[df["tipo_manejo"] == "Aplicação Convencional (Taxa Fixa)"]["custo_insumos_rs_ha"].mean()
    )
    custo_medio_vrt = float(
        df[df["tipo_manejo"] == "Manejo em Taxa Variável (VRT)"]["custo_insumos_rs_ha"].mean()
    )
    economia_insumo_ha = max(0.0, custo_medio_fixa - custo_medio_vrt)

    soja_fixa = df[
        (df["tipo_manejo"] == "Aplicação Convencional (Taxa Fixa)")
        & (df["cultura"].str.contains("Soja"))
    ]
    soja_vrt = df[
        (df["tipo_manejo"] == "Manejo em Taxa Variável (VRT)")
        & (df["cultura"].str.contains("Soja"))
    ]
    prod_soja_fixa = float(soja_fixa["produtividade_scha"].mean()) if len(soja_fixa) > 0 else 55.0
    prod_soja_vrt = float(soja_vrt["produtividade_scha"].mean()) if len(soja_vrt) > 0 else 65.0
    delta_prod_soja = max(0.0, prod_soja_vrt - prod_soja_fixa)
    receita_incremental_soja_ha = delta_prod_soja * 135.00

    beneficio_ha = economia_insumo_ha + receita_incremental_soja_ha
    beneficio_total_anual = beneficio_ha * area_fixa_ha

    custo_conversao_ha = 125.00
    investimento_total = custo_conversao_ha * area_fixa_ha
    roi_multiplicador = round(beneficio_total_anual / max(1.0, investimento_total), 2)

    return {
        "area_convencional_ha": round(area_fixa_ha, 1),
        "economia_insumos_ha_rs": round(economia_insumo_ha, 2),
        "ganho_produtividade_soja_scha": round(delta_prod_soja, 1),
        "receita_incremental_soja_ha_rs": round(receita_incremental_soja_ha, 2),
        "beneficio_total_ha_rs": round(beneficio_ha, 2),
        "beneficio_total_safra_rs": round(beneficio_total_anual, 2),
        "investimento_conversao_rs": round(investimento_total, 2),
        "roi_multiplicador": roi_multiplicador,
    }


def export_visual_reports(
    df: pd.DataFrame,
    output_dir: Optional[Path] = None,
) -> None:
    """Exporta gráficos estáticos Seaborn (300 DPI) e painel interativo Plotly."""
    target_dir = output_dir or (Path(__file__).resolve().parent / "relatorios_agro")
    target_dir.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", palette="muted")

    # 1. Produtividade por Fertilidade do Solo (V%) e Cultura
    resumo_p1 = responder_pergunta_1(df)
    ordem_fert = [
        "Crítica / Ácida (V < 50%)",
        "Média / Regular (V 50-65%)",
        "Excelente / Corrigida (V > 65%)",
    ]
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.barplot(
        data=resumo_p1,
        x="faixa_fertilidade_solo",
        y="produtividade_media_scha",
        hue="cultura",
        order=[o for o in ordem_fert if o in resumo_p1["faixa_fertilidade_solo"].values],
        palette="YlGn",
        ax=ax,
    )
    ax.set_title(
        "AgroPrecision — Produtividade Média (sc/ha) por Saturação por Bases (V%)",
        fontsize=13,
        fontweight="bold",
    )
    ax.set_xlabel("Faixa de Fertilidade do Solo (V%)", fontsize=11)
    ax.set_ylabel("Produtividade Média (sacas/ha)", fontsize=11)
    ax.legend(title="Cultura", fontsize=9)
    plt.tight_layout()
    fig.savefig(target_dir / "01_produtividade_por_fertilidade_solo.png", dpi=300)
    plt.close(fig)

    # 2. Margem Líquida (R$/ha): Manejo VRT vs Taxa Fixa Convencional
    resumo_p2 = responder_pergunta_2(df)
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.barplot(
        data=resumo_p2,
        x="cultura",
        y="margem_liquida_media_ha",
        hue="tipo_manejo",
        palette=["#10B981", "#F59E0B"],
        ax=ax,
    )
    ax.set_title(
        "AgroPrecision — Margem Líquida (R$/ha): Taxa Variável (VRT) vs. Convencional",
        fontsize=13,
        fontweight="bold",
    )
    ax.set_xlabel("Cultura", fontsize=11)
    ax.set_ylabel("Margem Líquida Média (R$/ha)", fontsize=11)
    ax.legend(title="Tipo de Manejo", fontsize=9)
    plt.tight_layout()
    fig.savefig(target_dir / "02_margem_vrt_vs_convencional.png", dpi=300)
    plt.close(fig)

    # 3. Painel Interativo Plotly
    fig_plotly = px.scatter(
        df,
        x="saturacao_bases_v_pct",
        y="produtividade_scha",
        size="area_ha",
        color="tipo_manejo",
        facet_col="cultura",
        hover_data=["talhao_id", "regiao", "ndvi_medio_vegetativo", "margem_liquida_rs_ha"],
        title="AgroPrecision Analytics — Saturação V% vs. Produtividade e Manejo VRT",
        labels={
            "saturacao_bases_v_pct": "Saturação por Bases V%",
            "produtividade_scha": "Produtividade (sc/ha)",
            "tipo_manejo": "Manejo Agronômico",
        },
        template="plotly_dark",
    )
    fig_plotly.write_html(str(target_dir / "painel_agro_interativo.html"))


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    print("=" * 80)
    print("🌾 AGROPRECISION: PIPELINE EXECUTIVO DE PRODUTIVIDADE & MANEJO VRT")
    print("=" * 80)

    pipeline = AgroAnalyticsPipeline()
    pipeline.gerar_dados_sinteticos()
    df_final = pipeline.engenharia_features_e_kpis()
    kpis = pipeline.calcular_kpis_executivos()

    print(f"✓ Base gerada e processada com {kpis['total_talhoes']} talhões comerciais ({kpis['area_total_ha']:,.1f} ha).")
    print(f"✓ Produtividade Média Soja: {kpis['produtividade_media_soja_scha']} sc/ha (Meta: 72.0 sc/ha)")
    print(f"✓ Produtividade Média Milho: {kpis['produtividade_media_milho_scha']} sc/ha (Meta: 115.0 sc/ha)")
    print(f"✓ Margem Líquida Média: R$ {kpis['margem_liquida_media_rs_ha']:,.2f} / ha")
    print(f"✓ Lucro Total da Safra: R$ {kpis['lucro_total_safra_rs']:,.2f}")

    print("\n--- PERGUNTA 1: Produtividade e Margem por Faixa de Fertilidade do Solo (Top 5) ---")
    print(responder_pergunta_1(df_final).head(5).to_string(index=False))

    print("\n--- PERGUNTA 2: Eficiência Econômica: Manejo VRT vs Aplicação Convencional ---")
    print(responder_pergunta_2(df_final).to_string(index=False))

    print("\n--- PERGUNTA 3: ROI de Conversão para Agricultura de Precisão (100% VRT) ---")
    for k, v in responder_pergunta_3(df_final).items():
        print(f"  • {k}: {v:,.2f}" if isinstance(v, float) else f"  • {k}: {v}")

    export_visual_reports(df_final, output_dir=base_dir / pipeline.config.output_dir)
    output_path = base_dir / "dataset_agrotech_talhoes.csv"
    df_final.to_csv(output_path, index=False, encoding="utf-8")
    print(f"\n✓ Relatórios 300 DPI, Plotly HTML e CSV exportados: {output_path.name}")
    print("=" * 80)


if __name__ == "__main__":
    main()
