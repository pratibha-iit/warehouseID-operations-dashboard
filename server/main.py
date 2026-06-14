from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
from pydantic import BaseModel, Field
from datetime import datetime

from mock_data import (
    inventory_items,
    orders,
    demand_forecasts,
    backlog_items,
    spending_summary,
    monthly_spending,
    category_spending,
    recent_transactions,
    purchase_orders
)

app = FastAPI(
    title="WarehouseIQ Operations Intelligence API",
    description="Smart warehouse backend API for inventory monitoring, order tracking, demand forecasting, spending analytics, backlog management, purchase orders, low-stock alerts, and operational reports.",
    version="2.0.0"
)

# ------------------------------------------------------------
# CORS CONFIGURATION
# ------------------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ------------------------------------------------------------
# QUARTER MAPPING
# ------------------------------------------------------------

QUARTER_MAP = {
    "Q1-2025": ["2025-01", "2025-02", "2025-03"],
    "Q2-2025": ["2025-04", "2025-05", "2025-06"],
    "Q3-2025": ["2025-07", "2025-08", "2025-09"],
    "Q4-2025": ["2025-10", "2025-11", "2025-12"],
}

# ------------------------------------------------------------
# HELPER FUNCTIONS
# ------------------------------------------------------------

def filter_by_month(items: list, month: Optional[str]) -> list:
    """Filter list items by month or quarter using order_date field."""
    if not month or month == "all":
        return items

    if month.startswith("Q"):
        months = QUARTER_MAP.get(month, [])
        return [
            item for item in items
            if any(m in item.get("order_date", "") for m in months)
        ]

    return [
        item for item in items
        if month in item.get("order_date", "")
    ]


def apply_filters(
    items: list,
    warehouse: Optional[str] = None,
    category: Optional[str] = None,
    status: Optional[str] = None
) -> list:
    """Apply common filters for warehouse, category, and status."""
    filtered = items

    if warehouse and warehouse != "all":
        filtered = [
            item for item in filtered
            if item.get("warehouse", "").lower() == warehouse.lower()
        ]

    if category and category != "all":
        filtered = [
            item for item in filtered
            if item.get("category", "").lower() == category.lower()
        ]

    if status and status != "all":
        filtered = [
            item for item in filtered
            if item.get("status", "").lower() == status.lower()
        ]

    return filtered


def calculate_stock_status(item: dict) -> str:
    """Return stock status based on reorder point."""
    quantity = item.get("quantity_on_hand", 0)
    reorder_point = item.get("reorder_point", 0)

    if quantity == 0:
        return "Out of Stock"

    if quantity <= reorder_point:
        return "Low Stock"

    return "Healthy"


# ------------------------------------------------------------
# PYDANTIC MODELS
# ------------------------------------------------------------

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


class Order(BaseModel):
    id: str
    order_number: str
    customer: str
    items: List[dict]
    status: str
    order_date: str
    expected_delivery: str
    total_value: float
    actual_delivery: Optional[str] = None
    warehouse: Optional[str] = None
    category: Optional[str] = None


class DemandForecast(BaseModel):
    id: str
    item_sku: str
    item_name: str
    current_demand: int
    forecasted_demand: int
    trend: str
    period: str


class BacklogItem(BaseModel):
    id: str
    order_id: str
    item_sku: str
    item_name: str
    quantity_needed: int
    quantity_available: int
    days_delayed: int
    priority: str
    has_purchase_order: Optional[bool] = False


class PurchaseOrder(BaseModel):
    id: str
    backlog_item_id: str
    supplier_name: str
    quantity: int
    unit_cost: float
    expected_delivery_date: str
    status: str
    created_date: str
    notes: Optional[str] = None


class CreatePurchaseOrderRequest(BaseModel):
    backlog_item_id: str
    supplier_name: str
    quantity: int = Field(..., gt=0)
    unit_cost: float = Field(..., gt=0)
    expected_delivery_date: str
    notes: Optional[str] = None


