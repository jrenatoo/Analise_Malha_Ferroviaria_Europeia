# RailConnect — Análise de eficiência e redundância da malha ferroviária europeia

Projeto final da disciplina DCA3702 — Algoritmos e Estrutura de Dados II, UFRN.

## Identificação

**Professor:** Ivanovitch Medeiros Dantas da Silva

### Integrantes

| Nome completo | Matrícula |
| --- | --- |
| JOSE RENATO DE ARAUJO RIBEIRO | 20260073409 |
| MARCELO JORGE OLIVEIRA DE ALBUQUERQUE MELO | 20210051851 |

### Divisão das atividades

| Integrante | Responsabilidades |
| --- | --- |
| José Renato | Escolha e definição do tema, algoritmos, desenvolvimento do simulador web, organização do repositório e publicação no GitHub Pages. |
| Marcelo Jorge | Preparação e organização da base de dados, notebook e validação dos resultados, edição do vídeo de apresentação. |

## Links

- [Simulador interativo (GitHub Pages)](https://jrenatoo.github.io/Analise_Malha_Ferroviaria_Europeia/)
- [Vídeo da Apresentação (Youtube)](https://youtu.be/MK90gWyV_5U)

## 1. Problema e objetivo

O projeto investiga como a redundância de uma rede ferroviária influencia a eficiência dos deslocamentos entre capitais europeias. Para isso, são comparados os algoritmos de caminhos mínimos Dijkstra e A* e, com Kruskal, é construída uma árvore geradora mínima (MST). Os percursos na rede original são comparados com os percursos na árvore para avaliar o impacto da remoção de conexões.

## 2. Modelagem e dados

A rede é representada por um grafo ponderado e não direcionado, com 12 capitais selecionadas da Europa Ocidental e Central e 20 conexões. Os vértices representam capitais, as arestas representam corredores ferroviários selecionados manualmente e os pesos correspondem à distância geográfica em quilômetros, calculada pela fórmula de Haversine (raio terrestre de 6.371 km).

As capitais são Lisboa, Madrid, Paris, Bruxelas, Amsterdã, Luxemburgo, Berlim, Berna, Viena, Praga, Bratislava e Budapeste.

Os dados e as referências dos corredores estão em [`docs/data/graph_europa.json`](docs/data/graph_europa.json), e o script de geração está em [`docs/data/gerar_graph.py`](docs/data/gerar_graph.py). As referências incluem [The Man in Seat 61](https://www.seat61.com/european-train-travel.htm), [Interrail](https://www.interrail.com/), [TGV Lyria](https://www.tgv-lyria.com/), [SNCB International](https://www.b-europe.com/) e [Rome2Rio](https://www.rome2rio.com/). O mapa-base do simulador é do [Natural Earth](https://www.naturalearthdata.com/), em domínio público.

**Limitações:** trata-se de um modelo acadêmico simplificado. As conexões podem incluir baldeações e compartilhar trechos ferroviários reais. As distâncias são geográficas, não a extensão dos trilhos. Portanto, a redução do peso total não representa uma economia financeira ou de infraestrutura física, e a redundância analisada é a do grafo abstrato. O modelo não inclui horários, tarifas ou disponibilidade de serviços.

## 3. Algoritmos

- **Dijkstra:** encontra o caminho de menor peso, priorizando o custo acumulado `g(n)`.
- **A*:** utiliza a prioridade `g(n) + h(n)`, em que `h(n)` é a distância de Haversine até o destino. Essa heurística é consistente para os pesos geográficos utilizados.
- **Kruskal:** ordena as arestas por peso e seleciona as que não formam ciclos, construindo uma árvore geradora mínima. Em seguida, Dijkstra calcula os percursos na árvore para comparação com a rede original.

As implementações estão em Python e JavaScript. O NetworkX é utilizado para representar o grafo em Python e validar os custos dos caminhos mínimos e da MST no notebook. O simulador executa os algoritmos no navegador, sem servidor back-end.

## 4. Resultados

O notebook valida os 66 pares distintos de capitais e o custo da MST em comparação com o NetworkX.

| Indicador | Resultado |
| --- | ---: |
| Capitais | 12 |
| Arestas originais | 20 |
| Arestas na MST | 11 |
| Peso total original | 8.377,89 km |
| Peso total da MST | 3.815,43 km |
| Redução do peso total | 54,46% |
| Aumento médio dos percursos | 19,43% |

Exemplo: percurso Berna → Viena.

| Indicador | Resultado |
| --- | ---: |
| Distância na rede original (Dijkstra e A*) | 683,66 km |
| Nós visitados por Dijkstra | 6 |
| Nós visitados por A* | 2 |
| Distância na MST | 1.779,90 km |
| Aumento do percurso | 160,35% |

O aumento percentual de cada percurso é dado por `100 × (distância na MST / distância original − 1)`. A média considera igualmente os 66 pares. Os resultados mostram que a árvore geradora mínima mantém a conectividade com menor peso total, mas pode aumentar significativamente as distâncias dos percursos. A* pode reduzir o número de nós visitados, dependendo da origem e do destino.

## 5. Organização do repositório

```text
.
├── docs/
│   ├── data/
│   │   ├── gerar_graph.py
│   │   └── graph_europa.json
│   ├── index.html
│   ├── style.css
│   ├── script.js
│   └── mapa.svg
├── notebooks/
│   └── analise.ipynb
├── src/
│   └── algorithms.py
├── .gitignore
├── requirements.txt
└── README.md
```

## 6. Como reproduzir

Clone o repositório e instale as dependências (Python 3, macOS/Linux):

```bash
git clone https://github.com/jrenatoo/Analise_Malha_Ferroviaria_Europeia.git
cd Analise_Malha_Ferroviaria_Europeia
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Para regenerar os dados e executar os algoritmos:

```bash
python docs/data/gerar_graph.py
python src/algorithms.py
```

Para reproduzir a análise, abra `notebooks/analise.ipynb` no VS Code com a extensão Jupyter, selecione o ambiente `.venv` como kernel e execute todas as células.

Para executar o simulador localmente:

```bash
python -m http.server 8000 --directory docs
```

Acesse `http://localhost:8000`. Também é possível utilizar diretamente o simulador publicado no GitHub Pages.

## 7. Declaração de uso de inteligência artificial

O ChatGPT (OpenAI, modelo GPT-6.2) foi utilizado como ferramenta de apoio ao desenvolvimento do projeto, conforme descrito na tabela abaixo.

| Modelo | Etapa | Como foi usado | Como o resultado foi revisado |
| --- | --- | --- | --- |
| ChatGPT (OpenAI), GPT-6.2 | Preparação dos dados e notebook | Apoio à organização da base de dados, à geração do arquivo JSON, ao cálculo das distâncias geográficas e à elaboração do notebook de análise. | Geração do JSON executada localmente e resultados analisados no notebook. |
| ChatGPT (OpenAI), GPT-6.2 | Algoritmos e página web | Apoio à implementação de Dijkstra, A* e Kruskal em Python e JavaScript e à elaboração da interface interativa em HTML, CSS e JavaScript. | Custos dos caminhos e da árvore geradora mínima comparados com o NetworkX no notebook; simulador conferido localmente e após publicação no GitHub Pages. |
| ChatGPT (OpenAI), GPT-6.2 | README | Redação da primeira versão da documentação do projeto. | Texto revisado e ajustado durante a preparação da documentação. |

Os integrantes são responsáveis pelo conteúdo entregue e pela compreensão dos algoritmos, dos resultados e das limitações do modelo.
