# ADICIONE ESSAS ROTAS AO SEU ARQUIVO b.py

# Senha simples para acesso admin (mude para algo mais seguro)
ADMIN_PASSWORD = "conexao2025"

@app.route('/admin')
def admin_login():
    return render_template_string(ADMIN_LOGIN_TEMPLATE)

@app.route('/admin/dashboard', methods=['GET', 'POST'])
def admin_dashboard():
    # Verificar senha
    if request.method == 'POST':
        senha = request.form.get('senha')
        if senha != ADMIN_PASSWORD:
            return "❌ Senha incorreta!"
    elif request.method == 'GET':
        # Verificar se tem parâmetro de senha na URL para acesso direto
        senha = request.args.get('senha')
        if senha != ADMIN_PASSWORD:
            return redirect('/admin')
    
    # Buscar dados do banco
    conn = sqlite3.connect('conexao_solidaria.db')
    c = conn.cursor()
    
    # Buscar todas as inscrições
    c.execute('''SELECT * FROM ingressos 
                 WHERE categoria != 'Pedido com' || ' ingressos'
                 ORDER BY data_compra DESC''')
    inscricoes = c.fetchall()
    
    # Estatísticas
    c.execute('SELECT COUNT(*) FROM ingressos WHERE status != "pedido_consolidado"')
    total_inscricoes = c.fetchone()[0]
    
    c.execute('SELECT SUM(preco) FROM ingressos WHERE status != "pedido_consolidado"')
    receita_total = c.fetchone()[0] or 0
    
    c.execute('SELECT COUNT(*) FROM ingressos WHERE status = "confirmado"')
    pagamentos_confirmados = c.fetchone()[0]
    
    c.execute('SELECT COUNT(*) FROM ingressos WHERE usado = 1')
    ingressos_utilizados = c.fetchone()[0]
    
    conn.close()
    
    return render_template_string(ADMIN_DASHBOARD_TEMPLATE, 
                                 inscricoes=inscricoes,
                                 total_inscricoes=total_inscricoes,
                                 receita_total=receita_total,
                                 pagamentos_confirmados=pagamentos_confirmados,
                                 ingressos_utilizados=ingressos_utilizados)

@app.route('/admin/confirmar_pagamento/<ingresso_id>')
def confirmar_pagamento(ingresso_id):
    conn = sqlite3.connect('conexao_solidaria.db')
    c = conn.cursor()
    c.execute('UPDATE ingressos SET status = "confirmado" WHERE id = ?', (ingresso_id,))
    conn.commit()
    conn.close()
    return redirect(f'/admin/dashboard?senha={ADMIN_PASSWORD}')

@app.route('/admin/marcar_usado/<ingresso_id>')
def marcar_usado(ingresso_id):
    conn = sqlite3.connect('conexao_solidaria.db')
    c = conn.cursor()
    c.execute('UPDATE ingressos SET usado = 1, data_uso = CURRENT_TIMESTAMP WHERE id = ?', (ingresso_id,))
    conn.commit()
    conn.close()
    return redirect(f'/admin/dashboard?senha={ADMIN_PASSWORD}')

@app.route('/admin/exportar_excel')
def exportar_excel():
    import csv
    import io
    from flask import Response
    
    # Buscar dados
    conn = sqlite3.connect('conexao_solidaria.db')
    c = conn.cursor()
    c.execute('SELECT * FROM ingressos WHERE categoria NOT LIKE "Pedido com%" ORDER BY data_compra DESC')
    dados = c.fetchall()
    conn.close()
    
    # Criar CSV
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Cabeçalho
    writer.writerow(['ID', 'Nome', 'Email', 'Telefone', 'Idade', 'Categoria', 'Preço', 'Status', 'Data Compra', 'Usado', 'Data Uso'])
    
    # Dados
    for linha in dados:
        writer.writerow(linha)
    
    # Preparar resposta
    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-disposition": "attachment; filename=inscricoes_conexao_solidaria.csv"}
    )

# TEMPLATES

ADMIN_LOGIN_TEMPLATE = '''
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Admin - Conexão Solidária</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { 
            font-family: Arial, sans-serif; 
            background: linear-gradient(135deg, #9333ea, #e879f9);
            min-height: 100vh; 
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }
        .login-container {
            background: white;
            padding: 40px;
            border-radius: 20px;
            box-shadow: 0 25px 50px rgba(147, 51, 234, 0.4);
            text-align: center;
            max-width: 400px;
            width: 100%;
        }
        .login-container h1 {
            color: #9333ea;
            margin-bottom: 30px;
            font-size: 2em;
        }
        .form-group {
            margin-bottom: 20px;
        }
        .form-group input {
            width: 100%;
            padding: 15px;
            border: 2px solid #e2e8f0;
            border-radius: 10px;
            font-size: 16px;
        }
        .btn {
            background: linear-gradient(135deg, #9333ea, #7c3aed);
            color: white;
            padding: 15px 30px;
            border: none;
            border-radius: 10px;
            font-size: 16px;
            cursor: pointer;
            width: 100%;
        }
    </style>
</head>
<body>
    <div class="login-container">
        <h1>🔐 Painel Admin</h1>
        <form method="POST" action="/admin/dashboard">
            <div class="form-group">
                <input type="password" name="senha" placeholder="Digite a senha de admin" required>
            </div>
            <button type="submit" class="btn">🚀 Entrar</button>
        </form>
    </div>
</body>
</html>
'''