class Task(BaseModel):
    id: str
    title: str
    description: Optional[str] = None
    status: str = "pending"
    priority: Optional[str] = "medium"
    created_at: str


class CreateTaskRequest(BaseModel):
    title: str
    description: Optional[str] = None
    priority: Optional[str] = "medium"


# ------------------------------------------------------------
# IN-MEMORY TASK DATA
# ------------------------------------------------------------

tasks = [
    {
        "id": "1",
        "title": "Review low-stock inventory items",
        "description": "Check items below reorder point and prepare procurement plan.",
        "status": "pending",
        "priority": "high",
        "created_at": "2025-09-30T09:00:00"
    },
    {
        "id": "2",
        "title": "Analyze Q3 order fulfillment rate",
        "description": "Review quarterly report and identify delayed orders.",
        "status": "pending",
        "priority": "medium",
        "created_at": "2025-09-30T10:00:00"
    }
]

# ------------------------------------------------------------
# ROOT AND HEALTH ENDPOINTS
# ------------------------------------------------------------

@app.get("/")
def root():
    return {
        "message": "WarehouseIQ Operations Intelligence API",
        "version": "2.0.0",
        "status": "running",
        "docs": "/docs"
    }


@app.get("/api/health")
def health_check():
    """Health check endpoint for frontend API status badge."""
    return {
        "status": "online",
        "service": "WarehouseIQ Operations Intelligence API",
        "version": "2.0.0",
        "timestamp": datetime.now().isoformat()
    }

# ------------------------------------------------------------
# INVENTORY ENDPOINTS
# ------------------------------------------------------------

@app.get("/api/inventory", response_model=List[InventoryItem])
def get_inventory(
    warehouse: Optional[str] = None,
    category: Optional[str] = None
):
    """Get all inventory items with optional warehouse and category filtering."""
    return apply_filters(inventory_items, warehouse, category)


@app.get("/api/inventory/low-stock")
def get_low_stock_items(
    warehouse: Optional[str] = None,
    category: Optional[str] = None
):
    """Get inventory items where available stock is below or equal to reorder point."""
    filtered_inventory = apply_filters(inventory_items, warehouse, category)

    low_stock_items = [
        {
            **item,
            "stock_status": calculate_stock_status(item),
            "stock_gap": max(item["reorder_point"] - item["quantity_on_hand"], 0)
        }
        for item in filtered_inventory
        if item["quantity_on_hand"] <= item["reorder_point"]
    ]

    return {
        "count": len(low_stock_items),
        "items": low_stock_items
    }


@app.get("/api/inventory/analytics")
def get_inventory_analytics(
    warehouse: Optional[str] = None,
    category: Optional[str] = None
):
    """Get inventory analytics for dashboard and reporting."""
    filtered_inventory = apply_filters(inventory_items, warehouse, category)

    total_items = len(filtered_inventory)
    total_units = sum(item["quantity_on_hand"] for item in filtered_inventory)
    total_inventory_value = sum(
        item["quantity_on_hand"] * item["unit_cost"]
        for item in filtered_inventory
    )

    low_stock_count = len([
        item for item in filtered_inventory
        if item["quantity_on_hand"] <= item["reorder_point"]
    ])

    out_of_stock_count = len([
        item for item in filtered_inventory
        if item["quantity_on_hand"] == 0
    ])

    category_breakdown = {}
    warehouse_breakdown = {}

    for item in filtered_inventory:
        category_name = item["category"]
        warehouse_name = item["warehouse"]

        category_breakdown[category_name] = category_breakdown.get(category_name, 0) + item["quantity_on_hand"]
        warehouse_breakdown[warehouse_name] = warehouse_breakdown.get(warehouse_name, 0) + item["quantity_on_hand"]

    return {
        "total_items": total_items,
        "total_units": total_units,
        "total_inventory_value": round(total_inventory_value, 2),
        "low_stock_count": low_stock_count,
        "out_of_stock_count": out_of_stock_count,
        "category_breakdown": category_breakdown,
        "warehouse_breakdown": warehouse_breakdown
    }


