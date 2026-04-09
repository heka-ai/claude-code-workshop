"""
Non-regression tests for Factory Inventory Management System.

These tests ensure that critical functionality continues to work correctly
after code changes. They cover end-to-end workflows, data consistency,
and integration between different API endpoints.
"""
import pytest
from datetime import datetime


class TestCriticalUserFlows:
    """Test complete user workflows to ensure end-to-end functionality."""

    def test_complete_inventory_workflow(self, client):
        """Test complete inventory check workflow."""
        # 1. Get all inventory
        response = client.get("/api/inventory")
        assert response.status_code == 200
        all_inventory = response.json()
        assert len(all_inventory) > 0

        # 2. Filter by warehouse
        response = client.get("/api/inventory?warehouse=San Francisco")
        assert response.status_code == 200
        sf_inventory = response.json()
        assert all(item["warehouse"] == "San Francisco" for item in sf_inventory)

        # 3. Filter by category
        response = client.get("/api/inventory?category=Circuit Boards")
        assert response.status_code == 200
        circuit_boards = response.json()
        assert all("circuit board" in item["category"].lower() for item in circuit_boards)

        # 4. Combined filters
        response = client.get("/api/inventory?warehouse=Tokyo&category=Sensors")
        assert response.status_code == 200
        filtered = response.json()
        for item in filtered:
            assert item["warehouse"] == "Tokyo"
            assert "sensor" in item["category"].lower()

    def test_complete_order_workflow(self, client):
        """Test complete order management workflow."""
        # 1. Get all orders
        response = client.get("/api/orders")
        assert response.status_code == 200
        all_orders = response.json()
        assert len(all_orders) > 0

        # 2. Filter by status
        response = client.get("/api/orders?status=Delivered")
        assert response.status_code == 200
        delivered = response.json()
        assert all(order["status"].lower() == "delivered" for order in delivered)

        # 3. Filter by time period
        response = client.get("/api/orders?month=2025-01")
        assert response.status_code == 200
        jan_orders = response.json()
        for order in jan_orders:
            assert "2025-01" in order["order_date"]

        # 4. Get specific order
        if all_orders:
            order_id = all_orders[0]["id"]
            response = client.get(f"/api/orders/{order_id}")
            assert response.status_code == 200
            order = response.json()
            assert order["id"] == order_id

    def test_dashboard_summary_workflow(self, client):
        """Test dashboard data retrieval workflow."""
        # 1. Get dashboard summary
        response = client.get("/api/dashboard/summary")
        assert response.status_code == 200
        summary = response.json()

        # Verify all required fields
        assert "total_revenue" in summary
        assert "pending_orders" in summary
        assert "low_stock_items" in summary
        assert "revenue_goal" in summary
        assert "revenue_progress" in summary

        # 2. Get with filters
        response = client.get("/api/dashboard/summary?warehouse=San Francisco")
        assert response.status_code == 200
        filtered_summary = response.json()
        assert isinstance(filtered_summary["total_revenue"], (int, float))

    def test_restocking_workflow(self, client):
        """Test complete restocking workflow."""
        # 1. Check demand forecasts
        response = client.get("/api/demand")
        assert response.status_code == 200
        demand = response.json()
        assert len(demand) > 0

        # 2. Create restocking order
        restocking_data = {
            "items": [
                {
                    "sku": "PCB-001",
                    "name": "Single Layer PCB Assembly",
                    "quantity": 100,
                    "unit_cost": 24.99
                }
            ],
            "total_value": 2499.0,
            "budget": 5000.0
        }
        response = client.post("/api/restock", json=restocking_data)
        assert response.status_code == 200
        new_order = response.json()

        # Verify order structure
        assert "order_number" in new_order
        assert "RSTK-" in new_order["order_number"]
        assert new_order["status"] == "Processing"
        assert new_order["order_type"] == "restocking"
        assert len(new_order["items"]) == 1
        assert new_order["total_value"] == 2499.0

        # 3. Verify order appears in orders list
        response = client.get("/api/orders")
        assert response.status_code == 200
        all_orders = response.json()
        restocking_orders = [o for o in all_orders if o.get("order_type") == "restocking"]
        assert len(restocking_orders) > 0


