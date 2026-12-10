import { Navigate, Route, Routes } from "react-router-dom";
import AppLayout from "./components/layout/AppLayout";
import AuthLayout from "./features/auth/AuthLayout";
import SignInPage from "./features/auth/components/SignInPage";
import SignUpPage from "./features/auth/components/SignUpPage";
import PlaceholderPage from "./components/PlaceholderPage";
import ProductListingPage from "./features/product/components/ProductListingPage";
import InventoryLayout from "./features/inventory/InventoryLayout";
import InventoryHistoryPage from "./features/inventory/components/InventoryHistoryPage";
import InventoryListingPage from "./features/inventory/components/InventoryListingPage";
import SalesLayout from "./features/sales/SalesLayout";
import SalesHistoryPage from "./features/sales/components/SalesHistoryPage";
import SalesRecordingPage from "./features/sales/components/SalesRecordingPage";
import SaleDetailPage from "./features/sales/components/SaleDetailPage";
import SalesTransactionPage from "./features/sales/components/SalesTransactionPage";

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
        <Route
          path="/inventory"
          element={<InventoryLayout />}
        >
            <Route index element={<Navigate to="listing" replace />} />
            <Route path="listing" element={<InventoryListingPage />} />
            <Route path="history" element={<InventoryHistoryPage />} />
        </Route>
        {/* Sales */}
        <Route
          path="/sales"
          element={<SalesLayout />}
        >
            <Route index element={<Navigate to="history" replace />} />
            <Route path="recording" element={<SalesRecordingPage/>} />
            <Route path="history" element={<SalesHistoryPage/>} />
        </Route>
        <Route path="/sales/history/:saleId" element={<SaleDetailPage />} />
        <Route path="/sales/recording/new" element={<SalesTransactionPage />} />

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
