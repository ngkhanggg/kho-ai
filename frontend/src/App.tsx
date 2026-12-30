import RequireAuth from "@/components/auth/RequireAuth";
import { Navigate, Route, Routes } from "react-router-dom";
import AppLayout from "@/components/layout/AppLayout";
import AuthLayout from "@/components/auth/AuthLayout";
import SignInPage from "@/pages/SignInPage";
import SignUpPage from "@/pages/SignUpPage";
import PlaceholderPage from "@/components/ui/PlaceholderPage";
import ProductListingPage from "@/pages/ProductListingPage";
import InventoryLayout from "@/components/inventory/InventoryLayout";
import InventoryHistoryPage from "@/pages/InventoryHistoryPage";
import InventoryListingPage from "@/pages/InventoryListingPage";
import RecommendationPage from "@/pages/RecommendationPage";
import SalesLayout from "@/components/sales/SalesLayout";
import SalesHistoryPage from "@/pages/SalesHistoryPage";
import SalesRecordingPage from "@/pages/SalesRecordingPage";
import SaleDetailPage from "@/pages/SaleDetailPage";
import SalesTransactionPage from "@/pages/SalesTransactionPage";

export default function App() {
  return (
    <Routes>
      {/* Authentication Module */}
      <Route element={<AuthLayout />}>
        <Route path="signin" element={<SignInPage />} />
        <Route path="signup" element={<SignUpPage />} />
      </Route>

      {/* Main Features */}
      <Route element={<RequireAuth />}>
        <Route element={<AppLayout />}>
          <Route
            path="/dashboard"
            element={<PlaceholderPage title="Dashboard" />}
          ></Route>
          <Route
            path="/recommendation"
            element={<RecommendationPage />}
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
              <Route index element={<Navigate to="recording" replace />} />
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
      </Route>
      <Route path="/" element={<Navigate to="/signin" />}></Route>
    </Routes>
  );
}
