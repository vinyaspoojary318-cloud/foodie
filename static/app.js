const EXPRESS_FEE = 29;

const els = {
  toast: document.getElementById("toast"),
  menuSearch: document.getElementById("menu-search"),
  restaurantTabs: document.getElementById("restaurant-tabs"),
  restaurantBanner: document.getElementById("active-restaurant-header"),
  menuGrid: document.getElementById("menu-items-grid"),
  cartCount: document.getElementById("cart-count"),
  cartRestTag: document.getElementById("cart-restaurant-tag"),
  cartList: document.getElementById("cart-items-list"),
  cartBill: document.getElementById("cart-bill"),
  billSubtotal: document.getElementById("bill-subtotal"),
  billExpress: document.getElementById("bill-express"),
  billTotal: document.getElementById("bill-total"),
  checkoutForm: document.getElementById("checkout-form"),
  customerName: document.getElementById("customer-name"),
  isUrgent: document.getElementById("is-urgent"),
  priorityPreview: document.getElementById("priority-preview-badge"),
  btnPlaceOrder: document.getElementById("btn-place-order"),
  statPlaced: document.getElementById("stat-placed"),
  statPriority: document.getElementById("stat-priority"),
  statStandard: document.getElementById("stat-standard"),
  statServed: document.getElementById("stat-served"),
  nextOrderBox: document.getElementById("next-order-box"),
  pqCount: document.getElementById("pq-count"),
  sqCount: document.getElementById("sq-count"),
  historyCount: document.getElementById("history-count"),
  priorityList: document.getElementById("priority-queue-list"),
  standardList: document.getElementById("standard-queue-list"),
  historyTbody: document.getElementById("history-tbody"),
  btnSample: document.getElementById("btn-sample"),
  btnServe: document.getElementById("btn-serve"),
  btnReset: document.getElementById("btn-reset"),
};

let restaurants = [];
let activeRestaurantId = null;
let searchQuery = "";
let cart = {
  restaurantId: null,
  restaurantName: null,
  items: {}, // itemId -> { item, qty }
};
let toastTimer = null;

function showToast(message, isError = false) {
  els.toast.textContent = message;
  els.toast.classList.remove("hidden", "error");
  if (isError) els.toast.classList.add("error");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => els.toast.classList.add("hidden"), 4000);
}

function escapeHtml(value) {
  const div = document.createElement("div");
  div.textContent = String(value);
  return div.innerHTML;
}

function getPaymentMode() {
  const selected = document.querySelector('input[name="payment-mode"]:checked');
  return selected ? selected.value : "prepaid";
}

function updatePriorityPreview() {
  const prepaid = getPaymentMode() === "prepaid";
  const urgent = els.isUrgent.checked;

  els.priorityPreview.className = "badge";
  if (urgent && prepaid) {
    els.priorityPreview.classList.add("p1");
    els.priorityPreview.textContent = "P1 - Urgent + Pre-paid";
  } else if (urgent) {
    els.priorityPreview.classList.add("p2");
    els.priorityPreview.textContent = "P2 - Urgent (COD)";
  } else if (prepaid) {
    els.priorityPreview.classList.add("p3");
    els.priorityPreview.textContent = "P3 - Pre-paid (Standard)";
  } else {
    els.priorityPreview.classList.add("p4");
    els.priorityPreview.textContent = "P4 - Standard (COD)";
  }
  renderCart();
}

function addToCart(restaurant, item) {
  if (cart.restaurantId && cart.restaurantId !== restaurant.id && Object.keys(cart.items).length > 0) {
    cart = { restaurantId: restaurant.id, restaurantName: restaurant.name, items: {} };
    showToast(`Switched cart to ${restaurant.name}.`);
  }
  cart.restaurantId = restaurant.id;
  cart.restaurantName = restaurant.name;
  if (!cart.items[item.id]) {
    cart.items[item.id] = { item, qty: 0 };
  }
  cart.items[item.id].qty += 1;
  renderMenu();
  renderCart();
}

function changeQty(itemId, delta) {
  if (!cart.items[itemId]) return;
  cart.items[itemId].qty += delta;
  if (cart.items[itemId].qty <= 0) {
    delete cart.items[itemId];
  }
  if (Object.keys(cart.items).length === 0) {
    cart.restaurantId = null;
    cart.restaurantName = null;
  }
  renderMenu();
  renderCart();
}

