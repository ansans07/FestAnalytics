USE fest_analytics_db;

-- 1. Total paid revenue
SELECT SUM(e.fee) AS total_revenue
FROM registrations r
JOIN events e ON r.event_id = e.event_id
WHERE r.payment_status = 'Paid';

-- 2. College conversion rate
SELECT 
    SUM(status = 'Registered') AS registered_colleges,
    SUM(status != 'Not Contacted') AS contacted_colleges,
    ROUND(SUM(status = 'Registered') * 100.0 / NULLIF(SUM(status != 'Not Contacted'), 0), 2) AS conversion_rate
FROM colleges;

-- 3. Top participating colleges
SELECT c.college_name, c.city, COUNT(r.reg_id) AS registrations
FROM registrations r
JOIN colleges c ON r.college_id = c.college_id
GROUP BY c.college_id, c.college_name, c.city
ORDER BY registrations DESC
LIMIT 10;

-- 4. Most popular events
SELECT e.event_name, e.category, COUNT(r.reg_id) AS registrations
FROM events e
LEFT JOIN registrations r ON e.event_id = r.event_id
GROUP BY e.event_id, e.event_name, e.category
ORDER BY registrations DESC;

-- 5. Event fill percentage
SELECT e.event_name,
       COUNT(r.reg_id) AS registrations,
       e.capacity,
       ROUND(COUNT(r.reg_id) * 100.0 / e.capacity, 2) AS fill_percentage
FROM events e
LEFT JOIN registrations r ON e.event_id = r.event_id
GROUP BY e.event_id, e.event_name, e.capacity
ORDER BY fill_percentage DESC;

-- 6. Low participation events
SELECT e.event_name,
       COUNT(r.reg_id) AS registrations,
       e.capacity,
       ROUND(COUNT(r.reg_id) * 100.0 / e.capacity, 2) AS fill_percentage
FROM events e
LEFT JOIN registrations r ON e.event_id = r.event_id
GROUP BY e.event_id, e.event_name, e.capacity
HAVING fill_percentage < 50
ORDER BY fill_percentage;

-- 7. Coordinator leaderboard
SELECT co.name,
       co.calls_done,
       co.followups_done,
       COUNT(r.reg_id) AS registrations_converted,
       ROUND(COUNT(r.reg_id) * 100.0 / NULLIF(co.calls_done, 0), 2) AS conversion_rate
FROM coordinators co
LEFT JOIN registrations r ON co.coord_id = r.referral_coord
GROUP BY co.coord_id, co.name, co.calls_done, co.followups_done
ORDER BY registrations_converted DESC;

-- 8. Colleges needing follow-up
SELECT college_name, city, contact_person, phone, status
FROM colleges
WHERE status IN ('Contacted', 'Interested')
ORDER BY status, city;

-- 9. Pending follow-ups
SELECT f.next_followup_date, c.college_name, co.name AS coordinator, f.response, f.remarks
FROM followups f
JOIN colleges c ON f.college_id = c.college_id
JOIN coordinators co ON f.coord_id = co.coord_id
WHERE f.remarks IN ('Follow-up required', 'Waiting for reply')
ORDER BY f.next_followup_date;

-- 10. Daily registration trend
SELECT registration_date, COUNT(*) AS registrations
FROM registrations
GROUP BY registration_date
ORDER BY registration_date;