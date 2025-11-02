// Global state
let uploadedImages = [];
let sessionStats = null;
let trendChart = null;

// Initialize
document.addEventListener('DOMContentLoaded', function() {
    setupFileUpload();
    setupDragAndDrop();
    initializeChart();
    refreshStats();
});

// File upload setup
function setupFileUpload() {
    const fileInput = document.getElementById('fileInput');
    fileInput.addEventListener('change', handleFileSelect);
}

function setupDragAndDrop() {
    const uploadArea = document.getElementById('uploadArea');
    
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('dragover');
    });
    
    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('dragover');
    });
    
    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('dragover');
        
        const files = Array.from(e.dataTransfer.files).filter(file => 
            file.type.startsWith('image/')
        );
        
        if (files.length > 0) {
            processFiles(files);
        }
    });
}

function handleFileSelect(event) {
    const files = Array.from(event.target.files);
    if (files.length > 0) {
        processFiles(files);
    }
}

async function processFiles(files) {
    const progressDiv = document.getElementById('uploadProgress');
    const progressFill = document.getElementById('progressFill');
    const progressText = document.getElementById('progressText');
    
    progressDiv.style.display = 'block';
    
    for (let i = 0; i < files.length; i++) {
        const file = files[i];
        const progress = ((i + 1) / files.length) * 100;
        
        progressFill.style.width = progress + '%';
        progressText.textContent = `Processing ${i + 1} of ${files.length}...`;
        
        try {
            const result = await uploadImage(file);
            uploadedImages.push(result);
        } catch (error) {
            console.error('Error processing file:', error);
            alert(`Error processing ${file.name}: ${error.message}`);
        }
    }
    
    progressDiv.style.display = 'none';
    displayResults();
    refreshStats();
}

async function uploadImage(file) {
    const formData = new FormData();
    formData.append('image', file);
    
    const response = await fetch('http://localhost:5000/upload', {
        method: 'POST',
        body: formData
    });
    
    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.error || 'Upload failed');
    }
    
    return await response.json();
}

function displayResults() {
    const resultsSection = document.getElementById('resultsSection');
    const resultsGrid = document.getElementById('resultsGrid');
    
    if (uploadedImages.length === 0) {
        resultsSection.style.display = 'none';
        return;
    }
    
    resultsSection.style.display = 'block';
    resultsGrid.innerHTML = '';
    
    // Show only the last 6 results
    const recentImages = uploadedImages.slice(-6);
    
    recentImages.forEach(result => {
        const card = createResultCard(result);
        resultsGrid.appendChild(card);
    });
}

function createResultCard(result) {
    const card = document.createElement('div');
    card.className = `result-card ${result.health_status}`;
    
    card.innerHTML = `
        <img src="/results/${result.ndvi_filename}" alt="NDVI Visualization" class="result-image">
        <div class="result-details">
            <div class="result-header">
                <span class="health-badge ${result.health_status}">
                    ${result.health_status.charAt(0).toUpperCase() + result.health_status.slice(1)}
                </span>
                <span class="ndvi-value">NDVI: ${result.avg_ndvi.toFixed(4)}</span>
            </div>
            <div class="confidence">
                Confidence: ${result.confidence.toFixed(2)}%
                <div class="confidence-bar">
                    <div class="confidence-fill ${result.health_status}" 
                         style="width: ${result.confidence}%"></div>
                </div>
            </div>
        </div>
    `;
    
    return card;
}

async function refreshStats() {
    try {
        const response = await fetch('http://localhost:5000/session/stats');
        if (!response.ok) {
            throw new Error('Failed to fetch stats');
        }
        
        sessionStats = await response.json();
        updateStatsDisplay();
        updateHeatmap();
        updateTrendChart();
    } catch (error) {
        console.error('Error refreshing stats:', error);
    }
}

function updateStatsDisplay() {
    if (!sessionStats || sessionStats.total_images === 0) {
        document.getElementById('totalImages').textContent = '0';
        document.getElementById('healthyCount').textContent = '0';
        document.getElementById('unhealthyCount').textContent = '0';
        document.getElementById('avgNDVI').textContent = '0.00';
        return;
    }
    
    document.getElementById('totalImages').textContent = sessionStats.total_images;
    document.getElementById('healthyCount').textContent = sessionStats.healthy_count;
    document.getElementById('unhealthyCount').textContent = sessionStats.unhealthy_count;
    document.getElementById('avgNDVI').textContent = sessionStats.overall_avg_ndvi.toFixed(4);
}

