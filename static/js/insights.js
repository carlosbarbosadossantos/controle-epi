document.addEventListener("DOMContentLoaded", function () {

    // ===== GRÁFICO DE ESTOQUE (BARRAS MODERNO) =====
    const graficoEstoque = document.getElementById("graficoEstoque");

    if (graficoEstoque && typeof estoqueLabels !== "undefined") {
        new Chart(graficoEstoque, {
            type: "bar",
            data: {
                labels: estoqueLabels,
                datasets: [{
                    label: "Quantidade em Estoque",
                    data: estoqueValores,
                    backgroundColor: "#2563eb",
                    borderRadius: 8,
                    hoverBackgroundColor: "#1e40af"
                }]
            },
            options: {
                responsive: true,
                animation: {
                    duration: 1200
                },
                plugins: {
                    tooltip: {
                        backgroundColor: "#111827",
                        titleColor: "#ffffff",
                        bodyColor: "#ffffff",
                        padding: 10
                    },
                    legend: { display: false }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        grid: {
                            color: "#e5e7eb"
                        }
                    },
                    x: {
                        grid: {
                            display: false
                        }
                    }
                }
            }
        });
    }

    // ===== GRÁFICO DE RETIRADAS (ROSCA PROFISSIONAL) =====
    const graficoRetiradas = document.getElementById("graficoRetiradas");

    if (graficoRetiradas && typeof retiradaLabels !== "undefined") {
        new Chart(graficoRetiradas, {
            type: "doughnut",
            data: {
                labels: retiradaLabels,
                datasets: [{
                    data: retiradaValores,
                    backgroundColor: [
                        "#2563eb",
                        "#dc2626",
                        "#38bdf8",
                        "#9333ea",
                        "#16a34a"
                    ],
                    borderWidth: 2,
                    borderColor: "#ffffff"
                }]
            },
            options: {
                responsive: true,
                cutout: "60%",
                animation: {
                    animateRotate: true,
                    duration: 1200
                },
                plugins: {
                    legend: {
                        position: "bottom",
                        labels: {
                            padding: 15
                        }
                    },
                    tooltip: {
                        backgroundColor: "#111827",
                        titleColor: "#ffffff",
                        bodyColor: "#ffffff"
                    }
                }
            }
        });
    }

});
