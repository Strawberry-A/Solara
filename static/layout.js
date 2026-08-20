document.addEventListener("DOMContentLoaded", ()=>{
    const btn = document.getElementById("theme-toggle-btn");
    const icon = btn.querySelector("i");
    const currentTheme = localStorage.getItem("theme");
    if (currentTheme === "darkMode"){
        document.body.classList.toggle("darkMode");
        icon.classList.replace("fa-moon", "fa-sun");
    }
    btn.addEventListener("click", () => {
        document.body.classList.toggle("darkMode");
        const isDark = document.body.classList.contains("darkMode");
        localStorage.setItem("theme", isDark ? "darkMode":"light");
        icon.classList.toggle("fa-sun", isDark);
        icon.classList.toggle("fa-moon", !isDark);
    })
})

