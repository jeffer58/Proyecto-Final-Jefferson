# Proyecto Final – Juego en Python # Nombre: [Jefferson Wilfredo Gonzales Bocanegra] # Juego: [Aprende Ajedrez basico] # Fecha: 25/10/2025 # Carrera: Ingeniería en Sistemas
from flask import Flask, render_template_string, redirect, url_for

app = Flask(__name__)

tablero = [
    ["r","n","b","q","k","b","n","r"],
    ["p","p","p","p","p","p","p","p"],
    ["","","","","","","",""],
    ["","","","","","","",""],
    ["","","","","","","",""],
    ["","","","","","","",""],
    ["P","P","P","P","P","P","P","P"],
    ["R","N","B","Q","K","B","N","R"]
]

PIEZAS_EMOJI = {
    "r": "♜", "n": "♞", "b": "♝", "q": "♛", "k": "♚", "p": "♟",
    "R": "♖", "N": "♘", "B": "♗", "Q": "♕", "K": "♔", "P": "♙",
    "": ""
}

HOME_TEMPLATE = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <style>
        body {
           background: url('https://images.unsplash.com/photo-1502886315456-e6c2e728db92?fm=jpg&q=60&w=3000&ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxwaG90by1yZWxhdGVkfDEwfHx8ZW58MHx8fHx8') no-repeat center center;
           background-size: cover;
           color: black;
           text-align: center;
           font-family: Arial, sans-serif;
           height: 100vh;
           display: flex;
           flex-direction: column;
           justify-content: center;
           align-items: center;
           border: 4px white;
        }
        h1 { font-size: 48px; margin-bottom: 20px; }
        button {
            font-size: 22px;
            padding: 12px 24px;
            border: none;
            border-radius: 10px;
            cursor: pointer;
            background-color: #00b894;
            color: white;
            transition: 0.3s;
        }
        button:hover {
            background-color: #019875;
            transform: scale(1.05);
        }
    </style>
</head>
<body>
    <h1>Ajedrez</h1>
    <br>
    <h1>Dale click para iniciar</h1>
    <button onclick="window.location.href='{{ url_for('tablero_view') }}'">Iniciar partida</button>
</body>
</html>
"""

GAME_TEMPLATE = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <style>
        body { 
            margin: 0;
            padding: 0;
            height: 100vh;
            width: 100vw;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            font-family: Arial, sans-serif; 
            text-align: center; 
            color: white; 
            background: url('https://cdn.pixabay.com/photo/2016/03/15/02/42/floor-1256804_1280.jpg') no-repeat center center;
            background-size: cover;
            background-attachment: fixed;
        }
        table { 
            border-collapse: collapse; 
            margin: 20px auto; 
            box-shadow: 0 0 20px rgba(0,0,0,0.5);
        }
        td {
            width: 70px;
            height: 70px;
            text-align: center;
            vertical-align: middle;
            font-size: 48px;
            cursor: pointer;
            transition: background-color 0.2s;
        }
        .blanca { background-color: #f0f0f0; }
        .gris { background-color: #808080; }
        .selected { outline: 3px solid red; }
        .negra-pieza { color: black; }
        .blanca-pieza { color: white; text-shadow: 0 0 4px #000; }

        .menu { margin-top: 20px; }
        button {
            background-color: #00b894;
            color: white;
            border: none;
            padding: 10px 20px;
            font-size: 18px;
            border-radius: 8px;
            cursor: pointer;
        }
        button:hover { background-color: #019875; }
    </style>
</head>
<body>
    <h1>Tablero</h1>
    <table>
        {% for i in range(tablero|length) %}
        <tr>
            {% for j in range(tablero[i]|length) %}
            {% set color = 'blanca' if (i + j) % 2 == 0 else 'gris' %}
            {% set pieza = tablero[i][j] %}
            {% if pieza.isupper() %}
                {% set clase_pieza = 'blanca-pieza' %}
            {% elif pieza.islower() %}
                {% set clase_pieza = 'negra-pieza' %}
            {% else %}
                {% set clase_pieza = '' %} 
            {% endif %}
            <td id="cell-{{i}}-{{j}}" 
                class="{{ color }}" 
                data-pieza="{{ tablero[i][j] }}" 
                onclick="moverPieza({{i}}, {{j}})">
                <span class="{{ clase_pieza }}">{{ PIEZAS_EMOJI[pieza] }}</span>
            </td>
            {% endfor %}
        </tr>
        {% endfor %}
    </table>

    <div class="menu">
        <button onclick="window.location.href='{{ url_for('home') }}'">Volver al inicio</button>
    </div>

    <script>
        let seleccionada = null;
        let iOrigen, jOrigen;

        function esMovimientoValido(pieza, iO, jO, iD, jD) {
            let filaDiff = iD - iO;
            let colDiff = jD - jO;

            switch(pieza) {
                case 'P': // Peón blanco
                    return filaDiff === -1 && colDiff === 0;
                case 'p': // Peón negro
                    return filaDiff === 1 && colDiff === 0;
                case 'R': case 'r': // Torre
                    return (filaDiff === 0 || colDiff === 0);
                case 'N': case 'n': // Caballo
                    return (Math.abs(filaDiff) === 2 && Math.abs(colDiff) === 1) ||
                           (Math.abs(filaDiff) === 1 && Math.abs(colDiff) === 2);
                case 'B': case 'b': // Alfil
                    return Math.abs(filaDiff) === Math.abs(colDiff);
                case 'Q': case 'q': // Reina
                    return (filaDiff === 0 || colDiff === 0) || (Math.abs(filaDiff) === Math.abs(colDiff));
                case 'K': case 'k': // Rey
                    return Math.abs(filaDiff) <= 1 && Math.abs(colDiff) <= 1;
                default:
                    return false;
            }
        }

        function moverPieza(i, j) {
            const celda = document.getElementById(`cell-${i}-${j}`);
            if (seleccionada === null && celda.innerText.trim() !== "") {
                seleccionada = celda;
                iOrigen = i;
                jOrigen = j;
                celda.classList.add("selected");
            } else if (seleccionada !== null) {
                let pieza = seleccionada.dataset.pieza; // <-- letra original
                if (esMovimientoValido(pieza, iOrigen, jOrigen, i, j)) {
                    celda.innerHTML = seleccionada.innerHTML;
                    celda.dataset.pieza = seleccionada.dataset.pieza; // actualizar data-pieza
                    seleccionada.innerHTML = "";
                    seleccionada.dataset.pieza = ""; // limpiar data-pieza
                    seleccionada.classList.remove("selected");
                    seleccionada = null;
                } else {
                    alert("Movimiento no válido para esta pieza");
                    seleccionada.classList.remove("selected");
                    seleccionada = null;
                }
            }
        }
    </script>

</body>
</html>
"""


@app.route('/')
def home():
    return render_template_string(HOME_TEMPLATE)

@app.route('/jugar')
def tablero_view():
    return render_template_string(GAME_TEMPLATE, tablero=tablero, PIEZAS_EMOJI=PIEZAS_EMOJI)

if __name__ == '__main__':
    app.run(debug=True)
