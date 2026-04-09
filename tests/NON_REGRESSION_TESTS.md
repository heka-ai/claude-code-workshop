# Non-Regression Testing Documentation

## What are Non-Regression Tests?

Non-regression tests (also called regression tests) are automated tests that verify existing functionality continues to work correctly after code changes. They act as a safety net to catch unintended side effects when:

- Adding new features
- Refactoring code
- Fixing bugs
- Updating dependencies
- Making performance optimizations

## Why Are They Important?

### 1. **Prevent Breaking Changes**
When you modify code in one area, you might accidentally break functionality in another area. Non-regression tests catch these issues before they reach production.

### 2. **Enable Confident Refactoring**
With comprehensive non-regression tests, you can refactor code safely, knowing that if you break something, the tests will tell you immediately.

### 3. **Document Critical Behavior**
These tests serve as living documentation of how the system should behave. New developers can read the tests to understand expected functionality.

### 4. **Reduce Manual Testing**
Instead of manually testing every feature after each change, automated non-regression tests verify everything works in minutes.

### 5. **Catch Integration Issues**
These tests verify that different parts of the system work together correctly, catching issues that unit tests might miss.

## Test Coverage

### Backend Non-Regression Tests (`tests/backend/test_non_regression.py`)

#### Critical User Flows
- Complete inventory check workflow (get all, filter by warehouse, filter by category, combined filters)
- Complete order management workflow (get all, filter by status, filter by time, get specific order)
- Dashboard data retrieval workflow (summary, filtered summary)
- Restocking workflow (check demand, create order, verify order appears)

#### Data Consistency
- Inventory counts match across filtered and unfiltered queries
- Order values are calculated correctly from line items
- Dashboard aggregations match raw data
- Low stock items are identified correctly

#### Filter Combinations
- All warehouse filters work correctly
- All category filters work correctly
- All order status filters work correctly
- Monthly filters work correctly
- Complex multi-filter combinations work correctly

#### Edge Cases
- Empty filter results return empty lists (not errors)
- Nonexistent resources return 404
- Special characters in filters are handled safely
- Filters are case-insensitive
- Multiple items in restocking orders
- Date formats are consistent

#### Business Logic
- Revenue goal calculation is accurate
- Low stock threshold detection is correct
- Spending totals are calculated accurately
- Monthly trends data is consistent

#### API Security
- Invalid restocking data is rejected
- Negative quantities are handled appropriately
- SQL injection attempts are safely handled (even though using in-memory data)

#### Performance
- Large dataset queries complete without timeout
- Dashboard aggregations complete quickly

### Frontend Non-Regression Tests (`tests/frontend/test_non_regression.spec.js`)

#### Critical Navigation
- All main pages load without errors
- Navigation between pages works correctly

#### Dashboard Functionality
- Key metrics display correctly
- Filters update data as expected

#### Inventory Management
- Inventory table displays with data
- Filters work correctly
- Data updates reflect filter changes

#### Order Management
- Orders display with status badges
- Order details expand/collapse
- Status filters work correctly

#### Restocking Workflow
- Demand forecasts display
- Total value calculations work
- Order submission succeeds
- Success confirmation appears

#### Filter System Integration
- Filters persist across navigation
- Multiple filters work simultaneously
- Filter state is maintained correctly

#### Data Display Consistency
- Currency values formatted correctly ($X,XXX.XX)
- Dates formatted consistently
- Status badges have correct styling

#### Error Handling
- API errors display gracefully
- Empty results handled without crashes
- User-friendly error messages

#### Responsive Design
- Mobile viewport displays correctly
- Tablet viewport displays correctly
- All viewports remain functional

#### Performance
- Dashboard loads within acceptable time (<3s)
- Filter updates happen quickly (<1s)

## Running Non-Regression Tests

### Backend Tests

```bash
# Run all non-regression tests
pytest tests/backend/test_non_regression.py -v

# Run specific test class
pytest tests/backend/test_non_regression.py::TestCriticalUserFlows -v

# Run specific test
pytest tests/backend/test_non_regression.py::TestCriticalUserFlows::test_complete_inventory_workflow -v

# Run with coverage
pytest tests/backend/test_non_regression.py --cov=server --cov-report=term-missing

# Run with detailed output
pytest tests/backend/test_non_regression.py -vv --tb=short
```

### Frontend Tests

