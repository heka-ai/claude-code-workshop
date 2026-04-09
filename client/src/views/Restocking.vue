<template>
  <div class="restocking">
    <div class="page-header">
      <h2>Restocking</h2>
      <p>Set your budget and see recommended items to restock based on demand forecasts</p>
    </div>

    <div v-if="loading" class="loading">Loading...</div>
    <div v-else-if="error" class="error">{{ error }}</div>
    <div v-else>
      <div class="card budget-card">
        <div class="card-header">
          <h3 class="card-title">Available Budget</h3>
          <div class="budget-display">${{ budget.toLocaleString() }}</div>
        </div>
        <div class="budget-control">
          <input
            type="range"
            v-model.number="budget"
            min="0"
            max="100000"
            step="1000"
            class="budget-slider"
          />
          <div class="slider-labels">
            <span>$0</span>
            <span>$50K</span>
            <span>$100K</span>
          </div>
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <h3 class="card-title">Recommended Items to Restock</h3>
          <div class="recommendation-summary">
            {{ recommendedItems.length }} items selected -
            Total: ${{ totalCost.toLocaleString() }}
          </div>
        </div>

        <div v-if="recommendedItems.length === 0" class="empty-state">
          <p>No items fit within the current budget. Try increasing the budget amount.</p>
        </div>

        <div v-else class="table-container">
          <table>
            <thead>
              <tr>
                <th>SKU</th>
                <th>Item Name</th>
                <th>Forecasted Demand</th>
                <th>Unit Cost</th>
                <th>Total Cost</th>
                <th>Trend</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="item in recommendedItems"
                :key="item.item_sku"
                class="selected-row"
              >
                <td><strong>{{ item.item_sku }}</strong></td>
                <td>{{ item.item_name }}</td>
                <td>{{ item.forecasted_demand }}</td>
                <td>${{ item.unit_cost.toLocaleString() }}</td>
                <td><strong>${{ item.total_cost.toLocaleString() }}</strong></td>
                <td>
                  <span :class="['badge', item.trend]">
                    {{ item.trend }}
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <div v-if="recommendedItems.length > 0" class="card-footer">
          <div class="total-section">
            <span class="total-label">Total Cost:</span>
            <span class="total-value">${{ totalCost.toLocaleString() }}</span>
          </div>
          <button
            class="place-order-button"
            @click="handlePlaceOrder"
            :disabled="submitting"
          >
            {{ submitting ? 'Placing Order...' : `Place Order (${recommendedItems.length} items, $${totalCost.toLocaleString()})` }}
          </button>
        </div>
      </div>

      <div v-if="skippedItems.length > 0" class="card">
        <div class="card-header">
          <h3 class="card-title">Additional Items (Over Budget)</h3>
        </div>
        <div class="table-container">
          <table>
            <thead>
              <tr>
                <th>SKU</th>
                <th>Item Name</th>
                <th>Forecasted Demand</th>
                <th>Unit Cost</th>
                <th>Total Cost</th>
                <th>Trend</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in skippedItems" :key="item.item_sku">
                <td><strong>{{ item.item_sku }}</strong></td>
                <td>{{ item.item_name }}</td>
                <td>{{ item.forecasted_demand }}</td>
                <td>${{ item.unit_cost.toLocaleString() }}</td>
                <td>${{ item.total_cost.toLocaleString() }}</td>
                <td>
                  <span :class="['badge', item.trend]">
                    {{ item.trend }}
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '../api'

