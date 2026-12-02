# Launch readiness

## Capacity Failover Monitoring Rollout Rollback

Expected traffic 1,000 requests per minute at peak, one datacenter with 2 CPU and 4 GB memory per instance, load test result 1,200 requests per minute sustained. Health check fails over to the standby instance within 60 seconds. Uptime probe every minute, error rate alert above 1 percent. Canary to 5 percent of traffic for one hour, then full rollout. Roll back by redeploying the previous release, takes 10 minutes, decided by the release owner.
