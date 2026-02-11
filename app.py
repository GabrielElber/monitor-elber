from flask import Flask, jsonify, render_template
import mysql.connector
from datetime import datetime

app = Flask(__name__)

db_config = {
    'user': 'consulta', 
    'password': 'ElberGela10', 
    'host': 'elber.ddns.com.br', 
    'database': 'elber',
    'raise_on_warnings': True
}

def obter_conexao():
    return mysql.connector.connect(**db_config)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/ultimo-chamado')
def verificar_ultimo_chamado():
    try:
        conexao = obter_conexao()
        cursor = conexao.cursor(dictionary=True)
        
        # 1. CONTAGEM GLOBAL DE ABERTOS (O que resolve o problema dos 130)
        cursor.execute("SELECT COUNT(*) as total FROM ordem_suporte WHERE status = 'A'")
        total_abertos_db = cursor.fetchone()['total']
        
        # 2. BUSCA OS ÚLTIMOS 50 PARA MONITORAR MUDANÇAS (Aumentei o limite para segurança)
        query = """
            SELECT 
                os.chave, 
                u.nome AS usuario, 
                os.status, 
                os.dt_abertura 
            FROM ordem_suporte os
            LEFT JOIN tabusuarios u ON os.id_usuario = u.chave
            ORDER BY os.dt_abertura DESC 
            LIMIT 50
        """
        
        cursor.execute(query)
        resultados = cursor.fetchall()
        
        cursor.close()
        conexao.close()
        
        tradutor_status = {'A': 'Aberto', 'B': 'Em Andamento', 'D': 'Aguardando', 'F': 'Finalizado'}
        
        for r in resultados:
            r['dt_abertura'] = str(r['dt_abertura'])
            status_letra = r['status'].upper() if r['status'] else 'A'
            r['status_texto'] = tradutor_status.get(status_letra, 'Aberto')
            r['usuario'] = r['usuario'] if r['usuario'] else "Usuário Desconhecido"
            
        # RETORNA ESTRUTURA COM O TOTAL REAL
        return jsonify({
            "chamados": resultados,
            "total_abertos": total_abertos_db
        })
    except Exception as e:
        print(f"Erro no Banco: {e}")
        return jsonify({"erro": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)