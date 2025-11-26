# LAB05: GraphQL vs REST - Um Experimento Controlado

## Visão Geral

Este repositório contém o código e a documentação para o Laboratório 05 de Experimentação de Software do curso de Engenharia de Software. O objetivo principal é avaliar quantitativamente os benefícios da adoção de APIs GraphQL em comparação com APIs REST, analisando seu desempenho e o tamanho das respostas retornadas para consultas equivalentes.

Para isso, conduziremos um experimento controlado que compara ambas as abordagens em cenários equivalentes, utilizando consultas reais às APIs públicas do GitHub.

## Questões de Pesquisa

Este laboratório aborda as seguintes questões de pesquisa:

* **RQ01:** Respostas às consultas GraphQL são mais rápidas que respostas às consultas REST?
* **RQ02:** Respostas às consultas GraphQL têm tamanho menor que respostas às consultas REST?

## Métricas

As seguintes métricas serão utilizadas para responder às questões de pesquisa:

* **Tempo de resposta (ms):** Intervalo entre o envio da requisição e a chegada da resposta.
* **Tamanho da resposta (bytes):** Tamanho total do payload retornado pela API.

## Processo de Desenvolvimento

O processo de desenvolvimento será dividido em três etapas:

1. **Lab05S01:** Desenho do experimento e preparação do ambiente (scripts, consultas, definição de métricas).
2. **Lab05S02:** Execução do experimento, análise estatística e elaboração do relatório final.
3. **Lab05S03:** Criação de um dashboard para exibição dos resultados, incluindo gráficos comparativos entre REST e GraphQL.

Verifique também o [Planejamento do experimento](docs/planejamento-experimento.md)

## Relatório Final

O relatório final consolidará a metodologia, os resultados obtidos e a interpretação estatística das diferenças entre REST e GraphQL, apresentando conclusões baseadas nos dados coletados.

**[Relatório Final](docs/Relatorio_Final.pdf)**

## Arquitetura do Sistema

O sistema segue as boas práticas de **arquitetura limpa** com quatro camadas principais:

1. **Domínio** – Entidades puras (`QueryLevel`, `MeasurementResult`, configurações do experimento).
2. **Aplicação** – Orquestração dos tratamentos (`MeasurementService`, `GraphQLRunner`, `RestRunner`).
3. **Infraestrutura** – Clientes HTTP, templates das consultas, persistência em CSV com Pandas e carregamento de `.env`.
4. **Interface** – CLI (`app.main`) consumida via `python main.py` ou `python -m app.main`.

## Consultas e Tratamentos

| Nível | GraphQL | Equivalente REST |
| ----- | ------- | ---------------- |
| **Simples** | `LIST_POPULAR_REPOS`: busca repositórios globais ordenados por estrelas (conta releases, issues e PRs). | `GET /search/repositories` + `GET /repos/{owner}/{repo}/issues` (totais/fechadas) + `GET /search/issues` (PRs mesclados) + `GET /repos/{owner}/{repo}/releases`. |
| **Médio** | `LIST_POPULAR_REPOS_WITH_ACTIVITY`: adiciona watchers, últimas *N* issues abertas (rótulos, autor, comentários) e últimos *N* PRs abertos. | Passos do nível simples + `GET /repos/{owner}/{repo}`, `GET /repos/{owner}/{repo}/issues?state=open`, `GET /repos/{owner}/{repo}/pulls?state=open`. |
| **Complexo** | `ORGANIZATION_PORTFOLIO`: foca em uma organização, reunindo releases, colaboradores, histórico de commits do branch padrão, issues abertas e PRs mesclados. | `GET /orgs/{org}/repos`, `GET /repos/{org}/{repo}` (branch padrão), `GET /contributors`, `GET /commits`, `GET /issues`, `GET /pulls?state=closed`, `GET /releases`. |

Cada tratamento executa todas as requisições necessárias sequencialmente, registrando o tempo total e a soma dos bytes retornados.

## Setup

* **Linguagem:** Python 3.12
* **APIs:** GitHub REST API v3 e GitHub GraphQL API v1
* **Ferramentas:** Requests, Pandas, CSV, python-dotenv, Google Colab

### Passo a passo local (Windows PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -e .
Copy-Item .env.example .env
# Edite .env e informe seu GITHUB_TOKEN
py .\main.py --runs 3 --levels simple medium complex
```

O script gera `data/measurements.csv` com colunas `timestamp`, `api_provider`, `query_level`, `duration_ms`, `response_bytes` e `status_summary` (um log das respostas HTTP executadas).

### Execução em Google Colab

1. Crie um novo notebook e defina `GITHUB_TOKEN` como variável de ambiente (não versionar).
2. Clone o repositório e instale as dependências:

	```python
	!git clone https://github.com/gramos22/graphql-vs-rest-um-experimento-controlado.git
	%cd graphql-vs-rest-um-experimento-controlado
	!pip install -q requests pandas python-dotenv
	!python main.py --runs 3 --levels simple medium complex --token "${GITHUB_TOKEN}"
	```

3. Faça download do `data/measurements.csv`

## Contributing

Este projeto é desenvolvido por [Gabriel Ramos Ferreira](https://github.com/gramos22) e [João Pedro Braga](https://github.com/joaopedro-braga).  
Contribuições são bem-vindas, mas por favor, entre em contato conosco antes de propor mudanças significativas.

## Referências

* [Link para o cronograma do laboratório](https://github.com/joaopauloaramuni/laboratorio-de-experimentacao-de-software/tree/main/CRONOGRAMA)
