// Implemented with guidance from ChatGPT and GitHub Copilot autocomplete

// Send form data to server and add new data to tables
async function sendFormData(form, type, tableSelector, renderRow) {

    try {
        // Ensure form is valid before submitting
        if (form.checkValidity() === false) {
            alert('Please fill out all required fields correctly.');
            return;
        }
        // Create FormData object from the form
        const formData = new FormData(form);
        formData.append("type", type);

        // Send POST request to the server
        const response = await fetch("/add", {
            method: 'POST',
            body: formData
        });

        // Handle server response
        if (response.ok) {
            const result = await response.json();
            await addRowToTable(tableSelector, renderRow(result.data));
            form.reset();
        }
        else {
            const errorData = await response.json();
            alert(`Error: ${errorData.message}`);
        }
    } catch (err) {
        console.error(err);
        alert('An error occurred while submitting the form. Please try again.');
    }
};


// Add new data to table without reloading the page
async function addRowToTable(tableSelector, rowHTML) {
    const tableBody = document.querySelector(` ${ tableSelector } tbody `);
    if (!tableBody) {

        // Reload page if table doesn't exist
        location.reload();
        return;
    } 
    const row = document.createElement("tr");
    row.innerHTML = rowHTML;
    tableBody.insertBefore(row, tableBody.firstChild);
}

// Delete data when delete button is clicked
async function deleteItem(e, type) {
    if (! 
        e.target.classList.contains("deleteButton")
    ) return;
    
    const dataId = e.target.dataset.id;

    try {
        
        // Ask for confirmation
        if (!confirm("Are you sure you want to delete this?")) {
            return;
        }
        const data = {
            id: dataId,
            type: type
        };
        const response = await fetch("/delete", {
            method: 'POST',
            headers: { 'content-type': 'application/json' },
            body: JSON.stringify(data)
        })
        if (response.ok) {
            // Delete the row from the table
            if (type === "reflection") {
                e.target.closest("a").hidden = true;
            }
            else {
                e.target.closest("tr").hidden = true;
            }
        }
        else {
            const errorData = await response.json();
            alert(`Error: ${errorData.message}`);
        }
    } catch (err) {
        console.error(err);
    }  
}

// Open edit modal and populate it with data when edit button is clicked
function openEditModal(e, type, id, form) {
    if (!
        e.target.classList.contains("editButton")
    ) return;

    // Get data from the server
    fetch(`/get-item/${type}/${id}`) // hey this is risky! showing the id in the url is not a good practice!
    .then(res => res.json())
    .then( data => {

        // Populate modal with data
        document.getElementById("title").value = data.title;
        document.getElementById("description").value = data.description;
        document.getElementById("notes").value = data.notes;

        if (type === "assignment" || type === "task") {
            document.getElementById("due").value = data.due;
        } else if (type === "assignment") {
            document.getElementById("subject").value = data.subject;
            document.getElementById("assignment_type").value = data.type;
        } else if (type === "habit") {
            document.getElementById("category").value = data.category_label;
            document.getElementById("frequency").value = data.frequency_label;
        }

        // hide add button and show save changes button
        const addButton = document.getElementById("add_button");
        addButton.hidden = true;
        const saveButton = document.querySelector(".saveButton");
        saveButton.style.display = "inline-block";
        saveButton.onclick = (e) => saveChanges(e, type, id, form);

        // Show modal
        const modal = new bootstrap.Modal(document.querySelector(".modal"));
        modal.show();
        
    })
    .catch(error => {
        const errorData = response.json();
        alert(`Error: ${errorData.message}`);
    });
};

// Save changes when save button is clicked
async function saveChanges (e, type, currentEditId, form) {
    if (!
        e.target.classList.contains("saveButton")
    ) return;

    if (form.checkValidity() === false) {
        alert('Please fill out all required fields correctly.');
        return;
    }

    const formData = new FormData(form);
    formData.append("type", type);
    formData.append("id", currentEditId);

    try {

        const response = await fetch("/edit", {
            method: "POST",
            body: formData
        })

        if (response.ok) {
            // Update row in table
            const result = await response.json();
            const row = document.querySelector(`[data-id="${currentEditId}"]`).closest("tr");

            if (type === "assignment") {
                row.innerHTML = renderAssignmentRow(result.data);
            } else if (type === "task") {
                row.innerHTML = renderTaskRow(result.data);
            } else if (type === "habit") {
                row.innerHTML = renderHabitRow(result.data);
            }

            // Remove save button and show add button
            document.querySelector(".saveButton").remove();
            document.getElementById("add_button").hidden = false;
        } else {
            const errorData = await response.json();
            alert(`Error: ${errorData.message}`);
        }
    } catch (err) {
        console.error(err);
    }  
};

function renderFilteredResults(results, type) {
    if (type === "assignments") {
        const tableBody = document.querySelector("#assignments_tbody");
        tableBody.innerHTML = "";

        results.forEach(a => {
        const row = document.createElement("tr");
        row.innerHTML = renderAssignmentRow(a);
        tableBody.appendChild(row);
    });
    } else if (type === "tasks") {
        const tableBody = document.querySelector("#tasks_tbody");
        tableBody.innerHTML = "";

        results.forEach(a => {
        const row = document.createElement("tr");
        row.innerHTML = renderTaskRow(a);
        tableBody.appendChild(row);
        })
        
    } else if (type === "habits") {
        const tableBody = document.querySelector("#habits_tbody");
        tableBody.innerHTML = "";

        results.forEach(a => {
        const row = document.createElement("tr");
        row.innerHTML = renderHabitRow(a);
        tableBody.appendChild(row);
    });
    } else if (type === "reflection") {
        const list = document.querySelector("#reflections-list");
        list.innerHTML = "";
        results.forEach(a => {
            const row = document.createElement("a");
            row.innerHTML = renderReflectionRow(a);
            list.appendChild(row);
        })
    }
}


// Load filtered data when filter is changed
function loadFilteredData(type, filter) {
    fetch(`/filter-data?type=${type}&filter=${filter}`)
    .then(res => res.json())
    .then(data => {
        if (type === "assignments") {
            renderFilteredResults(data, "assignments");
        } else if (type === "tasks") {
            renderFilteredResults(data, "tasks");
        } else if (type === "habits") {
            renderFilteredResults(data, "habits");
        }
    })
}


// Send search query to server and render results
function searchData(type, query) {
    fetch(`/search-data?type=${type}&query=${query}`)
    .then(res => res.json())
    .then(data => {
        if (type === "assignments") {
            renderFilteredResults(data, "assignments");
        } else if (type === "tasks") {
            renderFilteredResults(data, "tasks");
        } else if (type === "habits") {
            renderFilteredResults(data, "habits");
        } else if (type === "reflection"){
            renderFilteredResults(data, "reflection")
        } else {
            alert('Unknown data type.');
        }
    })
    if (query === "") {
        loadFilteredData(type, "all");
    }
}