@app.get("/api/inventory/high-value")
def get_high_value_inventory(
    limit: int = Query(default=5, ge=1, le=20)
):
    """Get highest value inventory items based on quantity and unit cost."""
    inventory_with_value = []

    for item in inventory_items:
        item_copy = dict(item)
        item_copy["stock_value"] = round(
            item["quantity_on_hand"] * item["unit_cost"],
            2
        )
        item_copy["stock_status"] = calculate_stock_status(item)
        inventory_with_value.append(item_copy)

    sorted_items = sorted(
        inventory_with_value,
        key=lambda x: x["stock_value"],
        reverse=True
    )

    return sorted_items[:limit]


@app.get("/api/inventory/{item_id}", response_model=InventoryItem)
def get_inventory_item(item_id: str):
    """Get a specific inventory item by ID."""
    item = next((item for item in inventory_items if item["id"] == item_id), None)

    if not item:
        raise HTTPException(status_code=404, detail="Inventory item not found")

    return item

# ------------------------------------------------------------
# ORDER ENDPOINTS
# ------------------------------------------------------------

@app.get("/api/orders", response_model=List[Order])
def get_orders(
    warehouse: Optional[str] = None,
    category: Optional[str] = None,
    status: Optional[str] = None,
    month: Optional[str] = None
):
    """Get all orders with optional filtering."""
    filtered_orders = apply_filters(orders, warehouse, category, status)
    filtered_orders = filter_by_month(filtered_orders, month)
    return filtered_orders


@app.get("/api/orders/analytics")
def get_order_analytics(
    warehouse: Optional[str] = None,
    category: Optional[str] = None,
    month: Optional[str] = None
):
    """Get order analytics by revenue, order count, and status breakdown."""
    filtered_orders = apply_filters(orders, warehouse, category)
    filtered_orders = filter_by_month(filtered_orders, month)

    status_breakdown = {}
    total_revenue = 0

    for order in filtered_orders:
        status_name = order["status"]
        status_breakdown[status_name] = status_breakdown.get(status_name, 0) + 1
        total_revenue += order.get("total_value", 0)

    average_order_value = (
        total_revenue / len(filtered_orders)
        if filtered_orders
        else 0
    )

    return {
        "total_orders": len(filtered_orders),
        "total_revenue": round(total_revenue, 2),
        "average_order_value": round(average_order_value, 2),
        "status_breakdown": status_breakdown
    }


@app.get("/api/orders/{order_id}", response_model=Order)
def get_order(order_id: str):
    """Get a specific order by ID."""
    order = next((order for order in orders if order["id"] == order_id), None)

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    return order

# ------------------------------------------------------------
# DEMAND FORECAST ENDPOINTS
# ------------------------------------------------------------

@app.get("/api/demand", response_model=List[DemandForecast])
def get_demand_forecasts():
    """Get demand forecasts."""
    return demand_forecasts


@app.get("/api/demand/analytics")
def get_demand_analytics():
    """Get demand forecasting summary."""
    total_current_demand = sum(item["current_demand"] for item in demand_forecasts)
    total_forecasted_demand = sum(item["forecasted_demand"] for item in demand_forecasts)

    trend_breakdown = {}

    for item in demand_forecasts:
        trend = item["trend"]
        trend_breakdown[trend] = trend_breakdown.get(trend, 0) + 1

    demand_change_percent = 0

    if total_current_demand > 0:
        demand_change_percent = (
            (total_forecasted_demand - total_current_demand)
            / total_current_demand
        ) * 100

    return {
        "total_current_demand": total_current_demand,
        "total_forecasted_demand": total_forecasted_demand,
        "demand_change_percent": round(demand_change_percent, 2),
        "trend_breakdown": trend_breakdown
    }

# ------------------------------------------------------------
# BACKLOG ENDPOINTS
# ------------------------------------------------------------

