SELECT COUNT(*)
FROM public.nyc311_requests;

SELECT *
FROM public.nyc311_requests;

SELECT
    COUNT(*) AS total_records,
    COUNT(*) FILTER (WHERE agency IS NULL) AS missing_agency,
    COUNT(*) FILTER (WHERE complaint_type IS NULL) AS missing_complaint_type,
    COUNT(*) FILTER (WHERE borough IS NULL) AS missing_borough,
    COUNT(*) FILTER (WHERE latitude IS NULL) AS missing_latitude,
    COUNT(*) FILTER (WHERE longitude IS NULL) AS missing_longitude,
    COUNT(*) FILTER (WHERE closed_date IS NULL) AS missing_closed_date,
    COUNT(*) FILTER (WHERE resolution_hours IS NULL) AS missing_resolution_hours
FROM public.nyc311_requests;

--1

SELECT COUNT(DISTINCT unique_key) AS total_distinct_requests
FROM public.nyc311_requests;
--2
SELECT complaint_type, COUNT(*) AS total_complaints
FROM public.nyc311_requests
GROUP BY complaint_type
ORDER BY total_complaints DESC
LIMIT 10;
--3
SELECT
    agency,
    agency_name,
    COUNT(*) AS total_requests
FROM public.nyc311_requests
GROUP BY agency, agency_name
ORDER BY total_requests DESC;
--4
SELECT
    agency,
    agency_name,
    COUNT(*) AS total_requests
FROM public.nyc311_requests
GROUP BY agency, agency_name
ORDER BY total_requests DESC;

--5
SELECT
    created_year,
    created_month,
    COUNT(*) AS total_requests
FROM public.nyc311_requests
GROUP BY created_year, created_month
ORDER BY created_year ASC, created_month ASC;

--6
SELECT
    created_weekday,
    created_hour,
    COUNT(*) AS total_requests
FROM public.nyc311_requests
GROUP BY created_weekday, created_hour
ORDER BY created_weekday, created_hour;

--7
SELECT status, COUNT(*) AS total
FROM nyc311_requests
GROUP BY status
ORDER BY total DESC;
--8
SELECT
    COUNT(*) AS total_records,
    ROUND(AVG(resolution_hours)::numeric, 2) AS average_hours,
    ROUND(MIN(resolution_hours)::numeric, 2) AS minimum_hours,
    ROUND(MAX(resolution_hours)::numeric, 2) AS maximum_hours,
    ROUND(STDDEV(resolution_hours)::numeric, 2) AS standard_deviation
FROM nyc311_requests
WHERE resolution_hours >= 0;
--9
SELECT
    complaint_type,
    ROUND(
        PERCENTILE_CONT(0.5)
        WITHIN GROUP (ORDER BY resolution_hours)::numeric, 2
    ) AS median_hours
FROM nyc311_requests
WHERE resolution_hours >= 0
GROUP BY complaint_type
ORDER BY median_hours DESC;
--10
SELECT
    agency,
    ROUND(
        PERCENTILE_CONT(0.5)
        WITHIN GROUP (ORDER BY resolution_hours)::numeric, 2
    ) AS median_hours
FROM nyc311_requests
WHERE resolution_hours >= 0
GROUP BY agency
ORDER BY median_hours DESC;
--11
WITH values_table AS (
    SELECT
        PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY resolution_hours) AS q1,
        PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY resolution_hours) AS q3
    FROM nyc311_requests
    WHERE resolution_hours >= 0
)
SELECT *
FROM nyc311_requests, values_table
WHERE resolution_hours > q3 + 1.5 * (q3 - q1)
ORDER BY resolution_hours DESC;
--12
SELECT
    CASE
        WHEN resolution_hours <= 24 THEN '0-24 Hours'
        WHEN resolution_hours <= 48 THEN '24-48 Hours'
        WHEN resolution_hours <= 72 THEN '48-72 Hours'
        ELSE 'Above 72 Hours'
    END AS time_range,
    COUNT(*) AS total
FROM nyc311_requests
WHERE resolution_hours >= 0
GROUP BY time_range
ORDER BY MIN(resolution_hours);
--13
SELECT
    ROUND(latitude::numeric, 3) AS latitude,
    ROUND(longitude::numeric, 3) AS longitude,
    COUNT(*) AS total
FROM nyc311_requests
WHERE latitude IS NOT NULL
AND longitude IS NOT NULL
GROUP BY latitude, longitude
ORDER BY total DESC
LIMIT 20;
--14
SELECT
    borough,
    COUNT(*) AS total_requests,
    COUNT(*) FILTER (WHERE is_closed = TRUE) AS closed_requests,
    ROUND(
        COUNT(*) FILTER (WHERE is_closed = TRUE) * 100.0
        / COUNT(*), 2
    ) AS closure_rate