function updateHeatmap() {
    const canvas = document.getElementById('heatmapCanvas');
    const ctx = canvas.getContext('2d');
    
    // Set canvas size
    canvas.width = 800;
    canvas.height = 300;
    
    // Clear canvas
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    
    if (!sessionStats || sessionStats.images.length === 0) {
        ctx.fillStyle = '#f0f0f0';
        ctx.font = '20px Arial';
        ctx.textAlign = 'center';
        ctx.fillText('No data available. Upload images to see heatmap.', 
                     canvas.width / 2, canvas.height / 2);
        return;
    }
    
    // Create heatmap data
    const gridSize = 20;
    const cols = Math.floor(canvas.width / gridSize);
    const rows = Math.floor(canvas.height / gridSize);
    
    // Initialize grid
    const heatmapData = [];
    for (let i = 0; i < rows; i++) {
        heatmapData[i] = [];
        for (let j = 0; j < cols; j++) {
            heatmapData[i][j] = { healthy: 0, unhealthy: 0 };
        }
    }
    
    // Fill heatmap based on image data
    sessionStats.images.forEach((img, idx) => {
        const row = Math.floor((idx / cols) % rows);
        const col = idx % cols;
        
        if (row < rows && col < cols) {
            if (img.health_status === 'healthy') {
                heatmapData[row][col].healthy++;
            } else {
                heatmapData[row][col].unhealthy++;
            }
        }
    });
    
    // Draw heatmap
    const maxValue = Math.max(...heatmapData.flat().map(cell => 
        cell.healthy + cell.unhealthy
    ));
    
    for (let i = 0; i < rows; i++) {
        for (let j = 0; j < cols; j++) {
            const cell = heatmapData[i][j];
            const total = cell.healthy + cell.unhealthy;
            
            if (total > 0) {
                const intensity = total / maxValue;
                const x = j * gridSize;
                const y = i * gridSize;
                
                // Determine color based on health ratio
                if (cell.healthy > cell.unhealthy) {
                    ctx.fillStyle = `rgba(40, 167, 69, ${0.3 + intensity * 0.7})`;
                } else {
                    ctx.fillStyle = `rgba(220, 53, 69, ${0.3 + intensity * 0.7})`;
                }
                
                ctx.fillRect(x, y, gridSize - 2, gridSize - 2);
            }
        }
    }
}

function initializeChart() {
    const ctx = document.getElementById('trendChart').getContext('2d');
    
    trendChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'NDVI Value',
                data: [],
                borderColor: '#667eea',
                backgroundColor: 'rgba(102, 126, 234, 0.1)',
                borderWidth: 2,
                fill: true,
                tension: 0.4
            }, {
                label: 'Healthy Threshold',
                data: [],
                borderColor: '#28a745',
                borderWidth: 1,
                borderDash: [5, 5],
                fill: false
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: false,
                    min: -0.5,
                    max: 1.0,
                    ticks: {
                        precision: 2
                    }
                }
            },
            plugins: {
                legend: {
                    display: true,
                    position: 'top'
                }
            }
        }
    });
}

function updateTrendChart() {
    if (!sessionStats || sessionStats.images.length === 0) {
        trendChart.data.labels = [];
        trendChart.data.datasets[0].data = [];
        trendChart.data.datasets[1].data = [];
        trendChart.update();
        return;
    }
    
    const labels = sessionStats.images.map((_, idx) => `Image ${idx + 1}`);
    const ndviValues = sessionStats.images.map(img => img.avg_ndvi);
    const thresholdValues = new Array(sessionStats.images.length).fill(0.3);
    
    trendChart.data.labels = labels;
    trendChart.data.datasets[0].data = ndviValues;
    trendChart.data.datasets[1].data = thresholdValues;
    trendChart.update();
}

async function resetSession() {
    if (!confirm('Are you sure you want to reset the session? All data will be lost.')) {
        return;
    }
    
    try {
        const response = await fetch('http://localhost:5000/session/reset', {
            method: 'POST'
        });
        
        if (response.ok) {
            uploadedImages = [];
            sessionStats = null;
            displayResults();
            refreshStats();
        }
    } catch (error) {
        console.error('Error resetting session:', error);
    }
}

