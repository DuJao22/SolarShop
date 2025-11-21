# EcoSolar - E-commerce de Placas Solares e Energia Solar

## Visão Geral
Sistema de e-commerce completo desenvolvido em Python Flask para venda de placas solares, baterias portáteis e acessórios de energia solar. O design e funcionalidades são baseados no site Ecoflow-br.com.br.

## Tecnologias Utilizadas

### Backend
- **Python 3.11** - Linguagem de programação
- **Flask 3.1.2** - Framework web
- **SQLite3** - Banco de dados (sem SQLAlchemy, otimizado para Render)
- **Werkzeug** - Utilitários e segurança

### Frontend
- **HTML5** - Estrutura semântica e responsiva
- **CSS3** - Estilização com variáveis CSS customizadas
- **JavaScript Vanilla** - Interatividade sem dependências externas
- **Font Awesome 6.0** - Ícones

## Estrutura do Projeto

```
.
├── app.py                 # Aplicação Flask principal
├── database/
│   ├── init_db.py        # Script de inicialização do banco
│   ├── add_admin_tables.py  # Script para criar tabelas admin
│   └── ecommerce.db      # Banco de dados SQLite3
├── static/
│   ├── css/
│   │   ├── style.css     # Estilos principais
│   │   └── admin.css     # Estilos do painel admin
│   ├── js/
│   │   └── script.js     # JavaScript principal
│   ├── images/
│   │   └── favicon.svg   # Favicon do site
│   └── uploads/          # Pasta para uploads (logo, banner, produtos)
└── templates/
    ├── base.html         # Template base
    ├── index.html        # Página inicial
    ├── produto.html      # Página de produto
    ├── categoria.html    # Listagem de categoria
    ├── carrinho.html     # Carrinho de compras
    ├── busca.html        # Resultados de busca
    ├── noticias.html     # Blog/Notícias
    ├── noticia.html      # Detalhe da notícia
    ├── sobre.html        # Sobre a empresa
    └── admin/            # Templates do painel admin
        ├── base.html     # Template base admin
        ├── login.html    # Login admin
        ├── dashboard.html    # Dashboard
        ├── produtos.html     # Listagem produtos
        ├── produto_form.html # Formulário produto
        ├── categorias.html   # Listagem categorias
        ├── categoria_form.html # Formulário categoria
        └── configuracoes.html # Configurações
```

## Funcionalidades Implementadas

### MVP (Fase 1)
✅ Página inicial com banner hero e produtos em destaque
✅ Catálogo de produtos organizados por categorias
✅ 6 Categorias: Linha Delta, Linha River, Baterias Extra, Painéis Solares, Kits e Combos, Acessórios
✅ Página de detalhes do produto com galeria de imagens
✅ Sistema de preços (PIX, parcelado, desconto)
✅ Sistema de carrinho de compras com sessão
✅ Design responsivo para desktop e mobile
✅ Menu de navegação responsivo com toggle mobile
✅ Sistema de busca de produtos
✅ Badges de produtos (Novidade, Destaque, Desconto, Frete Grátis)
✅ Seção de notícias/blog
✅ Footer com informações de contato e redes sociais
✅ Botão flutuante do WhatsApp
✅ Favicon personalizado

### Esquema de Cores (Idêntico ao site de referência)
- **Primária**: #008eb6 (Azul)
- **Header**: #000000 (Preto)
- **Texto**: #292929 (Cinza escuro)
- **Fundo**: #ffffff (Branco)
- **Preço**: #008eb6 (Azul)
- **Desconto**: #ff5555 (Vermelho)
- **Frete Grátis**: #30d158 (Verde)
- **Botões**: #008eb6 (Azul)
- **Hover**: #a9cdd9 (Azul claro)

## Banco de Dados

### Tabelas
1. **categorias** - Categorias de produtos
2. **produtos** - Catálogo de produtos com preços, imagens e estoque
3. **noticias** - Blog/Notícias sobre energia solar
4. **usuarios_admin** - Usuários administradores
5. **configuracoes** - Configurações da loja (nome, logo, banner, redes sociais)

### Produtos de Exemplo
O banco vem populado com 11 produtos de exemplo:
- EcoFlow DELTA PRO 3600Wh
- EcoFlow DELTA 2 1024Wh
- EcoFlow RIVER 3 245Wh
- EcoFlow Delta Black (E980)
- EcoFlow DELTA 3 Plus
- EcoFlow River 3 PLUS
- Kits completos (DELTA PRO + Painel, DELTA 2 + Painel)
- Painéis solares (220W, 160W)
- EcoFlow WAVE 2 (Ar Condicionado Portátil)

## Como Executar

### Localmente
```bash
python database/init_db.py  # Criar banco de dados (apenas primeira vez)
python app.py               # Iniciar servidor
```