export default {
  name: 'Restocking',
  setup() {
    const router = useRouter()

    const loading = ref(true)
    const error = ref(null)
    const submitting = ref(false)

    const demandForecasts = ref([])
    const inventoryItems = ref([])
    const budget = ref(25000)

    // Join demand forecasts with inventory to get pricing
    const demandWithCosts = computed(() => {
      return demandForecasts.value
        .map(forecast => {
          const inventoryItem = inventoryItems.value.find(
            item => item.sku === forecast.item_sku
          )
          return {
            ...forecast,
            unit_cost: inventoryItem?.unit_cost || 0,
            total_cost: forecast.forecasted_demand * (inventoryItem?.unit_cost || 0)
          }
        })
        .filter(item => item.unit_cost > 0) // Skip items with no cost data
    })

    // Sort by priority: trend first, then forecasted_demand
    const sortedItems = computed(() => {
      const trendOrder = { increasing: 0, stable: 1, decreasing: 2 }
      return [...demandWithCosts.value].sort((a, b) => {
        const trendDiff = trendOrder[a.trend] - trendOrder[b.trend]
        if (trendDiff !== 0) return trendDiff
        return b.forecasted_demand - a.forecasted_demand
      })
    })

    // Apply greedy budget filtering
    const recommendedItems = computed(() => {
      const selected = []
      let remaining = budget.value
      for (const item of sortedItems.value) {
        if (item.total_cost <= remaining) {
          selected.push(item)
          remaining -= item.total_cost
        }
      }
      return selected
    })

    // Items that don't fit in budget
    const skippedItems = computed(() => {
      const selectedSkus = new Set(recommendedItems.value.map(item => item.item_sku))
      return sortedItems.value.filter(item => !selectedSkus.has(item.item_sku))
    })

    // Total cost of recommended items
    const totalCost = computed(() => {
      return recommendedItems.value.reduce((sum, item) => sum + item.total_cost, 0)
    })

    const loadData = async () => {
      try {
        loading.value = true
        error.value = null

        const [forecastsData, inventoryData] = await Promise.all([
          api.getDemandForecasts(),
          api.getInventory({})
        ])

        demandForecasts.value = forecastsData
        inventoryItems.value = inventoryData
      } catch (err) {
        error.value = 'Failed to load data: ' + err.message
        console.error('Load error:', err)
      } finally {
        loading.value = false
      }
    }

    const handlePlaceOrder = async () => {
      try {
        submitting.value = true

        const orderData = {
          items: recommendedItems.value.map(item => ({
            sku: item.item_sku,
            quantity: item.forecasted_demand,
            unit_cost: item.unit_cost
          })),
          total_cost: totalCost.value,
          budget: budget.value
        }

        await api.submitRestockingOrder(orderData)

        // Navigate to orders page after successful submission
        router.push('/orders')
      } catch (err) {
        error.value = 'Failed to place order: ' + err.message
        console.error('Order error:', err)
      } finally {
        submitting.value = false
      }
    }

    onMounted(loadData)

    return {
      loading,
      error,
      submitting,
      budget,
      recommendedItems,
      skippedItems,
      totalCost,
      handlePlaceOrder
    }
  }
}
</script>

<style scoped>
.budget-card {
  margin-bottom: 1.5rem;
}

.budget-display {
  font-size: 2rem;
  font-weight: 700;
  color: #2563eb;
  letter-spacing: -0.025em;
}

.budget-control {
  margin-top: 1rem;
}

.budget-slider {
  width: 100%;
  height: 8px;
  border-radius: 4px;
  background: #e2e8f0;
  outline: none;
  -webkit-appearance: none;
  appearance: none;
}

.budget-slider::-webkit-slider-thumb {
  -webkit-appearance: none;
  appearance: none;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background: #2563eb;
  cursor: pointer;
  transition: all 0.2s ease;
}

.budget-slider::-webkit-slider-thumb:hover {
  background: #1d4ed8;
  transform: scale(1.1);
}

.budget-slider::-moz-range-thumb {
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background: #2563eb;
  cursor: pointer;
  border: none;
  transition: all 0.2s ease;
}

.budget-slider::-moz-range-thumb:hover {
  background: #1d4ed8;
  transform: scale(1.1);
}

.slider-labels {
  display: flex;
  justify-content: space-between;
  margin-top: 0.5rem;
  font-size: 0.875rem;
  color: #64748b;
  font-weight: 500;
}

.recommendation-summary {
  font-size: 0.938rem;
  color: #64748b;
  font-weight: 500;
}

.empty-state {
  padding: 3rem 2rem;
  text-align: center;
  color: #64748b;
}

.empty-state p {
  font-size: 0.938rem;
}

.selected-row {
  background-color: #eff6ff;
}

.selected-row:hover {
  background-color: #dbeafe;
}

.card-footer {
  margin-top: 1.5rem;
  padding-top: 1.5rem;
  border-top: 2px solid #e2e8f0;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 1rem;
}

.total-section {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.total-label {
  font-size: 1.125rem;
  font-weight: 600;
  color: #64748b;
}

.total-value {
  font-size: 1.875rem;
  font-weight: 700;
  color: #0f172a;
  letter-spacing: -0.025em;
}

.place-order-button {
  background: #2563eb;
  color: white;
  border: none;
  padding: 0.875rem 2rem;
  border-radius: 8px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s ease;
  box-shadow: 0 2px 8px rgba(37, 99, 235, 0.2);
}

.place-order-button:hover:not(:disabled) {
  background: #1d4ed8;
  box-shadow: 0 4px 12px rgba(37, 99, 235, 0.3);
  transform: translateY(-1px);
}

.place-order-button:active:not(:disabled) {
  transform: translateY(0);
}

.place-order-button:disabled {
  background: #94a3b8;
  cursor: not-allowed;
  box-shadow: none;
}
</style>
