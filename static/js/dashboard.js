function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

const csrftoken = getCookie('csrftoken');
let expenseChart = null;

// Set current month and year in filters
const currentDate = new Date();
document.getElementById('monthFilter').value = currentDate.getMonth() + 1;
document.getElementById('yearFilter').value = currentDate.getFullYear();
document.getElementById('budgetMonth').value = currentDate.getMonth() + 1;
document.getElementById('budgetYear').value = currentDate.getFullYear();
document.getElementById('expenseDate').valueAsDate = currentDate;

// Load initial data
window.addEventListener('DOMContentLoaded', function() {
    loadExpenses();
    loadCategories();
    loadAnalytics();
});

function loadExpenses() {
    fetch('/api/expenses/')
        .then(response => response.json())
        .then(data => {
            displayExpenses(data.expenses);
        })
        .catch(error => console.error('Error:', error));
}

function displayExpenses(expenses) {
    const tbody = document.getElementById('expensesBody');
    tbody.innerHTML = '';
    
    expenses.forEach(expense => {
        const row = document.createElement('tr');
        const expenseId = expense._id || expense.id;
        row.innerHTML = `
            <td>${expense.date}</td>
            <td>${expense.description}</td>
            <td>${expense.category_name}</td>
            <td>₹${parseFloat(expense.amount).toFixed(2)}</td>
            <td>${expense.is_recurring ? '<span class="badge badge-recurring">Yes</span>' : 'No'}</td>
            <td>
                <button class="btn-delete" onclick="deleteExpense('${expenseId}')">Delete</button>
            </td>
        `;
        tbody.appendChild(row);
    });
}

function loadCategories() {
    fetch('/api/categories/')
        .then(response => response.json())
        .then(data => {
            const datalist = document.getElementById('categoriesList');
            datalist.innerHTML = '';
            data.categories.forEach(cat => {
                const option = document.createElement('option');
                option.value = cat.name;
                datalist.appendChild(option);
            });
        })
        .catch(error => console.error('Error:', error));
}

function loadAnalytics() {
    const month = document.getElementById('monthFilter').value;
    const year = document.getElementById('yearFilter').value;
    
    fetch(`/api/analytics/?month=${month}&year=${year}`)
        .then(response => response.json())
        .then(data => {
            document.getElementById('totalSpent').textContent = `₹${data.total_spent.toFixed(2)}`;
            document.getElementById('budget').textContent = `₹${data.budget.toFixed(2)}`;
            document.getElementById('remaining').textContent = `₹${data.remaining.toFixed(2)}`;
            
            updateChart(data.category_wise);
        })
        .catch(error => console.error('Error:', error));
}

function updateChart(categoryData) {
    const ctx = document.getElementById('expenseChart').getContext('2d');
    
    if (expenseChart) {
        expenseChart.destroy();
    }
    
    const labels = categoryData.map(item => item.category__name);
    const amounts = categoryData.map(item => item.total);
    
    expenseChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Spending by Category (₹)',
                data: amounts,
                backgroundColor: [
                    'rgba(102, 126, 234, 0.8)',
                    'rgba(118, 75, 162, 0.8)',
                    'rgba(72, 187, 120, 0.8)',
                    'rgba(237, 100, 166, 0.8)',
                    'rgba(255, 159, 64, 0.8)',
                    'rgba(255, 99, 132, 0.8)'
                ],
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                y: {
                    beginAtZero: true
                }
            }
        }
    });
}

function filterExpenses() {
    loadAnalytics();
}

// Modal Functions
function openAddExpenseModal() {
    document.getElementById('addExpenseModal').style.display = 'block';
}

function closeAddExpenseModal() {
    document.getElementById('addExpenseModal').style.display = 'none';
    document.getElementById('addExpenseForm').reset();
}

function openSetBudgetModal() {
    document.getElementById('setBudgetModal').style.display = 'block';
}

function closeSetBudgetModal() {
    document.getElementById('setBudgetModal').style.display = 'none';
    document.getElementById('setBudgetForm').reset();
}

// Close modals when clicking outside
window.onclick = function(event) {
    const addModal = document.getElementById('addExpenseModal');
    const budgetModal = document.getElementById('setBudgetModal');
    
    if (event.target === addModal) {
        closeAddExpenseModal();
    }
    if (event.target === budgetModal) {
        closeSetBudgetModal();
    }
}

// Add Expense Form
document.getElementById('addExpenseForm').addEventListener('submit', function(e) {
    e.preventDefault();
    
    const data = {
        amount: document.getElementById('expenseAmount').value,
        description: document.getElementById('expenseDescription').value,
        category: document.getElementById('expenseCategory').value,
        date: document.getElementById('expenseDate').value,
        is_recurring: document.getElementById('expenseRecurring').checked
    };
    
    fetch('/api/expenses/add/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrftoken
        },
        body: JSON.stringify(data)
    })
    .then(response => response.json())
    .then(result => {
        if (result.success) {
            closeAddExpenseModal();
            loadExpenses();
            loadCategories();
            loadAnalytics();
        }
    })
    .catch(error => console.error('Error:', error));
});

// Set Budget Form
document.getElementById('setBudgetForm').addEventListener('submit', function(e) {
    e.preventDefault();
    
    const data = {
        amount: document.getElementById('budgetAmount').value,
        month: document.getElementById('budgetMonth').value,
        year: document.getElementById('budgetYear').value
    };
    
    fetch('/api/budget/set/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrftoken
        },
        body: JSON.stringify(data)
    })
    .then(response => response.json())
    .then(result => {
        if (result.success) {
            closeSetBudgetModal();
            loadAnalytics();
        }
    })
    .catch(error => console.error('Error:', error));
});

// Delete Expense
function deleteExpense(expenseId) {
    if (!confirm('Are you sure you want to delete this expense?')) {
        return;
    }
    
    fetch(`/api/expenses/delete/${encodeURIComponent(expenseId)}/`, {
        method: 'DELETE',
        headers: {
            'X-CSRFToken': csrftoken
        }
    })
    .then(response => {
        if (!response.ok) {
            throw new Error('Delete failed');
        }
        return response.json();
    })
    .then(result => {
        if (result.success) {
            loadExpenses();
            loadAnalytics();
            alert('Expense deleted successfully!');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Failed to delete expense. Please try again.');
    });
}