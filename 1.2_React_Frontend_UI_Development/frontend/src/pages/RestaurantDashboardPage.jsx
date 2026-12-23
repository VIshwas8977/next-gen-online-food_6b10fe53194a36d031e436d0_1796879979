import { useEffect, useState } from "react";
import { apiFetch } from "../api/client";

export default function RestaurantDashboardPage() {
  const [restaurants, setRestaurants] = useState([]);
  const [selectedId, setSelectedId] = useState("");
  const [menuItems, setMenuItems] = useState([]);
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [restForm, setRestForm] = useState({ name: "", address: "", cuisine: "" });
  const [itemForm, setItemForm] = useState({ name: "", price: "", category: "Main Course" });

  async function loadDashboard() {
    setError("");
    try {
      const [restRes, orderRes] = await Promise.all([
        apiFetch("/api/restaurants/mine"),
        apiFetch("/api/orders"),
      ]);
      const list = restRes.restaurants || [];
      setRestaurants(list);
      setOrders(orderRes.orders || []);
      if (list.length > 0 && !selectedId) {
        setSelectedId(list[0].restaurant_id);
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadDashboard();
  }, []);

  useEffect(() => {
    if (!selectedId) return;
    apiFetch(`/api/restaurants/${selectedId}/menu`)
      .then((res) => setMenuItems(res.items || []))
      .catch((err) => setError(err.message));
  }, [selectedId]);

  async function handleCreateRestaurant(e) {
    e.preventDefault();
    setError("");
    try {
      const res = await apiFetch("/api/restaurants", {
        method: "POST",
        body: JSON.stringify(restForm),
      });
      const created = res.restaurant;
      setRestaurants((prev) => [...prev, created]);
      setSelectedId(created.restaurant_id);
      setRestForm({ name: "", address: "", cuisine: "" });
    } catch (err) {
      setError(err.message);
    }
  }

  async function handleToggleOpen(rest) {
    try {
      const res = await apiFetch(`/api/restaurants/${rest.restaurant_id}`, {
        method: "PATCH",
        body: JSON.stringify({ is_open: rest.is_open === false }),
      });
      setRestaurants((prev) =>
        prev.map((r) => (r.restaurant_id === rest.restaurant_id ? res.restaurant : r))
      );
    } catch (err) {
      setError(err.message);
    }
  }

  async function handleAddItem(e) {
    e.preventDefault();
    if (!selectedId) return;
    setError("");
    try {
      const res = await apiFetch(`/api/restaurants/${selectedId}/menu`, {
        method: "POST",
        body: JSON.stringify({
          name: itemForm.name,
          price: Number(itemForm.price),
          category: itemForm.category,
        }),
      });
      setMenuItems((prev) => [...prev, res.item]);
      setItemForm({ name: "", price: "", category: "Main Course" });
    } catch (err) {
      setError(err.message);
    }
  }

  async function handleToggleItem(item) {
    try {
      const res = await apiFetch(`/api/restaurants/${selectedId}/menu/${item.item_id}`, {
        method: "PATCH",
        body: JSON.stringify({ available: !item.available }),
      });
      setMenuItems((prev) =>
        prev.map((i) => (i.item_id === item.item_id ? res.item : i))
      );
    } catch (err) {
      setError(err.message);
    }
  }

  async function handleDeleteItem(itemId) {
    try {
      await apiFetch(`/api/restaurants/${selectedId}/menu/${itemId}`, {
        method: "DELETE",
      });
      setMenuItems((prev) => prev.filter((i) => i.item_id !== itemId));
    } catch (err) {
      setError(err.message);
    }
  }

  async function handleMarkPreparing(orderId) {
    try {
      const res = await apiFetch(`/api/orders/${orderId}/status`, {
        method: "PATCH",
        body: JSON.stringify({ status: "PREPARING" }),
      });
      setOrders((prev) =>
        prev.map((o) => (o.order_id === orderId ? res.order : o))
      );
    } catch (err) {
      setError(err.message);
    }
  }

  if (loading) {
    return <p className="py-10 text-center text-sm text-gray-500">Loading dashboard...</p>;
  }

  return (
    <div className="space-y-8">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Restaurant Dashboard</h1>
          <p className="text-sm text-gray-500">Manage your restaurant, menu items, and incoming orders.</p>
        </div>
        <button
          type="button"
          onClick={loadDashboard}
          className="rounded border border-gray-300 bg-white px-3 py-1.5 text-xs font-medium text-gray-700 hover:bg-gray-50"
        >
          Refresh
        </button>
      </div>

      {error && <p className="rounded bg-red-50 px-3 py-2 text-sm text-red-600">{error}</p>}

      <section className="rounded-lg border border-gray-200 bg-white p-5">
        <h2 className="text-lg font-semibold text-gray-900">Your Restaurants</h2>

        {restaurants.length > 0 && (
          <div className="mt-3 grid gap-3 sm:grid-cols-2">
            {restaurants.map((r) => (
              <div
                key={r.restaurant_id}
                onClick={() => setSelectedId(r.restaurant_id)}
                className={`cursor-pointer rounded-lg border p-4 ${
                  selectedId === r.restaurant_id ? "border-orange-500 bg-orange-50" : "border-gray-200"
                }`}
              >
                <div className="flex items-center justify-between">
                  <span className="font-semibold text-gray-900">{r.name}</span>
                  <button
                    type="button"
                    onClick={(e) => {
                      e.stopPropagation();
                      handleToggleOpen(r);
                    }}
                    className={`rounded px-2 py-0.5 text-xs ${
                      r.is_open !== false ? "bg-green-100 text-green-700" : "bg-gray-200 text-gray-600"
                    }`}
                  >
                    {r.is_open !== false ? "Open" : "Closed"}
                  </button>
                </div>
                <p className="mt-1 text-xs text-gray-500">{r.address}</p>
              </div>
            ))}
          </div>
        )}

        <form onSubmit={handleCreateRestaurant} className="mt-4 grid gap-3 border-t border-gray-100 pt-4 sm:grid-cols-4">
          <input
            type="text"
            required
            placeholder="Restaurant name"
            value={restForm.name}
            onChange={(e) => setRestForm({ ...restForm, name: e.target.value })}
            className="rounded border border-gray-300 px-3 py-2 text-sm"
          />
          <input
            type="text"
            required
            placeholder="Address"
            value={restForm.address}
            onChange={(e) => setRestForm({ ...restForm, address: e.target.value })}
            className="rounded border border-gray-300 px-3 py-2 text-sm"
          />
          <input
            type="text"
            placeholder="Cuisine (e.g. Indian)"
            value={restForm.cuisine}
            onChange={(e) => setRestForm({ ...restForm, cuisine: e.target.value })}
            className="rounded border border-gray-300 px-3 py-2 text-sm"
          />
          <button
            type="submit"
            className="rounded bg-orange-600 px-4 py-2 text-sm font-medium text-white hover:bg-orange-700"
          >
            Add Restaurant
          </button>
        </form>
      </section>

      {selectedId && (
        <section className="rounded-lg border border-gray-200 bg-white p-5">
          <h2 className="text-lg font-semibold text-gray-900">Menu Items</h2>

          <form onSubmit={handleAddItem} className="mt-3 grid gap-3 sm:grid-cols-4">
            <input
              type="text"
              required
              placeholder="Dish name"
              value={itemForm.name}
              onChange={(e) => setItemForm({ ...itemForm, name: e.target.value })}
              className="rounded border border-gray-300 px-3 py-2 text-sm"
            />
            <input
              type="number"
              required
              min="1"
              step="0.01"
              placeholder="Price"
              value={itemForm.price}
              onChange={(e) => setItemForm({ ...itemForm, price: e.target.value })}
              className="rounded border border-gray-300 px-3 py-2 text-sm"
            />
            <input
              type="text"
              placeholder="Category"
              value={itemForm.category}
              onChange={(e) => setItemForm({ ...itemForm, category: e.target.value })}
              className="rounded border border-gray-300 px-3 py-2 text-sm"
            />
            <button
              type="submit"
              className="rounded bg-orange-600 px-4 py-2 text-sm font-medium text-white hover:bg-orange-700"
            >
              Add Dish
            </button>
          </form>

          <div className="mt-4 divide-y divide-gray-100">
            {menuItems.length === 0 && (
              <p className="py-4 text-sm text-gray-500">No dishes yet for this restaurant.</p>
            )}
            {menuItems.map((item) => (
              <div key={item.item_id} className="flex items-center justify-between py-3">
                <div>
                  <p className="font-medium text-gray-900">{item.name}</p>
                  <p className="text-xs text-gray-500">
                    {item.category} • ₹{Number(item.price).toFixed(2)}
                  </p>
                </div>
                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={() => handleToggleItem(item)}
                    className={`rounded px-2.5 py-1 text-xs font-medium ${
                      item.available ? "bg-green-100 text-green-700" : "bg-gray-100 text-gray-600"
                    }`}
                  >
                    {item.available ? "Available" : "Sold Out"}
                  </button>
                  <button
                    type="button"
                    onClick={() => handleDeleteItem(item.item_id)}
                    className="rounded border border-red-200 px-2.5 py-1 text-xs text-red-600 hover:bg-red-50"
                  >
                    Delete
                  </button>
                </div>
              </div>
            ))}
          </div>
        </section>
      )}

      <section className="rounded-lg border border-gray-200 bg-white p-5">
        <h2 className="text-lg font-semibold text-gray-900">Incoming Orders</h2>

        {orders.length === 0 ? (
          <p className="mt-3 text-sm text-gray-500">No orders yet.</p>
        ) : (
          <div className="mt-3 space-y-3">
            {orders.map((order) => (
              <div key={order.order_id} className="flex flex-wrap items-center justify-between gap-3 rounded border border-gray-200 p-4">
                <div>
                  <p className="text-xs text-gray-400">
                    #{order.order_id.slice(0, 8)} • {order.restaurant_name}
                  </p>
                  <p className="text-sm font-semibold text-gray-900">
                    {order.customer_name || "Customer"} — ₹{Number(order.total).toFixed(2)}
                  </p>
                  <p className="text-xs text-gray-500">
                    {(order.items || []).map((i) => `${i.quantity}x ${i.name}`).join(", ")}
                  </p>
                </div>

                <div className="flex items-center gap-2">
                  <span className="rounded bg-orange-50 px-2.5 py-1 text-xs font-semibold text-orange-700">
                    {order.status}
                  </span>
                  {order.status === "PLACED" && (
                    <button
                      type="button"
                      onClick={() => handleMarkPreparing(order.order_id)}
                      className="rounded bg-orange-600 px-3 py-1.5 text-xs font-medium text-white hover:bg-orange-700"
                    >
                      Mark Preparing
                    </button>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
