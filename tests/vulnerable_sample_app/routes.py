"""Route fixture with IDOR risk."""
@app.get("/orders/{order_id}")
def view_order(order_id):
    return {"order_id": order_id}
