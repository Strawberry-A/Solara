// Clear the reflection input after saving
function clearReflectionInput() {
    const reflectionInput = document.getElementById("data");
    if (reflectionInput) {
        reflectionInput.value = "";
    }
}

function renderReflectionRow(reflection) {
    return `
    <a class="list-group-item list-group-item-action" style="overflow-wrap: break-word;">
        <div class="d-flex w-100 justify-content-between">
            <small>${ reflection.date }</small>
        </div>
        <p class="mb-1">${ reflection.content }</p>
        <button class="deleteButton btn btn-danger my-btn-danger" data-id="${ reflection.id }" onclick="deleteItem(event, 'reflection')" type="button">Delete</button>
    </a>`;
}