function renderRestaurantTabs() {
  els.restaurantTabs.innerHTML = restaurants
    .map(
      (r) => `
      <button
        type="button"
        class="rest-tab ${r.id === activeRestaurantId ? "active" : ""}"
        data-rest-id="${escapeHtml(r.id)}"
      >
        ${escapeHtml(r.name)} &middot; ★ ${r.rating}
      </button>
    `
    )
    .join("");

  els.restaurantTabs.querySelectorAll(".rest-tab").forEach((btn) => {
    btn.addEventListener("click", () => {
      activeRestaurantId = btn.dataset.restId;
      renderRestaurantTabs();
      renderMenu();
    });
  });
}

function renderMenu() {
  const rest = restaurants.find((r) => r.id === activeRestaurantId) || restaurants[0];
  if (!rest) return;

  els.restaurantBanner.innerHTML = `
    <div>
      <h3>${escapeHtml(rest.name)}</h3>
      <p>${escapeHtml(rest.cuisine)}</p>
    </div>
    <div class="rest-meta-badges">
      <span class="rating-pill">★ ${rest.rating}</span>
      <span class="eta-pill">${escapeHtml(rest.eta)}</span>
    </div>
  `;

  const q = searchQuery.trim().toLowerCase();
  const visibleDishes = q
    ? restaurants.flatMap((r) =>
        r.items
          .filter(
            (item) =>
              item.name.toLowerCase().includes(q) ||
              item.desc.toLowerCase().includes(q) ||
              r.name.toLowerCase().includes(q)
          )
          .map((item) => ({ restaurant: r, item }))
      )
    : rest.items.map((item) => ({ restaurant: rest, item }));

  if (visibleDishes.length === 0) {
    els.menuGrid.innerHTML = `<div class="empty-state">No dishes match "${escapeHtml(searchQuery)}".</div>`;
    return;
  }

  els.menuGrid.innerHTML = visibleDishes
    .map(({ restaurant, item }) => {
      const inCart = cart.restaurantId === restaurant.id ? cart.items[item.id] : null;
      const qty = inCart ? inCart.qty : 0;
      return `
        <div class="dish-card">
          <div class="dish-top">
            <div>
              <div class="dish-title-row">
                <span class="veg-icon ${item.veg ? "" : "nonveg"}" title="${item.veg ? "Veg" : "Non-Veg"}"></span>
                <span class="dish-name">${escapeHtml(item.name)}</span>
              </div>
              <p class="dish-desc">${escapeHtml(item.desc)}${q ? ` &middot; <strong>${escapeHtml(restaurant.name)}</strong>` : ""}</p>
            </div>
          </div>
          <div class="dish-bottom">
            <span class="dish-price">₹${Number(item.price).toFixed(2)}</span>
            ${
              qty > 0
                ? `<div class="qty-control">
                     <button type="button" data-action="dec" data-item-id="${escapeHtml(item.id)}">-</button>
                     <span>${qty}</span>
                     <button type="button" data-action="inc" data-item-id="${escapeHtml(item.id)}">+</button>
                   </div>`
                : `<button type="button" class="add-btn" data-action="add" data-rest-id="${escapeHtml(restaurant.id)}" data-item-id="${escapeHtml(item.id)}">+ Add</button>`
            }
          </div>
        </div>
      `;
    })
    .join("");

  els.menuGrid.querySelectorAll("button[data-action]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const action = btn.dataset.action;
      const itemId = btn.dataset.itemId;
      if (action === "add") {
        const r = restaurants.find((x) => x.id === btn.dataset.restId);
        const it = r.items.find((x) => x.id === itemId);
        addToCart(r, it);
      } else if (action === "inc") {
        changeQty(itemId, 1);
      } else if (action === "dec") {
        changeQty(itemId, -1);
      }
    });
  });
}

