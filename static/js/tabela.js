   function filtrarTabela() {
        const input = document.getElementById("searchInput");
        const filtro = input.value.toLowerCase();
        const linhas = document.querySelectorAll("#epiTable tbody tr");

        linhas.forEach(linha => {
            const texto = linha.innerText.toLowerCase();
            linha.style.display = texto.includes(filtro) ? "" : "none";
        });
    }