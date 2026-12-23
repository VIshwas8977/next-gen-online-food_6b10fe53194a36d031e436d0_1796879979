import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import Navbar from "./components/Navbar";
import ProtectedRoute from "./components/ProtectedRoute";
import { AuthProvider } from "./context/AuthContext";
import { CartProvider } from "./context/CartContext";
import CartPage from "./pages/CartPage";
import DeliveryDashboardPage from "./pages/DeliveryDashboardPage";
import LoginPage from "./pages/LoginPage";
import OrdersPage from "./pages/OrdersPage";
import RestaurantDashboardPage from "./pages/RestaurantDashboardPage";
import RestaurantMenuPage from "./pages/RestaurantMenuPage";
import RestaurantsPage from "./pages/RestaurantsPage";
import SignupPage from "./pages/SignupPage";

export default function App() {
  return (
    <AuthProvider>
      <CartProvider>
        <BrowserRouter>
          <div className="min-h-screen bg-gray-50">
            <Navbar />
            <main className="mx-auto max-w-5xl px-4 py-6">
              <Routes>
                <Route path="/" element={<RestaurantsPage />} />
                <Route path="/restaurants/:restaurantId" element={<RestaurantMenuPage />} />
                <Route path="/login" element={<LoginPage />} />
                <Route path="/signup" element={<SignupPage />} />
                <Route
                  path="/cart"
                  element={
                    <ProtectedRoute allowedRoles={["customer"]}>
                      <CartPage />
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/orders"
                  element={
                    <ProtectedRoute allowedRoles={["customer"]}>
                      <OrdersPage />
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/restaurant/dashboard"
                  element={
                    <ProtectedRoute allowedRoles={["restaurant"]}>
                      <RestaurantDashboardPage />
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/delivery/dashboard"
                  element={
                    <ProtectedRoute allowedRoles={["delivery"]}>
                      <DeliveryDashboardPage />
                    </ProtectedRoute>
                  }
                />
                <Route path="*" element={<Navigate to="/" replace />} />
              </Routes>
            </main>
          </div>
        </BrowserRouter>
      </CartProvider>
    </AuthProvider>
  );
}
