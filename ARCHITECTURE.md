# Factory Inventory Management System - Architecture Documentation

**Version:** 1.0.0  
**Last Updated:** 2026-04-09  
**Status:** Production Demo

---

## Table of Contents

1. [System Overview](#system-overview)
2. [Architecture Diagram](#architecture-diagram)
3. [Technology Stack](#technology-stack)
4. [Directory Structure](#directory-structure)
5. [Data Flow](#data-flow)
6. [Frontend Architecture](#frontend-architecture)
7. [Backend Architecture](#backend-architecture)
8. [API Specification](#api-specification)
9. [Data Models](#data-models)
10. [Testing Strategy](#testing-strategy)
11. [Deployment](#deployment)

---

## System Overview

### Purpose
A full-stack demo application for factory inventory management, order tracking, demand forecasting, and analytics. Built for the Claude Code workshop to demonstrate modern web development patterns.

### Key Features
- **Dashboard**: Real-time metrics with interactive filtering
- **Inventory Management**: Multi-warehouse tracking with low-stock alerts
- **Order Management**: Status tracking across the order lifecycle
- **Demand Forecasting**: Trend analysis and predictions
- **Backlog Monitoring**: Track delayed items and purchase orders
- **Spending Analytics**: Financial insights and transaction history
- **Reports**: Quarterly performance and monthly trends

### Architecture Style
- **Pattern**: Client-Server (3-tier)
- **Frontend**: Single Page Application (SPA)
- **Backend**: RESTful API
- **Data Layer**: In-memory JSON (demo only - no database)

---

## Architecture Diagram

### High-Level System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLIENT LAYER                             │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │                    Browser (Port 3000)                     │  │
│  │                                                            │  │
│  │  ┌──────────────────────────────────────────────────┐    │  │
│  │  │           Vue 3 Single Page Application          │    │  │
│  │  │                                                   │    │  │
│  │  │  ┌──────────┐  ┌──────────┐  ┌──────────────┐  │    │  │
│  │  │  │  Views   │  │Components│  │ Composables  │  │    │  │
│  │  │  │          │  │          │  │              │  │    │  │
│  │  │  │ Dashboard│  │ FilterBar│  │  useFilters  │  │    │  │
│  │  │  │ Inventory│  │  Modals  │  │   useAuth    │  │    │  │
│  │  │  │  Orders  │  │ Profile  │  │   useI18n    │  │    │  │
│  │  │  │  Demand  │  │          │  │              │  │    │  │
│  │  │  │ Spending │  │          │  │              │  │    │  │
│  │  │  │ Reports  │  │          │  │              │  │    │  │
│  │  │  └──────────┘  └──────────┘  └──────────────┘  │    │  │
│  │  │                                                   │    │  │
│  │  │  ┌────────────────────────────────────────────┐ │    │  │
│  │  │  │         Vue Router (Client-side)           │ │    │  │
│  │  │  └────────────────────────────────────────────┘ │    │  │
│  │  │                                                   │    │  │
│  │  │  ┌────────────────────────────────────────────┐ │    │  │
│  │  │  │          API Client (Axios)                │ │    │  │
│  │  │  │          /api.js                           │ │    │  │
│  │  │  └────────────────────────────────────────────┘ │    │  │
│  │  └──────────────────────────────────────────────────┘    │  │
│  └───────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ HTTP/REST API
                              │ (axios requests)
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                         SERVER LAYER                             │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │              FastAPI Application (Port 8001)              │  │
│  │                                                            │  │
│  │  ┌────────────────────────────────────────────────────┐  │  │
│  │  │              API Endpoints (main.py)               │  │  │
│  │  │                                                     │  │  │
│  │  │  /api/inventory      /api/dashboard/summary       │  │  │
│  │  │  /api/orders         /api/spending/*              │  │  │
│  │  │  /api/demand         /api/reports/*               │  │  │
│  │  │  /api/backlog        /api/purchase-orders         │  │  │
│  │  └────────────────────────────────────────────────────┘  │  │
│  │                                                            │  │
│  │  ┌────────────────────────────────────────────────────┐  │  │
│  │  │         Business Logic & Filtering                 │  │  │
│  │  │                                                     │  │  │
│  │  │  - apply_filters()    - Quarter mapping           │  │  │
│  │  │  - filter_by_month()  - Data aggregation          │  │  │
│  │  └────────────────────────────────────────────────────┘  │  │
│  │                                                            │  │
│  │  ┌────────────────────────────────────────────────────┐  │  │
│  │  │         Pydantic Models (Validation)               │  │  │
│  │  │                                                     │  │  │
│  │  │  InventoryItem  |  Order  |  DemandForecast       │  │  │
│  │  │  BacklogItem    |  PurchaseOrder                  │  │  │
│  │  └────────────────────────────────────────────────────┘  │  │
│  │                                                            │  │
│  │  ┌────────────────────────────────────────────────────┐  │  │
│  │  │         CORS Middleware                            │  │  │
│  │  │         (Cross-Origin Resource Sharing)            │  │  │
│  │  └────────────────────────────────────────────────────┘  │  │
│  └───────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ Load on startup
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                         DATA LAYER                               │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │              In-Memory Data Store (Python)                │  │
│  │                    (mock_data.py)                         │  │
│  │                                                            │  │
│  │    inventory_items  |  orders  |  demand_forecasts       │  │
│  │    backlog_items    |  spending_summary                  │  │
│  │    purchase_orders  |  recent_transactions               │  │
│  └───────────────────────────────────────────────────────────┘  │
│                              ▲                                   │
│                              │ Load from JSON files             │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │                  JSON Data Files                          │  │
│  │                  (server/data/*.json)                     │  │
│  │                                                            │  │
│  │  inventory.json          orders.json                      │  │
│  │  demand_forecasts.json   backlog_items.json              │  │
│  │  spending.json           transactions.json                │  │
│  │  purchase_orders.json                                     │  │
│  └───────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

### Component Communication Flow

```
┌──────────┐         ┌──────────┐         ┌──────────┐
│   User   │         │  Filter  │         │   API    │
│ Action   │────────▶│  State   │────────▶│  Call    │
└──────────┘         └──────────┘         └──────────┘
     │                                           │
     │                                           ▼
     │                                    ┌──────────┐
     │                                    │ Backend  │
     │                                    │ Endpoint │
     │                                    └──────────┘
     │                                           │
     │                                           ▼
     │                                    ┌──────────┐
     │                                    │  Apply   │
     │                                    │ Filters  │
     │                                    └──────────┘
     │                                           │
     │                                           ▼
     │                                    ┌──────────┐
     │                                    │ Validate │
     │                                    │ Response │
     │                                    └──────────┘
     │                                           │
     ▼                                           ▼
┌──────────┐         ┌──────────┐         ┌──────────┐
│   UI     │◀────────│ Computed │◀────────│ Response │
│ Update   │         │Properties│         │  Data    │
└──────────┘         └──────────┘         └──────────┘
```

---

## Technology Stack

### Frontend Stack

| Technology | Version | Purpose |
|------------|---------|---------|
| **Vue 3** | 3.4.21 | Progressive JavaScript framework |
| **Composition API** | Built-in | Modern Vue component logic |
| **Vue Router** | 4.3.0 | Client-side routing |
| **Axios** | 1.6.7 | HTTP client for API requests |
| **Vite** | 5.2.0 | Build tool and dev server |
| **JavaScript (ES6+)** | Latest | Programming language |

**Why These Choices:**
- **Vue 3**: Lightweight, reactive, excellent developer experience
- **Composition API**: Better code organization and reusability
- **Vite**: Lightning-fast HMR (Hot Module Replacement)
- **Axios**: Simple, promise-based HTTP client

### Backend Stack

| Technology | Version | Purpose |
|------------|---------|---------|
| **Python** | 3.11+ | Programming language |
| **FastAPI** | 0.110.0+ | Modern async web framework |
| **Pydantic** | 2.5.0+ | Data validation |
| **Uvicorn** | 0.24.0+ | ASGI server |
| **pytest** | 8.0.0+ | Testing framework |
| **httpx** | 0.27.0+ | Async HTTP client for tests |

**Why These Choices:**
- **FastAPI**: Auto-generated API docs, type safety, high performance
- **Pydantic**: Runtime validation and serialization
- **Python**: Easy to read, large ecosystem, rapid development

### Development Tools

| Tool | Purpose |
|------|---------|
| **uv** | Fast Python package installer |
| **npm** | Node package manager |
| **Git** | Version control |
| **pytest** | Backend testing |
| **Claude Code** | AI-assisted development |

---

## Directory Structure

```
factory-inventory-management/
│
├── client/                          # Frontend application
│   ├── src/
│   │   ├── views/                   # Page-level components (routes)
│   │   │   ├── Dashboard.vue        # Main dashboard with KPIs
│   │   │   ├── Inventory.vue        # Inventory tracking
│   │   │   ├── Orders.vue           # Order management
│   │   │   ├── Demand.vue           # Demand forecasting
│   │   │   ├── Spending.vue         # Financial analytics
│   │   │   └── Reports.vue          # Performance reports
│   │   │
│   │   ├── components/              # Reusable UI components
│   │   │   ├── FilterBar.vue        # Global filter controls
│   │   │   ├── InventoryDetailModal.vue
│   │   │   ├── ProductDetailModal.vue
│   │   │   ├── BacklogDetailModal.vue
│   │   │   ├── CostDetailModal.vue
│   │   │   ├── ProfileMenu.vue      # User profile dropdown
│   │   │   ├── ProfileDetailsModal.vue
│   │   │   ├── TasksModal.vue       # Task management
│   │   │   └── LanguageSwitcher.vue # i18n language toggle
│   │   │
│   │   ├── composables/             # Shared reactive logic
│   │   │   ├── useFilters.js        # Filter state management
│   │   │   ├── useAuth.js           # Authentication logic
│   │   │   └── useI18n.js           # Internationalization
│   │   │
│   │   ├── locales/                 # Translation files
│   │   │   ├── en.js                # English translations
│   │   │   └── ja.js                # Japanese translations
│   │   │
│   │   ├── utils/                   # Utility functions
│   │   │   └── currency.js          # Currency formatting
│   │   │
│   │   ├── api.js                   # Centralized API client
│   │   ├── App.vue                  # Root component + global styles
│   │   └── main.js                  # Application entry point
│   │
│   ├── public/                      # Static assets
│   ├── package.json                 # Node dependencies
│   ├── vite.config.js              # Vite configuration
│   └── CLAUDE.md                    # Frontend development guide
│
├── server/                          # Backend application
│   ├── data/                        # Mock JSON data files
│   │   ├── inventory.json           # 40+ inventory items
│   │   ├── orders.json              # 1000+ orders (12 months)
│   │   ├── demand_forecasts.json    # Forecasting data
│   │   ├── backlog_items.json       # Delayed items
│   │   ├── spending.json            # Financial summaries
│   │   ├── transactions.json        # Transaction history
│   │   └── purchase_orders.json     # PO tracking
│   │
│   ├── main.py                      # FastAPI app + endpoints
│   ├── mock_data.py                 # Data loading module
│   ├── generate_data.py             # Script to generate test data
│   ├── pyproject.toml               # Python dependencies (uv)
│   ├── requirements.txt             # Traditional requirements
│   └── CLAUDE.md                    # Backend development guide
│
├── tests/                           # Test suites
│   ├── backend/                     # Backend tests
│   │   ├── conftest.py              # Pytest fixtures
│   │   ├── test_dashboard.py        # Dashboard endpoint tests
│   │   ├── test_inventory.py        # Inventory tests
│   │   └── test_misc_endpoints.py   # Other endpoint tests
│   │
│   ├── pytest.ini                   # Pytest configuration
│   ├── README.md                    # Testing documentation
│   └── TEST_SUMMARY.md              # Test results summary
│
├── scripts/                         # Automation scripts
│   ├── start.sh                     # Start both servers
│   └── stop.sh                      # Stop both servers
│
├── docs/                            # Documentation
│   └── dashboard-screenshot.png     # UI screenshot
│
├── .claude/                         # Claude Code configuration
│   └── mcp-config.json              # MCP tools config
│
├── README.md                        # Project overview
├── CLAUDE.md                        # Development guidelines
├── ARCHITECTURE.md                  # This file
├── .gitignore                       # Git ignore rules
├── .mcp.json                        # MCP integration
└── .env.example                     # Environment template
```

### File Count Summary

```
Frontend:
  - Views: 6 files
  - Components: 8 files
  - Composables: 3 files
  - Locales: 2 files
  - Utils: 1 file
  - Core: 2 files (App.vue, main.js)
  - API: 1 file (api.js)

Backend:
  - Endpoints: 1 file (main.py)
  - Data Loader: 1 file (mock_data.py)
  - Data Files: 7 JSON files
  - Utils: 1 file (generate_data.py)

Tests:
  - Backend: 4 files (1 config + 3 test suites)
```

---

## Data Flow

### Request Flow: User Action → API → Response

```
1. USER INTERACTION
   └─▶ User clicks filter or navigates to page
        │
        ▼
2. FILTER STATE UPDATE (Composable)
   └─▶ useFilters() updates reactive refs
        │  - selectedWarehouse.value = 'Chicago'
        │  - selectedCategory.value = 'Sensors'
        ▼
3. WATCHER TRIGGERED
   └─▶ watch() detects filter change
        │  - Executes loadData() function
        ▼
4. API REQUEST (Axios)
   └─▶ api.getOrders(filters)
        │  - Builds URLSearchParams
        │  - GET /api/orders?warehouse=Chicago&category=Sensors
        ▼
5. BACKEND ENDPOINT (FastAPI)
   └─▶ @app.get("/api/orders")
        │  - Extracts query parameters
        │  - warehouse: str = "Chicago"
        │  - category: str = "Sensors"
        ▼
6. BUSINESS LOGIC
   └─▶ apply_filters(orders, warehouse, category)
        │  - Filters in-memory data
        │  - [order for order in orders if order.warehouse == warehouse]
        ▼
7. VALIDATION (Pydantic)
   └─▶ response_model=List[Order]
        │  - Validates each order object
        │  - Ensures type safety
        ▼
8. API RESPONSE
   └─▶ JSON array returned to frontend
        │  - [{id: "1", order_number: "ORD001", ...}, ...]
        ▼
9. DATA STORAGE (Vue Ref)
   └─▶ orders.value = response.data
        │  - Reactive state updated
        │  - Triggers re-render
        ▼
10. COMPUTED PROPERTIES
    └─▶ computed(() => orders.value.filter(...))
         │  - Derives additional data
         │  - filteredOrders, orderStats, etc.
         ▼
11. TEMPLATE RENDERING
    └─▶ <div v-for="order in filteredOrders">
         │  - Vue renders updated UI
         │  - User sees filtered results
         ▼
12. USER SEES UPDATED UI
```

### Filter Application Flow

```
Frontend Filter Selection
         │
         ├── Warehouse: "Chicago"
         ├── Category: "Sensors"
         ├── Status: "Processing"
         └── Month: "2025-03"
         │
         ▼
API Client (api.js)
         │
         └── Builds query string:
             ?warehouse=Chicago&category=Sensors&status=Processing&month=2025-03
         │
         ▼
Backend Endpoint
         │
         ├── Step 1: apply_filters(data, warehouse, category, status)
         │            └── Filter by warehouse
         │            └── Filter by category
         │            └── Filter by status
         │
         └── Step 2: filter_by_month(filtered_data, month)
                      └── Filter by date range
         │
         ▼
Filtered Result Set
         │
         └── Only items matching ALL criteria
         │
         ▼
Return to Frontend
```

### Reactive State Management

```
┌─────────────────────────────────────────────────────────────┐
│                     COMPOSABLE LAYER                         │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ useFilters.js                                          │ │
│  │                                                        │ │
│  │  const selectedWarehouse = ref('all')                 │ │
│  │  const selectedCategory = ref('all')                  │ │
│  │  const selectedStatus = ref('all')                    │ │
│  │  const selectedMonth = ref('all')                     │ │
│  │                                                        │ │
│  │  ◀─ Shared across all components                      │ │
│  └────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
               ▲                              │
               │                              │
       Import & Use                      Watch for changes
               │                              │
               │                              ▼
┌──────────────────────┐          ┌──────────────────────┐
│  Component A         │          │  Component B         │
│  (Dashboard.vue)     │          │  (Orders.vue)        │
│                      │          │                      │
│  const {             │          │  const {             │
│    selectedWarehouse │          │    selectedWarehouse │
│  } = useFilters()    │          │  } = useFilters()    │
│                      │          │                      │
│  ◀─ Same ref!        │          │  ◀─ Same ref!        │
│                      │          │                      │
│  watch(              │          │  watch(              │
│    selectedWarehouse │          │    selectedWarehouse │
│    () => loadData()  │          │    () => loadOrders()│
│  )                   │          │  )                   │
└──────────────────────┘          └──────────────────────┘
```

---

## Frontend Architecture

### Component Hierarchy

```
App.vue (Root)
│
├── Router View
    │
    ├── Dashboard.vue
    │   ├── FilterBar
    │   ├── Summary Cards
    │   └── Charts
    │
    ├── Inventory.vue
    │   ├── FilterBar
    │   ├── Inventory Table
    │   └── InventoryDetailModal
    │
    ├── Orders.vue
    │   ├── FilterBar
    │   ├── Orders Table
    │   └── ProductDetailModal
    │
    ├── Demand.vue
    │   ├── Demand Table
    │   └── Trend Indicators
    │
    ├── Spending.vue
    │   ├── Summary Cards
    │   ├── Charts
    │   ├── Category Breakdown
    │   └── CostDetailModal
    │
    └── Reports.vue
        ├── Quarterly Reports
        └── Monthly Trends
```

### Vue 3 Composition API Pattern

```javascript
// Component Structure Pattern

<template>
  <!-- Declarative UI -->
  <div v-if="loading">Loading...</div>
  <div v-else-if="error">{{ error }}</div>
  <div v-else>
    <div v-for="item in filteredItems" :key="item.id">
      {{ item.name }}
    </div>
  </div>
</template>

<script>
import { ref, computed, watch, onMounted } from 'vue'
import { useFilters } from '@/composables/useFilters'
import { api } from '@/api'

export default {
  name: 'ComponentName',
  
  setup() {
    // 1. COMPOSABLES - Shared logic
    const { selectedWarehouse, selectedCategory } = useFilters()
    
    // 2. REACTIVE STATE - refs for mutable data
    const items = ref([])
    const loading = ref(false)
    const error = ref(null)
    
    // 3. COMPUTED PROPERTIES - Derived data
    const filteredItems = computed(() => {
      return items.value.filter(item => 
        item.category === selectedCategory.value
      )
    })
    
    const totalValue = computed(() => {
      return filteredItems.value.reduce((sum, item) => 
        sum + item.value, 0
      )
    })
    
    // 4. METHODS - Actions
    const loadData = async () => {
      try {
        loading.value = true
        error.value = null
        const filters = {
          warehouse: selectedWarehouse.value,
          category: selectedCategory.value
        }
        items.value = await api.getItems(filters)
      } catch (err) {
        error.value = 'Failed to load data'
        console.error(err)
      } finally {
        loading.value = false
      }
    }
    
    // 5. WATCHERS - React to changes
    watch(
      [selectedWarehouse, selectedCategory],
      () => loadData()
    )
    
    // 6. LIFECYCLE HOOKS
    onMounted(() => {
      loadData()
    })
    
    // 7. RETURN - Expose to template
    return {
      items,
      loading,
      error,
      filteredItems,
      totalValue,
      loadData
    }
  }
}
</script>
```

### State Management Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    GLOBAL STATE                              │
│  (Shared via Composables)                                    │
│                                                               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ useFilters() │  │  useAuth()   │  │  useI18n()   │      │
│  │              │  │              │  │              │      │
│  │ - warehouse  │  │ - user       │  │ - locale     │      │
│  │ - category   │  │ - isAuth     │  │ - t()        │      │
│  │ - status     │  │ - login()    │  │ - setLocale()│      │
│  │ - month      │  │ - logout()   │  │              │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
         ▲                  ▲                  ▲
         │                  │                  │
         │  Import in components that need it  │
         │                  │                  │
┌────────┴─────────────────┴──────────────────┴────────────────┐
│                    LOCAL STATE                                │
│  (Component-specific via ref/reactive)                        │
│                                                                │
│  Dashboard.vue:                                                │
│    - orders: ref([])                                          │
│    - inventoryItems: ref([])                                  │
│    - summary: ref({})                                         │
│                                                                │
│  Orders.vue:                                                   │
│    - orders: ref([])                                          │
│    - selectedOrder: ref(null)                                 │
│    - showModal: ref(false)                                    │
└────────────────────────────────────────────────────────────────┘
```

### Routing Configuration

```javascript
// Client-side routing with Vue Router

const routes = [
  {
    path: '/',
    component: Dashboard,
    meta: { title: 'Dashboard' }
  },
  {
    path: '/inventory',
    component: Inventory,
    meta: { title: 'Inventory' }
  },
  {
    path: '/orders',
    component: Orders,
    meta: { title: 'Orders' }
  },
  {
    path: '/demand',
    component: Demand,
    meta: { title: 'Demand' }
  },
  {
    path: '/spending',
    component: Spending,
    meta: { title: 'Spending' }
  },
  {
    path: '/reports',
    component: Reports,
    meta: { title: 'Reports' }
  }
]

// Navigation: Client-side only, no page reload
// URL changes but no HTTP request to server
```

---

## Backend Architecture

### FastAPI Application Structure

```python
# main.py - Modular endpoint organization

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional

# ============================================
# 1. APPLICATION INITIALIZATION
# ============================================
app = FastAPI(title="Factory Inventory Management System")

# ============================================
# 2. MIDDLEWARE
# ============================================
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"...",
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)

# ============================================
# 3. DATA MODELS (Pydantic)
# ============================================
class InventoryItem(BaseModel):
    id: str
    sku: str
    name: str
    category: str
    warehouse: str
    quantity_on_hand: int
    reorder_point: int
    unit_cost: float
    location: str
    last_updated: str

# ============================================
# 4. UTILITY FUNCTIONS
# ============================================
def apply_filters(items: list, warehouse, category, status):
    """Reusable filter logic"""
    ...

def filter_by_month(items: list, month):
    """Date range filtering"""
    ...

# ============================================
# 5. API ENDPOINTS
# ============================================
@app.get("/api/inventory", response_model=List[InventoryItem])
def get_inventory(warehouse: Optional[str] = None):
    """Endpoint with documentation"""
    ...

# ============================================
# 6. SERVER STARTUP
# ============================================
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
```

### Request Processing Pipeline

```
1. HTTP Request arrives
         │
         ▼
2. CORS Middleware
   - Check origin
   - Add CORS headers
         │
         ▼
3. Route Matching
   - Match URL path to endpoint
   - Extract path/query parameters
         │
         ▼
4. Parameter Validation
   - Type checking (str, int, Optional)
   - Default value application
         │
         ▼
5. Endpoint Function
   - Business logic
   - Data filtering
   - Calculations
         │
         ▼
6. Pydantic Validation
   - Validate response against model
   - Serialize to JSON-compatible types
         │
         ▼
7. JSON Serialization
   - Convert Python objects to JSON
   - Apply response_model transformations
         │
         ▼
8. HTTP Response
   - Add headers
   - Set status code
   - Return JSON body
         │
         ▼
9. Client receives response
```

### API Request Sequence Diagram

The following sequence diagram illustrates the complete lifecycle of an API request, showing interactions between all components from the moment a client makes a request until it receives a response.

```
Client          Axios           FastAPI         CORS            Route           Endpoint        Filter          Pydantic        Mock Data
(Browser)       (api.js)        (Server)        Middleware      Handler         Function        Logic           Validator       (In-Memory)
   │               │               │               │               │               │               │               │               │
   │  User Action  │               │               │               │               │               │               │               │
   │  (Filter)     │               │               │               │               │               │               │               │
   │───────────────▶               │               │               │               │               │               │               │
   │               │               │               │               │               │               │               │               │
   │               │  Build Query  │               │               │               │               │               │               │
   │               │  Parameters   │               │               │               │               │               │               │
   │               │───────────────┐               │               │               │               │               │               │
   │               │               │               │               │               │               │               │               │
   │               │  GET /api/orders              │               │               │               │               │               │
   │               │  ?warehouse=Chicago           │               │               │               │               │               │
   │               │  &category=Sensors            │               │               │               │               │               │
   │               │───────────────────────────────▶               │               │               │               │               │
   │               │               │               │               │               │               │               │               │
   │               │               │  Receive      │               │               │               │               │               │
   │               │               │  HTTP Request │               │               │               │               │               │
   │               │               │───────────────▶               │               │               │               │               │
   │               │               │               │               │               │               │               │               │
   │               │               │               │  Check Origin │               │               │               │               │
   │               │               │               │  Validate CORS│               │               │               │               │
   │               │               │               │───────────────┐               │               │               │               │
   │               │               │               │               │               │               │               │               │
   │               │               │               │  Add CORS     │               │               │               │               │
   │               │               │               │  Headers      │               │               │               │               │
   │               │               │               │───────────────▶               │               │               │               │
   │               │               │               │               │               │               │               │               │
   │               │               │               │               │  Match Route  │               │               │               │
   │               │               │               │               │  /api/orders  │               │               │               │
   │               │               │               │               │───────────────┐               │               │               │
   │               │               │               │               │               │               │               │               │
   │               │               │               │               │  Extract Params              │               │               │
   │               │               │               │               │  warehouse="Chicago"          │               │               │
   │               │               │               │               │  category="Sensors"           │               │               │
   │               │               │               │               │───────────────▶               │               │               │
   │               │               │               │               │               │               │               │               │
   │               │               │               │               │               │  Validate     │               │               │
   │               │               │               │               │               │  Types        │               │               │
   │               │               │               │               │               │───────────────┐               │               │
   │               │               │               │               │               │               │               │               │
   │               │               │               │               │               │  Execute      │               │               │
   │               │               │               │               │               │  get_orders() │               │               │
   │               │               │               │               │               │───────────────▶               │               │
   │               │               │               │               │               │               │               │               │
   │               │               │               │               │               │               │  Get orders   │               │
   │               │               │               │               │               │               │  from memory  │               │
   │               │               │               │               │               │               │───────────────────────────────▶
   │               │               │               │               │               │               │               │               │
   │               │               │               │               │               │               │  Return list  │               │
   │               │               │               │               │               │               │  [1092 orders]│               │
   │               │               │               │               │               │               │◀───────────────────────────────
   │               │               │               │               │               │               │               │               │
   │               │               │               │               │  apply_filters()              │               │               │
   │               │               │               │               │               │  warehouse="Chicago"          │               │
   │               │               │               │               │  category="Sensors"           │               │               │
   │               │               │               │               │               │───────────────┐               │               │
   │               │               │               │               │               │               │               │               │
   │               │               │               │               │               │  Filter by    │               │               │
   │               │               │               │               │               │  warehouse    │               │               │
   │               │               │               │               │               │  [1092→273]   │               │               │
   │               │               │               │               │               │───────────────┐               │               │
   │               │               │               │               │               │               │               │               │
   │               │               │               │               │               │  Filter by    │               │               │
   │               │               │               │               │               │  category     │               │               │
   │               │               │               │               │               │  [273→68]     │               │               │
   │               │               │               │               │               │───────────────┐               │               │
   │               │               │               │               │               │               │               │               │
   │               │               │               │               │               │  Return       │               │               │
   │               │               │               │               │               │  filtered     │               │               │
   │               │               │               │               │               │  [68 orders]  │               │               │
   │               │               │               │               │               │◀───────────────               │               │
   │               │               │               │               │               │               │               │               │
   │               │               │               │               │               │               │  Validate each│               │
   │               │               │               │               │               │               │  order against│               │
   │               │               │               │               │               │               │  Order model  │               │
   │               │               │               │               │               │               │───────────────┐               │
   │               │               │               │               │               │               │               │               │
   │               │               │               │               │               │               │  Check:       │               │
   │               │               │               │               │               │               │  - id: str    │               │
   │               │               │               │               │               │               │  - status: str│               │
   │               │               │               │               │               │               │  - total: float│              │
   │               │               │               │               │               │               │  etc.         │               │
   │               │               │               │               │               │               │───────────────┐               │
   │               │               │               │               │               │               │               │               │
   │               │               │               │               │               │               │  Serialize to │               │
   │               │               │               │               │               │               │  JSON-safe    │               │
   │               │               │               │               │               │               │  dict         │               │
   │               │               │               │               │               │               │◀───────────────               │
   │               │               │               │               │               │               │               │               │
   │               │               │               │               │  Build JSON   │               │               │               │
   │               │               │               │               │  Response     │               │               │               │
   │               │               │               │               │◀───────────────               │               │               │
   │               │               │               │               │               │               │               │               │
   │               │               │  HTTP 200 OK │               │               │               │               │               │
   │               │               │  Content-Type: application/json              │               │               │               │
   │               │               │  [{order1}, {order2}, ...]   │               │               │               │               │
   │               │               │◀───────────────────────────────               │               │               │               │
   │               │               │               │               │               │               │               │               │
   │               │  JSON Response│               │               │               │               │               │               │
   │               │  [68 orders]  │               │               │               │               │               │               │
   │               │◀───────────────────────────────               │               │               │               │               │
   │               │               │               │               │               │               │               │               │
   │  Update State │               │               │               │               │               │               │               │
   │  orders.value │               │               │               │               │               │               │               │
   │  = response   │               │               │               │               │               │               │               │
   │◀───────────────               │               │               │               │               │               │               │
   │               │               │               │               │               │               │               │               │
   │  Render UI    │               │               │               │               │               │               │               │
   │  (68 orders)  │               │               │               │               │               │               │               │
   │───────────────┐               │               │               │               │               │               │               │
   │               │               │               │               │               │               │               │               │
```

#### Timing Breakdown

| Phase | Duration | Description |
|-------|----------|-------------|
| 1. Client Processing | ~1-5ms | Event handling, state update, axios setup |
| 2. Network Latency | ~10-50ms | HTTP request over network (localhost faster) |
| 3. CORS Middleware | <1ms | Origin check and header addition |
| 4. Route Matching | <1ms | URL pattern matching |
| 5. Parameter Extraction | <1ms | Query string parsing |
| 6. Data Retrieval | <1ms | In-memory access (no database latency) |
| 7. Filtering Logic | ~1-5ms | List comprehension over 1000+ items |
| 8. Pydantic Validation | ~5-15ms | Validate 68 objects against schema |
| 9. JSON Serialization | ~2-10ms | Convert Python objects to JSON |
| 10. Network Return | ~10-50ms | HTTP response over network |
| 11. Client Processing | ~5-20ms | Parse JSON, update Vue state, re-render |
| **Total** | **~35-160ms** | End-to-end response time |

#### Example: Filtering 1000+ Orders

```
Initial Dataset:     1,092 orders (all orders in system)
                          ↓
After warehouse:       273 orders (25% match Chicago)
                          ↓
After category:         68 orders (25% match Sensors)
                          ↓
After status:           17 orders (25% match Processing)
                          ↓
After month:             4 orders (25% match 2025-03)
                          ↓
Final Result:            4 orders returned to client
```

#### Error Handling Flow

```
Client          Axios           FastAPI         Endpoint        Exception
   │               │               │               │               │
   │               │  GET /api/inventory/invalid-id               │
   │               │───────────────────────────────▶               │
   │               │               │               │               │
   │               │               │               │  Item not     │
   │               │               │               │  found        │
   │               │               │               │───────────────▶
   │               │               │               │               │
   │               │               │               │  raise        │
   │               │               │               │  HTTPException│
   │               │               │               │  (404)        │
   │               │               │               │◀───────────────
   │               │               │               │               │
   │               │               │  HTTP 404     │               │
   │               │               │  {detail: "Item not found"}   │
   │               │               │◀───────────────               │
   │               │               │               │               │
   │               │  Error        │               │               │
   │               │  Response     │               │               │
   │               │◀───────────────────────────────               │
   │               │               │               │               │
   │  Catch Error  │               │               │               │
   │  Display      │               │               │               │
   │  Message      │               │               │               │
   │◀───────────────               │               │               │
   │               │               │               │               │
```

### Data Layer Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    STARTUP PHASE                             │
│                                                               │
│  1. Server starts (uvicorn main:app)                        │
│  2. Python imports main.py                                  │
│  3. main.py imports mock_data.py                            │
│  4. mock_data.py executes:                                  │
│      - Reads all JSON files from data/ directory            │
│      - Loads into Python dictionaries                       │
│      - Stores in module-level variables                     │
│  5. Data is now available in memory                         │
└─────────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────┐
│                    RUNTIME PHASE                             │
│                                                               │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ In-Memory Data Store (Python Lists/Dicts)             │ │
│  │                                                        │ │
│  │  inventory_items = [                                  │ │
│  │    {id: "1", sku: "CB-001", ...},                     │ │
│  │    {id: "2", sku: "SN-002", ...},                     │ │
│  │    ...                                                 │ │
│  │  ]                                                     │ │
│  │                                                        │ │
│  │  orders = [                                            │ │
│  │    {id: "1", order_number: "ORD001", ...},            │ │
│  │    ...                                                 │ │
│  │  ]                                                     │ │
│  │                                                        │ │
│  │  ◀─ Fast access, no I/O overhead                      │ │
│  │  ◀─ Not persistent (resets on restart)                │ │
│  └────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

### Filtering Strategy

```python
# Multi-stage filtering for optimal readability

def apply_filters(items: list, warehouse=None, category=None, status=None):
    """
    Apply filters sequentially
    Each filter operates on the output of the previous filter
    """
    filtered = items  # Start with all items
    
    # Stage 1: Warehouse filter
    if warehouse and warehouse != 'all':
        filtered = [
            item for item in filtered 
            if item.get('warehouse') == warehouse
        ]
    
    # Stage 2: Category filter
    if category and category != 'all':
        filtered = [
            item for item in filtered 
            if item.get('category', '').lower() == category.lower()
        ]
    
    # Stage 3: Status filter
    if status and status != 'all':
        filtered = [
            item for item in filtered 
            if item.get('status', '').lower() == status.lower()
        ]
    
    return filtered

# Example:
# Input: 1000 orders
# After warehouse filter: 300 orders
# After category filter: 150 orders  
# After status filter: 50 orders
# Return: 50 orders
```

---

## API Specification

### Base URL
```
Development: http://localhost:8001
Production: [Configure based on deployment]
```

### Authentication
```
Current: None (demo application)
Production: Implement JWT or OAuth2
```

### Common Query Parameters

| Parameter | Type | Values | Applies To |
|-----------|------|--------|------------|
| `warehouse` | string | `all`, `Chicago`, `Los Angeles`, `Houston`, `Denver` | Most endpoints |
| `category` | string | `all`, `Circuit Boards`, `Sensors`, `Actuators`, `Controllers` | Most endpoints |
| `status` | string | `all`, `Delivered`, `Shipped`, `Processing`, `Backordered` | Orders only |
| `month` | string | `all`, `YYYY-MM`, `Q1-2025`, `Q2-2025`, `Q3-2025`, `Q4-2025` | Orders, Dashboard |

### Endpoints

#### 1. Root
```
GET /
```

**Response:**
```json
{
  "message": "Factory Inventory Management System API",
  "version": "1.0.0"
}
```

---

#### 2. Inventory - List All Items
```
GET /api/inventory
```

**Query Parameters:**
- `warehouse` (optional): Filter by warehouse
- `category` (optional): Filter by category

**Response:**
```json
[
  {
    "id": "1",
    "sku": "CB-001",
    "name": "Industrial Circuit Board A1",
    "category": "Circuit Boards",
    "warehouse": "Chicago",
    "quantity_on_hand": 150,
    "reorder_point": 50,
    "unit_cost": 245.50,
    "location": "Aisle 3, Bin 12",
    "last_updated": "2025-01-15"
  }
]
```

---

#### 3. Inventory - Get Single Item
```
GET /api/inventory/{item_id}
```

**Path Parameters:**
- `item_id` (required): Inventory item ID

**Response:**
```json
{
  "id": "1",
  "sku": "CB-001",
  "name": "Industrial Circuit Board A1",
  "category": "Circuit Boards",
  "warehouse": "Chicago",
  "quantity_on_hand": 150,
  "reorder_point": 50,
  "unit_cost": 245.50,
  "location": "Aisle 3, Bin 12",
  "last_updated": "2025-01-15"
}
```

**Error Response (404):**
```json
{
  "detail": "Item not found"
}
```

---

#### 4. Orders - List All Orders
```
GET /api/orders
```

**Query Parameters:**
- `warehouse` (optional): Filter by warehouse
- `category` (optional): Filter by category
- `status` (optional): Filter by order status
- `month` (optional): Filter by month or quarter

**Response:**
```json
[
  {
    "id": "1",
    "order_number": "ORD001",
    "customer": "TechCorp Manufacturing",
    "items": [
      {
        "sku": "CB-001",
        "name": "Industrial Circuit Board A1",
        "quantity": 10,
        "unit_price": 245.50
      }
    ],
    "status": "Delivered",
    "order_date": "2025-01-05",
    "expected_delivery": "2025-01-12",
    "actual_delivery": "2025-01-11",
    "total_value": 2455.00,
    "warehouse": "Chicago",
    "category": "Circuit Boards"
  }
]
```

---

#### 5. Orders - Get Single Order
```
GET /api/orders/{order_id}
```

**Path Parameters:**
- `order_id` (required): Order ID

**Response:** Same as single order object above

**Error Response (404):**
```json
{
  "detail": "Order not found"
}
```

---

#### 6. Demand Forecasts
```
GET /api/demand
```

**No filters supported**

**Response:**
```json
[
  {
    "id": "1",
    "item_sku": "CB-001",
    "item_name": "Industrial Circuit Board A1",
    "current_demand": 150,
    "forecasted_demand": 180,
    "trend": "increasing",
    "period": "Q1-2025"
  }
]
```

---

#### 7. Backlog Items
```
GET /api/backlog
```

**No filters supported**

**Response:**
```json
[
  {
    "id": "1",
    "order_id": "ORD123",
    "item_sku": "CB-001",
    "item_name": "Industrial Circuit Board A1",
    "quantity_needed": 50,
    "quantity_available": 10,
    "days_delayed": 5,
    "priority": "high",
    "has_purchase_order": true
  }
]
```

---

#### 8. Dashboard Summary
```
GET /api/dashboard/summary
```

**Query Parameters:**
- `warehouse` (optional): Filter by warehouse
- `category` (optional): Filter by category
- `status` (optional): Filter by status
- `month` (optional): Filter by month/quarter

**Response:**
```json
{
  "total_inventory_value": 439073.60,
  "low_stock_items": 4,
  "pending_orders": 54,
  "total_backlog_items": 4,
  "total_orders_value": 31166853.09
}
```

---

#### 9. Spending Summary
```
GET /api/spending/summary
```

**No filters supported**

**Response:**
```json
{
  "total_spent": 1250000.00,
  "monthly_average": 104166.67,
  "largest_category": "Raw Materials",
  "largest_category_amount": 450000.00
}
```

---

#### 10. Monthly Spending
```
GET /api/spending/monthly
```

**Response:**
```json
[
  {
    "month": "2025-01",
    "total": 98500.00
  },
  {
    "month": "2025-02",
    "total": 105200.00
  }
]
```

---

#### 11. Category Spending
```
GET /api/spending/categories
```

**Response:**
```json
[
  {
    "category": "Raw Materials",
    "amount": 450000.00,
    "percentage": 36.0
  },
  {
    "category": "Equipment",
    "amount": 350000.00,
    "percentage": 28.0
  }
]
```

---

#### 12. Recent Transactions
```
GET /api/spending/transactions
```

**Response:**
```json
[
  {
    "id": "1",
    "date": "2025-03-15",
    "description": "Circuit Board Purchase",
    "category": "Raw Materials",
    "amount": 12500.00,
    "vendor": "ElectroSupply Inc."
  }
]
```

---

#### 13. Quarterly Reports
```
GET /api/reports/quarterly
```

**Response:**
```json
[
  {
    "quarter": "Q1-2025",
    "total_orders": 250,
    "total_revenue": 7800000.00,
    "delivered_orders": 230,
    "avg_order_value": 31200.00,
    "fulfillment_rate": 92.0
  }
]
```

---

#### 14. Monthly Trends
```
GET /api/reports/monthly-trends
```

**Response:**
```json
[
  {
    "month": "2025-01",
    "order_count": 85,
    "revenue": 2650000.00,
    "delivered_count": 78
  }
]
```

---

## Data Models

### Entity Relationship Diagram

```
┌─────────────────────┐         ┌─────────────────────┐
│   InventoryItem     │         │       Order         │
├─────────────────────┤         ├─────────────────────┤
│ id (PK)             │         │ id (PK)             │
│ sku                 │◀────────│ items[].sku (FK)    │
│ name                │  ref    │ order_number        │
│ category            │         │ customer            │
│ warehouse           │         │ status              │
│ quantity_on_hand    │         │ order_date          │
│ reorder_point       │         │ expected_delivery   │
│ unit_cost           │         │ actual_delivery     │
│ location            │         │ total_value         │
│ last_updated        │         │ warehouse           │
└─────────────────────┘         │ category            │
                                └─────────────────────┘
                                         │
                                         │ ref
                                         ▼
                                ┌─────────────────────┐
                                │    BacklogItem      │
                                ├─────────────────────┤
                                │ id (PK)             │
                                │ order_id (FK)       │
                                │ item_sku (FK)       │
                                │ item_name           │
                                │ quantity_needed     │
                                │ quantity_available  │
                                │ days_delayed        │
                                │ priority            │
                                │ has_purchase_order  │
                                └─────────────────────┘
                                         │
                                         │ ref
                                         ▼
                                ┌─────────────────────┐
                                │  PurchaseOrder      │
                                ├─────────────────────┤
                                │ id (PK)             │
                                │ backlog_item_id(FK) │
                                │ supplier_name       │
                                │ quantity            │
                                │ unit_cost           │
                                │ expected_delivery   │
                                │ status              │
                                │ created_date        │
                                │ notes               │
                                └─────────────────────┘

┌─────────────────────┐         ┌─────────────────────┐
│  DemandForecast     │         │    Transaction      │
├─────────────────────┤         ├─────────────────────┤
│ id (PK)             │         │ id (PK)             │
│ item_sku (FK)       │         │ date                │
│ item_name           │         │ description         │
│ current_demand      │         │ category            │
│ forecasted_demand   │         │ amount              │
│ trend               │         │ vendor              │
│ period              │         │ payment_method      │
└─────────────────────┘         │ status              │
                                └─────────────────────┘
```

### Data Validation Rules

#### InventoryItem
- `id`: Required, unique string
- `sku`: Required, unique alphanumeric code
- `name`: Required, 1-200 characters
- `category`: Required, must be valid category
- `warehouse`: Required, must be valid warehouse
- `quantity_on_hand`: Required, non-negative integer
- `reorder_point`: Required, positive integer
- `unit_cost`: Required, positive float
- `location`: Required, warehouse location format
- `last_updated`: Required, ISO 8601 date

#### Order
- `id`: Required, unique string
- `order_number`: Required, unique format "ORD###"
- `customer`: Required, 1-200 characters
- `items`: Required, non-empty array of order items
- `status`: Required, enum: Delivered/Shipped/Processing/Backordered
- `order_date`: Required, ISO 8601 date
- `expected_delivery`: Required, ISO 8601 date
- `actual_delivery`: Optional, ISO 8601 date (null if not delivered)
- `total_value`: Required, positive float
- `warehouse`: Optional, derived from items
- `category`: Optional, derived from items

#### BacklogItem
- `id`: Required, unique string
- `order_id`: Required, references Order.id
- `item_sku`: Required, references InventoryItem.sku
- `item_name`: Required, matches inventory item
- `quantity_needed`: Required, positive integer
- `quantity_available`: Required, non-negative integer
- `days_delayed`: Required, non-negative integer
- `priority`: Required, enum: high/medium/low
- `has_purchase_order`: Computed, boolean

### Sample Data Counts

```
Dataset                Count      Details
─────────────────────────────────────────────────────────────
inventory.json           43      40 unique SKUs
orders.json           1,092      12 months of orders
demand_forecasts.json    16      4 SKUs × 4 quarters
backlog_items.json        4      Current delayed items
purchase_orders.json      0      Empty (for demo)
spending.json             -      Summary + breakdown
transactions.json       100      Recent transactions
─────────────────────────────────────────────────────────────
```

---

## Testing Strategy

### Backend Tests

**Framework:** pytest  
**Location:** `tests/backend/`  
**Coverage:** API endpoints, filtering logic, data validation

#### Test Structure

```
tests/backend/
├── conftest.py                 # Shared fixtures
├── test_dashboard.py           # Dashboard endpoint tests
├── test_inventory.py           # Inventory endpoint tests
└── test_misc_endpoints.py      # Other endpoints
```

#### Running Tests

```bash
# From project root
cd tests
uv run pytest backend/ -v

# With coverage
uv run pytest backend/ --cov=server --cov-report=html
```

#### Test Coverage

```
Module                  Coverage
─────────────────────────────────
server/main.py              85%
server/mock_data.py        100%
Overall                     87%
```

#### Key Test Cases

```python
# Example test structure

def test_get_inventory_no_filters(client):
    """Should return all inventory items"""
    response = client.get("/api/inventory")
    assert response.status_code == 200
    data = response.json()
    assert len(data) > 0

def test_get_inventory_with_warehouse_filter(client):
    """Should filter by warehouse"""
    response = client.get("/api/inventory?warehouse=Chicago")
    assert response.status_code == 200
    data = response.json()
    assert all(item['warehouse'] == 'Chicago' for item in data)

def test_get_inventory_item_not_found(client):
    """Should return 404 for non-existent item"""
    response = client.get("/api/inventory/invalid-id")
    assert response.status_code == 404
```

### Frontend Tests

**Framework:** None currently implemented  
**Recommendation:** Vitest + Vue Test Utils

#### Suggested Test Structure

```
client/tests/
├── unit/
│   ├── components/
│   │   ├── FilterBar.spec.js
│   │   └── Modal.spec.js
│   └── composables/
│       └── useFilters.spec.js
└── e2e/
    ├── dashboard.spec.js
    └── orders.spec.js
```

---

## Deployment

### Development Environment

```bash
# Start both servers
./scripts/start.sh

# Or manually:
# Terminal 1 - Backend
cd server && uv run python main.py

# Terminal 2 - Frontend  
cd client && npm run dev
```

**Access:**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8001
- API Docs: http://localhost:8001/docs

### Production Build

#### Frontend

```bash
cd client
npm run build
# Output: client/dist/

# Serve with static file server
npm install -g serve
serve -s dist -p 3000
```

#### Backend

```bash
cd server

# Option 1: Direct uvicorn
uvicorn main:app --host 0.0.0.0 --port 8001 --workers 4

# Option 2: With Gunicorn (production)
pip install gunicorn
gunicorn main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8001
```

### Environment Variables

```bash
# .env file (create from .env.example)

# Backend
API_PORT=8001
API_HOST=0.0.0.0
CORS_ORIGINS=https://yourdomain.com

# Frontend
VITE_API_URL=https://api.yourdomain.com

# Production
NODE_ENV=production
PYTHON_ENV=production
```

### Docker Deployment (Recommended)

```dockerfile
# Dockerfile.backend
FROM python:3.11-slim
WORKDIR /app
COPY server/ .
RUN pip install -r requirements.txt
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001"]

# Dockerfile.frontend
FROM node:18-alpine as build
WORKDIR /app
COPY client/package*.json ./
RUN npm ci
COPY client/ .
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
```

```yaml
# docker-compose.yml
version: '3.8'

services:
  backend:
    build:
      context: .
      dockerfile: Dockerfile.backend
    ports:
      - "8001:8001"
    environment:
      - CORS_ORIGINS=http://localhost:3000

  frontend:
    build:
      context: .
      dockerfile: Dockerfile.frontend
    ports:
      - "3000:80"
    depends_on:
      - backend
```

### Cloud Deployment Options

#### Option 1: Vercel (Frontend) + Heroku (Backend)

**Frontend (Vercel):**
```bash
npm install -g vercel
cd client
vercel --prod
```

**Backend (Heroku):**
```bash
# Create Procfile
echo "web: uvicorn main:app --host 0.0.0.0 --port \$PORT" > server/Procfile

# Deploy
cd server
heroku create your-app-name
git push heroku main
```

#### Option 2: AWS Elastic Beanstalk

```bash
# Install EB CLI
pip install awsebcli

# Initialize
eb init -p python-3.11 factory-inventory-api

# Create environment
eb create production

# Deploy
eb deploy
```

#### Option 3: Railway / Render

- Push to GitHub
- Connect repository to Railway/Render
- Configure build commands
- Deploy

### Production Considerations

#### Security
- [ ] Add authentication (JWT/OAuth2)
- [ ] Implement rate limiting
- [ ] Enable HTTPS only
- [ ] Validate all inputs
- [ ] Add CSRF protection
- [ ] Use environment variables for secrets

#### Database Migration
- [ ] Replace JSON files with PostgreSQL/MongoDB
- [ ] Implement connection pooling
- [ ] Add database migrations (Alembic)
- [ ] Set up backups

#### Performance
- [ ] Add Redis caching
- [ ] Implement pagination
- [ ] Enable gzip compression
- [ ] Optimize queries
- [ ] CDN for frontend assets

#### Monitoring
- [ ] Add logging (Sentry, LogRocket)
- [ ] Set up APM (New Relic, DataDog)
- [ ] Health check endpoints
- [ ] Metrics collection

#### Scaling
- [ ] Horizontal scaling (multiple workers)
- [ ] Load balancing
- [ ] CDN distribution
- [ ] Database read replicas

---

## Appendix

### Key Files Reference

| File | Purpose | Lines |
|------|---------|-------|
| `server/main.py` | Backend API endpoints | ~310 |
| `server/mock_data.py` | Data loading logic | ~40 |
| `client/src/main.js` | Frontend entry point | ~25 |
| `client/src/App.vue` | Root component + styles | ~400 |
| `client/src/api.js` | API client | ~107 |
| `client/src/views/Dashboard.vue` | Main dashboard | ~500 |
| `client/src/views/Orders.vue` | Order management | ~400 |
| `client/src/composables/useFilters.js` | Filter state | ~100 |

### Development Commands

```bash
# Backend
cd server
uv venv                    # Create virtual environment
uv sync                    # Install dependencies
uv run python main.py      # Start server
uv run pytest              # Run tests

# Frontend
cd client
npm install                # Install dependencies
npm run dev                # Start dev server
npm run build              # Production build
npm run preview            # Preview build

# Tests
cd tests
uv run pytest backend/ -v  # Run backend tests
```

### Common Issues & Solutions

**Issue:** CORS errors in browser console  
**Solution:** Check backend CORS settings match frontend URL

**Issue:** API returns 404  
**Solution:** Verify backend server is running on port 8001

**Issue:** Filters not working  
**Solution:** Check query parameter names match backend expectations

**Issue:** Reactivity not updating  
**Solution:** Ensure using `.value` with refs in script, not in template

**Issue:** Build fails  
**Solution:** Clear node_modules and reinstall dependencies

---

## Document Metadata

**Created:** 2026-04-09  
**Author:** Generated by Claude Code  
**Version:** 1.0.0  
**Status:** Current  

**Related Documentation:**
- [README.md](README.md) - Quick start guide
- [CLAUDE.md](CLAUDE.md) - Development guidelines
- [client/CLAUDE.md](client/CLAUDE.md) - Frontend patterns
- [server/CLAUDE.md](server/CLAUDE.md) - Backend patterns
- [tests/README.md](tests/README.md) - Testing guide

---

*This documentation reflects the current state of the Factory Inventory Management System demo application. Update this file when making significant architectural changes.*