### No Replit
O workflow está configurado para executar automaticamente:
- Porta: 5000
- Comando: `python app.py`

### Deploy no Render
1. O projeto está otimizado para Render com SQLite3
2. Configure as variáveis de ambiente:
   - `SESSION_SECRET` - Chave secreta para sessões
3. O banco de dados será criado automaticamente na primeira execução

## Rotas Disponíveis

### Front-end (Cliente)
- `/` - Página inicial
- `/produto/<slug>` - Detalhes do produto
- `/categoria/<slug>` - Listagem por categoria
- `/buscar?q=<termo>` - Busca de produtos
- `/carrinho` - Carrinho de compras
- `/carrinho/adicionar` - Adicionar ao carrinho (POST)
- `/carrinho/remover/<id>` - Remover do carrinho
- `/carrinho/atualizar` - Atualizar quantidade (POST)
- `/noticias` - Listagem de notícias
- `/noticia/<slug>` - Detalhe da notícia
- `/sobre` - Sobre a empresa

### Painel Admin
- `/admin/login` - Login do administrador
- `/admin/logout` - Logout do administrador
- `/admin` - Dashboard administrativo
- `/admin/produtos` - Gerenciar produtos
- `/admin/produtos/novo` - Cadastrar novo produto
- `/admin/produtos/editar/<id>` - Editar produto
- `/admin/produtos/excluir/<id>` - Excluir produto
- `/admin/categorias` - Gerenciar categorias
- `/admin/categorias/nova` - Cadastrar nova categoria
- `/admin/categorias/editar/<id>` - Editar categoria
- `/admin/categorias/excluir/<id>` - Excluir categoria
- `/admin/configuracoes` - Configurações da loja (nome, logo, banner, redes sociais)

### Fase 4 - Painel Administrativo ✅ **IMPLEMENTADO E APROVADO**
✅ Sistema de autenticação admin com senha hasheada (werkzeug.security)
✅ Dashboard com estatísticas (total produtos, categorias, destaques, estoque)
✅ CRUD completo de produtos com upload de imagens e validação MIME
✅ CRUD completo de categorias com validação server-side
✅ Gerenciamento de configurações da loja (nome, logo, banner, contatos)
✅ Upload de logo e banner principal com validação de tipo
✅ Geração automática de slugs para URLs amigáveis
✅ Interface responsiva e moderna com admin.css dedicado
✅ Controle de estoque
✅ Transações atômicas em todas as operações de banco
✅ Tratamento de erros robusto com flashes informativos
✅ Gerenciamento seguro de conexões SQLite (sem vazamentos)

**Acesso ao Painel Admin:**
- URL: `/admin/login`
- Usuário: `admin`
- Senha: `admin123`

**Recursos de Segurança Implementados:**
- ✅ Hashing de senhas com werkzeug.security (PBKDF2)
- ✅ Validação MIME real de uploads com imghdr
- ✅ Validação server-side de todos os formulários
- ✅ Proteção contra SQL injection com queries parametrizadas
- ✅ Transações atômicas com commit/rollback
- ✅ Fechamento garantido de conexões do banco (try/finally)
- ✅ Upload seguro de arquivos com extensões whitelistadas
- ✅ Sanitização de nomes de arquivos com secure_filename

## Próximas Fases

### Fase 2 - Checkout e Pagamentos
- Integração com gateway de pagamento (PIX e cartão)
- Sistema de cálculo de frete
- Finalização de pedidos
- Sistema de cupons de desconto

### Fase 3 - Área do Cliente
- Cadastro e login de clientes
- Histórico de pedidos
- Rastreamento de entregas
- Lista de desejos

## Notas Técnicas

- **SQLite3 Puro**: Não usa SQLAlchemy para melhor performance e compatibilidade com Render
- **Sessões Flask**: Carrinho de compras persiste na sessão do usuário
- **Context Processor**: Injeta categorias automaticamente em todos os templates
- **Gerenciamento de Conexões**: Blocos try-finally garantem que conexões SQLite sejam sempre fechadas
- **Imagens**: URLs do Unsplash como placeholder (substituir por imagens reais)
- **Responsivo**: Mobile-first design com breakpoint em 768px
- **SEO**: Meta tags, títulos e descrições otimizadas
- **Acessibilidade**: HTML semântico e atributos ARIA

## Data de Criação
Novembro de 2024

## Última Atualização
21 de Novembro de 2025 - Painel Administrativo Completo Implementado (Fase 4)

## Preferências do Usuário
- Desenvolvimento em Português (PT-BR)
- Design baseado no site Ecoflow-br.com.br
- Otimizado para hospedagem no Render
- SQLite3 sem ORM para máxima performance
