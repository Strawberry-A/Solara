// Show modal with correct fields when "Edit Password" or "Delete Account" buttons are clicked
function showModal(action) {
    const modalTitle = document.getElementById("exampleModalLabel");
    const modalBody = document.querySelector(".modal-body");
    const modalFooter = document.querySelector(".modal-footer");
    if (action === "change_password") {
        modalTitle.textContent = "Change Your Password";
        modalBody.innerHTML = `
        <form class="editPasswordForm" id="editForm" action="\account_settings" method="post">
            <div class="mb-3">
                <label for="current_password">Current Password:</label>
                <input class="form-control mx-auto w-auto shadow-sm" name="current_password" type="password">
            </div>
            <div class="mb-3">
                <label for="new_password">New Password:</label>
                <input class="form-control mx-auto w-auto shadow-sm" name="new_password" type="password">
            </div>
            <div class="mb-3">
                <label for="new_password_con">Confirm New Password:</label>
                <input class="form-control mx-auto w-auto shadow-sm" name="new_password_con" type="password">
            </div>
            <input type="hidden" name="action" value="edit_password">
        </form>`;
        modalFooter.innerHTML = `
            <button class="btn btn-secondary my-btn-secondary" type="button" data-dismiss="modal">Cancel</button>
            <button class="btn btn-success my-btn-success editPasswordBtn" onclick="sendJsonData({
                current_password: this.form.current_password.value,
                new_password: this.form.new_password.value,
                new_password_con: this.form.new_password_con.value,
                action: 'edit_password'
            })">Save Changes</button>
        `;
    } 
    
    else if (action === "delete_account") {
        modalTitle.textContent = "Are you sure you want to delete your account?";
        modalBody.innerHTML = `
        <p>Enter your password then select 'Delete Account' below if you are ready to delete your account.</p>
        <div class="mb-3">
            <label for="description">Password:</label>
            <input autocomplete="off" class="form-control mx-auto w-auto shadow-sm" name="password" type="password">
            <p class="font-weight-bold text-danger text-xs mt-3">THIS ACTION CANNOT BE UNDONE.</p>
        </div>`;
        modalFooter.innerHTML = `
            <button class="btn btn-secondary my-btn-secondary" type="button" data-dismiss="modal">Cancel</button>
            <a class="btn btn-danger my-btn-success deleteAccountField" onclick="deleteAccount()">Delete Account</a> 
        `;
    }

    const modal = new bootstrap.Modal(document.querySelector(".modal"));
        modal.show();
}

// Delete account function
async function deleteAccount() {
    if (!confirm("Are you sure you want to delete your account? This action cannot be undone.")) {
        return;
    }
    
    try {
        const response = await fetch("/settings", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ action: "delete_account" })
        });

        if (response.ok) {
            window.location.href = "/";
        } else {
            const errorData = await response.json();
            throw new Error(errorData.message || "Failed to delete account.");
        }
    } catch (err) {
        console.error(err);
        document.getElementById("customAlert").style.display = "block";
        document.getElementById("alertMessage").textContent = err.message || "An error occurred while deleting your account.";
    }
}