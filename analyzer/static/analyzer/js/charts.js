const chartDataElement = document.getElementById("sentiment-chart-data");
const chartData = chartDataElement ? JSON.parse(chartDataElement.textContent) : null;

const palette = {
    positive: "#31d98b",
    negative: "#ff5d73",
    neutral: "#63a7ff",
    grid: "rgba(255, 255, 255, 0.08)",
    text: "#c2cad6",
};

const defaultChartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
        legend: {
            display: false,
        },
        tooltip: {
            backgroundColor: "rgba(8, 11, 18, 0.94)",
            borderColor: "rgba(255, 255, 255, 0.14)",
            borderWidth: 1,
            titleColor: "#f4f7fb",
            bodyColor: "#c2cad6",
            padding: 12,
        },
    },
};

function renderDoughnutChart(data) {
    const canvas = document.getElementById("sentimentDoughnutChart");

    if (!canvas) {
        return;
    }

    new Chart(canvas, {
        type: "doughnut",
        data: {
            labels: data.labels,
            datasets: [
                {
                    data: data.percentages,
                    backgroundColor: [palette.positive, palette.negative, palette.neutral],
                    borderColor: "rgba(8, 11, 18, 0.95)",
                    borderWidth: 4,
                    hoverOffset: 8,
                },
            ],
        },
        options: {
            ...defaultChartOptions,
            cutout: "68%",
        },
    });
}

function renderBarChart(data) {
    const canvas = document.getElementById("sentimentBarChart");

    if (!canvas) {
        return;
    }

    new Chart(canvas, {
        type: "bar",
        data: {
            labels: data.labels,
            datasets: [
                {
                    label: "Comments",
                    data: data.counts,
                    backgroundColor: [
                        "rgba(49, 217, 139, 0.72)",
                        "rgba(255, 93, 115, 0.72)",
                        "rgba(99, 167, 255, 0.72)",
                    ],
                    borderColor: [palette.positive, palette.negative, palette.neutral],
                    borderWidth: 1,
                    borderRadius: 8,
                },
            ],
        },
        options: {
            ...defaultChartOptions,
            scales: {
                x: {
                    grid: {
                        display: false,
                    },
                    ticks: {
                        color: palette.text,
                    },
                },
                y: {
                    beginAtZero: true,
                    grid: {
                        color: palette.grid,
                    },
                    ticks: {
                        color: palette.text,
                        precision: 0,
                    },
                },
            },
        },
    });
}

function attachLoadingState() {
    const form = document.querySelector(".url-form");

    if (!form) {
        return;
    }

    form.addEventListener("submit", () => {
        const button = form.querySelector("button");

        if (button) {
            button.classList.add("is-loading");
            button.textContent = "Analyzing...";
        }
    });
}

if (chartData) {
    renderDoughnutChart(chartData);
    renderBarChart(chartData);
}

attachLoadingState();
