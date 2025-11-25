import streamlit as st
import json
import os

# Configuración de la página
st.set_page_config(
    page_title="Mi To-Do List",
    page_icon="✅",
    layout="wide"
)

# Título de la aplicación
st.title("📝 Mi Lista de Tareas")

# Archivo para guardar las tareas
TASKS_FILE = "tasks.json"

def load_tasks():
    """Carga las tareas desde el archivo JSON"""
    if os.path.exists(TASKS_FILE):
        with open(TASKS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def save_tasks(tasks):
    """Guarda las tareas en el archivo JSON"""
    with open(TASKS_FILE, 'w', encoding='utf-8') as f:
        json.dump(tasks, f, ensure_ascii=False, indent=2)

def add_task(tasks, task_text):
    """Añade una nueva tarea"""
    if task_text:
        new_task = {
            "id": len(tasks) + 1,
            "text": task_text,
            "completed": False
        }
        tasks.append(new_task)
        save_tasks(tasks)
        st.experimental_rerun()

def toggle_task(tasks, task_id):
    """Cambia el estado de una tarea (completada/no completada)"""
    for task in tasks:
        if task["id"] == task_id:
            task["completed"] = not task["completed"]
            break
    save_tasks(tasks)

def delete_task(tasks, task_id):
    """Elimina una tarea"""
    tasks[:] = [task for task in tasks if task["id"] != task_id]
    save_tasks(tasks)

def main():
    # Cargar tareas existentes
    tasks = load_tasks()

    # Formulario para añadir tareas
    with st.form("add_task_form"):
        new_task = st.text_input("Nueva tarea", placeholder="Escribe una tarea...")
        add_button = st.form_submit_button("➕ Añadir tarea")
        if add_button:
            add_task(tasks, new_task)

    # Mostrar contador de tareas
    total_tasks = len(tasks)
    completed_tasks = sum(1 for task in tasks if task["completed"])
    st.write(f"📊 {completed_tasks} de {total_tasks} tareas completadas")

    # Mostrar tareas
    if tasks:
        for task in tasks:
            col1, col2, col3 = st.columns([1, 10, 1])
            
            with col1:
                status = "✅" if task["completed"] else "⬜"
                if st.button(status, key=f"status_{task['id']}"):
                    toggle_task(tasks, task["id"])
            
            with col2:
                text_style = "text-decoration: line-through;" if task["completed"] else ""
                st.markdown(f"<p style='{text_style}'>{task['text']}</p>", 
                           unsafe_allow_html=True)
            
            with col3:
                if st.button("🗑️", key=f"delete_{task['id']}"):
                    delete_task(tasks, task["id"])
    else:
        st.info("🎉 ¡No hay tareas! Añade una tarea para comenzar.")

if __name__ == "__main__":
    main()