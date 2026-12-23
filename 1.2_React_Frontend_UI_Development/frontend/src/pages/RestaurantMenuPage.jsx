import { useEffect, useState } from "react";
import { Link, useLocation, useParams } from "react-router-dom";
import { apiFetch } from "../api/client";
import { useAuth } from "../context/AuthContext";
import { useCart } from "../context/CartContext";

export default function RestaurantMenuPage() {
  const { restaurantId } = useParams();
  const location = useLocation();
  const { user } = useAuth();
  const { cart, itemCount, total, addItem } = useCart();

  const [restaurant, setRestaurant] = useState(location.state?.restaurant || null);
  const [items, setItems] = useState([]);
  const [category, setCategory] = useState("All");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    apiFetch(`/api/restaurants/${restaurantId}/menu`)
      .then((res) => {
        if (res.restaurant) setRestaurant(res.restaurant);
        setItems(res.items || res.menu || []);
      })
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, [restaurantId]);

  const categories = ["All", ...new Set(items.map((i) => i.category).filter(Boolean))];
  const visible = category === "All" ? items : items.filter((i) => i.category === category);
  const activeRestaurant = restaurant || { restaurant_id: restaurantId, name: "Menu" };

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <Link to="/" className="text-sm text-gray-500 hover:text-orange-600">
            ← Back to restaurants
          </Link>
          <h1 className="mt-1 text-2xl font-bold text-gray-900">{activeRestaurant.name}</h1>
          {activeRestaurant.address && (
            <p className="text-sm text-gray-500">{activeRestaurant.address}</p>
          )}
        </div>

        {user?.role === "customer" && itemCount > 0 && (
          <Link
            to="/cart"
            className="rounded bg-orange-600 px-4 py-2 text-sm font-medium text-white hover:bg-orange-700"
          >
            View Cart ({itemCount} • ₹{total.toFixed(2)})
          </Link>
        )}
      </div>

      {categories.length > 1 && (
        <div className="flex flex-wrap gap-2">
          {categories.map((cat) => (
            <button
              key={cat}
              type="button"
              onClick={() => setCategory(cat)}
              className={`rounded-full px-3 py-1 text-xs font-medium ${
                category === cat
                  ? "bg-orange-600 text-white"
                  : "border border-gray-200 bg-white text-gray-600"
              }`}
            >
              {cat}
            </button>
          ))}
        </div>
      )}

      {loading && <p className="text-sm text-gray-500">Loading menu...</p>}
      {!loading && error && <p className="text-sm text-red-600">{error}</p>}
      {!loading && !error && visible.length === 0 && (
        <p className="text-sm text-gray-500">No menu items found.</p>
      )}

      <div className="grid gap-4 sm:grid-cols-2">
        {visible.map((item) => {
          const available = item.available !== false;
          const qty =
            cart.restaurantId === restaurantId
              ? cart.items.find((c) => c.item_id === item.item_id)?.quantity || 0
              : 0;

          return (
            <div
              key={item.item_id}
              className="flex items-center justify-between rounded-lg border border-gray-200 bg-white p-4"
            >
              <div>
                <p className="text-xs text-gray-400">{item.category || "Item"}</p>
                <h3 className="font-semibold text-gray-900">{item.name}</h3>
                <p className="text-sm text-gray-700">₹{Number(item.price).toFixed(2)}</p>
              </div>

              {(!user || user.role === "customer") && (
                <button
                  type="button"
                  disabled={!available}
                  onClick={() => addItem(activeRestaurant, item)}
                  className="rounded border border-orange-500 px-3 py-1.5 text-xs font-medium text-orange-600 hover:bg-orange-50 disabled:border-gray-200 disabled:text-gray-400"
                >
                  {available ? (qty > 0 ? `Add (${qty})` : "Add") : "Unavailable"}
                </button>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
