import streamlit as st
import json
import os
from datetime import datetime
import pandas as pd
import plotly.express as px

# Configuración de la página
st.set_page_config(
    page_title="Gestor de Proyectos",
    page_icon="📊",
    layout="wide"
)

# Título de la aplicación
st.title("📊 Gestor de Proyectos")

# Archivo para guardar los datos
DATA_FILE = "projects.json"

def migrate_legacy_data(data):
    """Migra datos de tasks.json al formato de proyectos si existe"""
    legacy_file = "tasks.json"
    if os.path.exists(legacy_file):
        try:
            with open(legacy_file, 'r', encoding='utf-8') as f:
                legacy_tasks = json.load(f)
            
            if legacy_tasks:
                # Buscar o crear proyecto General
                projects = data.get("projects", [])
                general_project = next((p for p in projects if p["name"] == "General"), None)
                
                if not general_project:
                    general_project = {
                        "id": len(projects) + 1,
                        "name": "General",
                        "tasks": [],
                        "created_at": datetime.now().isoformat()
                    }
                    projects.append(general_project)
                
                # Convertir y añadir tareas
                for task in legacy_tasks:
                    new_task = {
                        "id": len(general_project["tasks"]) + 1,
                        "text": task.get("text", ""),
                        "completed": task.get("completed", False),
                        "due_date": None,
                        "priority": "Media",
                        "created_at": datetime.now().isoformat()
                    }
                    general_project["tasks"].append(new_task)
                
                data["projects"] = projects
                save_data(data)
                
                # Renombrar archivo legacy para evitar duplicados
                os.rename(legacy_file, f"{legacy_file}.bak")
                return True
        except Exception as e:
            st.error(f"Error migrando datos antiguos: {e}")
    return False

def load_data():
    """Carga los datos desde el archivo JSON"""
    data = {"projects": []}
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError:
                pass
    
    # Intentar migración
    if migrate_legacy_data(data):
        st.success("✅ Se han importado tareas antiguas al proyecto 'General'")
        
    return data

def save_data(data):
    """Guarda los datos en el archivo JSON"""
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def add_project(projects, project_name):
    """Añade un nuevo proyecto"""
    if project_name:
        new_project = {
            "id": len(projects) + 1,
            "name": project_name,
            "tasks": [],
            "created_at": datetime.now().isoformat()
        }
        projects.append(new_project)
        save_data({"projects": projects})
        st.experimental_rerun()

def add_task(projects, project_id, task_text, due_date, priority):
    """Añade una nueva tarea a un proyecto"""
    for project in projects:
        if project["id"] == project_id:
            new_task = {
                "id": len(project["tasks"]) + 1,
                "text": task_text,
                "completed": False,
                "due_date": due_date.isoformat() if due_date else None,
                "priority": priority,
                "created_at": datetime.now().isoformat()
            }
            project["tasks"].append(new_task)
            break
    save_data({"projects": projects})
    st.experimental_rerun()

def toggle_task(projects, project_id, task_id):
    """Cambia el estado de una tarea (completada/no completada)"""
    for project in projects:
        if project["id"] == project_id:
            for task in project["tasks"]:
                if task["id"] == task_id:
                    task["completed"] = not task["completed"]
                    break
            break
    save_data({"projects": projects})

def delete_task(projects, project_id, task_id):
    """Elimina una tarea de un proyecto"""
    for project in projects:
        if project["id"] == project_id:
            project["tasks"] = [t for t in project["tasks"] if t["id"] != task_id]
            break
    save_data({"projects": projects})

def main():
    # Cargar datos existentes
    data = load_data()
    projects = data.get("projects", [])

    # Sidebar para agregar proyectos
    with st.sidebar:
        st.header("📂 Proyectos")
        with st.form("add_project_form"):
            new_project = st.text_input("Nuevo proyecto", placeholder="Nombre del proyecto")
            if st.form_submit_button("➕ Crear proyecto"):
                add_project(projects, new_project)

        # Mostrar lista de proyectos
        st.write("---")
        st.subheader("Mis Proyectos")
        for project in projects:
            completed = sum(1 for t in project["tasks"] if t["completed"])
            total = len(project["tasks"])
            progress = (completed / total) * 100 if total > 0 else 0
            st.progress(int(progress))
            st.caption(f"{project['name']} - {completed}/{total} tareas")

    # Contenido principal
    if projects:
        # Selector de proyecto
        project_names = [p["name"] for p in projects]
        selected_project_name = st.selectbox("Selecciona un proyecto", project_names)
        selected_project = next(p for p in projects if p["name"] == selected_project_name)

        # Estadísticas del proyecto
        col1, col2, col3 = st.columns(3)
        total_tasks = len(selected_project["tasks"])
        completed_tasks = sum(1 for t in selected_project["tasks"] if t["completed"])
        progress = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
        
        with col1:
            st.metric("Tareas Totales", total_tasks)
        with col2:
            st.metric("Tareas Completadas", completed_tasks)
        with col3:
            st.metric("Progreso", f"{progress:.1f}%")

        # Gráfico de progreso
        if total_tasks > 0:
            df = pd.DataFrame({
                'Estado': ['Completadas', 'Pendientes'],
                'Cantidad': [completed_tasks, total_tasks - completed_tasks]
            })
            fig = px.pie(df, values='Cantidad', names='Estado', 
                        title=f"Progreso de {selected_project_name}",
                        color='Estado',
                        color_discrete_map={'Completadas':'#2ecc71', 'Pendientes':'#e74c3c'})
            st.plotly_chart(fig, use_container_width=True)

        # Formulario para añadir tareas
        with st.expander("➕ Añadir Tarea", expanded=False):
            with st.form("add_task_form"):
                task_text = st.text_input("Descripción de la tarea", key="task_text")
                col1, col2 = st.columns(2)
                with col1:
                    due_date = st.date_input("Fecha límite", key="due_date")
                with col2:
                    priority = st.selectbox("Prioridad", ["Alta", "Media", "Baja"], key="priority")
                
                if st.form_submit_button("Añadir Tarea"):
                    add_task(projects, selected_project["id"], task_text, due_date, priority)

        # Lista de tareas
        st.subheader("📋 Tareas")
        if selected_project["tasks"]:
            for task in selected_project["tasks"]:
                task_col1, task_col2, task_col3 = st.columns([1, 8, 1])
                
                with task_col1:
                    status = "✅" if task["completed"] else "⬜"
                    if st.button(status, key=f"status_{selected_project['id']}_{task['id']}"):
                        toggle_task(projects, selected_project["id"], task["id"])
                
                with task_col2:
                    due_date = f" - 📅 {datetime.fromisoformat(task['due_date']).strftime('%d/%m/%Y')}" if task["due_date"] else ""
                    priority_emoji = "🔴" if task["priority"] == "Alta" else "🟡" if task["priority"] == "Media" else "🟢"
                    text_style = "text-decoration: line-through; color: #95a5a6;" if task["completed"] else ""
                    st.markdown(
                        f"<p style='{text_style}'>"
                        f"{task['text']} {due_date} {priority_emoji}"
                        "</p>", 
                        unsafe_allow_html=True
                    )
                
                with task_col3:
                    if st.button("🗑️", key=f"delete_{selected_project['id']}_{task['id']}"):
                        delete_task(projects, selected_project["id"], task["id"])
        else:
            st.info("No hay tareas en este proyecto. ¡Añade una para comenzar!")
    else:
        st.info("No hay proyectos creados. ¡Crea un proyecto para comenzar!")

if __name__ == "__main__":
    main()