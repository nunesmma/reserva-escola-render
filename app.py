from flask import Flask, render_template, request, jsonify
import sqlite3
from datetime import datetime

app = Flask(__name__)

# Inicializar banco SQLite
def init_db():
    conn = sqlite3.connect('reservas.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS reservas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT,
            area TEXT,
            data TEXT,
            hora_inicio TEXT,
            hora_fim TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# Conflito de horários
def conflito(inicio1, fim1, inicio2, fim2):
    return inicio1 < fim2 and inicio2 < fim1

# Página principal
@app.route('/')
def index():
    return render_template('index.html')

# Fazer reserva
@app.route('/reservar', methods=['POST'])
def reservar():
    try:
        data = request.get_json()
        nome = data.get('nome')
        area = data.get('area')
        data_reserva = data.get('data')
        hora_inicio = data.get('hora_inicio')
        hora_fim = data.get('hora_fim')

        dt_inicio = datetime.strptime(f"{data_reserva} {hora_inicio}", "%Y-%m-%d %H:%M")
        dt_fim = datetime.strptime(f"{data_reserva} {hora_fim}", "%Y-%m-%d %H:%M")

        if dt_inicio >= dt_fim:
            return jsonify({'status': 'erro', 'mensagem': 'A saída deve ser depois da entrada'})

        if dt_inicio < datetime.now():
            return jsonify({'status': 'erro', 'mensagem': 'Não é possível reservar no passado'})

        conn = sqlite3.connect('reservas.db')
        cursor = conn.cursor()

        cursor.execute('''
            SELECT data, hora_inicio, hora_fim FROM reservas
            WHERE area=? AND data=?
        ''', (area, data_reserva))
        existentes = cursor.fetchall()

        for d, hi, hf in existentes:
            inicio_existente = datetime.strptime(f"{d} {hi}", "%Y-%m-%d %H:%M")
            fim_existente = datetime.strptime(f"{d} {hf}", "%Y-%m-%d %H:%M")
            if conflito(dt_inicio, dt_fim, inicio_existente, fim_existente):
                conn.close()
                return jsonify({'status': 'erro', 'mensagem': 'Horário já ocupado nesse local'})

        cursor.execute('''
            INSERT INTO reservas (nome, area, data, hora_inicio, hora_fim)
            VALUES (?, ?, ?, ?, ?)
        ''', (nome, area, data_reserva, hora_inicio, hora_fim))

        conn.commit()
        conn.close()
        return jsonify({'status': 'ok'})

    except Exception as e:
        print("ERRO:", e)
        return jsonify({'status': 'erro'})

# Listar reservas
@app.route('/reservas', methods=['GET'])
def listar_reservas():
    conn = sqlite3.connect('reservas.db')
    cursor = conn.cursor()
    cursor.execute('''
        SELECT id, nome, area, data, hora_inicio, hora_fim
        FROM reservas
        ORDER BY data, hora_inicio
    ''')
    dados = cursor.fetchall()
    conn.close()
    return jsonify(dados)

# Excluir reserva
@app.route('/excluir/<int:id>', methods=['DELETE'])
def excluir(id):
    conn = sqlite3.connect('reservas.db')
    cursor = conn.cursor()
    cursor.execute('DELETE FROM reservas WHERE id=?', (id,))
    conn.commit()
    conn.close()
    return jsonify({'status': 'ok'})

# Para o Render: usa host 0.0.0.0 e porta da variável de ambiente
if __name__ == '__main__':
    import os
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=True, host='0.0.0.0', port=port)