function renderCart() {
  const entries = Object.values(cart.items);
  const totalQty = entries.reduce((sum, e) => sum + e.qty, 0);
  els.cartCount.textContent = `${totalQty} item${totalQty === 1 ? "" : "s"}`;

  if (entries.length === 0) {
    els.cartRestTag.classList.add("hidden");
    els.cartList.className = "cart-list empty-state";
    els.cartList.textContent = "Your cart is empty. Add food items from the menu to start an order.";
    els.cartBill.classList.add("hidden");
    els.btnPlaceOrder.disabled = true;
    return;
  }

  els.cartRestTag.classList.remove("hidden");
  els.cartRestTag.textContent = `Ordering from: ${cart.restaurantName}`;
  els.cartList.className = "cart-list";
  els.cartList.innerHTML = entries
    .map(
      ({ item, qty }) => `
      <div class="cart-item-row">
        <div class="cart-item-info">
          <strong>${escapeHtml(item.name)}</strong>
          <small>₹${item.price} &times; ${qty} = ₹${(item.price * qty).toFixed(2)}</small>
        </div>
        <div class="cart-item-actions">
          <div class="qty-control">
            <button type="button" data-cart-dec="${escapeHtml(item.id)}">-</button>
            <span>${qty}</span>
            <button type="button" data-cart-inc="${escapeHtml(item.id)}">+</button>
          </div>
        </div>
      </div>
    `
    )
    .join("");

  els.cartList.querySelectorAll("button[data-cart-dec]").forEach((b) =>
    b.addEventListener("click", () => changeQty(b.dataset.cartDec, -1))
  );
  els.cartList.querySelectorAll("button[data-cart-inc]").forEach((b) =>
    b.addEventListener("click", () => changeQty(b.dataset.cartInc, 1))
  );

  const subtotal = entries.reduce((sum, e) => sum + e.item.price * e.qty, 0);
  const expressFee = els.isUrgent.checked ? EXPRESS_FEE : 0;
  const grandTotal = subtotal + expressFee;

  els.billSubtotal.textContent = `₹${subtotal.toFixed(2)}`;
  els.billExpress.textContent = `₹${expressFee.toFixed(2)}`;
  els.billTotal.textContent = `₹${grandTotal.toFixed(2)}`;
  els.cartBill.classList.remove("hidden");
  els.btnPlaceOrder.disabled = false;
}

function renderOrderCard(order, positionLabel) {
  return `
    <div class="order-card">
      <div>
        <div class="order-card-title">
          ${escapeHtml(positionLabel)} &middot; ${escapeHtml(order.order_id)} &mdash; ${escapeHtml(order.customer_name)}
        </div>
        <div class="order-card-meta">
          <strong>${escapeHtml(order.restaurant_name)}</strong> &middot; ${escapeHtml(order.items.join(", "))}
        </div>
        <div class="order-card-meta">
          Seq #${order.sequence_number} &middot; Placed at ${escapeHtml(order.created_at)}
        </div>
      </div>
      <div class="order-card-right">
        <span class="badge p${order.priority_level}">${escapeHtml(order.priority_label)}</span>
        <span class="order-amount">₹${Number(order.total_amount).toFixed(2)}</span>
      </div>
    </div>
  `;
}

