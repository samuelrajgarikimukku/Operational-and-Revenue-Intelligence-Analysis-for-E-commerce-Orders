SELECT * FROM public.sales_data LIMIT 10

--1. Monthly Revenue Trend
SELECT 
    TO_CHAR("Date",'Month') AS Month, 
    ROUND(SUM("Amount")::numeric, 2) AS total_revenue,
    RANK() OVER(ORDER BY SUM("Amount") DESC) AS revenue_rank
FROM public.sales_data
GROUP BY TO_CHAR("Date",'Month')
ORDER BY Month;


-- 2. Order Status Analysis
SELECT
    "Status",
    COUNT(*) AS order_count,
    SUM("Amount") AS total_revenue
FROM public.sales_data
GROUP BY "Status"
ORDER BY order_count DESC;

-- 3.Revenue Lost due to Cancellations
SELECT
    ROUND(SUM("Amount")::numeric,2)AS cancelled_revenue
FROM public.sales_data
WHERE "Status" = 'cancelled';


-- 4. Category Performance (Top Categories)
SELECT
    "Category",
    ROUND(SUM("Amount")::numeric,2) AS total_revenue
FROM public.sales_data
GROUP BY "Category"
ORDER BY total_revenue DESC
LIMIT 5;


-- 5. Fulfillment Performance (Merchant vs Amazon)
SELECT
    "fulfilled-by",
    COUNT(*) AS total_orders,
    ROUND(SUM("Amount")::numeric,2) AS total_revenue,
    SUM(CASE WHEN "Status" = 'cancelled' THEN 1 ELSE 0 END) * 1.0 / COUNT(*) AS cancellation_rate
FROM public.sales_data
GROUP BY "fulfilled-by";

--6. Regional Performance (State-wise Revenue Ranking)
SELECT
    "ship-state",
    SUM("Amount") AS total_revenue,
    RANK() OVER (ORDER BY SUM("Amount") DESC) AS state_rank
FROM public.sales_data
GROUP BY "ship-state";


-- 7. Average Order Value (Monthly AOV)
SELECT
    EXTRACT(month FROM "Date") AS month,
    SUM("Amount") / COUNT(DISTINCT "Order ID") AS aov
FROM public.sales_data
GROUP BY month
ORDER BY month;









