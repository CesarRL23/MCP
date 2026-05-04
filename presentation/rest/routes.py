from fastapi import APIRouter
from fastapi.responses import HTMLResponse
from typing import List, Dict, Any
from business.student_service import StudentService
from models.dto.student_dto import Student, StudentCreate, StudentUpdate
from data.repository_factory import get_repository
import json

router = APIRouter()
# Crear servicio con repositorio elegido por la fábrica (env REPO_TYPE)
service = StudentService(repo=get_repository())


@router.post("/students", response_model=Student)
def create_student(data: StudentCreate):
    return service.add_student(data)


@router.get("/students", response_model=List[Student])
def list_students():
    return service.list_students()


@router.get("/students/stats")
def stats():
    return service.get_stats()


@router.post("/students/query")
def query_students(filters: Dict[str, Any]):
    """Consulta estudiantes con filtros dinámicos en JSON."""
    return service.search_students(filters)


@router.get("/dashboard", response_class=HTMLResponse)
def dashboard():
    students = service.list_students()
    career_counts: dict[str, int] = {}
    semester_counts: dict[str, int] = {}

    for student in students:
        career = student.career or "Sin carrera"
        career_counts[career] = career_counts.get(career, 0) + 1
        semester = str(student.semester or 0)
        semester_counts[semester] = semester_counts.get(semester, 0) + 1

    career_labels = list(career_counts.keys())
    career_values = list(career_counts.values())
    semester_labels = list(semester_counts.keys())
    semester_values = list(semester_counts.values())

    career_labels_json = json.dumps(career_labels)
    career_values_json = json.dumps(career_values)
    semester_labels_json = json.dumps(semester_labels)
    semester_values_json = json.dumps(semester_values)

    html = """
    <!DOCTYPE html>
    <html lang="es">
    <head>
      <meta charset="UTF-8" />
      <meta name="viewport" content="width=device-width, initial-scale=1.0" />
      <title>Dashboard de Estudiantes</title>
      <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
      <style>
        body {{ font-family: Arial, sans-serif; margin: 24px; }}
        h1 {{ margin-bottom: 16px; }}
        .chart-container {{ width: min(900px, 100%%); margin-bottom: 32px; }}
      </style>
    </head>
    <body>
      <h1>Dashboard de Estudiantes</h1>

      <div class="chart-container">
        <h2>Estudiantes por carrera</h2>
        <canvas id="careerChart"></canvas>
      </div>

      <div class="chart-container">
        <h2>Estudiantes por semestre</h2>
        <canvas id="semesterChart"></canvas>
      </div>

      <script>
        const careerLabels = %s;
        const careerValues = %s;
        const semesterLabels = %s;
        const semesterValues = %s;

        new Chart(document.getElementById('careerChart'), {
          type: 'bar',
          data: {
            labels: careerLabels,
            datasets: [{
              label: 'Estudiantes',
              data: careerValues,
              backgroundColor: 'rgba(54, 162, 235, 0.7)',
              borderColor: 'rgba(54, 162, 235, 1)',
              borderWidth: 1,
            }],
          },
          options: {
            responsive: true,
            scales: {
              y: { beginAtZero: true },
            },
          },
        });

        new Chart(document.getElementById('semesterChart'), {
          type: 'pie',
          data: {
            labels: semesterLabels,
            datasets: [{
              label: 'Estudiantes',
              data: semesterValues,
              backgroundColor: [
                'rgba(255, 99, 132, 0.6)',
                'rgba(54, 162, 235, 0.6)',
                'rgba(255, 206, 86, 0.6)',
                'rgba(75, 192, 192, 0.6)',
                'rgba(153, 102, 255, 0.6)',
                'rgba(255, 159, 64, 0.6)'
              ],
            }],
          },
          options: {
            responsive: true,
          },
        });
      </script>
    </body>
    </html>
    """ % (
        career_labels_json,
        career_values_json,
        semester_labels_json,
        semester_values_json,
    )

    return html


@router.get("/students/{student_id}", response_model=Student)
def get_student(student_id: int):
    student = service.get_student(student_id)
    if not student:
        return {"error": "Estudiante no encontrado"}
    return student


@router.put("/students/{student_id}", response_model=Student)
def update_student(student_id: int, data: StudentUpdate):
    return service.update_student(student_id, data)


@router.delete("/students/{student_id}")
def delete_student(student_id: int):
    return service.delete_student(student_id)
