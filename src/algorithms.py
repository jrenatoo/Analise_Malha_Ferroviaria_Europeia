import json
import heapq
from math import radians, sin, cos, asin, sqrt, inf
from pathlib import Path

import networkx as nx


# Carrega o JSON e monta um grafo ponderado e não direcionado.
def carregar_grafo():
    arquivo = Path(__file__).resolve().parents[1] / 'docs/data/graph_europa.json'
    with arquivo.open(encoding='utf-8') as f:
        dados = json.load(f)

    grafo = nx.Graph()
    for cidade in dados['nodes']:
        grafo.add_node(cidade['id'], **cidade)
    for aresta in dados['edges']:
        grafo.add_edge(aresta['source'], aresta['target'], weight=aresta['weight'])
    return grafo


# Distância geográfica entre duas cidades (heurística do A*).
def haversine(grafo, a, b):
    lat1, lon1 = map(radians, (grafo.nodes[a]['lat'], grafo.nodes[a]['lon']))
    lat2, lon2 = map(radians, (grafo.nodes[b]['lat'], grafo.nodes[b]['lon']))
    h = sin((lat2-lat1)/2)**2 + cos(lat1)*cos(lat2)*sin((lon2-lon1)/2)**2
    return 2 * 6371 * asin(sqrt(min(1, h)))


# Busca comum a Dijkstra e A*: retorna caminho, custo e nós visitados.
def busca(grafo, origem, destino, heuristica):
    dist = {origem: 0}
    anterior = {}
    visitados = set()
    fila = [(heuristica(origem), origem)]

    while fila:
        _, atual = heapq.heappop(fila)
        if atual in visitados:
            continue
        visitados.add(atual)

        if atual == destino:
            caminho = [destino]
            while caminho[-1] != origem:
                caminho.append(anterior[caminho[-1]])
            return caminho[::-1], dist[destino], len(visitados)

        for vizinho, dados in grafo[atual].items():
            novo_custo = dist[atual] + dados['weight']
            if novo_custo < dist.get(vizinho, inf):
                dist[vizinho] = novo_custo
                anterior[vizinho] = atual
                prioridade = novo_custo + heuristica(vizinho)
                heapq.heappush(fila, (prioridade, vizinho))

    return [], inf, len(visitados)


def dijkstra(grafo, origem, destino):
    # Prioridade = custo acumulado g(n).
    return busca(grafo, origem, destino, lambda n: 0)


def astar(grafo, origem, destino):
    # Prioridade = g(n) + h(n).
    return busca(grafo, origem, destino, lambda n: haversine(grafo, n, destino))


# Kruskal: escolhe arestas em ordem crescente, evitando ciclos.
def kruskal(grafo):
    arvore = nx.Graph()
    arvore.add_nodes_from(grafo.nodes(data=True))
    pai = {no: no for no in grafo}

    def raiz(no):
        while pai[no] != no:
            no = pai[no]
        return no

    arestas = sorted(grafo.edges(data=True), key=lambda e: e[2]['weight'])
    for a, b, dados in arestas:
        raiz_a, raiz_b = raiz(a), raiz(b)
        if raiz_a != raiz_b:
            arvore.add_edge(a, b, **dados)
            pai[raiz_b] = raiz_a
        if arvore.number_of_edges() == grafo.number_of_nodes() - 1:
            break
    return arvore


def mostrar_rota(grafo, nome, resultado):
    caminho, distancia, visitados = resultado
    nomes = [grafo.nodes[n]['name'] for n in caminho]
    print(f'{nome}: {" -> ".join(nomes)}')
    print(f'Distância: {distancia:.2f} km | Nós visitados: {visitados}')


if __name__ == '__main__':
    G = carregar_grafo()
    mst = kruskal(G)
    origem, destino = 'BRN', 'VIE'
    print(f'Rede original: {G.number_of_nodes()} cidades, {G.number_of_edges()} conexões')
    print(f'Rede mínima: {mst.number_of_edges()} conexões\n')

    resultado_d = dijkstra(G, origem, destino)
    resultado_a = astar(G, origem, destino)
    resultado_mst = dijkstra(mst, origem, destino)
    mostrar_rota(G, 'Dijkstra', resultado_d)
    mostrar_rota(G, 'A*', resultado_a)
    mostrar_rota(mst, 'Dijkstra na MST', resultado_mst)

    custo_original = G.size(weight='weight')
    custo_mst = mst.size(weight='weight')
    aumento = 100 * (resultado_mst[1] / resultado_d[1] - 1)
    reducao = 100 * (1 - custo_mst / custo_original)
    print(f'\nAumento do percurso: {aumento:.2f}%')
    print(f'Redução do peso total da rede: {reducao:.2f}%')
