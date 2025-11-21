from flask import Flask, render_template, request, session, redirect, url_for, jsonify
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = os.environ.get('SESSION_SECRET', 'dev-secret-key-change-in-production')
app.config['DATABASE'] = 'database/ecommerce.db'

def get_db():
    conn = sqlite3.connect(app.config['DATABASE'])
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    db = get_db()
    
    produtos_destaque = db.execute('''
        SELECT p.*, c.nome as categoria_nome 
        FROM produtos p 
        LEFT JOIN categorias c ON p.categoria_id = c.id 
        WHERE p.destaque = 1 
        ORDER BY p.data_cadastro DESC 
        LIMIT 8
    ''').fetchall()
    
    kits = db.execute('''
        SELECT p.*, c.nome as categoria_nome 
        FROM produtos p 
        LEFT JOIN categorias c ON p.categoria_id = c.id 
        WHERE c.slug = 'kits-combos' 
        ORDER BY p.data_cadastro DESC 
        LIMIT 8
    ''').fetchall()
    
    categorias = db.execute('SELECT * FROM categorias ORDER BY ordem').fetchall()
    noticias = db.execute('SELECT * FROM noticias ORDER BY data_publicacao DESC LIMIT 4').fetchall()
    
    db.close()
    
    return render_template('index.html', 
                         produtos_destaque=produtos_destaque,
                         kits=kits,
                         categorias=categorias,
                         noticias=noticias)

@app.route('/produto/<slug>')
def produto(slug):
    db = get_db()
    
    produto = db.execute('''
        SELECT p.*, c.nome as categoria_nome 
        FROM produtos p 
        LEFT JOIN categorias c ON p.categoria_id = c.id 
        WHERE p.slug = ?
    ''', (slug,)).fetchone()
    
    if not produto:
        db.close()
        return "Produto não encontrado", 404
    
    produtos_relacionados = db.execute('''
        SELECT p.*, c.nome as categoria_nome 
        FROM produtos p 
        LEFT JOIN categorias c ON p.categoria_id = c.id 
        WHERE p.categoria_id = ? AND p.id != ? 
        LIMIT 4
    ''', (produto['categoria_id'], produto['id'])).fetchall()
    
    db.close()
    
    return render_template('produto.html', 
                         produto=produto,
                         produtos_relacionados=produtos_relacionados)

@app.route('/categoria/<slug>')
def categoria(slug):
    db = get_db()
    
    categoria = db.execute('SELECT * FROM categorias WHERE slug = ?', (slug,)).fetchone()
    
    if not categoria:
        db.close()
        return "Categoria não encontrada", 404
    
    produtos = db.execute('''
        SELECT p.*, c.nome as categoria_nome 
        FROM produtos p 
        LEFT JOIN categorias c ON p.categoria_id = c.id 
        WHERE c.slug = ?
        ORDER BY p.data_cadastro DESC
    ''', (slug,)).fetchall()
    
    categorias = db.execute('SELECT * FROM categorias ORDER BY ordem').fetchall()
    
    db.close()
    
    return render_template('categoria.html', 
                         categoria=categoria,
                         produtos=produtos,
                         categorias=categorias)

@app.route('/buscar')
def buscar():
    query = request.args.get('q', '')
    
    if not query:
        return redirect(url_for('index'))
    
    db = get_db()
    
    produtos = db.execute('''
        SELECT p.*, c.nome as categoria_nome 
        FROM produtos p 
        LEFT JOIN categorias c ON p.categoria_id = c.id 
        WHERE p.nome LIKE ? OR p.descricao LIKE ?
        ORDER BY p.data_cadastro DESC
    ''', (f'%{query}%', f'%{query}%')).fetchall()
    
    categorias = db.execute('SELECT * FROM categorias ORDER BY ordem').fetchall()
    
    db.close()
    
    return render_template('busca.html', 
                         query=query,
                         produtos=produtos,
                         categorias=categorias)