function renderState(state) {
  const { stats, next_order, priority_queue, standard_queue, served_history } = state;

  els.statPlaced.textContent = stats.total_placed;
  els.statPriority.textContent = stats.pending_priority;
  els.statStandard.textContent = stats.pending_standard;
  els.statServed.textContent = stats.total_served;

  els.pqCount.textContent = priority_queue.length;
  els.sqCount.textContent = standard_queue.length;
  els.historyCount.textContent = served_history.length;

  if (next_order) {
    els.nextOrderBox.innerHTML = `
      <strong>${escapeHtml(next_order.order_id)}</strong> (${escapeHtml(next_order.customer_name)})
      from <strong>${escapeHtml(next_order.restaurant_name)}</strong> &mdash;
      <span class="badge p${next_order.priority_level}">${escapeHtml(next_order.priority_label)}</span>
      via <strong>${escapeHtml(next_order.queue_source)}</strong>
    `;
  } else {
    els.nextOrderBox.innerHTML =
      'No pending orders. Place an order above or click <strong>Load Sample Orders</strong>.';
  }

  if (priority_queue.length === 0) {
    els.priorityList.className = "order-list empty-state";
    els.priorityList.textContent = "Priority queue is empty.";
  } else {
    els.priorityList.className = "order-list";
    els.priorityList.innerHTML = priority_queue
      .map((order, idx) => renderOrderCard(order, `#${idx + 1}`))
      .join("");
  }

  if (standard_queue.length === 0) {
    els.standardList.className = "order-list empty-state";
    els.standardList.textContent = "Standard FIFO queue is empty.";
  } else {
    els.standardList.className = "order-list";
    els.standardList.innerHTML = standard_queue
      .map((order, idx) => renderOrderCard(order, idx === 0 ? "FRONT" : `#${idx + 1}`))
      .join("");
  }

  if (served_history.length === 0) {
    els.historyTbody.innerHTML =
      '<tr><td colspan="8" class="empty-cell">No orders served yet.</td></tr>';
  } else {
    els.historyTbody.innerHTML = served_history
      .map(
        (order) => `
      <tr>
        <td><strong>${escapeHtml(order.order_id)}</strong></td>
        <td>${escapeHtml(order.customer_name)}</td>
        <td>${escapeHtml(order.restaurant_name)}</td>
        <td>${escapeHtml(order.items.join(", "))}</td>
        <td>₹${Number(order.total_amount).toFixed(2)}</td>
        <td><span class="badge p${order.priority_level}">${escapeHtml(order.priority_label)}</span></td>
        <td>${escapeHtml(order.queue_source)}</td>
        <td>${escapeHtml(order.served_at || "-")}</td>
      </tr>
    `
      )
      .join("");
  }
}

async function apiRequest(url, options = {}) {
  const response = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "Request failed");
  return data;
}

async function init() {
  try {
    const [menuData, stateData] = await Promise.all([
      apiRequest("/api/menu"),
      apiRequest("/api/state"),
    ]);
    restaurants = menuData.restaurants;
    if (restaurants.length > 0) activeRestaurantId = restaurants[0].id;
    renderRestaurantTabs();
    renderMenu();
    renderCart();
    renderState(stateData);
  } catch (err) {
    showToast(err.message, true);
  }
}

els.menuSearch.addEventListener("input", (e) => {
  searchQuery = e.target.value;
  renderMenu();
});

document.querySelectorAll('input[name="payment-mode"]').forEach((r) =>
  r.addEventListener("change", updatePriorityPreview)
);
els.isUrgent.addEventListener("change", updatePriorityPreview);

els.checkoutForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const entries = Object.values(cart.items);
  if (entries.length === 0) return;

  const itemsList = entries.map(({ item, qty }) => (qty > 1 ? `${item.name} x${qty}` : item.name));
  const subtotal = entries.reduce((sum, entry) => sum + entry.item.price * entry.qty, 0);
  const totalAmount = subtotal + (els.isUrgent.checked ? EXPRESS_FEE : 0);

  try {
    const data = await apiRequest("/api/orders", {
      method: "POST",
      body: JSON.stringify({
        customer_name: els.customerName.value,
        restaurant_name: cart.restaurantName,
        items: itemsList,
        total_amount: totalAmount,
        is_prepaid: getPaymentMode() === "prepaid",
        is_urgent: els.isUrgent.checked,
      }),
    });
    renderState(data.state);
    showToast(data.message);
    cart = { restaurantId: null, restaurantName: null, items: {} };
    els.checkoutForm.reset();
    updatePriorityPreview();
    renderMenu();
    renderCart();
  } catch (err) {
    showToast(err.message, true);
  }
});

els.btnSample.addEventListener("click", async () => {
  try {
    const data = await apiRequest("/api/orders/sample", { method: "POST" });
    renderState(data.state);
    showToast(data.message);
  } catch (err) {
    showToast(err.message, true);
  }
});

els.btnServe.addEventListener("click", async () => {
  try {
    const data = await apiRequest("/api/orders/serve", { method: "POST" });
    renderState(data.state);
    showToast(data.message);
  } catch (err) {
    showToast(err.message, true);
  }
});

els.btnReset.addEventListener("click", async () => {
  try {
    const data = await apiRequest("/api/reset", { method: "POST" });
    renderState(data.state);
    showToast(data.message);
  } catch (err) {
    showToast(err.message, true);
  }
});

updatePriorityPreview();
init();
