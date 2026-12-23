import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useCart } from "../context/CartContext";

export default function Navbar() {
  const { user, logout } = useAuth();
  const { itemCount } = useCart();
  const navigate = useNavigate();

  function handleLogout() {
    logout();
    navigate("/login");
  }

  return (
    <nav className="border-b border-gray-200 bg-white">
      <div className="mx-auto flex max-w-5xl items-center justify-between px-4 py-3">
        <Link to="/" className="text-lg font-bold text-orange-600">
          FoodDelivery
        </Link>

        <div className="flex items-center gap-4 text-sm">
          <Link to="/" className="text-gray-700 hover:text-orange-600">
            Restaurants
          </Link>

          {user?.role === "customer" && (
            <>
              <Link to="/orders" className="text-gray-700 hover:text-orange-600">
                My Orders
              </Link>
              <Link to="/cart" className="font-medium text-gray-800 hover:text-orange-600">
                Cart ({itemCount})
              </Link>
            </>
          )}

          {user?.role === "restaurant" && (
            <Link to="/restaurant/dashboard" className="text-gray-700 hover:text-orange-600">
              Dashboard
            </Link>
          )}

          {user?.role === "delivery" && (
            <Link to="/delivery/dashboard" className="text-gray-700 hover:text-orange-600">
              Deliveries
            </Link>
          )}

          {user ? (
            <div className="flex items-center gap-3 border-l border-gray-200 pl-3">
              <span className="text-xs text-gray-500">
                {user.name} ({user.role})
              </span>
              <button
                type="button"
                onClick={handleLogout}
                className="rounded bg-gray-100 px-3 py-1 text-gray-700 hover:bg-gray-200"
              >
                Logout
              </button>
            </div>
          ) : (
            <div className="flex items-center gap-2">
              <Link to="/login" className="px-3 py-1 text-gray-700 hover:text-orange-600">
                Login
              </Link>
              <Link to="/signup" className="rounded bg-orange-600 px-3 py-1 text-white hover:bg-orange-700">
                Sign Up
              </Link>
            </div>
          )}
        </div>
      </div>
    </nav>
  );
}
