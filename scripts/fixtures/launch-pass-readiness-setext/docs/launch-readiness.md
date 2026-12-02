# Launch readiness

Capacity
========

Expected traffic 1,000 requests per minute at peak, one datacenter with 2 CPU and 4 GB memory per instance, load test result 1,200 requests per minute sustained.

Failover
--------

Health check fails over to the standby instance within 60 seconds; the user sees a retry page while the standby starts. Database backup runs hourly and restores in 15 minutes.

Monitoring
----------

Uptime probe every minute, error rate alert above 1 percent, latency alert above 500 ms at the 95th percentile. The monitoring system itself pages on a missed probe.

Rollout
-------

Canary to 5 percent of traffic for one hour, then 50 percent for one hour, then full rollout. Stop criteria: error rate above 1 percent or latency above 500 ms at the 95th percentile.

Rollback
--------

Roll back by redeploying the previous release, takes 10 minutes, decided by the release owner. Data written after launch stays readable because the schema change is additive.
