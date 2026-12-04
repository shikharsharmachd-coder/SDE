"""Local SQLite student academic record manager."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

import streamlit as st


APP_DIR = Path(__file__).resolve().parent
DATABASE_PATH = APP_DIR / "students.db"
SCHEMA_PATH = APP_DIR / "schema.sql"
NAVIGATION = [
    "Dashboard",
    "Add Student",
    "View / Search Records",
    "Update Student",
    "Delete Student",
]

st.set_page_config(
    page_title="Student Academic Record System",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)


st.markdown(
    """
    <style>
      [data-testid="stAppViewContainer"] {
        background: radial-gradient(ellipse at 55% 0%, #242226 0%, #171615 48%, #141313 100%);
        color: #f5f5f5;
      }
      [data-testid="stSidebar"] {
        background: #211f1e;
        border-right: 1px solid #343130;
      }
      [data-testid="stSidebar"] [role="radiogroup"] label {
        padding: 0.14rem 0;
      }
      [data-testid="stMetric"] {
        background: #201f1e;
        border: 1px solid #343230;
        border-radius: 14px;
        padding: 18px 20px;
        min-height: 112px;
      }
      [data-testid="stMetricLabel"] { color: #f2f0ee; }
      [data-testid="stMetricValue"] { font-size: 2rem; }
      [data-testid="stAlert"] { border-radius: 12px; }
      .block-container { padding-top: 4.3rem; padding-bottom: 3rem; }
    </style>
    """,
    unsafe_allow_html=True,
)


# -----------------------------------------------------------------------------
# Local SQLite database
# -----------------------------------------------------------------------------
@contextmanager
def db_connection() -> Iterator[sqlite3.Connection]:
    connection = sqlite3.connect(DATABASE_PATH, timeout=10)
    connection.row_factory = sqlite3.Row
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_database() -> None:
    with db_connection() as connection:
        connection.executescript(SCHEMA_PATH.read_text(encoding="utf-8-sig"))


def fetch_students() -> list[dict[str, Any]]:
    with db_connection() as connection:
        rows = connection.execute(
            "SELECT * FROM students ORDER BY created_at DESC, id DESC"
        ).fetchall()
    return [dict(row) for row in rows]


def fetch_student(student_id: int) -> dict[str, Any] | None:
    with db_connection() as connection:
        row = connection.execute(
            "SELECT * FROM students WHERE id = ?", (student_id,)
        ).fetchone()
    return dict(row) if row else None


def create_student(values: dict[str, Any]) -> None:
    with db_connection() as connection:
        connection.execute(
            """INSERT INTO students
               (roll_number, full_name, department, semester, cgpa, attendance, email)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                values["roll_number"],
                values["full_name"],
                values["department"],
                values["semester"],
                values["cgpa"],
                values["attendance"],
                values["email"],
            ),
        )


def update_student(student_id: int, values: dict[str, Any]) -> None:
    with db_connection() as connection:
        connection.execute(
            """UPDATE students
               SET roll_number = ?, full_name = ?, department = ?, semester = ?,
                   cgpa = ?, attendance = ?, email = ?, updated_at = CURRENT_TIMESTAMP
               WHERE id = ?""",
            (
                values["roll_number"],
                values["full_name"],
                values["department"],
                values["semester"],
                values["cgpa"],
                values["attendance"],
                values["email"],
                student_id,
            ),
        )


def delete_student(student_id: int) -> None:
    with db_connection() as connection:
        connection.execute("DELETE FROM students WHERE id = ?", (student_id,))


def dashboard_stats(students: list[dict[str, Any]]) -> tuple[int, float, float, int]:
    if not students:
        return 0, 0.0, 0.0, 0
    count = len(students)
    average_cgpa = sum(float(row["cgpa"]) for row in students) / count
    average_attendance = sum(float(row["attendance"]) for row in students) / count
    departments = len({row["department"].strip().casefold() for row in students if row["department"].strip()})
    return count, average_cgpa, average_attendance, departments


