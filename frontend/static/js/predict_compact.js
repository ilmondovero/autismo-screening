// Compact Predict page JavaScript

let questions = {};
let currentStep = 1;
const totalSteps = 3;

// Step management
function changeStep(direction) {
    const nextStep = currentStep + direction;
    
    if (nextStep < 1 || nextStep > totalSteps) return;
    
    // Validate current step before proceeding
    if (direction > 0 && !validateCurrentStep()) {
        return;
    }
    
    // Hide current step
    document.getElementById(`step${currentStep}`).classList.add('d-none');
    
    // Show next step
    document.getElementById(`step${nextStep}`).classList.remove('d-none');
    
    currentStep = nextStep;
    updateProgress();
    updateButtons();
}

function updateProgress() {
    const progress = (currentStep / totalSteps) * 100;
    document.getElementById('progressBar').style.width = `${progress}%`;
    document.getElementById('currentStep').textContent = currentStep;
    document.getElementById('progressPercent').textContent = `${Math.round(progress)}%`;
}

function updateButtons() {
    const prevBtn = document.getElementById('prevBtn');
    const nextBtn = document.getElementById('nextBtn');
    const submitBtn = document.getElementById('submitBtn');
    
    // Previous button
    prevBtn.disabled = currentStep === 1;
    
    // Next/Submit buttons
    if (currentStep === totalSteps) {
        nextBtn.classList.add('d-none');
        submitBtn.classList.remove('d-none');
    } else {
        nextBtn.classList.remove('d-none');
        submitBtn.classList.add('d-none');
    }
}

function validateCurrentStep() {
    const currentStepElement = document.getElementById(`step${currentStep}`);
    const requiredFields = currentStepElement.querySelectorAll('[required]');
    const radioGroups = currentStepElement.querySelectorAll('input[type="radio"]');
    
    // Check required fields
    for (let field of requiredFields) {
        if (!field.value.trim()) {
            field.focus();
            showNotification(`Compila il campo: ${field.previousElementSibling.textContent}`, 'warning');
            return false;
        }
    }
    
    // Check radio groups (step 2)
    if (currentStep === 2) {
        const jaundiceChecked = document.querySelector('input[name="Jaundice"]:checked');
        const familyChecked = document.querySelector('input[name="Family_mem_with_ASD"]:checked');
        
        if (!jaundiceChecked) {
            showNotification('Seleziona una risposta per "Ittero alla nascita"', 'warning');
            return false;
        }
        if (!familyChecked) {
            showNotification('Seleziona una risposta per "Familiari con ASD"', 'warning');
            return false;
        }
    }
    
    // Check questions (step 3)
    if (currentStep === 3) {
        const questionInputs = currentStepElement.querySelectorAll('select[name^="A"]');
        for (let input of questionInputs) {
            if (!input.value) {
                input.focus();
                showNotification('Rispondi a tutte le domande comportamentali', 'warning');
                return false;
            }
        }
    }
    
    return true;
}

// Load questions with compact design
async function loadQuestions() {
    try {
        const response = await apiCall('/questions');
        questions = response.questions;
        
        const container = document.getElementById('questionsContainer');
        container.innerHTML = '';
        
        Object.keys(questions).forEach((qKey, index) => {
            const questionCard = createCompactQuestionCard(qKey, questions[qKey], index + 1);
            container.appendChild(questionCard);
        });
        
    } catch (error) {
        console.error('Error loading questions:', error);
        showNotification('Errore nel caricamento delle domande', 'danger');
    }
}

