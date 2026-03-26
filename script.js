let area = "";

// selecionar área
function selecionarArea(nomeArea) {
    area = nomeArea;
    document.getElementById("areaSelecionada").textContent =
        "Área selecionada: " + area;
}

// fazer reserva
function reservar() {
    const nome = document.getElementById("nome").value;
    const data = document.getElementById("data").value;
    const hora = document.getElementById("hora").value;

    if (!area || !nome || !data || !hora) {
        alert("Preencha tudo!");
        return;
    }

    fetch('/reservar', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ area, nome, data, hora })
    })
    .then(res => res.json())
    .then(() => {
        alert("Reserva feita!");
        carregarReservas();
    });
}

// carregar reservas
function carregarReservas() {
    fetch('/reservas')
    .then(res => res.json())
    .then(dados => {
        const lista = document.getElementById("lista");
        lista.innerHTML = "";

        dados.forEach(reserva => {
            const item = document.createElement("li");
            item.textContent = `${reserva[0]} - ${reserva[1]} às ${reserva[2]}`;
            lista.appendChild(item);
        });
    });
}

// carregar ao abrir
window.onload = carregarReservas;