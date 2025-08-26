// Tema (dark/light) via localStorage
(function(){
  const applyTheme = (t) => {
    document.documentElement.setAttribute("data-bs-theme", t === "dark" ? "dark" : "light");
    document.body.setAttribute("data-theme", t);
  };
  const saved = localStorage.getItem("theme") || "light";
  applyTheme(saved);
  const btn = document.getElementById("toggleTheme");
  if(btn){
    btn.addEventListener("click", () => {
      const next = (localStorage.getItem("theme") || "light") === "light" ? "dark" : "light";
      localStorage.setItem("theme", next);
      applyTheme(next);
    });
  }
})();

// Copiar URL
document.addEventListener("click", (e) => {
  const btn = e.target.closest(".copy-btn");
  if(!btn) return;
  const url = btn.getAttribute("data-url") || "";
  if(!url) return;
  navigator.clipboard.writeText(url).then(() => {
    btn.classList.remove("btn-outline-secondary");
    btn.classList.add("btn-success");
    setTimeout(() => {
      btn.classList.add("btn-outline-secondary");
      btn.classList.remove("btn-success");
    }, 1000);
  });
});

// Toggle status (fetch POST)
document.addEventListener("change", (e) => {
  const input = e.target;
  if(!input.classList.contains("status-toggle")) return;
  const tr = input.closest("tr");
  if(!tr) return;
  const id = tr.getAttribute("data-id");
  fetch(`/links/${id}/toggle-status`, {method: "POST"})
    .then(r => r.json())
    .then(data => {
      const label = tr.querySelector(".form-check-label");
      if(label) label.textContent = data.status === "VISUALIZADO" ? "Visualizado" : "Não visualizado";
    })
    .catch(_ => {});
});
