// Auto-collapse navbar on link click (for all pages)
document.addEventListener('DOMContentLoaded', function () {
    var navLinks = document.querySelectorAll('.navbar-nav .nav-link');
    var navbarCollapse = document.getElementById('navbarNav');
    if (navbarCollapse && navLinks.length > 0 && window.bootstrap) {
        navLinks.forEach(function(link) {
            link.addEventListener('click', function() {
                var bsCollapse = bootstrap.Collapse.getOrCreateInstance(navbarCollapse);
                bsCollapse.hide();
            });
        });
    }
});
// Utility function to format currency
function formatCurrency(value) {
    return '₹' + value.toLocaleString('en-IN', { maximumFractionDigits: 0 });
}

// Utility function to format numbers
function formatNumber(value) {
    return value.toLocaleString('en-IN');
}

// Chart color schemes
const colorSchemes = {
    primary: ['#667eea', '#764ba2', '#f093fb', '#4facfe', '#00f2fe', '#43e97b', '#38f9d7'],
    revenue: 'rgba(102, 126, 234, 0.8)',
    forecast: 'rgba(118, 75, 162, 0.6)',
    sales: 'rgba(67, 233, 123, 0.8)'
};

// Initialize charts object
const charts = {};

// Load overview data
async function loadOverview() {
    try {
        const response = await fetch('/api/overview');
        const data = await response.json();
        
        document.getElementById('total-sales').textContent = formatNumber(data.total_sales);
        document.getElementById('total-revenue').textContent = formatCurrency(data.total_revenue);
        document.getElementById('total-customers').textContent = formatNumber(data.total_customers);
        document.getElementById('total-medicines').textContent = formatNumber(data.total_medicines);
        document.getElementById('date-range').textContent = `${data.first_date} to ${data.last_date}`;
    } catch (error) {
        console.error('Error loading overview:', error);
    }
}

// Load quarterly sales chart
async function loadQuarterlyChart() {
    try {
        const response = await fetch('/api/quarterly-sales');
        const data = await response.json();
        
        const ctx = document.getElementById('quarterlyChart').getContext('2d');
        charts.quarterly = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: data.quarters,
                datasets: [{
                    label: 'Revenue (₹)',
                    data: data.revenue,
                    backgroundColor: colorSchemes.revenue,
                    borderColor: '#667eea',
                    borderWidth: 2,
                    borderRadius: 8
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                plugins: {
                    legend: {
                        display: true,
                        position: 'top'
                    },
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                return 'Revenue: ' + formatCurrency(context.parsed.y);
                            }
                        }
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            callback: function(value) {
                                return '₹' + (value / 1000).toFixed(0) + 'K';
                            }
                        }
                    }
                }
            }
        });
    } catch (error) {
        console.error('Error loading quarterly chart:', error);
    }
}

// Load monthly sales chart
async function loadMonthlyChart() {
    try {
        const response = await fetch('/api/monthly-sales');
        const data = await response.json();
        
        const ctx = document.getElementById('monthlyChart').getContext('2d');
        charts.monthly = new Chart(ctx, {
            type: 'line',
            data: {
                labels: data.months,
                datasets: [{
                    label: 'Revenue (₹)',
                    data: data.revenue,
                    borderColor: '#667eea',
                    backgroundColor: 'rgba(102, 126, 234, 0.1)',
                    borderWidth: 3,
                    fill: true,
                    tension: 0.4,
                    pointRadius: 4,
                    pointHoverRadius: 6
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                plugins: {
                    legend: {
                        display: true
                    },
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                return 'Revenue: ' + formatCurrency(context.parsed.y);
                            }
                        }
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            callback: function(value) {
                                return '₹' + (value / 1000).toFixed(0) + 'K';
                            }
                        }
                    }
                }
            }
        });
    } catch (error) {
        console.error('Error loading monthly chart:', error);
    }
}

// Load top medicines chart
async function loadTopMedicinesChart() {
    try {
        const response = await fetch('/api/top-medicines?limit=10');
        const data = await response.json();
        
        const ctx = document.getElementById('topMedicinesChart').getContext('2d');
        charts.topMedicines = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: data.medicines,
                datasets: [{
                    label: 'Quantity Sold',
                    data: data.quantities,
                    backgroundColor: colorSchemes.primary,
                    borderWidth: 0,
                    borderRadius: 6
                }]
            },
            options: {
                indexAxis: 'y',
                responsive: true,
                maintainAspectRatio: true,
                plugins: {
                    legend: {
                        display: false
                    },
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                return 'Sold: ' + formatNumber(context.parsed.x) + ' units';
                            }
                        }
                    }
                },
                scales: {
                    x: {
                        beginAtZero: true
                    }
                }
            }
        });
    } catch (error) {
        console.error('Error loading top medicines chart:', error);
    }
}

