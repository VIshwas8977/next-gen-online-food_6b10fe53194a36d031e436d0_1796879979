import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { apiFetch } from "../api/client";

export default function RestaurantsPage() {
  const [restaurants, setRestaurants] = useState([]);
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    apiFetch("/api/restaurants")
      .then((res) => setRestaurants(res.restaurants || res.items || []))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  const filtered = restaurants.filter((r) =>
    (r.name || "").toLowerCase().includes(search.trim().toLowerCase())
  );

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Restaurants</h1>
          <p className="text-sm text-gray-500">Pick a restaurant to view its menu.</p>
        </div>
        <input
          type="text"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Search restaurants..."
          className="w-full rounded border border-gray-300 bg-white px-3 py-2 text-sm sm:w-64"
        />
      </div>

      {loading && <p className="text-sm text-gray-500">Loading restaurants...</p>}
      {!loading && error && <p className="text-sm text-red-600">{error}</p>}
      {!loading && !error && filtered.length === 0 && (
        <p className="text-sm text-gray-500">No restaurants available.</p>
      )}

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {filtered.map((r) => (
          <Link
            key={r.restaurant_id}
            to={`/restaurants/${r.restaurant_id}`}
            state={{ restaurant: r }}
            className="rounded-lg border border-gray-200 bg-white p-5 shadow-sm hover:border-orange-400"
          >
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-semibold text-gray-900">{r.name}</h2>
              <span
                className={`rounded px-2 py-0.5 text-xs ${
                  r.is_open !== false ? "bg-green-100 text-green-700" : "bg-gray-100 text-gray-500"
                }`}
              >
                {r.is_open !== false ? "Open" : "Closed"}
              </span>
            </div>
            <p className="mt-1 text-sm text-gray-500">{r.address || "No address listed"}</p>
            <p className="mt-3 text-xs font-medium text-orange-600">View Menu →</p>
          </Link>
        ))}
      </div>
    </div>
  );
}
