# 🌾 AgroPrecision Analytics — Otimização de Produtividade (sc/ha), Eficiência de Insumos e Agricultura de Precisão

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Pandas](https://img.shields.io/badge/Pandas-Vectorized%20Pipeline-150458?style=for-the-badge&logo=pandas&logoColor=white)](https://pandas.pydata.org/)
[![Seaborn](https://img.shields.io/badge/Seaborn-300%20DPI%20Charts-4C72B0?style=for-the-badge)](https://seaborn.pydata.org/)
[![Plotly](https://img.shields.io/badge/Plotly-Interactive%20HTML-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)](https://plotly.com/)
[![Pytest](https://img.shields.io/badge/Pytest-10%2F10%20Passed%20(100%25)-brightgreen?style=for-the-badge&logo=pytest&logoColor=white)](https://pytest.org)
[![CI Pipeline](https://github.com/wendellbarbosacosta-cmyk/agroprecision-agtech-analytics/actions/workflows/ci.yml/badge.svg)](https://github.com/wendellbarbosacosta-cmyk/agroprecision-agtech-analytics/actions)
[![PEP 8](https://img.shields.io/badge/Code%20Style-PEP%208-10B981?style=for-the-badge)](https://peps.python.org/pep-0008/)

> **Projeto Executivo de Portfólio de Data Analytics** focado no setor de **AgTech, Agronegócio de Precisão e Produção de Grãos (Soja e Milho Safrinha)**.  
> Auditoria de **550 talhões comerciais (71.725,3 hectares)** diagnosticando o impacto da acidez do solo (`V% < 50%`), a eficiência do **Manejo em Taxa Variável (VRT)** frente à aplicação convencional e o retorno financeiro de conversão integral da lavoura.

---

## 📌 1. Contexto do Problema de Negócio

Em operações de grande escala de grãos no Cerrado e Sul do país, a margem operacional por hectare é pressionada pela volatilidade das commodities e pelo alto custo dos fertilizantes NPK. A operação monitorada enfrentava três gargalos críticos:
1. **Quebra de Produtividade:** Talhões abaixo das metas técnicas (**72,0 sc/ha na Soja** e **115,0 sc/ha no Milho Safrinha**).
2. **Superdosagem em Taxa Fixa:** Aplicação uniforme de insumos (~412 kg/ha de NPK a **R$ 3.171–3.200/ha**) desperdiçando fertilizantes em manchas férteis e subnutrindo áreas deficientes.
3. **Acidez Subsuperficial de Solo:** Talhões com saturação por bases crítica (`V% < 50%`) apresentando baixo vigor vegetativo (NDVI) e perdas expressivas de margem.

---

## 🎯 2. Regras Agronômicas & KPIs Consolidados da Safra

| Indicador Agronômico / Financeiro | Valor Auditado (550 Talhões) | Benchmark Técnico | Diagnóstico |
| :--- | :---: | :---: | :--- |
| **Área Total Monitorada** | **71.725,3 ha** | — | 5 polos produtores brasileiros |
| **Produtividade Média Soja** | **67,2 sc/ha** | `>= 72,0 sc/ha` | Puxada para baixo pela Taxa Fixa (`60,5 sc/ha`) |
| **Produtividade Média Milho Safrinha** | **110,8 sc/ha** | `>= 115,0 sc/ha` | VRT alcança **126,9 sc/ha** |
| **Margem Líquida Média** | **R$ 5.417,91 / ha** | Maximizado | Lucro total da safra: **R$ 388,60 Milhões** |
| **Fertilidade do Solo (`V%`)** | 3 faixas (`<50%`, `50-65%`, `>65%`) | `V% > 65%` | Correlação direta com NDVI e colheita |

---

## 🔍 3. Storytelling Executivo: Resposta às 3 Perguntas Críticas

### ❓ Pergunta 1: Qual o impacto da acidez e saturação por bases (`V%`) na produtividade e margem da lavoura?
* **Diagnóstico Quantitativo:**
  * Na **Soja**, talhões com solo corrigido (`V > 65%`) produzem **75,8 sc/ha** com margem líquida de **R$ 7.675,81/ha**, contra queda severa em solos ácidos (`V < 50%`).
  * No **Milho Safrinha**, áreas com `V > 65%` entregam **126,0 sc/ha** (margem **R$ 5.224,82/ha**) versus apenas **94,4 sc/ha** em solo ácido (**R$ 2.692,70/ha** — perda de **R$ 2.532/ha**).
* **Decisão de Negócio:** Priorizar calagem profunda e gessagem corretiva nos talhões de `V% < 50%`.

### ❓ Pergunta 2: Qual a eficiência econômica do Manejo em Taxa Variável (VRT) vs. Taxa Fixa Convencional?
* **Diagnóstico Quantitativo:**
  * **Soja:** VRT produz **75,6 sc/ha** com custo de **R$ 2.481,62/ha** (margem **R$ 7.726,12/ha**), frente a **60,5 sc/ha** e **R$ 3.171,78/ha** na Taxa Fixa (margem **R$ 4.999,23/ha** — diferencial de **+R$ 2.726,89/ha**).
  * **Milho Safrinha:** VRT produz **126,9 sc/ha** (margem **R$ 5.391,83/ha**) contra **100,2 sc/ha** na Taxa Fixa (margem **R$ 3.010,18/ha** — diferencial de **+R$ 2.381,65/ha**).

### ❓ Pergunta 3: Qual o ROI de converter 100% da área convencional (40.763,9 ha) para Agricultura de Precisão (VRT)?
* **Investimento Necessário (R$ 125,00/ha em grade amostral e telemetria):** **R$ 5.095.487,50**.
* **Benefício Financeiro Incremental na Safra:** **R$ 111.677.705,28** (**R$ 702,89/ha** em economia média de insumos + **R$ 2.036,73/ha** em produtividade adicional de soja).
* **Retorno Financeiro:** **ROI de 21,92x** logo na primeira safra.

---

## 📈 4. Visualizações Analíticas (300 DPI & Plotly HTML)

Ao executar `python pipeline_agrotech_analytics.py`, são gerados em `relatorios_agro/`:

### Produtividade Média (sc/ha) por Saturação por Bases (V%)
![Produtividade por Fertilidade do Solo](./relatorios_agro/01_produtividade_por_fertilidade_solo.png)

### Margem Líquida (R$/ha): Taxa Variável (VRT) vs. Convencional
![Margem VRT vs Convencional](./relatorios_agro/02_margem_vrt_vs_convencional.png)

* **Painel Interativo Web:** [`relatorios_agro/painel_agro_interativo.html`](./relatorios_agro/painel_agro_interativo.html) (Plotly Dark Theme cruzando Saturação V%, Produtividade, Cultura e Tipo de Manejo).

---

## 🛠️ 5. Como Executar Localmente

```bash
git clone https://github.com/wendellbarbosacosta-cmyk/agroprecision-agtech-analytics.git
cd agroprecision-agtech-analytics
python -m venv .venv
.\.venv\Scripts\Activate.ps1   # Windows PowerShell (ou source .venv/bin/activate no Linux/macOS)
pip install -r requirements.txt
pytest -v
python pipeline_agrotech_analytics.py
```

---

## 👤 Autor

**Wendell Barbosa Costa**  
*Tech Lead & Especialista em Análise de Dados, AgTech & Inteligência de Negócio*  
* Perfil GitHub: [@wendellbarbosacosta-cmyk](https://github.com/wendellbarbosacosta-cmyk)

---

## 📅 Auditoria e Certificação Técnica
- **Data da Auditoria e Validação:** 12/12/2026
- **Status da Validação:** 10/10 testes unitários aprovados (Pytest), geração sintética 100% vetorizada em NumPy/Pandas, gráficos 300 DPI e CI/CD ativo via GitHub Actions.
