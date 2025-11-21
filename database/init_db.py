import sqlite3
import os

def init_database():
    db_path = 'database/ecommerce.db'
    
    if os.path.exists(db_path):
        os.remove(db_path)
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute('''
    CREATE TABLE categorias (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        slug TEXT NOT NULL UNIQUE,
        descricao TEXT,
        ordem INTEGER DEFAULT 0
    )
    ''')
    
    cursor.execute('''
    CREATE TABLE produtos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        slug TEXT NOT NULL UNIQUE,
        descricao TEXT,
        especificacoes TEXT,
        preco_original REAL NOT NULL,
        preco_pix REAL NOT NULL,
        preco_parcelado REAL NOT NULL,
        parcelas INTEGER DEFAULT 12,
        categoria_id INTEGER,
        imagem_principal TEXT,
        imagens_adicionais TEXT,
        estoque INTEGER DEFAULT 0,
        destaque INTEGER DEFAULT 0,
        novidade INTEGER DEFAULT 0,
        frete_gratis INTEGER DEFAULT 0,
        desconto_percentual INTEGER DEFAULT 0,
        data_cadastro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (categoria_id) REFERENCES categorias (id)
    )
    ''')
    
    cursor.execute('''
    CREATE TABLE noticias (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        titulo TEXT NOT NULL,
        slug TEXT NOT NULL UNIQUE,
        conteudo TEXT,
        imagem TEXT,
        data_publicacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    categorias = [
        ('Linha Delta', 'linha-delta', 'Estações de energia portáteis da linha Delta', 1),
        ('Linha River', 'linha-river', 'Estações de energia portáteis da linha River', 2),
        ('Baterias Extra Delta', 'baterias-extra-delta', 'Baterias adicionais para linha Delta', 3),
        ('Painéis Solares', 'paineis-solares', 'Painéis solares portáteis', 4),
        ('KITs e Combos', 'kits-combos', 'Kits completos com baterias e painéis', 5),
        ('Acessórios', 'acessorios', 'Acessórios para estações de energia', 6)
    ]
    
    cursor.executemany('INSERT INTO categorias (nome, slug, descricao, ordem) VALUES (?, ?, ?, ?)', categorias)
    
    produtos = [
        (
            'EcoFlow DELTA PRO - Estação De Energia Portátil de 3600Wh',
            'ecoflow-delta-pro-3600wh',
            'A DELTA PRO é uma estação de energia portátil com capacidade de 3600Wh, ideal para uso doméstico em emergências ou para uso externo.',
            'Capacidade: 3600Wh | Potência: 3600W | Entradas: Solar, AC, Carro | Saídas: AC, USB-A, USB-C, DC',
            19999.00,
            17999.00,
            18999.00,
            12,
            1,
            'https://images.unsplash.com/photo-1509391366360-2e959784a276?w=800',
            '',
            10,
            1,
            0,
            1,
            10,
            None
        ),
        (
            'EcoFlow DELTA 2 - Estação De Energia Portátil de 1024Wh',
            'ecoflow-delta-2-1024wh',
            'DELTA 2 oferece 1024Wh de capacidade com carregamento rápido e múltiplas opções de entrada.',
            'Capacidade: 1024Wh | Potência: 1800W | Carregamento: 0-80% em 50min | Peso: 12kg',
            6999.00,
            6884.00,
            6950.00,
            12,
            1,
            'https://images.unsplash.com/photo-1509391366360-2e959784a276?w=800',
            '',
            15,
            1,
            0,
            0,
            1,
            None
        ),
        (
            'EcoFlow RIVER 3 - Estação De Energia Portátil de 245Wh',
            'ecoflow-river-3-245wh',
            'Compacta e portátil, a RIVER 3 é perfeita para camping e viagens.',
            'Capacidade: 245Wh | Potência: 600W | Peso: 3.8kg | Portátil',
            2439.00,
            2195.00,
            2350.00,
            10,
            2,
            'https://images.unsplash.com/photo-1473341304170-971dccb5ac1e?w=800',
            '',
            20,
            1,
            1,
            0,
            10,
            None
        ),
        (
            'EcoFlow Delta Black (E980) - Estação De Energia Portátil de 980Wh',
            'ecoflow-e980-980wh',
            'Edição limitada com design elegante em preto e capacidade de 980Wh.',
            'Capacidade: 980Wh | Potência: 1800W | Design Premium | Edição Limitada',
            4999.00,
            4499.10,
            4750.00,
            12,
            1,
            'https://images.unsplash.com/photo-1509391366360-2e959784a276?w=800',
            '',
            8,
            1,
            1,
            0,
            9,
            None
        ),
        (
            'EcoFlow DELTA 3 Plus - Estação De Energia Portátil 2200W / 1024Wh',
            'ecoflow-delta-3-plus',
            'Nova geração com 2200W de potência e tecnologia avançada.',
            'Capacidade: 1024Wh | Potência: 2200W | Tecnologia X-Stream | Wi-Fi integrado',
            8999.00,
            8099.10,
            8500.00,
            12,
            1,
            'https://images.unsplash.com/photo-1509391366360-2e959784a276?w=800',
            '',
            12,
            1,
            0,
            1,
            10,
            None
        ),
        (
            'EcoFlow River 3 PLUS - Estação De Energia Portátil 286Wh',
            'ecoflow-river-3-plus',
            'Versão aprimorada da RIVER 3 com mais capacidade.',
            'Capacidade: 286Wh | Potência: 600W | Carregamento Solar | Portátil',
            3059.00,
            2753.00,
            2900.00,
            10,
            2,
            'https://images.unsplash.com/photo-1473341304170-971dccb5ac1e?w=800',
            '',
            18,
            1,
            1,
            0,
            10,
            None
        ),
        (
            'KIT - Ecoflow DELTA 2 + Painel 220W',
            'kit-delta-2-painel-220w',
            'Kit completo com DELTA 2 e painel solar de 220W para energia sustentável.',
            'Inclui: DELTA 2 1024Wh + Painel Solar 220W | Energia Solar | Sustentável',
            8724.00,
            8349.00,
            8550.00,
            12,
            5,
            'https://images.unsplash.com/photo-1509391366360-2e959784a276?w=800',
            '',
            10,
            1,
            0,
            0,
            4,
            None
        ),
        (
            'KIT - Ecoflow DELTA PRO + Painel 220W',
            'kit-delta-pro-painel-220w',
            'Kit premium com DELTA PRO e painel solar de 220W.',
            'Inclui: DELTA PRO 3600Wh + Painel Solar 220W | Máxima capacidade | Solar',
            20259.00,
            17999.00,
            19000.00,
            12,
            5,
            'https://images.unsplash.com/photo-1509391366360-2e959784a276?w=800',
            '',
            5,
            1,
            0,
            1,
            11,
            None
        ),
        (
            'Painel Solar Portátil 220W',
            'painel-solar-220w',
            'Painel solar dobrável de 220W com eficiência superior.',
            'Potência: 220W | Dobrável | Eficiência: 23% | Resistente à água',
            2499.00,
            2249.00,
            2350.00,
            10,
            4,
            'https://images.unsplash.com/photo-1509391366360-2e959784a276?w=800',
            '',
            25,
            0,
            0,
            1,
            10,
            None
        ),
        (
            'Painel Solar Portátil 160W',
            'painel-solar-160w',
            'Painel solar compacto de 160W ideal para River.',
            'Potência: 160W | Compacto | Portátil | IP67',
            1899.00,
            1709.00,
            1800.00,
            10,
            4,
            'https://images.unsplash.com/photo-1509391366360-2e959784a276?w=800',
            '',
            30,
            0,
            0,
            0,
            10,
            None
        ),
        (
            'EcoFlow WAVE 2 Ar Condicionado Portátil / Com Bateria',
            'ecoflow-wave-2-ar-condicionado',
            'Ar condicionado portátil com bateria integrada para uso em qualquer lugar.',
            'Potência de Refrigeração: 5100 BTU | Bateria Integrada | Portátil | Silencioso',
            11499.00,
            10349.00,
            10900.00,
            12,
            6,
            'https://images.unsplash.com/photo-1631545806609-a8e87ac4e7b1?w=800',
            '',
            6,
            1,
            1,
            0,
            10,
            None
        )
    ]
    
    cursor.executemany('''
        INSERT INTO produtos (
            nome, slug, descricao, especificacoes, preco_original, preco_pix, 
            preco_parcelado, parcelas, categoria_id, imagem_principal, 
            imagens_adicionais, estoque, destaque, novidade, frete_gratis, 
            desconto_percentual, data_cadastro
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', produtos)
    
    noticias = [
        (
            'Como Selecionar o Ecoflow',
            'como-selecionar-ecoflow',
            'Nesse artigo mostramos como especificar a bateria Ecoflow correta para sua aplicação. Aprenda a escolher baseado em suas necessidades de energia.',
            'https://images.unsplash.com/photo-1509391366360-2e959784a276?w=800',
            None
        ),
        (
            'Baterias EcoFlow: A Solução Essencial para Quedas de Energia',
            'baterias-ecoflow-solucao-queda-energia',
            'As baterias Ecoflow são as melhores opção para ter energia elétrica disponível em caso de falha de energia. Descubra como elas podem proteger sua casa.',
            'https://images.unsplash.com/photo-1473341304170-971dccb5ac1e?w=800',
            None
        ),
        (
            'Comparação de baterias Ecoflow',
            'comparacao-baterias-ecoflow',
            'Veja a comparação dos modelos de bateria Ecoflow e encontre a estação de energia adequado para sua necessidade.',
            'https://images.unsplash.com/photo-1509391366360-2e959784a276?w=800',
            None
        ),
        (
            'O futuro das baterias portáteis - Ecoflow',
            'futuro-baterias-portateis-ecoflow',
            'O sistema de baterias Ecoflow é a melhor solução de estação de energia para uso doméstico. Com excelente desempenho.',
            'https://images.unsplash.com/photo-1473341304170-971dccb5ac1e?w=800',
            None
        )
    ]
    
    cursor.executemany('''
        INSERT INTO noticias (titulo, slug, conteudo, imagem, data_publicacao)
        VALUES (?, ?, ?, ?, ?)
    ''', noticias)
    
    conn.commit()
    conn.close()
    
    print("Banco de dados criado e populado com sucesso!")

if __name__ == '__main__':
    init_database()