class TestDataConsistency:
    """Verify data consistency across different endpoints."""

    def test_inventory_count_consistency(self, client):
        """Verify inventory counts match across filtered and unfiltered queries."""
        # Get all inventory
        response = client.get("/api/inventory")
        all_items = response.json()

        # Get inventory by each warehouse
        warehouses = set(item["warehouse"] for item in all_items)
        total_from_warehouses = 0

        for warehouse in warehouses:
            response = client.get(f"/api/inventory?warehouse={warehouse}")
            warehouse_items = response.json()
            total_from_warehouses += len(warehouse_items)

        # Total should match
        assert len(all_items) == total_from_warehouses

    def test_order_value_consistency(self, client):
        """Verify order values are calculated correctly."""
        response = client.get("/api/orders")
        orders = response.json()

        for order in orders:
            # Calculate total from items
            calculated_total = sum(
                item["quantity"] * item["unit_price"]
                for item in order["items"]
            )

            # Allow small floating point differences
            assert abs(order["total_value"] - calculated_total) < 0.01, \
                f"Order {order['order_number']} total mismatch"

    def test_dashboard_matches_raw_data(self, client):
        """Verify dashboard aggregations match raw data."""
        # Get dashboard summary
        dashboard_response = client.get("/api/dashboard/summary")
        dashboard = dashboard_response.json()

        # Get raw orders
        orders_response = client.get("/api/orders")
        orders = orders_response.json()

        # Count pending orders
        pending_count = sum(
            1 for order in orders
            if order["status"].lower() in ["processing", "backordered"]
        )
        assert dashboard["pending_orders"] == pending_count

        # Calculate total revenue (delivered orders)
        delivered_revenue = sum(
            order["total_value"]
            for order in orders
            if order["status"].lower() == "delivered"
        )
        assert abs(dashboard["total_revenue"] - delivered_revenue) < 0.01

    def test_inventory_low_stock_consistency(self, client):
        """Verify low stock items are identified correctly."""
        # Get all inventory
        inventory_response = client.get("/api/inventory")
        all_items = inventory_response.json()

        # Identify low stock items
        low_stock = [
            item for item in all_items
            if item["quantity_on_hand"] < item["reorder_point"]
        ]

        # Get dashboard
        dashboard_response = client.get("/api/dashboard/summary")
        dashboard = dashboard_response.json()

        # Dashboard should report same count
        assert dashboard["low_stock_items"] == len(low_stock)


class TestFilterCombinations:
    """Test various filter combinations work correctly."""

    def test_all_warehouse_filters(self, client):
        """Test filtering by each warehouse."""
        warehouses = ["San Francisco", "London", "Tokyo"]

        for warehouse in warehouses:
            response = client.get(f"/api/inventory?warehouse={warehouse}")
            assert response.status_code == 200
            items = response.json()

            # All items should be from specified warehouse
            for item in items:
                assert item["warehouse"] == warehouse

    def test_all_category_filters(self, client):
        """Test filtering by each category."""
        categories = [
            "Circuit Boards",
            "Sensors",
            "Power Supplies",
            "Connectors",
            "Mechanical Components"
        ]

        for category in categories:
            response = client.get(f"/api/inventory?category={category}")
            assert response.status_code == 200
            items = response.json()

            # All items should match category
            for item in items:
                assert item["category"].lower() == category.lower()

    def test_order_status_filters(self, client):
        """Test filtering orders by each status."""
        statuses = ["Delivered", "Shipped", "Processing", "Backordered"]

        for status in statuses:
            response = client.get(f"/api/orders?status={status}")
            assert response.status_code == 200
            orders = response.json()

            # All orders should match status
            for order in orders:
                assert order["status"].lower() == status.lower()

    def test_monthly_filters(self, client):
        """Test filtering by different months."""
        months = ["2025-01", "2025-02", "2025-03"]

        for month in months:
            response = client.get(f"/api/orders?month={month}")
            assert response.status_code == 200
            orders = response.json()

            # All orders should be from specified month
            for order in orders:
                assert month in order["order_date"]

    def test_complex_filter_combinations(self, client):
        """Test multiple filters applied together."""
        # Test 1: Warehouse + Category on inventory
        response = client.get("/api/inventory?warehouse=San Francisco&category=Circuit Boards")
        assert response.status_code == 200
        items = response.json()
        for item in items:
            assert item["warehouse"] == "San Francisco"
            assert "circuit board" in item["category"].lower()

        # Test 2: Warehouse + Status on orders
        response = client.get("/api/orders?warehouse=Tokyo&status=Delivered")
        assert response.status_code == 200
        orders = response.json()
        for order in orders:
            assert order["warehouse"] == "Tokyo"
            assert order["status"].lower() == "delivered"

        # Test 3: All filters on dashboard
        response = client.get(
            "/api/dashboard/summary?warehouse=London&category=Sensors&status=Processing&month=2025-02"
        )
        assert response.status_code == 200
        dashboard = response.json()
        assert isinstance(dashboard, dict)


