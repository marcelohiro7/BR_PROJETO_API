# 🗺️ Dashboard Brasileiro de Homicídios e Suicídios

Dashboard interativo para análise de homicídios e suicídios por estado brasileiro, com visualizações históricas, análise preditiva e integração com Google Gemini AI.

## 📋 Funcionalidades

- **Mapa Coroplético Interativo** — visualização dos dados por UF com destaque ao clicar
- **Gráfico de Barras por Estado** — distribuição dos valores por UF em um ano selecionado
- **Ranking Dinâmico** — Top 10 estados, maior crescimento/queda e evolução histórica
- **Análise Preditiva** — projeções para 2024 via regressão estatística
- **Múltiplos Datasets** — homicídios totais, por gênero, suicídios e mais
- **Filtros sincronizados** — slider de anos e dropdown integrados

## 🚀 Como rodar

### Pré-requisitos

- Python 3.9+
- pip

### Instalação

**Windows:**
```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

**macOS / Linux:**
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Configurar variáveis de ambiente (opcional — para IA Gemini)

```bash
cp .env.example .env
# Edite o .env com sua GEMINI_API_KEY
```

### Iniciar o dashboard

```bash
python app.py
```

Acesse em: [http://localhost:8050](http://localhost:8050)

> O servidor de API de dados deve estar rodando em `http://127.0.0.1:8000` antes de iniciar o dashboard.

## 📁 Estrutura do Projeto

```
BR_UF_2024Projeto_api/
├── app.py                  # Aplicação principal Dash
├── requirements.txt        # Dependências Python
├── .env.example            # Exemplo de variáveis de ambiente
├── INSTRUCOES              # Instruções de execução
├── scripts/
│   └── BRASIL_SIMPLESJ.json  # GeoJSON dos estados brasileiros
└── relatorios/
    ├── previsoes_2024.csv    # Projeções geradas pela análise preditiva
    └── *.png                 # Gráficos exportados
```

## 🔑 Variáveis de Ambiente

| Variável         | Descrição                                   | Obrigatório |
|------------------|---------------------------------------------|-------------|
| `GEMINI_API_KEY` | Chave da API do Google Gemini               | Não*        |

*Necessária apenas se integrar a análise por IA Gemini.

## 🛠️ Tecnologias

- [Dash](https://dash.plotly.com/) — framework para dashboards interativos
- [Plotly](https://plotly.com/) — gráficos interativos
- [Pandas](https://pandas.pydata.org/) — manipulação de dados
- [Dash Bootstrap Components](https://dash-bootstrap-components.opensource.faculty.ai/) — layout responsivo
- [Google Gemini AI](https://aistudio.google.com/) — análise inteligente (opcional)

## 📊 Fontes de Dados

Os dados são consumidos via API local (`http://127.0.0.1:8000/api/datasets/`) e incluem:

- `homicidios_totais`
- `homicidios-homens`
- `homicidios-mulheres`
- `suicidio-de-mulheres`
- `suicidios-de-homens`
- `suicidios`
