use ridesense;

-- 1]Which payment methods contribute the most revenue from completed rides?alter

select  payment_method,
		count(*) as No_of_payments_made,
        sum(
			case 
               when booking_status="Completed" and booking_status is not null
               then booking_value
               else 0
               end
			) as Revenue_by_completed_rides 
from ride_bookings where payment_method  is not null
group by payment_method
order by  Revenue_by_completed_rides desc; 

-- The maximum revenue is from upi method-- 
# payment_method, No_of_payments_made, Revenue_by_completed_rides
-- 'UPI', '45909', '21274591'
-- 'Cash', '25367', '11756071'
-- 'Uber Wallet', '12276', '5669070'
-- 'Credit Card', '10209', '4753767'
-- 'Debit Card', '8239', '3807075'
 
-- 2]-
SELECT
    CASE
        WHEN `Ride Distance` < 5 THEN 'Short (under 5 km)'
        WHEN `Ride Distance` < 15 THEN 'Medium (5–15 km)'
        WHEN `Ride Distance` < 30 THEN 'Long (15–30 km)'
        ELSE 'Very Long (30+ km)'
    END AS Distance_Category,

    COUNT(*) AS Completed_Rides,

    ROUND(AVG(`Ride Distance`), 2) AS Avg_Distance_KM,

    ROUND(AVG(`Booking Value`), 2) AS Avg_Booking_Value,

    ROUND(SUM(`Booking Value`), 2) AS Total_Revenue

FROM ride_bookings
WHERE `Booking Status` = 'Completed'
  AND `Ride Distance` IS NOT NULL
  AND `Booking Value` IS NOT NULL

GROUP BY Distance_Category
ORDER BY Avg_Booking_Value DESC;



-- 3]

SELECT
    CASE
        WHEN HOUR(`booking_time`) BETWEEN 5 AND 10 THEN 'Morning (5 AM–10 AM)'
        WHEN HOUR(`booking_time`) BETWEEN 11 AND 15 THEN 'Afternoon (11 AM–3 PM)'
        WHEN HOUR(`booking_time`) BETWEEN 16 AND 20 THEN 'Evening (4 PM–8 PM)'
        ELSE 'Night (9 PM–4 AM)'
    END AS Time_Period,

    COUNT(*) AS Total_Bookings,

    SUM(
        CASE WHEN `booking_status` = 'Completed'
        THEN 1 ELSE 0 END
    ) AS Completed_Rides,

    SUM(
        CASE WHEN `booking_status` IN (
            'Cancelled by Customer',
            'Cancelled by Driver'
        )
        THEN 1 ELSE 0 END
    ) AS Cancelled_Rides,

    ROUND(
        SUM(
            CASE WHEN `booking_status` = 'Completed'
            THEN 1 ELSE 0 END
        ) * 100.0 / COUNT(*),
        2
    ) AS Completion_Rate

FROM ride_bookings
WHERE `booking_time` IS NOT NULL
GROUP BY Time_Period
ORDER BY Total_Bookings DESC;

# Time_Period, Total_Bookings, Completed_Rides, Cancelled_Rides, Completion_Rate
-- 'Evening (4 PM–8 PM)', '53751', '33250', '13445', '61.86'
-- 'Morning (5 AM–10 AM)', '37068', '23004', '9273', '62.06'
-- 'Afternoon (11 AM–3 PM)', '36099', '22335', '9072', '61.87'
-- 'Night (9 PM–4 AM)', '23082', '14411', '5710', '62.43'



-- 4]
SELECT
    COUNT(*) AS Total_Bookings,

    SUM(CASE
        WHEN `booking_status` = 'Completed'
        THEN 1 ELSE 0
    END) AS Completed_Rides,

    SUM(CASE
        WHEN `booking_status` IN (
            'Cancelled by Customer',
            'Cancelled by Driver'
        )
        THEN 1 ELSE 0
    END) AS Cancelled_Rides,

    SUM(CASE
        WHEN `booking_status` = 'No Driver Found'
        THEN 1 ELSE 0
    END) AS No_Driver_Found,

    ROUND(
        SUM(CASE
            WHEN `booking_status` = 'Completed'
            THEN 1 ELSE 0
        END) * 100.0 / COUNT(*),
        2
    ) AS Completion_Rate,

    ROUND(
        SUM(CASE
            WHEN `booking_status` IN (
                'Cancelled by Customer',
                'Cancelled by Driver'
            )
            THEN 1 ELSE 0
        END) * 100.0 / COUNT(*),
        2
    ) AS Cancellation_Rate,

    ROUND(
        SUM(CASE
            WHEN `booking_status` = 'Completed'
            THEN COALESCE(`booking_value`, 0)
            ELSE 0
        END),
        2
    ) AS Total_Revenue,

    ROUND(
        AVG(CASE
            WHEN `booking_status` = 'Completed'
            THEN `booking_value`
        END),
        2
    ) AS Average_Completed_Ride_Value

FROM ride_bookings;

# Total_Bookings, Completed_Rides, Cancelled_Rides, No_Driver_Found, Completion_Rate, Cancellation_Rate, Total_Revenue, Average_Completed_Ride_Value
-- '150000', '93000', '37500', '10500', '62.00', '25.00', '47260574', '508.18'

-- 5]
SELECT
    `pickup_location` AS Pickup_Location,

    COUNT(*) AS Completed_Rides,

    ROUND(
        SUM(`booking_value`),
        2
    ) AS Total_Revenue,

    ROUND(
        AVG(`booking_value`),
        2
    ) AS Average_Ride_Value,

    ROUND(
        AVG(`ride_distance_km`),
        2
    ) AS Average_Distance

FROM ride_bookings
WHERE `booking_status` = 'Completed'
  AND `pickup_location` IS NOT NULL
  AND `booking_value` IS NOT NULL

GROUP BY `pickup_location`
ORDER BY Total_Revenue DESC
LIMIT 10;


-- 6}
SELECT
    `customer_id`,
    COUNT(*) AS Total_Bookings,

    SUM(
        CASE
            WHEN `booking_status` = 'Completed'
            THEN 1 ELSE 0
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
    ) AS Total_Revenue

FROM ride_bookings
WHERE `customer_id` IS NOT NULL
GROUP BY `customer_id`
HAVING COUNT(*) > 1
ORDER BY Total_Bookings DESC
LIMIT 20;

#custmoer wise ride booking and ride completed along with the tolat reveue 
-- the custoemr with the customre id 'CID6468528' has the hioghest total revenue 







    
            
            
             