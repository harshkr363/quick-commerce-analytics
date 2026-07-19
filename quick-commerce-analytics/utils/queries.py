overview_query = """
SELECT *
FROM analytics_view;
"""

revenue_query = """
SELECT ROUND(SUM(Revenue),2) AS Revenue
FROM analytics_view;
"""

orders_query = """
SELECT COUNT(DISTINCT Order_ID) AS Orders
FROM analytics_view;
"""

customers_query = """
SELECT COUNT(DISTINCT Customer_ID) AS Customers
FROM analytics_view;
"""

profit_query = """
SELECT ROUND(SUM(Profit),2) AS Profit
FROM analytics_view;
"""

revenue_trend_query = """
SELECT
Order_Date,
SUM(Revenue) AS Revenue
FROM analytics_view
GROUP BY Order_Date
ORDER BY Order_Date;
"""

signups_trend_query = """
SELECT
Order_Date,
COUNT(DISTINCT Customer_ID) AS New_Signups
FROM analytics_view
GROUP BY Order_Date
ORDER BY Order_Date;
"""

category_sales_query = """
SELECT
Category,
SUM(Revenue) AS Revenue
FROM analytics_view
GROUP BY Category
ORDER BY Revenue DESC;
"""

payment_query = """
SELECT
Payment_Method,
COUNT(*) AS Orders
FROM analytics_view
GROUP BY Payment_Method
ORDER BY Orders DESC;
"""

top_products_query = """
SELECT
    Product_Name,
    Category,
    SUM(Quantity) AS Units_Sold,
    SUM(Revenue) AS Revenue
FROM analytics_view
GROUP BY Product_Name, Category
ORDER BY Revenue DESC
LIMIT 6;
"""

rating_query = """
SELECT
Customer_Rating,
COUNT(*) AS Orders
FROM analytics_view
GROUP BY Customer_Rating
ORDER BY Customer_Rating;
"""

delivery_query = """
SELECT
Delivery_Status,
COUNT(*) AS Orders
FROM analytics_view
GROUP BY Delivery_Status;
"""

monthly_sales_query = """
SELECT
strftime('%Y-%m', Order_Date) AS Month,
SUM(Revenue) AS Revenue,
SUM(Profit) AS Profit
FROM analytics_view
GROUP BY Month
ORDER BY Month;
"""

store_revenue_query = """
SELECT
Store_Name,
SUM(Revenue) AS Revenue,
COUNT(DISTINCT Order_ID) AS Orders
FROM analytics_view
GROUP BY Store_Name
ORDER BY Revenue DESC;
"""

recent_orders_query = """
SELECT
Order_ID,
Customer_ID,
Store_Name,
Category,
Product_Name,
Revenue,
Delivery_Status,
Order_Date
FROM analytics_view
ORDER BY Order_ID DESC
LIMIT 6;
"""

# Best Category
best_category_query = """
SELECT Category,
SUM(Revenue) AS Revenue
FROM analytics_view
GROUP BY Category
ORDER BY Revenue DESC
LIMIT 1;
"""

# Most Used Payment Method
payment_method_query = """
SELECT Payment_Method,
COUNT(*) AS Orders
FROM analytics_view
GROUP BY Payment_Method
ORDER BY Orders DESC
LIMIT 1;
"""

# Average Rating
average_rating_query = """
SELECT ROUND(AVG(Customer_Rating),2) AS Rating
FROM analytics_view;
"""

# Delivery Success
delivery_success_query = """
SELECT
ROUND(
SUM(CASE WHEN Delivery_Status='Delivered' THEN 1 ELSE 0 END) * 100.0 / COUNT(*)
,2) AS Success
FROM analytics_view;
"""
