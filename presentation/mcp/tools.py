from fastmcp import FastMCP
from business.student_service import StudentService
from models.dto.student_dto import StudentCreate
from data.repository_factory import get_repository
from presentation.mcp.gemini_client import interpret_student_query
from presentation.mcp.dashboard_renderer import render_student_dashboard

mcp = FastMCP("students")

# Obtener la implementación de repositorio según la configuración (.env)
repo = get_repository()

service = StudentService(repo=repo)


@mcp.tool()
async def add_student(
    name: str,
    email: str,
    age: int,
    career: str,
    semester: int
):
    """
    Registers a new student in the academic system.

    Parameters:
        name (str): Full name of the student.
        email (str): Student's personal or institutional email address.
        age (int): Student's age.
        career (str): Academic program or career name.
        semester (int): Current semester the student is enrolled in.

    Returns:
        dict | object:
            - Registered student information if successful.
            - A dictionary containing the error message and exception type if an error occurs.

    Usage:
        Use this tool to create and store a new student through the service layer.
    """
    try:
        student = StudentCreate(
            name=name,
            email=email,
            age=age,
            career=career,
            semester=semester,
        )
        return service.add_student(student)
    except Exception as e:
        return {"error": str(e), "type": type(e).__name__}


@mcp.tool()
async def list_students():
    """
    Retrieve all registered students.

    Returns:
        List containing all students stored in the system.
    """
    return service.list_students()


@mcp.tool()
async def get_stats():
    """
    Retrieve statistics about the student database.

    Includes:
        - Total number of students
        - Average student age

    Returns:
        Dictionary containing database statistics.
    """
    return service.get_stats()

@mcp.tool()
async def get_version():
    """
    Retrieve the current version of the academic system service.

    Returns:
        str: Current application version.
    """
    return "1.0.1"


@mcp.tool()
async def dynamic_student_query(nl_query: str):
    """Interpreta una consulta en lenguaje natural y devuelve estudiantes filtrados."""
    filters = interpret_student_query(nl_query)
    if not filters:
        return {
            "error": "No se pudo interpretar la consulta. Por favor usa un texto como 'estudiantes de ingeniería mayores de 20 años'."
        }
    return service.search_students(filters)


@mcp.tool()
async def generate_student_dashboard():
    """
    Genera un dashboard visual de estudiantes usando el backend.

    IMPORTANTE:
    - Esta es la ÚNICA forma válida de generar gráficos o dashboards de estudiantes.
    - El modelo NO debe generar gráficos, tablas HTML ni visualizaciones por sí mismo.
    - El modelo NO debe simular dashboards en texto.
    - El modelo DEBE usar esta herramienta cuando el usuario solicite visualización.

    Cuándo usar esta herramienta:
    - "muéstrame un dashboard"
    - "quiero ver estadísticas"
    - "genera gráficas de estudiantes"
    - "visualiza los datos de estudiantes"

    Comportamiento requerido:
    - Llamar directamente a esta tool sin intentar generar HTML manualmente
    - No describir el dashboard, sino obtenerlo desde aquí

    Entrada:
    - No requiere parámetros

    Salida:
    - HTML completo generado por el backend (incluye CSS, JS y gráficos reales)
    - Listo para renderizar en navegador

    Prohibido:
    - Generar código HTML manualmente
    - Generar gráficos con texto o ASCII
    - Inventar datos o visualizaciones

    Esta herramienta evita el uso innecesario de tokens y garantiza datos reales.
    """
    try:
        students = service.list_students()
        student_dicts = [s.dict() for s in students]
        return render_student_dashboard(student_dicts)
    except Exception as e:
        return f"Error generating dashboard: {str(e)}"