USE ridesense;

CREATE OR REPLACE VIEW vw_ride_kpis AS
SELECT
    COUNT(*) AS total_bookings,

    SUM(CASE
        WHEN  booking_status = 'Completed'
        THEN 1 ELSE 0
    END) AS completed_rides,

    SUM(CASE
        WHEN  booking_status IN (
            'Cancelled by Customer',
            'Cancelled by Driver'
        )
        THEN 1 ELSE 0
    END) AS cancelled_rides,

    SUM(CASE
        WHEN booking_status = 'No Driver Found'
        THEN 1 ELSE 0
    END) AS no_driver_found,

    ROUND(
        100.0 * SUM(CASE
            WHEN booking_status = 'Completed'
            THEN 1 ELSE 0
        END) / NULLIF(COUNT(*), 0),
        2
    ) AS completion_rate_pct,

    ROUND(
        100.0 * SUM(CASE
            WHEN booking_status IN (
                'Cancelled by Customer',
                'Cancelled by Driver'
            )
            THEN 1 ELSE 0
        END) / NULLIF(COUNT(*), 0),
        2
    ) AS cancellation_rate_pct,

    ROUND(
        SUM(CASE
            WHEN booking_status = 'Completed'
            THEN COALESCE(booking_value, 0)
            ELSE 0
        END),
        2
    ) AS completed_booking_revenue

FROM ride_bookings;


SELECT * FROM vw_ride_kpis;

# total_bookings, completed_rides, cancelled_rides, no_driver_found, completion_rate_pct, cancellation_rate_pct, completed_booking_revenue
-- '150000', '93000', '37500', '10500', '62.00', '25.00', '47260574'



USE ridesense;

CREATE OR REPLACE VIEW vw_vehicle_performance AS
SELECT
    `Vehicle Type` AS vehicle_type,
    COUNT(*) AS total_bookings,

    SUM(CASE
        WHEN `Booking Status` = 'Completed'
        THEN 1 ELSE 0
    END) AS completed_rides,

    SUM(CASE
        WHEN `Booking Status` IN (
            'Cancelled by Customer',
            'Cancelled by Driver'
        )
        THEN 1 ELSE 0
    END) AS cancelled_rides,

    ROUND(
        SUM(CASE
            WHEN `Booking Status` = 'Completed'
            THEN COALESCE(`Booking Value`, 0)
            ELSE 0
        END),
        2
    ) AS completed_booking_revenue,

    ROUND(
        AVG(CASE
            WHEN `Booking Status` = 'Completed'
            THEN `Booking Value`
        END),
        2
    ) AS avg_completed_booking_value,

    ROUND(
        100.0 * SUM(CASE
            WHEN `Booking Status` IN (
                'Cancelled by Customer',
                'Cancelled by Driver'
            )
            THEN 1 ELSE 0
        END) / NULLIF(COUNT(*), 0),
        2
    ) AS cancellation_rate_pct

FROM ride_bookings
GROUP BY `Vehicle Type`;



CREATE OR REPLACE VIEW vw_monthly_performance AS
SELECT
    DATE_FORMAT(`booking_date`, '%Y-%m') AS booking_month,
    COUNT(*) AS total_bookings,

    SUM(CASE
        WHEN `booking_status` = 'Completed'
        THEN 1 ELSE 0
    END) AS completed_rides,

    ROUND(
        SUM(CASE
            WHEN `booking_status` = 'Completed'
            THEN COALESCE(`booking_value`, 0)
            ELSE 0
        END),
        2
    ) AS completed_booking_revenue

FROM ride_bookings
GROUP BY DATE_FORMAT(`booking_date`, '%Y-%m');

SELECT *
FROM vw_monthly_performance
ORDER BY booking_month;




USE ridesense;

CREATE OR REPLACE VIEW vw_vehicle_performance AS
SELECT
    vehicle_type AS v_type,
    COUNT(*) AS total_bookings,

    SUM(CASE
        WHEN `booking_status` = 'Completed'
        THEN 1 ELSE 0
    END) AS completed_rides,

    SUM(CASE
        WHEN `booking_status` IN (
            'Cancelled by Customer',
            'Cancelled by Driver'
        )
        THEN 1 ELSE 0
    END) AS cancelled_rides,

    ROUND(
        SUM(CASE
            WHEN `booking_status` = 'Completed'
            THEN COALESCE(`booking_value`, 0)
            ELSE 0
        END),
        2
    ) AS completed_booking_revenue,

    ROUND(
        AVG(CASE
            WHEN `booking_status` = 'Completed'
            THEN `booking_value`
        END),
        2
    ) AS avg_completed_booking_value,

    ROUND(
        100.0 * SUM(CASE
            WHEN `booking_status` IN (
                'Cancelled by Customer',
                'Cancelled by Driver'
            )
            THEN 1 ELSE 0
        END) / NULLIF(COUNT(*), 0),
        2
    ) AS cancellation_rate_pct

FROM ride_bookings
GROUP BY vehicle_type;

SELECT *
FROM vw_vehicle_performance
ORDER BY completed_booking_revenue DESC


