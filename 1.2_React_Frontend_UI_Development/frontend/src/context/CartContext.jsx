import { createContext, useContext, useEffect, useState } from "react";

const CART_KEY = "cart";
const CartContext = createContext(null);

function loadCart() {
  try {
    const raw = localStorage.getItem(CART_KEY);
    return raw ? JSON.parse(raw) : { restaurantId: null, restaurantName: "", items: [] };
  } catch {
    return { restaurantId: null, restaurantName: "", items: [] };
  }
}

export function CartProvider({ children }) {
  const [cart, setCart] = useState(loadCart);

  useEffect(() => {
    localStorage.setItem(CART_KEY, JSON.stringify(cart));
  }, [cart]);

  function addItem(restaurant, item) {
    setCart((prev) => {
      if (prev.restaurantId && prev.restaurantId !== restaurant.restaurant_id && prev.items.length > 0) {
        return {
          restaurantId: restaurant.restaurant_id,
          restaurantName: restaurant.name,
          items: [{ ...item, price: Number(item.price), quantity: 1 }],
        };
      }

      const found = prev.items.find((i) => i.item_id === item.item_id);
      const items = found
        ? prev.items.map((i) => (i.item_id === item.item_id ? { ...i, quantity: i.quantity + 1 } : i))
        : [...prev.items, { ...item, price: Number(item.price), quantity: 1 }];

      return {
        restaurantId: restaurant.restaurant_id,
        restaurantName: restaurant.name,
        items,
      };
    });
  }

  function updateQuantity(itemId, change) {
    setCart((prev) => {
      const items = prev.items
        .map((i) => (i.item_id === itemId ? { ...i, quantity: i.quantity + change } : i))
        .filter((i) => i.quantity > 0);
      if (items.length === 0) {
        return { restaurantId: null, restaurantName: "", items: [] };
      }
      return { ...prev, items };
    });
  }

  function clearCart() {
    setCart({ restaurantId: null, restaurantName: "", items: [] });
  }

  const itemCount = cart.items.reduce((sum, i) => sum + i.quantity, 0);
  const total = cart.items.reduce((sum, i) => sum + i.price * i.quantity, 0);

  return (
    <CartContext.Provider value={{ cart, itemCount, total, addItem, updateQuantity, clearCart }}>
      {children}
    </CartContext.Provider>
  );
}

export function useCart() {
  return useContext(CartContext);
}
