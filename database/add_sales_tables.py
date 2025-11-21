
import sqlite3
import os
from werkzeug.security import generate_password_hash

def add_sales_tables():
    db_path = 'database/ecommerce.db'
    
    if not os.path.exists(db_path):
        print("Erro: Banco de dados não encontrado!")
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Tabela de clientes
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS clientes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        telefone TEXT,
        cpf TEXT,
        endereco TEXT,
        cidade TEXT,
        estado TEXT,
        cep TEXT,
        data_cadastro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Tabela de pedidos
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS pedidos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cliente_id INTEGER,
        numero_pedido TEXT UNIQUE NOT NULL,
        status TEXT DEFAULT 'pendente',
        forma_pagamento TEXT,
        valor_produtos REAL DEFAULT 0,
        valor_frete REAL DEFAULT 0,
        valor_desconto REAL DEFAULT 0,
        valor_total REAL DEFAULT 0,
        observacoes TEXT,
        data_pedido TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        data_pagamento TIMESTAMP,
        admin_id INTEGER,
        FOREIGN KEY (cliente_id) REFERENCES clientes (id),
        FOREIGN KEY (admin_id) REFERENCES usuarios_admin (id)
    )
    ''')
    
    # Tabela de itens do pedido
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS pedidos_itens (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        pedido_id INTEGER NOT NULL,
        produto_id INTEGER NOT NULL,
        quantidade INTEGER NOT NULL,
        preco_unitario REAL NOT NULL,
        subtotal REAL NOT NULL,
        FOREIGN KEY (pedido_id) REFERENCES pedidos (id),
        FOREIGN KEY (produto_id) REFERENCES produtos (id)
    )
    ''')
    
    conn.commit()
    conn.close()
    
    print("✓ Tabelas de vendas criadas com sucesso!")
    print("Execute este script antes de usar o sistema de vendas.")

if __name__ == '__main__':
    add_sales_tables()
