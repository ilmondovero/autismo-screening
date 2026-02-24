// Dashboard JavaScript

let charts = {};

// Load dashboard data
async function loadDashboard() {
    try {
        // Load analytics data
        const analyticsResponse = await apiCall('/analytics');
        const analytics = analyticsResponse.data;
        
        // Load model comparison
        const modelsResponse = await apiCall('/models/comparison');
        const models = modelsResponse.data;
        
        // Update summary cards
        updateSummaryCards(analytics, models);
        
        // Create charts
        createCharts(analytics, models);
        
        // Hide loading spinner and show content
        document.getElementById('loadingSpinner').style.display = 'none';
        document.getElementById('dashboardContent').style.display = 'block';
        
    } catch (error) {
        console.error('Error loading dashboard:', error);
        showNotification('Errore nel caricamento dei dati: ' + (error.message || 'Errore sconosciuto'), 'danger');
        document.getElementById('loadingSpinner').style.display = 'none';
    }
}

// Update summary cards
function updateSummaryCards(analytics, models) {
    document.getElementById('totalCases').textContent = analytics.total_cases.toLocaleString();
    document.getElementById('asdPrevalence').textContent = formatPercentage(analytics.asd_percentage);
    document.getElementById('modelAccuracy').textContent = formatPercentage(models.accuracy[models.models.indexOf(models.best_model)] * 100);
    document.getElementById('bestModel').textContent = models.best_model;
}

// Create all charts
function createCharts(analytics, models) {
    // Gender distribution
    createPieChart('genderChart', 
        Object.keys(analytics.gender_distribution), 
        Object.values(analytics.gender_distribution),
        'Distribuzione per Genere'
    );
    
    // Ethnicity distribution
    createPieChart('ethnicityChart',
        Object.keys(analytics.ethnicity_distribution),
        Object.values(analytics.ethnicity_distribution),
        'Distribuzione per Etnia'
    );
    
    // Age distribution
    createBarChart('ageChart',
        Object.keys(analytics.age_distribution).map(age => `${age} mesi`),
        Object.values(analytics.age_distribution),
        'Casi per Età'
    );
    
    // Q-Chat scores
    createBarChart('qchatChart',
        Object.keys(analytics.qchat_scores).map(score => `Score ${score}`),
        Object.values(analytics.qchat_scores),
        'Distribuzione Punteggi Q-Chat'
    );
    
    // Jaundice correlation
    createDoughnutChart('jaundiceChart',
        ['Con Ittero', 'Senza Ittero'],
        [analytics.jaundice_correlation.with_jaundice, analytics.jaundice_correlation.without_jaundice],
        'Prevalenza ASD'
    );
    document.getElementById('withJaundice').textContent = formatPercentage(analytics.jaundice_correlation.with_jaundice);
    document.getElementById('withoutJaundice').textContent = formatPercentage(analytics.jaundice_correlation.without_jaundice);
    
    // Family history correlation
    createDoughnutChart('familyChart',
        ['Con Storia Familiare', 'Senza Storia'],
        [analytics.family_history_correlation.with_family_history, analytics.family_history_correlation.without_family_history],
        'Prevalenza ASD'
    );
    document.getElementById('withFamily').textContent = formatPercentage(analytics.family_history_correlation.with_family_history);
    document.getElementById('withoutFamily').textContent = formatPercentage(analytics.family_history_correlation.without_family_history);
    
    // Questions analysis
    const questionLabels = Object.keys(analytics.questions_analysis);
    const questionValues = Object.values(analytics.questions_analysis);
    createRadarChart('questionsChart', questionLabels, questionValues, 'Risposte Positive per Domanda');
    
    // Models comparison
    createModelsChart('modelsChart', models);
}

// Chart creation functions
function createPieChart(canvasId, labels, data, title) {
    const ctx = document.getElementById(canvasId).getContext('2d');
    charts[canvasId] = new Chart(ctx, {
        type: 'pie',
        data: {
            labels: labels,
            datasets: [{
                data: data,
                backgroundColor: [
                    '#FF6384',
                    '#36A2EB',
                    '#FFCE56',
                    '#4BC0C0',
                    '#9966FF',
                    '#FF9F40',
                    '#FF6384',
                    '#C9CBCF',
                    '#4BC0C0',
                    '#36A2EB',
                    '#FFCE56'
                ]
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'right',
                },
                title: {
                    display: false
                }
            }
        }
    });
}

