const input = document.getElementById("nome_funcionario");
const lista = document.getElementById("listaFuncionarios");

/* ===============================
   AUTOCOMPLETE FUNCIONÁRIOS
================================ */

input.addEventListener("input", async function () {

    const termo = this.value.trim();

    // LIMPA
    if (termo.length < 2) {

        lista.innerHTML = "";

        return;
    }

    try {

        const response =
            await fetch(`/buscar_funcionarios?q=${termo}`);

        const funcionarios =
            await response.json();

        lista.innerHTML = "";

        // SEM RESULTADO
        if (funcionarios.length === 0) {

            lista.innerHTML = `
                <div class="item-autocomplete vazio">
                    Nenhum funcionário encontrado
                </div>
            `;

            return;
        }

        // MONTA LISTA
        funcionarios.forEach(func => {

            const item =
                document.createElement("div");

            item.classList.add("item-autocomplete");

            item.innerHTML = `
                <strong>${func.nome}</strong>
                <span>${func.matricula}</span>
            `;

            // CLICK
            item.addEventListener("click", () => {

                input.value = func.nome;

                lista.innerHTML = "";

            });

            lista.appendChild(item);

        });

    } catch (erro) {

        console.error(
            "Erro ao buscar funcionários:",
            erro
        );
    }
});

/* ===============================
   FECHAR AUTOCOMPLETE
================================ */

document.addEventListener("click", function (e) {

    if (!e.target.closest(".campo-autocomplete")) {

        lista.innerHTML = "";
    }
});