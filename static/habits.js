function renderHabitRow(habit) {
    let rows = '';
    if (habit.can_check_in === false) {
        rows += 
        `<td>${ habit.title }</td>` +
        `<td>${ habit.description }</td>` +
        `<td>${ habit.frequency_label }</td>` +
        `<td>${ habit.category_label }</td>` +
        `<td>${ habit.notes }</td>` +
        `<td class="statusCell"><i class="fas fa-check"></i></td>` +
        `<td><button type="button" class="btn btn-secondary" disabled>Completed</button></td>`;
    } else {
        rows += 
        `<td>${ habit.title }</td>` +
        `<td>${ habit.description }</td>` +
        `<td>${ habit.frequency_label }</td>` +
        `<td>${ habit.category_label }</td>` +
        `<td>${ habit.notes }</td>` +
        `<td class="statusCell"><i class="fas fa-hourglass-start"></i></td>` +
        `<td>
            <button type="button" class="completeButton btn btn-success" data-id="${ habit.id }" onclick="markItemComplete(event, 'habit')">
                Done
            </button>
            <button type="button" class="editButton btn btn-warning" data-id="${ habit.id }" onclick="openEditModal(event, 'habit', this.id, document.getElementById('addForm'))">Edit</button>
            <button type="button" class="deleteButton btn btn-danger" data-id="${ habit.id }" onclick="deleteItem(event, 'habit')">
                Delete
            </button>
        </td>`;
    }
    return rows;
}