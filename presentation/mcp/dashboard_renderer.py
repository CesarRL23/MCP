import json
from typing import List, Dict, Any

def render_student_dashboard(students: List[Dict[str, Any]]) -> str:
    # Prepare data for charts
    careers = {}
    semesters = {}
    ages = {"18-20": 0, "21-23": 0, "24-26": 0, "27+": 0}
    
    for s in students:
        career = s.get("career", "Unknown")
        careers[career] = careers.get(career, 0) + 1
        
        semester = f"Semestre {s.get('semester', 'Unknown')}"
        semesters[semester] = semesters.get(semester, 0) + 1
        
        age = s.get("age", 0)
        if age <= 20: ages["18-20"] += 1
        elif age <= 23: ages["21-23"] += 1
        elif age <= 26: ages["24-26"] += 1
        else: ages["27+"] += 1

    career_labels = list(careers.keys())
    career_data = list(careers.values())
    
    semester_labels = list(semesters.keys())
    semester_data = list(semesters.values())
    
    age_labels = list(ages.keys())
    age_data = list(ages.values())

    html_template = f"""
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Dashboard de Estudiantes</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&family=Outfit:wght@400;700&display=swap" rel="stylesheet">
    <style>
        :root {{
            --bg-color: #0f172a;
            --card-bg: #1e293b;
            --accent-color: #38bdf8;
            --text-primary: #f8fafc;
            --text-secondary: #94a3b8;
            --grid-color: rgba(255, 255, 255, 0.05);
        }}

        body {{
            font-family: 'Inter', sans-serif;
            background-color: var(--bg-color);
            color: var(--text-primary);
            margin: 0;
            padding: 2rem;
            display: flex;
            flex-direction: column;
            align-items: center;
        }}

        header {{
            text-align: center;
            margin-bottom: 3rem;
            width: 100%;
            max-width: 1200px;
        }}

        h1 {{
            font-family: 'Outfit', sans-serif;
            font-size: 2.5rem;
            margin-bottom: 0.5rem;
            background: linear-gradient(to right, #38bdf8, #818cf8);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}

        .subtitle {{
            color: var(--text-secondary);
            font-size: 1.1rem;
        }}

        .dashboard-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
            gap: 2rem;
            width: 100%;
            max-width: 1200px;
        }}

        .card {{
            background-color: var(--card-bg);
            border-radius: 1.5rem;
            padding: 2rem;
            box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.3);
            border: 1px solid var(--grid-color);
            transition: transform 0.3s ease, box-shadow 0.3s ease;
            position: relative;
            overflow: hidden;
        }}

        .card:hover {{
            transform: translateY(-5px);
            box-shadow: 0 20px 35px -10px rgba(0, 0, 0, 0.4);
            border-color: rgba(56, 189, 248, 0.3);
        }}

        .card h2 {{
            font-size: 1.25rem;
            margin-top: 0;
            margin-bottom: 1.5rem;
            color: var(--text-secondary);
            font-weight: 600;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}

        .chart-container {{
            position: relative;
            height: 300px;
            width: 100%;
        }}

        .stats-summary {{
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 1rem;
            width: 100%;
            max-width: 1200px;
            margin-bottom: 2rem;
        }}

        .stat-item {{
            background-color: var(--card-bg);
            padding: 1.5rem;
            border-radius: 1rem;
            text-align: center;
            border: 1px solid var(--grid-color);
        }}

        .stat-value {{
            font-size: 2rem;
            font-weight: 700;
            color: var(--accent-color);
            display: block;
        }}

        .stat-label {{
            font-size: 0.875rem;
            color: var(--text-secondary);
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }}

        @keyframes fadeIn {{
            from {{ opacity: 0; transform: translateY(20px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}

        .card {{
            animation: fadeIn 0.6s ease forwards;
        }}

        .card:nth-child(1) {{ animation-delay: 0.1s; }}
        .card:nth-child(2) {{ animation-delay: 0.2s; }}
        .card:nth-child(3) {{ animation-delay: 0.3s; }}

    </style>
</head>
<body>
    <header>
        <h1>Estadísticas del Sistema Académico</h1>
        <p class="subtitle">Panel de control dinámico generado por MCP</p>
    </header>

    <div class="stats-summary">
        <div class="stat-item">
            <span class="stat-value">{len(students)}</span>
            <span class="stat-label">Total Estudiantes</span>
        </div>
        <div class="stat-item">
            <span class="stat-value">{round(sum(s.get('age', 0) for s in students)/len(students) if students else 0, 1)}</span>
            <span class="stat-label">Edad Promedio</span>
        </div>
        <div class="stat-item">
            <span class="stat-value">{len(careers)}</span>
            <span class="stat-label">Carreras</span>
        </div>
    </div>

    <div class="dashboard-grid">
        <div class="card">
            <h2>Distribución por Carrera</h2>
            <div class="chart-container">
                <canvas id="careerChart"></canvas>
            </div>
        </div>

        <div class="card">
            <h2>Estudiantes por Semestre</h2>
            <div class="chart-container">
                <canvas id="semesterChart"></canvas>
            </div>
        </div>

        <div class="card">
            <h2>Rango de Edades</h2>
            <div class="chart-container">
                <canvas id="ageChart"></canvas>
            </div>
        </div>
    </div>

    <script>
        const ctxCareer = document.getElementById('careerChart').getContext('2d');
        new Chart(ctxCareer, {{
            type: 'bar',
            data: {{
                labels: {json.dumps(career_labels)},
                datasets: [{{
                    label: 'Estudiantes',
                    data: {json.dumps(career_data)},
                    backgroundColor: 'rgba(56, 189, 248, 0.6)',
                    borderColor: '#38bdf8',
                    borderWidth: 2,
                    borderRadius: 8,
                    hoverBackgroundColor: 'rgba(56, 189, 248, 0.8)'
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{
                    legend: {{ display: false }}
                }},
                scales: {{
                    y: {{
                        beginAtZero: true,
                        grid: {{ color: 'rgba(255, 255, 255, 0.1)' }},
                        ticks: {{ color: '#94a3b8' }}
                    }},
                    x: {{
                        grid: {{ display: false }},
                        ticks: {{ color: '#94a3b8' }}
                    }}
                }}
            }}
        }});

        const ctxSemester = document.getElementById('semesterChart').getContext('2d');
        new Chart(ctxSemester, {{
            type: 'line',
            data: {{
                labels: {json.dumps(semester_labels)},
                datasets: [{{
                    label: 'Estudiantes',
                    data: {json.dumps(semester_data)},
                    borderColor: '#818cf8',
                    backgroundColor: 'rgba(129, 140, 248, 0.2)',
                    borderWidth: 3,
                    fill: true,
                    tension: 0.4,
                    pointBackgroundColor: '#818cf8',
                    pointRadius: 5
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{
                    legend: {{ display: false }}
                }},
                scales: {{
                    y: {{
                        beginAtZero: true,
                        grid: {{ color: 'rgba(255, 255, 255, 0.1)' }},
                        ticks: {{ color: '#94a3b8' }}
                    }},
                    x: {{
                        grid: {{ display: false }},
                        ticks: {{ color: '#94a3b8' }}
                    }}
                }}
            }}
        }});

        const ctxAge = document.getElementById('ageChart').getContext('2d');
        new Chart(ctxAge, {{
            type: 'doughnut',
            data: {{
                labels: {json.dumps(age_labels)},
                datasets: [{{
                    data: {json.dumps(age_data)},
                    backgroundColor: [
                        '#38bdf8',
                        '#818cf8',
                        '#f472b6',
                        '#fbbf24'
                    ],
                    borderWidth: 0,
                    hoverOffset: 15
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{
                    legend: {{
                        position: 'bottom',
                        labels: {{ color: '#94a3b8', padding: 20 }}
                    }}
                }},
                cutout: '70%'
            }}
        }});
    </script>
</body>
</html>
    """
    return html_template
