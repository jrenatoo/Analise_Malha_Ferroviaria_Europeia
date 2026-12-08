import json
from math import radians, sin, cos, asin, sqrt
from pathlib import Path

# Coordenadas aproximadas dos centros das cidades (latitude, longitude).
cidades = [
    ('LIS', 'Lisboa', 'Portugal', 38.7223, -9.1393),
    ('MAD', 'Madrid', 'Espanha', 40.4168, -3.7038),
    ('PAR', 'Paris', 'França', 48.8566, 2.3522),
    ('BRU', 'Bruxelas', 'Bélgica', 50.8503, 4.3517),
    ('AMS', 'Amsterdã', 'Países Baixos', 52.3676, 4.9041),
    ('LUX', 'Luxemburgo', 'Luxemburgo', 49.6116, 6.1319),
    ('BER', 'Berlim', 'Alemanha', 52.5200, 13.4050),
    ('BRN', 'Berna', 'Suíça', 46.9480, 7.4474),
    ('VIE', 'Viena', 'Áustria', 48.2082, 16.3738),
    ('PRG', 'Praga', 'República Tcheca', 50.0755, 14.4378),
    ('BTS', 'Bratislava', 'Eslováquia', 48.1486, 17.1077),
    ('BUD', 'Budapeste', 'Hungria', 47.4979, 19.0402),
]

# Corredores selecionados manualmente; podem incluir baldeações.
# Não são trilhos individuais nem uma lista exaustiva de serviços.
seat = 'https://www.seat61.com/european-train-travel.htm'
inter = 'https://www.interrail.com/en/plan-your-trip/tips-and-tricks/trains-europe/trains-country/trains-luxembourg'
connections = [
    ('LIS','MAD','Via Entroncamento e Badajoz (e eventuais outras baldeações)', 'https://www.seat61.com/international-trains/trains-from-Lisbon.htm'),
    ('MAD','PAR','Via Barcelona', 'https://www.seat61.com/international-trains/trains-from-Madrid.htm'),
    ('PAR','BRU','Corredor Paris–Bruxelas', seat),
    ('PAR','LUX','Corredor Paris–Luxemburgo', inter),
    ('PAR','BRN','Via Basel', 'https://www.tgv-lyria.com/fr/en/destination/train-route/paris-bern'),
    ('PAR','BER','Corredor via Alemanha, sem passar por Bruxelas', 'https://www.b-europe.com/EN/Routes/Paris-Berlin'),
    ('BRU','AMS','Corredor Bruxelas–Amsterdã', seat),
    ('BRU','LUX','Corredor Bruxelas–Luxemburgo', inter),
    ('BRU','BER','Via Colônia', 'https://www.b-europe.com/EN/Destinations/Berlin'),
    ('AMS','BER','Corredor Amsterdã–Berlim', seat),
    ('LUX','BER','Corredor via Alemanha, com baldeações', 'https://www.seat61.com/international-trains/trains-from-Berlin.htm'),
    ('LUX','BRN','Via Mulhouse e Basel', 'https://www.rome2rio.com/Train/Bern/Luxembourg'),
    ('BRN','VIE','Via Zurique', 'https://www.rome2rio.com/Train/Bern/Vienna'),
    ('BER','VIE','Via Munique', 'https://www.seat61.com/international-trains/trains-from-Berlin.htm'),
    ('BER','PRG','Via Dresden', seat),
    ('VIE','PRG','Corredor Viena–Praga', 'https://www.seat61.com/trains-and-routes/prague-to-vienna-by-train.htm'),
    ('VIE','BTS','Corredor Viena–Bratislava', seat),
    ('VIE','BUD','Corredor Viena–Budapeste', seat),
    ('PRG','BTS','Via Brno', 'https://www.seat61.com/trains-and-routes/prague-to-budapest-by-train.htm'),
    ('BTS','BUD','Corredor Bratislava–Budapeste', 'https://www.seat61.com/trains-and-routes/prague-to-budapest-by-train.htm'),
]

def haversine(a, b):
    lat1, lon1, lat2, lon2 = map(radians, (*a, *b))
    h = sin((lat2-lat1)/2)**2 + cos(lat1)*cos(lat2)*sin((lon2-lon1)/2)**2
    return 2 * 6371 * asin(sqrt(min(1, h)))

nodes = [dict(id=i, name=n, country=p, lat=lat, lon=lon) for i,n,p,lat,lon in cidades]
coords = {n['id']: (n['lat'], n['lon']) for n in nodes}
edges = [dict(source=a, target=b, weight=haversine(coords[a],coords[b]), corridor=desc, reference=url) for a,b,desc,url in connections]
graph = dict(name='RailConnect', directed=False, weight_unit='km', weight_method='Haversine, raio terrestre 6371 km, sem arredondamento no cálculo', description='Grafo acadêmico simplificado de corredores ferroviários entre capitais selecionadas. As distâncias são geográficas, não ferroviárias. As arestas podem compartilhar trilhos reais e exigir baldeações.', nodes=nodes, edges=edges)
if __name__ == '__main__':
    path = Path(__file__).with_name('graph_europa.json')
    path.write_text(json.dumps(graph, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(f'Arquivo criado: {path.name}')