// Load stockout risk table
async function loadStockoutRisk() {
    try {
        const response = await fetch('/api/stockout-risk');
        const data = await response.json();
        
        const tbody = document.getElementById('stockoutTableBody');
        tbody.innerHTML = '';
        
        for (let i = 0; i < data.medicines.length; i++) {
            const row = document.createElement('tr');
            
            const riskClass = data.risk_levels[i] === 'Critical' ? 'badge-critical' :
                            data.risk_levels[i] === 'High' ? 'badge-high' :
                            data.risk_levels[i] === 'Medium' ? 'badge-medium' : 'badge-low';
            
            row.innerHTML = `
                <td><strong>${data.medicines[i]}</strong></td>
                <td>${data.categories[i]}</td>
                <td>${formatNumber(data.total_sold[i])}</td>
                <td>${formatNumber(data.total_purchased[i])}</td>
                <td><strong>${data.utilization_pct[i]}%</strong></td>
                <td><span class="badge ${riskClass}">${data.risk_levels[i]}</span></td>
            `;
            
            tbody.appendChild(row);
        }
    } catch (error) {
        console.error('Error loading stockout risk:', error);
    }
}

// Load category distribution chart
async function loadCategoryChart() {
    try {
        const response = await fetch('/api/category-distribution');
        const data = await response.json();
        
        const ctx = document.getElementById('categoryChart').getContext('2d');
        charts.category = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: data.categories,
                datasets: [{
                    data: data.revenues,
                    backgroundColor: colorSchemes.primary,
                    borderWidth: 2,
                    borderColor: '#fff'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                plugins: {
                    legend: {
                        position: 'right'
                    },
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                const total = context.dataset.data.reduce((a, b) => a + b, 0);
                                const percentage = ((context.parsed / total) * 100).toFixed(1);
                                return context.label + ': ' + formatCurrency(context.parsed) + ' (' + percentage + '%)';
                            }
                        }
                    }
                }
            }
        });
    } catch (error) {
        console.error('Error loading category chart:', error);
    }
}

// Load customer segmentation chart
async function loadCustomerSegmentChart() {
    try {
        const response = await fetch('/api/customer-segments');
        const data = await response.json();
        
        const ctx = document.getElementById('customerSegmentChart').getContext('2d');
        charts.customerSegment = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: data.segments,
                datasets: [
                    {
                        label: 'Number of Customers',
                        data: data.customer_counts,
                        backgroundColor: 'rgba(102, 126, 234, 0.8)',
                        borderRadius: 6,
                        yAxisID: 'y'
                    },
                    {
                        label: 'Total Revenue (₹)',
                        data: data.total_revenues,
                        backgroundColor: 'rgba(67, 233, 123, 0.8)',
                        borderRadius: 6,
                        yAxisID: 'y1'
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                plugins: {
                    legend: {
                        display: true
                    },
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                if (context.datasetIndex === 0) {
                                    return context.dataset.label + ': ' + formatNumber(context.parsed.y);
                                } else {
                                    return context.dataset.label + ': ' + formatCurrency(context.parsed.y);
                                }
                            }
                        }
                    }
                },
                scales: {
                    y: {
                        type: 'linear',
                        display: true,
                        position: 'left',
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: 'Customers'
                        }
                    },
                    y1: {
                        type: 'linear',
                        display: true,
                        position: 'right',
                        beginAtZero: true,
                        grid: {
                            drawOnChartArea: false
                        },
                        title: {
                            display: true,
                            text: 'Revenue (₹)'
                        },
                        ticks: {
                            callback: function(value) {
                                return '₹' + (value / 1000).toFixed(0) + 'K';
                            }
                        }
                    }
                }
            }
        });
    } catch (error) {
        console.error('Error loading customer segment chart:', error);
    }
}

// Load seasonal trends chart
async function loadSeasonalChart() {
    try {
        const response = await fetch('/api/seasonal-trends');
        const data = await response.json();
        
        const ctx = document.getElementById('seasonalChart').getContext('2d');
        charts.seasonal = new Chart(ctx, {
            type: 'line',
            data: {
                labels: data.months,
                datasets: [{
                    label: 'Average Revenue (₹)',
                    data: data.average_revenue,
                    borderColor: '#764ba2',
                    backgroundColor: 'rgba(118, 75, 162, 0.1)',
                    borderWidth: 3,
                    fill: true,
                    tension: 0.4,
                    pointRadius: 5,
                    pointHoverRadius: 7
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                plugins: {
                    legend: {
                        display: true
                    },
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                return 'Avg Revenue: ' + formatCurrency(context.parsed.y);
                            }
                        }
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            callback: function(value) {
                                return '₹' + (value / 1000).toFixed(0) + 'K';
                            }
                        }
                    }
                }
            }
        });
    } catch (error) {
        console.error('Error loading seasonal chart:', error);
    }
}

