import { useEffect, useState } from "react";
import { apiFetch } from "../api/client";

export default function DeliveryDashboardPage() {
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function loadDeliveries() {
    setError("");
    try {
      const res = await apiFetch("/api/orders");
      setOrders(res.orders || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadDeliveries();
  }, []);

  async function updateStatus(orderId, status) {
    setError("");
    try {
      const res = await apiFetch(`/api/orders/${orderId}/status`, {
        method: "PATCH",
        body: JSON.stringify({ status }),
      });
      setOrders((prev) =>
        prev.map((o) => (o.order_id === orderId ? res.order : o))
      );
    } catch (err) {
      setError(err.message);
    }
  }

  const active = orders.filter((o) => o.status !== "DELIVERED");
  const completed = orders.filter((o) => o.status === "DELIVERED");

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Delivery Partner Dashboard</h1>
          <p className="text-sm text-gray-500">Pick up ready orders and update delivery status.</p>
        </div>
        <button
          type="button"
          onClick={loadDeliveries}
          className="rounded border border-gray-300 bg-white px-3 py-1.5 text-xs font-medium text-gray-700 hover:bg-gray-50"
        >
          Refresh
        </button>
      </div>

      {error && <p className="rounded bg-red-50 px-3 py-2 text-sm text-red-600">{error}</p>}
      {loading && <p className="text-sm text-gray-500">Loading deliveries...</p>}

      {!loading && (
        <>
          <section className="space-y-3">
            <h2 className="text-lg font-semibold text-gray-900">Ready & Active ({active.length})</h2>
            {active.length === 0 && (
              <p className="rounded-lg border border-gray-200 bg-white p-6 text-sm text-gray-500">
                No active orders ready for pickup right now.
              </p>
            )}
            {active.map((order) => (
              <div
                key={order.order_id}
                className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-gray-200 bg-white p-4"
              >
                <div>
                  <p className="text-xs text-gray-400">
                    #{order.order_id.slice(0, 8)} • {order.restaurant_name}
                  </p>
                  <p className="font-semibold text-gray-900">
                    Deliver to: {order.delivery_address || "Address N/A"}
                  </p>
                  <p className="text-xs text-gray-500">
                    Total: ₹{Number(order.total).toFixed(2)} • Status: {order.status}
                  </p>
                </div>

                <div className="flex items-center gap-2">
                  {order.status === "PREPARING" && (
                    <button
                      type="button"
                      onClick={() => updateStatus(order.order_id, "PICKED_UP")}
                      className="rounded bg-orange-600 px-3 py-1.5 text-xs font-medium text-white hover:bg-orange-700"
                    >
                      Pick Up Order
                    </button>
                  )}
                  {order.status === "PICKED_UP" && (
                    <button
                      type="button"
                      onClick={() => updateStatus(order.order_id, "DELIVERED")}
                      className="rounded bg-green-600 px-3 py-1.5 text-xs font-medium text-white hover:bg-green-700"
                    >
                      Mark Delivered
                    </button>
                  )}
                </div>
              </div>
            ))}
          </section>

          <section className="space-y-3">
            <h2 className="text-lg font-semibold text-gray-900">Completed ({completed.length})</h2>
            {completed.length === 0 && (
              <p className="text-sm text-gray-500">No completed deliveries yet.</p>
            )}
            {completed.map((order) => (
              <div key={order.order_id} className="flex items-center justify-between rounded-lg border border-gray-200 bg-white p-4">
                <div>
                  <p className="text-xs text-gray-400">#{order.order_id.slice(0, 8)}</p>
                  <p className="text-sm font-medium text-gray-900">{order.delivery_address}</p>
                </div>
                <span className="rounded bg-green-100 px-2.5 py-1 text-xs font-semibold text-green-700">
                  DELIVERED
                </span>
              </div>
            ))}
          </section>
        </>
      )}
    </div>
  );
}