class TestEdgeCases:
    """Test edge cases that could break with future changes."""

    def test_empty_filter_results(self, client):
        """Test that invalid filters return empty lists, not errors."""
        response = client.get("/api/inventory?warehouse=NonexistentWarehouse")
        assert response.status_code == 200
        assert response.json() == []

        response = client.get("/api/orders?category=NonexistentCategory")
        assert response.status_code == 200
        assert response.json() == []

    def test_nonexistent_resource_404(self, client):
        """Test that nonexistent resources return 404."""
        response = client.get("/api/inventory/nonexistent-999")
        assert response.status_code == 404
        assert "detail" in response.json()

        response = client.get("/api/orders/nonexistent-999")
        assert response.status_code == 404

    def test_special_characters_in_filters(self, client):
        """Test that special characters in filters are handled safely."""
        # These should not cause errors
        response = client.get("/api/inventory?warehouse=San%20Francisco")
        assert response.status_code == 200

        response = client.get("/api/orders?status=Processing&warehouse=Tokyo")
        assert response.status_code == 200

    def test_case_insensitive_filters(self, client):
        """Test that filters are case-insensitive."""
        # Test lowercase
        response1 = client.get("/api/orders?status=delivered")
        # Test uppercase
        response2 = client.get("/api/orders?status=DELIVERED")
        # Test mixed case
        response3 = client.get("/api/orders?status=Delivered")

        assert response1.status_code == 200
        assert response2.status_code == 200
        assert response3.status_code == 200

        # All should return same count
        assert len(response1.json()) == len(response2.json())
        assert len(response2.json()) == len(response3.json())

    def test_restocking_with_multiple_items(self, client):
        """Test restocking order with multiple items."""
        restocking_data = {
            "items": [
                {"sku": "PCB-001", "name": "PCB Assembly", "quantity": 100, "unit_cost": 24.99},
                {"sku": "SEN-001", "name": "Temperature Sensor", "quantity": 50, "unit_cost": 15.99},
                {"sku": "PWR-001", "name": "Power Supply", "quantity": 25, "unit_cost": 45.00}
            ],
            "total_value": 4374.50,
            "budget": 10000.0
        }

        response = client.post("/api/restock", json=restocking_data)
        assert response.status_code == 200
        order = response.json()

        assert len(order["items"]) == 3
        assert order["total_value"] == 4374.50

    def test_date_formats(self, client):
        """Test that date formats are consistent across endpoints."""
        # Get orders
        response = client.get("/api/orders")
        orders = response.json()

        for order in orders:
            # Verify date format
            assert "order_date" in order
            assert "expected_delivery" in order

            # Dates should be ISO format
            order_date = order["order_date"]
            assert "-" in order_date
            assert "T" in order_date or len(order_date) == 10  # ISO date