@app.get("/api/backlog", response_model=List[BacklogItem])
def get_backlog():
    """Get backlog items with purchase order status."""
    result = []

    for item in backlog_items:
        item_dict = dict(item)
        has_po = any(
            po["backlog_item_id"] == item["id"]
            for po in purchase_orders
        )
        item_dict["has_purchase_order"] = has_po
        result.append(item_dict)

    return result


@app.get("/api/backlog/analytics")
def get_backlog_analytics():
    """Get backlog summary and priority breakdown."""
    priority_breakdown = {}
    total_quantity_needed = 0
    total_quantity_available = 0

    for item in backlog_items:
        priority = item["priority"]
        priority_breakdown[priority] = priority_breakdown.get(priority, 0) + 1
        total_quantity_needed += item["quantity_needed"]
        total_quantity_available += item["quantity_available"]

    delayed_items = [
        item for item in backlog_items
        if item["days_delayed"] > 0
    ]

    return {
        "total_backlog_items": len(backlog_items),
        "delayed_items": len(delayed_items),
        "total_quantity_needed": total_quantity_needed,
        "total_quantity_available": total_quantity_available,
        "priority_breakdown": priority_breakdown
    }

# ------------------------------------------------------------
# PURCHASE ORDER ENDPOINTS
# ------------------------------------------------------------

@app.get("/api/purchase-orders", response_model=List[PurchaseOrder])
def get_purchase_orders():
    """Get all purchase orders."""
    return purchase_orders


@app.post("/api/purchase-orders", response_model=PurchaseOrder)
def create_purchase_order(request: CreatePurchaseOrderRequest):
    """Create purchase order for a backlog item."""
    backlog_item = next(
        (item for item in backlog_items if item["id"] == request.backlog_item_id),
        None
    )

    if not backlog_item:
        raise HTTPException(status_code=404, detail="Backlog item not found")

    new_po = {
        "id": str(len(purchase_orders) + 1),
        "backlog_item_id": request.backlog_item_id,
        "supplier_name": request.supplier_name,
        "quantity": request.quantity,
        "unit_cost": request.unit_cost,
        "expected_delivery_date": request.expected_delivery_date,
        "status": "Created",
        "created_date": datetime.now().strftime("%Y-%m-%d"),
        "notes": request.notes
    }

    purchase_orders.append(new_po)
    return new_po

# ------------------------------------------------------------
# DASHBOARD ENDPOINT
# ------------------------------------------------------------

@app.get("/api/dashboard/summary")
def get_dashboard_summary(
    warehouse: Optional[str] = None,
    category: Optional[str] = None,
    status: Optional[str] = None,
    month: Optional[str] = None
):
    """Get summary statistics for main dashboard."""
    filtered_inventory = apply_filters(inventory_items, warehouse, category)

    filtered_orders = apply_filters(orders, warehouse, category, status)
    filtered_orders = filter_by_month(filtered_orders, month)

    total_inventory_value = sum(
        item["quantity_on_hand"] * item["unit_cost"]
        for item in filtered_inventory
    )

    low_stock_items = len([
        item for item in filtered_inventory
        if item["quantity_on_hand"] <= item["reorder_point"]
    ])

    pending_orders = len([
        order for order in filtered_orders
        if order["status"] in ["Processing", "Backordered"]
    ])

    total_orders_value = sum(
        order["total_value"]
        for order in filtered_orders
    )

    return {
        "total_inventory_value": round(total_inventory_value, 2),
        "low_stock_items": low_stock_items,
        "pending_orders": pending_orders,
        "total_backlog_items": len(backlog_items),
        "total_orders_value": round(total_orders_value, 2)
    }

# ------------------------------------------------------------
# SPENDING ENDPOINTS
# ------------------------------------------------------------

@app.get("/api/spending/summary")
def get_spending_summary():
    """Get spending summary statistics."""
    return spending_summary


@app.get("/api/spending/monthly")
def get_monthly_spending():
    """Get monthly spending breakdown."""
    return monthly_spending


