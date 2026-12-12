# SOP: Database (SQL Server & PostgreSQL) Troubleshooting

## Scope
Performance, connectivity, and maintenance procedures for production databases.

## SQL Server: Report Timeout (SSRS)
### Report Times Out in SSRS But Runs Fast in SSMS
1. **Check SSRS execution log** - ReportServer database > ExecutionLog3 view
2. **Compare query plans** - SSMS vs SSRS may use different plans (parameter sniffing)
3. **OPTIMIZE FOR UNKNOWN** - Add to stored procedure:
   ```sql
   CREATE PROCEDURE usp_SalesReport @DateFrom DATE, @DateTo DATE
   WITH RECOMPILE
   AS SELECT ... OPTION (OPTIMIZE FOR UNKNOWN)
   ```
4. **Increase SSRS timeout** - Report Manager > Properties > Processing > Timeout (seconds)
5. **Use snapshot/rendering** - Pre-generate report on schedule

## PostgreSQL: Connection Pool Exhausted
### "Connection pool exhausted" / "Too many connections"
1. **Check active connections**:
   ```sql
   SELECT count(*), state, usename, application_name
   FROM pg_stat_activity
   GROUP BY state, usename, application_name
   ORDER BY count(*) DESC;
   ```
2. **Identify idle connections** - `state = 'idle'` and `state_change < now() - interval '10 minutes'`
3. **Kill idle connections**:
   ```sql
   SELECT pg_terminate_backend(pid)
   FROM pg_stat_activity
   WHERE state = 'idle' AND state_change < now() - interval '10 minutes'
   AND pid <> pg_backend_pid();
   ```
4. **Fix connection leak** - Application must use connection pooling (PgBouncer) and close connections
5. **Increase max_connections** - `postgresql.conf`: `max_connections = 200` (requires restart)
6. **Configure PgBouncer** - Transaction pooling mode, `pool_mode = transaction`

## General Maintenance
### Index Maintenance
```sql
-- SQL Server: Rebuild fragmented indexes (>30% fragmentation)
ALTER INDEX ALL ON [Schema].[Table] REBUILD;

-- PostgreSQL: Reindex (locks table, use CONCURRENTLY for production)
REINDEX INDEX CONCURRENTLY index_name;
```

### Statistics Update
```sql
-- SQL Server
UPDATE STATISTICS [Schema].[Table] WITH FULLSCAN;

-- PostgreSQL
ANALYZE VERBOSE [Schema].[Table];
```