// Load top customers chart
async function loadTopCustomersChart() {
    try {
        const response = await fetch('/api/top-customers?limit=10');
        const data = await response.json();
        
        const ctx = document.getElementById('topCustomersChart').getContext('2d');
        charts.topCustomers = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: data.customers,
                datasets: [{
                    label: 'Total Spent (₹)',
                    data: data.total_spent,
                    backgroundColor: colorSchemes.primary,
                    borderRadius: 6
                }]
            },
            options: {
                indexAxis: 'y',
                responsive: true,
                maintainAspectRatio: true,
                plugins: {
                    legend: {
                        display: false
                    },
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                return 'Spent: ' + formatCurrency(context.parsed.x);
                            }
                        }
                    }
                },
                scales: {
                    x: {
                        beginAtZero: true,
                        ticks: {
                            callback: function(value) {
                                return '₹' + (value / 1000).toFixed(0) + 'K';
                            }
                        }
                    }
                }
            }
        });
    } catch (error) {
        console.error('Error loading top customers chart:', error);
    }
}

// Load medicine trends chart
async function loadMedicineTrendsChart() {
    try {
        const response = await fetch('/api/medicine-trends');
        const data = await response.json();
        
        const datasets = [];
        const medicines = Object.keys(data.medicines);
        
        medicines.forEach((med, index) => {
            datasets.push({
                label: med,
                data: data.medicines[med],
                borderColor: colorSchemes.primary[index % colorSchemes.primary.length],
                backgroundColor: 'transparent',
                borderWidth: 3,
                tension: 0.4,
                pointRadius: 3,
                pointHoverRadius: 5
            });
        });
        
        const ctx = document.getElementById('medicineTrendsChart').getContext('2d');
        charts.medicineTrends = new Chart(ctx, {
            type: 'line',
            data: {
                labels: data.months,
                datasets: datasets
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                plugins: {
                    legend: {
                        display: true,
                        position: 'top'
                    },
                    tooltip: {
                        mode: 'index',
                        intersect: false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: 'Quantity Sold'
                        }
                    },
                    x: {
                        title: {
                            display: true,
                            text: 'Month'
                        }
                    }
                }
            }
        });
    } catch (error) {
        console.error('Error loading medicine trends chart:', error);
    }
}

// Load revenue forecast chart
async function loadForecastChart() {
    try {
        const response = await fetch('/api/revenue-forecast');
        const data = await response.json();
        
        const ctx = document.getElementById('forecastChart').getContext('2d');
        charts.forecast = new Chart(ctx, {
            type: 'line',
            data: {
                labels: data.months,
                datasets: [
                    {
                        label: 'Actual Revenue (₹)',
                        data: data.actual_revenue,
                        borderColor: '#667eea',
                        backgroundColor: 'rgba(102, 126, 234, 0.1)',
                        borderWidth: 3,
                        fill: true,
                        tension: 0.4
                    },
                    {
                        label: '3-Month Moving Avg',
                        data: data.forecasted_revenue,
                        borderColor: '#f5576c',
                        backgroundColor: 'transparent',
                        borderWidth: 2,
                        borderDash: [5, 5],
                        tension: 0.4,
                        pointRadius: 0
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                plugins: {
                    legend: {
                        display: true
                    },
                    tooltip: {
                        mode: 'index',
                        intersect: false,
                        callbacks: {
                            label: function(context) {
                                return context.dataset.label + ': ' + formatCurrency(context.parsed.y);
                            }
                        }
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            callback: function(value) {
                                return '₹' + (value / 1000).toFixed(0) + 'K';
                            }
                        }
                    }
                }
            }
        });
    } catch (error) {
        console.error('Error loading forecast chart:', error);
    }
}

// Initialize dashboard
async function initDashboard() {
    console.log('🚀 Initializing dashboard...');
    
    // Load all components
    await loadOverview();
    await loadQuarterlyChart();
    await loadMonthlyChart();
    await loadTopMedicinesChart();
    await loadStockoutRisk();
    await loadCategoryChart();
    await loadCustomerSegmentChart();
    await loadSeasonalChart();
    await loadTopCustomersChart();
    await loadMedicineTrendsChart();
    await loadForecastChart();
    
    console.log('✅ Dashboard loaded successfully!');
}

// Load dashboard when page is ready
document.addEventListener('DOMContentLoaded', initDashboard);