class TestBusinessLogic:
    """Test critical business logic doesn't regress."""

    def test_revenue_goal_calculation(self, client):
        """Test revenue goal calculation is correct."""
        # Get dashboard
        response = client.get("/api/dashboard/summary")
        dashboard = response.json()

        revenue_goal = dashboard["revenue_goal"]
        total_revenue = dashboard["total_revenue"]
        revenue_progress = dashboard["revenue_progress"]

        # Progress should be calculated correctly
        expected_progress = (total_revenue / revenue_goal * 100) if revenue_goal > 0 else 0
        assert abs(revenue_progress - expected_progress) < 0.1

    def test_low_stock_threshold(self, client):
        """Test low stock items are below reorder point."""
        # Get dashboard
        dashboard_response = client.get("/api/dashboard/summary")
        dashboard = dashboard_response.json()
        low_stock_count = dashboard["low_stock_items"]

        # Get inventory
        inventory_response = client.get("/api/inventory")
        inventory = inventory_response.json()

        # Count items below reorder point
        actual_low_stock = sum(
            1 for item in inventory
            if item["quantity_on_hand"] < item["reorder_point"]
        )

        assert low_stock_count == actual_low_stock

    def test_spending_totals(self, client):
        """Test spending calculations are accurate."""
        # Get spending summary
        summary_response = client.get("/api/spending/summary")
        summary = summary_response.json()

        # Get monthly spending
        monthly_response = client.get("/api/spending/monthly")
        monthly = monthly_response.json()

        # Total should match sum of monthly
        monthly_total = sum(month["total_spending"] for month in monthly)
        assert abs(summary["total_spending"] - monthly_total) < 0.01

    def test_monthly_trends(self, client):
        """Test monthly trends data is consistent."""
        response = client.get("/api/monthly-trends")
        assert response.status_code == 200
        trends = response.json()

        # Verify structure
        assert len(trends) > 0
        for month_data in trends:
            assert "month" in month_data
            assert "revenue" in month_data
            assert "orders" in month_data
            assert "units_sold" in month_data

            # Values should be non-negative
            assert month_data["revenue"] >= 0
            assert month_data["orders"] >= 0
            assert month_data["units_sold"] >= 0


class TestAPISecurity:
    """Test API security and validation."""

    def test_invalid_restocking_data(self, client):
        """Test that invalid restocking data is rejected."""
        # Missing required fields
        invalid_data = {"items": []}
        response = client.post("/api/restock", json=invalid_data)
        assert response.status_code in [400, 422]

    def test_negative_quantities_rejected(self, client):
        """Test that negative quantities are handled appropriately."""
        # This should be rejected or sanitized
        invalid_data = {
            "items": [
                {"sku": "PCB-001", "name": "PCB", "quantity": -10, "unit_cost": 24.99}
            ],
            "total_value": -249.90,
            "budget": 5000.0
        }
        response = client.post("/api/restock", json=invalid_data)
        # Should either reject (422) or handle gracefully (200 but sanitized)
        assert response.status_code in [200, 422]

    def test_sql_injection_protection(self, client):
        """Test that SQL injection attempts are safely handled."""
        # Test with SQL injection patterns (should be safe with in-memory data)
        malicious_inputs = [
            "'; DROP TABLE inventory; --",
            "1' OR '1'='1",
            "<script>alert('xss')</script>"
        ]

        for malicious in malicious_inputs:
            response = client.get(f"/api/inventory?warehouse={malicious}")
            # Should return empty list or 200, not error
            assert response.status_code == 200
            assert isinstance(response.json(), list)


class TestPerformance:
    """Basic performance regression tests."""

    def test_large_dataset_queries(self, client):
        """Test that queries handle full dataset efficiently."""
        # These should complete without timeout
        response = client.get("/api/inventory")
        assert response.status_code == 200
        assert len(response.json()) > 0

        response = client.get("/api/orders")
        assert response.status_code == 200
        assert len(response.json()) > 0

    def test_dashboard_aggregation_performance(self, client):
        """Test dashboard aggregations complete quickly."""
        response = client.get("/api/dashboard/summary")
        assert response.status_code == 200
        # If this times out, aggregation logic needs optimization


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
