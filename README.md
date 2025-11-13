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

## Relatório Final

O relatório final consolidará a metodologia, os resultados obtidos e a interpretação estatística das diferenças entre REST e GraphQL, apresentando conclusões baseadas nos dados coletados.

**[Relatório Final](docs/Relatorio_Final.pdf)**

## Setup

* **Linguagem:** Python 3.12
* **APIs:** GitHub REST API v3 e GitHub GraphQL API v1
* **Ferramentas:** Requests/httpx, Pandas, Matplotlib

## Contributing

Este projeto é desenvolvido por [Gabriel Ramos Ferreira](https://github.com/gramos22) e [João Pedro Braga](https://github.com/joaopedro-braga).  
Contribuições são bem-vindas, mas por favor, entre em contato conosco antes de propor mudanças significativas.

## Referências

* [Link para o cronograma do laboratório](https://github.com/joaopauloaramuni/laboratorio-de-experimentacao-de-software/tree/main/CRONOGRAMA)
