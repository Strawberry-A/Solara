function renderTaskRow(task) {
    let rows = '';
    if (task.completed === 1) {
        rows += 
        `<td>${ task.title }</td>` +
        `<td>${ task.description }</td>` +
        `<td>${ task.due }</td>` +
        `<td>${ task.notes }</td>` +
        `<td class="statusCell"><i class="fas fa-check"></i></td>` +
        `<td><button type="button" class="btn btn-secondary my-btn-secondary" disabled>Completed</button></td>`;
    } else {
        rows += 
        `<td>${ task.title }</td>` +
        `<td>${ task.description }</td>` +
        `<td>${ task.due }</td>` +
        `<td>${ task.notes }</td>` +
        `<td class="statusCell">
            <i class="fas fa-hourglass-start"></i>
        </td>` +
        `<td>
            <button type="button" class="completeButton btn btn-success my-btn-success" data-id="${ task.id }" onclick="markItemComplete(event, 'task')">Done</button>
            <button type="button" class="deleteButton btn btn-danger my-btn-danger" data-id="${ task.id }" onclick="deleteItem(event, 'task')">Delete</button>
            <button type="button" class="editButton btn btn-warning my-btn-warning" data-id="${ task.id }" onclick="openEditModal(event, 'task', this.id, document.getElementById('addForm'))">Edit</button>
        </td>`;
    }
    return rows;
}