function renderAssignmentRow(assignment) {
    let rows = '';
    if (assignment.status === "Completed") {
        rows += `
        <td>${ assignment.title }</td>` +
        `<td>${ assignment.description }</td>` +
        `<td>${ assignment.type }</td>` +
        `<td>${ assignment.subject }</td>` +
        `<td>${ assignment.due }</td>` +
        `<td>${ assignment.notes }</td>` +
        `<td class="statusCell"><i class="fas fa-check"></i></td>` +
        `<td><button type="button" class="btn btn-secondary my-btn-secondary" disabled>Completed</button></td>`;

    } else {
        rows += `<td>${ assignment.title }</td>` +
        `<td>${ assignment.description }</td>` +
        `<td>${ assignment.type }</td>` +
        `<td>${ assignment.subject }</td>` +
        `<td>${ assignment.due }</td>` +
        `<td>${ assignment.notes }</td>` +
        `<td class="statusCell">
            <i class="fas fa-hourglass-start"></i>
        </td>` +
        `<td>
            <button type="button" class="completeButton btn btn-success my-btn-success" data-id="${ assignment.id }" onclick="markItemComplete(event, 'assignment')">Done</button>
            <button type="button" class="deleteButton btn btn-danger my-btn-danger" data-id="${ assignment.id }" onclick="deleteItem(event, 'assignment')">Delete</button>
            <button type="button" class="editButton btn btn-warning my-btn-warning" id="${ assignment.id }" onclick="openEditModal(event, 'assignment', this.id, document.getElementById('addForm'))">Edit</button>
        </td>`;
    }
    return rows;
}