@app.route('/noticias')
def noticias():
    db = get_db()
    
    noticias = db.execute('SELECT * FROM noticias ORDER BY data_publicacao DESC').fetchall()
    categorias = db.execute('SELECT * FROM categorias ORDER BY ordem').fetchall()
    
    db.close()
    
    return render_template('noticias.html', 
                         noticias=noticias,
                         categorias=categorias)

@app.route('/noticia/<slug>')
def noticia(slug):
    db = get_db()
    
    noticia = db.execute('SELECT * FROM noticias WHERE slug = ?', (slug,)).fetchone()
    
    if not noticia:
        db.close()
        return "Notícia não encontrada", 404
    
    noticias_recentes = db.execute('''
        SELECT * FROM noticias 
        WHERE id != ? 
        ORDER BY data_publicacao DESC 
        LIMIT 3
    ''', (noticia['id'],)).fetchall()
    
    categorias = db.execute('SELECT * FROM categorias ORDER BY ordem').fetchall()
    
    db.close()
    
    return render_template('noticia.html', 
                         noticia=noticia,
                         noticias_recentes=noticias_recentes,
                         categorias=categorias)

@app.route('/carrinho')
def carrinho():
    if 'carrinho' not in session:
        session['carrinho'] = []
    
    db = get_db()
    categorias = db.execute('SELECT * FROM categorias ORDER BY ordem').fetchall()
    
    itens_carrinho = []
    total = 0
    
    for item in session['carrinho']:
        produto = db.execute('SELECT * FROM produtos WHERE id = ?', (item['produto_id'],)).fetchone()
        if produto:
            item_info = dict(produto)
            item_info['quantidade'] = item['quantidade']
            item_info['subtotal'] = produto['preco_pix'] * item['quantidade']
            itens_carrinho.append(item_info)
            total += item_info['subtotal']
    
    db.close()
    
    return render_template('carrinho.html', 
                         itens=itens_carrinho,
                         total=total,
                         categorias=categorias)

@app.route('/carrinho/adicionar', methods=['POST'])
def adicionar_carrinho():
    produto_id = request.form.get('produto_id')
    quantidade = int(request.form.get('quantidade', 1))
    
    if 'carrinho' not in session:
        session['carrinho'] = []
    
    item_existente = False
    for item in session['carrinho']:
        if item['produto_id'] == produto_id:
            item['quantidade'] += quantidade
            item_existente = True
            break
    
    if not item_existente:
        session['carrinho'].append({
            'produto_id': produto_id,
            'quantidade': quantidade
        })
    
    session.modified = True
    
    return jsonify({'success': True, 'total_itens': len(session['carrinho'])})

@app.route('/carrinho/remover/<int:produto_id>')
def remover_carrinho(produto_id):
    if 'carrinho' in session:
        session['carrinho'] = [item for item in session['carrinho'] if item['produto_id'] != str(produto_id)]
        session.modified = True
    
    return redirect(url_for('carrinho'))

@app.route('/carrinho/atualizar', methods=['POST'])
def atualizar_carrinho():
    produto_id = request.form.get('produto_id')
    quantidade = int(request.form.get('quantidade', 1))
    
    if 'carrinho' in session:
        for item in session['carrinho']:
            if item['produto_id'] == produto_id:
                if quantidade > 0:
                    item['quantidade'] = quantidade
                else:
                    session['carrinho'].remove(item)
                break
        session.modified = True
    
    return jsonify({'success': True})

@app.route('/sobre')
def sobre():
    db = get_db()
    categorias = db.execute('SELECT * FROM categorias ORDER BY ordem').fetchall()
    db.close()
    
    return render_template('sobre.html', categorias=categorias)

@app.context_processor
def utility_processor():
    def get_cart_count():
        if 'carrinho' in session:
            return sum(item['quantidade'] for item in session['carrinho'])
        return 0
    
    return dict(get_cart_count=get_cart_count)

if __name__ == '__main__':
    if not os.path.exists(app.config['DATABASE']):
        print("Banco de dados não encontrado. Execute database/init_db.py primeiro.")
    
    app.run(host='0.0.0.0', port=5000, debug=False)
