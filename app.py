from flask import Flask, render_template, request, session, redirect, url_for, jsonify, flash
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import sqlite3
import os
from datetime import datetime
import re
import imghdr

app = Flask(__name__)
app.secret_key = os.environ.get('SESSION_SECRET', 'dev-secret-key-change-in-production')
app.config['DATABASE'] = 'database/ecommerce.db'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def get_db():
    conn = sqlite3.connect(app.config['DATABASE'])
    conn.row_factory = sqlite3.Row
    return conn

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def validate_image(stream):
    header = stream.read(512)
    stream.seek(0)
    format = imghdr.what(None, header)
    if not format:
        return False
    return format in ['png', 'jpg', 'jpeg', 'gif', 'webp']

def gerar_slug(texto):
    texto = texto.lower().strip()
    texto = re.sub(r'[áàâãä]', 'a', texto)
    texto = re.sub(r'[éèêë]', 'e', texto)
    texto = re.sub(r'[íìîï]', 'i', texto)
    texto = re.sub(r'[óòôõö]', 'o', texto)
    texto = re.sub(r'[úùûü]', 'u', texto)
    texto = re.sub(r'[ç]', 'c', texto)
    texto = re.sub(r'[^a-z0-9]+', '-', texto)
    texto = texto.strip('-')
    return texto

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_id' not in session:
            flash('Por favor, faça login para acessar o painel admin.', 'error')
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        if not username or not password:
            flash('Usuário e senha são obrigatórios!', 'error')
            return render_template('admin/login.html')
        
        db = get_db()
        admin = db.execute('SELECT * FROM usuarios_admin WHERE username = ? AND ativo = 1', 
                          (username,)).fetchone()
        db.close()
        
        if admin and check_password_hash(admin['password'], password):
            session['admin_id'] = admin['id']
            session['admin_nome'] = admin['nome']
            session.permanent = True
            flash('Login realizado com sucesso!', 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Usuário ou senha inválidos!', 'error')
    
    return render_template('admin/login.html')

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_id', None)
    session.pop('admin_nome', None)
    flash('Logout realizado com sucesso!', 'success')
    return redirect(url_for('admin_login'))

@app.route('/admin')
@login_required
def admin_dashboard():
    db = get_db()
    
    total_produtos = db.execute('SELECT COUNT(*) as total FROM produtos').fetchone()['total']
    total_categorias = db.execute('SELECT COUNT(*) as total FROM categorias').fetchone()['total']
    produtos_destaque = db.execute('SELECT COUNT(*) as total FROM produtos WHERE destaque = 1').fetchone()['total']
    produtos_sem_estoque = db.execute('SELECT COUNT(*) as total FROM produtos WHERE estoque = 0').fetchone()['total']
    
    # Análise de faturamento
    valor_total_estoque = db.execute('''
        SELECT SUM(preco_pix * estoque) as total FROM produtos
    ''').fetchone()['total'] or 0
    
    valor_medio_produto = db.execute('''
        SELECT AVG(preco_pix) as media FROM produtos
    ''').fetchone()['media'] or 0
    
    # Produtos por categoria para gráfico
    produtos_por_categoria_raw = db.execute('''
        SELECT c.nome, COUNT(p.id) as total, SUM(p.preco_pix * p.estoque) as valor_estoque
        FROM categorias c
        LEFT JOIN produtos p ON p.categoria_id = c.id
        GROUP BY c.id, c.nome
        ORDER BY total DESC
    ''').fetchall()
    
    # Convert Row objects to dicts
    produtos_por_categoria = [dict(row) for row in produtos_por_categoria_raw]
    
    # Produtos mais valiosos
    produtos_top_valor_raw = db.execute('''
        SELECT p.nome, p.preco_pix, p.estoque, (p.preco_pix * p.estoque) as valor_total
        FROM produtos p
        ORDER BY valor_total DESC
        LIMIT 5
    ''').fetchall()
    
    # Convert Row objects to dicts
    produtos_top_valor = [dict(row) for row in produtos_top_valor_raw]
    
    # Análise de estoque
    produtos_baixo_estoque = db.execute('''
        SELECT COUNT(*) as total FROM produtos WHERE estoque > 0 AND estoque < 10
    ''').fetchone()['total']
    
    produtos_recentes = db.execute('''
        SELECT p.*, c.nome as categoria_nome 
        FROM produtos p 
        LEFT JOIN categorias c ON p.categoria_id = c.id 
        ORDER BY p.data_cadastro DESC 
        LIMIT 5
    ''').fetchall()
    
    db.close()
    
    return render_template('admin/dashboard.html',
                         total_produtos=total_produtos,
                         total_categorias=total_categorias,
                         produtos_destaque=produtos_destaque,
                         produtos_sem_estoque=produtos_sem_estoque,
                         produtos_baixo_estoque=produtos_baixo_estoque,
                         valor_total_estoque=valor_total_estoque,
                         valor_medio_produto=valor_medio_produto,
                         produtos_por_categoria=produtos_por_categoria,
                         produtos_top_valor=produtos_top_valor,
                         produtos_recentes=produtos_recentes)

@app.route('/admin/api/analytics')
@login_required
def admin_analytics_api():
    db = get_db()
    
    # Dados para gráficos
    categorias_data = db.execute('''
        SELECT c.nome, COUNT(p.id) as total
        FROM categorias c
        LEFT JOIN produtos p ON p.categoria_id = c.id
        GROUP BY c.id, c.nome
    ''').fetchall()
    
    db.close()
    
    return jsonify({
        'categorias': [{'nome': c['nome'], 'total': c['total']} for c in categorias_data]
    })

@app.route('/admin/produtos')
@login_required
def admin_produtos():
    db = get_db()
    produtos = db.execute('''
        SELECT p.*, c.nome as categoria_nome 
        FROM produtos p 
        LEFT JOIN categorias c ON p.categoria_id = c.id 
        ORDER BY p.data_cadastro DESC
    ''').fetchall()
    db.close()
    
    return render_template('admin/produtos.html', produtos=produtos)

@app.route('/admin/produtos/novo', methods=['GET', 'POST'])
@login_required
def admin_produto_novo():
    if request.method == 'POST':
        try:
            nome = request.form.get('nome', '').strip()
            if not nome:
                flash('Nome do produto é obrigatório!', 'error')
                return redirect(url_for('admin_produto_novo'))
            
            slug = gerar_slug(request.form.get('slug') or nome)
            descricao = request.form.get('descricao', '').strip()
            especificacoes = request.form.get('especificacoes', '').strip()
            
            try:
                preco_original = float(request.form.get('preco_original', 0))
                preco_pix = float(request.form.get('preco_pix', 0))
                preco_parcelado = float(request.form.get('preco_parcelado', 0))
                parcelas = int(request.form.get('parcelas', 12))
                estoque = int(request.form.get('estoque', 0))
                desconto_percentual = int(request.form.get('desconto_percentual', 0))
                
                if preco_original < 0 or preco_pix < 0 or preco_parcelado < 0:
                    flash('Preços não podem ser negativos!', 'error')
                    return redirect(url_for('admin_produto_novo'))
                
                if estoque < 0:
                    flash('Estoque não pode ser negativo!', 'error')
                    return redirect(url_for('admin_produto_novo'))
                    
            except ValueError:
                flash('Valores numéricos inválidos!', 'error')
                return redirect(url_for('admin_produto_novo'))
            
            categoria_id = request.form.get('categoria_id')
            destaque = 1 if request.form.get('destaque') else 0
            novidade = 1 if request.form.get('novidade') else 0
            frete_gratis = 1 if request.form.get('frete_gratis') else 0
            
            imagem_principal = ''
            if 'imagem_principal' in request.files:
                file = request.files['imagem_principal']
                if file and file.filename and allowed_file(file.filename):
                    if not validate_image(file.stream):
                        flash('Arquivo de imagem inválido!', 'error')
                        return redirect(url_for('admin_produto_novo'))
                    
                    filename = secure_filename(file.filename)
                    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
                    filename = f"{timestamp}_{filename}"
                    file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                    imagem_principal = f"/static/uploads/{filename}"
            
            if not imagem_principal:
                imagem_principal = request.form.get('imagem_url', '')
            
            db = get_db()
            try:
                db.execute('''
                    INSERT INTO produtos (
                        nome, slug, descricao, especificacoes, preco_original, preco_pix,
                        preco_parcelado, parcelas, categoria_id, imagem_principal, estoque,
                        destaque, novidade, frete_gratis, desconto_percentual
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (nome, slug, descricao, especificacoes, preco_original, preco_pix,
                      preco_parcelado, parcelas, categoria_id, imagem_principal, estoque,
                      destaque, novidade, frete_gratis, desconto_percentual))
                db.commit()
                flash('Produto cadastrado com sucesso!', 'success')
            except Exception as e:
                db.rollback()
                flash(f'Erro ao cadastrar produto: {str(e)}', 'error')
            finally:
                db.close()
            
            return redirect(url_for('admin_produtos'))
            
        except Exception as e:
            flash(f'Erro inesperado: {str(e)}', 'error')
            return redirect(url_for('admin_produto_novo'))
    
    db = get_db()
    categorias = db.execute('SELECT * FROM categorias ORDER BY nome').fetchall()
    db.close()
    
    return render_template('admin/produto_form.html', categorias=categorias, produto=None)

@app.route('/admin/produtos/editar/<int:id>', methods=['GET', 'POST'])
@login_required
def admin_produto_editar(id):
    if request.method == 'POST':
        nome = request.form.get('nome', '').strip()
        if not nome:
            flash('Nome do produto é obrigatório!', 'error')
            return redirect(url_for('admin_produto_editar', id=id))
        
        slug = gerar_slug(request.form.get('slug') or nome)
        descricao = request.form.get('descricao', '').strip()
        especificacoes = request.form.get('especificacoes', '').strip()
        
        try:
            preco_original = float(request.form.get('preco_original', 0))
            preco_pix = float(request.form.get('preco_pix', 0))
            preco_parcelado = float(request.form.get('preco_parcelado', 0))
            parcelas = int(request.form.get('parcelas', 12))
            estoque = int(request.form.get('estoque', 0))
            desconto_percentual = int(request.form.get('desconto_percentual', 0))
            
            if preco_original < 0 or preco_pix < 0 or preco_parcelado < 0 or estoque < 0:
                flash('Valores não podem ser negativos!', 'error')
                return redirect(url_for('admin_produto_editar', id=id))
                
        except ValueError:
            flash('Valores numéricos inválidos!', 'error')
            return redirect(url_for('admin_produto_editar', id=id))
        
        categoria_id = request.form.get('categoria_id')
        destaque = 1 if request.form.get('destaque') else 0
        novidade = 1 if request.form.get('novidade') else 0
        frete_gratis = 1 if request.form.get('frete_gratis') else 0
        
        imagem_principal = None
        if 'imagem_principal' in request.files:
            file = request.files['imagem_principal']
            if file and file.filename and allowed_file(file.filename):
                if not validate_image(file.stream):
                    flash('Arquivo de imagem inválido!', 'error')
                    return redirect(url_for('admin_produto_editar', id=id))
                
                filename = secure_filename(file.filename)
                timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
                filename = f"{timestamp}_{filename}"
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                imagem_principal = f"/static/uploads/{filename}"
        
        db = get_db()
        try:
            produto_atual = db.execute('SELECT imagem_principal FROM produtos WHERE id = ?', (id,)).fetchone()
            
            if not imagem_principal:
                if request.form.get('imagem_url'):
                    imagem_principal = request.form.get('imagem_url')
                else:
                    imagem_principal = produto_atual['imagem_principal']
            
            db.execute('''
                UPDATE produtos SET 
                    nome = ?, slug = ?, descricao = ?, especificacoes = ?,
                    preco_original = ?, preco_pix = ?, preco_parcelado = ?, parcelas = ?,
                    categoria_id = ?, imagem_principal = ?, estoque = ?,
                    destaque = ?, novidade = ?, frete_gratis = ?, desconto_percentual = ?
                WHERE id = ?
            ''', (nome, slug, descricao, especificacoes, preco_original, preco_pix,
                  preco_parcelado, parcelas, categoria_id, imagem_principal, estoque,
                  destaque, novidade, frete_gratis, desconto_percentual, id))
            db.commit()
            flash('Produto atualizado com sucesso!', 'success')
            return redirect(url_for('admin_produtos'))
        except Exception as e:
            db.rollback()
            flash(f'Erro ao atualizar produto: {str(e)}', 'error')
            return redirect(url_for('admin_produto_editar', id=id))
        finally:
            db.close()
    
    db = get_db()
    try:
        produto = db.execute('SELECT * FROM produtos WHERE id = ?', (id,)).fetchone()
        categorias = db.execute('SELECT * FROM categorias ORDER BY nome').fetchall()
        
        if not produto:
            flash('Produto não encontrado!', 'error')
            return redirect(url_for('admin_produtos'))
        
        return render_template('admin/produto_form.html', categorias=categorias, produto=produto)
    finally:
        db.close()

@app.route('/admin/produtos/excluir/<int:id>')
@login_required
def admin_produto_excluir(id):
    db = get_db()
    try:
        db.execute('DELETE FROM produtos WHERE id = ?', (id,))
        db.commit()
        flash('Produto excluído com sucesso!', 'success')
    except Exception as e:
        db.rollback()
        flash(f'Erro ao excluir produto: {str(e)}', 'error')
    finally:
        db.close()
    
    return redirect(url_for('admin_produtos'))

@app.route('/admin/categorias')
@login_required
def admin_categorias():
    db = get_db()
    categorias = db.execute('SELECT * FROM categorias ORDER BY ordem').fetchall()
    db.close()
    
    return render_template('admin/categorias.html', categorias=categorias)

@app.route('/admin/categorias/nova', methods=['GET', 'POST'])
@login_required
def admin_categoria_nova():
    if request.method == 'POST':
        nome = request.form.get('nome', '').strip()
        if not nome:
            flash('Nome da categoria é obrigatório!', 'error')
            return render_template('admin/categoria_form.html', categoria=None)
        
        slug = gerar_slug(request.form.get('slug') or nome)
        descricao = request.form.get('descricao', '').strip()
        
        try:
            ordem = int(request.form.get('ordem', 0))
        except ValueError:
            flash('Ordem deve ser um número válido!', 'error')
            return render_template('admin/categoria_form.html', categoria=None)
        
        db = get_db()
        try:
            db.execute('INSERT INTO categorias (nome, slug, descricao, ordem) VALUES (?, ?, ?, ?)',
                      (nome, slug, descricao, ordem))
            db.commit()
            flash('Categoria cadastrada com sucesso!', 'success')
            return redirect(url_for('admin_categorias'))
        except Exception as e:
            db.rollback()
            flash(f'Erro ao cadastrar categoria: {str(e)}', 'error')
            return render_template('admin/categoria_form.html', categoria=None)
        finally:
            db.close()
    
    return render_template('admin/categoria_form.html', categoria=None)

@app.route('/admin/categorias/editar/<int:id>', methods=['GET', 'POST'])
@login_required
def admin_categoria_editar(id):
    db = get_db()
    
    if request.method == 'POST':
        categoria = db.execute('SELECT * FROM categorias WHERE id = ?', (id,)).fetchone()
        if not categoria:
            db.close()
            flash('Categoria não encontrada!', 'error')
            return redirect(url_for('admin_categorias'))
        
        nome = request.form.get('nome', '').strip()
        if not nome:
            db.close()
            flash('Nome da categoria é obrigatório!', 'error')
            return render_template('admin/categoria_form.html', categoria=categoria)
        
        slug = gerar_slug(request.form.get('slug') or nome)
        descricao = request.form.get('descricao', '').strip()
        
        try:
            ordem = int(request.form.get('ordem', 0))
        except ValueError:
            db.close()
            flash('Ordem deve ser um número válido!', 'error')
            return render_template('admin/categoria_form.html', categoria=categoria)
        
        try:
            db.execute('UPDATE categorias SET nome = ?, slug = ?, descricao = ?, ordem = ? WHERE id = ?',
                      (nome, slug, descricao, ordem, id))
            db.commit()
            flash('Categoria atualizada com sucesso!', 'success')
            return redirect(url_for('admin_categorias'))
        except Exception as e:
            db.rollback()
            flash(f'Erro ao atualizar categoria: {str(e)}', 'error')
            return render_template('admin/categoria_form.html', categoria=categoria)
        finally:
            db.close()
    
    categoria = db.execute('SELECT * FROM categorias WHERE id = ?', (id,)).fetchone()
    db.close()
    
    if not categoria:
        flash('Categoria não encontrada!', 'error')
        return redirect(url_for('admin_categorias'))
    
    return render_template('admin/categoria_form.html', categoria=categoria)

@app.route('/admin/categorias/excluir/<int:id>')
@login_required
def admin_categoria_excluir(id):
    db = get_db()
    try:
        db.execute('DELETE FROM categorias WHERE id = ?', (id,))
        db.commit()
        flash('Categoria excluída com sucesso!', 'success')
    except Exception as e:
        db.rollback()
        flash(f'Erro ao excluir categoria: {str(e)}', 'error')
    finally:
        db.close()
    
    return redirect(url_for('admin_categorias'))

@app.route('/admin/configuracoes', methods=['GET', 'POST'])
@login_required
def admin_configuracoes():
    if request.method == 'POST':
        logo_path = None
        banner_path = None
        
        if 'logo' in request.files:
            file = request.files['logo']
            if file and file.filename and allowed_file(file.filename):
                if not validate_image(file.stream):
                    flash('Arquivo de logo inválido!', 'error')
                    return redirect(url_for('admin_configuracoes'))
                
                filename = secure_filename(file.filename)
                timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
                filename = f"logo_{timestamp}_{filename}"
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                logo_path = f"/static/uploads/{filename}"
        
        if 'banner_principal' in request.files:
            file = request.files['banner_principal']
            if file and file.filename and allowed_file(file.filename):
                if not validate_image(file.stream):
                    flash('Arquivo de banner inválido!', 'error')
                    return redirect(url_for('admin_configuracoes'))
                
                filename = secure_filename(file.filename)
                timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
                filename = f"banner_{timestamp}_{filename}"
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                banner_path = f"/static/uploads/{filename}"
        
        db = get_db()
        try:
            for key in request.form.keys():
                if key.startswith('config_'):
                    chave = key.replace('config_', '')
                    valor = request.form.get(key, '').strip()
                    
                    db.execute('''
                        UPDATE configuracoes SET valor = ?, data_atualizacao = CURRENT_TIMESTAMP 
                        WHERE chave = ?
                    ''', (valor, chave))
            
            if logo_path:
                db.execute('UPDATE configuracoes SET valor = ? WHERE chave = ?', (logo_path, 'logo'))
            
            if banner_path:
                db.execute('UPDATE configuracoes SET valor = ? WHERE chave = ?', (banner_path, 'banner_principal'))
            
            db.commit()
            flash('Configurações atualizadas com sucesso!', 'success')
        except Exception as e:
            db.rollback()
            flash(f'Erro ao atualizar configurações: {str(e)}', 'error')
        finally:
            db.close()
        
        return redirect(url_for('admin_configuracoes'))
    
    db = get_db()
    try:
        configuracoes = db.execute('SELECT * FROM configuracoes ORDER BY chave').fetchall()
        config_dict = {config['chave']: config['valor'] for config in configuracoes}
        return render_template('admin/configuracoes.html', configuracoes=config_dict)
    finally:
        db.close()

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
    
    noticias = db.execute('SELECT * FROM noticias ORDER BY data_publicacao DESC LIMIT 4').fetchall()
    
    db.close()
    
    return render_template('index.html', 
                         produtos_destaque=produtos_destaque,
                         kits=kits,
                         noticias=noticias)

@app.route('/produto/<slug>')
def produto(slug):
    db = get_db()
    
    produto = db.execute('''
        SELECT p.*, c.nome as categoria_nome, c.slug as categoria_slug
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
    
    db.close()
    
    return render_template('categoria.html', 
                         categoria=categoria,
                         produtos=produtos)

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
    
    db.close()
    
    return render_template('busca.html', 
                         query=query,
                         produtos=produtos)

@app.route('/noticias')
def noticias():
    db = get_db()
    
    noticias = db.execute('SELECT * FROM noticias ORDER BY data_publicacao DESC').fetchall()
    
    db.close()
    
    return render_template('noticias.html', 
                         noticias=noticias)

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
    
    db.close()
    
    return render_template('noticia.html', 
                         noticia=noticia,
                         noticias_recentes=noticias_recentes)

@app.route('/carrinho')
def carrinho():
    if 'carrinho' not in session:
        session['carrinho'] = []
    
    db = get_db()
    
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
                         total=total)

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
    return render_template('sobre.html')

@app.context_processor
def utility_processor():
    def get_cart_count():
        if 'carrinho' in session:
            return sum(item['quantidade'] for item in session['carrinho'])
        return 0
    
    conn = None
    categorias_list = []
    try:
        conn = sqlite3.connect(app.config['DATABASE'])
        conn.row_factory = sqlite3.Row
        categorias_list = conn.execute('SELECT * FROM categorias ORDER BY ordem').fetchall()
    except Exception as e:
        print(f"Erro ao carregar categorias: {e}")
    finally:
        if conn:
            conn.close()
    
    return dict(get_cart_count=get_cart_count, categorias=categorias_list)

if __name__ == '__main__':
    if not os.path.exists(app.config['DATABASE']):
        print("Banco de dados não encontrado. Execute database/init_db.py primeiro.")
    
    app.run(host='0.0.0.0', port=5000, debug=False)