def record_label(student: dict[str, Any]) -> str:
    return f"{student['roll_number']} · {student['full_name']}"


def dataframe_rows(students: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        {
            "Roll Number": student["roll_number"],
            "Student Name": student["full_name"],
            "Department": student["department"],
            "Semester": student["semester"],
            "CGPA": f"{float(student['cgpa']):.2f}",
            "Attendance": f"{float(student['attendance']):.1f}%",
            "Email": student["email"] or "—",
        }
        for student in students
    ]


def render_student_fields(
    initial: dict[str, Any] | None = None,
    key_prefix: str = "student",
) -> dict[str, Any]:
    initial = initial or {}
    left, right = st.columns(2)
    with left:
        full_name = st.text_input(
            "Student name*", value=initial.get("full_name", ""), key=f"{key_prefix}_name"
        )
        roll_number = st.text_input(
            "Roll number*", value=initial.get("roll_number", ""), key=f"{key_prefix}_roll"
        )
        department = st.text_input(
            "Department*", value=initial.get("department", ""), key=f"{key_prefix}_department"
        )
        email = st.text_input(
            "Email (optional)", value=initial.get("email") or "", key=f"{key_prefix}_email"
        )
    with right:
        semester = st.number_input(
            "Semester",
            min_value=1,
            max_value=12,
            value=int(initial.get("semester", 1)),
            step=1,
            key=f"{key_prefix}_semester",
        )
        cgpa = st.number_input(
            "CGPA",
            min_value=0.0,
            max_value=10.0,
            value=float(initial.get("cgpa", 0.0)),
            step=0.01,
            format="%.2f",
            key=f"{key_prefix}_cgpa",
        )
        attendance = st.number_input(
            "Attendance (%)",
            min_value=0.0,
            max_value=100.0,
            value=float(initial.get("attendance", 0.0)),
            step=0.5,
            format="%.1f",
            key=f"{key_prefix}_attendance",
        )
    return {
        "full_name": full_name.strip(),
        "roll_number": roll_number.strip().upper(),
        "department": department.strip(),
        "semester": int(semester),
        "cgpa": float(cgpa),
        "attendance": float(attendance),
        "email": email.strip().lower(),
    }


# -----------------------------------------------------------------------------
# Pages
# -----------------------------------------------------------------------------
def dashboard_page(students: list[dict[str, Any]]) -> None:
    st.title("🎓 Student Academic Record System")
    st.caption("Manage student profiles, academic performance and records in one place.")

    total, average_cgpa, average_attendance, departments = dashboard_stats(students)
    metric_columns = st.columns(4)
    metric_columns[0].metric("Total Students", total)
    metric_columns[1].metric("Average CGPA", f"{average_cgpa:.2f}")
    metric_columns[2].metric("Average Attendance", f"{average_attendance:.1f}%")
    metric_columns[3].metric("Departments", departments)

    st.subheader("Recent Student Records")
    if not students:
        st.info("No student records yet. Open Add Student to create the first record.")
        return
    st.dataframe(dataframe_rows(students[:5]), use_container_width=True, hide_index=True)


def add_student_page() -> None:
    st.title("Add Student")
    st.caption("Create a student profile and add their academic details.")
    with st.form("add_student_form", clear_on_submit=True):
        values = render_student_fields(key_prefix="new")
        submitted = st.form_submit_button("Add Student", type="primary", use_container_width=True)

    if submitted:
        if not values["full_name"] or not values["roll_number"] or not values["department"]:
            st.warning("Student name, roll number, and department are required.")
            return
        try:
            create_student(values)
            st.success(f"Added {values['full_name']} to the records.")
            st.rerun()
        except sqlite3.IntegrityError:
            st.error("That roll number already exists. Use a unique roll number.")
        except sqlite3.Error as exc:
            st.error(f"Could not save the student: {exc}")


