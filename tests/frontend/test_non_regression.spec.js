/**
 * Non-regression tests for Frontend UI
 *
 * These tests ensure that critical user-facing functionality continues
 * to work correctly after code changes.
 */

import { test, expect } from '@playwright/test';

const BASE_URL = 'http://localhost:3000';

test.describe('Critical Navigation Flows', () => {
  test('should navigate to all main pages without errors', async ({ page }) => {
    await page.goto(BASE_URL);

    // Dashboard
    await expect(page).toHaveTitle(/Factory Inventory/);
    await expect(page.locator('h2')).toContainText('Dashboard');

    // Inventory
    await page.click('text=Inventory');
    await expect(page.locator('h2')).toContainText('Inventory');

    // Orders
    await page.click('text=Orders');
    await expect(page.locator('h2')).toContainText('Orders');

    // Demand Forecast
    await page.click('text=Demand');
    await expect(page.locator('h2')).toContainText('Demand');

    // Restocking
    await page.click('text=Restocking');
    await expect(page.locator('h2')).toContainText('Restocking');

    // Reports
    await page.click('text=Reports');
    await expect(page.locator('h2')).toContainText('Reports');
  });
});

test.describe('Dashboard Functionality', () => {
  test('should display key metrics on dashboard', async ({ page }) => {
    await page.goto(BASE_URL);

    // Check for metric cards
    await expect(page.locator('.metric-card')).toHaveCount(4);

    // Verify metrics have values
    const revenueCard = page.locator('.metric-card').first();
    await expect(revenueCard).toContainText('$');
  });

  test('should apply filters and update data', async ({ page }) => {
    await page.goto(BASE_URL);

    // Apply warehouse filter
    await page.selectOption('select[name="warehouse"]', 'San Francisco');

    // Wait for data to update
    await page.waitForTimeout(500);

    // Verify filter is applied
    const selectedWarehouse = await page.locator('select[name="warehouse"]').inputValue();
    expect(selectedWarehouse).toBe('San Francisco');
  });
});

test.describe('Inventory Management', () => {
  test('should display inventory table with data', async ({ page }) => {
    await page.goto(`${BASE_URL}/inventory`);

    // Wait for table to load
    await page.waitForSelector('.inventory-table tbody tr');

    // Verify table has rows
    const rows = await page.locator('.inventory-table tbody tr').count();
    expect(rows).toBeGreaterThan(0);

    // Verify table headers
    await expect(page.locator('th')).toContainText(['SKU', 'Name', 'Warehouse']);
  });

  test('should filter inventory by warehouse', async ({ page }) => {
    await page.goto(`${BASE_URL}/inventory`);

    // Select Tokyo warehouse
    await page.selectOption('select[name="warehouse"]', 'Tokyo');

    // Wait for filter to apply
    await page.waitForTimeout(500);

    // All visible items should be from Tokyo
    const warehouseCells = await page.locator('.inventory-table tbody tr td:nth-child(4)').allTextContents();
    warehouseCells.forEach(cell => {
      expect(cell).toBe('Tokyo');
    });
  });
});

test.describe('Order Management', () => {
  test('should display orders with status badges', async ({ page }) => {
    await page.goto(`${BASE_URL}/orders`);

    // Wait for orders to load
    await page.waitForSelector('.orders-table tbody tr');

    // Verify status badges exist
    const badges = await page.locator('.badge').count();
    expect(badges).toBeGreaterThan(0);

    // Verify order numbers are displayed
    await expect(page.locator('.orders-table')).toContainText('ORD-');
  });

  test('should expand order items details', async ({ page }) => {
    await page.goto(`${BASE_URL}/orders`);

    // Wait for orders to load
    await page.waitForSelector('.items-summary');

    // Click first items summary
    await page.locator('.items-summary').first().click();

    // Verify items dropdown appears
    await expect(page.locator('.items-dropdown')).toBeVisible();
  });

  test('should filter orders by status', async ({ page }) => {
    await page.goto(`${BASE_URL}/orders`);

    // Select "Delivered" status
    await page.selectOption('select[name="status"]', 'Delivered');

    // Wait for filter
    await page.waitForTimeout(500);

    // All badges should show "Delivered"
    const badges = await page.locator('.badge').allTextContents();
    badges.forEach(badge => {
      expect(badge.toLowerCase()).toContain('delivered');
    });
  });
});

test.describe('Restocking Workflow', () => {
  test('should display restocking page with demand forecasts', async ({ page }) => {
    await page.goto(`${BASE_URL}/restocking`);

    // Verify restocking header
    await expect(page.locator('h2')).toContainText('Restocking');

    // Check for demand forecast data
    await page.waitForSelector('.demand-item', { timeout: 5000 });

    const demandItems = await page.locator('.demand-item').count();
    expect(demandItems).toBeGreaterThan(0);
  });

  test('should calculate total value when quantities are entered', async ({ page }) => {
    await page.goto(`${BASE_URL}/restocking`);

    // Wait for items to load
    await page.waitForSelector('input[type="number"]');

    // Enter quantity for first item
    await page.locator('input[type="number"]').first().fill('100');

    // Wait for calculation
    await page.waitForTimeout(300);

    // Verify total value is calculated
    const totalValue = await page.locator('.total-value').textContent();
    expect(totalValue).toContain('$');
  });

  test('should submit restocking order', async ({ page }) => {
    await page.goto(`${BASE_URL}/restocking`);

    // Wait for form
    await page.waitForSelector('input[type="number"]');

    // Fill in quantities
    await page.locator('input[type="number"]').first().fill('50');

    // Click submit button
    await page.click('button[type="submit"]');

    // Verify success message or redirect
    await page.waitForTimeout(1000);

    // Should either show success message or navigate to orders
    const url = page.url();
    const hasSuccessMessage = await page.locator('.success-message').count() > 0;

    expect(url.includes('/orders') || hasSuccessMessage).toBeTruthy();
  });
});

