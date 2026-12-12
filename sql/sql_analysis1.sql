use ridesense;

show tables;

select count(*) from ride_bookings;
SELECT *
FROM ride_bookings
LIMIT 10;

SELECT Booking_Status, COUNT(*) AS total_bookings
FROM ride_bookings
GROUP BY Booking_Status
ORDER BY total_bookings DESC;



-- 1]
SELECT
    COUNT(*) AS total_records,
    COUNT(DISTINCT `booking_iD`) AS unique_booking_ids,
    COUNT(DISTINCT `customer_iD`) AS unique_customers,
    COUNT(DISTINCT `booking_status`) AS status_categories
FROM ride_bookings;

-- Insights- 
-- total recored 150,000
-- unique booking_id and customer_id 128769 
-- and five staus category 




-- 2]
SELECT
    `booking_status`,
    COUNT(*) AS total_bookings,
    ROUND(
        COUNT(*) * 100.0 / (SELECT COUNT(*) FROM ride_bookings),
        2
    ) AS percentage
FROM ride_bookings
GROUP BY `booking_status`
ORDER BY total_bookings DESC;

-- insights:_
-- # booking_status, total_bookings, percentage
-- 'Completed', '93000', '62.00'
-- 'Cancelled by Driver', '27000', '18.00'
-- 'No Driver Found', '10500', '7.00'
-- 'Cancelled by Customer', '10500', '7.00'
-- 'Incomplete', '9000', '6.00  measns 62 % of the ride has ve the status as completed 


select vehicle_type,count(*) as Total_rides,
		sum(case 
				when booking_status="Completed" then 1 else 0  END ) as Total_ride_completed ,
        sum(case
			  when booking_status="completed" then booking_value else 0 END) as Revenue
              
	from ride_bookings group by(vehicle_type) 
order by Revenue desc;




select vehicle_type  as V_type ,count(*) as Total_rides,
		sum(case 
				when booking_status="completed" then 1 else 0  END ) as Total_ride_completed ,
        sum(case
			  when booking_status="completed" then booking_value else 0 END) as Revenue,
              
         (count(*)-(select
				sum(case 
				when booking_status="completed" then 1 else 0  END )))/count(*)*100  as Cancellation
from ride_bookings group by(V_type)  order by Revenue desc ;




SELECT
    vehicle_type AS V_type,
    COUNT(*) AS Total_rides,

    SUM(
        CASE
            WHEN booking_status = 'Completed' THEN 1
            ELSE 0
        END
    ) AS Total_ride_completed,

    SUM(
        CASE
            WHEN booking_status = 'Completed'
            THEN booking_value
            ELSE 0
        END
    ) AS Revenue,

    ROUND(
        SUM(
            CASE
                WHEN booking_status <> 'Completed'
                     OR booking_status IS NULL
                THEN 1
                ELSE 0
            END
        ) * 100.0 / COUNT(*),
        2
    ) AS Non_completed_percentage

FROM ride_bookings
GROUP BY vehicle_type
ORDER BY Revenue DESC;

-- The auto has the higherst revenue out of all the vehicle types -- 


-- 6]-- 
SELECT
    vehicle_type AS V_type,
    COUNT(*) AS Total_bookings,

    SUM(
        CASE
            WHEN booking_status IN (
                'Cancelled by Driver',
                'Cancelled by Customer'
            )
            THEN 1
            ELSE 0
        END
    ) AS Total_cancelled,

    ROUND(
        SUM(
            CASE
                WHEN booking_status IN (
                    'Cancelled by Driver',
                    'Cancelled by Customer'
                )
                THEN 1
                ELSE 0
            END
        ) * 100.0 / COUNT(*),
        2
    ) AS Cancellation_rate,

    SUM(
        CASE
            WHEN booking_status = 'No Driver Found'
            THEN 1
            ELSE 0
        END
    ) AS No_driver_found

FROM ride_bookings
GROUP BY vehicle_type
ORDER BY Cancellation_rate DESC;

-- question :-Which vehicle types have the highest cancellation rates?-- 
-- Key insights
-- - Highest cancellation rate: Go Sedan, at 25.29%.
-- - Lowest cancellation rate: Uber XL, at 24.48%.
-- - Most cancelled bookings: Auto, with 9,323 cancellations.
-- - Largest booking volume: Auto, with 37,419 records.

-- 7]Which pickup locations generate the most bookings, and how many of those bookings are completed?


#top ten loactions

select pickup_location,
	   count(*) as total_bookings,
	   sum(case 
                 when booking_status='Completed' 
                 then 1 
                 else 0 end )  as bookings_completed
from ride_bookings
group by pickup_location
order by total_bookings desc
limit 10;

-- the khandas region has highes no of booking of 950 out of which 600 have are completed 


SELECT
    DATE_FORMAT(`booking_date`, '%Y-%m') AS Booking_Month,
    COUNT(*) AS Total_Bookings,

    SUM(
        CASE
            WHEN `booking_status` = 'Completed'
            THEN 1
            ELSE 0
        END
    ) AS Completed_Rides,

    ROUND(
        SUM(
            CASE
                WHEN `booking_status` = 'Completed'
                THEN `booking_value`
                ELSE 0
            END
        ), 2
    ) AS Total_Revenue,

    ROUND(
        SUM(
            CASE
                WHEN `booking_status` = 'Completed'
                THEN 1
                ELSE 0
            END
        ) * 100.0 / COUNT(*),
        2
    ) AS Completion_Rate

FROM ride_bookings
GROUP BY DATE_FORMAT(`booking_date`, '%Y-%m')
ORDER BY Booking_Month;



SELECT
    'Customer' AS Cancellation_By,
    customer_cancellation_reason AS Cancellation_Reason,
    COUNT(*) AS Total_Cancellations
FROM ride_bookings
WHERE `booking_status` = 'Cancelled by Customer'
  AND customer_cancellation_reason IS NOT NULL
GROUP BY customer_cancellation_reason

UNION ALL

SELECT
    'Driver' AS Cancellation_By,
    driver_cancellation_reason AS Cancellation_Reason,
    COUNT(*) AS Total_Cancellations
FROM ride_bookings
WHERE `booking_status` = 'Cancelled by Driver'
  AND driver_cancellation_reason IS NOT NULL
GROUP BY  driver_cancellation_reason
ORDER BY Total_Cancellations DESC;

# Cancellation_By, Cancellation_Reason, Total_Cancellations
-- 'Driver', 'Customer related issue', '6837'
-- 'Driver', 'The customer was coughing/sick', '6751'
-- 'Driver', 'Personal & Car related issues', '6726'
-- 'Driver', 'More than permitted people in there', '6686'
-- 'Customer', 'Wrong Address', '2362'
-- 'Customer', 'Change of plans', '2353'
-- 'Customer', 'Driver is not moving towards pickup location', '2335'
-- 'Customer', 'Driver asked to cancel', '2295'
-- 'Customer', 'AC is not working', '1155'

    

        