def view_records_page(students: list[dict[str, Any]]) -> None:
    st.title("View / Search Records")
    st.caption("Search by student name, roll number, or department.")
    search_column, department_column = st.columns([2, 1])
    query = search_column.text_input("Search records", placeholder="Name, roll number, department…")
    departments = sorted({student["department"] for student in students if student["department"]})
    selected_department = department_column.selectbox(
        "Department", ["All departments", *departments]
    )

    filtered = students
    if query.strip():
        needle = query.strip().casefold()
        filtered = [
            student
            for student in filtered
            if needle in student["full_name"].casefold()
            or needle in student["roll_number"].casefold()
            or needle in student["department"].casefold()
            or needle in (student["email"] or "").casefold()
        ]
    if selected_department != "All departments":
        filtered = [student for student in filtered if student["department"] == selected_department]

    st.caption(f"{len(filtered)} record{'s' if len(filtered) != 1 else ''}")
    if filtered:
        st.dataframe(dataframe_rows(filtered), use_container_width=True, hide_index=True)
    else:
        st.info("No matching student records found.")


def update_student_page(students: list[dict[str, Any]]) -> None:
    st.title("Update Student")
    if not students:
        st.info("No student records to update yet. Add a student first.")
        return
    selected_id = st.selectbox(
        "Select a student",
        options=[int(student["id"]) for student in students],
        format_func=lambda value: record_label(next(student for student in students if int(student["id"]) == value)),
    )
    selected = next(student for student in students if int(student["id"]) == selected_id)
    with st.form(f"update_student_form_{selected_id}"):
        values = render_student_fields(selected, key_prefix=f"edit_{selected_id}")
        submitted = st.form_submit_button("Save Changes", type="primary", use_container_width=True)
    if submitted:
        if not values["full_name"] or not values["roll_number"] or not values["department"]:
            st.warning("Student name, roll number, and department are required.")
            return
        try:
            update_student(selected_id, values)
            st.success("Student record updated.")
            st.rerun()
        except sqlite3.IntegrityError:
            st.error("That roll number belongs to another student. Use a unique roll number.")
        except sqlite3.Error as exc:
            st.error(f"Could not update the student: {exc}")


def delete_student_page(students: list[dict[str, Any]]) -> None:
    st.title("Delete Student")
    if not students:
        st.info("No student records to delete.")
        return
    selected_id = st.selectbox(
        "Select a student",
        options=[int(student["id"]) for student in students],
        format_func=lambda value: record_label(next(student for student in students if int(student["id"]) == value)),
    )
    selected = next(student for student in students if int(student["id"]) == selected_id)
    st.warning(f"This will permanently delete {selected['full_name']} ({selected['roll_number']}).")
    confirmed = st.checkbox("I understand this student record will be permanently deleted.", key=f"confirm_delete_{selected_id}")
    if st.button("Delete Student", type="primary", disabled=not confirmed):
        try:
            delete_student(selected_id)
            st.success("Student record deleted.")
            st.rerun()
        except sqlite3.Error as exc:
            st.error(f"Could not delete the student: {exc}")


def main() -> None:
    try:
        initialize_database()
        students = fetch_students()
    except (OSError, sqlite3.Error) as exc:
        st.error(f"Could not open the local database at {DATABASE_PATH}: {exc}")
        st.stop()

    with st.sidebar:
        st.radio("Navigation", NAVIGATION, key="navigation")
        st.divider()
        st.caption("Data is stored locally in `students.db`.")

    page = st.session_state["navigation"]
    if page == "Dashboard":
        dashboard_page(students)
    elif page == "Add Student":
        add_student_page()
    elif page == "View / Search Records":
        view_records_page(students)
    elif page == "Update Student":
        update_student_page(students)
    else:
        delete_student_page(students)


if __name__ == "__main__":
    main()
