import { useEffect, useState } from "react";
import { apiFetch } from "../api/client";

const STEPS = ["PLACED", "PREPARING", "PICKED_UP", "DELIVERED"];

export default function OrdersPage() {
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  function loadOrders() {
    setError("");
    apiFetch("/api/orders")
      .then((res) => setOrders(res.orders || []))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }

  useEffect(() => {
    loadOrders();
  }, []);

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">My Orders</h1>
        <button
          type="button"
          onClick={loadOrders}
          className="rounded border border-gray-300 bg-white px-3 py-1.5 text-xs font-medium text-gray-700 hover:bg-gray-50"
        >
          Refresh
        </button>
      </div>

      {loading && <p className="text-sm text-gray-500">Loading orders...</p>}
      {!loading && error && <p className="text-sm text-red-600">{error}</p>}
      {!loading && !error && orders.length === 0 && (
        <p className="text-sm text-gray-500">No orders placed yet.</p>
      )}

      <div className="space-y-4">
        {orders.map((order) => {
          const stepIndex = Math.max(0, STEPS.indexOf(order.status));
          return (
            <div key={order.order_id} className="rounded-lg border border-gray-200 bg-white p-5">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-xs text-gray-400">Order #{order.order_id.slice(0, 8)}</p>
                  <p className="font-semibold text-gray-900">Total: ₹{Number(order.total || 0).toFixed(2)}</p>
                </div>
                <span className="rounded bg-orange-50 px-2.5 py-1 text-xs font-semibold text-orange-700">
                  {order.status}
                </span>
              </div>

              <div className="mt-4 grid grid-cols-4 gap-2">
                {STEPS.map((step, idx) => (
                  <div key={step}>
                    <div className={`h-1.5 rounded ${idx <= stepIndex ? "bg-orange-600" : "bg-gray-200"}`} />
                    <p className="mt-1 text-[11px] text-gray-600">{step}</p>
                  </div>
                ))}
              </div>

              {Array.isArray(order.items) && order.items.length > 0 && (
                <ul className="mt-3 border-t border-gray-100 pt-2 text-xs text-gray-600">
                  {order.items.map((item, idx) => (
                    <li key={item.item_id || idx} className="flex justify-between py-0.5">
                      <span>
                        {item.quantity}x {item.name}
                      </span>
                      <span>₹{(Number(item.price) * Number(item.quantity)).toFixed(2)}</span>
                    </li>
                  ))}
                </ul>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