ADMIN_DASHBOARD_TEMPLATE = '''
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Dashboard Admin - Conexão Solidária</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { 
            font-family: Arial, sans-serif; 
            background: #f1f5f9;
            padding: 20px;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
        }
        .header {
            background: linear-gradient(135deg, #9333ea, #7c3aed);
            color: white;
            padding: 30px;
            border-radius: 20px;
            text-align: center;
            margin-bottom: 30px;
        }
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        .stat-card {
            background: white;
            padding: 25px;
            border-radius: 15px;
            text-align: center;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            border: 3px solid #e2e8f0;
        }
        .stat-number {
            font-size: 2.5em;
            font-weight: bold;
            color: #9333ea;
            margin-bottom: 10px;
        }
        .table-container {
            background: white;
            border-radius: 15px;
            padding: 30px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            overflow-x: auto;
        }
        table {
            width: 100%;
            border-collapse: collapse;
        }
        th, td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #e2e8f0;
        }
        th {
            background: #f8fafc;
            font-weight: bold;
            color: #374151;
        }
        .status-pendente { background: #fef3c7; color: #92400e; padding: 5px 10px; border-radius: 20px; }
        .status-confirmado { background: #dcfce7; color: #166534; padding: 5px 10px; border-radius: 20px; }
        .btn {
            padding: 8px 15px;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            text-decoration: none;
            display: inline-block;
            margin: 2px;
            font-size: 12px;
        }
        .btn-confirmar { background: #22c55e; color: white; }
        .btn-usar { background: #f59e0b; color: white; }
        .btn-exportar { 
            background: #0ea5e9; 
            color: white; 
            padding: 15px 30px; 
            font-size: 16px;
            margin-bottom: 20px;
        }
        .usado { background: #f3f4f6; opacity: 0.7; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 Dashboard Administrativo</h1>
            <p>I Torneio Beneficente - Conexão Solidária 2025</p>
        </div>
        
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-number">{{ total_inscricoes }}</div>
                <div>👥 Total Inscrições</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">R$ {{ "%.2f"|format(receita_total) }}</div>
                <div>💰 Receita Total</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{{ pagamentos_confirmados }}</div>
                <div>✅ Pagamentos Confirmados</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{{ ingressos_utilizados }}</div>
                <div>🎫 Ingressos Utilizados</div>
            </div>
        </div>
        
        <div class="table-container">
            <a href="/admin/exportar_excel?senha=conexao2025" class="btn btn-exportar">📥 Exportar Excel/CSV</a>
            <a href="/" class="btn btn-exportar" style="background: #6b7280;">🏠 Voltar ao Site</a>
            
            <h2 style="margin-bottom: 20px; color: #374151;">📋 Lista de Inscrições</h2>
            
            <table>
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Nome</th>
                        <th>Email</th>
                        <th>Telefone</th>
                        <th>Categoria</th>
                        <th>Preço</th>
                        <th>Status</th>
                        <th>Data</th>
                        <th>Ações</th>
                    </tr>
                </thead>
                <tbody>
                    {% for inscricao in inscricoes %}
                    <tr {% if inscricao[9] %}class="usado"{% endif %}>
                        <td>{{ inscricao[0] }}</td>
                        <td>{{ inscricao[1] }}</td>
                        <td>{{ inscricao[2] }}</td>
                        <td>{{ inscricao[3] or '-' }}</td>
                        <td>{{ inscricao[5] }}</td>
                        <td>{% if inscricao[6] == 0 %}GRATUITO{% else %}R$ {{ "%.2f"|format(inscricao[6]) }}{% endif %}</td>
                        <td>
                            {% if inscricao[7] == 'confirmado' %}
                                <span class="status-confirmado">✅ Confirmado</span>
                            {% else %}
                                <span class="status-pendente">⏳ Pendente</span>
                            {% endif %}
                            {% if inscricao[9] %}
                                <br><span style="color: #dc2626; font-weight: bold;">🎫 USADO</span>
                            {% endif %}
                        </td>
                        <td>{{ inscricao[8][:16] if inscricao[8] else '-' }}</td>
                        <td>
                            {% if inscricao[7] != 'confirmado' and inscricao[6] > 0 %}
                                <a href="/admin/confirmar_pagamento/{{ inscricao[0] }}" class="btn btn-confirmar">✅ Confirmar</a>
                            {% endif %}
                            {% if not inscricao[9] %}
                                <a href="/admin/marcar_usado/{{ inscricao[0] }}" class="btn btn-usar">🎫 Marcar Usado</a>
                            {% endif %}
                        </td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
    </div>
</body>
</html>
'''