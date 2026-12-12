# SOP: ERP Systems (Odoo & Qoyod) Troubleshooting

## Scope
Common issues for Odoo (self-hosted) and Qoyod (SaaS) ERP platforms used in KSA operations.

## Odoo: Purchase Order Approval Workflow Stuck
### Symptoms: PO shows "Waiting for Approval" but manager clicked Approve
1. **Check workflow instance** - Debug mode > Technical > Workflows > Instances > Search PO reference
2. **Verify user permissions** - Manager must have "Purchase Manager" role or approval rights on PO
3. **Check record rules** - May filter POs by company/warehouse (multi-company setup)
4. **Review server logs** - `/var/log/odoo/odoo-server.log` for "workflow" or "access" errors
5. **Restart Odoo service** - `systemctl restart odoo` (clears stuck workers)
6. **Force transition via debug** - Debug > Execute Python:
   ```python
   po = env['purchase.order'].browse(PO_ID)
   po.button_approve(force=True)
   ```

### Common Causes
- Manager not in approval matrix for PO company/amount
- Concurrent modification (another user clicked same time)
- Custom module overriding standard workflow

## Qoyod: VAT Return Discrepancies
### Symptoms: VAT return totals don't match manual ledger
1. **Verify tax codes** - Settings > Taxes > Check each code rate (15% standard, 0% zero-rated, exempt)
2. **Check invoice dates** - VAT return uses invoice date, not payment date
3. **Review credit notes** - Must be linked to original invoice for correct adjustment
4. **Export detailed report** - Reports > VAT Return > "Detailed" > Export Excel
5. **Compare line by line** - Filter by tax code, check each invoice
6. **Common issues**:
   - Invoices marked "Draft" not included
   - Wrong tax code on product/service
   - Intra-GCC transactions need special handling (reverse charge)

## Odoo: Database Performance / Timeout
### Long-running Reports
1. **Check PostgreSQL logs** - `/var/log/postgresql/postgresql-14-main.log`
2. **Analyze slow queries** - `EXPLAIN ANALYZE` on report query
3. **Add indexes** - Common: `date_order`, `partner_id`, `state` on purchase.order
4. **Increase timeout** - Odoo config: `limit_time_real = 600` (10 min)
5. **Use read replica** - For heavy reporting, configure separate read-only DB

## Access Issues
### User Cannot See Records
1. **Check record rules** - Settings > Technical > Record Rules > Model: [model]
2. **Verify user groups** - User must be in correct access group
3. **Multi-company** - User's "Allowed Companies" must include record's company
4. **Archive status** - Archived records hidden by default (domain: `[('active', '=', True)]`)