// Create compact question card
function createCompactQuestionCard(questionKey, questionText, questionNumber) {
    const div = document.createElement('div');
    div.className = 'question-item mb-3';
    
    const isQuestion10 = questionKey === 'A10';
    
    div.innerHTML = `
        <div class="question-compact">
            <div class="question-header">
                <span class="question-number">${questionNumber}</span>
                <h6 class="question-text mb-2">${questionText}</h6>
            </div>
            <div class="question-options">
                <select class="form-select form-select-sm" name="${questionKey}" id="${questionKey}" required>
                    <option value="">Seleziona risposta</option>
                    <option value="${isQuestion10 ? '1' : '0'}">Sempre</option>
                    <option value="${isQuestion10 ? '1' : '0'}">Di solito</option>
                    <option value="${isQuestion10 ? '1' : '1'}">A volte</option>
                    <option value="${isQuestion10 ? '0' : '1'}">Raramente</option>
                    <option value="${isQuestion10 ? '0' : '1'}">Mai</option>
                </select>
            </div>
        </div>
    `;
    
    return div;
}

// Handle form submission
document.getElementById('screeningForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    if (!validateCurrentStep()) {
        return;
    }
    
    // Show loading state
    const submitBtn = document.getElementById('submitBtn');
    const originalText = submitBtn.innerHTML;
    submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Elaborazione...';
    submitBtn.disabled = true;
    
    try {
        // Collect form data
        const formData = new FormData(e.target);
        const data = {};
        
        for (let [key, value] of formData.entries()) {
            data[key] = value;
        }
        
        // Convert Age_Mons to Age_Years
        data.Age_Years = Math.floor(parseInt(data.Age_Mons) / 12);
        delete data.Age_Mons;
        
        // Make prediction
        const response = await apiCall('/predict', 'POST', data);
        
        // Show result
        showCompactResult(response);
        
    } catch (error) {
        console.error('Error making prediction:', error);
        showNotification('Errore nella predizione', 'danger');
    } finally {
        // Restore button
        submitBtn.innerHTML = originalText;
        submitBtn.disabled = false;
    }
});

// Show compact result
function showCompactResult(result) {
    const isPositive = result.prediction === 'Yes';
    const probability = (result.probability * 100).toFixed(1);
    
    const resultContent = document.getElementById('resultContent');
    resultContent.innerHTML = `
        <div class="text-center mb-4">
            <div class="result-icon mb-3">
                <i class="fas fa-${isPositive ? 'exclamation-triangle' : 'check-circle'} fa-3x text-${isPositive ? 'warning' : 'success'}"></i>
            </div>
            <h4 class="${isPositive ? 'text-warning' : 'text-success'}">
                ${isPositive ? 'Possibili Tratti ASD Rilevati' : 'Nessun Tratto ASD Rilevato'}
            </h4>
        </div>
        
        <div class="row text-center mb-4">
            <div class="col-4">
                <div class="metric-card">
                    <div class="metric-value text-primary">${result.qchat_score}</div>
                    <div class="metric-label">Punteggio Q-Chat</div>
                </div>
            </div>
            <div class="col-4">
                <div class="metric-card">
                    <div class="metric-value text-${isPositive ? 'warning' : 'success'}">${probability}%</div>
                    <div class="metric-label">Probabilità ASD</div>
                </div>
            </div>
            <div class="col-4">
                <div class="metric-card">
                    <span class="badge bg-${isPositive ? 'warning' : 'success'} fs-6">${result.risk_level}</span>
                    <div class="metric-label mt-1">Livello Rischio</div>
                </div>
            </div>
        </div>
        
        <div class="alert alert-${isPositive ? 'warning' : 'info'} text-center">
            <strong>Raccomandazione:</strong><br>
            ${result.recommendation}
        </div>
    `;
    
    // Show modal
    const modal = new bootstrap.Modal(document.getElementById('resultModal'));
    modal.show();
}

// Reset form
function resetForm() {
    document.getElementById('screeningForm').reset();
    currentStep = 1;
    
    // Hide all steps except first
    for (let i = 2; i <= totalSteps; i++) {
        document.getElementById(`step${i}`).classList.add('d-none');
    }
    document.getElementById('step1').classList.remove('d-none');
    
    updateProgress();
    updateButtons();
    
    const modal = bootstrap.Modal.getInstance(document.getElementById('resultModal'));
    if (modal) modal.hide();
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    loadQuestions();
    updateProgress();
    updateButtons();
});