FROM nyc311_requests
WHERE borough IS NOT NULL
GROUP BY borough
ORDER BY closure_rate DESC;
--15
SELECT
    borough,
    complaint_type,
    COUNT(*) AS total_complaints
FROM nyc311_requests
WHERE borough IS NOT NULL
AND complaint_type IS NOT NULL
GROUP BY borough, complaint_type
ORDER BY total_complaints DESC
LIMIT 10;

--16
SELECT
    borough,
    COUNT(*) AS open_complaints
FROM nyc311_requests
WHERE borough IS NOT NULL
AND is_closed = FALSE
GROUP BY borough
ORDER BY open_complaints DESC;


--17
SELECT
    agency,
    COUNT(*) AS total_complaints,
    ROUND(AVG(resolution_hours)::numeric, 2) AS average_hours
FROM nyc311_requests
WHERE agency IS NOT NULL
AND resolution_hours IS NOT NULL
AND resolution_hours >= 0
GROUP BY agency
ORDER BY average_hours DESC
LIMIT 10;

--18
SELECT
    borough,
    COUNT(*) AS total_complaints,
    ROUND(AVG(resolution_hours)::numeric, 2) AS average_resolution_hours
FROM nyc311_requests
WHERE borough IS NOT NULL
AND resolution_hours IS NOT NULL
AND resolution_hours >= 0
GROUP BY borough
ORDER BY average_resolution_hours DESC;


--19
SELECT
    complaint_type,
    COUNT(*) AS delayed_complaints
FROM nyc311_requests
WHERE resolution_hours > 72
AND complaint_type IS NOT NULL
GROUP BY complaint_type
ORDER BY delayed_complaints DESC
LIMIT 10;


--20
SELECT
    created_year,
    created_month,
    COUNT(*) FILTER (WHERE is_closed = TRUE) AS closed_complaints,
    COUNT(*) FILTER (WHERE is_closed = FALSE) AS open_complaints
FROM nyc311_requests
GROUP BY created_year, created_month
ORDER BY created_year, created_month;


--21
SELECT
    complaint_type,
    COUNT(*) AS total_requests,
    ROUND(
        PERCENTILE_CONT(0.5)
        WITHIN GROUP (ORDER BY resolution_hours)::numeric, 2
    ) AS median_resolution_hours
FROM nyc311_requests
WHERE complaint_type IS NOT NULL
AND resolution_hours IS NOT NULL
AND resolution_hours >= 0
GROUP BY complaint_type
HAVING COUNT(*) >= 100
ORDER BY total_requests DESC, median_resolution_hours DESC
LIMIT 10;


--22
SELECT
    complaint_type,
    COUNT(*) AS delayed_complaints
FROM public.nyc311_requests
WHERE resolution_hours > 72
AND complaint_type IS NOT NULL
GROUP BY complaint_type
ORDER BY delayed_complaints DESC
LIMIT 10;
--23
SELECT
    created_year,
    created_month,
    COUNT(*) FILTER (WHERE is_closed = TRUE) AS closed_complaints,
    COUNT(*) FILTER (WHERE is_closed = FALSE) AS open_complaints
FROM public.nyc311_requests
GROUP BY created_year, created_month
ORDER BY created_year, created_month;
--24
SELECT
    complaint_type,
    COUNT(*) AS total_requests,
    ROUND(
        PERCENTILE_CONT(0.5)
        WITHIN GROUP (ORDER BY resolution_hours)::numeric, 2
    ) AS median_resolution_hours
FROM public.nyc311_requests
WHERE complaint_type IS NOT NULL
AND resolution_hours >= 0
GROUP BY complaint_type
HAVING COUNT(*) >= 100
ORDER BY total_requests DESC, median_resolution_hours DESC
LIMIT 10;
--25
WITH stats AS (
    SELECT
        AVG(resolution_hours) AS mean_value,
        STDDEV_POP(resolution_hours) AS std_value
    FROM public.nyc311_requests
    WHERE resolution_hours >= 0
)
SELECT
    ROUND(
        AVG(
            POWER(
                (resolution_hours - mean_value) / NULLIF(std_value, 0),
                3
            )
        )::numeric, 3
    ) AS resolution_skewness
FROM public.nyc311_requests, stats
WHERE resolution_hours >= 0;


SELECT
    complaint_type,
    COUNT(*) AS total_complaints
FROM public.nyc311_requests
WHERE complaint_type IS NOT NULL
GROUP BY complaint_type
ORDER BY total_complaints DESC
LIMIT 10;