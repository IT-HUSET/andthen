SELECT customer.territory, SUM(orders.amount) AS sales
FROM orders
JOIN customer ON customer.id = orders.customer_id
WHERE orders.placed_at >= :period_start AND orders.placed_at < :period_end
GROUP BY customer.territory
