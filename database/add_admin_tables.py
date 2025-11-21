import sqlite3
import os
from werkzeug.security import generate_password_hash

def add_admin_tables():
    db_path = 'database/ecommerce.db'
    
    if not os.path.exists(db_path):
        print("Erro: Banco de dados não encontrado!")
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Criar tabela de usuários admin
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS usuarios_admin (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE,
        password TEXT NOT NULL,
        nome TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        ativo INTEGER DEFAULT 1,
        data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Criar tabela de configurações da loja
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS configuracoes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        chave TEXT NOT NULL UNIQUE,
        valor TEXT,
        tipo TEXT DEFAULT 'texto',
        descricao TEXT,
        data_atualizacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Verificar se já existe admin
    admin_existe = cursor.execute('SELECT COUNT(*) FROM usuarios_admin WHERE username = ?', ('admin',)).fetchone()[0]
    
    if admin_existe == 0:
        # Inserir usuário admin padrão (senha: admin123)
        hashed_password = generate_password_hash('admin123')
        cursor.execute('''
            INSERT INTO usuarios_admin (username, password, nome, email)
            VALUES (?, ?, ?, ?)
        ''', ('admin', hashed_password, 'Administrador', 'admin@ecosolar.com'))
        print("Usuário admin criado com sucesso!")
        print("Login: admin | Senha: admin123")
    else:
        # Atualizar senha existente para hash (se ainda estiver em texto plano)
        admin_atual = cursor.execute('SELECT password FROM usuarios_admin WHERE username = ?', ('admin',)).fetchone()
        if admin_atual and admin_atual[0] == 'admin123':
            hashed_password = generate_password_hash('admin123')
            cursor.execute('UPDATE usuarios_admin SET password = ? WHERE username = ?', (hashed_password, 'admin'))
            print("Senha do admin atualizada para hash!")
    
    # Verificar se já existem configurações
    config_existe = cursor.execute('SELECT COUNT(*) FROM configuracoes').fetchone()[0]
    
    if config_existe == 0:
        # Inserir configurações padrão
        configuracoes = [
            ('nome_loja', 'EcoSolar', 'texto', 'Nome da loja'),
            ('logo', '/static/images/logo.png', 'imagem', 'Logo da loja'),
            ('banner_principal', 'https://images.unsplash.com/photo-1509391366360-2e959784a276?w=1920', 'imagem', 'Banner principal da home'),
            ('titulo_banner', 'Energia Solar Portátil', 'texto', 'Título do banner principal'),
            ('subtitulo_banner', 'Estações de energia EcoFlow para casa, camping e emergências', 'texto', 'Subtítulo do banner'),
            ('whatsapp', '5511999999999', 'texto', 'Número do WhatsApp'),
            ('email_contato', 'contato@ecosolar.com', 'texto', 'Email de contato'),
            ('instagram', '@ecosolar', 'texto', 'Instagram'),
            ('facebook', 'ecosolar', 'texto', 'Facebook')
        ]
        
        cursor.executemany('''
            INSERT INTO configuracoes (chave, valor, tipo, descricao)
            VALUES (?, ?, ?, ?)
        ''', configuracoes)
        print("Configurações padrão criadas com sucesso!")
    
    conn.commit()
    conn.close()
    
    print("\nTabelas do painel admin criadas com sucesso!")

if __name__ == '__main__':
    add_admin_tables()
