const inputFuncionario = document.getElementById("funcionario");
const lista = document.getElementById("listaFuncionarios");
const assinatura = document.getElementById("assinatura");

// AUTOCOMPLETE
inputFuncionario.addEventListener("keyup", async () => {
    const termo = inputFuncionario.value.trim();

    // Limpa se pouco texto
  if (termo.length < 2) {
    lista.innerHTML = "";
    return;
}

    try {
        const response = await fetch(`/buscar_funcionarios?q=${termo}`);
        const funcionarios = await response.json();

        lista.innerHTML = "";

        // Se não retornar nada
        if (funcionarios.length === 0) {
            return;
        }

        funcionarios.forEach(func => {
            const item = document.createElement("div");
            item.classList.add("item-autocomplete");

            // Mostra só o nome
            item.innerText = func.nome;

           item.onclick = () => {

    inputFuncionario.value = func.nome;

    document.getElementById("funcionario_id").value = func.id;

    lista.innerHTML = "";
};

            lista.appendChild(item);
        });

    } catch (erro) {
        console.error("Erro ao buscar funcionários:", erro);
    }
});



/* ===============================
   AUTOCOMPLETE EPI
================================ */

const inputEpi = document.getElementById("epi");
const listaEpi = document.getElementById("listaEpis");
const epiId = document.getElementById("epi_id");
const caEpi = document.getElementById("ca_epi");

inputEpi.addEventListener("keyup", async () => {
    const termo = inputEpi.value.trim();

    if (termo.length < 2) {
        listaEpi.innerHTML = "";
        return;
    }

    try {
        const response = await fetch(`/buscar_epis?q=${termo}`);
        const epis = await response.json();

        listaEpi.innerHTML = "";

        epis.forEach(epi => {
            const item = document.createElement("div");
            item.classList.add("item-autocomplete");
            item.innerText = `${epi.nome} (CA ${epi.ca})`;

            item.onclick = () => {
                inputEpi.value = epi.nome;
                epiId.value = epi.id;
                caEpi.value = epi.ca;
                listaEpi.innerHTML = "";
            };

            listaEpi.appendChild(item);
        });

    } catch (erro) {
        console.error("Erro ao buscar EPIs:", erro);
    }
});



// FECHA AUTOCOMPLETE AO CLICAR FORA
document.addEventListener("click", (e) => {
    if (!e.target.closest(".campo-autocomplete")) {
        document.getElementById("listaFuncionarios").innerHTML = "";
        document.getElementById("listaEpis").innerHTML = "";
    }
});



const canvas = document.getElementById("canvasAssinatura");
const ctx = canvas.getContext("2d");
const inputAssinatura = document.getElementById("assinatura");

let desenhando = false;

// MELHORAR QUALIDADE DO CANVAS
function ajustarCanvas() {
    const rect = canvas.getBoundingClientRect();
    const escala = window.devicePixelRatio || 2;

    canvas.width = rect.width * escala;
    canvas.height = rect.height * escala;

    ctx.setTransform(1, 0, 0, 1, 0, 0); // evita multiplicar escala
    ctx.scale(escala, escala);

    ctx.lineWidth = 1.5;
    ctx.lineCap = "round";
    ctx.lineJoin = "round";
    ctx.strokeStyle = "black";
}

// roda quando a página abre
ajustarCanvas();

// se redimensionar a tela
window.addEventListener("resize", ajustarCanvas);

function pegarPosicao(e) {
    const rect = canvas.getBoundingClientRect();
    return {
        x: e.clientX - rect.left,
        y: e.clientY - rect.top
    };
}

canvas.addEventListener("pointerdown", (e) => {
    e.preventDefault();
    desenhando = true;

    const pos = pegarPosicao(e);

    ctx.beginPath();
    ctx.moveTo(pos.x, pos.y);
});

canvas.addEventListener("pointermove", (e) => {
    if (!desenhando) return;

    e.preventDefault();

    const pos = pegarPosicao(e);

    ctx.lineTo(pos.x, pos.y);
    ctx.stroke();
});

canvas.addEventListener("pointerup", (e) => {
    e.preventDefault();
    desenhando = false;
    salvarAssinatura();
});

canvas.addEventListener("pointerleave", () => {
    desenhando = false;
});

function salvarAssinatura() {
    inputAssinatura.value = canvas.toDataURL("image/png");
}

function limparAssinatura() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    inputAssinatura.value = "";
}

document.querySelector("form").addEventListener("submit", () => {

    inputAssinatura.value =
        canvas.toDataURL("image/png");

});