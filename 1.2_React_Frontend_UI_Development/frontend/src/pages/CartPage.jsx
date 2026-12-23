import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { apiFetch } from "../api/client";
import { useAuth } from "../context/AuthContext";
import { useCart } from "../context/CartContext";

export default function CartPage() {
  const { user } = useAuth();
  const { cart, total, updateQuantity, clearCart } = useCart();
  const navigate = useNavigate();
  const [address, setAddress] = useState(user?.address || "");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleOrder(e) {
    e.preventDefault();
    if (!cart.restaurantId || cart.items.length === 0) return;
    setError("");
    setLoading(true);
    try {
      await apiFetch("/api/orders", {
        method: "POST",
        body: JSON.stringify({
          restaurant_id: cart.restaurantId,
          delivery_address: address.trim(),
          items: cart.items,
          total: Number(total.toFixed(2)),
        }),
      });
      clearCart();
      navigate("/orders");
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  if (cart.items.length === 0) {
    return (
      <div className="mx-auto mt-10 max-w-md rounded-lg border border-gray-200 bg-white p-8 text-center">
        <p className="text-gray-600">Your cart is empty.</p>
        <Link to="/" className="mt-4 inline-block rounded bg-orange-600 px-4 py-2 text-sm text-white">
          Browse Restaurants
        </Link>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-2xl space-y-5">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Your Cart</h1>
          <p className="text-sm text-gray-500">{cart.restaurantName}</p>
        </div>
        <button type="button" onClick={clearCart} className="text-xs text-red-600 hover:underline">
          Clear Cart
        </button>
      </div>

      {error && <p className="rounded bg-red-50 px-3 py-2 text-sm text-red-600">{error}</p>}

      <div className="divide-y divide-gray-200 rounded-lg border border-gray-200 bg-white">
        {cart.items.map((item) => (
          <div key={item.item_id} className="flex items-center justify-between p-4">
            <div>
              <p className="font-medium text-gray-900">{item.name}</p>
              <p className="text-sm text-gray-500">₹{item.price.toFixed(2)}</p>
            </div>
            <div className="flex items-center gap-3">
              <button
                type="button"
                onClick={() => updateQuantity(item.item_id, -1)}
                className="rounded border border-gray-300 px-2 py-0.5 text-sm"
              >
                -
              </button>
              <span className="text-sm font-medium">{item.quantity}</span>
              <button
                type="button"
                onClick={() => updateQuantity(item.item_id, 1)}
                className="rounded border border-gray-300 px-2 py-0.5 text-sm"
              >
                +
              </button>
              <span className="w-20 text-right text-sm font-semibold">
                ₹{(item.price * item.quantity).toFixed(2)}
              </span>
            </div>
          </div>
        ))}
      </div>

      <form onSubmit={handleOrder} className="space-y-4 rounded-lg border border-gray-200 bg-white p-5">
        <div>
          <label className="block text-sm font-medium text-gray-700">Delivery Address</label>
          <textarea
            rows={2}
            required
            value={address}
            onChange={(e) => setAddress(e.target.value)}
            placeholder="Enter delivery address"
            className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm"
          />
        </div>

        <div className="flex items-center justify-between border-t border-gray-100 pt-3 font-bold">
          <span>Total</span>
          <span>₹{total.toFixed(2)}</span>
        </div>

        <button
          type="submit"
          disabled={loading}
          className="w-full rounded bg-orange-600 py-2.5 text-sm font-medium text-white hover:bg-orange-700 disabled:opacity-60"
        >
          {loading ? "Placing order..." : "Place Order"}
        </button>
      </form>
    </div>
  );
}
