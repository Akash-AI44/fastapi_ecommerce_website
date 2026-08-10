// Renders the top navbar into <div id="navbar"></div>.
// `active` should match one of the keys below so the current page is highlighted.
function renderNavbar(active) {
    const container = document.getElementById("navbar");
    if (!container) return;

    const user = getUser();

    const leftLinks = [
        { key: "home", href: "index.html", label: "Home" },
        { key: "products", href: "products.html", label: "Products" },
        { key: "categories", href: "categories.html", label: "Categories" },
    ];

    const leftHtml = leftLinks
        .map((l) => `<a href="${l.href}" class="${active === l.key ? "active" : ""}">${l.label}</a>`)
        .join("");

    let rightHtml = "";
    if (user) {
        rightHtml += `<a href="cart.html" class="${active === "cart" ? "active" : ""}">Cart</a>`;
        rightHtml += `<a href="orders.html" class="${active === "orders" ? "active" : ""}">My Orders</a>`;
        if (user.is_admin) {
            rightHtml += `<a href="admin-dashboard.html" class="${active === "admin" ? "active" : ""}">Admin</a>`;
        }
        rightHtml += `<span class="nav-user">${escapeHtml(user.full_name || user.email)}</span>`;
        rightHtml += `<button id="logoutBtn" class="btn-link">Log out</button>`;
    } else {
        rightHtml += `<a href="login.html" class="${active === "login" ? "active" : ""}">Log in</a>`;
        rightHtml += `<a href="register.html" class="${active === "register" ? "active" : ""}">Register</a>`;
    }

    container.innerHTML = `
    <div class="nav-inner">
      <a href="index.html" class="brand">ShopSimple</a>
      <div class="nav-links">${leftHtml}</div>
      <div class="nav-right">${rightHtml}</div>
    </div>
  `;

    const logoutBtn = document.getElementById("logoutBtn");
    if (logoutBtn) {
        logoutBtn.addEventListener("click", () => {
            clearAuth();
            window.location.href = "index.html";
        });
    }
}