```bash
# Ensure servers are running
cd client && npm run dev  # Terminal 1
cd server && uv run python main.py  # Terminal 2

# Run all frontend non-regression tests
npx playwright test tests/frontend/test_non_regression.spec.js

# Run specific test
npx playwright test tests/frontend/test_non_regression.spec.js -g "should navigate to all main pages"

# Run in headed mode (see browser)
npx playwright test tests/frontend/test_non_regression.spec.js --headed

# Run in debug mode
npx playwright test tests/frontend/test_non_regression.spec.js --debug

# Generate HTML report
npx playwright test tests/frontend/test_non_regression.spec.js --reporter=html
```

### Run All Tests

```bash
# Use the test skill
/test

# Or manually:
pytest tests/backend/ -v
npx playwright test tests/frontend/
```

## CI/CD Integration

Non-regression tests are automatically run in the GitHub Actions CI pipeline on:
- Every push to `main`
- Every pull request

See `.github/workflows/ci.yml` for the full CI configuration.

## Best Practices

### 1. **Keep Tests Fast**
Non-regression tests should run quickly so developers run them frequently. Aim for:
- Backend tests: < 30 seconds total
- Frontend tests: < 2 minutes total

### 2. **Test Real User Scenarios**
Focus on workflows users actually perform, not just individual API endpoints or components.

### 3. **Make Tests Independent**
Each test should work in isolation. Don't rely on test execution order or shared state.

### 4. **Use Descriptive Names**
Test names should clearly describe what they're testing:
- ✅ `test_complete_inventory_workflow`
- ❌ `test_inventory`

### 5. **Keep Tests Maintainable**
- Use fixtures and helpers to reduce duplication
- Update tests when features change
- Remove tests for removed features

### 6. **Assert Meaningful Things**
Don't just check that API returns 200. Verify:
- Correct data is returned
- Filters work as expected
- Calculations are accurate
- UI displays correctly

### 7. **Test Edge Cases**
Include tests for:
- Empty results
- Invalid inputs
- Boundary conditions
- Error scenarios

## When to Add Non-Regression Tests

Add new non-regression tests when:

1. **Fixing a Bug**: Add a test that would have caught the bug
2. **Adding a Feature**: Add tests for critical user workflows
3. **Refactoring**: Ensure existing behavior is preserved
4. **Finding Manual Test Cases**: Automate frequently-tested scenarios

## Maintenance

### Updating Tests

When features change:
1. Update relevant test expectations
2. Remove tests for removed features
3. Add tests for new functionality
4. Ensure all tests pass before committing

### Test Failures

When a non-regression test fails:
1. **Determine if it's a real issue**: Did the code break functionality?
2. **If yes**: Fix the code to restore functionality
3. **If no**: Update the test to match new expected behavior
4. **Document why**: Add comments explaining the change

### Test Health

Regularly check that:
- All tests pass consistently
- Tests complete in reasonable time
- Tests catch real issues
- Coverage remains high

## Test Metrics

Track these metrics to ensure test quality:

- **Test Coverage**: Aim for >80% code coverage
- **Test Execution Time**: Keep under 3 minutes total
- **Test Flakiness**: Tests should pass consistently (>99%)
- **Bug Detection Rate**: Tests should catch most bugs before production

## Examples

### Good Non-Regression Test

```python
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

    # 3. Get specific order
    order_id = all_orders[0]["id"]
    response = client.get(f"/api/orders/{order_id}")
    assert response.status_code == 200
    order = response.json()
    assert order["id"] == order_id
```

This test:
- Tests a real user workflow
- Verifies data at each step
- Checks both list and detail views
- Validates filter behavior

### Poor Non-Regression Test

```python
def test_orders(self, client):
    """Test orders."""
    response = client.get("/api/orders")
    assert response.status_code == 200
```

This test:
- Too vague (what about orders?)
- Doesn't verify data
- Doesn't test real scenarios
- Won't catch most regressions

## Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [Playwright Documentation](https://playwright.dev/)
- [FastAPI Testing](https://fastapi.tiangolo.com/tutorial/testing/)
- [Testing Best Practices](https://martinfowler.com/articles/practical-test-pyramid.html)

## Questions?

If you have questions about non-regression testing in this project:
1. Check existing tests for examples
2. Review this documentation
3. Ask in pull request discussions
4. Consult with the team

Remember: **Good tests make development faster and deployments safer!**
