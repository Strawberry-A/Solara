// Update status to Completed when complete button is clicked
async function markItemComplete(e, type) {
    if (!
        e.target.classList.contains("completeButton")
    ) return;

    const dataId = e.target.dataset.id;

    try {
        const data = {
            id: dataId,
            type: type
        };

        const response = await fetch("/complete", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(data)
        });

        if (!response.ok) {
            const errorData = await response.json();
            console.error("Error:", errorData.message);
            alert(errorData.message);
        } 
        // if the user is on the dashboard page, hide the row without reloading the page
        if (window.location.pathname === "/dashboard") {
            // Hide the row from the list
            const row = e.target.closest("li");
            row.hidden = true;
        }
        // if the user is on the assignments, tasks, or habits page, disable the button, update the status cell, and hide other buttons in the same row without reloading the page
        else {
            // add 'completed' class to row
            const row = e.target.closest("tr");
            row.classList.add('completed');

            // update pending items counter
            // const pCounter = document.querySelector(".pending-items-counter");
            // pCounter.textContent -= 1;

            // Disable button and change text
            e.target.textContent = "Completed";
            e.target.disabled = true;
            e.target.classList.remove("btn-success", "my-btn-success", "completeButton");
            e.target.classList.add("btn-secondary", "my-btn-secondary");

            // Update status cell in the same row
            const statusCell = row.querySelector(".statusCell");
            const checkIcon = document.createElement("i");
            checkIcon.classList.add("fas", "fa-check");
            statusCell.textContent = "";
            statusCell.appendChild(checkIcon);

            // Hide other buttons in the same row
            e.target.closest("tr").querySelectorAll("button").forEach(btn => {
                if (btn !== e.target) {
                    btn.hidden = true;
                }
            });
        }

    } catch (err) {
        console.error(err);
    }  
}