function createBarChart(canvasId, labels, data, label) {
    const ctx = document.getElementById(canvasId).getContext('2d');
    charts[canvasId] = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: label,
                data: data,
                backgroundColor: '#36A2EB',
                borderColor: '#2E86AB',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true
                }
            },
            plugins: {
                legend: {
                    display: false
                }
            }
        }
    });
}

function createDoughnutChart(canvasId, labels, data, title) {
    const ctx = document.getElementById(canvasId).getContext('2d');
    charts[canvasId] = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: data,
                backgroundColor: ['#FF6384', '#36A2EB'],
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom'
                }
            }
        }
    });
}

function createRadarChart(canvasId, labels, data, label) {
    const ctx = document.getElementById(canvasId).getContext('2d');
    charts[canvasId] = new Chart(ctx, {
        type: 'radar',
        data: {
            labels: labels,
            datasets: [{
                label: label,
                data: data,
                backgroundColor: 'rgba(54, 162, 235, 0.2)',
                borderColor: '#36A2EB',
                pointBackgroundColor: '#36A2EB',
                pointBorderColor: '#fff',
                pointHoverBackgroundColor: '#fff',
                pointHoverBorderColor: '#36A2EB'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                r: {
                    beginAtZero: true
                }
            }
        }
    });
}

function createModelsChart(canvasId, models) {
    const ctx = document.getElementById(canvasId).getContext('2d');
    
    // Prepare datasets
    const datasets = [
        {
            label: 'Accuracy',
            data: models.accuracy.map(v => v * 100),
            backgroundColor: '#FF6384',
            borderColor: '#FF6384',
            borderWidth: 2,
            fill: false
        },
        {
            label: 'Precision',
            data: models.precision.map(v => v * 100),
            backgroundColor: '#36A2EB',
            borderColor: '#36A2EB',
            borderWidth: 2,
            fill: false
        },
        {
            label: 'Recall',
            data: models.recall.map(v => v * 100),
            backgroundColor: '#FFCE56',
            borderColor: '#FFCE56',
            borderWidth: 2,
            fill: false
        },
        {
            label: 'F1 Score',
            data: models.f1.map(v => v * 100),
            backgroundColor: '#4BC0C0',
            borderColor: '#4BC0C0',
            borderWidth: 2,
            fill: false
        }
    ];
    
    // Calculate min and max values for better scale
    const allValues = [
        ...models.accuracy.map(v => v * 100),
        ...models.precision.map(v => v * 100),
        ...models.recall.map(v => v * 100),
        ...models.f1.map(v => v * 100)
    ];
    
    const minValue = Math.min(...allValues);
    const maxValue = Math.max(...allValues);
    const range = maxValue - minValue;
    
    // Set scale with 5% padding and minimum 10% range for better visualization
    const padding = Math.max(range * 0.05, 2); // At least 2% padding
    const scaleMin = Math.max(0, minValue - padding);
    const scaleMax = Math.min(100, maxValue + padding);
    
    charts[canvasId] = new Chart(ctx, {
        type: 'line',
        data: {
            labels: models.models,
            datasets: datasets
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                title: {
                    display: true,
                    text: 'Confronto Performance Modelli ML'
                },
                legend: {
                    position: 'top'
                }
            },
            scales: {
                y: {
                    min: scaleMin,
                    max: scaleMax,
                    title: {
                        display: true,
                        text: 'Performance (%)'
                    },
                    ticks: {
                        callback: function(value) {
                            return value.toFixed(1) + '%';
                        }
                    }
                },
                x: {
                    ticks: {
                        autoSkip: false,
                        maxRotation: 45,
                        minRotation: 45
                    }
                }
            }
        }
    });
}

// Initialize dashboard on page load
document.addEventListener('DOMContentLoaded', loadDashboard);