@app.get("/api/spending/categories")
def get_category_spending():
    """Get spending by category."""
    return category_spending


@app.get("/api/spending/transactions")
def get_recent_transactions():
    """Get recent spending transactions."""
    return recent_transactions

# ------------------------------------------------------------
# REPORT ENDPOINTS
# ------------------------------------------------------------

@app.get("/api/reports/quarterly")
def get_quarterly_reports():
    """Get quarterly performance reports."""
    quarters = {}

    for order in orders:
        order_date = order.get("order_date", "")

        if any(m in order_date for m in QUARTER_MAP["Q1-2025"]):
            quarter = "Q1-2025"
        elif any(m in order_date for m in QUARTER_MAP["Q2-2025"]):
            quarter = "Q2-2025"
        elif any(m in order_date for m in QUARTER_MAP["Q3-2025"]):
            quarter = "Q3-2025"
        elif any(m in order_date for m in QUARTER_MAP["Q4-2025"]):
            quarter = "Q4-2025"
        else:
            continue

        if quarter not in quarters:
            quarters[quarter] = {
                "quarter": quarter,
                "total_orders": 0,
                "total_revenue": 0,
                "delivered_orders": 0,
                "avg_order_value": 0,
                "fulfillment_rate": 0
            }

        quarters[quarter]["total_orders"] += 1
        quarters[quarter]["total_revenue"] += order.get("total_value", 0)

        if order.get("status") == "Delivered":
            quarters[quarter]["delivered_orders"] += 1

    result = []

    for _, data in quarters.items():
        if data["total_orders"] > 0:
            data["avg_order_value"] = round(
                data["total_revenue"] / data["total_orders"],
                2
            )
            data["fulfillment_rate"] = round(
                (data["delivered_orders"] / data["total_orders"]) * 100,
                1
            )
            data["total_revenue"] = round(data["total_revenue"], 2)

        result.append(data)

    result.sort(key=lambda x: x["quarter"])
    return result


@app.get("/api/reports/monthly-trends")
def get_monthly_trends():
    """Get month-over-month order and revenue trends."""
    months = {}

    for order in orders:
        order_date = order.get("order_date", "")

        if not order_date:
            continue

        month = order_date[:7]

        if month not in months:
            months[month] = {
                "month": month,
                "order_count": 0,
                "revenue": 0,
                "delivered_count": 0
            }

        months[month]["order_count"] += 1
        months[month]["revenue"] += order.get("total_value", 0)

        if order.get("status") == "Delivered":
            months[month]["delivered_count"] += 1

    result = list(months.values())

    for item in result:
        item["revenue"] = round(item["revenue"], 2)

    result.sort(key=lambda x: x["month"])
    return result

# ------------------------------------------------------------
# TASK ENDPOINTS
# ------------------------------------------------------------

@app.get("/api/tasks", response_model=List[Task])
def get_tasks():
    """Get operational task list."""
    return tasks


@app.post("/api/tasks", response_model=Task)
def create_task(request: CreateTaskRequest):
    """Create a new operational task."""
    new_task = {
        "id": str(len(tasks) + 1),
        "title": request.title,
        "description": request.description,
        "status": "pending",
        "priority": request.priority,
        "created_at": datetime.now().isoformat()
    }

    tasks.insert(0, new_task)
    return new_task


@app.delete("/api/tasks/{task_id}")
def delete_task(task_id: str):
    """Delete task by ID."""
    task = next((task for task in tasks if task["id"] == task_id), None)

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    tasks.remove(task)

    return {
        "message": "Task deleted successfully",
        "task_id": task_id
    }


@app.patch("/api/tasks/{task_id}/toggle", response_model=Task)
def toggle_task(task_id: str):
    """Toggle task status between pending and completed."""
    task = next((task for task in tasks if task["id"] == task_id), None)

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    task["status"] = (
        "completed"
        if task["status"] == "pending"
        else "pending"
    )

    return task

# ------------------------------------------------------------
# APP RUNNER
# ------------------------------------------------------------

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8001
    )