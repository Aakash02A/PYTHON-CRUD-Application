const API_BASE_URL = "http://127.0.0.1:8000";

const rows = document.querySelector("#student-rows");
const studentCount = document.querySelector("#student-count");
const notification = document.querySelector("#notification");
const dialog = document.querySelector("#student-dialog");
const deleteDialog = document.querySelector("#delete-dialog");
const form = document.querySelector("#student-form");
const formHeading = document.querySelector("#form-heading");
const formError = document.querySelector("#form-error");
const saveButton = document.querySelector("#save-button");
const confirmDeleteButton = document.querySelector("#confirm-delete-button");
let pendingDeleteId = null;

function showNotification(message, kind) {
  notification.textContent = message;
  notification.className = `notification ${kind}`;
  notification.hidden = false;
}

function showFormError(message) {
  formError.textContent = message;
  formError.hidden = false;
}

async function request(path, options = {}) {
  let response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...options,
      headers: {
        "Content-Type": "application/json",
        ...options.headers,
      },
    });
  } catch {
    throw new Error("Cannot reach the API. Check that the backend is running.");
  }

  if (!response.ok) {
    let message = `Request failed (${response.status}).`;
    try {
      const body = await response.json();
      if (typeof body.detail === "string") {
        message = body.detail;
      } else if (Array.isArray(body.detail)) {
        message = body.detail.map((issue) => issue.msg).join(" ");
      }
    } catch {
      // Keep the HTTP status message when the server does not return JSON.
    }
    throw new Error(message);
  }

  return response.status === 204 ? null : response.json();
}

function renderStudents(students) {
  studentCount.textContent = String(students.length);
  rows.replaceChildren();

  if (students.length === 0) {
    const emptyRow = document.createElement("tr");
    const emptyCell = document.createElement("td");
    emptyCell.className = "table-message";
    emptyCell.colSpan = 6;
    emptyCell.textContent = "No students yet. Add a student to get started.";
    emptyRow.append(emptyCell);
    rows.append(emptyRow);
    return;
  }

  for (const student of students) {
    const row = document.createElement("tr");
    for (const value of [
      student.id,
      student.name,
      student.email,
      student.age,
      student.course,
    ]) {
      const cell = document.createElement("td");
      cell.textContent = String(value);
      row.append(cell);
    }

    const actionsCell = document.createElement("td");
    const actions = document.createElement("div");
    actions.className = "actions";
    actions.append(
      makeActionButton("Edit", "edit", student.id),
      makeActionButton("Delete", "delete", student.id),
    );
    actionsCell.append(actions);
    row.append(actionsCell);
    rows.append(row);
  }
}

function makeActionButton(label, action, studentId) {
  const button = document.createElement("button");
  button.type = "button";
  button.className = `action-button ${action}`;
  button.dataset.action = action;
  button.dataset.id = String(studentId);
  button.textContent = label;
  return button;
}

async function loadStudents() {
  rows.innerHTML = '<tr><td class="table-message" colspan="6">Loading students…</td></tr>';
  try {
    const students = await request("/students");
    renderStudents(students);
  } catch (error) {
    studentCount.textContent = "—";
    rows.innerHTML = '<tr><td class="table-message" colspan="6">Could not load students.</td></tr>';
    showNotification(error.message, "error");
  }
}

function openForm(student = null) {
  form.reset();
  formError.hidden = true;
  document.querySelector("#student-id").value = student ? String(student.id) : "";
  formHeading.textContent = student ? "Edit student" : "Add student";
  saveButton.textContent = student ? "Save changes" : "Save student";

  if (student) {
    for (const field of ["name", "email", "age", "course"]) {
      form.elements.namedItem(field).value = student[field];
    }
  }

  dialog.showModal();
  form.elements.namedItem("name").focus();
}

function openDeleteConfirmation(studentId) {
  pendingDeleteId = studentId;
  document.querySelector("#delete-message").textContent =
    `Delete student #${studentId}? This cannot be undone.`;
  deleteDialog.showModal();
  document.querySelector("#cancel-delete-button").focus();
}

async function handleSubmit(event) {
  event.preventDefault();
  if (!form.reportValidity()) {
    return;
  }

  const studentId = document.querySelector("#student-id").value;
  const payload = {
    name: form.elements.namedItem("name").value.trim(),
    email: form.elements.namedItem("email").value.trim(),
    age: Number(form.elements.namedItem("age").value),
    course: form.elements.namedItem("course").value.trim(),
  };
  const isEditing = Boolean(studentId);
  saveButton.disabled = true;
  saveButton.textContent = isEditing ? "Saving…" : "Adding…";
  formError.hidden = true;

  try {
    await request(isEditing ? `/students/${studentId}` : "/students", {
      method: isEditing ? "PUT" : "POST",
      body: JSON.stringify(payload),
    });
    dialog.close();
    showNotification(isEditing ? "Student updated successfully." : "Student added successfully.", "success");
    await loadStudents();
  } catch (error) {
    showFormError(error.message);
  } finally {
    saveButton.disabled = false;
    saveButton.textContent = isEditing ? "Save changes" : "Save student";
  }
}

async function handleTableClick(event) {
  const button = event.target.closest("button[data-action]");
  if (!button) {
    return;
  }

  const studentId = button.dataset.id;
  if (button.dataset.action === "edit") {
    try {
      const student = await request(`/students/${studentId}`);
      openForm(student);
    } catch (error) {
      showNotification(error.message, "error");
    }
    return;
  }

  openDeleteConfirmation(studentId);
}

async function handleDeleteConfirmation() {
  if (pendingDeleteId === null) {
    return;
  }

  const studentId = pendingDeleteId;
  confirmDeleteButton.disabled = true;
  confirmDeleteButton.textContent = "Deleting…";
  try {
    await request(`/students/${studentId}`, { method: "DELETE" });
    deleteDialog.close();
    showNotification("Student deleted successfully.", "success");
    await loadStudents();
  } catch (error) {
    deleteDialog.close();
    showNotification(error.message, "error");
  } finally {
    confirmDeleteButton.disabled = false;
    confirmDeleteButton.textContent = "Delete student";
    pendingDeleteId = null;
  }
}

document.querySelector("#add-student-button").addEventListener("click", () => openForm());
document.querySelector("#refresh-button").addEventListener("click", loadStudents);
document.querySelector("#cancel-button").addEventListener("click", () => dialog.close());
document.querySelector("#close-dialog-button").addEventListener("click", () => dialog.close());
document.querySelector("#cancel-delete-button").addEventListener("click", () => deleteDialog.close());
confirmDeleteButton.addEventListener("click", handleDeleteConfirmation);
form.addEventListener("submit", handleSubmit);
rows.addEventListener("click", handleTableClick);

loadStudents();
