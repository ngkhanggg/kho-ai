import { Navigate, Route, Routes } from "react-router-dom";
import AppLayout from "./components/layout/AppLayout";
import AuthLayout from "./features/auth/AuthLayout";
import SignInPage from "./features/auth/SignInPage";
import SignUpPage from "./features/auth/SignUpPage";
import PlaceholderPage from "./components/PlaceholderPage";
import ProductListingPage from "./features/product-management/ProductListingPage";
import InventoryPage from "./features/inventory-management/InventoryPage";
import InventoryListing from "./features/inventory-management/InventoryListing";
import InventoryHistory from "./features/inventory-management/InventoryHistory";

export default function App() {
  return (
    <Routes>
      {/* Authentication Module */}
      <Route element={<AuthLayout />}>
        <Route path="signin" element={<SignInPage />} />
        <Route path="signup" element={<SignUpPage />} />
      </Route>

      {/* Main Features */}
      <Route element={<AppLayout />}>
        <Route
          path="/dashboard"
          element={<PlaceholderPage title="Dashboard" />}
        ></Route>
        <Route
          path="/recommendation"
          element={<PlaceholderPage title="Recommendations" />}
        ></Route>

        {/* Product */}
        <Route
          path="/products"
          element={<ProductListingPage title="Products" />}
        ></Route>

        {/* Inventory */}
        <Route path="/inventory" element={<InventoryPage title="Inventory" />}>
          <Route index element={<Navigate to="listing" replace />} />
          <Route path="listing" element={<InventoryListing />} />
          <Route path="history" element={<InventoryHistory />} />
        </Route>

        <Route
          path="/sales"
          element={<PlaceholderPage title="Sales" />}
        ></Route>
        <Route
          path="/account"
          element={<PlaceholderPage title="Account" />}
        ></Route>
        <Route
          path="/notifications"
          element={<PlaceholderPage title="Notifications" />}
        ></Route>
      </Route>
      <Route path="/" element={<Navigate to="/dashboard" />}></Route>
    </Routes>
  );
}