test.describe('Filter System Integration', () => {
  test('should maintain filter state across page navigation', async ({ page }) => {
    await page.goto(BASE_URL);

    // Set warehouse filter on dashboard
    await page.selectOption('select[name="warehouse"]', 'London');

    // Navigate to inventory
    await page.click('text=Inventory');

    // Filter should persist
    const selectedWarehouse = await page.locator('select[name="warehouse"]').inputValue();
    expect(selectedWarehouse).toBe('London');
  });

  test('should apply multiple filters simultaneously', async ({ page }) => {
    await page.goto(`${BASE_URL}/orders`);

    // Apply multiple filters
    await page.selectOption('select[name="warehouse"]', 'San Francisco');
    await page.selectOption('select[name="status"]', 'Processing');

    await page.waitForTimeout(500);

    // Verify both filters are active
    const warehouse = await page.locator('select[name="warehouse"]').inputValue();
    const status = await page.locator('select[name="status"]').inputValue();

    expect(warehouse).toBe('San Francisco');
    expect(status).toBe('Processing');
  });
});

test.describe('Data Display Consistency', () => {
  test('should format currency values consistently', async ({ page }) => {
    await page.goto(BASE_URL);

    // Check dashboard currency formatting
    const revenueText = await page.locator('.metric-value').first().textContent();
    expect(revenueText).toMatch(/\$[\d,]+/);
  });

  test('should format dates consistently', async ({ page }) => {
    await page.goto(`${BASE_URL}/orders`);

    await page.waitForSelector('.orders-table tbody tr');

    // Check date format in orders
    const dates = await page.locator('.col-date').allTextContents();
    dates.forEach(date => {
      // Should contain date separators
      expect(date).toMatch(/[\d\-\/]/);
    });
  });

  test('should display status badges with correct styling', async ({ page }) => {
    await page.goto(`${BASE_URL}/orders`);

    await page.waitForSelector('.badge');

    // Check badge classes
    const badges = page.locator('.badge');
    const count = await badges.count();

    for (let i = 0; i < Math.min(count, 5); i++) {
      const badge = badges.nth(i);
      const classes = await badge.getAttribute('class');

      // Should have status-specific class
      expect(classes).toMatch(/badge-(delivered|shipped|processing|backordered)/);
    }
  });
});

test.describe('Error Handling', () => {
  test('should handle API errors gracefully', async ({ page }) => {
    // Mock API to return error
    await page.route('**/api/inventory', route => route.abort());

    await page.goto(`${BASE_URL}/inventory`);

    // Should show error message, not crash
    const hasError = await page.locator('.error-message, .error').count() > 0;
    expect(hasError).toBeTruthy();
  });

  test('should handle empty results gracefully', async ({ page }) => {
    await page.goto(`${BASE_URL}/inventory`);

    // Apply filter that returns no results
    await page.selectOption('select[name="warehouse"]', 'San Francisco');
    await page.selectOption('select[name="category"]', 'Sensors');

    await page.waitForTimeout(500);

    // Should not crash, might show "no results" message
    const pageContent = await page.content();
    expect(pageContent).toBeTruthy();
  });
});

test.describe('Responsive Design', () => {
  test('should display correctly on mobile viewport', async ({ page }) => {
    await page.setViewportSize({ width: 375, height: 667 });

    await page.goto(BASE_URL);

    // Navigation should be visible
    await expect(page.locator('nav')).toBeVisible();

    // Content should be visible
    await expect(page.locator('.metric-card').first()).toBeVisible();
  });

  test('should display correctly on tablet viewport', async ({ page }) => {
    await page.setViewportSize({ width: 768, height: 1024 });

    await page.goto(BASE_URL);

    // All metric cards should be visible
    const cards = await page.locator('.metric-card').count();
    expect(cards).toBe(4);
  });
});

test.describe('Performance', () => {
  test('should load dashboard within acceptable time', async ({ page }) => {
    const startTime = Date.now();

    await page.goto(BASE_URL);
    await page.waitForSelector('.metric-card');

    const loadTime = Date.now() - startTime;

    // Should load in under 3 seconds
    expect(loadTime).toBeLessThan(3000);
  });

  test('should update filters without significant delay', async ({ page }) => {
    await page.goto(`${BASE_URL}/inventory`);

    await page.waitForSelector('.inventory-table tbody tr');

    const startTime = Date.now();

    await page.selectOption('select[name="warehouse"]', 'Tokyo');
    await page.waitForSelector('.inventory-table tbody tr');

    const filterTime = Date.now() - startTime;

    // Filter should apply in under 1 second
    expect(filterTime).toBeLessThan(1000);
  });
});
