-- 1. A list of the distinct countries where customers are located, sorted alphabetically
SELECT DISTINCT(Country)
FROM Customers
ORDER BY Country ASC;

-- 2. The NUMBER of distinct countries where customers are located
SELECT COUNT(DISTINCT Country)
FROM Customers;

-- 3. The NUMBER of orders that have been made by the customer with id 'FRANK'
SELECT COUNT(Orders)
FROM Orders
WHERE CustomerID = 'FRANK';

-- 4. The id and name of products that are NOT discontinued but ARE out of stock
SELECT ProductID, ProductName 
FROM Products
WHERE 
	Discontinued != 1 AND
	UnitsInStock = 0;

-- 5. The id, name, units in stock, and units on order of products that are
--    NOT discontinued, and: either not in stock or have more units on order than are in stock
SELECT ProductID, ProductName, UnitsInStock, UnitsOnOrder
FROM Products
WHERE
	Discontinued != 0 AND
	UnitsInStock = 0 OR UnitsOnOrder > UnitsInStock;

-- 6. A list of DISTINCT ids of customers who made orders in December
SELECT DISTINCT CustomerID
FROM Orders
WHERE STRFTIME('%m', OrderDate) = '12';

-- 7. The company, name, title, and phone number of North American customers	
SELECT CompanyName, ContactName, ContactTitle, Phone 
FROM Customers
WHERE Country = 'USA';

-- 8. The name of companies with NO fax number
SELECT DISTINCT CompanyName, Fax
FROM Customers
WHERE Fax IS NULL;

-- 9. The id, name, and unit price of the 5 most expensive products.
--    The unit price must be displayed with the heading 'Price',
--    it must show and dollar sign, and be rounded to the nearest dollar.
SELECT ProductID, ProductName, '$' || ROUND(UnitPrice, 0) AS Price
FROM PRODUCTS 
ORDER BY UnitPrice DESC
LIMIT 5;